// Tarjeta de Lovelace del robot McCulloch / Husqvarna (integración mcculloch_rob), y de un segundo robot
// (otro McCulloch o un Worx Landroid de la integración Landroid Cloud) en la misma tarjeta.
// La sirve la propia integración: no hay que instalar nada aparte, solo añadir la tarjeta.
const BASE = new URL('.', import.meta.url).pathname;
const VER = new URL(import.meta.url).search;  // ?v=<versión>: HA sirve www con caché larga, así cambia con cada versión

const SERIE_R = false;  // el modelo 3D de la serie R (rob3d_r) aún no está dibujado: de momento usa el de la serie S

const T = {
  es: {
    mowing: 'Cortando', homing: 'Volviendo a la base', leaving: 'Saliendo de la base', charging: 'Cargando',
    docked: 'En la base', paused: 'En pausa', idle: 'Parado', offline: 'Sin conexión', error: 'Con error',
    lifted: 'Levantado', upside: 'Volcado', start: 'Cortar', pause: 'Pausa', dock: 'Base',
    chargeFail: 'Error al cargar', chargeFailMsg: 'Está en la base pero no carga. Colócalo recto y limpia con un paño los contactos de la base y los del robot.',
    stuck: 'Parado por atasco', stuckMsg: 'Lleva varios minutos parado fuera de la base y sin ningún error: lo más probable es que esté atascado. Ve a verlo.',
    gardenStop: 'Parado en el jardín', gardenStopMsg: 'Se ha parado en el jardín y espera que alguien lo atienda.',
    parkedStay: 'Aparcado en su horario', parkedStayMsg: 'Está en horario pero se quedó aparcado (pasa al mandarlo a casa desde su teclado). Pulsa «Volver al horario».',
    pinWait: 'Esperando el PIN', pinWaitMsg: 'Ponlo en el teclado del robot: hasta entonces no corta.', apagado: 'Apagado', apagadoMsg: 'Enciéndelo en el robot: hasta entonces no corta.', party: 'Modo fiesta: se salta el horario',
    stopBtn: 'Parado (STOP)', trapped: 'Atascado', slipping: 'Patinando', outwire: 'Fuera del cable', stopBtnMsg: 'No acepta órdenes desde aquí. Pulsa START en el robot, con su PIN.', drains: 'Fuera de la base se va quedando sin batería.', forgets: 'Antes, actualiza el receptor: lleva ESPHome {v}, que pierde la clave del robot. Ponle la 2026.12 o posterior.', weak: 'El receptor lo oye muy flojo ({n} dBm): acércalo a la base.', until: 'Corta hasta las', slot: 'Su franja dura hasta las',
    liftedMsg: 'Déjalo en el césped y sigue solo.', upsideMsg: 'Dale la vuelta y confírmalo en el robot.',
    errHintMc: 'Revisa el robot y confírmalo en su teclado.', errHintLd: 'Revísalo y pulsa OK en el robot.',
    mow1: 'Cortar 1 h', mow3: 'Cortar 3 h', parkNext: 'Aparcar hasta el próximo turno', resume: 'Volver al horario', edgecut: 'Cortar solo los bordes', connect: 'Probar a conectar ahora',
    next: 'Próximo corte', today: 'hoy', tomorrow: 'mañana', none: 'sin programación', battery: 'Batería', lastData: 'último dato', lastSeen: 'Última conexión', lastReading: 'Último dato',
    pairMsg: 'El robot pide emparejarse otra vez. A veces vuelve solo: antes de ir, desenchufa el receptor 10 segundos y espera 5 minutos. Si sigue igual:\n1. En el teclado del robot: PIN → Ajustes → Instalación → Bluetooth → Nuevo emparejamiento.\n2. Justo después, aquí: «Ya está: conectar».', pairDone: 'Ya está: conectar',
    offlineMsg: 'El robot no responde por Bluetooth. Muchas veces vuelve solo en unos minutos. Si tarda más de 10, desenchufa el receptor 10 segundos; si aun así no vuelve, mira que no esté lejos ni sin batería.',
    offlineLd: 'No llega a la nube de Worx (sin Wi-Fi o apagado). Se reconecta solo.',
    lostMsg: 'Seguramente sigue así, gastando batería: ve a verlo, ponlo bien en el césped y pulsa START en el robot.', dayPlan: 'Hoy, programado', dayDone: 'cortó', dayNone: 'nada', dayBlind: 'con ratos sin conexión', wontGo: 'Así no sale a cortar: ve a verlo',
    hold: 'Aparcado hasta que lo mandes volver al horario', parkedTo: 'Aparcado hasta las',
    lastSaid: 'Lo último que dijo', rain: 'Llueve: espera a que se seque el césped', noLink: 'Sin conexión', away: 'Fuera de alcance', noneOff: 'el horario se verá al conectar',
    pick: 'Robot (entidad lawn_mower)', name: 'Nombre que se ve (opcional)', noEntity: 'No encuentro la entidad',
    pick2: 'Segundo robot (opcional): otro McCulloch o un Landroid', name2: 'Nombre del segundo robot (opcional)',
    model: 'Modelo 3D del primer robot (vacío = automático)',
    image: 'Foto propia del primer robot (opcional): URL de un PNG/WebP transparente',
    worxCut: 'La nube de Worx tiene cortada la conexión con Home Assistant y la orden no ha salido. Vuelve sola, casi siempre en menos de media hora.',
    rename: 'Cambiar el nombre', renameFail: 'No se pudo cambiar el nombre (hace falta un usuario administrador)',
  },
  en: {
    mowing: 'Mowing', homing: 'Going home', leaving: 'Leaving the dock', charging: 'Charging',
    docked: 'Docked', paused: 'Paused', idle: 'Stopped', offline: 'Offline', error: 'Error',
    lifted: 'Lifted', upside: 'Upside down', start: 'Mow', pause: 'Pause', dock: 'Dock',
    chargeFail: 'Charging error', chargeFailMsg: 'It is on the dock but not charging. Straighten it and wipe the contacts on the dock and on the mower.',
    stuck: 'Stopped, probably stuck', stuckMsg: 'It has been stopped away from the dock for several minutes with no error: it is probably stuck. Go and check it.',
    gardenStop: 'Stopped in the garden', gardenStopMsg: 'It stopped in the garden and is waiting for someone.',
    parkedStay: 'Parked during its schedule', parkedStayMsg: 'It is within its schedule but stayed parked (this happens when sent home from its keypad). Press “Resume schedule”.',
    pinWait: 'Waiting for the PIN', pinWaitMsg: 'Enter it on the mower keypad: it will not mow until then.', apagado: 'Switched off', apagadoMsg: 'Switch it on at the mower: it will not mow until then.', party: 'Party mode: schedule skipped',
    stopBtn: 'Stopped (STOP)', trapped: 'Stuck', slipping: 'Slipping', outwire: 'Outside the wire', stopBtnMsg: 'It takes no orders from here. Press START on the mower and enter its PIN.', drains: 'Away from its base, the battery keeps draining.', forgets: 'First update the receiver: it runs ESPHome {v}, which loses the mower’s key. Install 2026.12 or later.', weak: 'The receiver barely hears it ({n} dBm): move it closer to the base.', until: 'Mowing until', slot: 'Its slot runs until',
    liftedMsg: 'Put it back on the lawn and it carries on.', upsideMsg: 'Turn it over and confirm on the mower.',
    errHintMc: 'Check the mower and confirm on its keypad.', errHintLd: 'Check it and press OK on the mower.',
    mow1: 'Mow 1 h', mow3: 'Mow 3 h', parkNext: 'Park until next run', resume: 'Resume schedule', edgecut: 'Cut edges only', connect: 'Try to connect now',
    next: 'Next run', today: 'today', tomorrow: 'tomorrow', none: 'no schedule', battery: 'Battery', lastData: 'last known', lastSeen: 'Last seen', lastReading: 'Last reading',
    pairMsg: 'The mower wants to be paired again. It sometimes comes back by itself: first unplug the receiver for 10 seconds and wait 5 minutes. If nothing changes:\n1. On the mower keypad: PIN → Settings → Installation → Bluetooth → New pairing.\n2. Right after, here: “Done: connect”.', pairDone: 'Done: connect',
    offlineMsg: 'The mower is not answering over Bluetooth. It often comes back by itself within minutes. After 10 minutes, unplug the receiver for 10 seconds; if that does not help, check that it is not out of range or out of battery.',
    offlineLd: 'It cannot reach the Worx cloud (no Wi-Fi or switched off). It reconnects by itself.',
    lostMsg: 'It is probably still like that, draining its battery: go and check it, set it right on the lawn and press START on the mower.', dayPlan: 'Today, scheduled', dayDone: 'mowed', dayNone: 'nothing', dayBlind: 'offline part of the day', wontGo: 'It will not mow like this: go and check it',
    hold: 'Parked until you resume the schedule', parkedTo: 'Parked until',
    lastSaid: 'Last thing it reported', rain: 'Raining: waiting for the lawn to dry', noLink: 'Offline', away: 'Out of range', noneOff: 'schedule shows up once connected',
    pick: 'Mower (lawn_mower entity)', name: 'Display name (optional)', noEntity: 'Entity not found',
    pick2: 'Second mower (optional): another McCulloch or a Landroid', name2: 'Second mower name (optional)',
    model: '3D model of the first mower (empty = automatic)',
    image: 'Own photo of the first mower (optional): URL of a transparent PNG/WebP',
    worxCut: 'The Worx cloud connection to Home Assistant is down, so the command was not sent. It comes back on its own, usually within half an hour.',
    rename: 'Rename', renameFail: 'Could not rename (an administrator user is needed)',
  },
};

const ICON = {
  mowing: '<path d="M3 20h18"/><path d="M6 20c0-4 1-7 3-9M12 20c0-5 0-8 1-11M18 20c0-4-1-6-3-8"/>',
  charging: '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>', docked: '<path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/>',
  homing: '<path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/>', leaving: '<path d="M5 12h14M13 6l6 6-6 6"/>',
  paused: '<path d="M8 5v14M16 5v14"/>', error: '<path d="M12 3 2 21h20z"/><path d="M12 10v5M12 18v.5"/>',
  upside: '<path d="M12 3 2 21h20z"/><path d="M12 10v5M12 18v.5"/>', lifted: '<path d="M12 20V5M6 11l6-6 6 6"/>',
  offline: '<path d="M2 2l20 20"/><path d="M8.5 16.5a5 5 0 0 1 7 0M5 12.6a10 10 0 0 1 5-2.5M19 12.6a10 10 0 0 0-2.4-1.7M12 20h.01"/>',
  idle: '<rect x="6" y="6" width="12" height="12" rx="2"/>',
};
const COLOR = {mowing: '#47d35a', homing: '#47d35a', leaving: '#47d35a', charging: '#3fa9ff', docked: '#ffc20e',
  paused: '#ffc20e', idle: '#ffc20e', error: '#ff3b30', upside: '#ff3b30', lifted: '#ff9f0a', offline: '#8a8f92'};

// textos de las averías (los mismos que el panel y la integración); se cargan una vez para todas las tarjetas
let ERRS = null;
const leeErrs = (n = 1) => fetch(BASE + 'errores_es.json' + VER).then(r => r.json()).then(j => { ERRS = j; })
  .catch(() => (n < 6 ? new Promise(ok => setTimeout(ok, 2000 * n)).then(() => leeErrs(n + 1)) : null));
const errsReady = leeErrs();

