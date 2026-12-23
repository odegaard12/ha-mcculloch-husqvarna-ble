"""Pasa volcado.png (rob_model.py o landroid_model.py, modo «volcado») a la web, a la misma escala que las otras vistas.
Uso: python tools/blender/volcado_web.py <volcado.png> <carpeta rob3d de destino> [viveza]"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageEnhance

im, dst = Image.open(sys.argv[1]).convert("RGBA"), Path(sys.argv[2])
ref = Image.open(dst / "turn_00.webp").convert("RGBA")
opaco = lambda i: i.getchannel("A").point(lambda a: 255 if a > 200 else 0).getbbox()
ancho = round(json.loads((dst / "meta.json").read_text()).get("ancho", .787) / .910 * im.width)   # la cámara ve 0,910 m a lo ancho
k = ref.width / ancho
im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
a = im.getchannel("A")
im = ImageEnhance.Color(im).enhance(float(sys.argv[3]) if len(sys.argv) > 3 else 1.0)
im.putalpha(a)
b = opaco(im)
m = 30                                                     # margen por arriba y por abajo del robot
out = Image.new("RGBA", (ref.width, b[3] - b[1] + 2 * m))   # misma anchura que las otras; de alto, lo que pida
out.paste(im, (round((ref.width - b[0] - b[2]) / 2), m - b[1]))
# la sombra se funde en los bordes
px = out.load()
for x in range(out.width):
    for y in range(out.height):
        d = min(x, out.width - 1 - x, out.height - 1 - y)
        if d < m:
            c = px[x, y]
            px[x, y] = (*c[:3], c[3] * d // m)
out.save(dst / "volcado.webp", "WEBP", quality=82, method=6)
print(dst / "volcado.webp", out.size, (dst / "volcado.webp").stat().st_size // 1024, "KB")
