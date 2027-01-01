"""Arreglos de la revisión: arranque con el robot lejos, valores desconocidos, PIN nuevo y diagnóstico sin datos personales."""

from __future__ import annotations

from unittest.mock import patch

import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.exceptions import HomeAssistantError
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from custom_components.mcculloch_rob.const import DOMAIN
from custom_components.mcculloch_rob.diagnostics import async_get_config_entry_diagnostics

from .test_integration import ADDRESS, ANSWERS, FakeMower, _setup, auto_enable, fake  # noqa: F401  (fixtures)


async def test_out_of_range_keeps_entities(hass: HomeAssistant, fake) -> None:
    """Conocido de antes y ahora lejos: las entidades existen (no disponibles) en vez de desaparecer."""
    entry = await _setup(hass)
    assert await hass.config_entries.async_unload(entry.entry_id)
    with patch("custom_components.mcculloch_rob.coordinator.bluetooth.async_ble_device_from_address", return_value=None):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        assert entry.state is ConfigEntryState.LOADED
        # el cortacésped (órdenes) no está; los datos muestran lo último que se supo, guardado en disco
        assert hass.states.get("lawn_mower.robot_cortacesped").state == "unavailable"
        assert hass.states.get("sensor.robot_cortacesped_bateria").state == "87"
        assert hass.states.get("sensor.robot_cortacesped_programacion_tareas").state not in ("unknown", "unavailable")


async def test_setup_does_not_wait_for_unreachable_robot(hass: HomeAssistant, fake) -> None:
    """Conocido de antes: el arranque no espera a la primera lectura (con el robot lejos tardaba 100 s y frenaba HA)."""
    import asyncio

    entry = await _setup(hass)
    assert await hass.config_entries.async_unload(entry.entry_id)
    never = asyncio.Event()

    async def hangs(self):
        await never.wait()

    with patch("custom_components.mcculloch_rob.coordinator.RobCoordinator._async_update_data", hangs):
        assert await asyncio.wait_for(hass.config_entries.async_setup(entry.entry_id), 5)
        assert entry.state is ConfigEntryState.LOADED
        assert hass.states.get("sensor.robot_cortacesped_bateria").state == "87"  # lo último guardado
        assert hass.states.get("lawn_mower.robot_cortacesped").state == "unavailable"  # sin órdenes a ciegas
        never.set()
        await hass.async_block_till_done(wait_background_tasks=True)


async def test_restart_closes_the_link(hass: HomeAssistant, fake) -> None:
    """Al reiniciar HA se suelta el robot: si no, el receptor se queda enganchado y tarda unos 15 min en volver."""
    from homeassistant.const import EVENT_HOMEASSISTANT_STOP

    entry = await _setup(hass)
    assert entry.runtime_data.mower.connected
    hass.bus.async_fire(EVENT_HOMEASSISTANT_STOP)
    await hass.async_block_till_done()
    assert not entry.runtime_data.mower.connected


async def test_last_seen_survives_out_of_range(hass: HomeAssistant, fake) -> None:
    """«Última conexión»: se rellena al hablar con el robot y sigue disponible aunque deje de responder."""
    entry = await _setup(hass)
    seen = hass.states.get("sensor.robot_cortacesped_ultima_conexion")
    assert seen is not None and seen.state not in ("unknown", "unavailable")
    with patch("custom_components.mcculloch_rob.coordinator.bluetooth.async_ble_device_from_address", return_value=None):
        entry.runtime_data.mower.connected = False
        await entry.runtime_data.async_refresh()
        await hass.async_block_till_done()
        assert hass.states.get("lawn_mower.robot_cortacesped").state == "unavailable"
        assert hass.states.get("sensor.robot_cortacesped_ultima_conexion").state == seen.state


async def test_unknown_state_code_does_not_break(hass: HomeAssistant, fake) -> None:
    old = ANSWERS["GetState"]
    ANSWERS["GetState"] = 99  # código que no está en el enum
    try:
        await _setup(hass)
        assert hass.states.get("sensor.robot_cortacesped_estado").state == "unknown"
        assert hass.states.get("sensor.robot_cortacesped_bateria").state == "87"
    finally:
        ANSWERS["GetState"] = old