const CSS = `
:host{display:block}
:focus-visible{outline:3px solid var(--primary-color,#03a9f4);outline-offset:2px}
ha-card{display:block;overflow:hidden;container-type:inline-size}
.rbar{display:grid;grid-template-columns:1fr 1fr;gap:8px;padding:10px 10px 8px}
.rbar[hidden]{display:none}
.rb{position:relative;display:grid;min-width:0}
/* cada robot con su foto y su color de marca: el elegido, relleno; el otro, solo con el borde */
.rbar [data-e]{--k:#ffc20e;position:relative;display:flex;align-items:center;gap:8px;min-width:0;border:1.5px solid color-mix(in srgb,var(--k) 45%,transparent);border-radius:14px;padding:6px 8px;cursor:pointer;
  background:color-mix(in srgb,var(--k) 8%,transparent);color:var(--primary-text-color);font:650 13.5px/1.2 system-ui,sans-serif;text-align:left;transition:background .25s,border-color .25s,transform .15s,box-shadow .25s}
.rbar .ld{--k:#f38a12}
.rbar [data-e]:active{transform:scale(.97)}
.rbar .on{background:var(--k);border-color:var(--k);color:#1b1b1b;box-shadow:0 4px 14px color-mix(in srgb,var(--k) 40%,transparent)}
.rbar .th{width:38px;height:28px;flex:none;object-fit:contain;filter:drop-shadow(0 2px 3px rgba(0,0,0,.3))}
.rbar .rtx{display:flex;flex-direction:column;min-width:0;flex:1}
.rbar b{overflow-wrap:anywhere}
/* columna estrecha (menos de ~340 px): los dos robots uno encima del otro; lado a lado partían «McCul·loch» a mitad de palabra */
@container (max-width:340px){.rbar{grid-template-columns:1fr}.rbar b{overflow-wrap:break-word}}
.rbar small{display:flex;align-items:center;gap:5px;opacity:.75;font-weight:550;font-size:11.5px}
.rbar small span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}  /* un estado largo no parte la pestaña en dos líneas: la tarjeta daba un salto */
.rbar small em{flex:none;font-style:normal;margin-left:-2px}
.rbar .on small{opacity:.8}
/* lápiz como insignia en la esquina: el nombre y el estado usan todo el ancho y no se parten */
.rbar .pen{border:0;padding:0;cursor:pointer;position:absolute;top:-6px;right:-6px;width:24px;height:24px;display:grid;place-items:center;border-radius:50%;background:var(--card-background-color,#1c1c1c);color:var(--primary-text-color);box-shadow:0 1px 4px rgba(0,0,0,.35)}
.rbar .pen::after{content:"";position:absolute;inset:-4px -4px -12px -12px}  /* se ve pequeño, pero se acierta con el dedo */
.rbar .pen svg{width:13px;height:13px;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
.rbar input{min-width:0;min-height:44px;box-sizing:border-box;width:100%;border:0;border-radius:14px;padding:6px 12px;font:650 13.5px system-ui,sans-serif;background:rgba(255,255,255,.9);color:#1b1b1b}
.scene.swap .bot img,.scene.swap .dockw img{animation:swapin .35s cubic-bezier(.2,.7,.2,1)}
@keyframes swapin{from{opacity:0;transform:translateY(6px)}}   /* en la imagen: en .bot pisaba su recorrido y al acabar daba un salto */
.rbar i{width:7px;height:7px;border-radius:50%;flex:none;background:var(--c,#8a8f92);box-shadow:0 0 0 1.5px rgba(255,255,255,.55)}
/* jardín: cielo, setos al fondo y césped con franjas anchas de corte (igual que la app) */
.scene{position:relative;height:238px;overflow:hidden;background:linear-gradient(to bottom,#4f86b8 0%,#8fb6d2 22%,#c9dbe0 36%,#3a4636 52%,#1c2617 78%,#141b11 100%)}
.bot{position:absolute;left:50%;bottom:10%;width:min(48%,230px);transform:translateX(-50%);transition:filter .4s,opacity .4s;perspective:700px}
.b3d{position:relative;transform-style:preserve-3d;transition:transform .9s cubic-bezier(.45,0,.25,1)}
.b3d .fx{position:absolute;inset:0;z-index:2;pointer-events:none}
.rueda{position:absolute;z-index:1;border-radius:50%;pointer-events:none}
.r3d.s-mowing .b3d{animation:none}            /* con renders el giro lo hacen los fotogramas */
.b3d.back .rear{transform:scaleX(-1)}           /* de espaldas: recortes al otro lado */
.scene.loading .bot img,.scene.loading .dockw img{opacity:0}   /* al cambiar de robot, hasta que llega el suyo */
.r3d .bot img{filter:drop-shadow(0 10px 12px rgba(0,0,0,.35))}
/* Landroid sin renders propios: el modelo del McCulloch teñido de naranja */
.tint .bot img,.tint .dockw img{filter:hue-rotate(-24deg) saturate(1.35) drop-shadow(0 10px 12px rgba(0,0,0,.35))}
/* tamaño por la altura de la escena (190 px), no por el ancho: en tarjetas anchas no se sale por arriba */
/* el render trae su sombra y un margen transparente abajo (~30 %): bajado para que pise el centro del césped */
.r3d .bot{width:min(64%,240px);bottom:-14%}.r3d .bot .sh{display:none}
.r3d.s-lifted .bot{bottom:-2%}
.bot img{display:block;width:100%;filter:drop-shadow(0 12px 14px rgba(0,0,0,.5));position:relative;z-index:1}
.bot .sh{position:absolute;left:4%;right:0;bottom:-1%;height:16%;border-radius:50%;background:radial-gradient(closest-side,rgba(0,0,0,.75),transparent);filter:blur(4px)}
.bot .glow{position:absolute;inset:-6% -6% 0;border-radius:50%;opacity:0;transition:opacity .4s}
/* cortando: cruza, media vuelta en 3D y vuelve; posición y giro con la misma duración */
.s-mowing .bot{animation:mowpass 14s ease-in-out infinite}.s-mowing .b3d{animation:mowturn 14s ease-in-out infinite}
.s-homing .bot{animation:home 5s ease-in-out infinite}.s-leaving .bot{animation:home 5s ease-in-out infinite reverse}
@keyframes mowturn{0%,40%{transform:rotateY(0)}50%,90%{transform:rotateY(180deg)}100%{transform:rotateY(360deg)}}
.s-docked .b3d{transform:rotateY(-16deg)}.s-lifted .b3d{transform:rotateX(-14deg) rotateZ(5deg)}
@keyframes home{0%{left:62%}100%{left:40%}}
.s-charging .glow{opacity:1;background:radial-gradient(closest-side,rgba(63,169,255,.55),transparent);animation:breathe 2.4s infinite}
.s-error .glow,.s-upside .glow{opacity:1;background:radial-gradient(closest-side,rgba(255,59,48,.6),transparent);animation:breathe 1s infinite}
.r3d.s-error .glow,.r3d.s-charging .glow{display:none}   /* los halos no pegan con el render: ya lo dicen la etiqueta y el piloto de la base */
.scene:not(.r3d).s-upside .b3d{transform:rotateX(180deg) translateY(-8%)}
/* volcado con render: al voltearlo, la sombra quedaría arriba y el robot bajo la hierba */
.r3d.s-upside .glow{display:none}
/* base de carga (render con la misma cámara que el robot: mismo ancho = encajan) y su piloto */
.dockw{position:absolute;left:50%;bottom:4%;width:min(64%,240px);transform:translateX(-50%);opacity:0;transition:opacity .6s;pointer-events:none}
.dockw img{display:block;width:100%}
.led{position:absolute;width:7px;height:7px;margin:-3.5px 0 0 -3.5px;border-radius:50%;background:#46e07a;box-shadow:0 0 7px 3px rgba(70,224,122,.75);opacity:0;transition:opacity .4s}
.r3d.s-docked .dockw,.r3d.s-charging .dockw,.r3d.s-leaving .dockw{opacity:1}
.r3d.s-docked .led{opacity:.9}
.r3d.s-charging .led{opacity:1;animation:ledblink 1.3s ease-in-out infinite}
@keyframes ledblink{50%{opacity:.15}}
.r3d.s-docked .bot,.r3d.s-charging .bot{left:50%;bottom:5%}
.r3d.s-docked .b3d{transform:none}.r3d.stuckl .b3d{transform:rotateZ(6deg);transform-origin:88% 92%}
/* volver: cruza el jardín; entra en la base una sola vez, cuando llega de verdad (_llega). Salir: marcha atrás y ahí se queda */
.r3d.s-homing .bot{animation:home3d 15s linear infinite;bottom:5%}
.r3d.s-leaving .bot{animation:leave3d 5s ease-in-out both;bottom:5%}
.s-lifted .bot{bottom:24%;animation:float 2.4s ease-in-out infinite}
.s-offline .bot{filter:grayscale(1) brightness(.85) contrast(.9)}
@keyframes breathe{50%{opacity:.35}}
@keyframes float{50%{transform:translateX(-50%) translateY(-8px) rotate(2deg)}}
.fx b{position:absolute;bottom:6%;width:14px;height:14px;background:url(${BASE}escenas/recortes.webp${VER}) calc(var(--k) * 100% / 7) 50%/800% 100% no-repeat;opacity:0;animation:clip 1s linear infinite}
.s-mowing .fx b{display:block}.fx b{display:none}
@keyframes clip{0%{opacity:0;transform:translate(0,0) rotate(0)}12%{opacity:1}100%{opacity:0;transform:translate(var(--dx),var(--dy,-60px)) rotate(260deg)}}
/* etiqueta y batería en la misma fila: nunca se pisan (la etiqueta es corta; el detalle va en el aviso de abajo) */
.top{position:absolute;left:12px;right:12px;top:10px;z-index:6;display:flex;gap:8px;justify-content:space-between;align-items:flex-start;pointer-events:none}
.pill{display:inline-flex;align-items:center;gap:7px;min-width:0;font:700 13px/1.25 system-ui,sans-serif;color:#fff;padding:7px 12px;border-radius:16px;background:rgba(0,0,0,.5);backdrop-filter:blur(6px)}  /* sin borde de color (media luna torcida): el color va en el icono */
.pill span{overflow-wrap:anywhere}
.pill.bump{animation:pillin .35s cubic-bezier(.2,.8,.2,1)}
@keyframes pillin{from{opacity:0;transform:translateY(-4px)}}
.pill svg{width:15px;height:15px;flex:none;fill:none;stroke:var(--c);stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
.bat{flex:none;display:flex;align-items:center;gap:6px;font:700 13px/1 system-ui,sans-serif;color:#fff;padding:7px 10px;border-radius:99px;background:rgba(0,0,0,.5)}
.bat i{position:relative;width:22px;height:11px;border:2px solid rgba(255,255,255,.8);border-radius:3px}
.bat i::after{content:"";position:absolute;right:-5px;top:2px;width:2px;height:4px;background:rgba(255,255,255,.8);border-radius:1px}
.bat i b{position:absolute;left:1px;top:1px;bottom:1px;border-radius:1px;background:var(--bc,#47d35a)}
.body{padding:12px 16px 4px}
.title{display:flex;flex-direction:column;gap:2px}[hidden]{display:none!important}
.title b{font-size:17px}.title span{color:var(--secondary-text-color);font-size:13px}
/* el día de un vistazo: la franja programada, debajo lo que cortó de verdad (de puntos, sin conexión) y la hora */
.dia{position:relative;height:8px;margin:12px 0 0;border-radius:4px;background:color-mix(in srgb,var(--primary-text-color) 12%,transparent)}
.dia b,.dia u{position:absolute;border-radius:4px}
.dia b{top:0;bottom:0;background:var(--k)}
.dia u{bottom:-5px;height:3px;min-width:3px;background:#2f9e44}
.dia u.sd{background:repeating-linear-gradient(90deg,var(--secondary-text-color) 0 3px,transparent 3px 7px);opacity:.7}
.dia i{position:absolute;top:-3px;bottom:-6px;width:2px;margin-left:-1px;border-radius:2px;background:var(--primary-text-color)}
.horas{display:flex;justify-content:space-between;margin-top:8px;color:var(--secondary-text-color);font-size:11px;font-variant-numeric:tabular-nums}
.alert{margin:10px 0 0;padding:8px 10px;border-radius:10px;font-size:13px;background:rgba(255,59,48,.12);color:color-mix(in srgb,var(--error-color,#ff3b30) 60%,var(--primary-text-color))}  /* con el color puro no se leía bien ni en claro ni en oscuro */
.alert{white-space:pre-line}
.alert.warn{background:rgba(255,159,10,.12);color:color-mix(in srgb,var(--warning-color,#ff9f0a) 45%,var(--primary-text-color))}
.alert.info{background:rgba(63,169,255,.12);color:color-mix(in srgb,var(--info-color,#3fa9ff) 60%,var(--primary-text-color))}
.acts{display:grid;grid-template-columns:1.2fr 1fr 1fr;gap:8px;padding:12px 16px 8px}
.acts button,.chips button{font:600 14px system-ui,sans-serif;border:0;border-radius:12px;cursor:pointer;display:flex;align-items:center;justify-content:center;gap:6px;color:var(--primary-text-color);background:var(--secondary-background-color,rgba(127,127,127,.15));padding:11px 6px;white-space:nowrap}
.acts:not(.ir,.va) .main,.acts.va [data-a=pause]{background:var(--accent,#ffc20e);color:#111}  /* resalta lo que toca: cortando (.va), pausa; si hay que ir a verlo (.ir), nada */
.acts button:disabled,.chips button:disabled{opacity:.45;cursor:default}
.acts svg{width:18px;height:18px}
/* orden en camino (por Bluetooth tarda hasta un minuto): solo late la pulsada; las demás siguen vivas, por si hay que parar */
button[aria-busy=true]{cursor:progress;animation:espera 1.1s ease-in-out infinite}
@keyframes espera{50%{opacity:.45}}
/* muy estrecha (menos de ~300 px): sin iconos en las tres órdenes y con menos margen; con el icono, «Base» se salía de la tarjeta */
@container (max-width:300px){.acts{padding:12px 10px 8px;gap:6px}.acts button{min-width:0;font-size:13px}.acts svg{display:none}}
.chips{display:flex;flex-wrap:wrap;gap:6px;padding:0 16px 14px}
.chips button{font-size:12.5px;padding:7px 11px;border-radius:99px}
.chips button[hidden]{display:none}
.chips .ya{flex:1 0 100%;min-height:44px;border-radius:12px;font-size:14px;font-weight:700;background:#ffc20e;color:#1b1b1b}   /* el robot espera a que se pulse: que no haya que buscarlo */

/* jardín renderizado en Blender (el mismo que la app): hierba alta que el robot va segando */
.scene.golden{background:linear-gradient(to bottom,#46597f 0%,#a5828a 16%,#e0a06c 28%,#f1c58a 38%,#3a3a2c 52%,#1c2017 78%,#141b11 100%)}
.scene.night{background:linear-gradient(to bottom,#0a1120 0%,#131c2a 36%,#1c2a20 54%,#0f160d 80%,#0b100a 100%)}
.campo{position:absolute;left:50%;bottom:-3%;height:100%;aspect-ratio:3/2;transform:translateX(-50%);pointer-events:none;opacity:0;transition:opacity .6s,filter .8s;z-index:0}
.campo.back::before,.campo.back::after,.campo.front::before,.campo.front::after{content:"";position:absolute;top:0;width:100%;height:100%;background-size:100% 100%}
.campo.back::before,.campo.back::after{background-image:url(${BASE}escenas/siega_alto.webp${VER})}
.campo.front::before,.campo.front::after{background-image:url(${BASE}escenas/siega_delante.webp${VER})}
/* en reposo, césped recién segado; al cortar (o patinando, o atascado) la hierba está crecida */
.campo.corto::before,.campo.corto::after{background-image:url(${BASE}escenas/reposo_delante.webp${VER})}
.scene:not(.s-mowing):not(.slip):not(.stuckl) .campo.back::before,.scene:not(.s-mowing):not(.slip):not(.stuckl) .campo.back::after{background-image:url(${BASE}escenas/reposo.webp${VER})}
.campo .reposo{transition:opacity 1s}
.s-mowing .reposo,.slip .reposo,.stuckl .reposo{opacity:0}
.r3d:not(.s-mowing):not(.slip):not(.stuckl) .campo.front:not(.corto),.r3d.s-mowing .campo.corto,.r3d.slip .campo.corto,.r3d.stuckl .campo.corto{opacity:0}
.campo::before{left:calc(-100% + 1px);transform:scaleX(-1)}.campo::after{left:calc(100% - 1px);transform:scaleX(-1)}
.campo.front{z-index:4}
.campo img{position:absolute;left:0;top:0;width:100%;height:100%;user-select:none}
.campo .tira{top:40%;height:45%}.campo .barro{display:none}
/* el carril que va cortando: la hierba segada asoma tras una máscara cuyo borde va siempre debajo del robot (mismas
   paradas que mowpass, así van a la vez). A la vuelta pasa por lo ya cortado y la hierba crece despacio, sin saltos */
.corte{position:absolute;inset:0;z-index:0;overflow:hidden;pointer-events:none;opacity:0;transition:opacity 1s;-webkit-mask:linear-gradient(90deg,transparent 48.5%,#000 51.5%) 78% 0/300% 100% no-repeat;mask:linear-gradient(90deg,transparent 48.5%,#000 51.5%) 78% 0/300% 100% no-repeat}
@keyframes corte{0%{-webkit-mask-position:42% 0;mask-position:42% 0;opacity:1}20%{-webkit-mask-position:58% 0;mask-position:58% 0;opacity:1}25%{-webkit-mask-position:78% 0;mask-position:78% 0}55%{opacity:1;animation-timing-function:linear}97%{-webkit-mask-position:78% 0;mask-position:78% 0;opacity:0;animation-timing-function:step-end}98%{-webkit-mask-position:42% 0;mask-position:42% 0;opacity:0}100%{-webkit-mask-position:42% 0;mask-position:42% 0;opacity:1}}
.r3d.s-mowing .corte,.r3d.stuckl .corte{opacity:1}
.r3d.s-mowing .corte{animation:corte 28s ease-in-out infinite}
.campo .barro{-webkit-mask:linear-gradient(90deg,transparent,#000 14%,#000 86%,transparent);mask:linear-gradient(90deg,transparent,#000 14%,#000 86%,transparent)}
.r3d .campo{opacity:1}
.slip .campo .barro{display:block}
.golden .campo,.golden .bush{filter:sepia(.28) saturate(1.15) brightness(.86) hue-rotate(-8deg)}
.golden .bot,.golden .dockw{filter:sepia(.14) brightness(.94)}
.night .bot,.night .dockw{filter:brightness(.78) saturate(.9)}
.night.s-offline .bot{filter:grayscale(1) brightness(.5)}
.night .campo,.night .bush{filter:brightness(.34) saturate(.7) hue-rotate(12deg)}
/* espera por la lluvia: cielo cubierto y luz gris; las gotas, solo si el sensor dice que llueve ahora */
.lluvia{position:absolute;inset:0;z-index:5;overflow:hidden;pointer-events:none;opacity:0;transition:opacity .8s;background:linear-gradient(rgba(152,163,172,.62),rgba(140,152,160,.2) 38%,transparent 62%)}
.scene.rain .lluvia{opacity:1}.scene.night.rain .lluvia{opacity:.45}
.lluvia::before,.lluvia::after{content:"";position:absolute;inset:-270px -12%;display:none;rotate:7deg;will-change:transform}
.lluvia::before{background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='170' height='150'%3E%3Cpath d='M2.7 26v12M15.8 39v7M23.4 102v11M44.4 15v8M51.2 92v9M65.5 27v9M70.4 6v12M88.5 69v8M92.5 74v12M111.8 95v7M122.9 86v12M129.1 63v8M138.8 71v7M158.0 76v7M169.0 79v11' stroke='%23e6eef5' stroke-opacity='0.42' stroke-width='0.8' stroke-linecap='round'/%3E%3C/svg%3E");animation:gotas .62s linear infinite;--alto:150px}
.lluvia::after{background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='230' height='260'%3E%3Cpath d='M5.0 108v25M32.9 115v18M57.1 66v16M78.7 118v26M127.7 132v24M144.3 179v21M157.0 172v19M180.6 51v26M220.6 70v18' stroke='%23e6eef5' stroke-opacity='0.5' stroke-width='1.2' stroke-linecap='round'/%3E%3C/svg%3E");animation:gotas .58s linear infinite;--alto:260px}
.scene.gotas .lluvia::before,.scene.gotas .lluvia::after{display:block}
@keyframes gotas{to{transform:translateY(var(--alto))}}
.scene.rain:not(.night) .campo{filter:saturate(.55) brightness(.74)}
.scene.rain:not(.night) .bot,.scene.rain:not(.night) .dockw{filter:saturate(.8) brightness(.86)}
.s-offline .campo,.s-offline .bush{filter:grayscale(.9) brightness(.62)}
.night.s-offline .campo,.night.s-offline .bush{filter:grayscale(.85) brightness(.45)}
.dockw{z-index:1}.bot{z-index:2}
/* la mata donde se clavó: a la altura del morro, con el pie fundido en la hierba (sin él parecía una maceta flotando) */
.bush{position:absolute;left:50%;bottom:7%;width:min(40%,200px);margin-left:max(-38%,-190px);pointer-events:none;opacity:0;transform:translateY(8px);transition:opacity .5s,transform .5s}
.bush.front{bottom:9%;margin-left:max(-35%,-175px);width:min(34%,170px)}
.bush img{filter:brightness(1.12) saturate(.8);-webkit-mask:linear-gradient(#000 62%,transparent 73%);mask:linear-gradient(#000 62%,transparent 73%);display:block;width:100%;height:auto}
.bush.back{z-index:1}.bush.front{z-index:4}
.stuckl .bush{opacity:1;transform:none}
.rear{position:absolute;inset:0;z-index:2;pointer-events:none}
.rear .fx{position:absolute;inset:0}
.mudfx{position:absolute;inset:0;display:none}.slip .mudfx{display:block}
.mudfx i{position:absolute;bottom:15%;left:79%;opacity:0;animation:mudfly .8s infinite,mudback .8s linear infinite;background:url(${BASE}escenas/grumos.webp${VER}) calc(var(--k) * 100% / 7) 50%/800% 100% no-repeat;filter:drop-shadow(0 1px 1px rgba(0,0,0,.45))}
@keyframes mudfly{0%{opacity:0;transform:scale(.5);animation-timing-function:cubic-bezier(.2,.6,.5,1)}10%{opacity:1}42%{transform:translateY(var(--dy)) rotate(80deg);animation-timing-function:cubic-bezier(.5,0,.8,.4)}88%{opacity:1}100%{opacity:0;transform:translateY(5px) rotate(200deg)}}
@keyframes mudback{to{translate:var(--dx) 0}}   /* a lo ancho va siempre igual de rápido; arriba y abajo, con la gravedad: sale de la rueda de atrás y cae en el charco */
.slip .bot img{animation:slipjit 1.7s ease-in-out infinite;transform-origin:30% 86%;-webkit-mask:linear-gradient(#000 83%,transparent 88%);mask:linear-gradient(#000 83%,transparent 88%)}   /* el pie de las ruedas, metido en el barro */
@keyframes slipjit{0%,100%{transform:none}16%{transform:translateX(-1.6%) rotate(-.5deg)}30%{transform:translateX(-1.1%) rotate(.3deg)}52%{transform:translateX(.7%) rotate(1.1deg)}66%{transform:translateX(.3%) rotate(.7deg)}80%{transform:translateX(-.5%) rotate(.9deg)}}   /* tira hacia delante, no agarra, y vuelve al hoyo hundiendo la parte de atrás */
.stuckl .bot img{animation:wobble 2.8s ease-in-out infinite}
@keyframes wobble{50%{transform:rotate(1.1deg)}}
/* mismas posiciones y tamaños que la app (escena de 238 px, como la app en un móvil: el render y el jardín comparten cámara) */
.r3d .bot{bottom:12%;width:min(64%,310px)}
.r3d.s-mowing .bot{width:min(68%,310px)}
.ld3d .bot,.ld3d .dockw{--ty:23.7%;translate:0 var(--ty)}  /* sus imágenes traen más margen por debajo de las ruedas */
.r3d.slip .bot{width:min(54%,310px);bottom:27%}   /* a la altura del charco: dentro de él, no delante */
.r3d.stuckl .bot{bottom:17%}
.r3d.s-upside .bot.bot{translate:none;bottom:10%;width:min(68%,310px)}   /* render propio, patas arriba de verdad (volcado.py) */
.r3d.s-lifted .bot{bottom:30%}
.r3d.s-docked .bot,.r3d.s-charging .bot{left:50%;bottom:17%;width:min(58%,310px)}
.r3d.s-homing .bot,.r3d.s-leaving .bot{bottom:17%;width:min(58%,310px)}
.dockw{bottom:16%;width:min(58%,310px)}
.s-mowing .bot{animation:mowpass 14s ease-in-out infinite}
@keyframes mowpass{0%,90%,100%{translate:16cqw var(--ty,0px)}40%,50%{translate:-16cqw calc(var(--ty,0px) - 2px)}}
@keyframes home3d{from{translate:82cqw var(--ty,0px)}to{translate:-82cqw var(--ty,0px)}}
@keyframes leave3d{0%,8%{translate:0 var(--ty,0px)}100%{translate:24cqw var(--ty,0px)}}
@media (prefers-reduced-motion:reduce){button[aria-busy=true]{animation:none;opacity:.6}.scene *,.scene *::before,.scene *::after{animation:none!important}}
`;

