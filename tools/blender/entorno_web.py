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
W, H = 1200, 800
CORTE = int(H * .40), int(H * .85)      # filas del carril: lo único que cambia entre fotogramas de la siega
FRENTE = int(H * .55)                   # la hierba de delante empieza por debajo de esta fila


def webp(im, dst, q=78):
    dst.parent.mkdir(exist_ok=True)
    im.save(dst, "WEBP", quality=q, method=4)
    return dst.stat().st_size // 1024


def abre(f):
    return Image.open(f).convert("RGBA").resize((W, H), Image.LANCZOS)


for n in ("siega_alto", "reposo", "barro_fondo"):
    if (SRC / f"{n}.png").exists():
        print(n, webp(abre(SRC / f"{n}.png"), DST / f"{n}.webp"), "KB")
print("siega", sum(webp(abre(f).crop((0, CORTE[0], W, CORTE[1])), DST / "siega" / (f.stem.replace("siega_", "") + ".webp"), 74)
                   for f in sorted(SRC.glob("siega_ida_*.png")) + sorted(SRC.glob("siega_vuelta_*.png"))), "KB")
for f in sorted(SRC.glob("brisa_*.png")):
    im = abre(f)
    assert im.getchannel("A").crop((0, 0, W, FRENTE)).getextrema()[1] < 40, f"{f.name}: hay hierba por encima del recorte"
    print(f.stem, webp(im.crop((0, FRENTE, W, H)), DST / "brisa" / (f.stem.replace("brisa_", "") + ".webp"), 72), "KB")
    if f.stem.endswith("_0"):           # quieta y a tamaño completo: la usa la tarjeta de HA
        webp(im, DST / ("siega_delante.webp" if "alto" in f.stem else "reposo_delante.webp"))
if (SRC / "grumos.png").exists():   # 8 grumos de barro en tira (celdas iguales): la web elige uno por grumo
    Image.open(SRC / "grumos.png").convert("RGBA").resize((512, 64), Image.LANCZOS).save(DST / "grumos.webp", "WEBP", quality=85, method=4)
if (SRC / "recortes.png").exists():   # 8 recortes de hierba en tira: los que saltan de la cuchilla al cortar
    Image.open(SRC / "recortes.png").convert("RGBA").resize((512, 64), Image.LANCZOS).save(DST / "recortes.webp", "WEBP", quality=85, method=4)