async def test_not_available_clears_old_value(hass: HomeAssistant, fake) -> None:
    entry = await _setup(hass)
    assert hass.states.get("sensor.robot_cortacesped_proximo_arranque").state not in ("unknown", "unavailable")
    old = ANSWERS.pop("GetNextStartTime")
    try:
        await entry.runtime_data.async_refresh()
        await hass.async_block_till_done()
        assert hass.states.get("sensor.robot_cortacesped_proximo_arranque").state == "unknown"
    finally:
        ANSWERS["GetNextStartTime"] = old


async def test_reauth_updates_pin(hass: HomeAssistant, fake) -> None:
    entry = await _setup(hass)
    result = await entry.start_reauth_flow(hass)
    assert result["step_id"] == "reauth_confirm"
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"pin": "9999"})
    assert result["type"] is FlowResultType.FORM and result["errors"]["base"] == "invalid_auth"
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"pin": "1234"})
    assert result["type"] is FlowResultType.ABORT and result["reason"] == "reauth_successful"
    assert entry.data["pin"] == "1234"


async def test_one_pin_refusal_is_not_a_wrong_pin(hass: HomeAssistant, fake) -> None:
    """Con la señal floja, un «no» suelto no pide el PIN de nuevo (y deja de leer el robot); dos seguidos, sí."""
    from custom_components.mcculloch_rob.automower_ble.protocol import ResponseResult

    entry = await _setup(hass)
    coordinator = entry.runtime_data
    coordinator.mower.connected = False
    with patch.object(coordinator.mower, "connect", return_value=ResponseResult.INVALID_PIN):
        await coordinator.async_refresh()
        assert not coordinator.last_update_success and not list(entry.async_get_active_flows(hass, {"reauth"}))
        await coordinator.async_refresh()
        await hass.async_block_till_done()
        assert list(entry.async_get_active_flows(hass, {"reauth"}))


async def test_order_is_dropped_if_the_robot_takes_too_long(hass: HomeAssistant, fake) -> None:
    """La app deja de esperar a los 90 s: la orden no puede salir minutos después, con el robot ya dado por parado."""
    import asyncio

    import pytest

    from homeassistant.exceptions import HomeAssistantError

    entry = await _setup(hass)
    coordinator = entry.runtime_data
    coordinator.mower.sent.clear()
    with patch("custom_components.mcculloch_rob.coordinator.ORDER_WAIT", 0.05):
        async with coordinator.op_lock:  # el sondeo, intentando conectar
            with pytest.raises(HomeAssistantError, match="NO se ha mandado"):
                await hass.services.async_call("button", "press", {"entity_id": "button.robot_cortacesped_cortar_1_hora"}, blocking=True)
        # conectado, la orden no se corta a medias aunque tarde más que ese límite
        async def slow(hours=3.0):
            await asyncio.sleep(0.1)
            coordinator.mower.sent.append(("override", {"hours": hours}))
        with patch.object(coordinator.mower, "mower_override", slow):
            await hass.services.async_call("button", "press", {"entity_id": "button.robot_cortacesped_cortar_3_horas"}, blocking=True)
    assert [s for s in coordinator.mower.sent if s[0] == "override"] == [("override", {"hours": 3.0})]


async def test_half_open_link_is_closed(hass: HomeAssistant, fake) -> None:
    """Falla a mitad de la conexión (sin canal ni PIN): se cierra, no se da por conectada en el siguiente intento."""
    entry = await _setup(hass)
    coordinator = entry.runtime_data

    async def halfway(_device):
        coordinator.mower.connected = True
        raise TimeoutError

    coordinator.mower.connected = False
    with patch.object(coordinator.mower, "connect", halfway):
        await coordinator.async_refresh()
    assert not coordinator.last_update_success and not coordinator.mower.is_connected()