const HTML = `
<ha-card>
  <div class="rbar" id="rbar" hidden></div>
  <div class="scene" id="scene">
    <div class="dockw"><img class="dock3d" alt="" draggable="false"><i class="led"></i></div>
    <div class="campo back"><img src="${BASE}escenas/siega_alto.webp${VER}" alt="" draggable="false"><img class="reposo" src="${BASE}escenas/reposo.webp${VER}" alt="" draggable="false"><img class="barro" src="${BASE}escenas/barro_fondo.webp${VER}" alt="" draggable="false" loading="lazy"></div>
    <div class="corte"><div class="campo"><img class="tira" src="${BASE}escenas/siega/vuelta_11.webp${VER}" alt="" draggable="false"></div></div>
    <div class="bush back"><img src="${BASE}escenas/hierba_atras.webp${VER}" alt="" draggable="false"></div>
    <div class="bot"><div class="sh"></div><div class="b3d"><div class="rear"><div class="fx" id="fx"></div><div class="mudfx" id="mudfx"></div></div><img alt="" draggable="false"><i class="rueda" hidden></i></div><span class="glow"></span></div>
    <div class="lluvia"></div>
    <div class="bush front"><img src="${BASE}escenas/hierba_delante.webp${VER}" alt="" draggable="false"></div>
    <div class="campo front"><img src="${BASE}escenas/siega_delante.webp${VER}" alt="" draggable="false"></div>
    <div class="campo front corto"><img src="${BASE}escenas/reposo_delante.webp${VER}" alt="" draggable="false"></div>
    <div class="top">
      <span class="pill" id="pill"><svg viewBox="0 0 24 24"></svg><span></span></span>
      <span class="bat" id="bat" role="img"><i><b></b></i><span></span></span>
    </div>
  </div>
  <div class="body">
    <div class="title"><b id="name"></b><span id="next"></span></div>
    <div id="diaw" hidden><div class="dia" id="dia" role="img"></div><div class="horas" aria-hidden="true"><span>0 h</span><span>6</span><span>12</span><span>18</span><span>24</span></div></div>
    <div id="alert" role="status" aria-live="polite"></div>
  </div>
  <div class="acts">
    <button class="main" data-a="start"><svg viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg><span></span></button>
    <button data-a="pause"><svg viewBox="0 0 24 24" fill="currentColor"><path d="M6 5h4v14H6zM14 5h4v14h-4z"/></svg><span></span></button>
    <button data-a="dock"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/></svg><span></span></button>
  </div>
  <div class="chips">
    <button data-b="mow_1h"></button><button data-b="mow_3h"></button>
    <button data-b="park_next"></button><button data-b="resume_schedule"></button><button data-b="edgecut"></button><button data-b="connect"></button>
  </div>
</ha-card>`;

