// Service worker de «Mi robot»: guarda la carcasa de la app para que abra al instante y
// sin red; los datos (api/) van siempre a la red y nunca se sirven de caché.
// Rutas relativas al ámbito del worker: funciona en la raíz (Pi) y bajo el ingress de HA.
const CACHE = 'mi-robot-v85';
// las vistas del robot (animaciones) también: sin red, un robot que no se ha mirado antes no se quedaba sin dibujo
const vistas = (dir, vFrames, vBase) => [
  ...Array.from({length: 24}, (_, k) => `static/${dir}/turn_${String(k).padStart(2, '0')}.webp?v=${vFrames}`),
  ...['00', '12'].flatMap(t => [1, 2, 3, 4, 5].map(r => `static/${dir}/turn_${t}_r${r}.webp?v=${vFrames}`)),   // ruedas girando
  `static/${dir}/base_side.webp?v=${vBase}`, `static/${dir}/icono.webp?v=1`, `static/${dir}/meta.json?v=${vBase}`];
const SHELL = ['./', 'static/manifest.webmanifest', 'static/icon-192.png?v=7', 'static/icon-512.png?v=7',
               'static/robot_generico.webp?v=1', 'static/robot.webp?v=6', 'static/errores_es.json?v=1', 'static/escenas/hierba_atras.webp?v=1', 'static/escenas/hierba_delante.webp?v=1', 'static/escenas/cesped.webp?v=1', 'static/escenas/siega_alto.webp?v=1', 'static/escenas/siega_delante.webp?v=1', 'static/escenas/barro_fondo.webp?v=1', 'static/escenas/grumos.webp?v=1', 'static/escenas/recortes.webp?v=1', ...['ida', 'vuelta'].flatMap(k => Array.from({length: 12}, (_, i) => `static/escenas/siega/${k}_${String(i).padStart(2, '0')}.webp?v=1`)),
               ...vistas('rob3d', 2, 3), ...vistas('rob3d_landroid', 3, 1)];
const SCOPE = new URL(self.registration.scope).pathname;

self.addEventListener('install', e => {
  // de uno en uno: si falta alguno (p. ej. la foto, que no va en el repo) el resto se guarda igual
  e.waitUntil(caches.open(CACHE).then(c => Promise.all(SHELL.map(u => c.add(u).catch(() => {}))))
    .then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

// Avisos push: los manda la Pi cuando el robot tiene un problema (ver push.py)
self.addEventListener('push', e => {
  let d = {};
  try { d = e.data ? e.data.json() : {}; } catch (_) { d = {body: e.data ? e.data.text() : ''}; }
  e.waitUntil(self.registration.showNotification(d.title || 'Mi robot', {
    body: d.body || '', tag: d.tag || 'robot', renotify: true,
    icon: 'static/icon-192.png?v=7', badge: 'static/icon-192.png?v=7', data: {url: d.url || './'},
  }));
});
// Al tocar el aviso: si la app ya está abierta, se trae al frente; si no, se abre
self.addEventListener('notificationclick', e => {
  e.notification.close();
  const url = new URL(e.notification.data?.url || './', self.registration.scope);
  e.waitUntil(clients.matchAll({type: 'window', includeUncontrolled: true}).then(cs => {
    // con la app abierta se trae al frente y se le dice qué robot es el del aviso (abre ese, no el que se veía)
    for (const c of cs) if (c.url.startsWith(self.registration.scope)) { c.postMessage({robot: url.searchParams.get('r')}); return c.focus(); }
    return clients.openWindow(url.href);
  }));
});

self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  const rel = url.pathname.startsWith(SCOPE) ? url.pathname.slice(SCOPE.length) : url.pathname;
  if (e.request.method !== 'GET' || url.origin !== location.origin || rel.startsWith('api/')) return;
  const red = () => fetch(e.request).then(r => {
    if (r.ok) { const copy = r.clone(); caches.open(CACHE).then(c => c.put(e.request, copy)).catch(() => {}); }
    return r;
  });
  // Dibujos con versión (?v=): no cambian nunca con la misma versión, así que de la caché (abre mucho antes).
  if (url.searchParams.has('v')) { e.respondWith(caches.match(e.request).then(r => r || red())); return; }
  // Lo demás, red primero (para recibir siempre la última versión) y caché si no hay red.
  if (e.request.mode !== 'navigate') { e.respondWith(red().catch(() => caches.match(e.request).then(r => r || Response.error()))); return; }
  // La página: si el servidor está caído (5xx) o tarda más de 6 s, la copia guardada, que enseña los últimos datos.
  const copia = () => caches.match(e.request, {ignoreSearch: true}).then(r => r || caches.match(SCOPE));
  const pagina = red().then(async r => r.status >= 500 ? (await copia()) || r : r, async () => (await copia()) || Response.error());
  e.respondWith(Promise.race([pagina, new Promise(ok => setTimeout(ok, 6000)).then(copia).then(r => r || pagina)]));
});
