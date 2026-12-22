"""Ajustes del robot con valor numérico."""

from __future__ import annotations

from typing import Any

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.const import EntityCategory, UnitOfLength
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import RobConfigEntry
from .automower_ble.protocol import ResponseResult
from .entity import LiveEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: RobConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    if "GetDrivePastWire" in entry.runtime_data.supported:
        async_add_entities([DrivePastWire(entry.runtime_data)])


class DrivePastWire(LiveEntity, NumberEntity):
    """Cuánto pasa el morro por encima del cable antes de dar la vuelta. El robot lo guarda en milímetros; el menú
    de estos chasis deja de 20 a 40 cm (32 de fábrica). Menos = no llega a bordillos o desniveles tras el cable."""

    _attr_entity_category = EntityCategory.CONFIG
    _attr_icon = "mdi:border-outside"
    _attr_mode = NumberMode.BOX
    _attr_native_min_value = 20
    _attr_native_max_value = 40
    _attr_native_step = 1
    _attr_native_unit_of_measurement = UnitOfLength.CENTIMETERS

    def __init__(self, coordinator) -> None:
        super().__init__(coordinator, "drive_past_wire_set", "Pasar el cable")

    @property
    def native_value(self) -> float | None:
        mm = (self.coordinator.data or {}).get("GetDrivePastWire")
        return None if mm is None else mm / 10

    async def async_set_native_value(self, value: float) -> None:
        async def apply() -> tuple[ResponseResult, Any]:
            result, _ = await self.coordinator.read("SetDrivePastWire", distance=round(value * 10))
            if result is not ResponseResult.OK:
                raise HomeAssistantError(f"El robot rechazó el cambio: {result.name}")
            return await self.coordinator.read("GetDrivePastWire")

        result, mm = await self.coordinator.command(apply)
        if result is ResponseResult.OK and self.coordinator.data is not None:
            self.coordinator.data["GetDrivePastWire"] = mm  # lo que ha quedado grabado de verdad, no lo pedido
        self.async_write_ha_state()