// entidades del McCulloch creadas antes de tener translation_key: se reconocen por su id en español
const SLUG = {bateria: 'battery', actividad: 'activity', estado: 'state', error: 'error', proximo_arranque: 'next_start',
  cargando: 'charging', averia: 'problem', en_la_base: 'in_station', levantado: 'lifted', volcado: 'upside_down',
  cortar_1_hora: 'mow_1h', cortar_3_horas: 'mow_3h', aparcar_hasta_el_proximo_turno: 'park_next',
  volver_a_la_programacion: 'resume_schedule', conectar_ahora: 'connect', programacion_tareas: 'schedule', orden_manual: 'override', modo: 'mode', ultima_conexion: 'last_seen', senal_bluetooth: 'ble_rssi'};

// al cambiar de estado el robot salta de sitio, de tamaño o de vista: el de antes se queda donde estaba y se desvanece
// mientras aparece el nuevo. Se llama ANTES de cambiar las clases y devuelve lo que hay que hacer después
// la rueda de lado: centro y radio de la llanta en la imagen (vista 0, vista 12, radio en ancho) y grados entre dos imágenes.
// Entre imagen e imagen gira solo la llanta, encima: así la rueda va seguida y no a saltos
const RUEDA = {rob3d: [[.742, .583], [.401, .583], .1, 6], rob3d_landroid: [[.702, .426], [.275, .395], .124, 20]};
// encaja en la base: frena poco a poco, siempre al mismo paso venga de donde venga
const entra = (bot, x, fin) => { const a = bot.animate([{translate: `${x}px var(--ty, 0px)`}, {translate: '0 var(--ty, 0px)'}], {duration: 1500 + x / bot.offsetWidth * 3000, easing: 'cubic-bezier(.3,.4,.5,1)'}); a.onfinish = fin; return a; };
const relevo = bot => {
  const cs = getComputedStyle(bot), op = +cs.opacity;
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return () => {};
  let ido = null;
  for (let e = bot.querySelector('img'); op > .1; e = e.parentElement) {   // copia quieta de la imagen y de lo que la coloca
    const c = e.cloneNode(false), s = getComputedStyle(e);
    c.removeAttribute('id'); c.className = ''; c.style.cssText = '';
    for (const k of ['display', 'position', 'left', 'top', 'bottom', 'width', 'height', 'transform', 'translate', 'transform-origin', 'transform-style', 'perspective', 'filter', 'mask', '-webkit-mask', 'z-index']) c.style.setProperty(k, s.getPropertyValue(k));
    if (ido) c.appendChild(ido);
    ido = c;
    if (e === bot) break;
  }
  return () => {
    if (ido) { ido.style.pointerEvents = 'none'; ido.ariaHidden = 'true'; bot.after(ido); const a = ido.animate([{opacity: op}, {opacity: 0}], {duration: 420, easing: 'ease-in'}); a.onfinish = a.oncancel = () => ido.remove(); }
    bot.animate([{opacity: 0}, {}], {duration: 420, easing: 'ease-out'});
  };
};

class McCullochRobCard extends HTMLElement {
  setConfig(config) {
    this._mias = null;  // otra configuración: se repinta con el próximo dato
    if (!config || !config.entity || !config.entity.startsWith('lawn_mower.')) throw new Error('entity: lawn_mower.xxx');
    if (config.entity_2 && !config.entity_2.startsWith('lawn_mower.')) throw new Error('entity_2: lawn_mower.xxx');
    const imageChanged = this._config && (this._config.image !== config.image || this._config.model !== config.model), prevSel = this._sel;
    this._config = config;
    this._idsBy = {};
    if (!this._robots().some(r => r.entity === this._sel)) {
      let saved = null;
      try { saved = localStorage.getItem('mcrob_sel_' + config.entity); } catch (e) { /* sin almacenamiento */ }
      this._sel = this._robots().some(r => r.entity === saved) ? saved : config.entity;
    }
    // el editor cambia la foto o el robot (p. ej. un McCulloch por un Landroid) sin recargar: fuera los
    // fotogramas y el tono del anterior
    if ((imageChanged || (prevSel && this._sel !== prevSel)) && this.shadowRoot) {
      this._fr = null;
      const scene = this.shadowRoot.getElementById('scene');
      if (scene) { scene.classList.remove('r3d', 'tint'); scene.dataset.s = ''; }
      this._setImage();
    }
  }

  _robots() {
    const c = this._config;
    return [{entity: c.entity, name: c.name}, c.entity_2 ? {entity: c.entity_2, name: c.name_2} : null].filter(Boolean);
  }

  // cambiar el nombre desde la barra: se guarda en el registro de entidades de HA (lo ve todo el mundo, en
  // cualquier móvil). Vacío = vuelve al nombre de siempre. Enter o salir del campo guarda; Esc cancela.
  _rename(rb) {
    if (!rb || this._renaming) return;
    const btn = rb.querySelector('[data-e]'), entity = btn.dataset.e, b = btn.querySelector('b');
    const inp = document.createElement('input');
    inp.value = b.textContent; inp.maxLength = 40; inp.setAttribute('aria-label', this._t('rename'));
    this._renaming = true;
    rb.replaceChildren(inp);  // fuera del botón: dentro, la barra espaciadora lo pulsaba
    inp.focus(); inp.select();
    let done = false;
    const finish = async (save, tecla) => {
      if (done) return; done = true;
      const v = inp.value.trim();
      if (save && v !== b.textContent) {
        try { await this._hass.callWS({type: 'config/entity_registry/update', entity_id: entity, name: v || null}); }
        catch (err) { alert(this._t('renameFail')); }
      }
      this._renaming = false;
      this.shadowRoot.getElementById('rbar').dataset.k = '';  // redibuja con el nombre nuevo
      this._update();
      if (tecla) this.shadowRoot.querySelector('.pen')?.focus();
    };
    inp.addEventListener('keydown', e => { if (e.key === 'Enter') finish(true, true); if (e.key === 'Escape') finish(false, true); });
    inp.addEventListener('blur', () => finish(true));
  }

  _kind(entity) { return this._hass?.entities?.[entity]?.platform === 'landroid_cloud' ? 'landroid' : 'mcculloch'; }

  // carpeta con su modelo 3D: la opción `model` («s» o «r», solo primer robot) o lo que diga el dispositivo en HA
  _dir3d(entity) {
    if (this._kind(entity) === 'landroid') return 'rob3d_landroid/';
    if (!SERIE_R) return 'rob3d/';
    const opt = entity === this._config.entity && this._config.model, dev = this._hass?.devices?.[this._hass?.entities?.[entity]?.device_id];
    return (opt ? opt === 'r' : /\brob[ -]?r ?\d|\br(600|800|1000)\b/i.test(dev?.model || '')) ? 'rob3d_r/' : 'rob3d/';
  }

  // foto: la de la opción `image` (solo primer robot), si no los renders 3D de su modelo, y si no el dibujo
  _setImage() {
    const img = this.shadowRoot.querySelector('.bot img');  // la del robot (antes en el HTML va la de la base)
    const ld = this._kind(this._sel) === 'landroid', own = this._sel === this._config.entity && this._config.image;
    const srcs = [own, BASE + this._dir3d(this._sel) + 'turn_00.webp' + VER, BASE + 'rob3d/turn_00.webp' + VER, BASE + 'robot.webp' + VER, BASE + 'robot.svg' + VER].filter(Boolean);
    img.onerror = () => { srcs.shift(); if (srcs.length) img.src = srcs[0]; else img.onerror = null; };
    // nunca el robot anterior con el nombre de este: ni su foto (sigue puesta hasta que llega la nueva) ni sus vistas
    const scene = this.shadowRoot.getElementById('scene');
    this._fr = null; scene.classList.add('loading'); img.onload = () => scene.classList.remove('loading');
    img.src = srcs[0];
    if (!own) this._load3d(ld); else scene.classList.remove('r3d', 'tint');
  }

