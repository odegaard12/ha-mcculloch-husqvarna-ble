// Une la app (en el marco) con la tarjeta de Home Assistant: las dos enseñan el mismo robot inventado.
const raiz = document.documentElement, marco = document.getElementById('app'), elige = document.getElementById('elige');
const botones = [...document.querySelectorAll('[data-e]')], luces = [...document.querySelectorAll('.luz [data-luz]')];
const deUrl = () => { const e = location.hash.slice(1); return botones.some(b => b.dataset.e === e) ? e : null; };  // …/#ld_volcado abre esa situación
let escena = deUrl() || 'cortando', luz = 'dia', tarjeta, D;

for (const f of document.querySelectorAll('fieldset')) {
  const g = document.createElement('optgroup'); g.label = f.querySelector('legend').textContent;
  g.append(...[...f.querySelectorAll('button')].map(b => new Option(b.textContent, b.dataset.e))); elige.append(g);
}
const marca = () => {
  botones.forEach(b => b.setAttribute('aria-pressed', b.dataset.e === escena)); elige.value = escena;
  document.getElementById('que').textContent = botones.find(b => b.dataset.e === escena).dataset.que;
  luces.forEach(b => b.setAttribute('aria-pressed', b.dataset.luz === luz)); raiz.dataset.luz = luz;
};
const pon = e => { escena = e; history.replaceState(null, '', '#' + e); marca(); D?.escena(e); eligeRobot(); };
botones.forEach(b => b.onclick = () => pon(b.dataset.e));
addEventListener('hashchange', () => { const e = deUrl(); if (e && e !== escena) pon(e); });
elige.onchange = () => pon(elige.value);
luces.forEach(b => b.onclick = () => { luz = b.dataset.luz; RELOJ(luz); marca(); D = null; marco.src = luz === 'dia' ? 'app/' : 'app/?luz=' + luz; });

// las claves con las que la integración da nombre a cada entidad: la tarjeta las busca así
const CLAVE = {actividad: 'activity', estado: 'state', bateria: 'battery', error: 'error', averia: 'problem', cargando: 'charging', proximo_arranque: 'next_start',
  cortar_1_hora: 'mow_1h', cortar_3_horas: 'mow_3h', aparcar_hasta_el_proximo_turno: 'park_next', volver_a_la_programacion: 'resume_schedule', programacion_tareas: 'schedule', orden_manual: 'override', modo: 'mode', ultima_conexion: 'last_seen', en_la_base: 'in_station', levantado: 'lifted', volcado: 'upside_down'};
function hass(){
  const states = {}, entities = {};
  for (const s of D.estados()) {
    const ld = s.entity_id.includes('.landroid'), k = s.entity_id.split('.')[1].replace(ld ? /^landroid_?/ : /^robot_cortacesped_?/, '');
    states[s.entity_id] = s;
    entities[s.entity_id] = {entity_id: s.entity_id, platform: ld ? 'landroid_cloud' : 'mcculloch_rob', device_id: ld ? 'l' : 'm', translation_key: ld ? null : CLAVE[k] || null};
  }
  states['sun.sun'] = {entity_id: 'sun.sun', state: luz === 'noche' ? 'below_horizon' : 'above_horizon', attributes: {elevation: {dia: 48, tarde: 2, noche: -20}[luz]}};
  return {states, entities, devices: {m: {model: 'Rob S800'}, l: {}}, locale: {language: 'es'}, language: 'es',
    callService: async (domain, service, datos) => D.servicio({domain, service, ...datos}), callWS: async m => m.type.startsWith('history/') ? {[m.entity_ids[0]]: D.hoy(m.entity_ids[0])} : {}};
}
// la tarjeta está más abajo: se carga al acercarse, y así el móvil de arriba sale antes
const cerca = new Promise(ok => { const o = new IntersectionObserver(e => { if (e.some(x => x.isIntersecting)) { o.disconnect(); ok(); } }, {rootMargin: '500px'}); o.observe(document.getElementById('tarjeta')); });
const pinta = () => { if (tarjeta && D) tarjeta.hass = hass(); };
const eligeRobot = () => { if (!tarjeta || !D) return; pinta(); const n = D.robot(escena) === 'landroid' ? 1 : 0; tarjeta.shadowRoot?.querySelectorAll('.rbar [data-e]')[n]?.click(); };

async function conecta(){
  const w = marco.contentWindow;
  while (!w.DEMO || !w.document.querySelector('#rbar [data-r]')) await new Promise(r => setTimeout(r, 60));
  D = w.DEMO; w.addEventListener('demo', pinta); w.addEventListener('pagehide', () => { D = null; });
  D.escena(escena);
  if (!tarjeta) {
    await cerca;
    if (!D || tarjeta) return;
    await import('./app/static/mcculloch-rob-card.js');
    tarjeta = document.createElement('mcculloch-rob-card');
    tarjeta.setConfig({entity: 'lawn_mower.robot_cortacesped', name: 'McCulloch', entity_2: 'lawn_mower.landroid', name_2: 'Landroid'});
    tarjeta.hass = hass(); document.getElementById('tarjeta').append(tarjeta);
  }
  eligeRobot();
}
marco.addEventListener('load', conecta);
if (marco.contentDocument?.readyState === 'complete' && marco.contentWindow.DEMO) conecta();
setInterval(pinta, 5000);
marca();