async def test_data_reaches_the_disk_while_connected(hass: HomeAssistant, fake) -> None:
    """HA vuelve a empezar la cuenta con cada petición de guardado: pedirlo «en 5 min» cada minuto no guardaba nunca."""
    entry = await _setup(hass)
    coordinator = entry.runtime_data
    coordinator._saved = None
    with (
        patch.object(coordinator._store, "async_delay_save") as save,
        patch("custom_components.mcculloch_rob.coordinator.monotonic") as clock,
    ):
        for minute in range(11):
            clock.return_value = 1e6 + minute * 60
            await coordinator.async_refresh()
        assert save.call_count == 3  # al empezar, a los 5 y a los 10 min
        assert all(call.args[1] <= 10 for call in save.call_args_list)


async def test_failed_slow_read_keeps_messages(hass: HomeAssistant, fake) -> None:
    from custom_components.mcculloch_rob.automower_ble.protocol import ResponseResult

    from .test_integration import FakeMower

    entry = await _setup(hass)
    coordinator = entry.runtime_data
    before = coordinator.data["messages"]
    assert before
    real = FakeMower.command_response

    async def lost(self, name, warn_on_error=True, **kwargs):
        if name == "GetMessage":
            self.connected = False
            return ResponseResult.UNKNOWN_ERROR, None
        return await real(self, name, warn_on_error, **kwargs)

    coordinator.force_slow()
    with patch.object(FakeMower, "command_response", lost):
        await coordinator.async_refresh()
    assert coordinator.last_update_success and coordinator.data["messages"] == before


@pytest.mark.parametrize("newest_first", [True, False])
async def test_reads_the_newest_messages(hass: HomeAssistant, fake, newest_first: bool) -> None:
    """Con la memoria llena (50) se leían los 10 más viejos. Vale para los dos órdenes, y no relee si no hay uno nuevo."""
    from custom_components.mcculloch_rob.automower_ble.protocol import ResponseResult

    from .test_integration import FakeMower

    real, now, asked = FakeMower.command_response, 1_800_000_000, []

    async def full(self, name, warn_on_error=True, **kwargs):
        if name == "GetNumberOfMessages":
            return ResponseResult.OK, 50
        if name == "GetMessage":
            asked.append(i := kwargs["messageId"])
            age = i if newest_first else 49 - i
            return ResponseResult.OK, {"time": now - 3600 * age, "code": 13, "severity": 2}
        return await real(self, name, warn_on_error, **kwargs)

    with patch.object(FakeMower, "command_response", full):
        coordinator = (await _setup(hass)).runtime_data
        assert [m["time"] for m in coordinator.data["messages"]] == [now - 3600 * k for k in range(25)]
        asked.clear()
        coordinator.force_slow()
        await coordinator.async_refresh()
        assert sorted(asked) == [0, 49]
        now += 1800  # uno nuevo
        coordinator.force_slow()
        await coordinator.async_refresh()
        assert coordinator.data["messages"][0]["time"] == now and len(coordinator.data["messages"]) == 25


async def test_waits_for_the_paired_receiver(hass: HomeAssistant, fake) -> None:
    """El receptor bueno se queda sordo un rato: no se conecta por el lejano, que no está emparejado, hasta pasados 15 min."""
    from types import SimpleNamespace

    entry = await _setup(hass)
    coordinator = entry.runtime_data
    mod = "custom_components.mcculloch_rob.coordinator."

    async def tries(good: str | None, *heard: tuple[str, int]) -> bool:
        """¿Llega a intentar la conexión?"""
        coordinator.mower.connected, coordinator._good_source = False, good
        paths = [SimpleNamespace(scanner=SimpleNamespace(source=s, name=s), advertisement=SimpleNamespace(rssi=r)) for s, r in heard]
        with (
            patch(mod + "bluetooth.async_scanner_devices_by_address", return_value=paths),
            patch.object(coordinator.mower, "connect", side_effect=TimeoutError) as connect,
        ):
            await coordinator.async_refresh()
        return connect.called

    assert await tries("CERCA", ("CERCA", -90), ("LEJOS", -100))
    assert not await tries("CERCA", ("LEJOS", -97))
    assert not await tries("CERCA", ("CERCA", -99), ("LEJOS", -97))
    assert await tries("CERCA", ("LEJOS", -70))  # lo oye bien: se ha movido el receptor
    assert not await tries(None, ("LEJOS", -100))  # sin emparejar aún, el que casi no lo oye no sirve
    assert await tries(None, ("CERCA", -88), ("LEJOS", -100))
    assert not await tries("CERCA", ("LEJOS", -97))
    coordinator._stray_since -= 1000
    assert await tries("CERCA", ("LEJOS", -97))  # el bueno no vuelve: se prueba con lo que hay
    with patch(mod + "bluetooth.async_scanner_count", return_value=1):
        coordinator._stray_since = None
        assert await tries(None, ("UNICO", -100))


