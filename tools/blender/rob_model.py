"""Modelo 3D del McCulloch ROB S600/S800 hecho por código en Blender, y sus renders.

No hay modelo descargable del robot: la forma sale de la foto de referencia y de las medidas de la ficha
(52 x 38 x 22 cm, ruedas traseras de 19 cm). Sin logotipos ni textos de la marca.

Uso:
  blender -b -P tools/blender/rob_model.py -- <carpeta_salida> [still|turn|ruedas|base|all|muestra|ensayo|volcado]
Genera:
  rob.blend, rob.glb            el modelo
  still_34.png                  vista tres cuartos como la foto (fondo transparente)
  turn_XX.png                   vuelta completa en 24 pasos (para el giro en la web)
  turn_00_rN / turn_12_rN.png   (modo ruedas) las dos vistas de lado con la rueda girada: la web las pasa al moverse
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = Path(argv[0] if argv else "rob_out").resolve()
MODE = argv[1] if len(argv) > 1 else "still"
# «marca»: con el nombre en el costado y la tapa, como el real (solo para uso propio; el repo público va sin marcas)
BRAND = "marca" in argv[2:]
# dos carrocerías: S400/S600/S800 (la misma para los tres) y, con «serie_r», la anterior R600/R800/R1000
SERIE_R = "serie_r" in argv[2:]
OUT.mkdir(parents=True, exist_ok=True)

# ---------- escena limpia ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene


def mat(name, color, rough, metal=0.0, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if "Coat Weight" in p.inputs:
        p.inputs["Coat Weight"].default_value = coat
    return m


def srgb(h):
    """#rrggbb -> lineal (Blender trabaja en lineal)."""
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


M_BODY = mat("carcasa", srgb("#2b2d2f"), 0.46, coat=0.10)     # plástico gris casi negro, satinado
M_CHASIS = mat("chasis", srgb("#222426"), 0.34, coat=0.25)    # parte baja, más lisa
M_TXT = mat("rotulo", srgb("#6d7377"), 0.40)                  # nombre del costado
M_WHITE = mat("blanco", srgb("#f2f2ee"), 0.35)
M_LID = mat("tapa", srgb("#08090a"), 0.17, coat=0.2)          # negro piano
M_YEL = mat("amarillo", srgb("#ffd000"), 0.40)
M_TIRE = mat("rueda", srgb("#191a1b"), 0.80)
M_RIM = mat("tapacubos", srgb("#2a2c2e"), 0.42, coat=0.10)
M_RED = mat("boton", srgb("#e4491f"), 0.32, coat=0.3)
M_DARK = mat("bajos", srgb("#121314"), 0.85)
M_NAR = mat("llanta", srgb("#f59a00"), 0.45)                   # llantas de la serie R
M_GRIS = mat("mejilla", srgb("#5d6266"), 0.30, coat=0.3)
M_BASE = mat("base", srgb("#1c1e1f"), 0.55)


def grano(m, escala=900.0, fuerza=0.06):
    """Textura fina del plástico: sin ella la carcasa parece de cera."""
    nt = m.node_tree
    n, b, c = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeBump"), nt.nodes.new("ShaderNodeTexCoord")
    n.inputs["Scale"].default_value = escala
    b.inputs["Strength"].default_value = fuerza
    b.inputs["Distance"].default_value = 0.001
    nt.links.new(c.outputs["Object"], n.inputs["Vector"])
    nt.links.new(n.outputs[0], b.inputs["Height"])
    nt.links.new(b.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])


grano(M_BODY)


for _m in (M_RIM, M_BASE):
    grano(_m)


def sgnpow(v, e):
    return math.copysign(abs(v) ** e, v)


def superellipsoid(name, a, b, c, n1, n2, seg_u=48, seg_v=96, shape=None):
    """Superelipsoide (caja redondeada lisa). shape(x, y, z) -> (x, y, z) deforma cada vértice."""
    bm = bmesh.new()
    rows = []
    for i in range(seg_u + 1):
        u = -math.pi / 2 + math.pi * i / seg_u
        row = []
        for j in range(seg_v):
            v = -math.pi + 2 * math.pi * j / seg_v
            x = a * sgnpow(math.cos(u), n1) * sgnpow(math.cos(v), n2)
            y = b * sgnpow(math.cos(u), n1) * sgnpow(math.sin(v), n2)
            z = c * sgnpow(math.sin(u), n1)
            if shape:
                x, y, z = shape(x, y, z)
            row.append(bm.verts.new((x, y, z)))
        rows.append(row)
    for i in range(seg_u):
        for j in range(seg_v):
            a1, a2 = rows[i][j], rows[i][(j + 1) % seg_v]
            b1, b2 = rows[i + 1][j], rows[i + 1][(j + 1) % seg_v]
            try:
                bm.faces.new((a1, a2, b2, b1))
            except ValueError:
                pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    scn.collection.objects.link(ob)
    for f in me.polygons:
        f.use_smooth = True
    return ob


