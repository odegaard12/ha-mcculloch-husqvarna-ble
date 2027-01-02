"""Sensores: un descriptor por dato del protocolo; solo se crean los que el robot responde."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
import logging
from datetime import UTC, datetime, timedelta
from time import monotonic
from typing import Any

from homeassistant.components import bluetooth
from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    PERCENTAGE,
    EntityCategory,
    UnitOfElectricCurrent,
    UnitOfLength,
    UnitOfTime,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.util import dt as dt_util

from . import RobConfigEntry
from .automower_ble.error_codes import ErrorCodes
from .automower_ble.protocol import ModeOfOperation, MowerActivity, MowerState, OverrideAction
from .entity import RobEntity
from .errores import texto

LOGGER = logging.getLogger(__name__)
DIAG = EntityCategory.DIAGNOSTIC
TOTAL = SensorStateClass.TOTAL_INCREASING
MEAS = SensorStateClass.MEASUREMENT


def _enum(enum: type, value: int | None, strict: bool = True) -> str | None:
    """strict: para sensores ENUM, que solo admiten sus opciones; un código nuevo sale como desconocido."""
    if value is None:
        return None
    try:
        return enum(value).name.lower()
    except ValueError:
        if strict:
            LOGGER.debug("Valor %s desconocido para %s", value, enum.__name__)
            return None
        return f"desconocido_{value}"


def _local_ts(value: int | None) -> datetime | None:
    """El robot manda hora local como si fuera UTC."""
    if not value:
        return None
    naive = datetime.fromtimestamp(value, UTC).replace(tzinfo=None)
    return naive.replace(tzinfo=dt_util.get_default_time_zone())


def _field(command: str, field: str) -> Callable[[dict], Any]:
    return lambda d: (d.get(command) or {}).get(field)


def _cm(command: str) -> Callable[[dict], Any]:
    return lambda d: None if d.get(command) is None else d[command] / 10


@dataclass(frozen=True, kw_only=True)
class RobSensorDescription(SensorEntityDescription):
    command: str
    value_fn: Callable[[dict[str, Any]], Any] | None = None
    attrs_fn: Callable[[dict[str, Any]], dict[str, Any]] | None = None


def _d(command: str, key: str, name: str, **kw: Any) -> RobSensorDescription:
    return RobSensorDescription(key=key, name=name, command=command, **kw)


def _stat(field: str, name: str, **kw: Any) -> RobSensorDescription:
    kw.setdefault("device_class", SensorDeviceClass.DURATION)
    kw.setdefault("native_unit_of_measurement", UnitOfTime.SECONDS)
    kw.setdefault("suggested_unit_of_measurement", UnitOfTime.HOURS)
    return _d(
        "GetAllStatistics", f"stat_{field}", name,
        value_fn=_field("GetAllStatistics", field), state_class=TOTAL, **kw,
    )


def _sig(command: str, field: str, name: str) -> RobSensorDescription:
    return _d(
        command, f"{command}_{field}", name, value_fn=_field(command, field),
        state_class=MEAS, entity_category=DIAG, entity_registry_enabled_default=False,
    )


STATES = [s.name.lower() for s in MowerState]
ACTIVITIES = [a.name.lower() for a in MowerActivity]
MODES = [m.name.lower() for m in ModeOfOperation]

SENSORS: tuple[RobSensorDescription, ...] = (
    # Bateria
    _d("GetBatteryLevel", "battery", "Batería", device_class=SensorDeviceClass.BATTERY,
       native_unit_of_measurement=PERCENTAGE, state_class=MEAS),
    # En el S800 devuelve 1037 en reposo y 65532 (0xFFFC) cuando no hay lectura: escala sin confirmar.
    _d("GetBatteryVoltage", "battery_voltage", "Tensión batería (crudo)", state_class=MEAS, entity_category=DIAG,
       value_fn=lambda d: None if d.get("GetBatteryVoltage") in (None, 65532, 65535) else d["GetBatteryVoltage"]),
    _d("GetBatteryCurrent", "battery_current", "Corriente batería",
       device_class=SensorDeviceClass.CURRENT, native_unit_of_measurement=UnitOfElectricCurrent.MILLIAMPERE,
       state_class=MEAS, entity_category=DIAG),
    # La escala no esta confirmada en el S600: se deja cruda hasta compararla con el termometro.
    _d("GetBatteryTemperature", "battery_temperature", "Temperatura batería (crudo)",
       state_class=MEAS, entity_category=DIAG),
    _d("GetRemainingChargingTime", "charge_remaining", "Carga restante",
       device_class=SensorDeviceClass.DURATION, native_unit_of_measurement=UnitOfTime.SECONDS,
       suggested_unit_of_measurement=UnitOfTime.MINUTES),
    # Estado
    _d("GetState", "state", "Estado", device_class=SensorDeviceClass.ENUM, options=STATES,
       value_fn=lambda d: _enum(MowerState, d.get("GetState"))),
    _d("GetActivity", "activity", "Actividad", device_class=SensorDeviceClass.ENUM, options=ACTIVITIES,
       value_fn=lambda d: _enum(MowerActivity, d.get("GetActivity"))),
    _d("GetMode", "mode", "Modo", device_class=SensorDeviceClass.ENUM, options=MODES,
       value_fn=lambda d: _enum(ModeOfOperation, d.get("GetMode"))),
    _d("GetError", "error", "Error",
       value_fn=lambda d: "ninguno" if not d.get("GetError") else _enum(ErrorCodes, d.get("GetError"), strict=False),
       attrs_fn=lambda d: {"codigo": d.get("GetError"), "descripcion": texto(
           "ninguno" if not d.get("GetError") else _enum(ErrorCodes, d.get("GetError"), strict=False))}),
    _d("GetRestrictionReason", "restriction", "Motivo de restricción", entity_category=DIAG),
    _d("GetNextStartTime", "next_start", "Próximo arranque", device_class=SensorDeviceClass.TIMESTAMP,
       value_fn=lambda d: _local_ts(d.get("GetNextStartTime"))),
    _d("GetOverride", "override", "Orden manual",
       value_fn=lambda d: _enum(OverrideAction, _field("GetOverride", "action")(d), strict=False),
       attrs_fn=lambda d: {
           "inicio": _local_ts(_field("GetOverride", "startTime")(d)),
           "duracion_s": _field("GetOverride", "duration")(d),
       }),
    _d("GetSpotCuttingState", "spot_cutting", "Corte en espiral (estado)", entity_category=DIAG),
    # Estadisticas
    _stat("totalRunningTime", "Tiempo total en marcha"),
    _stat("totalCuttingTime", "Tiempo total cortando"),
    _stat("totalChargingTime", "Tiempo total cargando"),
    _stat("totalSearchingTime", "Tiempo total buscando la base"),
    _stat("cuttingBladeUsageTime", "Uso de las cuchillas"),
    _d("GetAllStatistics", "stat_collisions", "Choques", state_class=TOTAL,
       value_fn=_field("GetAllStatistics", "numberOfCollisions")),
    _d("GetAllStatistics", "stat_charging_cycles", "Ciclos de carga", state_class=TOTAL,
       value_fn=_field("GetAllStatistics", "numberOfChargingCycles")),
    # Ajustes
    _d("GetCuttingHeight", "cutting_height", "Altura de corte", state_class=MEAS),
    _d("GetSensorControlSensitivity", "sensor_control_sensitivity", "Sensibilidad SensorControl",
       entity_category=DIAG),
    # el robot los da en milímetros (300 = 30 cm; el menú de estos chasis va de 20 a 40 cm)
    _d("GetDrivePastWire", "drive_past_wire", "Pasar el cable (cm)", entity_category=DIAG,
       native_unit_of_measurement=UnitOfLength.CENTIMETERS, value_fn=_cm("GetDrivePastWire")),
    _d("GetReversingDistance", "reversing_distance", "Marcha atrás al salir (cm)", entity_category=DIAG,
       native_unit_of_measurement=UnitOfLength.CENTIMETERS, value_fn=_cm("GetReversingDistance")),
    # Cable perimetral y sensores
    _d("GetSignalQuality", "loop_quality", "Calidad señal del cable", state_class=MEAS,
       value_fn=_field("GetSignalQuality", "signalQuality"), entity_category=DIAG),
    _sig("GetSignalQuality", "a0Signal", "Señal A0"),
    _sig("GetSignalQuality", "fSignal", "Señal F"),
    _sig("GetSignalQuality", "nSignal", "Señal N"),
    _sig("GetSignalQuality", "guide1Signal", "Señal guía 1"),
    _sig("GetSignalQuality", "guide2Signal", "Señal guía 2"),
    _sig("GetSignalQuality", "guide3Signal", "Señal guía 3"),
    _d("GetOrientationPitch", "pitch", "Inclinación (pitch)", state_class=MEAS, entity_category=DIAG),
    _d("GetOrientationRoll", "roll", "Inclinación (roll)", state_class=MEAS, entity_category=DIAG),
    _sig("GetComboardSensorData", "pitch", "Pitch (placa)"),
    _sig("GetComboardSensorData", "roll", "Roll (placa)"),
    _sig("GetComboardSensorData", "zAcceleration", "Aceleración Z"),
    _d("GetComboardSensorData", "mower_temperature", "Temperatura interna (crudo)", state_class=MEAS,
       value_fn=_field("GetComboardSensorData", "mowerTemperature"), entity_category=DIAG),
    # Identidad
    _d("GetUserMowerName", "user_name", "Nombre", entity_category=DIAG),
    _d("GetSerialNumber", "serial", "Número de serie", entity_category=DIAG),
    _d("GetSoftwarePackageVersion", "sw_version", "Versión software", entity_category=DIAG),
    _d("GetSwVersionStringAppl", "sw_appl", "Firmware aplicación", entity_category=DIAG),
    _d("GetSwVersionStringBoot", "sw_boot", "Firmware arranque", entity_category=DIAG),
    _d("GetSwVersionStringSub", "sw_sub", "Firmware sub", entity_category=DIAG),
    _d("GetHwSerialNumber", "hw_serial", "Serie hardware", entity_category=DIAG),
    _d("GetHardwareRevision", "hw_revision", "Revisión hardware", entity_category=DIAG),
    _d("GetProductionTime", "production", "Fecha de fabricación", entity_category=DIAG,
       device_class=SensorDeviceClass.TIMESTAMP, value_fn=lambda d: _local_ts(d.get("GetProductionTime"))),
    _d("GetTime", "clock", "Reloj del robot", entity_category=DIAG, device_class=SensorDeviceClass.TIMESTAMP,
       value_fn=lambda d: _local_ts(d.get("GetTime"))),
    # Historial y programacion
    _d("GetNumberOfMessages", "last_message", "Último aviso",
       value_fn=lambda d: _enum(ErrorCodes, d["messages"][0]["code"], strict=False) if d.get("messages") else "ninguno",
       attrs_fn=lambda d: {
           "total": d.get("GetNumberOfMessages"),
           "avisos": [
               {"fecha": _local_ts(m["time"]), "codigo": m["code"],
                "texto": _enum(ErrorCodes, m["code"], strict=False),
                "descripcion": texto(_enum(ErrorCodes, m["code"], strict=False)), "gravedad": m["severity"]}
               for m in d.get("messages", [])
           ],
       }),
    _d("GetNumberOfTasks", "schedule", "Programación (tareas)",
       attrs_fn=lambda d: {"tareas": d.get("tasks", []), "cambio": d.get("schedule_change")}),
)


async def async_setup_entry(
    hass: HomeAssistant, entry: RobConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(
        [RobSensor(coordinator, desc) for desc in SENSORS if desc.command in coordinator.supported]
        + [LastSeenSensor(coordinator), BleSignalSensor(coordinator), IncidentSensor(coordinator)]
    )


class BleSignalSensor(RobEntity, RestoreEntity, SensorEntity):
    """Intensidad con la que el receptor oye al robot (el último anuncio Bluetooth). Por debajo de unos −85 dBm la
    conexión se corta a menudo: sirve para colocar el receptor.

    Con el robot conectado y en la base apenas se anuncia, así que se recuerda el último valor medido y cuándo
    (atributo «medido»): nunca sale «no disponible», y se sobrevive a reinicios de HA."""

    _attr_device_class = SensorDeviceClass.SIGNAL_STRENGTH
    _attr_native_unit_of_measurement = "dBm"
    _attr_state_class = MEAS
    _attr_icon = "mdi:bluetooth"

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "ble_rssi", "Señal Bluetooth")
        self._last: tuple[int, datetime, str | None] | None = None  # (dBm, cuándo, receptor)
        self._hist: list[tuple[datetime, int]] = []  # una muestra cada ≥30 s, solo las últimas 24 h
        self._written = 0.0

    def _on_advert(self, info, _change) -> None:
        """Cada anuncio del robot (solo se oye cuando NO está conectado: fuera de la base o al reconectar).
        Solo escucha: no abre ni cierra ninguna conexión con el robot."""
        now = dt_util.utcnow()
        self._last = (info.rssi, now, info.source)
        self.coordinator.heard(info)
        if not self._hist or (now - self._hist[-1][0]).total_seconds() >= 30:
            self._hist.append((now, info.rssi))
            cut = now - timedelta(hours=24)
            while self._hist and (self._hist[0][0] < cut or len(self._hist) > 3000):
                self._hist.pop(0)
        if monotonic() - self._written >= 30:  # los anuncios llegan varios por segundo: HA no necesita tantos
            self._written = monotonic()
            self.async_write_ha_state()

    @callback
    def _refresh(self, _now: datetime | None = None) -> None:
        """HA solo llama a _on_advert cuando el anuncio CAMBIA: con el robot repitiendo siempre lo mismo, la señal se
        quedaba con la hora de hace medio día. Cada 10 min se mira el último que oyó, con SU hora."""
        info = bluetooth.async_last_service_info(self.hass, self.coordinator.address, connectable=False)
        if info is None:
            return
        when = dt_util.utcnow() - timedelta(seconds=max(0.0, monotonic() - info.time))
        if self._last and (when - self._last[1]).total_seconds() < 30:
            return  # nada nuevo desde la última
        self._last = (info.rssi, when, info.source)
        self._hist = [*self._hist[-2999:], (when, info.rssi)]
        if _now is not None:
            self.async_write_ha_state()

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(async_track_time_interval(self.hass, self._refresh, timedelta(minutes=10)))
        try:  # si algo falla aquí, solo se pierde el peor/mejor de 24 h: nunca debe tumbar los demás sensores
            self.async_on_remove(bluetooth.async_register_callback(
                self.hass, self._on_advert,
                bluetooth.BluetoothCallbackMatcher(address=self.coordinator.address, connectable=False),
                bluetooth.BluetoothScanningMode.PASSIVE))
        except Exception as err:  # noqa: BLE001
            LOGGER.warning("Señal Bluetooth: sin escucha de anuncios (%s)", err)
        old = await self.async_get_last_state()
        if old and old.state not in ("unknown", "unavailable"):
            try:
                self._last = (int(float(old.state)), datetime.fromisoformat(old.attributes["medido"]),
                              old.attributes.get("receptor"))
            except (KeyError, ValueError, TypeError):
                pass
        # el último anuncio que HA recuerde, con SU hora: ponerle la de ahora en cada lectura daba por recién medida una
        # señal de hace horas y escribía una fila en la base de datos cada minuto
        self._refresh()

    @property
    def available(self) -> bool:
        return self._last is not None

    @property
    def native_value(self) -> int | None:
        return self._last[0] if self._last else None

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        if not self._last:
            return None
        attrs: dict[str, Any] = {"medido": self._last[1].isoformat(), "receptor": self._last[2]}
        cut = dt_util.utcnow() - timedelta(hours=24)
        vals = [r for t, r in self._hist if t >= cut]
        if vals:  # peor/mejor de las últimas 24 h: el peor es el rincón del jardín donde más se corta
            attrs.update(peor_24h=min(vals), mejor_24h=max(vals), muestras_24h=len(vals))
        return attrs


class IncidentSensor(RobEntity, SensorEntity):
    """Caja negra: cómo estaba el robot cada vez que se paró por una avería (ver RobCoordinator._note_incident)."""

    _attr_icon = "mdi:airplane-search"
    _attr_entity_category = DIAG

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "last_incident", "Último incidente")

    def _list(self) -> list[dict[str, Any]]:
        return (self.coordinator.data or {}).get("incidents") or []

    @property
    def native_value(self) -> str:
        return _enum(ErrorCodes, self._list()[0]["codigo"], strict=False) if self._list() else "ninguno"

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {"incidentes": [
            {**i, "texto": (t := _enum(ErrorCodes, i["codigo"], strict=False)), "descripcion": texto(t)}
            for i in self._list()
        ]}


class LastSeenSensor(RobEntity, SensorEntity):
    """Último contacto con el robot. Siempre disponible: es justo lo que interesa cuando el robot no responde."""

    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_icon = "mdi:bluetooth-connect"

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "last_seen", "Última conexión")

    @property
    def available(self) -> bool:
        return True

    @property
    def native_value(self) -> datetime | None:
        return self.coordinator.last_seen

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        # contesta, pero ya no reconoce al receptor: ni esperar ni acercarlo lo arregla, hay que ir al robot con el PIN
        # «se_oye» en falso: está lejos, apagado o sin batería, y emparejarlo no sirve hasta que vuelva a oírse
        # «receptor_olvida»: su versión de ESPHome pierde la clave del robot; hasta actualizarlo, emparejar no dura
        return {"pide_emparejar": self.coordinator.wants_pairing, "se_oye": self.coordinator.in_reach,
                "receptor_olvida": self.coordinator.forgetful}


class RobSensor(RobEntity, SensorEntity):
    entity_description: RobSensorDescription

    def __init__(self, coordinator, description: RobSensorDescription) -> None:
        super().__init__(coordinator, description.key, description.name)
        self.entity_description = description

    @property
    def native_value(self) -> Any:
        data = self.coordinator.data or {}
        if self.entity_description.value_fn:
            return self.entity_description.value_fn(data)
        return data.get(self.entity_description.command)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        if self.entity_description.attrs_fn:
            return self.entity_description.attrs_fn(self.coordinator.data or {})
        return None
