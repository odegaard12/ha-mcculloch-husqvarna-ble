/* Robot de mentira para la página de demostración. Se carga ANTES que la app y contesta él a todo lo que la app
   pediría al servidor: no hay Home Assistant, ni robot, ni red. Todos los datos de aquí son inventados. */
(() => {
  const ahora = () => Date.now(), iso = t => new Date(t).toISOString();

  /* ---------- cómo están los robots ---------- */
  const MC = 'robot_cortacesped', LD = 'landroid', DIAS = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'];
  const nombres = {[MC]: 'McCulloch', [LD]: 'Landroid'};
  const tarea = (ini, dur, dias) => ({start_time_in_minutes: ini, duration_in_minutes: dur, ...Object.fromEntries(DIAS.map((d, i) => ['on_' + d, dias.includes(i) ? 1 : 0]))});
  let tareas = [tarea(600, 240, [0, 2, 4]), tarea(1020, 150, [5])];
  let cambiado = {fecha: new Date(Date.now() - 3 * 864e5).toISOString(), aqui: true, antes: [tarea(600, 240, [0, 2, 4])]};
  let franjas = [2, 3].map(i => ({day: DIAS[i], start: i === 2 ? '09:00' : '16:00', duration: 120, boundary: false})).concat({day: 'sunday', start: '10:00', duration: 90, boundary: true});
  const ajustes = {modo_eco: 'off', modo_garaje: 'off', modo_pausa: 'off', bloqueo: 'on', off_limits: 'off'};
  const numeros = {pasar_el_cable: 30, retraso_por_lluvia: 90, extension_de_tiempo: 0, par_motor: 0};
  const base = {act: 'parked', estado: 'restricted', lm: 'docked', bat: 100, base: true};
  const fuera = {act: 'stopped_in_garden', estado: 'error', lm: 'error', bat: 58, base: false};
  const ESCENAS = {
    cortando: [MC, {act: 'mowing', estado: 'in_operation', lm: 'mowing', bat: 71, base: false}],
    volviendo: [MC, {act: 'going_home', estado: 'in_operation', lm: 'returning', bat: 18, base: false}],
    cargando: [MC, {...base, act: 'charging', estado: 'in_operation', bat: 42, carga: 38}],
    patina: [MC, {...fuera, err: 'slipped_mower_has_slipped'}],
    atascado: [MC, {...fuera, err: 'lifted', levantado: true}],
    volcado: [MC, {...fuera, err: 'upside_down', volcado: true}],
    stop: [MC, {...base, act: 'none', estado: 'stopped', lm: 'idle', base: false, bat: 64}],
    pin: [MC, {...base, estado: 'wait_for_safetypin', bat: 88}],
    sinbluetooth: [MC, {...base, lm: 'unavailable', hace: 5 * 3600}],
    ld_cortando: [LD, {lm: 'mowing', bat: 64}],
    ld_cargando: [LD, {lm: 'docked', bat: 42, carga: 1}],
    ld_lluvia: [LD, {lm: 'docked', bat: 100, err: 'rain_delay', lluvia: true}],
    ld_volcado: [LD, {lm: 'error', bat: 55, err: 'upside_down', min: 12}],
    ld_levantado: [LD, {lm: 'error', bat: 55, err: 'lifted', min: 12}],
    ld_atascado: [LD, {lm: 'error', bat: 55, err: 'trapped', min: 12}],
    // solo para las capturas del README (capturas.py): lo que el robot no da como error
    jardin: [MC, {...fuera, estado: 'idle', lm: 'idle', bat: 66, min: 12}],
    ld_volviendo: [LD, {lm: 'returning', bat: 27}],
    ld_sincargar: [LD, {lm: 'docked', bat: 53, min: 12}],
    ld_parado: [LD, {lm: 'idle', bat: 70, min: 12}],
    ld_perdido: [LD, {lm: 'unavailable', bat: 43, err: 'upside_down', min: 480, hace: 8 * 3600}],
    ld_perdido2: [LD, {lm: 'unavailable', bat: 43, err: 'trapped', min: 480, hace: 8 * 3600}],
    mc_corte: [MC, {...base, lm: 'unavailable', hace: 4 * 60, dbm: -93}],
    mc_pide: [MC, {...base, lm: 'unavailable', hace: 50 * 3600, pide: true}],
    mc_aparcado: [MC, {...base, lm: 'unavailable', hace: 50 * 3600, pide: true, modo: 'home'}],
    mc_olvida: [MC, {...base, lm: 'unavailable', hace: 50 * 3600, pide: true, olvida: '2026.10.2'}],
    mc_perdido: [MC, {...fuera, lm: 'unavailable', err: 'lifted', levantado: true, hace: 5 * 3600}],
    ld_cable: [LD, {lm: 'error', bat: 55, err: 'outside_wire', min: 12}],
  };
  const R = {[MC]: {...ESCENAS.cortando[1]}, [LD]: {lm: 'docked', bat: 100}};
  let orden = null, modo = 'auto', cuchillas = 14.5, reloj = [];

  // próximo arranque de un horario; las franjas del Landroid se miran igual que las tareas del McCulloch
  function proximo(lista){
    const t = ahora(), l = [];
    for (let k = 0; k < 8; k++) for (const x of lista) { const d = new Date(t); d.setDate(d.getDate() + k); d.setHours(0, x.start_time_in_minutes, 0, 0); if (x['on_' + DIAS[(d.getDay() + 6) % 7]] && d.getTime() > t) l.push(d.getTime()); }
    return l.length ? iso(Math.min(...l)) : 'unknown';
  }
  function estados(){
    const t = ahora(), o = [], m = R[MC], l = R[LD], cambio = x => iso(t - (x.min || 1) * 6e4);
    const pon = (r, x) => (dom, k, v, attributes = {}) => o.push({entity_id: `${dom}.${r}${k ? '_' + k : ''}`, state: String(v), attributes, last_changed: cambio(x), last_updated: iso(t)});
    const a = pon(MC, m), b = pon(LD, l), si = v => v ? 'on' : 'off';
    a('lawn_mower', '', m.lm);
    const S = {
      bateria: Math.round(m.bat), estado: m.estado, actividad: m.act, modo: m.modo || modo, carga_restante: m.carga || 0, ultima_conexion: iso(t - (m.hace || 4) * 1e3), reloj_del_robot: iso(t),
      tiempo_total_en_marcha: 412.6, tiempo_total_cortando: 371.4, tiempo_total_cargando: 298.2, tiempo_total_buscando_la_base: 41.2, uso_de_las_cuchillas: cuchillas,
      choques: 96, ciclos_de_carga: 318, marcha_atras_al_salir_cm: 60, pasar_el_cable_cm: numeros.pasar_el_cable, calidad_senal_del_cable: 100, cabeceo: 2, alabeo: 1,
      nombre: 'Demo', numero_de_serie: 'DEMO-0001', version_software: 'Demostración', firmware_aplicacion: 'Demostración',
    };
    for (const k in S) a('sensor', k, S[k], k === 'ultima_conexion' ? {pide_emparejar: !!m.pide, se_oye: true, receptor_olvida: m.olvida || null} : {});
    a('sensor', 'error', m.err || 'ninguno');
    a('sensor', 'orden_manual', orden && orden.fin > t ? orden.tipo : 'none', orden ? {inicio: iso(orden.t0), duracion_s: (orden.fin - orden.t0) / 1e3} : {inicio: null, duracion_s: 0});
    a('sensor', 'senal_bluetooth', m.dbm || -67, {medido: iso(t - 4 * 6e4), peor_24h: -74, mejor_24h: -58});
    a('sensor', 'programacion_tareas', tareas.length, {tareas, cambio: cambiado}); a('sensor', 'proximo_arranque', proximo(tareas));
    for (const k of ['cortar_1_hora', 'cortar_3_horas', 'aparcar_hasta_el_proximo_turno', 'volver_a_la_programacion', 'conectar_ahora']) a('button', k, 'unknown');
    const sab = PARADA(), aviso = {fecha: iso(sab), codigo: 0, texto: 'slipped_mower_has_slipped', descripcion: '', gravedad: 1};
    a('sensor', 'ultimo_aviso', aviso.texto, {total: 1, avisos: [aviso]});
    a('sensor', 'ultimo_incidente', aviso.texto, {incidentes: [{fecha: aviso.fecha, texto: aviso.texto, bateria: 66, minutos_fuera: 48, inclinacion: 9}]});
    for (const [k, v] of Object.entries({cargando: m.act === 'charging', averia: m.err, en_la_base: m.base, levantado: m.levantado, volcado: m.volcado, choque: false, pin_aceptado: true})) a('binary_sensor', k, si(v));
    for (const k of ['modo_eco', 'modo_garaje']) a('switch', k, ajustes[k]);
    a('number', 'pasar_el_cable', numeros.pasar_el_cable, {min: 20, max: 40, step: 1});

    b('lawn_mower', '', l.lm);
    const T = {bateria: Math.round(l.bat), error: l.err || 'no_error', progreso_diario: 100, ultima_actualizacion: iso(t - (l.hace || 40) * 1e3), intensidad_de_senal: -61, numero_de_serie: 'DEMO-0002',
      retraso_por_lluvia_restante: l.lluvia ? 55 : 0, distancia_total_recorrida: 512, tiempo_total_de_funcionamiento_del_cortacesped: 260, tiempo_total_de_uso_de_las_cuchillas: 248, ciclos_de_carga_totales_de_la_bateria: 204};
    for (const k in T) b('sensor', k, T[k], k === 'bateria' ? {device_class: 'battery'} : k === 'retraso_por_lluvia_restante' ? {unit_of_measurement: 'min'} : {});
    b('sensor', 'proximo_horario', proximo(franjas.map(f => tarea(toMin(f.start), f.duration, [DIAS.indexOf(f.day)]))), {slots: franjas.map(f => ({...f, duration_extended: Math.round(f.duration * (1 + numeros.extension_de_tiempo / 100))})), schedule_entries: franjas});
    b('binary_sensor', 'cargando', si(l.carga), {device_class: 'battery_charging'}); b('binary_sensor', 'sensor_de_lluvia', si(l.lluvia), {device_class: 'moisture'});
    for (const k of ['modo_pausa', 'bloqueo', 'off_limits']) b('switch', k, ajustes[k]);
    for (const k of ['retraso_por_lluvia', 'extension_de_tiempo', 'par_motor']) b('number', k, numeros[k], {min: k === 'retraso_por_lluvia' ? 0 : -50, max: k === 'retraso_por_lluvia' ? 300 : 50, step: k === 'retraso_por_lluvia' ? 30 : 10});
    return o;
  }

  /* ---------- historial: sale del horario, con una parada el sábado ---------- */
  const hoy0 = () => { const d = new Date(); d.setHours(0, 0, 0, 0); return d; };
  const PARADA = () => { const d = hoy0(); d.setDate(d.getDate() - 4); d.setHours(17, 48); return d.getTime(); };
  function vida(id){  // [{t, v, bat}] de los últimos 7 días
    const out = [], hoy = hoy0(), cortes = id === MC ? {0: [600, 840], 2: [600, 840], 4: [600, 840], 5: [1020, 1170]} : {2: [540, 660], 3: [960, 1080], 6: [600, 690]};
    for (let k = 7; k >= 0; k--) {
      const d = new Date(hoy); d.setDate(d.getDate() - k); const c = cortes[(d.getDay() + 6) % 7], p = (min, v, bat) => out.push({t: d.getTime() + min * 6e4, v, bat});
      p(0, 'parked', 100); if (!c) continue;
      p(c[0], 'mowing', 100); if (c[1] - c[0] < 200) { p(c[1] - 6, 'going_home', 30); p(c[1], 'charging', 26); p(c[1] + 70, 'parked', 100); continue; }
      p(c[0] + 90, 'going_home', 22); p(c[0] + 97, 'charging', 18); p(c[0] + 160, 'mowing', 100); p(c[1] - 5, 'going_home', 32); p(c[1], 'charging', 29); p(c[1] + 65, 'parked', 100);
    }
    return out.filter(x => x.t <= ahora());
  }
  function historial(q){
    const id = q.get('r') === LD ? LD : MC, e = q.get('e'), desde = ahora() - (Number(q.get('d')) || 1) * 864e5, v = vida(id);
    const LMV = {mowing: 'mowing', going_home: 'returning', charging: 'docked', parked: 'docked'};
    let s;
    if (e === 'actividad') s = v.map(x => ({t: x.t, v: id === LD ? LMV[x.v] : x.v})).concat({t: ahora() - 6e4, v: id === LD ? R[LD].lm : R[MC].act});
    else if (e === 'errores') s = [{t: desde, v: id === LD ? 'no_error' : 'ninguno'}].concat(id === MC ? [{t: PARADA(), v: 'slipped_mower_has_slipped'}, {t: PARADA() + 14 * 6e4, v: 'ninguno'}] : [], R[id].err && !R[id].lluvia ? [{t: ahora() - 6e4, v: R[id].err}] : []);
    else if (e === 'contador') { let h = 371.4, u = null; s = v.map(x => { if (u && u.v === 'mowing') h += (x.t - u.t) / 36e5; u = x; return {t: x.t, v: h.toFixed(2)}; }); }
    else if (e) s = [{t: desde, v: '0'}];
    else { s = []; v.forEach((x, i) => { const y = v[i + 1] || {t: ahora(), bat: R[id].bat}; for (let k = 0; k < 6; k++) s.push({t: x.t + (y.t - x.t) * k / 6, v: String(Math.round(x.bat + (y.bat - x.bat) * k / 6))}); }); s.push({t: ahora(), v: String(Math.round(R[id].bat))}); }
    // parado con STOP en el césped: va gastando un 1 % cada 8 minutos
    if (!e && id === MC && R[MC].estado === 'stopped') s = s.filter(x => x.t < ahora() - 96 * 6e4).concat(Array.from({length: 13}, (_, i) => ({t: ahora() - (12 - i) * 8 * 6e4, v: String(Math.round(R[MC].bat) + 12 - i)})));
    if (R[id].hace && e === 'actividad') { const c = ahora() - R[id].hace * 1e3; s = s.filter(x => x.t < c).concat({t: c, v: 'unavailable'}); }
    const antes = s.filter(x => x.t < desde).at(-1);
    return (antes ? [{t: desde, v: antes.v}] : []).concat(s.filter(x => x.t >= desde)).map(x => ({t: iso(x.t), v: x.v}));
  }

  /* ---------- las órdenes: el robot de mentira obedece y pasa por los mismos estados que uno de verdad ---------- */
  const avisa = () => { try { poll(); } catch (e) {} dispatchEvent(new Event('demo')); };
  const luego = (s, f) => reloj.push(setTimeout(() => { f(); avisa(); }, s * 1e3));
  const para = () => { reloj.forEach(clearTimeout); reloj = []; };
  function sal(id){
    para(); const b = R[id].bat;
    if (id === LD) { R[LD] = {lm: 'starting', bat: b}; luego(4, () => { R[LD] = {lm: 'mowing', bat: b}; }); return; }
    const enBase = R[MC].base; R[MC] = {act: enBase ? 'going_out' : 'mowing', estado: 'in_operation', lm: 'mowing', bat: b, base: false};
    if (enBase) luego(5, () => { R[MC].act = 'mowing'; });
  }
  function vuelve(id){
    para(); const b = R[id].bat;
    if (R[id].lm === 'docked') return;
    if (id === LD) { R[LD] = {lm: 'returning', bat: b}; luego(6, () => { R[LD] = {lm: 'docked', bat: b, carga: 1}; }); return; }
    R[MC] = {act: 'going_home', estado: 'in_operation', lm: 'returning', bat: b, base: false};
    luego(6, () => { R[MC] = {...base, act: 'charging', bat: b, carga: Math.round((100 - b) * .8)}; });
  }
  function pausa(id){ para(); R[id] = {...R[id], lm: 'paused', ...(id === MC ? {act: 'none', estado: 'paused'} : {})}; }
  function servicio({domain, service, entity_id, value}){
    const id = entity_id.includes(LD) ? LD : MC, k = entity_id.split('.')[1].slice(id.length + 1);
    if (domain === 'lawn_mower') { orden = null; ({start_mowing: sal, dock: vuelve, pause: pausa}[service] || (() => {}))(id); }
    else if (domain === 'switch') ajustes[k] = service === 'turn_on' ? 'on' : 'off';
    else if (domain === 'number') numeros[k] = Number(value);
    else if (k === 'volver_a_la_programacion') { modo = 'auto'; orden = null; if (R[MC].base) sal(MC); }
    else if (k === 'aparcar_hasta_nuevo_aviso') { modo = 'home'; orden = null; vuelve(MC); }
    else if (k === 'conectar_ahora') { para(); R[MC] = {...base}; }
    else if (k.startsWith('aparcar')) { orden = null; vuelve(MC); }
    else if (/^cortar_\d/.test(k)) durante(MC, 'cortar', Number(k.match(/\d/)[0]));
    else if (k === 'corte_de_bordes') sal(LD);
    else if (/cuchillas/.test(k)) cuchillas = 0;
  }
  function durante(id, accion, horas){
    if (id === MC) { modo = 'auto'; orden = {tipo: accion === 'cortar' ? 'forcedmow' : 'forcedpark', t0: ahora(), fin: ahora() + horas * 36e5}; }
    accion === 'cortar' ? sal(id) : vuelve(id);
  }
  const toMin = h => Number(h.slice(0, 2)) * 60 + Number(h.slice(3));
  const NO = {error: 'En la demostración esto no se puede cambiar'};
  function api(ruta, q, c){
    switch (ruta) {
      case 'sesion': return {pin: false, pin_len: 0, ok: true};
      case 'version': return {v: '000000000000'};
      case 'robots': return [{id: MC, name: nombres[MC], kind: 'mcculloch', locked: false, open: true}, {id: LD, name: nombres[LD], kind: 'landroid', locked: false, open: true}];
      case 'estado': return estados();
      case 'historial': return historial(q);
      case 'servicio': servicio(c); break;
      case 'durante': durante(c.r, c.accion, c.horas); break;
      case 'programacion': cambiado = {fecha: iso(ahora()), aqui: true, antes: tareas}; if (c.tasks.length) modo = 'auto'; tareas = c.tasks.map(t => { const a = toMin(t.start), z = toMin(t.end); return tarea(a, z > a ? z - a : z + 1440 - a, t.days.map(d => typeof d === 'number' ? d : DIAS.indexOf(d))); }); break;
      case 'franja': {
        const fuera = c.op === 'edit' ? [c.current_day, c.current_start] : [c.day, c.start];
        if (c.op !== 'add') franjas = franjas.filter(f => !(f.day === fuera[0] && f.start === fuera[1]));
        if (c.op !== 'delete') franjas.push({day: c.day, start: c.start, duration: Number(c.duration), boundary: !!c.boundary});
        break;
      }
      case 'robots/nombre': nombres[c.id] = String(c.name).slice(0, 30); break;
      case 'logout': break;
      default: return null;  // contraseñas y avisos: no hay servidor donde guardarlos
    }
    return {ok: true};
  }
  const pide = window.fetch.bind(window);
  window.fetch = async (url, op = {}) => {
    const u = new URL(url, location.href), m = u.pathname.match(/\/api\/(.+)$/);
    if (!m) return u.origin === location.origin ? pide(url, op) : Promise.reject(new TypeError('sin red en la demostración'));
    await new Promise(r => setTimeout(r, op.method ? 350 : 30));
    const r = api(m[1], u.searchParams, op.body ? JSON.parse(op.body) : {});
    if (op.method) setTimeout(avisa, 50);
    return new Response(JSON.stringify(r || NO), {status: r ? 200 : 403, headers: {'Content-Type': 'application/json'}});
  };

  // lo que usa la página de fuera: elegir situación y dar los mismos datos a la tarjeta de Home Assistant
  // el historial del cortacésped tal como lo da HA a la tarjeta: estado y segundos
  const hoy = id => historial(new URLSearchParams({r: id.split('.')[1], e: 'actividad'})).map(p => ({s: {going_out: 'mowing', going_home: 'returning', charging: 'docked', parked: 'docked', none: 'idle'}[p.v] || p.v, lu: Date.parse(p.t) / 1e3}));
  window.DEMO = {hoy, estados, servicio: x => { servicio(x); avisa(); }, robot: e => ESCENAS[e][0],
    escena(e){ para(); orden = null; modo = 'auto'; const [id, x] = ESCENAS[e]; R[id] = {...x}; pickRobot(id); show('inicio'); avisa(); loadHistory(); }};
  setInterval(() => { for (const x of Object.values(R)) { const c = x.act === 'charging' || x.carga; if (c && x.bat < 100) x.bat += .3; else if (x.lm === 'mowing' && x.bat > 20) x.bat -= .1; } }, 6e3);
})();