async def test_says_when_it_wants_pairing(hass: HomeAssistant, fake) -> None:
    """«Pide emparejarse» solo si lo dice al receptor de siempre; se quita al conectar y prueba en cuanto cambia su anuncio."""
    from types import SimpleNamespace
    from unittest.mock import AsyncMock

    from custom_components.mcculloch_rob.automower_ble.protocol import ResponseResult

    entry = await _setup(hass)
    coordinator = entry.runtime_data
    coordinator._good_source = "CERCA"

    async def refused(source: str) -> bool:
        coordinator.mower.connected, coordinator.mower.source = False, source
        with patch.object(coordinator.mower, "connect", return_value=ResponseResult.NOT_ALLOWED):
            await coordinator.async_refresh()
        await hass.async_block_till_done()
        return hass.states.get("sensor.robot_cortacesped_ultima_conexion").attributes["pide_emparejar"]

    assert not await refused("LEJOS")
    assert not await refused("CERCA")  # a la primera, no: puede ser pasajero
    coordinator._no_since, coordinator._noes = -1e9, 99  # lleva mucho rechazando
    assert await refused("CERCA")
    assert coordinator._stored()["wants_pairing"] and coordinator._stored()["source"] == "CERCA"
    with patch.object(coordinator, "async_request_refresh", AsyncMock()) as ask:
        for payload in (b"a", b"a", b"b", b"c"):  # igual, igual, cambia (prueba) y otra vez enseguida (no insiste)
            coordinator.heard(SimpleNamespace(manufacturer_data={1062: payload}))
        coordinator.heard(SimpleNamespace(manufacturer_data={}))
        await hass.async_block_till_done()
        assert ask.await_count == 1
    await coordinator.async_refresh()
    await hass.async_block_till_done()
    assert coordinator.last_update_success
    assert not hass.states.get("sensor.robot_cortacesped_ultima_conexion").attributes["pide_emparejar"]


async def test_connect_now_button(hass: HomeAssistant, fake) -> None:
    """«Conectar ahora»: vale sin conexión, dice el motivo si no puede, y el aviso de Reparaciones va y viene con él."""
    import pytest

    from homeassistant.exceptions import HomeAssistantError
    from homeassistant.helpers import issue_registry as ir

    from custom_components.mcculloch_rob.automower_ble.protocol import ResponseResult

    entry = await _setup(hass)
    coordinator = entry.runtime_data
    button, issue = "button.robot_cortacesped_conectar_ahora", (DOMAIN, f"wants_pairing_{entry.entry_id}")

    async def press() -> None:
        await hass.services.async_call("button", "press", {"entity_id": button}, blocking=True)
        await hass.async_block_till_done()

    coordinator.mower.connected = False
    coordinator._no_since, coordinator._noes = -1e9, 99  # lleva mucho rechazando
    with patch.object(coordinator.mower, "connect", return_value=ResponseResult.NOT_ALLOWED):
        await coordinator.async_refresh()
        await hass.async_block_till_done()
        assert hass.states.get("lawn_mower.robot_cortacesped").state == "unavailable"
        assert hass.states.get(button).state != "unavailable"
        with pytest.raises(HomeAssistantError, match="no reconoce al receptor"):
            await press()
    assert ir.async_get(hass).async_get_issue(*issue)
    coordinator.mower.sent.clear()
    await press()
    assert hass.states.get("lawn_mower.robot_cortacesped").state != "unavailable"
    assert not ir.async_get(hass).async_get_issue(*issue)
    assert not [s for s in coordinator.mower.sent if not s[0].startswith(("Get", "Is"))]  # conectar no mueve nada