  // Robot renderizado en Blender: 24 vistas cada 15°. Al cortar, el giro del final de cada pasada es real.
  _load3d(ld) {
    const dirs = [...new Set([this._dir3d(this._sel), 'rob3d/'])];
    const scene = this.shadowRoot.getElementById('scene');
    const tryDir = i => {
      const dir = BASE + dirs[i];
      const fr = Array.from({length: 24}, (_, k) => `${dir}turn_${String(k).padStart(2, '0')}.webp${VER}`);  // con versión: nada viejo de caché
      // con las dos vistas de lado ya se puede enseñar; las otras 22 (el giro) llegan después
      return Promise.all([fr[0], fr[12]].map(src => new Promise((ok, ko) => { const im = new Image(); im.onload = ok; im.onerror = ko; im.src = src; })))
        .then(() => ({fr, dir, tint: ld && i > 0}))
        .catch(() => (i + 1 < dirs.length ? tryDir(i + 1) : null));
    };
    const want = this._sel, sel0 = this._sel;
    tryDir(0).then(got => {
      if (want !== this._sel) return;  // ya se cambió de robot
      if (!got) {  // faltó alguna vista (wifi floja): se reintenta, si no se quedaba sin 3D hasta recargar
        if ((this._tries = (this._tries || 0) + 1) <= 5) setTimeout(() => { if (want === this._sel && this.isConnected) this._load3d(ld); }, 1500 * this._tries);
        return;
      }
      this._tries = 0;
      this._fr = got.fr; this._fr.volcado = `${got.dir}volcado.webp${VER}`; this._todas = false; this._cur = -1; this._curSrc = ''; this._wf = null;
      this._ru = RUEDA[(got.dir.match(/([^/]+)\/$/) || [])[1]];
      const giro = n => Promise.all(got.fr.map(src => new Promise((ok, ko) => { const im = new Image(); im.onload = ok; im.onerror = ko; im.src = src; })))
        .then(() => { if (this._fr === got.fr) { this._todas = true; this._wake(); } }).catch(() => { if (n < 5) setTimeout(() => { if (this._fr === got.fr && this.isConnected) giro(n + 1); }, 1500 * n); });
      giro(1); new Image().src = got.fr.volcado;   // que esté lista si vuelca
      const wf = Object.fromEntries([0, 12].map(k => { const t = String(k).padStart(2, '0'); return [k, [`${got.dir}turn_${t}.webp${VER}`, ...[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11].map(r => got.dir.includes('landroid') ? r >> 1 : r).map(r => `${got.dir}turn_${t}${r ? '_r' + r : ''}.webp${VER}`)]]; }));
      this._wr = got.dir.includes('rob3d_landroid') ? [120, .115] : got.dir.includes('rob3d_r/') ? [45, .092] : [72, .095];  // grados en que la llanta se repite y radio (m)
      Promise.all([...wf[0], ...wf[12]].map(src => new Promise((ok, ko) => { const im = new Image(); im.onload = ok; im.onerror = ko; im.src = src; })))
        .then(() => { if (this._sel === sel0) this._wf = wf; }).catch(() => {});
      scene.classList.add('r3d');
      scene.classList.toggle('tint', got.tint); scene.classList.toggle('ld3d', got.dir.includes('rob3d_landroid'));
      this.shadowRoot.querySelector('.dock3d').src = got.dir + 'base_side.webp' + VER;
      const led = this.shadowRoot.querySelector('.led');
      fetch(got.dir + 'meta.json' + VER).then(r => r.json()).then(m => {
        this._ancho = m.ancho;  // metros que abarca el ancho de la imagen
        if (m.led) { led.style.left = m.led[0] + '%'; led.style.top = m.led[1] + '%'; }
      }).catch(() => {});
      if (!this._raf) this._raf = requestAnimationFrame(() => this._tick());
    });
  }

  _tick() {
    if (!this.isConnected || !this._fr || this._lejos) { this._raf = null; return; }  // tarjeta fuera de la pantalla: se para
    const scene = this.shadowRoot.getElementById('scene'), bot = this.shadowRoot.querySelector('.bot');
    let f = 0;
    if (scene.dataset.s === 'mowing') {
      const an = bot.getAnimations().find(a => a.animationName === 'mowpass');
      const ph = an && an.currentTime != null ? (an.currentTime % 14000) / 14000 : 0;
      f = ph < .4 ? 0 : ph < .5 ? (ph - .4) / .1 * 12 : ph < .9 ? 12 : 12 + (ph - .9) / .1 * 12;
    }
    f = ((Math.round(f) % 24) + 24) % 24;
    if (!this._todas) f = f > 6 && f < 18 ? 12 : 0;   // aún llegan las vistas del giro: la de lado más parecida
    // ruedas: en las vistas de lado (0 y 12) hay 12 posiciones; giran lo que el robot avanza en pantalla (al patinar, locas)
    const s = scene.dataset.s, slip = scene.classList.contains('slip');
    let k = 0, resto = null;
    if (this._wf && (f === 0 || f === 12) && (slip || this._llega || s === 'homing' || s === 'leaving' || s === 'mowing')) {
      if (slip) k = Math.floor(performance.now() / 18) % 12;
      else {
        const w = bot.offsetWidth, x = parseFloat(getComputedStyle(bot).translate) || 0, d = this._xb == null ? 0 : x - this._xb;
        this._xb = x;
        if (Math.abs(d) < w * .3) {   // un salto grande es que la animación vuelve a empezar
          const m = d / w * (this._ancho || .787);
          this._deg = (this._deg || 0) + m / this._wr[1] * 180 / Math.PI * (f ? 1 : -1);
          this._andado = (this._andado || 0) + m; this._vaiven = (this._vaiven || 0) + ((Math.abs(m) > 2e-4 ? 1 : 0) - (this._vaiven || 0)) * .08;
        }
        resto = (((this._deg || 0) % this._wr[0]) + this._wr[0]) % this._wr[0];
        k = ((Math.floor((this._deg || 0) / (this._wr[0] / 12)) % 12) + 12) % 12;
      }
    } else { this._xb = null; if (f % 12) this._vaiven *= .9; }
    // el terreno: un cabeceo muy leve sobre la rueda de atrás, según lo que avanza. Quieto no se mueve nada
    if (!(this._vaiven >= .02) || (resto == null && f % 12 === 0)) { if (this._vaiven) { this._vaiven = 0; bot.style.rotate = bot.style.transformOrigin = ''; } }
    else { bot.style.transformOrigin = f > 6 && f < 18 ? '-30% 82%' : '30% 82%'; bot.style.rotate = ((Math.sin(this._andado * 30) + .6 * Math.sin(this._andado * 48 + 1)) * .22 * this._vaiven).toFixed(3) + 'deg'; }
    const src = s === 'upside' ? this._fr.volcado : k ? this._wf[f][k] : this._fr[f];
    this._rueda(f, src, resto);
    if (src !== this._curSrc) {
      this._curSrc = src;
      this.shadowRoot.querySelector('.bot img').src = src;
      if (f !== this._cur) this.shadowRoot.querySelector('.b3d').classList.toggle('back', f > 6 && f < 18);
      this._cur = f;
    }
    // solo se sigue animando si hace falta (cortando o en marcha): quieto, el móvil descansa
    if (s === 'mowing' || s === 'homing' || s === 'leaving' || slip || this._llega) this._raf = requestAnimationFrame(() => this._tick());
    else this._raf = null;
  }

  _rueda(f, src, resto) {
    const e = this.shadowRoot.querySelector('.rueda'), im = this.shadowRoot.querySelector('.bot img'), ru = this._ru, si = !!ru && resto != null;
    if (e.hidden === si) e.hidden = !si;
    if (!si) return;
    const [x, y] = ru[f / 12], R = ru[2], h = im.naturalHeight / im.naturalWidth || .45;
    if (e.dataset.v !== f + src) {
      e.dataset.v = f + src;
      e.style.cssText = `left:${(x - R) * 100}%;top:${(y - R / h) * 100}%;width:${R * 200}%;height:${R / h * 200}%;background:url(${src}) ${(x - R) / (1 - 2 * R) * 100}% ${(y * h - R) / (h - 2 * R) * 100}%/${50 / R}% auto no-repeat`;
    }
    e.style.transform = `rotate(${(resto % ru[3] * (f ? 1 : -1)).toFixed(2)}deg)`;
  }

  _wake() { if (this._fr && !this._raf && this.isConnected && !this._lejos) this._raf = requestAnimationFrame(() => this._tick()); }

  disconnectedCallback() { this._fuera = true; }

  connectedCallback() {
    // al volver a la pantalla, reanudar el bucle de fotogramas si estaba parado
    if (!this.shadowRoot) return;
    this._wake();
    if (this._fuera && !this._fr && this._hass) { this._tries = 0; this._setImage(); }  // se quitó a media carga: sin esto se quedaba sin 3D
  }

  static getConfigElement() { return document.createElement('mcculloch-rob-card-editor'); }

  static getStubConfig(hass) {
    const ents = Object.values(hass.entities || {});
    const e = ents.find(x => x.platform === 'mcculloch_rob' && x.entity_id.startsWith('lawn_mower.'))
      || {entity_id: Object.keys(hass.states).find(id => id.startsWith('lawn_mower.')) || 'lawn_mower.robot'};
    const ld = ents.find(x => x.platform === 'landroid_cloud' && x.entity_id.startsWith('lawn_mower.'));
    return ld && ld.entity_id !== e.entity_id ? {entity: e.entity_id, entity_2: ld.entity_id} : {entity: e.entity_id};
  }

  getCardSize() { return 6; }
  getGridOptions() { return {columns: 12, min_columns: 6, rows: 'auto'}; }

  set hass(hass) {
    const first = !this._hass, antes = this._hass;
    this._hass = hass;
    // HA avisa con cada cambio de cualquier entidad de la casa (varias veces por segundo): solo se repinta si cambió
    // algo de estos robots, o cada 20 s por las horas y el «hace 5 min»
    const s = hass.states, mias = this._mias;
    if (!first && mias && mias.sel === this._sel && antes.entities === hass.entities && antes.devices === hass.devices && antes.locale === hass.locale
      && Date.now() - mias.t < 2e4 && mias.ids.every(id => antes.states[id] === s[id])) return;
    if (!this.shadowRoot) this._build();
    else if (first) this._setImage();
    this._update();
  }

  // gallego, catalán y euskera, en español (no en inglés): los textos están en español e inglés
  // hora y fecha como las tenga cada uno en su perfil de HA (12 o 24 h): se mezclaban «10:00 AM» y «14:00»
  _hora(d, timeZone) {
    const l = this._hass?.locale, f = l?.time_format;
    return d.toLocaleTimeString(f === 'system' ? undefined : l?.language, {hour: '2-digit', minute: '2-digit', timeZone, hourCycle: f === '12' ? 'h12' : f === '24' ? 'h23' : undefined});
  }
  _hm(m) { return this._hora(new Date(2000, 0, 1, 0, Math.floor(m) % 1440)); }
  _fecha(d, timeZone) { const l = this._hass?.locale?.language; return d.toLocaleDateString(l, {weekday: 'short', timeZone}) + ' ' + d.toLocaleDateString(l, {day: 'numeric', timeZone}); }
  _lang() { const l = (this._hass?.locale?.language || this._hass?.language || 'en').slice(0, 2); return ['gl', 'ca', 'eu'].includes(l) ? 'es' : l; }
  _t(k) { return (T[this._lang()] || T.en)[k]; }

  _errText(kind, code) {
    if (!code || ['ninguno', 'none', 'no_error', 'unknown', 'unavailable'].includes(code)) return '';
    const es = !this._hass?.locale?.language || this._lang() === 'es';
    const tx = es && ERRS ? (ERRS[kind] || {})[code] || (ERRS.mcculloch || {})[code] : null;
    return tx || code.replace(/_/g, ' ').replace(/^./, x => x.toUpperCase());
  }

