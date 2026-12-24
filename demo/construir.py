"""Monta la página de demostración: python demo/construir.py [carpeta de salida, _sitio por defecto].

Copia la app y la tarjeta tal cual y les pone delante el robot inventado (robot_falso.js). Sin servidor ni red.
"""

import re
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
AQUI = RAIZ / "demo"
APP = RAIZ / "robot_panel" / "robot"
TARJETA = RAIZ / "custom_components" / "mcculloch_rob" / "www"

CSP = ("default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; "
       "img-src 'self' data:; connect-src 'self'; base-uri 'none'; form-action 'none'; object-src 'none'")


def cambia(html: str, viejo: str, nuevo: str) -> str:
    if html.count(viejo) != 1:  # si la app cambia por dentro, que falle aquí y no a medias en la web
        raise SystemExit(f"Esperaba una vez en la app: {viejo!r} (está {html.count(viejo)})")
    return html.replace(viejo, nuevo)


def construir(sitio: Path) -> None:
    if sitio.exists():
        if not (sitio / ".demo").exists():
            raise SystemExit(f"{sitio} ya existe y no la hice yo: elige otra carpeta")
        shutil.rmtree(sitio)
    sitio.mkdir(parents=True)
    (sitio / ".demo").touch()
    (sitio / ".nojekyll").touch()
    for f in ("index.html", "pagina.css", "pagina.js", "compartir.jpg"):
        shutil.copy(AQUI / f, sitio)
    fuera = shutil.ignore_patterns("index.html*", "sw.js*", "*.webmanifest", "robot.webp", ".*")
    shutil.copytree(APP, sitio / "app" / "static", ignore=fuera)
    shutil.copy(APP / "robot_generico.webp", sitio / "app" / "static" / "robot.webp")
    for f in ("aislar.js", "robot_falso.js"):
        shutil.copy(AQUI / f, sitio / "app")
    # la tarjeta va en la misma carpeta que la app: usan los mismos dibujos y así se bajan una sola vez
    shutil.copytree(TARJETA, sitio / "app" / "static", dirs_exist_ok=True)

    html = (APP / "index.html").read_text(encoding="utf-8")
    html = cambia(html, "__APP_VERSION__", "0" * 12)
    html = cambia(html, '<link rel="manifest" crossorigin="use-credentials" href="static/manifest.webmanifest">\n', "")
    html = cambia(html, '<meta charset="utf-8">\n', '<meta charset="utf-8">\n<meta name="robots" content="noindex">\n'
                  f'<meta http-equiv="Content-Security-Policy" content="{CSP}">\n<script src="aislar.js"></script>\n<script src="robot_falso.js"></script>\n')
    html = re.sub(r"\?v=(?:\$\{[^}]*\}|\d+)", "", html)  # sin versiones: la misma dirección que pide la tarjeta
    (sitio / "app" / "index.html").write_text(html, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    destino = Path(sys.argv[1] if len(sys.argv) > 1 else RAIZ / "_sitio")
    construir(destino)
    print(f"Hecho: {destino}")
