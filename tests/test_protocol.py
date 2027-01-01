"""El protocolo de verdad (Mower y BLEClient) contra un robot simulado al otro lado del Bluetooth."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
import contextlib
from types import SimpleNamespace
from unittest.mock import patch

from bleak.exc import BleakError
import pytest

from custom_components.mcculloch_rob.automower_ble import mower as mower_mod, protocol
from custom_components.mcculloch_rob.automower_ble.protocol import (
    GARDENA_READ_CHAR,
    GARDENA_WRITE_CHAR,
    ModeOfOperation,
    MowerActivity,
    MowerState,
    ResponseResult,
)

CHANNEL = 99
real_sleep = asyncio.sleep


class Robot:
    """Contesta a cada comando con lo que diga `answers` (resultado, datos); None = se queda callado."""

    def __init__(self) -> None:
        self.answers: dict[str, tuple[int, bytes] | None] = {}
        self.sent: list[str] = []
        self.before: Callable[[str], None] = lambda name: None  # algo que pasa justo antes de contestar
        self.names: dict[tuple[int, int], str] = {}
        self.buffer = bytearray()
        self.clients: list[Client] = []

    def frame(self, name: str, result: int = 0, data: bytes = b"") -> bytearray:
        major, minor = next(k for k, v in self.names.items() if v == name)
        head = bytearray((0x02, 0xFD, 0, 0, *CHANNEL.to_bytes(4, "little"), 1, 0, 1, 0xAF, *major.to_bytes(2, "little"), minor, 0,
                          result, *len(data).to_bytes(2, "little"), *data))
        head[2] = len(head) - 2
        head[9] = protocol.crc(head, 1, 8)
        return head + bytes((protocol.crc(head, 1, len(head) - 1), 3))


class Client:
    def __init__(self, robot: Robot) -> None:
        self.robot, self.is_connected, self.notify = robot, True, None
        self._backend = SimpleNamespace(_source=None, _mtu_size=None)
        self.services = [SimpleNamespace(characteristics=[SimpleNamespace(uuid=u, properties=[]) for u in (GARDENA_WRITE_CHAR, GARDENA_READ_CHAR)])]
        robot.clients.append(self)

    async def pair(self) -> None:
        await asyncio.sleep(0)

    async def disconnect(self) -> None:
        self.is_connected = False

    async def start_notify(self, _char, handler) -> None:
        self.notify = handler

    async def write_gatt_char(self, char, chunk, response=False) -> None:
        if char is None or not self.is_connected:
            raise BleakError("Not connected")
        robot = self.robot
        robot.buffer += chunk
        if len(robot.buffer) < 4 or len(robot.buffer) < robot.buffer[2] + 4:
            return
        request, robot.buffer = robot.buffer, bytearray()
        if request[10] != 0 or request[11] != 0xAF:  # apertura de canal y saludo
            await self.notify(None, bytearray((2, 0xFD, 1, 0, 3)))
            return
        name = robot.names[int.from_bytes(request[12:14], "little"), request[14]]
        robot.sent.append(name)
        robot.before(name)
        answer = robot.answers.get(name, (0, b""))
        if answer is not None and self.is_connected:
            await self.notify(None, robot.frame(name, *answer))


@contextlib.asynccontextmanager
async def linked(pin: int | None = None):
    """Un Mower listo para conectar con el robot simulado, con las esperas acortadas."""
    robot, mower = Robot(), mower_mod.Mower(CHANNEL, "AA:BB:CC:DD:EE:FF", pin)
    robot.names = {(v["major"], v["minor"]): k for k, v in reversed((await mower.get_protocol()).items())}

    async def establish(*_args, **_kwargs):
        return Client(robot)

    async def wait_for(awaitable, timeout):
        return await real_wait_for(awaitable, timeout / 100)

    real_wait_for = asyncio.wait_for
    with (
        patch.object(protocol, "establish_connection", establish),
        patch.object(asyncio, "sleep", lambda s: real_sleep(s / 100)),
        patch.object(asyncio, "wait_for", wait_for),
    ):
        try:
            yield mower, robot
        finally:
            await mower.disconnect()


DEVICE = SimpleNamespace(name="robot")
OK = ResponseResult.OK
STOPPED, PAUSED, IN_OPERATION = (bytes((s.value,)) for s in (MowerState.STOPPED, MowerState.PAUSED, MowerState.IN_OPERATION))


async def test_pause_is_not_assumed() -> None:
    async with linked() as (mower, robot):
        assert await mower.connect(DEVICE) is OK
        assert await mower.mower_pause() is OK
        # dice que no y sigue cortando: es un fallo, no «en pausa»
        robot.answers = {"Pause": (5, b""), "GetState": (0, IN_OPERATION)}
        assert await mower.mower_pause() is ResponseResult.NOT_ALLOWED
        # contesta con error pero se paró de verdad (pasa en algunos modelos)
        robot.answers = {"Pause": (1, b""), "GetState": (0, PAUSED)}
        assert await mower.mower_pause() is OK
        robot.answers = {"Pause": None}
        assert await mower.mower_pause() is ResponseResult.UNKNOWN_ERROR


async def test_resume_checks_that_it_moves() -> None:
    async with linked() as (mower, robot):
        await mower.connect(DEVICE)
        moving = bytes((MowerActivity.MOWING.value,))
        robot.answers = {"StartTrigger": (1, b""), "GetState": (0, IN_OPERATION), "GetActivity": (0, moving)}
        assert await mower.mower_resume() is OK
        robot.answers["GetState"] = (0, STOPPED)
        assert await mower.mower_resume() is ResponseResult.UNKNOWN_ERROR


async def test_old_keep_alive_does_not_break_the_new_link() -> None:
    """El robot corta y se vuelve a conectar justo cuando le toca despertar al «mantener vivo» de antes."""
    async with linked() as (mower, robot):
        await mower.connect(DEVICE)
        for _ in range(5):
            robot.clients[-1].is_connected = False
            await real_sleep(0.03)
            mower.SETUP_DELAY = 20  # la conexión dura más que el ritmo del «mantener vivo» (15)
            sent = len(robot.sent)
            assert await mower.connect(DEVICE) is OK
            assert mower.is_connected()
            assert "KeepAlive" not in robot.sent[sent:-1]
        assert len(robot.clients) == 6  # ninguna se cayó y hubo que repetirla


async def test_late_reply_is_not_taken_for_this_one() -> None:
    async with linked() as (mower, robot):
        await mower.connect(DEVICE)

        def stray(name: str) -> None:
            if name == "SetMode":
                mower.queue.put_nowait(robot.frame("GetBatteryLevel", 0, b"\x57"))

        robot.before, robot.answers = stray, {"SetMode": (5, b"")}
        result, _ = await mower.command_response("SetMode", mode=ModeOfOperation.HOME)
        assert result is ResponseResult.NOT_ALLOWED


async def test_cut_in_the_middle_is_a_bluetooth_error() -> None:
    """Sin respuesta a un paso de una orden: corte claro en el siguiente, no «NoneType has no attribute…»."""
    async with linked() as (mower, robot):
        await mower.connect(DEVICE)
        robot.answers = {"ClearOverride": None}
        with pytest.raises(BleakError):
            await mower.mower_override(3.0)
        assert "SetOverrideMow" not in robot.sent


async def test_wrong_pin_only_when_the_robot_says_so() -> None:
    async with linked(1234) as (mower, robot):
        robot.answers = {"EnterOperatorPin": (1, b"")}
        assert await mower.connect(DEVICE) is ResponseResult.INVALID_PIN
        await mower.disconnect()
        # llega otra trama con error y la del PIN se pierde: no dice nada del PIN
        robot.answers = {"EnterOperatorPin": None}
        robot.before = lambda name: mower.queue.put_nowait(robot.frame("GetBatteryLevel", 1))
        assert await mower.connect(DEVICE) is ResponseResult.UNKNOWN_ERROR


async def test_cancelling_an_order_is_not_swallowed() -> None:
    async with linked() as (mower, robot):
        await mower.connect(DEVICE)
        robot.answers = {"GetState": None}
        task = asyncio.create_task(mower.command_response("GetState"))
        await real_sleep(0.02)
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task


@pytest.mark.parametrize("may_unpair", [False, True])
async def test_rejection_only_unpairs_when_allowed(may_unpair: bool) -> None:
    """«Insufficient authorization» puede ser pasajero: el emparejamiento solo se borra si HA ya lo da por perdido."""
    wiped = []

    async def unpair(self) -> None:
        wiped.append(1)

    async def refuse(self, _char, _handler) -> None:
        raise BleakError("Insufficient authorization")

    async with linked() as (mower, _robot):
        mower.may_unpair = may_unpair
        with patch.object(Client, "start_notify", refuse), patch.object(Client, "unpair", unpair, create=True):
            assert await mower.connect(DEVICE) is ResponseResult.NOT_ALLOWED
        assert not mower.is_connected() and len(wiped) == may_unpair


@pytest.mark.parametrize("may_unpair", [False, True])
async def test_a_refused_pairing_is_not_tried_again_on_the_same_link(may_unpair: bool) -> None:
    """Error 82 = el receptor no tiene la clave a mano y el robot no está en modo emparejar. Repetirlo ahí acababa en un corte
    a medias, y con él el ESP32 borraba también la clave guardada: había que ir al teclado del robot."""
    tries, wiped = [], []

    async def pair(self) -> None:
        tries.append(1)
        raise BleakError("Pairing failed due to error: 82")

    async def unpair(self) -> None:
        wiped.append(1)

    async def refuse(self, _char, _handler) -> None:
        raise BleakError("Insufficient authorization")

    async with linked() as (mower, _robot):
        mower.may_unpair = may_unpair
        with (
            patch.object(Client, "pair", pair),
            patch.object(Client, "start_notify", refuse),
            patch.object(Client, "unpair", unpair, create=True),
        ):
            assert await mower.connect(DEVICE) is ResponseResult.NOT_ALLOWED
        assert len(tries) == 1 and not wiped and mower.pair_refused and not mower.is_connected()
        assert await mower.connect(DEVICE) is OK and not mower.pair_refused  # con la clave de vuelta, normal