  _build() {
    const root = this.attachShadow({mode: 'open'});
    root.innerHTML = `<style>${CSS}</style>${HTML}`;
    // un dibujo que falla una vez (wifi floja) se pide de nuevo; el del robot ya lleva sus propios reintentos
    root.addEventListener('error', e => {
      const i = e.target, n = +(i.dataset?.n || 0), s = i.src;
      if (i.tagName === 'IMG' && !i.onerror && n < 4) { i.dataset.n = n + 1; setTimeout(() => { if (i.src === s) i.src = s; }, 1500 * (n + 1)); }
    }, true);
    this._setImage();
    errsReady.then(() => this._hass && this._update());
    const fx = root.getElementById('fx');
    for (let i = 0; i < 14; i++) {
      const b = document.createElement('b');
      b.style.left = (70 + Math.random() * 20) + '%';  // detrás del robot; gira con él
      b.style.setProperty('--k', i % 8);
      b.style.setProperty('--dx', (20 + Math.random() * 60) + 'px');
      b.style.setProperty('--dy', -(25 + Math.random() * 50) + 'px');
      b.style.animationDelay = (Math.random()) + 's';
      fx.appendChild(b);
    }
    const mud = root.getElementById('mudfx');  // barro que salta al patinar (grumos de Blender)
    for (let i = 0; i < 34; i++) {
      const m = document.createElement('i'), z = i % 9 ? 3 + Math.random() * 6 : 11;
      m.style.cssText = `--k:${i % 8};width:${z.toFixed(1)}px;height:${z.toFixed(1)}px;--dx:${(18 + Math.random() * 92).toFixed(0)}px;--dy:${-(8 + Math.random() * 46).toFixed(0)}px;animation-delay:${(-Math.random() * 2).toFixed(2)}s;animation-duration:${(.6 + Math.random() * .4).toFixed(2)}s`;
      mud.appendChild(m);
    }
    const scene = root.getElementById('scene');
    // fuera de la vista (más abajo en el panel) no se anima: el móvil descansa
    new IntersectionObserver(([e]) => { this._lejos = !e.isIntersecting; this._wake(); }).observe(scene);
    root.getElementById('rbar').addEventListener('click', e => {
      if (e.target.closest('input')) return;
      if (e.target.closest('.pen')) { this._rename(e.target.closest('.rb')); return; }
      const b = e.target.closest('[data-e]'); if (!b || b.dataset.e === this._sel) return;
      this._sel = b.dataset.e;
      try { localStorage.setItem('mcrob_sel_' + this._config.entity, this._sel); } catch (err) { /* sin almacenamiento */ }
      this._fr = null; this._tries = 0;
      // el jardín (.r3d) se queda puesto mientras llega el otro robot: al quitarlo se veía un instante sin césped
      scene.classList.remove('tint', 'swap'); scene.classList.toggle('ld3d', this._kind(this._sel) === 'landroid'); void scene.offsetWidth; scene.classList.add('swap');
      setTimeout(() => scene.classList.remove('swap'), 400);
      root.getElementById('scene').dataset.s = '';
      this._setImage();
      this._update();
    });
    root.querySelector('.acts').addEventListener('click', e => {
      const b = e.target.closest('button'); if (!b) return;
      const svc = {start: 'start_mowing', pause: 'pause', dock: 'dock'}[b.dataset.a];
      this._orden(b.dataset.a, 'lawn_mower', svc, this._sel);
    });
    root.querySelector('.chips').addEventListener('click', e => {
      const b = e.target.closest('button'); const id = b && this._ids(this._sel)[b.dataset.b];
      if (!id) return;
      this._orden(b.dataset.b, 'button', 'press', id);
    });
  }

  // mientras el robot contesta, el botón pulsado lo enseña y no se puede mandar otra vez lo mismo
  _orden(k, domain, service, id) {
    const clave = this._sel + '|' + k, van = (this._van ||= new Set());
    if (van.has(clave)) return;
    van.add(clave); this._update();
    this._call(domain, service, id).finally(() => { van.delete(clave); this._update(); });
  }

  // una orden que falla (robot que dice que no, Bluetooth cortado) sale como aviso de HA, no se pierde en silencio
  _call(domain, service, entity_id) {
    return this._hass.callService(domain, service, {entity_id}).catch(err => this.dispatchEvent(new CustomEvent('hass-notification', {
      detail: {message: /MQTT is not connected/i.test(err?.message) ? this._t('worxCut') : err?.message || String(err)}, bubbles: true, composed: true})));
  }

  // Entidades hermanas del robot, por dispositivo: el McCulloch por su clave de traducción; el Landroid por
  // clase de dispositivo y por el final del id (Landroid Cloud no usa las mismas claves en todas las versiones)
  _ids(entity) {
    const h = this._hass;
    if (h.entities !== this._entsRef) { this._idsBy = {}; this._entsRef = h.entities; }
    if (this._idsBy[entity]) return this._idsBy[entity];
    const ents = h.entities || {}, me = ents[entity], ids = {};
    const ld = this._kind(entity) === 'landroid', prefix = entity.split('.')[1] + '_';
    if (me && me.device_id) {
      for (const e of Object.values(ents)) {
        if (e.device_id !== me.device_id) continue;
        const [dom, obj] = e.entity_id.split('.'), dc = h.states[e.entity_id]?.attributes?.device_class;
        let key;
        if (!ld) key = e.translation_key || SLUG[obj.replace(prefix, '')];
        else if (dom === 'sensor' && dc === 'battery') key = 'battery';
        else if (dom === 'binary_sensor' && dc === 'battery_charging') key = 'charging';
        else if (dom === 'binary_sensor' && dc === 'moisture') key = 'rain';
        else if (dom === 'sensor' && /(^|_)error$/.test(obj)) key = 'error';
        else if (dom === 'sensor' && /(proximo_horario|next_schedule)$/.test(obj)) key = 'next_start';
        else if (dom === 'sensor' && /(ultima_actualizacion|last_update)$/.test(obj)) key = 'last_seen';
        else if (dom === 'switch' && /(modo_pausa|party_mode)$/.test(obj)) key = 'party';
        else if (dom === 'button' && /(corte_de_bordes|edge_?cut|border_?cut)$/.test(obj)) key = 'edgecut';
        if (key && !ids[key]) ids[key] = e.entity_id;
      }
    }
    return (this._idsBy[entity] = ids);
  }

  // estado resumido de un robot (el que se ve y los de la barra)
  _status(entity) {
    const h = this._hass, ids = this._ids(entity), st = k => (ids[k] ? h.states[ids[k]] : undefined);
    const on = k => st(k)?.state === 'on', mower = h.states[entity], kind = this._kind(entity);
    const val = k => { const s = st(k)?.state; return s && !['unknown', 'unavailable'].includes(s) ? s : null; };
    const act = val('activity'), state = val('state'), bat = val('battery') == null ? NaN : Number(val('battery'));
    // «unknown» = conectado pero sin leer aún el estado: tampoco se le pueden dar órdenes (la app dice lo mismo)
    const offline = !mower || ['unavailable', 'unknown'].includes(mower.state);
    const err = val('error');
    const ldErr = kind === 'landroid' && err && !['no_error', 'unknown', 'rain_delay'].includes(err);
    // la nube de Worx tarda en quitar «cargando»: si ya está cortando, saliendo o volviendo, no carga
    const charging = on('charging') && !(kind === 'landroid' && ['mowing', 'edgecut', 'starting', 'returning'].includes(mower?.state));
    const cod = kind === 'landroid' || on('problem') ? err : null, fence = mower?.state === 'escaped_digital_fence';
    const lifted = on('lifted') || cod === 'lifted', upside = on('upside_down') || cod === 'upside_down';
    const error = on('problem') || fence || state === 'error' || state === 'fatal_error' || mower?.state === 'error' || (ldErr && !lifted && !upside);
    const moving = ['mowing', 'going_out', 'going_home'].includes(act) || (!act && ['mowing', 'edgecut'].includes(mower?.state));
    // volcado manda aunque se haya perdido la conexión: es como se quedó, y hay que ir a darle la vuelta
    const s0 = offline && !upside ? 'offline' : upside ? 'upside' : lifted && !error ? 'lifted' : error ? 'error' : charging ? 'charging'
      : act === 'going_home' || mower?.state === 'returning' ? 'homing' : act === 'going_out' || mower?.state === 'starting' ? 'leaving'
      : moving ? 'mowing' : (on('in_station') || act === 'parked' || act === 'charging' || mower?.state === 'docked') ? 'docked'
      // la integración manda a «paused» también el robot apagado, esperando PIN o parado: eso no es una pausa
      : ['off', 'wait_for_safetypin', 'stopped'].includes(state) || act === 'stopped_in_garden' ? 'idle'
      : state === 'paused' || mower?.state === 'paused' ? 'paused' : 'idle';
    const rain = kind === 'landroid' && (on('rain') || err === 'rain_delay');
    // Landroid: dos situaciones que el robot no da como error y que se ven igual que en la app: en la base sin
    // cargar («falta el cable» estando ahí es que no hace contacto) y parado fuera de la base sin ningún error
    const lm = mower?.state, since = Date.now() - new Date(mower?.last_changed).getTime();
    const chargeFail = kind === 'landroid' && !offline && st('charging')?.state === 'off' && !lifted && !upside && bat < 98
      && ((lm === 'docked' && since >= 12e4) || (['docked', 'idle'].includes(lm) && err === 'wire_missing'));
    const stuck = kind === 'landroid' && !offline && !charging && !chargeFail && !lifted && !upside && lm === 'idle' && !ldErr && since >= 18e4;
    // el McCulloch que se para en el jardín pide que alguien lo atienda (los avisos al móvil ya lo dicen)
    // McCulloch en horario («en funcionamiento») pero aparcado: pasa al mandarlo a casa desde su teclado
    const parkedStay = kind !== 'landroid' && !offline && s0 === 'docked' && state === 'in_operation' && act === 'parked';
    // parado con su botón STOP: rechaza todo lo que llega por Bluetooth hasta que alguien pulse START en él
    const stopBtn = kind !== 'landroid' && !offline && state === 'stopped' && !['upside', 'lifted', 'error'].includes(s0);
    // conectado, pero hasta que alguien toque su teclado no sale: «En la base · Próximo corte» engañaba
    const teclado = kind !== 'landroid' && !offline && !['upside', 'lifted', 'error'].includes(s0) ? {wait_for_safetypin: 'pinWait', off: 'apagado'}[state] : null;
    const msg = stopBtn ? 'stopBtn' : teclado ? teclado : chargeFail ? 'chargeFail' : stuck ? 'stuck' : act === 'stopped_in_garden' && s0 === 'idle' ? 'gardenStop' : parkedStay ? 'parkedStay' : null;
    const s = msg === 'chargeFail' ? 'error' : msg === 'stopBtn' && s0 !== 'docked' ? 'idle' : s0;
    const seen = new Date(st('last_seen')?.state).getTime() || new Date(mower?.last_changed).getTime();
    const away = kind !== 'landroid' && offline && !upside && !lifted && !error && ['mowing', 'going_out', 'going_home'].includes(act) && Date.now() - seen < 3 * 3600e3;  // perdió la señal cortando: lejos del receptor
    const perdido = offline && !upside && (error || lifted);  // sin conexión, y lo último que dijo fue una avería
    return {s, msg, away, perdido, col: ['stopBtn', 'pinWait', 'apagado', 'stuck', 'gardenStop', 'parkedStay'].includes(msg) ? '#ff9f0a' : perdido ? COLOR.error : COLOR[s], bat, charging, offline, err, kind, rain, mower, ids, st,
      // averías con nombre propio, las mismas que en la app (levantado CON avería: atascado)
      caso: (s !== 'error' && !perdido) || msg ? null : lifted ? (error ? 'trapped' : 'lifted') : fence ? 'outwire' : err === 'trapped' ? 'trapped' : /slip/.test(err || '') ? 'slipping'
        : !(kind === 'landroid' ? lm === 'docked' : on('in_station')) && ['outside_wire', 'outside_working_area'].includes(err) ? 'outwire' : perdido ? 'error' : null};
  }