async def test_knows_if_the_robot_is_heard(hass: HomeAssistant, fake) -> None:
    """«Se oye» cambia aunque un fallo siga a otro, y «pide emparejarse» se guarda en disco sin haber conectado."""
    from custom_components.mcculloch_rob.automower_ble.protocol import ResponseResult

    entry = await _setup(hass)
    coordinator = entry.runtime_data

    def attrs() -> dict:
        return hass.states.get("sensor.robot_cortacesped_ultima_conexion").attributes

    assert attrs()["se_oye"] is True
    coordinator.mower.connected = False
    coordinator._no_since, coordinator._noes = -1e9, 99  # lleva mucho rechazando
    with patch.object(coordinator.mower, "connect", return_value=ResponseResult.NOT_ALLOWED):
        with patch.object(coordinator._store, "async_delay_save") as save:
            await coordinator.async_refresh()
        assert attrs()["pide_emparejar"] and attrs()["se_oye"]
        assert save.call_args.args[0]()["wants_pairing"] is True
        with patch("custom_components.mcculloch_rob.coordinator.bluetooth.async_ble_device_from_address", return_value=None):
            await coordinator.async_refresh()
            assert attrs()["se_oye"] is False
        await coordinator.async_refresh()
        assert attrs()["se_oye"] is True


async def test_signal_is_refreshed_without_changes(hass: HomeAssistant, fake) -> None:
    """El robot repite siempre el mismo anuncio y HA no avisa: la señal se mira cada 10 min, con la hora en que se oyó."""
    from datetime import datetime, timedelta
    from time import monotonic
    from types import SimpleNamespace

    from pytest_homeassistant_custom_component.common import async_fire_time_changed

    from homeassistant.util import dt as dt_util

    info = SimpleNamespace(rssi=-90, time=monotonic() - 900, source="CERCA", manufacturer_data={})
    with patch("custom_components.mcculloch_rob.sensor.bluetooth.async_last_service_info", return_value=info):
        await _setup(hass)
        assert hass.states.get("sensor.robot_cortacesped_senal_bluetooth").state == "-90"
        info.rssi, info.time = -71, monotonic() - 120
        async_fire_time_changed(hass, dt_util.utcnow() + timedelta(minutes=10, seconds=1))
        await hass.async_block_till_done()
    state = hass.states.get("sensor.robot_cortacesped_senal_bluetooth")
    assert state.state == "-71" and state.attributes["receptor"] == "CERCA"
    assert 110 < (dt_util.utcnow() - datetime.fromisoformat(state.attributes["medido"])).total_seconds() < 180


async def test_diagnostics_hide_identity(hass: HomeAssistant, fake) -> None:
    entry = await _setup(hass)
    diag = await async_get_config_entry_diagnostics(hass, entry)
    text = str(diag)
    assert ADDRESS not in text and "123456" not in text and "'client_id': 99" not in text
    assert diag["data"]["GetBatteryLevel"] == 87  # lo útil sigue ahí
    assert DOMAIN  # import usado


async def test_switch_bluetooth_cut_is_clear_error(hass: HomeAssistant, fake) -> None:
    """Un corte de Bluetooth al cambiar un ajuste sale como mensaje claro de HA, no como traza de bleak."""
    import pytest
    from bleak import BleakError

    from homeassistant.exceptions import HomeAssistantError

    from .test_integration import FakeMower

    await _setup(hass)

    async def cut(self, name, warn_on_error=True, **kwargs):
        raise BleakError("corte")

    with patch.object(FakeMower, "command_response", cut), pytest.raises(HomeAssistantError, match="Bluetooth"):
        await hass.services.async_call("switch", "turn_on", {"entity_id": "switch.robot_cortacesped_modo_eco"}, blocking=True)


