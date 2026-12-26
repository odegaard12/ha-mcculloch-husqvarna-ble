"""Constantes de McCulloch ROB (BLE)."""

from datetime import timedelta
import logging

DOMAIN = "mcculloch_rob"
LOGGER = logging.getLogger(__package__)

SERVICE_UUID = "98bd0001-0b0e-421a-84e5-ddbf75dc6de4"

FAST_INTERVAL = timedelta(seconds=60)
# sin conexión: el robot solo deja emparejar un rato tras activar su Bluetooth, así que se insiste mucho más seguido
HUNT_INTERVAL = timedelta(seconds=10)
# se le ve pero rechaza la conexión: cada intento ocupa el receptor unos 40 s. Tras HUNT_TRIES seguidos se espacia,
# con un tope corto: a más espera se pasaría el rato en que el robot deja emparejar
HUNT_TRIES = 6
HUNT_MAX = timedelta(seconds=90)
# una orden que no consigue conectar en este tiempo se descarta: la app deja de esperar a los 90 s, y un robot que
# arranca minutos después, cuando ya se le dijo que no a quien la mandó, es peligroso
STRAY_SECONDS = 900  # cuánto se espera al receptor bueno antes de probar por otro más lejano
ORDER_WAIT = 60
SAVE_SECONDS = 300  # los datos leídos, a disco como mucho cada 5 min
SLOW_SECONDS = 600  # estadisticas, ajustes, mensajes y programacion

# Se leen en cada ciclo (si el robot los soporta). El resto, cada SLOW_SECONDS.
FAST_COMMANDS = {
    "GetBatteryLevel",
    "IsCharging",
    "GetRemainingChargingTime",
    "GetBatteryVoltage",
    "GetBatteryCurrent",
    "GetBatteryTemperature",
    "GetMode",
    "GetState",
    "GetActivity",
    "GetError",
    "GetRestrictionReason",
    "GetNextStartTime",
    "GetOverride",
    "GetSignalQuality",
    "GetComboardSensorData",
    "GetOrientationPitch",
    "GetOrientationRoll",
    "GetSpotCuttingState",
}

# Comandos con parametro que se prueban en el sondeo (nombre, parametro, valores).
PARAM_PROBES = (
    ("GetStartingPoint", "startingPointId", range(0, 5)),
    ("GetLoopSignals", "signalType", range(0, 4)),
    ("GetLoopSignalStrength", "signalType", range(0, 4)),
)

# «No autorizado» casi siempre es el receptor atascado tras un corte: reiniciándolo vuelve con el emparejamiento que ya
# tenía. Hasta que no pase todo esto no se pide ir al robot. El emparejamiento no se borra solo NUNCA (ver `pairing_by_hand`)
BOND_GRACE = 45 * 60  # segundos rechazando
BOND_TRIES = 15  # y rechazos

MAX_MESSAGES = 25  # de los 50 que guarda el robot
MAX_INCIDENTS = 20
