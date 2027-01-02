"""Coordinador: conexion BLE, sondeo de comandos y lectura periodica."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import datetime
from time import monotonic
from typing import TYPE_CHECKING, Any

from bleak import BleakError
from bleak_retry_connector import close_stale_connections_by_address

from homeassistant.components import bluetooth
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, HomeAssistantError
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .automower_ble.mower import Mower
from .automower_ble.protocol import MowerActivity, ResponseResult, TaskInformation
from .const import (
    DOMAIN,
    FAST_COMMANDS,
    FAST_INTERVAL,
    HUNT_INTERVAL,
    HUNT_MAX,
    HUNT_TRIES,
    LOGGER,
    MAX_INCIDENTS,
    MAX_MESSAGES,
    BOND_GRACE,
    BOND_TRIES,
    ORDER_WAIT,
    PARAM_PROBES,
    SAVE_SECONDS,
    SLOW_SECONDS,
    STRAY_SECONDS,
)

if TYPE_CHECKING:
    from . import RobConfigEntry


def _addresses(data: Any) -> set[str]:
    """Direcciones de un receptor ESPHome: la de Bluetooth no es la misma que la de la red, y según la versión se usa una u otra."""
    info = getattr(data, "device_info", None)
    found = (getattr(info, name, None) for name in ("bluetooth_mac_address", "mac_address"))
    return {mac.upper() for mac in found if mac}


def _forgetful(data: Any) -> str | None:
    """Versión del receptor, si es de las que pierden la clave del robot al reconectar (ESPHome 2026.10 con ESP-IDF 5.5.6)."""
    version = str(getattr(getattr(data, "device_info", None), "esphome_version", None) or "")
    return version if version.startswith("2026.10.") else None


class RobCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Mantiene la conexion y un diccionario {comando: valor}."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry: RobConfigEntry,
        mower: Mower,
        address: str,
        channel_id: int,
    ) -> None:
        super().__init__(
            hass,
            LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=FAST_INTERVAL,
        )
        self.mower = mower
        self.address = address
        self.channel_id = channel_id
        self.model: str | None = None
        self.supported: set[str] = set()
        self.probe_report: dict[str, Any] = {}
        self._store: Store[dict[str, Any]] = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}")
        # None = nunca leído; con 0.0, un equipo recién arrancado (monotonic < 600 s) se saltaba la primera lectura
        self._last_slow: float | None = None
        self._saved: float | None = None  # cuándo se programó el último guardado a disco
        self._bad_pin = 0  # rechazos seguidos del PIN
        # Las escrituras de varios pasos (programacion) no se mezclan con el sondeo periodico.
        self.op_lock = asyncio.Lock()
        # Último contacto con el robot: se guarda en disco para que «lleva X días sin conexión» sobreviva a reinicios.
        self.last_seen: datetime | None = None
        self._refused = 0  # conexiones rechazadas seguidas, con el robot a la vista
        self._own_schedule = False  # se intentó grabar un horario desde aquí y aún no se ha releído
        self._out_since: datetime | None = None  # cuándo salió de la base (si se le vio salir)
        self._good_source: str | None = None  # receptor de la última conexión buena: es el que está emparejado
        self._stray_since: float | None = None  # desde cuándo solo se le oye por otro
        self.wants_pairing = False  # el robot contesta pero ya no reconoce al receptor: hay que ir con el PIN
        self.forgetful: str | None = None  # versión del receptor de siempre, si es de las que pierden la clave del robot
        self.in_reach: bool | None = None  # ¿lo oye ahora algún receptor? (None = aún no se ha mirado)
        self._advert: dict[int, bytes] = {}  # lo último que decía el robot en su anuncio
        self._advert_try = -1e9
        self._no_since: float | None = None  # desde cuándo el receptor de siempre recibe «no autorizado»
        self._noes = 0  # y cuántas veces
        self.pairing_by_hand = False  # alguien ha pulsado «Conectar ahora»: lo único que permite borrar un emparejamiento
        self._unpaired: dict[str, float] = {}  # receptor -> cuándo se le borró el emparejamiento

    async def async_load(self) -> None:
        """Carga el resultado del ultimo sondeo para crear entidades aunque falle la conexion."""
        stored = await self._store.async_load() or {}
        self.supported = set(stored.get("supported", []))
        self.probe_report = stored.get("report", {})
        self.model = stored.get("model")
        self._good_source = stored.get("source")
        self.wants_pairing = bool(stored.get("wants_pairing"))
        self._pairing_issue()
        if stored.get("last_seen"):
            self.last_seen = dt_util.parse_datetime(stored["last_seen"])
        # últimos datos leídos: con el robot lejos (o tras reiniciar HA) los sensores muestran esto
        if isinstance(stored.get("data"), dict):
            self.data = stored["data"]

    def _stored(self) -> dict[str, Any]:
        return {"supported": sorted(self.supported), "report": self.probe_report, "model": self.model,
                "source": self._good_source, "wants_pairing": self.wants_pairing,
                "last_seen": self.last_seen.isoformat() if self.last_seen else None, "data": self.data}

    async def async_shutdown(self) -> None:
        # al recargar o parar: guardar ya los últimos datos (el guardado normal va con 5 min de retraso)
        if self.data is not None:
            await self._store.async_save(self._stored())
        await super().async_shutdown()
        await self._drop_link()

    async def _drop_link(self) -> None:
        """Cierra el enlace y su «mantener vivo» aunque el robot ya lo hubiera cortado por su lado
        (si no, la tarea de mantener vivo seguiría dando vueltas tras descargar la integración)."""
        task = getattr(self.mower, "task", None)
        if task is not None and not task.done():
            task.cancel()
        try:
            await self.mower.disconnect()
        except Exception as err:  # noqa: BLE001 - ya estaba cerrado o a medio cerrar
            LOGGER.debug("Al cerrar el enlace: %s", err)

    def _bond_lost(self) -> bool:
        """¿Se da por perdido el emparejamiento? Mientras no, no se pide ir al robot."""
        return self.wants_pairing or (
            self._no_since is not None and monotonic() - self._no_since >= BOND_GRACE and self._noes >= BOND_TRIES)

    async def _unpair_proxy(self) -> None:
        """«Insufficient authorization»: el robot olvidó el emparejamiento y el receptor ESP32 guarda uno viejo.
        Se borra (sin estar conectado) solo en el receptor rechazado, para que el próximo intento empareje de nuevo.
        Los demás no se tocan: con dos receptores, el que nunca se emparejó recibe este mismo «no», y borrar en todos
        se llevaba el emparejamiento bueno del otro; recuperarlo obliga a ir hasta el robot con el PIN."""
        source = getattr(self.mower, "source", None)
        proxies = [
            (entry, entry.runtime_data) for entry in self.hass.config_entries.async_entries("esphome")
            if getattr(getattr(entry, "runtime_data", None), "client", None) is not None
        ]
        if source is None:  # no se sabe cuál fue: solo es seguro si no hay otro
            guilty = proxies if len(proxies) == 1 else []
        else:
            guilty = [(entry, data) for entry, data in proxies if source.upper() in _addresses(data)]
        addr = int(self.address.replace(":", ""), 16)
        for entry, data in guilty:
            now = monotonic()
            if now - self._unpaired.get(entry.entry_id, -1e9) < 600:
                continue
            self._unpaired[entry.entry_id] = now
            try:
                await data.client.bluetooth_device_unpair(addr)
                LOGGER.info("El robot no autoriza al receptor %s: emparejamiento viejo borrado en él", entry.title)
            except Exception as err:  # noqa: BLE001 - ese receptor no lo tenía o no lo permite
                LOGGER.debug("Unpair en %s: %s", entry.title, err)

    def _stray_path(self) -> str | None:
        """Con dos receptores HA conecta por el que más fuerte lo oye en ese momento. Si el bueno se queda sordo un rato
        (reinicio, robot de espaldas) elegía el lejano, que no está emparejado: el robot dice que no, y si justo se le
        está emparejando, el emparejamiento acaba en el que no sirve. Se espera al bueno un rato antes de cambiar."""
        paths = bluetooth.async_scanner_devices_by_address(self.hass, self.address, connectable=True)
        best = max(paths, key=lambda path: path.advertisement.rssi, default=None)
        if best is None or best.scanner.source == self._good_source or best.advertisement.rssi > -85:
            stray = False  # el de siempre, o uno que lo oye bien (se ha movido el receptor)
        elif self._good_source is None:  # aún no se sabe cuál es: solo se descarta el que casi no lo oye
            stray = best.advertisement.rssi <= -95 and bluetooth.async_scanner_count(self.hass, connectable=True) > 1
        else:
            stray = True
        if not stray:
            self._stray_since = None
            return None
        if self._stray_since is None:
            self._stray_since = monotonic()
        if monotonic() - self._stray_since > STRAY_SECONDS:
            return None
        return f"solo lo oye el receptor {best.scanner.name}, demasiado lejos ({best.advertisement.rssi} dBm)"

    def _set_wants_pairing(self, value: bool) -> None:
        if value != self.wants_pairing:
            self.wants_pairing = value
            self._pairing_issue()
            if self.data is not None:  # sin conexión no hay otro guardado, y un reinicio lo olvidaba
                self._store.async_delay_save(self._stored, 5)
            self.async_update_listeners()  # HA no avisa a las entidades cuando un fallo sigue a otro

    def _set_in_reach(self, value: bool) -> None:
        if value != self.in_reach:
            self.in_reach = value
            self.async_update_listeners()

    def _pairing_issue(self) -> None:
        """También en Ajustes → Reparaciones de HA, para quien no use ni la app ni la tarjeta. Se quita sola al conectar."""
        issue = f"wants_pairing_{self.config_entry.entry_id}"
        if self.wants_pairing:
            ir.async_create_issue(self.hass, DOMAIN, issue, is_fixable=False, severity=ir.IssueSeverity.WARNING,
                                  translation_key="wants_pairing")
        else:
            ir.async_delete_issue(self.hass, DOMAIN, issue)

    def _check_proxy(self) -> None:
        """¿El receptor de siempre tiene el fallo de la clave? También sale en Reparaciones, y se quita al actualizarlo."""
        found = None
        if self._good_source:
            for entry in self.hass.config_entries.async_entries("esphome"):
                data = getattr(entry, "runtime_data", None)
                if self._good_source.upper() in _addresses(data):
                    found = _forgetful(data)
        issue = f"forgetful_proxy_{self.config_entry.entry_id}"
        if found:
            ir.async_create_issue(self.hass, DOMAIN, issue, is_fixable=False, severity=ir.IssueSeverity.WARNING,
                                  translation_key="forgetful_proxy", translation_placeholders={"version": found})
        else:
            ir.async_delete_issue(self.hass, DOMAIN, issue)
        if found != self.forgetful:  # un fallo que sigue a otro no refresca los sensores
            self.forgetful = found
            self.async_update_listeners()

    def heard(self, info: Any) -> None:
        """Pendiente de emparejar, los intentos van cada 90 s y el robot solo se deja unos minutos. Su anuncio cambia al
        abrirle el emparejamiento: si cambia, se prueba ya, y los siguientes intentos vuelven a ir seguidos."""
        data = dict(getattr(info, "manufacturer_data", None) or {})
        changed = bool(data and self._advert and data != self._advert)
        self._advert = data or self._advert
        if changed and self.wants_pairing and not self.mower.is_connected() and monotonic() - self._advert_try > 60:
            self._advert_try = monotonic()
            self._refused = min(self._refused, HUNT_TRIES)
            self.hass.async_create_task(self.async_request_refresh())

    async def ensure_connected(self) -> None:
        if self.mower.is_connected():
            return
        if self._shutdown_requested:  # el segundo intento de una orden no puede volver a ocupar el robot al parar HA
            raise UpdateFailed("La integración se está cerrando")
        await close_stale_connections_by_address(self.address)
        device = bluetooth.async_ble_device_from_address(
            self.hass, self.address, connectable=True
        )
        self._set_in_reach(device is not None)
        if device is None:
            self._refused = 0  # no se le ve: mirar no ocupa el Bluetooth, y al volver se insiste otra vez
            raise UpdateFailed(f"{self.address} no está al alcance de ningún receptor Bluetooth: acerca el robot o el receptor")
        if stray := self._stray_path():
            self._refused = 0
            raise UpdateFailed(f"Esperando al receptor de siempre: {stray}")
        self._refused += 1
        # un permiso por pulsación: el segundo intento no puede llevarse el emparejamiento recién hecho
        self.mower.may_unpair = by_hand = self.pairing_by_hand and self.wants_pairing
        self.pairing_by_hand = False
        try:
            result = await self.mower.connect(device)
        except (BleakError, TimeoutError) as err:
            # cerrado del todo: un enlace a medio abrir (sin canal ni PIN) se tomaba por bueno en el siguiente intento
            await self._drop_link()
            await close_stale_connections_by_address(self.address)
            raise UpdateFailed(f"No conecta: {err or type(err).__name__}") from err
        except BaseException:
            await self._drop_link()
            raise
        if self._shutdown_requested:  # se descargó la integración mientras conectaba: no dejar el robot ocupado
            await self._drop_link()
            raise UpdateFailed("La integración se está cerrando")
        if result is not ResponseResult.OK:
            # sin cerrar, el enlace se quedaba abierto y la reautenticación no podía volver a conectar
            await self._drop_link()
            self._bad_pin = self._bad_pin + 1 if result is ResponseResult.INVALID_PIN else 0
            # dos seguidos: con la señal floja un «no» suelto no es el PIN, y pedirlo de nuevo deja de leer el robot
            if self._bad_pin >= 2:
                raise ConfigEntryAuthFailed("PIN incorrecto")
            if result is ResponseResult.NOT_ALLOWED:
                # el «no» a otro receptor no dice nada del emparejamiento bueno
                if self._good_source in (None, getattr(self.mower, "source", None)):
                    self._no_since = self._no_since or monotonic()
                    self._noes += 1
                    if not self._bond_lost():
                        LOGGER.debug("Rechazo %d: el emparejamiento no se toca todavía", self._noes)
                        raise UpdateFailed("El robot rechaza ahora al receptor: se sigue intentando")
                    self._set_wants_pairing(True)
                if self.wants_pairing:
                    # con «emparejamiento no admitido» el receptor ya no usa ninguna clave vieja: borrar solo quitaría la guardada
                    if by_hand and not getattr(self.mower, "pair_refused", False):
                        await self._unpair_proxy()
                    raise UpdateFailed("el robot no reconoce al receptor Bluetooth: hay que emparejarlo otra vez en su teclado")
            raise UpdateFailed(f"No conecta: {result.name}")
        self._refused = self._bad_pin = self._noes = 0
        self._no_since = None
        self._good_source = getattr(self.mower, "source", None) or self._good_source
        self._stray_since = None
        self._set_wants_pairing(False)
        if self.model is None:
            try:
                self.model = await self.mower.get_model()
            except ValueError as err:  # respuesta rara: el modelo no es imprescindible
                LOGGER.debug("Modelo no interpretable: %s", err)

    async def read(self, name: str, **kwargs: Any) -> tuple[ResponseResult, Any]:
        # Si el enlace se cayo entre dos lecturas la libreria deja client=None: no escribir.
        if not self.mower.is_connected():
            return ResponseResult.UNKNOWN_ERROR, None
        try:
            return await self.mower.command_response(name, warn_on_error=False, **kwargs)
        except ValueError as err:  # respuesta con longitud inesperada
            LOGGER.debug("%s: respuesta no interpretable (%s)", name, err)
            return ResponseResult.INVALID_VALUE, None

    async def async_probe(self) -> dict[str, Any]:
        """Prueba todos los comandos de lectura conocidos y guarda cuales responde el robot."""
        await self.ensure_connected()
        protocol = await self.mower.get_protocol()
        report: dict[str, Any] = {}
        for name, spec in protocol.items():
            if not name.startswith(("Get", "Is")) or spec.get("requestType"):
                continue
            result, value = await self.read(name)
            report[name] = {"major": spec["major"], "minor": spec["minor"], "result": result.name, "value": value}
        for name, param, values in PARAM_PROBES:
            for v in values:
                result, value = await self.read(name, **{param: v})
                report[f"{name}[{v}]"] = {"result": result.name, "value": value}
        # OK con valor None = el robot responde pero sin datos (p.ej. GetBatteryCurrent
        # en el S800): no crear entidad.
        found = {
            n for n, r in report.items()
            if r["result"] == "OK" and r["value"] is not None and "[" not in n
        }
        lost = sum(r["result"] == "UNKNOWN_ERROR" for r in report.values())
        if not self.mower.is_connected() or lost > max(5, len(report) // 4):
            # el enlace se cayó a mitad: este sondeo no vale, y no se pisa el bueno que había (se perderían entidades)
            raise UpdateFailed(f"Sondeo incompleto ({lost} lecturas sin respuesta): se repetirá")
        self.probe_report = report
        # lo que respondió antes y ahora no contesta por un fallo puntual, o no tiene dato en este momento, se conserva
        self.supported = found | {
            n for n in self.supported if report.get(n, {}).get("result") in ("UNKNOWN_ERROR", "NOT_AVAILABLE")
        }
        await self._store.async_save(self._stored())
        LOGGER.info(
            "Sondeo: %d de %d lecturas responden", len(self.supported), len(report)
        )
        return report

    async def _read_messages(self) -> list[dict[str, Any]]:
        result, count = await self.read("GetNumberOfMessages")
        if not self.mower.is_connected():  # se cortó: eso no es «sin avisos», y no borra los que ya se tenían
            raise ValueError("se cortó al leer cuántos avisos hay")
        if result is not ResponseResult.OK or not count:
            return []

        async def one(msg_id: int) -> dict[str, Any] | None:
            result, msg = await self.read("GetMessage", messageId=msg_id)
            if not self.mower.is_connected():
                raise ValueError(f"se cortó al leer el aviso {msg_id}")
            return {"id": msg_id, **msg} if result is ResponseResult.OK and msg else None

        # el nº 0 es el más nuevo (visto en un S800: con la memoria llena, leer los últimos números daba los más VIEJOS).
        # Se miran los dos extremos por si otro modelo los numera al revés
        ends = {0: await one(0)}
        if count > 1:
            ends[count - 1] = await one(count - 1)
        first, last = ends[0], ends[count - 1]
        reverse = bool(first and last and last["time"] > first["time"])
        newest = last if reverse else first
        old = (self.data or {}).get("messages") or []
        if newest and old and old[0] == newest and len(old) == min(count, MAX_MESSAGES):
            return old  # ninguno nuevo: no hace falta releerlos todos
        ids = range(count - 1, max(-1, count - 1 - MAX_MESSAGES), -1) if reverse else range(min(count, MAX_MESSAGES))
        messages = [m for i in ids if (m := ends[i] if i in ends else await one(i))]
        messages.sort(key=lambda m: m["time"], reverse=True)
        return messages

    async def _read_tasks(self, expected: int | None = None) -> list[dict[str, Any]]:
        tasks = [vars(t) for t in await self.mower.get_tasks()]
        # la librería devuelve [] si falla una sola franja: con franjas contadas, eso es una lectura fallida,
        # no «sin horario» (y no debe borrar el horario bueno que ya se tenía)
        if not tasks and expected:
            raise ValueError(f"no se pudieron leer las {expected} franjas")
        return tasks

    def _put_tasks(self, data: dict[str, Any], tasks: list[dict[str, Any]], own: bool) -> None:
        """Guarda el horario leído y, si no es el que había, cuándo cambió, cuál era y si se cambió desde aquí o no
        (en el teclado del robot o en otra app)."""
        def key(tareas: list[dict[str, Any]]) -> list[list[int]]:
            return sorted([int(v) for _, v in sorted(t.items())] for t in tareas)

        if isinstance(old := data.get("tasks"), list) and key(old) != key(tasks):
            data["schedule_change"] = {"fecha": dt_util.utcnow().isoformat(), "aqui": own, "antes": old}
        data["tasks"] = tasks

    @asynccontextmanager
    async def ready(self) -> AsyncIterator[None]:
        """Turno y conexión para una orden (sin mezclarse con el sondeo ni con una grabación del horario). Si no se
        consigue en ORDER_WAIT la orden no se manda; una vez conectado, ya no se corta a medias."""
        limit = asyncio.timeout(ORDER_WAIT)
        try:
            async with limit, self.op_lock:
                try:
                    await self.ensure_connected()
                except (UpdateFailed, BleakError, TimeoutError) as err:
                    # con la señal floja (−90 dBm o menos) el primer intento de conexión se pierde muchas veces:
                    # se repite una vez antes de dar el error (la orden aún no se ha mandado, no se duplica nada)
                    LOGGER.debug("Primer intento de conexión fallido (%s): se repite", err)
                    await asyncio.sleep(2)
                    await self.ensure_connected()
                limit.reschedule(None)
                yield
        except TimeoutError as err:
            if limit.expired():
                raise HomeAssistantError(
                    "El robot tarda en conectar y la orden NO se ha mandado. Prueba otra vez en un minuto") from err
            raise

    def refusal(self, result: ResponseResult) -> str:
        """Por qué no se da por hecha una orden. Sin respuesta y con el enlace caído, el robot no ha dicho que no."""
        if result is ResponseResult.UNKNOWN_ERROR and not self.mower.is_connected():
            return "Se cortó antes de que el robot confirmara: puede que la orden haya llegado, mira qué está haciendo"
        return f"El robot respondió {result.name}"

    async def command(self, fn) -> Any:
        """Una orden de botón o del cortacésped: sin mezclarse con el sondeo, con el «no» del robot y los cortes
        de Bluetooth como mensaje claro en HA (no una traza), y refrescando el estado después."""
        try:
            async with self.ready():
                result = await fn()
        except ConfigEntryAuthFailed as err:
            raise HomeAssistantError("El robot no acepta el PIN: vuelve a configurarlo en la integración") from err
        except UpdateFailed as err:
            raise HomeAssistantError(f"No se pudo hablar con el robot: {err}") from err
        except (BleakError, TimeoutError) as err:
            raise HomeAssistantError(f"Se cortó la conexión Bluetooth con el robot: {err or type(err).__name__}") from err
        if isinstance(result, ResponseResult) and result is not ResponseResult.OK:
            raise HomeAssistantError(self.refusal(result))
        await self.async_request_refresh()
        return result

    async def async_set_schedule(self, tasks: list[TaskInformation]) -> list[dict[str, Any]]:
        """Sustituye la programacion semanal del robot y devuelve la que queda grabada."""
        try:
            async with self.ready():
                self._own_schedule = True
                await self.mower.set_tasks(tasks)
                # contadas: una lectura fallida da error, no «horario vacío» recién grabado
                written = await self._read_tasks(len(tasks))
        except Exception:
            # la grabación pudo quedar a medias (la librería no deshace): se relee el horario del robot
            # en la próxima lectura en vez de seguir mostrando el viejo hasta 10 min
            self._last_slow = None
            self.hass.async_create_task(self.async_request_refresh())
            raise
        self._own_schedule = False
        if self.data is not None:
            self._put_tasks(self.data, written, True)
            self.data["GetNumberOfTasks"] = len(written)
            self.async_set_updated_data(self.data)
        return written

    def force_slow(self) -> None:
        """La próxima lectura incluye también estadísticas, ajustes y horario."""
        self._last_slow = None

    def _note_incident(self, old: dict[str, Any], data: dict[str, Any]) -> None:
        """Caja negra: al aparecer una avería nueva guarda lo que medía el robot en ese momento. Con varias se ve si
        siempre es en cuesta (inclinación), lejos del cable (señales) o al poco de salir. Valores tal cual los da él."""
        now = dt_util.utcnow()
        base = (MowerActivity.CHARGING, MowerActivity.PARKED)
        if data.get("GetActivity") in base:
            self._out_since = None
        elif old.get("GetActivity") in base:
            self._out_since = now
        code = data.get("GetError")
        if not code or code == old.get("GetError"):
            return
        placa, cable = data.get("GetComboardSensorData") or {}, data.get("GetSignalQuality") or {}
        nuevo = {
            "fecha": now.isoformat(), "codigo": code, "bateria": data.get("GetBatteryLevel"),
            "minutos_fuera": round((now - self._out_since).total_seconds() / 60) if self._out_since else None,
            "inclinacion": placa.get("pitch", data.get("GetOrientationPitch")),
            "balanceo": placa.get("roll", data.get("GetOrientationRoll")),
            "levantado": placa.get("lift"), "choque": placa.get("collision"), "volcado": placa.get("upsideDown"),
            "cable": cable or None,
        }
        data["incidents"] = [nuevo, *(old.get("incidents") or [])][:MAX_INCIDENTS]
        self._store.async_delay_save(self._stored, 5)  # con esto no se espera a los 5 min

    async def _async_update_data(self) -> dict[str, Any]:
        async with self.op_lock:
            try:
                data = await self._update_locked()
            except UpdateFailed:
                # sin conexión: cada 10 s; si lo rechaza una y otra vez, cada vez más espaciado (20, 40, 80, 90 s)
                extra = min(max(self._refused - HUNT_TRIES, 0), 4)
                self.update_interval = min(HUNT_INTERVAL * 2**extra, HUNT_MAX)
                raise
            self.update_interval = FAST_INTERVAL
            return data

    async def _update_locked(self) -> dict[str, Any]:
        self._check_proxy()
        await self.ensure_connected()
        if not self.supported:
            try:
                await self.async_probe()
            except (BleakError, TimeoutError) as err:
                raise UpdateFailed(f"Se cortó durante el sondeo: {err or type(err).__name__}") from err

        data = dict(self.data or {})
        slow = self._last_slow is None or monotonic() - self._last_slow > SLOW_SECONDS
        names = [n for n in sorted(self.supported) if slow or n in FAST_COMMANDS]
        failures = 0
        try:
            for name in names:
                result, value = await self.read(name)
                if result is ResponseResult.OK:
                    data[name] = value
                elif result is ResponseResult.NOT_AVAILABLE:
                    # el robot dice que ya no hay dato (p. ej. sin próximo arranque): no dejar el viejo
                    data.pop(name, None)
                elif result is ResponseResult.UNKNOWN_ERROR:
                    failures += 1
                    if failures >= 3:  # sin respuesta: el canal esta muerto
                        await self.mower.disconnect()
                        raise UpdateFailed("El robot dejó de responder")
            if slow:
                if "GetNumberOfMessages" in self.supported:
                    try:
                        data["messages"] = await self._read_messages()
                    except ValueError as err:
                        LOGGER.debug("Avisos a medias, se conservan los de antes: %s", err)
                if "GetNumberOfTasks" in self.supported:
                    try:
                        self._put_tasks(data, await self._read_tasks(data.get("GetNumberOfTasks")), self._own_schedule)
                        self._own_schedule = False
                    except ValueError as err:  # un turno ilegible no debe tirar todo el ciclo
                        LOGGER.debug("Programación no interpretable: %s", err)
                if self.mower.is_connected():  # si se cortó a mitad, las lecturas lentas se repiten en el próximo ciclo
                    self._last_slow = monotonic()
        except (BleakError, TimeoutError, AttributeError) as err:
            await close_stale_connections_by_address(self.address)
            raise UpdateFailed(f"Error BLE: {err or type(err).__name__}") from err
        self.last_seen = dt_util.utcnow()
        # el retraso de HA se reinicia con cada llamada: pidiendo «dentro de 5 min» cada minuto no se guardaba nunca
        if self._saved is None or monotonic() - self._saved >= SAVE_SECONDS:
            self._saved = monotonic()
            self._store.async_delay_save(self._stored, 5)
        self._note_incident(self.data or {}, data)
        return data