  _update() {
    const c = this._config, h = this._hass, r = this.shadowRoot;
    if (!this._robots().some(x => x.entity === this._sel)) this._sel = c.entity;
    const robots = this._robots();
    this._mias = {sel: this._sel, t: Date.now(), ids: ['sun.sun', ...robots.flatMap(x => [x.entity, ...Object.values(this._ids(x.entity))])]};
    // nombre: el que se le puso desde la tarjeta (registro de HA, igual en todos los móviles), si no el de la config
    const name = x => h.entities?.[x.entity]?.name || x.name || h.states[x.entity]?.attributes?.friendly_name || x.entity.split('.')[1];
    // barra de robots: solo con dos; cada uno con su foto, su color, su estado y su batería
    const bar = r.getElementById('rbar');
    bar.hidden = robots.length < 2;
    if (robots.length > 1 && !this._renaming) {
      const key = this._lang() + robots.map(x => { const q = this._status(x.entity); return [x.entity, q.s, q.msg, q.caso, q.bat, name(x), x.entity === this._sel].join('|'); }).join(';');
      if (bar.dataset.k !== key) {
        bar.dataset.k = key;
        const foco = this.shadowRoot.activeElement, vuelve = foco && bar.contains(foco) ? (foco.dataset.e ? `[data-e="${foco.dataset.e}"]` : '.pen') : null;
        bar.replaceChildren(...robots.map(x => {
          const q = this._status(x.entity), rb = document.createElement('div'), b = document.createElement('button'), on = x.entity === this._sel;
          rb.className = 'rb'; rb.appendChild(b); b.setAttribute('aria-pressed', on);
          b.dataset.e = x.entity;
          b.className = (on ? 'on ' : '') + (q.kind === 'landroid' ? 'ld' : '');
          b.innerHTML = `<img class="th" alt=""><span class="rtx"><b></b><small><i></i><span></span><em></em></small></span>`;
          if (on) rb.insertAdjacentHTML('beforeend', `<button class="pen" title="${this._t('rename')}" aria-label="${this._t('rename')}"><svg viewBox="0 0 24 24"><path d="M4 20h4L19 9l-4-4L4 16z"/><path d="M14 6l4 4"/></svg></button>`);
          b.querySelector('.th').src = `${BASE}${this._dir3d(x.entity)}icono.webp${VER}`;
          b.querySelector('i').style.setProperty('--c', q.col);
          b.querySelector('b').textContent = name(x);
          const st = q.msg ? this._t(q.msg) : q.caso ? this._t(q.caso) : q.away ? this._t('away') : q.s === 'offline' && q.kind === 'landroid' ? this._t('noLink') : this._t(q.s);
          b.querySelector('small span').textContent = st;
          b.querySelector('small em').textContent = isNaN(q.bat) || ['offline', 'upside', 'lifted', 'error', 'homing', 'leaving'].includes(q.s) || q.msg ? '' : `· ${q.bat}%`;
          return rb;
        }));
        if (vuelve) bar.querySelector(vuelve)?.focus();  // con teclado, el foco no se pierde al cambiar la batería
      }
    }
    const me = robots.find(x => x.entity === this._sel);
    const q = this._status(this._sel), {s, bat, charging, offline, kind, mower} = q;
    r.getElementById('name').textContent = mower ? name(me) : this._t('noEntity');
    const scene = r.getElementById('scene'), sc = scene.classList;
    const slip = !offline && q.caso === 'slipping', stuckl = !offline && (q.msg === 'stuck' || q.caso === 'trapped');
    const enBase = k => ['docked', 'charging'].includes(k), otra = scene.dataset.s && sc.contains('r3d') && !sc.contains('loading') && ((scene.dataset.s !== s && !(enBase(scene.dataset.s) && enBase(s))) || sc.contains('slip') !== slip || sc.contains('stuckl') !== stuckl);
    // de volver a estar en la base: sigue rodando desde donde esté (o entra por la derecha) hasta encajar, y ahí se para
    const bot = r.querySelector('.bot'), llega = otra && bot.offsetWidth && scene.dataset.s === 'homing' && enBase(s) && !matchMedia('(prefers-reduced-motion: reduce)').matches;
    const x0 = llega ? parseFloat(getComputedStyle(bot).translate) || 0 : 0, cambia = otra && x0 <= 30 ? relevo(bot) : null;
    if (scene.dataset.s !== s) {
      scene.classList.remove(...[...scene.classList].filter(k => k.startsWith('s-'))); scene.classList.add('s-' + s); scene.dataset.s = s;
      this._wake();  // pone la vista que toca al nuevo estado (y sigue animando si corta)
    }
    // luz según el sol de Home Assistant (sun.sun); sin él, por la hora
    const h24 = new Date().getHours(), alt = this._hass?.states?.['sun.sun']?.attributes?.elevation;
    scene.classList.toggle('night', alt == null ? h24 < 7 || h24 >= 21 : alt < -5);
    scene.classList.toggle('golden', alt != null && alt >= -5 && alt < 6);
    scene.classList.toggle('rain', !offline && !!q.rain); scene.classList.toggle('gotas', !offline && !!q.rain && q.st('rain')?.state === 'on');
    if (scene.classList.contains('slip') !== slip || scene.classList.contains('stuckl') !== stuckl) { scene.classList.toggle('slip', slip); scene.classList.toggle('stuckl', stuckl); this._wake(); }
    cambia?.();
    if (otra) { this._llega?.cancel(); this._llega = null; }
    if (llega) { this._llega = entra(bot, x0 > 30 ? x0 : scene.clientWidth * .82, () => { this._llega = null; }); this._wake(); }
    const pill = r.getElementById('pill');
    pill.style.setProperty('--c', q.col);
    pill.firstChild.innerHTML = ICON[s];
    const label = q.msg ? this._t(q.msg) : q.caso ? this._t(q.caso) : q.away ? this._t('away') : s === 'offline' && kind === 'landroid' ? this._t('noLink') : this._t(s);
    // la etiqueta, corta; el error concreto, en el aviso de abajo
    let detail = label;
    // y qué hacer: igual que el aviso de la app
    if (s === 'error' && !q.msg) { const e = this._errText(kind, q.err); detail = `${e && !q.caso ? `${label}: ${e}` : label}. ${this._t(kind === 'landroid' ? 'errHintLd' : 'errHintMc')}`; }
    if (s === 'lifted') detail = `${label}. ${this._t('liftedMsg')}`;
    if (s === 'upside') detail = `${label}. ${this._t('upsideMsg')}`;
    if (pill.lastChild.textContent !== label) {
      pill.lastChild.textContent = label;
      pill.classList.remove('bump'); void pill.offsetWidth; pill.classList.add('bump');
    }
    const batEl = r.getElementById('bat');
    batEl.hidden = isNaN(bat);
    if (!isNaN(bat)) {
      batEl.setAttribute('aria-label', `${this._t('battery')}: ${bat}%${charging ? ', ' + this._t('charging') : ''}${offline ? ', ' + this._t('lastData') : ''}`);
      batEl.lastChild.textContent = (charging ? '⚡ ' : '') + bat + '%';
      const fill = batEl.querySelector('b');
      fill.style.width = Math.max(4, bat * .17) + 'px';
      fill.style.setProperty('--bc', offline ? '#b9bdb9' : bat < 20 ? '#ff3b30' : bat < 40 ? '#ffc20e' : '#47d35a');
    }
    const nx = q.st('next_start');
    // sin conexión y sin nada guardado no se sabe el horario: nunca se dice «sin programación» a ciegas
    let nextTxt = this._t(offline ? 'noneOff' : 'none');
    // horario: el de ahora si el robot está conectado; si no, el último guardado en este navegador.
    // Una lista vacía con tareas contadas es una lectura fallida: no vale ni borra la copia buena.
    const key = 'mcrob_tasks_' + this._sel;
    let tasks = kind === 'landroid' ? this._slots(nx) : q.st('schedule')?.attributes?.tareas, stale = false;
    if (Array.isArray(tasks) && !tasks.length && Number(q.st('schedule')?.state) > 0) tasks = undefined;
    try {
      if (Array.isArray(tasks)) {
        const txt = JSON.stringify(tasks);
        if (localStorage.getItem(key) !== txt) localStorage.setItem(key, txt);  // solo si cambió
      } else { tasks = JSON.parse(localStorage.getItem(key) || 'null'); stale = Array.isArray(tasks); }
    } catch (e) { /* almacenamiento bloqueado: sin respaldo */ }
    const fromSchedule = Array.isArray(tasks) ? this._nextFromTasks(tasks) : null;
    // el sensor guarda el último valor: si ya pasó (robot lejos), vale más el horario
    const nxOk = nx && !['unknown', 'unavailable', ''].includes(nx.state) && new Date(nx.state) > Date.now() - 6e4;
    const until = ['mowing', 'leaving'].includes(s) ? this._until(tasks, q.st('override')) : null;
    // vuelve, carga o espera en mitad de su franja: aún puede salir hoy, «Próximo corte: el viernes» engañaba. Aparcado a propósito, no
    const slot = kind !== 'landroid' && !offline && ['homing', 'charging', 'docked', 'paused'].includes(s) && q.st('mode')?.state !== 'home' && !['forcedpark', 'forcedmow'].includes(q.st('override')?.state) ? this._until(tasks) : null;
    const park = offline ? (kind !== 'landroid' && q.st('mode')?.state === 'home' ? this._t('hold') : null) : (['mowing', 'leaving'].includes(s) && q.st('party')?.state !== 'on') ? null : this._parked(q);
    if (park) nextTxt = park;
    else if (until || slot) nextTxt = this._t(until ? 'until' : 'slot') + ' ' + (until || slot);
    else if (!nxOk && fromSchedule) {
      nextTxt = this._t('next') + ' · ' + fromSchedule + (stale || offline ? ' · ' + this._t('lastData') : '');
    } else if (nxOk) {
      // en la zona horaria que use el perfil de HA (la del servidor salvo que el usuario pida la local)
      const tz = h.locale?.time_zone === 'local' ? undefined : h.config?.time_zone;
      const d = new Date(nx.state);
      const day = x => new Date(x.toLocaleDateString('en-CA', {timeZone: tz}) + 'T00:00:00Z');
      const dd = Math.round((day(d) - day(new Date())) / 864e5);
      const tm = this._hora(d, tz);
      nextTxt = this._t('next') + ' · ' + (dd === 0 ? this._t('today') : dd === 1 ? this._t('tomorrow')
        : this._fecha(d, tz)) + ' ' + tm;
    }
    if (q.perdido || s === 'upside' || (s === 'error' && q.msg !== 'chargeFail') || ['stopBtn', 'pinWait', 'apagado', 'stuck', 'gardenStop'].includes(q.msg)) nextTxt = this._t('wontGo');   // prometer el próximo corte engañaba: hasta que alguien vaya, no sale
    r.getElementById('next').textContent = nextTxt;
    this._dia(tasks, kind);
    // fuera de alcance: cuándo se supo de él por última vez (sensor siempre disponible)
    // sin la entidad (nombre mal escrito o integración quitada) no es un problema de Bluetooth ni de la nube
    const pide = offline && kind !== 'landroid' && !!q.st('last_seen')?.attributes?.pide_emparejar && q.st('last_seen').attributes.se_oye !== false;
    let offTxt = !mower ? `${this._t('noEntity')}: ${this._sel}` : this._t(pide ? 'pairMsg' : q.perdido ? 'lostMsg' : kind === 'landroid' ? 'offlineLd' : 'offlineMsg');
    const olvida = pide && q.st('last_seen').attributes.receptor_olvida;
    if (olvida) offTxt = offTxt.replace('\n1.', () => `\n${this._t('forgets').replace('{v}', olvida)}\n1.`);
    let seen = new Date(q.st('last_seen')?.state), seenKey = 'lastSeen';
    // «Última conexión» sin dato (HA recién arrancado): al menos la última lectura, como hace la app
    if (offline && mower && isNaN(seen) && q.st('battery')?.last_updated) { seen = new Date(q.st('battery').last_updated); seenKey = 'lastReading'; }
    if (offline && !isNaN(seen)) {
      const mins = (seen - Date.now()) / 6e4;
      const rtf = new Intl.RelativeTimeFormat(h.locale?.language || 'es', {numeric: 'auto'});
      const rel = Math.abs(mins) < 120 ? rtf.format(Math.round(mins), 'minute') : Math.abs(mins) < 2880 ? rtf.format(Math.round(mins / 60), 'hour') : rtf.format(Math.round(mins / 1440), 'day');
      offTxt = `${this._t(seenKey)}: ${rel}. ${offTxt}`;
    }
    // el receptor lo oye, pero casi nada (medido en la última hora): la causa más probable del corte
    const sb = q.st('ble_rssi'), dbm = Number(sb?.state);
    if (offline && mower && kind !== 'landroid' && dbm <= -85 && Date.now() - new Date(sb.attributes.medido) < 36e5 && q.st('last_seen')?.attributes?.se_oye !== false) offTxt += (pide ? '\n' : ' ') + this._t('weak').replace('{n}', dbm);
    if (offline && s === 'upside') offTxt = `${detail} ${offTxt}`;
    if (q.perdido) { const e = this._errText(kind, q.err); if (e) offTxt = `${this._t('lastSaid')}: ${e}. ${offTxt}`; }
    // rojo solo para lo que de verdad es un fallo; atascado o parado en el jardín piden atención, en ámbar
    const [alCls, alTxt] = offline ? [q.perdido || s === 'upside' ? 'alert' : 'alert warn', offTxt] : q.msg ? [q.msg === 'chargeFail' ? 'alert' : 'alert warn', this._t(q.msg + 'Msg') + (q.msg === 'stopBtn' && s !== 'docked' ? ' ' + this._t('drains') : '')]
      : ['upside', 'lifted', 'error'].includes(s) ? ['alert', detail]
      : q.rain && !['mowing', 'leaving'].includes(s) ? ['alert info', this._t('rain')] : ['', ''];
    const alEl = r.getElementById('alert');
    // el texto viene de un sensor: siempre como texto, nunca como HTML
    if (alEl.dataset.k !== alCls + alTxt) {
      alEl.dataset.k = alCls + alTxt;
      alEl.replaceChildren();
      if (alTxt) { const div = document.createElement('div'); div.className = alCls; div.textContent = alTxt; alEl.appendChild(div); }
    }
    const va = (b, k) => b.setAttribute('aria-busy', !!this._van?.has(this._sel + '|' + k));
    r.querySelectorAll('.acts button').forEach(b => {
      b.lastChild.textContent = this._t(b.dataset.a);
      b.disabled = offline || q.msg === 'stopBtn';
      va(b, b.dataset.a);
    });
    r.querySelector('.acts').classList.toggle('ir', offline || ['upside', 'lifted', 'error'].includes(s) || ['chargeFail', 'stopBtn'].includes(q.msg));
    r.querySelector('.acts').classList.toggle('va', ['mowing', 'leaving'].includes(s) && !offline);
    r.querySelector('.acts').style.setProperty('--accent', kind === 'landroid' ? '#f38a12' : '#ffc20e');
    // cada robot con sus órdenes: el McCulloch sus botones de horas/turno, el Landroid el corte de bordes
    const chipText = {mow_1h: 'mow1', mow_3h: 'mow3', park_next: 'parkNext', resume_schedule: 'resume', edgecut: 'edgecut', connect: 'connect'};
    r.querySelectorAll('.chips button').forEach(b => {
      const conn = b.dataset.b === 'connect';
      b.textContent = this._t(conn && pide ? 'pairDone' : chipText[b.dataset.b]);
      if (conn) { b.classList.toggle('ya', pide); b.style.order = pide ? -1 : ''; }  // solo hace falta sin conexión, y es el único que entonces sirve
      b.hidden = !q.ids[b.dataset.b] || (conn && !offline);
      b.disabled = !conn && (offline || q.msg === 'stopBtn');
      va(b, b.dataset.b);
    });
  }