async def test_config_flow_allows_typing_the_mac_when_another_mower_is_found(hass: HomeAssistant, fake) -> None:
    """Con otro robot detectado el campo no es un desplegable cerrado: se puede escribir la MAC del que no anuncia."""
    from types import SimpleNamespace

    from custom_components.mcculloch_rob.const import SERVICE_UUID

    otro = SimpleNamespace(address="AA:BB:CC:DD:EE:01", name="Otro", rssi=-70, service_uuids=[SERVICE_UUID])
    with patch("custom_components.mcculloch_rob.config_flow.bluetooth.async_discovered_service_info", return_value=[otro]):
        result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    assert result["type"] is FlowResultType.FORM and result["description_placeholders"] == {"count": "1"}
    schema = result["data_schema"]
    assert schema({"address": "AA:BB:CC:DD:EE:01"}) == {"address": "AA:BB:CC:DD:EE:01"}  # el detectado
    assert schema({"address": ADDRESS}) == {"address": ADDRESS}  # y una MAC escrita a mano que no está en la lista


async def test_pairing_survives_odd_model_reply(hass: HomeAssistant, fake) -> None:
    """Un robot que contesta algo raro al pedir el modelo no rompe el alta con «error desconocido»."""
    from .test_integration import FakeMower

    async def odd(self):
        raise ValueError("respuesta rara")

    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"address": ADDRESS})
    with patch.object(FakeMower, "get_model", odd):
        result = await hass.config_entries.flow.async_configure(result["flow_id"], {"pin": "1234"})
    assert result["type"] is FlowResultType.FORM and result["errors"] == {"base": "cannot_connect"}


async def test_refused_connection_backs_off(hass: HomeAssistant, fake) -> None:
    """A la vista pero sin aceptar la conexión: se insiste seguido y luego se espacia; al perderlo o conectar, de cero."""
    from bleak.exc import BleakError

    entry = await _setup(hass)
    coordinator = entry.runtime_data
    seconds = []
    with patch.object(coordinator.mower, "connect", side_effect=BleakError("rechazada")):
        coordinator.mower.connected = False
        for _ in range(12):
            await coordinator.async_refresh()
            seconds.append(coordinator.update_interval.total_seconds())
        assert seconds == [10] * 6 + [20, 40, 80, 90, 90, 90]
        with patch("custom_components.mcculloch_rob.coordinator.bluetooth.async_ble_device_from_address", return_value=None):
            await coordinator.async_refresh()
        assert coordinator.update_interval.total_seconds() == 10
    await coordinator.async_refresh()
    assert coordinator.last_update_success and coordinator.update_interval.total_seconds() == 60


async def test_a_passing_rejection_does_not_lose_the_pairing(hass: HomeAssistant, fake) -> None:
    """25/12: corte en la base, un «no autorizado» y el emparejamiento bueno borrado. Solo se borra pulsando «Conectar ahora»."""
    from custom_components.mcculloch_rob.automower_ble.protocol import ResponseResult

    coordinator = (await _setup(hass)).runtime_data
    mod = "custom_components.mcculloch_rob.coordinator."

    async def noes(minutes: int, times: int) -> bool:
        """¿Pide ir al robot tras un rato así de largo con tantos rechazos? Borrar, nunca."""
        await coordinator.async_refresh()
        assert coordinator.last_update_success and coordinator._noes == 0 and not coordinator.wants_pairing
        coordinator.mower.connected = False
        clock = 1e6
        with (
            patch.object(coordinator, "_unpair_proxy") as unpair,
            patch.object(coordinator.mower, "connect", return_value=ResponseResult.NOT_ALLOWED),
            patch(mod + "monotonic", side_effect=lambda: clock),
        ):
            for k in range(times):
                clock = 1e6 + minutes * 60 * k / max(1, times - 1)
                await coordinator.async_refresh()
                assert coordinator.mower.may_unpair is False
            assert not unpair.called
            return coordinator.wants_pairing

    assert not await noes(1, 1)
    assert not await noes(30, 40)  # muchos, pero poco rato: el receptor aún se está reiniciando
    assert not await noes(300, 5)  # mucho rato, pero casi sin oírlo
    assert await noes(45, 15)
    assert await noes(3000, 60)  # ni en dos días

    coordinator.mower.connected = False
    coordinator._set_wants_pairing(True)
    allowed = []

    async def connect(*_args, **_kwargs):
        allowed.append(coordinator.mower.may_unpair)
        return ResponseResult.NOT_ALLOWED

    with patch.object(coordinator, "_unpair_proxy") as unpair, patch.object(coordinator.mower, "connect", connect):
        for key, wipes in (("sondear_comandos", 0), ("conectar_ahora", 1)):
            with pytest.raises(HomeAssistantError):
                await hass.services.async_call("button", "press", {"entity_id": f"button.robot_cortacesped_{key}"}, blocking=True)
            assert unpair.call_count == wipes and not coordinator.pairing_by_hand
        assert allowed.count(True) == 1 and len(allowed) > 2  # reintenta, pero sin volver a borrar


