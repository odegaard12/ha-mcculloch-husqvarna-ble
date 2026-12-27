"""¿Dicen lo mismo la app y la tarjeta? Mete cientos de estados inventados en los dos robots y compara el título, la
etiqueta del dibujo y la barra de la app con la etiqueta de la tarjeta. Sale con error si se contradicen.

Uso: pip install playwright && playwright install chromium && python demo/cruce.py
"""

import functools
import http.server
import itertools
import random
import sys
import tempfile
import threading
from pathlib import Path

from construir import cambia, construir
from playwright.sync_api import sync_playwright

MC, LD = "robot_cortacesped", "landroid"
ESTADOS = ("off", "wait_for_safetypin", "stopped", "fatal_error", "pending_start", "paused", "in_operation", "restricted", "error")
ACTIVIDAD = ("none", "charging", "going_out", "mowing", "going_home", "parked", "stopped_in_garden")
AVERIAS = (None, "slipped_mower_has_slipped", "lifted", "outside_working_area", "upside_down", "trapped", "charging_system_problem")
LD_ESTADOS = ("mowing", "edgecut", "starting", "returning", "docked", "paused", "error", "idle", "escaped_digital_fence", "unavailable")
LD_AVERIAS = (None, "trapped", "lifted", "upside_down", "wire_missing", "outside_wire", "rain_delay", "battery_low")
FALLOS = ("Volcado", "Atascado", "Levantado", "Patinando", "Fuera del cable", "Con error", "Error al cargar", "Parado por atasco")
MIRA = """([id, xs]) => xs.map(x => {
  const tarjeta = parent.document.querySelector('mcculloch-rob-card').shadowRoot, t = s => document.querySelector(s).textContent.trim();
  DEMO.R[id] = x; states = Object.fromEntries(DEMO.estados().map(s => [s.entity_id, s])); render(); dispatchEvent(new Event('demo'));
  return [t('#state'), t('#sstate'), summary(ROBOTS.find(r => r.id === id)).txt, tarjeta.querySelector('#pill').textContent.trim()]; })"""


def lawn_mower(estado: str, act: str) -> str:
    """Lo mismo que hace la integración (lawn_mower.py)."""
    if estado in ("paused", "stopped", "off", "wait_for_safetypin"):
        return "paused"
    if estado in ("error", "fatal_error"):
        return "error"
    return {"going_out": "mowing", "mowing": "mowing", "going_home": "returning", "stopped_in_garden": "paused"}.get(act, "docked")


def casos():
    for est, act, err, sensor, en_base, hace in itertools.product(ESTADOS, ACTIVIDAD, AVERIAS, ("", "levantado", "volcado"), (True, False), (0, 600, 18000)):
        x = {"act": act, "estado": est, "lm": "unavailable" if hace else lawn_mower(est, act), "bat": 55, "base": en_base}
        yield MC, x | ({"err": err} if err else {}) | ({sensor: True} if sensor else {}) | ({"hace": hace} if hace else {})
    for lm, err, carga, minutos in itertools.product(LD_ESTADOS, LD_AVERIAS, (0, 1), (0.5, 12)):
        yield LD, {"lm": lm, "bat": 55, "carga": carga, "min": minutos} | ({"err": err} if err else {}) | ({"hace": 18000} if lm == "unavailable" else {})


def contradice(robot: str, titulo: str, dibujo: str, barra: str, tarjeta: str) -> bool:
    fallo = next((f for f in FALLOS if titulo.startswith(f)), None)
    if fallo == "Fuera del cable" and dibujo == "Con error":  # en la base no se dibuja fuera del cable
        dibujo = fallo
    if fallo:  # una avería se dice igual en los cuatro sitios
        return {dibujo, barra, tarjeta} != {fallo}
    return any(x in FALLOS for x in (dibujo, barra, tarjeta)) or (robot == LD and barra != tarjeta and barra != "Cortando bordes")


class Callado(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Servidor(http.server.ThreadingHTTPServer):
    request_queue_size = 128  # el navegador pide un montón de dibujos a la vez

    def handle_error(self, *a):  # el navegador corta descargas a medias: no es un fallo
        pass


def main() -> int:
    todos = list(casos())
    random.seed(1)
    todos = random.sample([c for c in todos if c[0] == MC], 1000) + [c for c in todos if c[0] == LD]
    mal = 0
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        sitio = Path(tmp) / "sitio"
        construir(sitio)
        falso = sitio / "app" / "robot_falso.js"
        falso.write_text(cambia(falso.read_text(encoding="utf-8"), "window.DEMO = {", "window.DEMO = {R, "), encoding="utf-8")
        srv = Servidor(("127.0.0.1", 0), functools.partial(Callado, directory=str(sitio)))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        nav = pw.chromium.launch()
        p = nav.new_page(viewport={"width": 1300, "height": 850})
        p.goto(f"http://127.0.0.1:{srv.server_port}/")
        p.locator("#tarjeta").scroll_into_view_if_needed()
        p.locator("mcculloch-rob-card .rbar [data-e]").nth(1).wait_for(timeout=60000)
        for n, (robot, escena) in enumerate(((MC, "cortando"), (LD, "ld_cortando"))):
            p.evaluate("e => document.querySelector('#app').contentWindow.DEMO.escena(e)", escena)
            p.wait_for_timeout(1000)
            p.locator("mcculloch-rob-card .rbar [data-e]").nth(n).click()
            suyos = [x for r, x in todos if r == robot]
            for i in range(0, len(suyos), 50):
                for x, dice in zip(suyos[i:i + 50], p.frames[1].evaluate(MIRA, [robot, suyos[i:i + 50]]), strict=True):
                    if contradice(robot, *dice):
                        mal += 1
                        if mal <= 15:
                            print(robot, " | ".join(dice), x)
        nav.close()
        srv.shutdown()
    print(f"{len(todos)} estados, {mal} contradicciones")
    return 1 if mal else 0


if __name__ == "__main__":
    sys.exit(main())