  // Landroid: sus franjas vienen en el sensor del próximo horario; se pasan al formato del McCulloch (sin conexión no vienen)
  _slots(nx) {
    const l = nx?.attributes?.slots;
    return Array.isArray(l) ? l.filter(x => x.duration > 0 && /^\d+:\d+/.test(x.start)).map(x => {
      const [h, m] = x.start.split(':').map(Number);
      return {start_time_in_minutes: h * 60 + m, duration_in_minutes: x.duration_extended || x.duration, ['on_' + x.day]: true};
    }) : undefined;
  }

  // aparcado a propósito (siempre, o N horas): el próximo corte del horario no se cumple
  _parked(q) {
    if (q.kind === 'landroid') return q.st('party')?.state === 'on' ? this._t('party') : null;
    if (q.st('mode')?.state === 'home') return this._t('hold');
    const o = q.st('override');
    if (o?.state !== 'forcedpark') return null;
    const end = new Date(Date.parse(o.attributes?.inicio) + Number(o.attributes?.duracion_s) * 1e3);
    if (!(end > Date.now())) return null;
    const hoy = end.toDateString() === new Date().toDateString();
    return `${this._t('parkedTo')} ${this._hora(end)}${hoy ? '' : ` (${this._fecha(end)})`}`;
  }

  // cortando: hasta qué hora, por la orden de «cortar N horas» o por la franja de ahora (también la que viene de anoche)
  // la línea del día. Sin horario ni cortes no sale: una barra vacía no dice nada
  _dia(tasks, kind) {
    const w = this.shadowRoot.getElementById('diaw'), el = w.querySelector('.dia'), e = this._sel, st = this._hass.states[e]?.state;
    const hoy = new Date(); hoy.setHours(0, 0, 0, 0);
    // lo que hizo hoy, del historial de HA: al cambiar de estado o cada 5 min
    const H = this._hist = this._hist || {}, c = H[e];
    if (st && (!c || c.st !== st || c.hoy !== +hoy || Date.now() - c.t > 3e5)) {
      H[e] = {...(c?.hoy === +hoy ? c : {pts: []}), t: Date.now(), st, hoy: +hoy};
      this._hass.callWS({type: 'history/history_during_period', start_time: hoy.toISOString(), entity_ids: [e], minimal_response: true, no_attributes: true})
        .then(r => { if (Array.isArray(r?.[e]) && H[e].hoy === +hoy) { H[e].pts = r[e].map(p => ({t: (p.lc ?? p.lu) * 1e3, v: p.s})); H[e].ok = true; this._dia2?.(); } })
        .catch(() => { /* sin historial (recorder quitado): queda lo programado */ });
    }
    const pinta = this._dia2 = () => {
      if (e !== this._sel) return;
      const DAYS = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'], dow = (hoy.getDay() + 6) % 7, now = (Date.now() - hoy) / 6e4;
      const hm = m => this._hm(m);
      const plan = [0, 1].flatMap(k => (Array.isArray(tasks) ? tasks : []).filter(t => t['on_' + DAYS[(dow + 7 - k) % 7]]).map(t => {   // 1: lo que cruza la medianoche desde ayer
        const a = t.start_time_in_minutes - k * 1440; return [Math.max(0, a), Math.min(1440, a + t.duration_in_minutes)]; })).filter(([a, b]) => b > a);
      const hecho = H[e]?.pts || [], tr = hecho.map((p, i) => ({cut: ['mowing', 'edgecut'].includes(p.v), off: p.v === 'unavailable', a: Math.max(0, (p.t - hoy) / 6e4), b: i + 1 < hecho.length ? (hecho[i + 1].t - hoy) / 6e4 : now}))
        .filter(x => x.cut ? x.b - x.a >= 1 : x.off && x.b - x.a >= 30);
      w.hidden = !plan.length && !tr.some(x => x.cut);
      if (w.hidden) return;
      const pos = (a, b) => `left:${(a / 14.4).toFixed(2)}%;width:${((b - a) / 14.4).toFixed(2)}%`, html = plan.map(([a, b]) => `<b style="${pos(a, b)}"></b>`).join('') + tr.map(x => `<u class="${x.cut ? '' : 'sd'}" style="${pos(x.a, x.b)}"></u>`).join('') + `<i style="left:${(now / 14.4).toFixed(1)}%"></i>`;
      if (el._h !== html) el.innerHTML = el._h = html;
      el.style.setProperty('--k', kind === 'landroid' ? '#f38a12' : '#ffc20e');
      const min = Math.round(tr.filter(x => x.cut).reduce((s, x) => s + x.b - x.a, 0)), ciego = !min && !H[e]?.ok ? null : tr.some(x => x.off);   // null: sin historial no se sabe si cortó
      el.setAttribute('aria-label', `${this._t('dayPlan')}: ${plan.map(([a, b]) => hm(a) + '–' + hm(b)).join(', ') || this._t('dayNone')}. ${min || ciego === false ? `${this._t('dayDone')}: ${min ? (min < 60 ? min + ' min' : Math.floor(min / 60) + ' h ' + min % 60 + ' min') : this._t('dayNone')}` : ''}${ciego ? (min ? ', ' : '') + this._t('dayBlind') : ''}`);
    };
    pinta();
  }
  _until(tasks, order) {
    const hm = m => this._hm(m);
    const now = new Date(), nowMin = now.getHours() * 60 + now.getMinutes(), today = (now.getDay() + 6) % 7;
    if (order?.state === 'forcedmow') {
      const end = new Date(Date.parse(order.attributes?.inicio) + Number(order.attributes?.duracion_s) * 1e3);
      return end > now ? hm(end.getHours() * 60 + end.getMinutes()) : null;
    }
    const DAYS = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'];
    for (const k of [0, 1]) for (const t of Array.isArray(tasks) ? tasks : []) {
      const a = t.start_time_in_minutes - k * 1440, b = a + t.duration_in_minutes;
      if (t['on_' + DAYS[(today + 7 - k) % 7]] && nowMin >= a && nowMin < b) return hm(b + k * 1440);
    }
    return null;
  }

  // próximo arranque según las franjas del robot (lunes = 0), en la hora del navegador
  _nextFromTasks(tasks) {
    const DAYS = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'];
    const now = new Date(), nowMin = now.getHours() * 60 + now.getMinutes(), today = (now.getDay() + 6) % 7;
    for (let k = 0; k < 8; k++) {
      const d = (today + k) % 7;
      const m = tasks.filter(t => t['on_' + DAYS[d]]).map(t => t.start_time_in_minutes).filter(x => k > 0 || x > nowMin).sort((a, b) => a - b)[0];
      if (m == null) continue;
      const hm = this._hm(m);
      const dia = new Date(now); dia.setDate(dia.getDate() + k);  // por fecha: sumando 24 h, el cambio de hora daba otro día
      const day = k === 0 ? this._t('today') : k === 1 ? this._t('tomorrow')
        : dia.toLocaleDateString(this._hass.locale?.language, {weekday: 'short'});
      return day + ' ' + hm;
    }
    return null;
  }
}

class McCullochRobCardEditor extends HTMLElement {
  setConfig(config) { this._config = config; this._render(); }
  set hass(hass) { this._hass = hass; this._render(); }
  _render() {
    if (!this._hass || !this._config) return;
    if (!this._form) {
      this._form = document.createElement('ha-form');
      this._form.computeLabel = s => {
        const l0 = (this._hass.locale?.language || 'en').slice(0, 2), l = ['gl', 'ca', 'eu'].includes(l0) ? 'es' : l0, t = T[l] || T.en;
        return {entity: t.pick, name: t.name, entity_2: t.pick2, name_2: t.name2, image: t.image, model: t.model}[s.name];
      };
      this._form.schema = [
        {name: 'entity', required: true, selector: {entity: {domain: 'lawn_mower'}}},
        {name: 'name', selector: {text: {}}},
        {name: 'entity_2', selector: {entity: {domain: 'lawn_mower'}}},
        {name: 'name_2', selector: {text: {}}},
        ...(SERIE_R ? [{name: 'model', selector: {select: {mode: 'dropdown', options: [{value: 's', label: 'ROB S400 / S600 / S800'}, {value: 'r', label: 'ROB R600 / R800 / R1000'}]}}}] : []),
        {name: 'image', selector: {text: {}}},
      ];
      this._form.addEventListener('value-changed', e => {
        const cfg = {...e.detail.value};
        for (const k of ['entity_2', 'name', 'name_2', 'model', 'image']) if (!cfg[k]) delete cfg[k];
        this.dispatchEvent(new CustomEvent('config-changed', {detail: {config: cfg}, bubbles: true, composed: true}));
      });
      this.appendChild(this._form);
    }
    this._form.hass = this._hass;
    this._form.data = this._config;
  }
}

// Algunas tarjetas de HACS cambian window.customElements por un polyfill de registros con ámbito después de que
// esta se haya registrado: el registro nuevo no la conoce y HA pinta «Custom element doesn't exist». Se vuelve a
// registrar (con una subclase, el mismo constructor no se puede definir dos veces) si desaparece.
function register(){
  for (const [tag, cls] of [['mcculloch-rob-card', McCullochRobCard], ['mcculloch-rob-card-editor', McCullochRobCardEditor]]) {
    if (customElements.get(tag)) continue;
    try { customElements.define(tag, class extends cls {}); } catch(e) { console.warn('mcculloch-rob-card:', e.message); }
  }
}
register();
[300, 1500, 5000, 15000].forEach(t => setTimeout(register, t));
if (!(window.customCards || []).some(c => c.type === 'mcculloch-rob-card')) {
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: 'mcculloch-rob-card', name: 'Robots cortacésped (McCulloch / Husqvarna / Landroid)',
    description: 'Uno o dos robots en una tarjeta: estado animado en 3D, batería, próximo corte, averías en español y sus órdenes', preview: true,
    documentationURL: 'https://github.com/odegaard12/ha-mcculloch-husqvarna-ble',
  });
}