async def test_rejection_keeps_the_pairing_of_the_other_proxy(hass: HomeAssistant, fake) -> None:
    """Dos receptores: el «no» a uno no borra el emparejamiento del otro, y un corte de señal no borra ninguno."""
    from types import SimpleNamespace
    from unittest.mock import AsyncMock

    from custom_components.mcculloch_rob.automower_ble.protocol import ResponseResult

    entry = await _setup(hass)
    coordinator = entry.runtime_data

    def proxy(name: str, bt: str, mac: str) -> SimpleNamespace:
        return SimpleNamespace(entry_id=name, title=name, runtime_data=SimpleNamespace(
            client=SimpleNamespace(bluetooth_device_unpair=AsyncMock()),
            device_info=SimpleNamespace(bluetooth_mac_address=bt, mac_address=mac)))

    near = proxy("cerca", "aa:00:00:00:00:02", "AA:00:00:00:00:00")
    far = proxy("lejos", "", "BB:00:00:00:00:00")

    async def wiped(result: ResponseResult, source: str | None, by_hand: bool = True) -> tuple[int, int]:
        coordinator.mower.connected, coordinator.mower.source = False, source
        with (
            patch.object(hass.config_entries, "async_entries", return_value=[near, far]),
            patch.object(coordinator.mower, "connect", return_value=result),
        ):
            coordinator.pairing_by_hand = by_hand
            await coordinator.async_refresh()
        return tuple(p.runtime_data.client.bluetooth_device_unpair.await_count for p in (near, far))

    assert await wiped(ResponseResult.UNKNOWN_ERROR, "BB:00:00:00:00:00") == (0, 0)  # un corte
    assert await wiped(ResponseResult.NOT_ALLOWED, "AA:00:00:00:00:02") == (0, 0)  # el primer «no» puede ser pasajero
    coordinator._no_since, coordinator._noes = -1e9, 99  # lleva mucho rechazando
    assert await wiped(ResponseResult.NOT_ALLOWED, "AA:00:00:00:00:02", by_hand=False) == (0, 0)  # solo, nunca
    assert await wiped(ResponseResult.NOT_ALLOWED, None) == (0, 0)  # un «no» sin saber a cuál
    assert await wiped(ResponseResult.NOT_ALLOWED, "BB:00:00:00:00:00") == (0, 1)
    assert await wiped(ResponseResult.NOT_ALLOWED, "BB:00:00:00:00:00") == (0, 1)  # no en cada intento
    assert await wiped(ResponseResult.NOT_ALLOWED, "AA:00:00:00:00:02") == (1, 1)


async def test_order_after_a_silent_cut_reconnects(hass: HomeAssistant, fake) -> None:
    """El enlace se cae entre dos lecturas: la orden reconecta y sale (HA la descartaba sin decir nada)."""
    mower = (await _setup(hass)).runtime_data.mower
    mower.connected = False
    with patch.object(mower, "mower_park", wraps=mower.mower_park) as park:
        await hass.services.async_call("lawn_mower", "dock", {"entity_id": "lawn_mower.robot_cortacesped"}, blocking=True)
    assert park.called and mower.connected


