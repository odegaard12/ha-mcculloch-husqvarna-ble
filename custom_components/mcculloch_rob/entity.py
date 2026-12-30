"""Entidad base."""

from __future__ import annotations

from homeassistant.helpers.device_registry import CONNECTION_BLUETOOTH, DeviceInfo, format_mac
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import RobCoordinator


class RobEntity(CoordinatorEntity[RobCoordinator]):
    _attr_has_entity_name = True
    # Los nombres de las entidades van en español FIJO a propósito (no en las traducciones): el id de cada entidad sale
    # de su nombre (sensor.robot_cortacesped_bateria, binary_sensor.robot_cortacesped_averia...) y la app, la tarjeta y
    # los avisos dependen de esos ids. Traducir los nombres cambiaría los ids de quien tenga Home Assistant en otro idioma.

    def __init__(self, coordinator: RobCoordinator, key: str, name: str | None) -> None:
        super().__init__(coordinator)
        data = coordinator.data or {}
        self._attr_unique_id = f"{format_mac(coordinator.address)}_{key}"
        self._attr_name = name
        # la tarjeta de Lovelace encuentra cada entidad del robot por esta clave
        self._attr_translation_key = key
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, format_mac(coordinator.address))},
            connections={(CONNECTION_BLUETOOTH, format_mac(coordinator.address))},
            name="Robot cortacésped",
            manufacturer="McCulloch",
            model=coordinator.model,
            serial_number=str(data["GetSerialNumber"]) if "GetSerialNumber" in data else None,
            sw_version=data.get("GetSoftwarePackageVersion"),
            hw_version=str(data["GetHardwareRevision"]) if "GetHardwareRevision" in data else None,
        )

    # Datos (sensores): con el robot lejos se queda el último valor conocido, no «no disponible».
    # Lo que actúa (cortacésped, botones, interruptores) sí necesita el robot: ver LiveEntity.
    @property
    def available(self) -> bool:
        return self.coordinator.data is not None


class LiveEntity(RobEntity):
    """Entidades que mandan órdenes: solo disponibles si la última lectura fue bien.

    No se mira aquí el enlace: HA descarta sin avisar las órdenes a una entidad no disponible, y si se cortaba entre
    dos lecturas la pausa se perdía y parecía hecha. Con el enlace cortado, `ready()` reconecta o da el error."""

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success
