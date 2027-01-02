# Robots cortacésped en Home Assistant: McCulloch / Husqvarna por Bluetooth + Worx Landroid

[![Versión](https://img.shields.io/github/v/release/odegaard12/ha-mcculloch-husqvarna-ble?label=versi%C3%B3n)](https://github.com/odegaard12/ha-mcculloch-husqvarna-ble/releases)
[![HACS](https://img.shields.io/badge/HACS-repositorio%20personalizado-41BDF5)](https://hacs.xyz)
[![Pruebas](https://github.com/odegaard12/ha-mcculloch-husqvarna-ble/actions/workflows/validate.yml/badge.svg)](https://github.com/odegaard12/ha-mcculloch-husqvarna-ble/actions)

Tus robots cortacésped en Home Assistant, en una tarjeta y en una app para el móvil:

- **McCulloch ROB, Husqvarna Automower, Gardena SILENO y Flymo Easilife** por **Bluetooth**, sin nube y sin cuenta, con su propia integración (`mcculloch_rob`): unas 50 entidades, horario editable, cortar o aparcar X horas.
- **Worx Landroid**, con la integración [Landroid Cloud](https://github.com/MTrab/landroid_cloud), en la **misma tarjeta y la misma app**: estado, horario, averías, lluvia, sus órdenes y sus avisos.
- **Modelos 3D propios** hechos en Blender —McCulloch serie S (S400/S600/S800) y Worx Landroid—, animados según lo que hacen.
- **Averías en español**: los 161 códigos del protocolo, en HA, en la tarjeta, en la app y en los avisos.
- **App instalable** (PWA) con avisos push, **nombre y contraseña por robot** y actualización automática.

**Pruébalo sin tener robot:** [demostración en el navegador](https://odegaard12.github.io/ha-mcculloch-husqvarna-ble/). Son la app y la tarjeta de verdad con un robot inventado.

> 🇬🇧 *English summary at the bottom.*

<p align="center">
  <img src="docs/panel.webp" alt="App en el móvil: el McCulloch cortando en 3D, batería, hasta cuándo trabaja hoy, órdenes y la barra flotante de abajo" width="250">
  &nbsp;
  <img src="docs/panel_landroid.webp" alt="App en el móvil con el Landroid: modelo 3D naranja, cortando" width="250">
  &nbsp;
  <img src="docs/bloqueo.webp" alt="Robot con contraseña: teclado para desbloquearlo" width="250">
</p>
<p align="center">
  <img src="docs/horario.webp" alt="Pestaña Horario: la semana programada de un vistazo y el editor de franjas con plantillas cortas" width="250">
  &nbsp;
  <img src="docs/datos.webp" alt="Pestaña Datos: batería de las últimas 24 horas arriba, lo cortado cada día de la semana, las paradas por error y la actividad" width="250">
  &nbsp;
  <img src="docs/salud.webp" alt="Pestaña Datos: salud del robot (señal Bluetooth del receptor, lo que se arregló solo) y resumen de la semana" width="250">
</p>

<p align="center">
  <img src="docs/diario.webp" alt="Pestaña Datos: el Diario del día con las horas de salida, llegada a la base y paradas por error" width="250">
  &nbsp;
  <img src="docs/error_barro.webp" alt="Escena de error: el robot patina en un charco con roderas, con las ruedas girando y barro que salta" width="250">
  &nbsp;
  <img src="docs/error_atascado.webp" alt="Escena de error: el robot atascado en una mata de hierba alta" width="250">
</p>

<p align="center"><b>Tarjeta de Home Assistant</b>: uno o dos robots, cada uno con su modelo, su color y sus órdenes.</p>
<p align="center"><img src="docs/tarjeta.webp" alt="Tarjeta con el McCulloch: cortando, cargando y volviendo a la base (se queda a medio entrar)" width="860"></p>
<p align="center"><img src="docs/landroid.webp" alt="Tarjeta con el Worx Landroid: cortando, volviendo a la base y esperando por la lluvia" width="860"></p>
<p align="center"><img src="docs/averias.webp" alt="Cuando hay que ir a verlo: el McCulloch atascado, el Landroid volcado y el McCulloch sin conexión" width="860"></p>
<p align="center"><img src="docs/diagnostico.webp" alt="Lo que el robot no da como error pero se ve: el Landroid en la base sin cargar, el Landroid parado por atasco y el McCulloch parado en el jardín, cada uno con qué hacer" width="860"></p>

## Estado actual

| | |
|---|---|
| **Versión** | 0.3.111 (integración, tarjeta y app) |
| **Probado en** | McCulloch ROB S800 y Worx Landroid L |
| **Bluetooth** | se reconecta solo; sin conexión reintenta cada 10 s, y el emparejamiento nunca se borra solo: solo se sustituye al pulsar «Conectar ahora» |
| **Punto débil conocido** | el robot solo deja emparejar un rato tras activar su Bluetooth; si lo olvida hay que despertarlo con el PIN y activárselo (la app lo avisa como «Sin Bluetooth») |
| **Aunque no haya conexión** | el robot sigue cortando por su propio horario |

**Cómo se despliega:** integración y tarjeta se copian a `custom_components/mcculloch_rob/` de HA (o HACS) y se reinicia; la app (`robot_panel/robot/`) se copia al servidor y se reinicia su servicio; cada versión es una etiqueta y una *release* de GitHub.

**Pendiente:** confirmar que el robot sale solo con su horario, probar «Cortar 1 h» con alguien delante, ver si su Bluetooth tiene límite de tiempo, mover o añadir un receptor más cerca de la base y revisar el cable del Landroid donde se para.

## Qué incluye

| | McCulloch / Husqvarna (Bluetooth) | Worx Landroid (Landroid Cloud) |
|---|---|---|
| Integración | `mcculloch_rob` (este repo) | la oficial de la comunidad, [Landroid Cloud](https://github.com/MTrab/landroid_cloud) |
| Tarjeta de Lovelace | ✅ | ✅ (como segundo robot o solo) |
| App para el móvil | ✅ | ✅ |
| Modelo 3D animado | ✅ serie S, con su base | ✅ naranja con su base |
| Horario | ver y **editar** | ver (se edita en la app de Worx) |
| Órdenes | cortar, pausa, a la base, 1 h / 3 h, aparcar hasta el próximo turno, volver al horario | cortar, pausa, a la base, **cortar solo los bordes** |
| Averías en español | ✅ los 161 códigos | ✅ |
| Avisos push | avería, vuelco, levantado, parado en el jardín, 1 y 3 días sin conexión | avería, 1 y 3 días sin conexión, vuelve a conectarse |
| Últimos datos sin cobertura | ✅ guardados en disco | ✅ |

### ¿Qué la diferencia de la integración oficial "Husqvarna Automower BLE"?

| | Oficial | Esta |
|---|---|---|
| Comandos del protocolo | 43 | 98 |
| McCulloch ROB S400 / S600 / S800 | en la lista de modelos | ✅ probado en un S800 |
| Editar el horario desde HA | ❌ | ✅ `mcculloch_rob.set_schedule` |
| Cortar o aparcar durante X horas | ❌ | ✅ |
| Estadísticas, ajustes (ECO, heladas, radar, garaje...) | ❌ | ✅ |
| Cambiar cuánto pasa el cable (20–40 cm) y poner a cero las cuchillas | ❌ | ✅ |
| Caja negra: cómo estaba el robot en cada avería | ❌ | ✅ |
| Averías traducidas | ❌ | ✅ |
| Tarjeta y app | ❌ | ✅ |
| Arreglos de la librería: espera de 1 s antes de abrir el canal (con 5 s el S800 no contesta) y respuestas de un solo campo | — | ✅ |

Usa la librería [AutoMower-BLE](https://github.com/alistair23/AutoMower-BLE) (GPL-3) de Alistair Francis, incluida con dos arreglos.

## Lo que necesitas

1. **Home Assistant 2025.1 o posterior.**
2. Para el McCulloch / Husqvarna, **un receptor Bluetooth cerca del robot**. Es el punto que más falla: el robot conecta bien a **–60 dBm** y deja de conectar hacia **–75 dBm** (error `0x3e` en el log del ESP32).
   - Lo recomendado: un **proxy Bluetooth de ESPHome con antena externa** (ESP32-WROOM-32**U**, no la versión con antena impresa) **cerca de la base**, con Wi-Fi o Ethernet.
   - Valen el adaptador Bluetooth del propio servidor de HA o una antena USB, si llegan con buena señal.
   - En el proxy, deja `scan_parameters` en `interval: 320ms` y `window: 300ms`.
   - **Graba el proxy con ESPHome 2026.12 o posterior, no con la 2026.10.** La 2026.10 (ESP-IDF 5.5.6) pierde la clave del robot cada vez que se reconecta ([esphome#22559](https://github.com/esphome/esphome/pull/22559)) y al final hay que emparejarlo otra vez en su teclado. La 2026.11 lo arregla solo si no se compila en Windows.
3. **El robot en modo emparejamiento la primera vez.** En el McCulloch ROB: *Ajustes → Instalación → Bluetooth → Nuevo emparejamiento*. Los Husqvarna lo están durante los primeros minutos tras encenderlos.
4. Para el Landroid (opcional): la integración **Landroid Cloud** (HACS) con tu cuenta de Worx.

## Instalación

### 1. Integración y tarjeta

**Con HACS:** *HACS → ⋮ → Repositorios personalizados →* `https://github.com/odegaard12/ha-mcculloch-husqvarna-ble` *(Integración)* → instalar → reiniciar HA. Las versiones nuevas te salen en *Ajustes → Actualizaciones*.

**A mano:** copia `custom_components/mcculloch_rob` en `/config/custom_components/` y reinicia HA.

Luego: *Ajustes → Dispositivos y servicios → Añadir integración → McCulloch ROB (Bluetooth)*. Si el robot está en modo emparejamiento suele aparecer solo como "descubierto".

### 2. Tarjeta en el panel principal

*Editar panel → Añadir tarjeta → "Robots cortacésped (McCulloch / Husqvarna / Landroid)"*. Tiene editor visual: robot, nombre, segundo robot y su nombre, y foto propia. En YAML:

```yaml
type: custom:mcculloch-rob-card
entity: lawn_mower.robot_cortacesped
name: McCulloch              # opcional: el nombre que se ve
entity_2: lawn_mower.landroid  # opcional: segundo robot (otro McCulloch o un Landroid)
name_2: Landroid             # opcional
image: /local/robot.webp     # opcional: foto propia del primer robot
```

- Con dos robots sale arriba una barra con el estado y la batería de cada uno para cambiar de uno a otro.
- **Dice qué le pasa y qué hacer**, igual que la app: «Con error» con el error concreto, «Levantado» o «Volcado», «Sin conexión» con el último dato, y dos diagnósticos que el robot no da como error: el Landroid **«Error al cargar»** (en la base sin cargar) y **«Parado por atasco»** (parado fuera de la base sin ningún error), y el McCulloch **«Parado en el jardín»**.
- Textos en español e inglés (con Home Assistant en gallego, catalán o euskera salen en español).
- Cada robot enseña solo sus botones: el McCulloch "1 h", "3 h", "aparcar hasta el próximo turno" y "volver al horario", y "probar a conectar ahora" cuando no hay conexión; el Landroid "cortar solo los bordes".

**Foto propia:** guarda una imagen PNG o WebP con fondo transparente y el morro mirando a la izquierda en `/config/www/robot.webp` y añade `image: /local/robot.webp`. Así no se pierde al actualizar.

### 3. App para el móvil (opcional): elige una opción

**a) Complemento de Home Assistant** (HA OS o Supervised): sale en el menú lateral, sin token ni PIN.
*Ajustes → Complementos → Tienda → ⋮ → Repositorios →* `https://github.com/odegaard12/ha-mcculloch-husqvarna-ble` → **Robots cortacésped (panel)** → Instalar → "Mostrar en la barra lateral".

**b) Raspberry o cualquier equipo con Docker:**
```bash
git clone https://github.com/odegaard12/ha-mcculloch-husqvarna-ble
cd ha-mcculloch-husqvarna-ble/robot_panel
cp robot_app.env.example robot_app.env   # pon HA_URL, HA_TOKEN y, si quieres, APP_PIN
docker compose up -d --build
```
Ábrela en `http://<ip>:8106`. Para instalarla como app en el móvil tiene que ir por **https**: un túnel de Cloudflare o un proxy inverso con tu dominio. En ese caso **pon siempre `APP_PIN`**. Si prefieres entrar con contraseña, `python3 server.py --hash` te da la línea `APP_PASS_HASH`: en el fichero queda solo su huella, no la contraseña.

**c) Sin Docker (Python 3.11+):**
```bash
pip install aiohttp
cd robot_panel && cp robot_app.env.example robot_app.env && python3 server.py
```

El servidor guarda el token de HA y nunca lo envía al navegador; solo deja dar órdenes de los robots, de una lista cerrada.

## La app

- **Inicio:** el robot en 3D según lo que hace (cortando va segando la hierba alta pasada a pasada y gira al final de cada una, con las ruedas girando; volviendo a la base se queda a medio entrar; cargando, levantado, volcado...), batería, próximo corte y órdenes.
- **Horario** (también las franjas que pasan de medianoche), **Datos** (actividad y batería de 24 h, horas cortadas por día de la última semana en horas y minutos, paradas por error, todo lo que da el robot) y **Ajustes**.
- **Diario** (en Datos): lo que hizo el robot cada día, con horas: cuándo salió, cuándo volvió a la base, cada parada por error (y cuánto después de salir) y los cortes de conexión. Se puede mirar hasta 6 días atrás.
- **Las averías se ven en el robot 3D**: patinando (barro que salta, charco con roderas y barro en la carcasa), atascado en una mata de hierba, levantado, volcado y fuera del cable. Todo el entorno (césped, hierba, barro, recortes) está renderizado en Blender.
- Se instala en la pantalla de inicio, **se actualiza sola** cuando hay versión nueva y se puede **tirar hacia abajo** para refrescar.
- Sin cobertura enseña **los últimos datos** y desde cuándo, nunca "sin programación".
- Cada robot tiene su color (amarillo el McCulloch, naranja el Landroid) y su icono: nunca se mezcla lo de uno con lo del otro.

### Varios robots

Añade el Landroid (u otro robot) con `ROBOTS` en `robot_app.env`, o con la opción `robots` del complemento:

```
ROBOTS=landroid:Landroid:landroid
```

Formato `prefijo:nombre:tipo`, separados por comas. El prefijo es el id de su `lawn_mower.xxx`, y el tipo es `mcculloch` o `landroid`.

- **Barra arriba** con cada robot (estado y batería) y **Mis robots** con la ficha de cada uno.
- **Nombre:** el lápiz de la barra cambia el nombre del robot que ves. Se guarda en el servidor: sale igual en todos los móviles y en los avisos.
- **Contraseña por robot** (de 4 a 8 cifras), en *Mis robots → Poner contraseña*: en los demás móviles no se ven sus datos ni se le pueden dar órdenes hasta escribirla en su teclado.
  - Lo comprueba el servidor, no solo la pantalla, con límite de intentos.
  - Si hay dos servidores, se copia entre ellos.
  - Sus avisos solo llegan a los móviles que lo tenían desbloqueado al activarlos.

## Avisos al móvil

**Desde la app** (recomendado): *Ajustes → Avisos en este móvil → Activar avisos*.
- Avisa por notificación push de averías (con el texto en español), vuelco, robot levantado, parado en el jardín, 1 o 3 días sin conexión y cuando vuelve a conectarse, con el nombre de cada robot.
- No consulta nada periódicamente: se suscribe a los cambios de Home Assistant.
- **Al tocar un aviso se abre la app en el robot del aviso**, no en el que mirabas antes.
- El Landroid en la base con "falta el cable" avisa de que **no carga** (contactos sucios o mal alineados), que es lo que significa casi siempre estando ahí.
- Cada aviso sale como mucho una vez cada 6 h (una avería distinta no queda callada por la anterior), nunca más de 6 al día, y el de "sin conexión" una sola vez por desconexión.
- Con dos servidores avisa solo el que tiene la IP virtual; el otro lo apunta igual para no repetirlo si toma el relevo.
- En iPhone hace falta iOS 16.4 o posterior y abrir la app desde el icono de la pantalla de inicio.

**Desde Home Assistant** (alternativa), con la plantilla de automatización lista para importar:

[![Importar plantilla](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Fodegaard12%2Fha-mcculloch-husqvarna-ble%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fmcculloch_rob%2Favisos_robot.yaml)

El plazo de "sin conexión" se cuenta con el sensor **Última conexión**, que la integración guarda en disco: no se reinicia aunque reinicies Home Assistant.

## Servicios (McCulloch / Husqvarna)

| Servicio | Qué hace |
|---|---|
| `mcculloch_rob.set_schedule` | Sustituye el horario: `tasks: [{start: "10:00", end: "14:00", days: [monday, wednesday]}]` |
| `mcculloch_rob.mow_for` | Corta ahora durante `hours` (0,5–24), saltándose el horario |
| `mcculloch_rob.park_for` | Aparca durante `hours` (0,5–168) y luego vuelve al horario |
| `mcculloch_rob.send_command` | Envía cualquier comando del protocolo (avanzado, solo administradores) |
| `mcculloch_rob.probe` | Lista qué comandos responde tu modelo |

El sensor **Error** sale traducido en HA y lleva el atributo `descripcion` con el texto en español, para usarlo en automatizaciones.

## Modelos

- **Por Bluetooth:** todos los que reconoce AutoMower-BLE: McCulloch ROB S400/S600/S800; Husqvarna Automower 105–550 (incluidos Mark II, Nera y EPOS); Gardena SILENO City/Life/Minimo/sense; Flymo Easilife. **Probado a fondo en un McCulloch ROB S800.** Si lo pruebas en otro, abre un issue con el resultado de `mcculloch_rob.probe`.
- **Landroid:** los que maneja Landroid Cloud (probado con un Landroid L).

## Modelos 3D

`tools/blender/rob_model.py` (McCulloch) y `tools/blender/landroid_model.py` (Landroid) crean los robots por código en Blender (el nombre solo sale con la opción `marca`) y los renderizan desde 24 ángulos con su base de carga. `tools/blender/to_web.py` los recorta y los pasa a WebP.

```bash
blender -b -P tools/blender/rob_model.py -- salida ensayo            # tres vistas rápidas para retocar la forma
blender -b -P tools/blender/rob_model.py -- salida all marca serie_r # R600/R800/R1000 (sin serie_r: S400/S600/S800)
blender -b -P tools/blender/landroid_model.py -- salida all
python tools/blender/to_web.py salida custom_components/mcculloch_rob/www/rob3d_landroid
```

## Problemas típicos

- **"No conecta" o el log del ESP32 muestra `DISCONNECT 0x3e` / status 133:** el receptor está lejos. Acércalo o ponle antena externa.
- **No aparece el robot:** comprueba que lo ves en *Ajustes → Bluetooth → Anuncios*. Si usas herramientas que se suscriben a los anuncios del proxy, recarga la entrada de ESPHome: el proxy solo los manda a un cliente.
- **«Sin conexión» durante horas o días con el robot en base y a buena señal (error `Insufficient authorization` en el log):** el robot olvidó el emparejamiento y solo deja emparejar un rato tras activar su Bluetooth. Despiértalo con el PIN y activa su Bluetooth en el propio robot; la integración reintenta sola, entre cada 10 y cada 90 s y vuelve sola. La app lo dice como «Sin Bluetooth».
- **Pide emparejarse cada pocos días, o solo vuelve al desenchufar el receptor (`Pairing failed due to error: 82`):** es el fallo de ESPHome 2026.10 de arriba. Actualiza el receptor **antes** de emparejar otra vez. La integración lo detecta y avisa en *Ajustes → Reparaciones*. Para más seguridad, añade al proxy esta opción: así un emparejamiento cortado a medias no borra la clave guardada.
  ```yaml
  esp32:
    framework:
      type: esp-idf
      sdkconfig_options:
        CONFIG_BT_BLE_SMP_REMOVE_BOND_ON_PAIR_FAIL_AS_CENTRAL: n
  ```
- **Con dos receptores Bluetooth cerca del robot:** el robot se empareja con cada uno por separado y Home Assistant usa uno u otro según la señal. Si se pierde a menudo, deja uno solo con las conexiones activas (`bluetooth_proxy: active: false` en el otro).
- **Pide PIN o rechaza la conexión:** vuelve a poner el robot en modo emparejamiento y añade la integración otra vez.
- **El Landroid sale "sin conexión":** no llega a la nube de Worx (Wi-Fi). La app y la tarjeta enseñan sus últimos datos hasta que vuelva.
- **El McCulloch sale "sin conexión" aunque está junto al receptor:** si la base no le da carga se queda sin batería y se apaga, y apagado no responde por Bluetooth. Comprueba que la base tiene luz y que llegan los 28 V a sus contactos.
- **El Landroid en la base dice "Error al cargar" o "falta el cable":** no hace contacto con la carga. Colócalo recto y limpia con un paño los contactos de la base y los del robot.
- **Las horas de la semana no cuadran:** la gráfica de 7 días y "Cortado en 7 días" salen del historial de Home Assistant (*recorder*); si lo tienes recortado o desactivado para esas entidades, saldrán a 0.

## Aviso

Proyecto independiente, sin relación con Husqvarna Group, McCulloch, Gardena, Flymo ni Worx/Positec. Las marcas son de sus dueños. Úsalo bajo tu responsabilidad: un cortacésped es una máquina con cuchillas.

## Privacidad

- Sin publicidad, estadísticas ni servicios de terceros en la app: todo se carga desde tu propio servidor.
- **Cookies:** solo las técnicas (sesión y robots desbloqueados, 30 días, `HttpOnly` y `SameSite=Strict`), por eso no hay aviso de cookies.
- **En el móvil:** la última lectura del robot, la pestaña que mirabas y los dibujos. Se borra en Ajustes → Privacidad → «Borrar los datos de este móvil», que también quita los avisos y la sesión.
- **En tu servidor:** los nombres de los robots, sus contraseñas (solo su huella PBKDF2) y las direcciones de los avisos. El token de Home Assistant nunca llega al navegador.
- **Fuera de casa:** los avisos van cifrados por el servicio del móvil (Apple, Google, Mozilla o Microsoft). El Landroid funciona por la nube de Worx. El McCulloch va por Bluetooth, sin nube.
- Si das acceso a personas que no son de tu casa, la responsabilidad de informarlas es tuya.

## Licencia

GPL-3.0, la misma que AutoMower-BLE.

---

### English summary

**Robot mowers in Home Assistant: McCulloch ROB / Husqvarna Automower / Gardena SILENO / Flymo Easilife over local Bluetooth, plus Worx Landroid.**

- Bluetooth integration (`mcculloch_rob`), no cloud: 98 protocol commands, schedule editing, mow/park for N hours, ~50 entities. An extended alternative to the core *Husqvarna Automower BLE* integration.
- Lovelace card (`custom:mcculloch-rob-card`) for one or two mowers. The second one can be a Worx Landroid from the Landroid Cloud integration. It has custom Blender 3D models (McCulloch S series and Landroid).
- Installable web app (HA add-on, Docker or plain Python):
  - push notifications (tapping one opens the mower it is about);
  - a name and a password per mower;
  - schedule editor (including slots that cross midnight) and history charts: 24 h activity and battery, and hours mown and error stops per day over the last 7 days;
  - last known data when out of range;
  - dark mode, auto-update.
- Plain-language diagnostics, in the card and in the app, with what to do about each: *Charging error* (docked but not charging), *Stopped, probably stuck*, *Stopped in the garden*, lifted, upside down, offline.
- All 161 error codes translated to Spanish.

Install via HACS as a custom repository. For Bluetooth you need a proxy **close to the mower** (≈ –60 dBm; an ESP32-WROOM-32U with an external antenna is recommended), and the mower must be in pairing mode the first time.