async def test_lost_answer_is_not_a_refusal(hass: HomeAssistant, fake) -> None:
    """Se corta tras mandar la orden: puede haber llegado; no se dice que el robot respondió que no."""
    from custom_components.mcculloch_rob.automower_ble.protocol import ResponseResult

    mower = (await _setup(hass)).runtime_data.mower

    async def cut():
        mower.connected = False
        return ResponseResult.UNKNOWN_ERROR

    with patch.object(mower, "mower_pause", cut), pytest.raises(HomeAssistantError, match="puede que la orden haya llegado"):
        await hass.services.async_call("lawn_mower", "pause", {"entity_id": "lawn_mower.robot_cortacesped"}, blocking=True)


async def test_no_reconnection_while_stopping(hass: HomeAssistant, fake) -> None:
    """Una orden a medias no vuelve a ocupar el robot con HA ya cerrándose."""
    from homeassistant.helpers.update_coordinator import UpdateFailed

    coordinator = (await _setup(hass)).runtime_data
    await coordinator.async_shutdown()
    with pytest.raises(UpdateFailed):
        await coordinator.ensure_connected()
    assert not coordinator.mower.connected


async def test_new_pin_never_wipes_the_pairing(hass: HomeAssistant, fake) -> None:
    """Escribir el PIN otra vez no da permiso para borrar el emparejamiento."""
    entry = await _setup(hass)
    seen = []
    connect = FakeMower.connect

    async def spy(self, device):
        seen.append(self.may_unpair)
        return await connect(self, device)

    result = await entry.start_reauth_flow(hass)
    with patch.object(FakeMower, "connect", spy):
        await hass.config_entries.flow.async_configure(result["flow_id"], {"pin": "9999"})
    assert seen == [False]


async def test_warns_about_a_receiver_that_forgets_the_key(hass: HomeAssistant, fake) -> None:
    """ESPHome 2026.10 pierde la clave al reconectar: se avisa del receptor de siempre, no de otros, y se quita al actualizarlo."""
    from types import SimpleNamespace

    from homeassistant.helpers import issue_registry as ir

    entry = await _setup(hass)
    coordinator = entry.runtime_data
    coordinator._good_source = "AA:00:00:00:00:02"

    async def warned(version: str | None, mac: str = "aa:00:00:00:00:02", linked: bool = True) -> bool:
        proxy = SimpleNamespace(runtime_data=SimpleNamespace(
            device_info=SimpleNamespace(bluetooth_mac_address=mac, mac_address="", esphome_version=version)))
        coordinator.mower.connected = linked
        with (
            patch.object(hass.config_entries, "async_entries", return_value=[SimpleNamespace(), proxy]),
            patch.object(coordinator.mower, "connect", side_effect=TimeoutError),
        ):
            await coordinator.async_refresh()
            await hass.async_block_till_done()
        shown = hass.states.get("sensor.robot_cortacesped_ultima_conexion").attributes["receptor_olvida"]
        issue = ir.async_get(hass).async_get_issue(DOMAIN, f"forgetful_proxy_{entry.entry_id}")
        assert bool(shown) == bool(issue)
        return bool(issue)

    assert await warned("2026.10.2")
    assert not await warned("2026.12.3")
    assert not await warned("2026.10.2", "bb:00:00:00:00:02")
    assert not await warned(None)
    for version in ("2026.10.2", "2026.10.2", "2026.12.3"):  # sin conexión: un fallo repetido no refresca solo los sensores
        assert await warned(version, linked=False) == (version == "2026.10.2")


async def test_a_refused_pairing_keeps_the_saved_key(hass: HomeAssistant, fake) -> None:
    """Con «emparejamiento no admitido», ni pulsando «Conectar ahora» se borra lo que el receptor tenga guardado."""
    from custom_components.mcculloch_rob.automower_ble.protocol import ResponseResult

    coordinator = (await _setup(hass)).runtime_data
    for refused in (True, False):
        coordinator.mower.connected, coordinator.mower.pair_refused = False, refused
        coordinator.wants_pairing = coordinator.pairing_by_hand = True
        with (
            patch.object(coordinator, "_unpair_proxy") as unpair,
            patch.object(coordinator.mower, "connect", return_value=ResponseResult.NOT_ALLOWED),
        ):
            await coordinator.async_refresh()
        assert unpair.called is not refused
