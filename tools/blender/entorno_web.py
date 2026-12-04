"""Pasa los renders de entorno.py (césped y hierba alta) a WebP en robot_panel/robot/escenas.
Uso: python tools/blender/entorno_web.py <carpeta_png> <carpeta_destino>"""
import sys
from pathlib import Path
from PIL import Image, ImageChops

SRC, DST = Path(sys.argv[1]), Path(sys.argv[2])
DST.mkdir(parents=True, exist_ok=True)
if (SRC / "cesped.png").exists():
    Image.open(SRC / "cesped.png").convert("RGB").resize((384, 384), Image.LANCZOS).save(DST / "cesped.webp", "WEBP", quality=80)
names = tuple(n for n in ("hierba_atras", "hierba_delante") if (SRC / f"{n}.png").exists())
ims = {n: Image.open(SRC / f"{n}.png").convert("RGBA") for n in names}
box = None
for im in ims.values():
    b = im.getchannel("A").point(lambda a: 255 if a > 60 else 0).getbbox()
    box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
for n, im in ims.items():
    c = im.crop(box)
    c = c.resize((700, round(c.height * 700 / c.width)), Image.LANCZOS)
    c.save(DST / f"{n}.webp", "WEBP", quality=84, method=4)
    print(n, c.size, (DST / f"{n}.webp").stat().st_size // 1024, "KB")
# jardín entero (alto / cortado / hierba de delante): mismo tamaño las tres para que encajen al superponerlas
for n in ("campo_corto", "campo_alto", "campo_delante"):
    f = SRC / f"{n}.png"
    if f.exists():
        im = Image.open(f).convert("RGBA").resize((1050, 700), Image.LANCZOS)
        im.save(DST / f"{n}.webp", "WEBP", quality=80, method=4)
        print(n, (DST / f"{n}.webp").stat().st_size // 1024, "KB")
# siega: fondo entero y capa de delante, y de cada fotograma solo la tira del carril (filas 40-85 %, lo único que cambia)
if (SRC / "siega_alto.png").exists():
    W, H = 1050, 700
    for n in ("siega_alto", "siega_delante"):
        Image.open(SRC / f"{n}.png").convert("RGBA").resize((W, H), Image.LANCZOS).save(DST / f"{n}.webp", "WEBP", quality=80, method=4)
    (DST / "siega").mkdir(exist_ok=True)
    for f in sorted(SRC.glob("siega_ida_*.png")) + sorted(SRC.glob("siega_vuelta_*.png")):
        im = Image.open(f).convert("RGBA").resize((W, H), Image.LANCZOS).crop((0, int(H * .40), W, int(H * .85)))
        im.save(DST / "siega" / (f.stem.replace("siega_", "") + ".webp"), "WEBP", quality=78, method=4)
    print("siega", sum(p.stat().st_size for p in (DST / "siega").glob("*.webp")) // 1024, "KB")
if (SRC / "barro_fondo.png").exists():   # charco de barro en el jardín (patina)
    Image.open(SRC / "barro_fondo.png").convert("RGBA").resize((1050, 700), Image.LANCZOS).save(DST / "barro_fondo.webp", "WEBP", quality=80, method=4)
    print("barro_fondo", (DST / "barro_fondo.webp").stat().st_size // 1024, "KB")
if (SRC / "grumos.png").exists():   # 8 grumos de barro en tira (celdas iguales): la web elige uno por grumo
    Image.open(SRC / "grumos.png").convert("RGBA").resize((512, 64), Image.LANCZOS).save(DST / "grumos.webp", "WEBP", quality=85, method=4)
if (SRC / "recortes.png").exists():   # 8 recortes de hierba en tira: los que saltan de la cuchilla al cortar
    Image.open(SRC / "recortes.png").convert("RGBA").resize((512, 64), Image.LANCZOS).save(DST / "recortes.webp", "WEBP", quality=85, method=4)
