"""Capturas del README, siempre con el robot inventado: así no sale nunca un dato de un robot de verdad.

Uso: pip install playwright pillow && playwright install chromium && python demo/capturas.py [movil|tarjetas|compartir]
"""

import functools
import http.server
import io
import sys
import tempfile
import threading
from pathlib import Path

from construir import RAIZ, construir
from PIL import Image
from playwright.sync_api import sync_playwright

DOCS = RAIZ / "docs"
MOVIL = {  # nombre: (escena, pestaña, qué dejar arriba del todo)
    "panel": ("cortando", "inicio", None),
    "panel_landroid": ("ld_cortando", "inicio", None),
    "error_barro": ("patina", "inicio", None),
    "error_atascado": ("atascado", "inicio", None),
    "horario": ("cortando", "horario", None),
    "datos": ("cortando", "datos", None),
    "diario": ("cortando", "datos", "#diary"),
    "salud": ("cortando", "datos", "#health"),
}
TARJETAS = {
    "tarjeta": ("cortando", "cargando", "volviendo"),
    "landroid": ("ld_cortando", "ld_volviendo", "ld_lluvia"),
    "averias": ("atascado", "ld_volcado", "sinbluetooth"),
    "diagnostico": ("ld_sincargar", "ld_parado", "jardin"),
}


class Callado(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def imagen(png: bytes) -> Image.Image:
    return Image.open(io.BytesIO(png)).convert("RGB")


def guarda(im: Image.Image, nombre: str) -> None:
    f = DOCS / f"{nombre}.webp"
    im.save(f, quality=88, method=6)
    print(nombre, im.size, f.stat().st_size // 1024, "KB", flush=True)


def movil(nav, url: str) -> None:
    p = nav.new_page(viewport={"width": 390, "height": 884}, device_scale_factor=2, is_mobile=True, has_touch=True)
    p.goto(url + "app/")
    p.wait_for_function("window.DEMO && document.querySelector('#rbar [data-r]')")
    p.wait_for_timeout(4000)
    for nombre, (escena, vista, arriba) in MOVIL.items():
        p.evaluate("([e, v]) => { DEMO.escena(e); setTimeout(() => show(v), 300); }", [escena, vista])
        p.wait_for_timeout(2500)
        if nombre == "diario":  # atrás hasta el sábado, que tiene una parada
            for _ in range(4):
                p.evaluate("document.getElementById('dprev').click()")
                p.wait_for_timeout(400)
        p.evaluate("s => { const e = s && document.querySelector(s).closest('.card'); scrollTo(0, e ? e.getBoundingClientRect().top + scrollY - 84 : 0); }", arriba)
        p.wait_for_timeout(500)
        guarda(imagen(p.screenshot()), nombre)
    # un robot con contraseña
    p.evaluate("""() => { const f = fetch; window.fetch = async (u, o) => { const r = await f(u, o); if (!String(u).includes('api/robots')) return r;
      const l = await r.json(); l[1] = {...l[1], locked: true, open: false}; return new Response(JSON.stringify(l), {headers: {'Content-Type': 'application/json'}}); }; }""")
    p.evaluate("async () => { await loadRobots(); pickRobot('landroid'); scrollTo(0, 0); }")
    p.wait_for_timeout(1500)
    guarda(imagen(p.screenshot(clip={"x": 0, "y": 0, "width": 390, "height": 695})), "bloqueo")


def tarjetas(nav, url: str) -> None:
    p = nav.new_page(viewport={"width": 1100, "height": 1500}, device_scale_factor=1.4)
    p.goto(url)
    p.evaluate("document.getElementById('tarjeta').scrollIntoView()")
    while not p.evaluate("!!document.querySelector('mcculloch-rob-card')?.shadowRoot?.querySelector('.rbar [data-e]')"):
        p.wait_for_timeout(200)  # wait_for_function no vale: la política de la página no deja
    p.wait_for_timeout(3000)
    for nombre, escenas in TARJETAS.items():
        fotos = []
        for e in escenas:
            p.evaluate("""e => { const w = document.getElementById('app').contentWindow; w.DEMO.escena(e); w.dispatchEvent(new Event('demo'));
              document.querySelector('mcculloch-rob-card').shadowRoot.querySelectorAll('.rbar [data-e]')[w.DEMO.robot(e) === 'landroid' ? 1 : 0].click(); }""", e)
            p.wait_for_timeout(2500)
            caja = p.evaluate("(() => { const r = document.querySelector('mcculloch-rob-card').getBoundingClientRect(); return {x: r.x, y: r.y, width: r.width, height: r.height}; })()")
            fotos.append(imagen(p.screenshot(clip=caja)))
        lienzo = Image.new("RGBA", (sum(f.width for f in fotos) + 28 * (len(fotos) - 1), max(f.height for f in fotos)))
        x = 0
        for f in fotos:
            lienzo.paste(f, (x, 0))
            x += f.width + 28
        guarda(lienzo, nombre)


def compartir(nav, url: str) -> None:
    """La imagen que sale al mandar el enlace de la demostración por WhatsApp o redes."""
    p = nav.new_page(viewport={"width": 1200, "height": 630})
    p.goto(url)
    p.add_style_tag(content=".situaciones,.elige,.casa,.falta,footer{display:none!important}.jardin{padding:0 70px!important;height:630px;min-height:0!important;align-items:start;"
                    "grid-template-columns:minmax(0,1fr) 410px!important}.movil{align-self:start!important;margin-top:44px;height:780px!important}h1{font-size:104px!important;margin-top:80px!important}p{font-size:25px;max-width:22em}")
    p.wait_for_timeout(6000)
    imagen(p.screenshot()).save(RAIZ / "demo" / "compartir.jpg", quality=86, optimize=True)
    print("compartir", (RAIZ / "demo" / "compartir.jpg").stat().st_size // 1024, "KB", flush=True)


def main() -> None:
    sitio = Path(tempfile.mkdtemp()) / "sitio"
    construir(sitio)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Callado, directory=str(sitio)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_port}/"
    with sync_playwright() as pw:
        nav = pw.chromium.launch()
        for f in [globals()[x] for x in sys.argv[1:]] or [movil, tarjetas, compartir]:
            f(nav, url)
        nav.close()


if __name__ == "__main__":
    main()