def boolean(target, cutter, op="DIFFERENCE"):
    m = target.modifiers.new("bool", "BOOLEAN")
    m.operation = op
    m.object = cutter
    m.solver = "MANIFOLD"   # con el exacto, el hueco de la rueda se comía la carcasa entera
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name)
    assert target.data.polygons, f"{target.name} se quedó vacío al cortar con {cutter.name}"
    bpy.data.objects.remove(cutter, do_unlink=True)


def cylinder(name, r, depth, loc, rot=(0, 0, 0), verts=64):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    ob = bpy.context.object
    ob.name = name
    return ob


def box(name, size, loc, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    ob = bpy.context.object
    ob.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ob.name = name
    if bevel:
        bv = ob.modifiers.new("canto", "BEVEL")
        bv.width, bv.segments = bevel, 3
    return ob


# ---------- medidas (metros). Delante = -X, detrás (ruedas grandes) = +X. Serie S: 52 x 38 x 22 cm ----------
L, W, TOP = 0.52, 0.38, 0.215
WHEEL_R, WHEEL_W = 0.095, 0.050
WHEEL_X = 0.126
EQ = 0.082          # altura de la línea más ancha de la carcasa
VUELTA = 72         # grados en que la llanta se vuelve a ver igual
if SERIE_R:         # 60 x 44 x 26 cm
    L, W, TOP = 0.59, 0.43, 0.250
    M_BODY = mat("carcasa_r", srgb("#17181a"), 0.30, coat=0.35)   # negro brillante
    grano(M_BODY)
    WHEEL_R, WHEEL_W, WHEEL_X, EQ, VUELTA = 0.092, 0.040, 0.128, 0.115, 45


def paso(a, b, t):
    t = max(0.0, min(1.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def lomo(x):
    """Perfil de la espalda visto de lado: sube desde el morro, lo más alto sobre la rueda y cae por detrás."""
    d = 1 - 0.44 * paso(0.02, 0.27, -x) ** 1.15
    return d - 0.10 * paso(0.12, 0.27, x)


def body_shape_r(x, y, z):
    """Serie R: caparazón alto; el morro queda en el aire y la trasera baja casi hasta el suelo."""
    y *= 1 - 0.16 * paso(0.0, 0.29, -x) - 0.05 * paso(0.12, 0.29, x)
    if z > 0:
        z *= 1 - 0.50 * paso(0.04, 0.31, -x) ** 1.2 - 0.20 * paso(0.10, 0.30, x)
    else:
        z *= 0.86 - 0.52 * paso(-0.02, 0.22, -x)
    h, lado = z + EQ, 1.0 if y > 0 else -1.0
    r = math.hypot(x - WHEEL_X, h - 0.045)          # labio alrededor del paso de rueda
    y += lado * 0.007 * paso(0.106, 0.114, r) * (1 - paso(0.122, 0.150, r)) * paso(0.10, 0.16, abs(y))
    return x, y, z


def body_shape(x, y, z):
    if SERIE_R:
        return body_shape_r(x, y, z)
    y *= 1 - 0.10 * paso(0.0, 0.26, -x)            # algo más estrecho delante
    if z > 0:
        z *= lomo(x)
    else:
        z *= 0.86 - 0.42 * paso(0.02, 0.22, -x)    # el faldón baja más por detrás que por el morro
    lado = 1.0 if y > 0 else -1.0
    h = z + EQ
    fuera = paso(0.10, 0.16, abs(y))
    # banda hundida con el nombre y, debajo, el costado abombado del chasis
    banda = paso(0.092, 0.097, h) * (1 - paso(0.130, 0.140, h)) * paso(-0.250, -0.235, x) * (1 - paso(0.005, 0.015, x))
    y -= lado * 0.0045 * banda * fuera
    panza = paso(0.045, 0.062, h) * (1 - paso(0.074, 0.088, h)) * paso(-0.235, -0.18, x) * (1 - paso(-0.03, 0.02, x))
    y += lado * 0.006 * panza * fuera
    # hombro sobre la rueda: la carcasa sale hasta quedar a ras de ella y la abraza por arriba
    r = math.hypot(x - WHEEL_X, h - WHEEL_R)
    hombro = (1 - paso(0.112, 0.165, r)) * paso(0.075, 0.125, abs(y)) * paso(0.05, 0.09, h)
    tope = W / 2 + 0.001 - 0.030 * max(0.0, (h - 0.10) / 0.11) ** 2
    y += (lado * tope - y) * hombro
    # el cinturón de abajo sobresale un escalón, sobre todo por detrás
    esc = (1 - paso(0.0905, 0.0965, h)) * (0.010 + 0.014 * paso(0.0, 0.2, x))
    x, y = x * (1 + esc), y * (1 + esc * (1 - hombro))
    return x, y, z


body = superellipsoid("carcasa", L / 2, W / 2, TOP - EQ, 0.72 if SERIE_R else 0.54, 0.62 if SERIE_R else 0.46, seg_u=150, seg_v=360, shape=body_shape)
body.location = (0, 0, EQ)
bpy.context.view_layer.objects.active = body
body.select_set(True)
bpy.ops.object.transform_apply(location=True)
body.data.materials.append(M_BODY)
body.data.materials.append(M_CHASIS)


def losa(nombre, z, alto, encoge):
    """Ranura de unión entre piezas: anillo fino que muerde la carcasa a la altura z."""
    sl = box(nombre, (0.8, 0.7, 2 * alto), (0, 0, z))
    dentro = body.copy()
    dentro.data = body.data.copy()
    scn.collection.objects.link(dentro)
    dentro.scale = (encoge, encoge - 0.004, 1.0)
    boolean(sl, dentro)
    boolean(body, sl)


if not SERIE_R:
    losa("union", 0.0885, 0.0013, 0.985)
for f in body.data.polygons:                       # por debajo de la unión, el chasis: plástico más liso y brillante
    if not SERIE_R and f.center.z < 0.0885 and f.center.x < 0.02:
        f.material_index = 1
for side in (1, -1):                               # huecos de las ruedas traseras
    hr, hz = (0.112, 0.045) if SERIE_R else (WHEEL_R + 0.008, WHEEL_R)   # en la R la carcasa tapa el alto de la rueda
    boolean(body, cylinder("hueco", hr, 0.13, (WHEEL_X, side * (W / 2 + 0.015), hz), rot=(math.pi / 2, 0, 0), verts=128))
bajo = box("bajo", (0.7, 0.6, 0.20), (0, 0, -0.066))  # bajos planos, a 3,4 cm del suelo
boolean(body, bajo)
if not SERIE_R:
    boolean(body, box("muesca", (0.12, 0.20, 0.052), (0.27, 0, 0.026), rot=(0, 0.12, 0), bevel=0.008))   # el faldón trasero sube en el centro


def footprint(name, a, b, x, n=0.72, punta=0.10, alto=0.075):
    """Prisma vertical con planta de óvalo-rectángulo: recorta una zona de la carcasa vista desde arriba."""
    planta = []
    for k in range(160):
        t = 2 * math.pi * k / 160
        px, py = a * sgnpow(math.cos(t), n), b * sgnpow(math.sin(t), n)
        planta.append((x + px, py * (1 - punta * max(0.0, -px / a))))
    n_, z0, z1 = len(planta), TOP - alto, TOP + 0.4
    me = bpy.data.meshes.new(name)
    me.from_pydata([(u, v, z0) for u, v in planta] + [(u, v, z1) for u, v in planta], [],
                   [tuple(range(n_ - 1, -1, -1)), tuple(range(n_, 2 * n_))]
                   + [(k, (k + 1) % n_, n_ + (k + 1) % n_, n_ + k) for k in range(n_)])
    ob = bpy.data.objects.new(name, me)
    scn.collection.objects.link(ob)
    return ob


def skin(name, grow, material, outer, inner=None):
    """Piel pegada a la carcasa: copia de la carcasa subida `grow` metros ∩ planta (− otra planta). Sigue su curva."""
    sk = body.copy()
    sk.data = body.data.copy()
    sk.name = name
    scn.collection.objects.link(sk)
    for v, n in [(v, v.normal.copy()) for v in sk.data.vertices]:
        v.co += n * grow
    sk.data.materials.clear()
    sk.data.materials.append(material)
    for f in sk.data.polygons:
        f.material_index = 0
    boolean(sk, outer, "INTERSECT")
    if inner is not None:
        boolean(sk, inner, "DIFFERENCE")
    bv = sk.modifiers.new("canto", "BEVEL")        # canto fino redondeado: coge la luz como una pieza real
    bv.width, bv.segments, bv.limit_method, bv.angle_limit = 0.0012, 2, "ANGLE", math.radians(50)
    return sk


if SERIE_R:
    # aro ancho por delante y fino por detrás; tapa mate con rejilla; STOP delante de la tapa; mejillas grises
    ring = skin("aro", 0.0025, M_YEL, footprint("p_aro", 0.215, 0.138, -0.015, alto=0.12), footprint("p_hueco", 0.160, 0.112, 0.030, alto=0.13))
    lid = skin("tapa", 0.0120, M_RIM, footprint("p_tapa", 0.150, 0.100, 0.032, alto=0.12))
    btn = skin("boton", 0.0150, M_RED, footprint("p_boton", 0.020, 0.038, -0.092, n=0.5, punta=0, alto=0.12))
    for k in range(6):
        skin("rejilla", 0.0126, M_DARK, footprint("p_rej", 0.0016, 0.034 - 0.003 * abs(k - 2.5), 0.005 + 0.011 * k, n=0.4, punta=0))
    for side in (1, -1):
        skin("mejilla", 0.0018, M_GRIS, box("p_mej", (0.17, 0.09, 0.030), (-0.200, side * 0.175, 0.119), rot=(0, -0.30, 0), bevel=0.012))
    skin("placa", 0.0018, M_GRIS, box("p_placa", (0.09, 0.150, 0.045), (0.290, 0, 0.150), bevel=0.014))
else:
    # aro amarillo: ancho por detrás, fino por los lados, y la tapa negra brillante dentro
    ring = skin("aro", 0.0022, M_YEL, footprint("p_aro", 0.198, 0.140, 0.032), footprint("p_hueco", 0.158, 0.106, 0.002))
    lid = skin("tapa", 0.0085, M_LID, footprint("p_tapa", 0.1555, 0.1035, 0.002))
    btn = skin("boton", 0.0085, M_RED, footprint("p_boton", 0.017, 0.040, -0.186, n=0.35, punta=0, alto=0.16))
    # tirador de la tapa: labio gris con su hueco, al final de la tapa
    tir = skin("tirador", 0.0125, M_RIM, footprint("p_tir", 0.010, 0.030, 0.143, n=0.4, punta=0))
    # ventana de los contactos de carga, en el morro
    cont = skin("contactos", 0.0016, M_LID, box("p_cont", (0.10, 0.115, 0.022), (-0.255, 0, 0.108)))


def label(text, loc, rot, size, material, depth=0.0012):
    """Texto en relieve (solo con BRAND)."""
    bpy.ops.object.text_add(location=loc, rotation=rot)
    ob = bpy.context.object
    ob.data.body = text
    ob.data.size = size
    ob.data.extrude = depth
    ob.data.align_x = "CENTER"
    ob.data.align_y = "CENTER"
    try:
        ob.data.font = bpy.data.fonts.load("C:/Windows/Fonts/ariblk.ttf")   # gruesa como la del robot; si no está, la de Blender
    except RuntimeError:
        pass
    ob.data.materials.append(material)
    return ob


def pega(ob, size, sobre, a_mundo, dentro, grueso):
    """Pega una pieza plana (texto o dibujo, con z = ±0,5) a la superficie de `sobre`, vértice a vértice: en una carcasa
    curva un texto plano se hunde a trozos. a_mundo(u, v) -> salida del rayo; dentro: hacia dónde mira; grueso: relieve (m)."""
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.convert(target="MESH")
    ob = bpy.context.object
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    for _ in range(2):                       # caras pequeñas para que sigan la curva
        largas = [e for e in bm.edges if e.calc_length() > size * 0.18 and abs(e.verts[0].co.z - e.verts[1].co.z) < 0.1]
        if largas:
            bmesh.ops.subdivide_edges(bm, edges=largas, cuts=1)
            bmesh.ops.triangulate(bm, faces=bm.faces)
    d, aciertos = Vector(dentro), 0
    for v in bm.verts:
        ok, loc, _n, _i = sobre.ray_cast(a_mundo(v.co.x, v.co.y), d)
        aciertos += ok
        if ok:
            v.co = loc - d * (grueso if v.co.z > 0 else -grueso)
    assert aciertos == len(bm.verts), f"{ob.name}: {aciertos} de {len(bm.verts)} puntos caen sobre {sobre.name}"
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def rotulo(text, size, material, *donde):
    ob = label(text, (0, 0, 0), (0, 0, 0), size, material, depth=0.5)
    ob.data.resolution_u = 4
    return pega(ob, size, *donde)


def prisma(name, planos, material):
    """Dibujo plano (lista de polígonos 2D) con z = ±0,5, listo para pega()."""
    v, f = [], []
    for pl in planos:
        i, n = len(v), len(pl)
        v += [(x, y, -0.5) for x, y in pl] + [(x, y, 0.5) for x, y in pl]
        f += [tuple(range(i + n - 1, i - 1, -1)), tuple(range(i + n, i + 2 * n))]
        f += [(i + k, i + (k + 1) % n, i + n + (k + 1) % n, i + n + k) for k in range(n)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    ob = bpy.data.objects.new(name, me)
    scn.collection.objects.link(ob)
    ob.data.materials.append(material)
    return ob


def cumbres(k, material):
    """Las dos cumbres del emblema, de `k` metros de ancho."""
    pts = [[(-.5, -.3), (-.12, .22), (-.02, .08), (-.22, -.3)], [(-.12, -.3), (.16, .34), (.5, -.3), (.24, -.3), (.12, -.04), (.02, -.3)]]
    return prisma("emblema", [[(x * k, y * k) for x, y in pl] for pl in pts], material)


def wheel(side):
    y = side * (W / 2 - (0.058 if SERIE_R else 0.027))
    parts = []
    tire = cylinder("neumatico", WHEEL_R, WHEEL_W, (WHEEL_X, y, WHEEL_R), rot=(math.pi / 2, 0, 0), verts=128)
    bev = tire.modifiers.new("bev", "BEVEL")
    bev.width, bev.segments = 0.006, 4
    tire.data.materials.append(M_TIRE)
    for f in tire.data.polygons:
        f.use_smooth = True
    parts.append(tire)
    for k in range(40):                      # tacos en espiga alternos
        ang = 2 * math.pi * k / 40
        off = (1 if k % 2 else -1) * WHEEL_W * 0.24
        t = box("taco", (0.0075, WHEEL_W * 0.50, 0.008),
                (WHEEL_X + math.cos(ang) * WHEEL_R, y + off, WHEEL_R + math.sin(ang) * WHEEL_R), rot=(0, -ang + math.pi / 2, 0))
        bv = t.modifiers.new("bev", "BEVEL")
        bv.width, bv.segments = 0.0012, 2
        t.data.materials.append(M_TIRE)
        parts.append(t)
    # tapacubos: plato hundido con cinco aspas anchas en relieve y valles brillantes entre ellas (malla polar)
    face = y + side * WHEEL_W / 2
    R1, nr, na = WHEEL_R * 0.93, 60, 360

    def alto(r, a):
        t = r / R1
        if SERIE_R:                                               # disco naranja con ocho nervios
            nervio = paso(0.90, 0.97, math.cos(8 * a)) * paso(0.28, 0.36, t) * (1 - paso(0.86, 0.94, t))
            return 0.004 * paso(0.86, 0.93, t) + 0.007 * nervio + 0.007 * (1 - paso(0.20, 0.30, t)) + 0.002, 0.0
        c = math.cos(5 * (a - math.pi / 2))                       # +1 en el centro del valle, -1 en el del aspa
        ancho = -0.10 - 0.55 * paso(0.35, 0.95, t)                 # el valle se cierra hacia fuera
        valle = paso(ancho - 0.25, ancho + 0.45, c) * (1 - paso(0.80, 0.93, t)) * paso(0.16, 0.30, t)
        plato = 0.006 * paso(0.15, 0.75, t) - 0.006 * paso(0.90, 1.0, t)
        return plato - 0.026 * valle, valle
    vs, fs, mi = [], [], []
    for i in range(nr + 1):
        for j in range(na):
            r, a = R1 * (0.02 + 0.98 * i / nr), 2 * math.pi * j / na
            h, _ = alto(r, a)
            vs.append((WHEEL_X + r * math.cos(a), face + side * h, WHEEL_R + r * math.sin(a)))
    for i in range(nr):
        for j in range(na):
            q = (i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j)
            fs.append(q if side < 0 else q[::-1])
            mi.append(1 if alto(R1 * (0.02 + 0.98 * (i + .5) / nr), 2 * math.pi * (j + .5) / na)[1] > 0.55 else 0)
    me = bpy.data.meshes.new("tapacubos")
    me.from_pydata(vs, [], fs)
    cap = bpy.data.objects.new("tapacubos", me)
    scn.collection.objects.link(cap)
    me.materials.append(M_NAR if SERIE_R else M_RIM)
    me.materials.append(M_LID)
    for f, m in zip(me.polygons, mi):
        f.use_smooth, f.material_index = True, m
    parts.append(cap)
    # cinco dedos amarillos: salen del buje por el fondo del valle y se doblan hacia fuera
    for k in range(0 if SERIE_R else 5):
        a = math.pi / 2 + 2 * math.pi * k / 5
        cu = bpy.data.curves.new("dedo", "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", 0.0058, 4, True
        sp = cu.splines.new("POLY")
        pts = [(0.17, 0.006), (0.30, 0.007), (0.44, 0.006), (0.56, 0.003), (0.63, -0.004)]
        sp.points.add(len(pts) - 1)
        for q, (t, h) in zip(sp.points, pts):
            q.co = (WHEEL_X + math.cos(a) * R1 * t, face + side * h, WHEEL_R + math.sin(a) * R1 * t, 1)
        d = bpy.data.objects.new("dedo", cu)
        scn.collection.objects.link(d)
        cu.materials.append(M_YEL)
        parts.append(d)
    hub = cylinder("buje", WHEEL_R * (0.17 if SERIE_R else 0.20), 0.016, (WHEEL_X, face + side * (0.004 if SERIE_R else 0.001), WHEEL_R), rot=(math.pi / 2, 0, 0))
    bv = hub.modifiers.new("bev", "BEVEL")
    bv.width, bv.segments = 0.003, 4
    hub.data.materials.append(M_NAR if SERIE_R else M_LID)
    for f in hub.data.polygons:
        f.use_smooth = True
    parts.append(hub)
    if BRAND and not SERIE_R:
        em = cumbres(0.022, M_WHITE)
        for v in em.data.vertices:
            v.co = (WHEEL_X - side * v.co.x, face + side * (0.0093 + 0.0004 * v.co.z), WHEEL_R + v.co.y)
        parts.append(em)
    # agrupa la rueda bajo un vacío en su eje: así se puede girar para animar
    axle = bpy.data.objects.new(f"eje_{'izq' if side > 0 else 'der'}", None)
    axle.location = (WHEEL_X, y, WHEEL_R)
    scn.collection.objects.link(axle)
    bpy.context.view_layer.update()  # sin esto el vacío aún no tiene su matriz y la rueda se desplaza
    for q in parts:
        mw = q.matrix_world.copy()
        q.parent = axle
        q.matrix_world = mw
    return axle


axles = [wheel(1), wheel(-1)]

if BRAND and SERIE_R:
    for side in (-1, 1):
        cara = (lambda cx: lambda u, v, k=side: Vector((cx - k * u, k, 0.172 + v)))
        rotulo("McCULLOCH", 0.0200, M_TXT, body, cara(-0.085), (0, -side, 0), 0.0010)
        pega(cumbres(0.026, M_TXT), 0.026, body, cara(-0.155 if side < 0 else -0.015), (0, -side, 0), 0.0010)
    techo = lambda cx: (lambda u, v: Vector((cx - v, u, 1)))
    rotulo("McCULLOCH", 0.0125, M_YEL, lid, techo(0.140), (0, 0, -1), 0.0005)
    pega(cumbres(0.036, M_YEL), 0.036, lid, techo(0.118), (0, 0, -1), 0.0005)
    pega(cumbres(0.050, M_DARK), 0.050, body, lambda u, v: Vector((1, u, 0.150 + v)), (-1, 0, 0), 0.0030)
elif BRAND:
    for side in (-1, 1):                     # emblema y nombre en la banda hundida del costado
        cara = (lambda cx: lambda u, v, k=side: Vector((cx - k * u, k, 0.1145 + v)))
        rotulo("McCULLOCH", 0.0250, M_TXT, body, cara(-0.100 + (0.012 if side < 0 else -0.0)), (0, -side, 0), 0.0010)
        pega(cumbres(0.030, M_TXT), 0.03, body, cara(-0.186 if side < 0 else -0.010), (0, -side, 0), 0.0010)
    techo = lambda cx: (lambda u, v: Vector((cx - v, u, 1)))   # se lee desde detrás, como en el robot
    rotulo("McCULLOCH", 0.021, M_YEL, lid, techo(0.098), (0, 0, -1), 0.0005)
    pega(cumbres(0.062, M_WHITE), 0.06, lid, techo(0.066), (0, 0, -1), 0.0005)
if SERIE_R:                                  # dos ruedecillas delanteras
    for side in (1, -1):
        c = cylinder("rueda_delantera", 0.036, 0.034, (-0.190, side * 0.065, 0.036), rot=(math.pi / 2, 0, 0))
        bv = c.modifiers.new("bev", "BEVEL")
        bv.width, bv.segments = 0.010, 4
        c.data.materials.append(M_TIRE)
        box("horquilla", (0.026, 0.016, 0.060), (-0.182, side * 0.065, 0.085)).data.materials.append(M_DARK)
else:
    caster = cylinder("rueda_delantera", 0.031, 0.030, (-0.218, 0, 0.031), rot=(math.pi / 2, 0, 0))
    bv = caster.modifiers.new("bev", "BEVEL")
    bv.width, bv.segments = 0.008, 4
    caster.data.materials.append(M_TIRE)
    for side in (1, -1):
        box("horquilla", (0.020, 0.005, 0.050), (-0.212, side * 0.019, 0.050), rot=(0, 0.25, 0)).data.materials.append(M_DARK)


def build_base():
    """Base de carga real: placa negra acanalada con rampa y torre delantera con dos brazos que abrazan el morro."""
    objs = []
    plate = superellipsoid("base_placa", 0.325, 0.235, 0.011, 0.35, 0.30, seg_u=16, seg_v=160)
    plate.location = (-0.045, 0, 0.008)
    plate.data.materials.append(M_BASE)
    objs.append(plate)
    for k in range(-7, 8):                   # acanaladuras a lo largo
        c = box("nervio", (0.40, 0.006, 0.004), (-0.005, k * 0.027, 0.0185), bevel=0.0015)
        c.data.materials.append(M_BASE)
        objs.append(c)
    tower = superellipsoid("base_torre", 0.052, 0.120, 0.080, 0.32, 0.30, seg_u=40, seg_v=120,
                           shape=lambda x, y, z: (x + 0.10 * max(0.0, z), y * (1 - 0.6 * max(0.0, z)), z))
    tower.location = (-0.322, 0, 0.094)
    tower.data.materials.append(M_BASE)
    objs.append(tower)
    tapa = superellipsoid("base_tapa", 0.040, 0.095, 0.006, 0.3, 0.35, seg_u=10, seg_v=80)
    tapa.location = (-0.314, 0, 0.174)
    tapa.data.materials.append(M_LID)
    objs.append(tapa)
    for side in (1, -1):                     # brazos
        z = box("base_brazo", (0.10, 0.022, 0.060), (-0.262, side * 0.112, 0.048), bevel=0.008)
        z.data.materials.append(M_BASE)
        objs.append(z)
    led = cylinder("base_led", 0.0075, 0.006, (-0.300, -0.050, 0.181))
    led.data.materials.append(mat("led", srgb("#2fd06a"), 0.2))
    objs.append(led)
    if SERIE_R:                              # misma base, a la medida del robot grande
        for o in objs:
            o.location, o.scale = o.location * 1.14, o.scale * 1.14
    return objs


BASE_OBJS = build_base() if MODE in ("base", "all", "muestra") else []
for _o in BASE_OBJS:  # la base solo sale en su propio render, nunca en las vistas del robot
    _o.hide_render = True

# todo el robot cuelga de un vacío: girarlo es girar el robot
root = bpy.data.objects.new("robot", None)
scn.collection.objects.link(root)
bpy.context.view_layer.update()
for ob in list(scn.objects):
    if ob is not root and ob.parent is None and ob not in BASE_OBJS:
        mw = ob.matrix_world.copy()
        ob.parent = root
        ob.matrix_world = mw

# ---------- luz de estudio y cámara ----------
world = bpy.data.worlds.new("mundo")
scn.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.05, 0.05, 0.055, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.25


def area(name, loc, energy, size, color=(1, 1, 1), reflejo=True):
    d = bpy.data.lights.new(name, "AREA")
    d.energy, d.size, d.color = energy, size, color
    o = bpy.data.objects.new(name, d)
    o.location, o.visible_glossy = loc, reflejo
    scn.collection.objects.link(o)
    o.rotation_euler = (Vector((0, 0, 0.1)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


# (con más potencia el negro y el amarillo salen lavados)
area("principal", (1.0, -1.2, 1.4), 46, 0.9, (1.0, 0.93, 0.80))   # como el sol del jardín
area("relleno", (-1.4, -0.9, 0.7), 16, 1.5, (0.78, 0.88, 1.0))
area("contra", (-0.6, 1.4, 1.0), 14, 1.0, reflejo=False)      # sin quitarle el reflejo, el aro y la tapa salen blancos vistos desde atrás
area("cenital", (0, 0, 2.0), 13, 2.5, (0.85, 0.92, 1.0))

# suelo que solo recoge sombra (en la web el césped va debajo)
bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
floor = bpy.context.object
floor.is_shadow_catcher = True

cam_d = bpy.data.cameras.new("cam")
cam_d.lens = 70
cam = bpy.data.objects.new("cam", cam_d)
scn.collection.objects.link(cam)
scn.camera = cam


def aim(loc, target=(0.0, 0.0, 0.10)):
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


# ---------- render ----------
scn.render.engine = "CYCLES"
scn.cycles.samples = 40  # con el eliminador de ruido basta; en CPU cada vista tarda menos de un minuto
scn.cycles.use_denoising = True
try:  # GPU si hay; si no, CPU
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for dev in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
        try:
            prefs.compute_device_type = dev
            prefs.get_devices()
            if any(d.type != "CPU" for d in prefs.devices):
                for d in prefs.devices:
                    d.use = True
                scn.cycles.device = "GPU"
                break
        except TypeError:
            continue
except Exception:  # noqa: BLE001
    pass
scn.render.film_transparent = True
scn.render.resolution_x, scn.render.resolution_y = 960, 675
scn.render.image_settings.file_format = "PNG"
scn.render.image_settings.color_mode = "RGBA"
scn.view_settings.view_transform = "AgX"
scn.view_settings.look = "AgX - Medium High Contrast"   # sin esto el amarillo y el naranja salen apagados


def shot(path):
    if Path(path).exists():      # tanda cortada: sigue donde iba (para repintar, borrar la carpeta)
        return
    scn.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


if MODE == "volcado":     # patas arriba, enseñando la panza (volcado.py); lo pasa a la web volcado_web.py
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from volcado import panza, vuelca
    panza(root, z=0.034, x=-0.02, r=0.090, ancho=0.23, largo=0.30)
    vuelca(root)
    aim((0.15, -1.9, 0.55))
    shot(OUT / "volcado.png")
    print("RENDER_OK", OUT)
    sys.exit()

if MODE == "ensayo":     # tres vistas pequeñas y sin exportar: para retocar la forma sin esperar
    scn.render.resolution_percentage, scn.cycles.samples = 60, 10
    aim((1.05, -1.25, 0.62))
    shot(OUT / "e_foto.png")
    aim((0.15, -1.9, 0.55))
    shot(OUT / "e_lado.png")
    aim((-1.25, -1.15, 0.60))
    shot(OUT / "e_frente.png")
    print("RENDER_OK", OUT)
    sys.exit()

# vista como la foto: desde atrás-derecha, algo elevada (la foto mira el lado de la rueda y la trasera)
aim((1.05, -1.25, 0.62))
if MODE in ("still", "all", "muestra"):
    shot(OUT / "still_34.png")
if MODE in ("turn", "all", "ruedas", "muestra"):
    # vista lateral (morro a la izquierda) y vuelta completa en 24 pasos
    scn.render.resolution_x, scn.render.resolution_y = 960, 675
    scn.cycles.samples = 16
    aim((0.15, -1.9, 0.55))
    for k in (0, 3, 12) if MODE == "muestra" else range(24):   # muestra: tres vistas para mirar un cambio
        root.rotation_euler = (0, 0, 2 * math.pi * k / 24)
        shot(OUT / f"turn_{k:02d}.png")
    root.rotation_euler = (0, 0, 0)
if MODE in ("ruedas", "all"):
    # ruedas girando: las dos vistas de lado (ida y vuelta al cortar) con la rueda en 11 posiciones más; con la 0 son
    # 12 pasos de 6°, y 72° es lo que tarda la llanta en volver a verse igual (5 radios)
    scn.render.resolution_x, scn.render.resolution_y = 960, 675
    scn.cycles.samples = 16
    aim((0.15, -1.9, 0.55))
    ejes = [bpy.data.objects["eje_izq"], bpy.data.objects["eje_der"]]
    for k in (0, 12):
        root.rotation_euler = (0, 0, 2 * math.pi * k / 24)
        for ph in range(1, 12):
            for e in ejes:
                e.rotation_euler = (0, -math.radians(VUELTA * ph / 12), 0)   # negativo: rueda hacia el morro
            shot(OUT / f"turn_{k:02d}_r{ph}.png")
    for e in ejes:
        e.rotation_euler = (0, 0, 0)
    root.rotation_euler = (0, 0, 0)
if MODE in ("base", "all", "muestra"):
    # la base sola, desde la misma cámara lateral que la vuelta (en la web el robot se pone encima)
    scn.render.resolution_x, scn.render.resolution_y = 960, 675
    scn.cycles.samples = 16
    aim((0.15, -1.9, 0.55))
    for ob in root.children_recursive:
        ob.hide_render = True
    for ob in BASE_OBJS:
        ob.hide_render = False
    shot(OUT / "base_side.png")
    for ob in root.children_recursive:
        ob.hide_render = False
    for ob in BASE_OBJS:
        ob.hide_render = True

bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "rob.blend"))
bpy.ops.export_scene.gltf(filepath=str(OUT / "rob.glb"), export_format="GLB", use_selection=False)
print("RENDER_OK", OUT)
