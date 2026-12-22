"""Entorno 3D de la app, hecho en Blender (Cycles) para que el robot y su jardín se vean del mismo mundo.

Piezas (todas con la cámara lateral del robot, salvo el césped que es una baldosa vista desde arriba):
  cesped.png          baldosa de césped SIN costuras, con franjas de corte (la web la repite sobre el suelo)
  hierba_atras.png    mata de hierba alta, parte de detrás del robot
  hierba_delante.png  mata de hierba alta, parte que tapa el morro y la rueda por delante
  barro_charco.png    charco de barro con roderas, para el suelo bajo las ruedas
  grumos.png          tira con 6 grumos de barro distintos (la web los lanza al patinar)
  siega_*.png         el jardín visto con la cámara del robot, con el carril cortado paso a paso
  reposo.png          el mismo jardín todo segado (en la base, parado...)
  brisa_*_N.png       la hierba de delante meciéndose (alta al cortar, segada en reposo): tapa el pie de las ruedas

Uso:
  blender -b -P tools/blender/entorno.py -- <carpeta_salida> [cesped|hierba|barro|siega|barro_campo|all] [siega: solo estas imágenes, con comas]
Luego: python tools/blender/entorno_web.py <carpeta_salida> robot_panel/robot/escenas
"""
import math
import random
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector, noise

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = Path(argv[0] if argv else "entorno_out").resolve()
MODE = argv[1] if len(argv) > 1 else "all"
OUT.mkdir(parents=True, exist_ok=True)
rnd = random.Random(33)


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def lerp(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def link_mesh(name, verts, faces, cols, rough=0.5, extra=None):
    """Una malla con color por vértice y un material que lo lee."""
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts if isinstance(verts, np.ndarray) else [tuple(v) for v in verts], [], faces)
    me.update()
    ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    rgba = np.ones((len(verts), 4), "f")
    rgba[:, :3] = cols
    ca.data.foreach_set("color", rgba.ravel())
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    a = nt.nodes.new("ShaderNodeAttribute")
    a.attribute_name = "Col"
    nt.links.new(a.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = rough
    for k, v in (extra or {}).items():
        if k in p.inputs:
            p.inputs[k].default_value = v
    me.materials.append(m)
    return ob


class Ribbons:
    """Briznas de hierba: cintas curvadas, más anchas en la base, con degradado base-punta."""

    def __init__(self):
        self.b = {}      # nº de tramos -> datos de cada brizna (se montan todas de golpe: una a una eran minutos)

    def blade(self, base, height, width, lean, curl, c0, c1, seg=5):
        # lean: dirección horizontal hacia la que se dobla; curl: cuánto se dobla (0 recta)
        self.b.setdefault(seg, []).append((*base, height, width, lean[0], lean[1], curl, *c0, *c1))

    def build(self, name, rough=0.5):
        V, F, C, n0 = [np.empty((0, 3))], [np.empty((0, 3), int)], [np.empty((0, 3))], 0
        for seg, filas in self.b.items():
            d = np.array(filas, float)[:, None, :]                       # (brizna, 1, dato)
            t = np.linspace(0, 1, seg + 1)[None, :]
            h, w, lx, ly, curl = (d[:, :, i] for i in range(3, 8))
            ln = np.hypot(lx, ly)
            ok = ln > 1e-6
            q = np.where(ok, ln, 1)
            side = np.stack([np.where(ok, -ly / q, 1), np.where(ok, lx / q, 0), np.zeros_like(lx)], -1)
            drop = curl * t * t
            p = d[:, :, 0:3] + np.stack([lx * h * drop * .9, ly * h * drop * .9, h * t * (1 - .35 * drop)], -1)
            half = side * (w * (1 - t ** 1.4) / 2)[..., None]
            col = d[:, :, 8:11] + (d[:, :, 11:14] - d[:, :, 8:11]) * t[..., None]
            n = len(filas)
            V.append(np.stack([p - half, p + half], 2).reshape(-1, 3))
            C.append(np.repeat(col, 2, 1).reshape(-1, 3))
            a = (n0 + np.arange(n)[:, None] * 2 * (seg + 1) + 2 * np.arange(seg)[None, :]).reshape(-1, 1)
            F.append(np.concatenate([a + [0, 1, 3], a + [0, 3, 2]]))
            n0 += n * 2 * (seg + 1)
        return link_mesh(name, np.concatenate(V), np.concatenate(F), np.concatenate(C), rough,
                         {"Subsurface Weight": 0.3, "Specular IOR Level": 0.25})


def area(scn, name, loc, energy, size, color=(1, 1, 1), target=(0, 0, 0.1)):
    d = bpy.data.lights.new(name, "AREA")
    d.energy, d.size, d.color = energy, size, color
    o = bpy.data.objects.new(name, d)
    o.location = loc
    scn.collection.objects.link(o)
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def world(scn, strength=0.32):
    w = bpy.data.worlds.new("mundo")
    scn.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.06, 0.07, 0.06, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = strength


def side_camera(scn):
    cam_d = bpy.data.cameras.new("cam")
    cam_d.lens = 70
    cam = bpy.data.objects.new("cam", cam_d)
    scn.collection.objects.link(cam)
    scn.camera = cam
    cam.location = (0.15, -1.9, 0.55)
    cam.rotation_euler = (Vector((0, 0, 0.10)) - Vector(cam.location)).to_track_quat("-Z", "Y").to_euler()
    return cam


def render_setup(scn, w, h, samples, transparent=True):
    scn.render.engine = "CYCLES"
    scn.cycles.samples = samples
    scn.cycles.use_denoising = True
    try:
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
    scn.render.film_transparent = transparent
    scn.render.resolution_x, scn.render.resolution_y = w, h
    scn.render.image_settings.file_format = "PNG"
    scn.render.image_settings.color_mode = "RGBA"
    scn.view_settings.view_transform = "AgX"


def shot(scn, name):
    scn.render.filepath = str(OUT / name)
    bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------- césped (baldosa sin costuras)
def cesped():
    scn = fresh()
    R = Ribbons()
    # franjas de corte: la mitad de la baldosa más clara que la otra (el corte, visto desde otra dirección)
    light = ((0.07, 0.21, 0.035), (0.28, 0.52, 0.10))
    dark = ((0.045, 0.15, 0.028), (0.19, 0.38, 0.075))
    for _ in range(52000):
        x, y = rnd.random(), rnd.random()
        pal = light if x < 0.5 else dark
        h = rnd.uniform(0.030, 0.060)
        lean = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), 0))
        lean = lean.normalized() if lean.length > 1e-6 else Vector((1, 0, 0))
        j = rnd.uniform(-0.12, 0.12)
        c0 = tuple(c * (1 + j) for c in pal[0])
        c1 = tuple(c * (1 + j) for c in pal[1])
        w, curl = rnd.uniform(0.0035, 0.0055), rnd.uniform(0.2, 0.9)
        # copias en los bordes opuestos: al repetir la baldosa no se ve la unión
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                px, py = x + dx, y + dy
                if -0.08 <= px <= 1.08 and -0.08 <= py <= 1.08:
                    R.blade(Vector((px, py, 0)), h, w, lean, curl, c0, c1, 4)
    R.build("hierba", 0.55)
    bpy.ops.mesh.primitive_plane_add(size=1.4, location=(0.5, 0.5, -0.002))
    g = bpy.context.object
    gm = bpy.data.materials.new("suelo")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.02, 0.06, 0.015, 1)
    g.data.materials.append(gm)
    world(scn, 0.5)
    sun = bpy.data.lights.new("sol", "SUN")
    sun.energy = 3.2
    sun.angle = math.radians(6)
    so = bpy.data.objects.new("sol", sun)
    scn.collection.objects.link(so)
    so.rotation_euler = (math.radians(48), 0, math.radians(35))
    cam_d = bpy.data.cameras.new("cam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = 1.0
    cam = bpy.data.objects.new("cam", cam_d)
    scn.collection.objects.link(cam)
    cam.location = (0.5, 0.5, 2.0)
    scn.camera = cam
    render_setup(scn, 1024, 1024, 24, transparent=False)
    shot(scn, "cesped.png")


# ---------------------------------------------------------------- hierba alta (dos capas)
def hierba():
    scn = fresh()
    back, front = Ribbons(), Ribbons()
    for _ in range(2600):
        ang = rnd.uniform(0, math.tau)
        r = rnd.random() ** 0.6
        base = Vector((math.cos(ang) * 0.30 * r, math.sin(ang) * 0.20 * r, 0))
        h = rnd.uniform(0.20, 0.52) * (1.15 - 0.45 * r)
        out = Vector((base.x / 0.30, base.y / 0.20, 0))
        lean = out + Vector((rnd.gauss(0, .5), rnd.gauss(0, .5), 0))
        lean = lean.normalized() if lean.length > 1e-6 else Vector((1, 0, 0))
        straw = rnd.random() < 0.14
        c0 = (0.025, 0.07, 0.02)
        c1 = (0.36, 0.32, 0.10) if straw else (0.20 + rnd.uniform(0, .10), 0.40 + rnd.uniform(0, .12), 0.06)
        (front if (base.y < -0.04 and h < 0.34) else back).blade(
            base, h, rnd.uniform(0.010, 0.018), lean, rnd.uniform(0.35, 1.3), c0, c1, 6)
    obs = {"atras": back.build("atras", 0.45), "delante": front.build("delante", 0.45)}
    world(scn)
    area(scn, "principal", (1.0, -1.2, 1.4), 45, 1.2, (1.0, 0.97, 0.9))
    area(scn, "relleno", (-1.4, -0.6, 0.7), 14, 1.5, (0.85, 0.9, 1.0))
    area(scn, "contra", (-0.6, 1.4, 1.0), 40, 1.0)
    area(scn, "cenital", (0, 0, 2.0), 14, 2.0)
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
    floor = bpy.context.object
    floor.is_shadow_catcher = True
    side_camera(scn)
    render_setup(scn, 1000, 700, 28)
    for nm, vis_floor in (("atras", True), ("delante", False)):
        for k, ob in obs.items():
            ob.visible_camera = k == nm
        floor.visible_camera = vis_floor
        shot(scn, f"hierba_{nm}.png")


# ---------------------------------------------------------------- barro (charco con roderas + grumos)
def clump(name, loc, size, seed, rough=0.34):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=size, location=loc)
    ob = bpy.context.object
    me = ob.data
    for v in me.vertices:
        n = noise.fractal(v.co * (9 / max(size, 0.01)) + Vector((seed, seed, seed)), 0.6, 2.2, 4)
        v.co *= 1.0 + rough * n
    ob.scale.z = rnd.uniform(0.55, 0.85)
    for p in me.polygons:
        p.use_smooth = True
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    pb = m.node_tree.nodes["Principled BSDF"]
    t = rnd.random()
    pb.inputs["Base Color"].default_value = (0.10 + 0.08 * t, 0.055 + 0.04 * t, 0.025 + 0.02 * t, 1)
    pb.inputs["Roughness"].default_value = 0.45 + 0.3 * t
    me.materials.append(m)
    return ob


def barro():
    scn = fresh()
    # --- charco: rejilla con hundimiento irregular y dos roderas
    n, half = 140, 0.62
    verts, faces, cols, idx = [], [], [], {}
    for i in range(n + 1):
        for j in range(n + 1):
            x, y = -half + 2 * half * i / n, -half * 0.55 + 2 * half * 0.55 * j / n
            q = noise.fractal(Vector((x * 3.2, y * 3.2, 1.3)), 0.55, 2.0, 4)
            d = math.hypot(x / half, y / (half * 0.55))
            m = max(0.0, 1.0 - d * (1.0 + 0.45 * q))
            rut = 0.0
            for yy in (-0.15, 0.15):
                rut += max(0.0, 1.0 - abs(y - yy) / 0.06) * max(0.0, min(1.0, m * 2.5))
            z = -0.012 * m - 0.020 * rut + 0.004 * noise.fractal(Vector((x * 22, y * 22, 4)), 0.5, 2, 3) * (1 - m)
            if m > 0.02:
                idx[(i, j)] = len(verts)
                verts.append(Vector((x, y, z)))
                wet = min(1.0, max(0.0, (m - 0.18) * 3.0))
                cols.append(lerp((0.20, 0.125, 0.07), (0.05, 0.03, 0.017), wet))
    for i in range(n):
        for j in range(n):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if all(k in idx for k in q):
                faces.append(tuple(idx[k] for k in q))
    ob = link_mesh("charco", verts, faces, cols, 0.22, {"Coat Weight": 0.6, "Coat Roughness": 0.05, "Specular IOR Level": 0.7})
    for p in ob.data.polygons:
        p.use_smooth = True
    # --- salpicaduras de barro alrededor
    for k in range(34):
        a = rnd.uniform(0, math.tau)
        r = rnd.uniform(0.30, 0.62)
        clump("salp%d" % k, (math.cos(a) * r, math.sin(a) * r * 0.5, 0.006), rnd.uniform(0.012, 0.034), k)
    world(scn)
    area(scn, "principal", (1.0, -1.2, 1.4), 45, 1.2, (1.0, 0.97, 0.9))
    area(scn, "relleno", (-1.4, -0.6, 0.7), 14, 1.5, (0.85, 0.9, 1.0))
    area(scn, "contra", (-0.6, 1.4, 1.0), 40, 1.0)
    side_camera(scn)
    render_setup(scn, 1000, 700, 40)
    shot(scn, "barro_charco.png")



def recortes():
    """Tira de 8 recortes de hierba (trozos de brizna curvados, de 2-4 cm) que saltan de la cuchilla."""
    scn = fresh()
    for k in range(8):
        R = Ribbons()
        ln = rnd.uniform(0.045, 0.065)
        R.blade(Vector((-0.42 + k * 0.12 - ln / 2, 0, -ln * 0.2)), ln, 0.014, Vector((1, 0, 0)), rnd.uniform(0.4, 0.9),
                (0.20, 0.42, 0.07), (0.45, 0.62, 0.16), 6)
        ob = R.build("r%d" % k, 0.35)
        ob.rotation_euler = (0, 0, rnd.uniform(-0.8, 0.8))
        ob.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.0
    world(scn)
    area(scn, "principal", (1.0, -1.2, 1.4), 60, 1.2, (1.0, 0.97, 0.9), (0, 0, 0))
    area(scn, "relleno", (-1.4, -0.6, 0.7), 25, 1.5, (0.85, 0.9, 1.0), (0, 0, 0))
    cam_d = bpy.data.cameras.new("cam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = 0.96
    cam = bpy.data.objects.new("cam", cam_d)
    scn.collection.objects.link(cam)
    scn.camera = cam
    cam.location = (0, -2.0, 0)
    cam.rotation_euler = (math.pi / 2, 0, 0)
    render_setup(scn, 1024, 128, 32)
    for ob in bpy.data.objects:
        if ob.type == "MESH":
            ob.location.z = 0
    shot(scn, "recortes.png")


def grumos():
    """Tira de 8 grumos de barro húmedo, lisos y brillantes (la web los lanza al patinar): celdas de 128 px."""
    scn = fresh()
    for k in range(8):
        ob = clump("g%d" % k, (-0.42 + k * 0.12, 0, 0), rnd.uniform(0.026, 0.040), 50 + k, rough=0.16)
        ob.rotation_euler = (rnd.uniform(0, 3), rnd.uniform(0, 3), rnd.uniform(0, 3))
        pb = ob.data.materials[0].node_tree.nodes["Principled BSDF"]
        pb.inputs["Roughness"].default_value = 0.3
        for key, v in (("Coat Weight", 0.5), ("Coat Roughness", 0.1)):
            if key in pb.inputs:
                pb.inputs[key].default_value = v
    world(scn)
    area(scn, "principal", (1.0, -1.2, 1.4), 45, 1.2, (1.0, 0.97, 0.9), (0, 0, 0))
    area(scn, "relleno", (-1.4, -0.6, 0.7), 18, 1.5, (0.85, 0.9, 1.0), (0, 0, 0))
    cam_d = bpy.data.cameras.new("cam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = 0.96
    cam = bpy.data.objects.new("cam", cam_d)
    scn.collection.objects.link(cam)
    scn.camera = cam
    cam.location = (0, -2.0, 0)
    cam.rotation_euler = (math.pi / 2, 0, 0)
    render_setup(scn, 1024, 128, 40)
    shot(scn, "grumos.png")


def mancha(x, y, f, k):
    """Ruido suave 0..1: matas más altas, zonas más claras... (el césped de verdad no es una alfombra)."""
    return 0.5 + 0.5 * max(-1.0, min(1.0, 1.6 * noise.noise(Vector((x * f, y * f, k)))))


def pradera(cam, n_max=340000, skip=None):
    """Briznas de hierba alta repartidas por lo que ve la cámara (menos a lo lejos). skip(x, y) -> True las quita."""
    cpos = Vector(cam.location)
    n = 0
    while n < n_max:
        y = -1.35 + 4.0 * rnd.random() ** 1.5
        hw = 0.62 + 0.45 * (y + 1.35)
        x = 0.15 + rnd.uniform(-hw, hw)
        if rnd.random() > min(1.0, (1.1 / (Vector((x, y, 0)) - cpos).length) ** 2):
            continue
        n += 1
        if skip and skip(x, y):
            continue
        lean = Vector((rnd.gauss(0.35, 1), rnd.gauss(0, 1), 0))
        lean = lean.normalized() if lean.length > 1e-6 else Vector((1, 0, 0))
        j = rnd.uniform(-0.18, 0.18)
        seco, mata = mancha(x, y, 1.7, 3.0), mancha(x, y, 5.0, 9.0)
        c1 = lerp((0.085, 0.27, 0.030), (0.24, 0.40, 0.055), seco)
        if rnd.random() < 0.035:
            c1 = (0.42, 0.36, 0.14)
        c1 = tuple(c * (1 + j) for c in c1)
        yield (x, y, Vector((x, y, 0)), lean, j, (0.018, 0.060, 0.012), c1,
               rnd.uniform(0.070, 0.125) * (0.72 + 0.62 * mata), rnd.uniform(0.004, 0.0075), rnd.uniform(0.3, 1.1))


def hoja_de_hierba(ob):
    """La luz atraviesa las briznas: a contraluz las puntas se encienden."""
    nt = ob.data.materials[0].node_tree
    p, out = nt.nodes["Principled BSDF"], nt.nodes["Material Output"]
    p.inputs["Subsurface Weight"].default_value = 0.0
    tr, mx = nt.nodes.new("ShaderNodeBsdfTranslucent"), nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(nt.nodes["Attribute"].outputs["Color"], tr.inputs["Color"])
    mx.inputs[0].default_value = 0.38
    nt.links.new(p.outputs[0], mx.inputs[1])
    nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    return ob


def suelo_y_luz(scn):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0.15, 0.85, -0.001))
    soil = bpy.context.object
    soil.scale = (5.0, 5.0, 1)
    sm = bpy.data.materials.new("tierra")
    sm.use_nodes = True
    sm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.045, 0.105, 0.018, 1)   # verde: a lo lejos hay menos briznas y asoma
    sm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.95
    soil.data.materials.append(sm)
    # sol de media tarde desde el mismo lado que la luz principal del robot (sus sombras caen igual) y cielo azulado
    w = bpy.data.worlds.new("mundo")
    scn.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.50, 0.66, 0.90, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.85
    scn.view_settings.exposure = 0.35
    d = bpy.data.lights.new("sol", "SUN")
    d.energy, d.angle, d.color = 5.6, math.radians(5), (1.0, 0.90, 0.72)
    o = bpy.data.objects.new("sol", d)
    scn.collection.objects.link(o)
    o.rotation_euler = (-Vector((1.0, -0.9, 1.0))).to_track_quat("-Z", "Y").to_euler()
    return soil


def margaritas(n, donde):
    """Florecillas sueltas: disco blanco de pétalos y botón amarillo, mirando al sol."""
    v, f, c = [], [], []
    while n:
        x, y, z = donde()
        n -= 1
        r = rnd.uniform(0.009, 0.013)
        up = Vector((rnd.gauss(0.25, .15), rnd.gauss(-0.45, .15), 1)).normalized()
        a1 = up.cross(Vector((1, 0, 0))).normalized()
        a2 = up.cross(a1)
        o = Vector((x, y, z))
        for k in range(9):
            t = math.tau * k / 9
            i = len(v)
            d, q = a1 * math.cos(t) + a2 * math.sin(t), a1 * -math.sin(t) + a2 * math.cos(t)
            v += [o + d * r * .3, o + d * r * .8 + q * r * .26, o + d * r * 1.1, o + d * r * .8 - q * r * .26]
            c += [(0.80, 0.80, 0.74)] * 4
            f.append((i, i + 1, i + 2, i + 3))
        i = len(v)
        for k in range(8):
            t = math.tau * k / 8
            v.append(o + up * r * .14 + (a1 * math.cos(t) + a2 * math.sin(t)) * r * .38)
            c.append((0.80, 0.42, 0.02))
        f.append(tuple(range(i, i + 8)))
        i = len(v)                                  # tallo
        s = Vector((0.0012, 0, 0))
        v += [Vector((x, y, 0)) - s, Vector((x, y, 0)) + s, o + s, o - s]
        c += [(0.05, 0.14, 0.03)] * 4
        f.append((i, i + 1, i + 2, i + 3))
    return link_mesh("margaritas", v, f, c, 0.6)


def seto():
    """Seto y arbustos del fondo: hojas sueltas sobre bultos, más oscuras por abajo y por dentro."""
    v, f, c = [], [], []
    bultos, rellenos = [], []
    for k in range(34):
        x = -2.9 + 6.1 * k / 33 + rnd.uniform(-.06, .06)
        bultos.append((Vector((x, 3.05 + rnd.uniform(-.1, .1), 0.14)), rnd.uniform(.17, .25), rnd.uniform(.24, .33), rnd.random()))
    for k in range(6):                               # arbustos sueltos más altos y de otro verde
        bultos.append((Vector((-2.3 + k * 0.95 + rnd.uniform(-.2, .2), 3.3, 0.22)), rnd.uniform(.26, .36), rnd.uniform(.36, .48), 1.4 + rnd.random() * .5))
    for o, r, h, tono in bultos:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, location=o)   # relleno oscuro: que no se vea a través
        rel = bpy.context.object
        rel.scale = (r * .88, r * .88, h * .88)
        rm = bpy.data.materials.get("seto_dentro") or bpy.data.materials.new("seto_dentro")
        rm.use_nodes = True
        rm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.012, 0.035, 0.008, 1)
        rm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1.0
        rel.data.materials.append(rm)
        rellenos.append(rel)
        for _ in range(5200):
            d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
            if d.y > 0.5:
                continue
            q = rnd.uniform(0.86, 1.05) * (1 + 0.22 * noise.noise(d * 3 + o * 5))
            p = o + Vector((d.x * r * q, d.y * r * q, d.z * h * q))
            if p.z < 0:
                continue
            n = (d + Vector((rnd.gauss(0, .5), rnd.gauss(0, .5), rnd.gauss(0, .5)))).normalized()
            a1 = n.orthogonal().normalized()
            a2 = n.cross(a1)
            s = rnd.uniform(0.009, 0.016)
            luz = (0.45 + 0.55 * max(0.0, d.z)) * rnd.uniform(.75, 1.2)
            col = tuple(z * luz for z in (lerp((0.05, 0.15, 0.03), (0.10, 0.22, 0.04), tono) if tono <= 1 else lerp((0.16, 0.24, 0.06), (0.20, 0.26, 0.09), tono - 1.4)))
            i = len(v)
            v += [p - a1 * s, p + a2 * s * .5, p + a1 * s, p - a2 * s * .5]
            c += [col] * 4
            f.append((i, i + 1, i + 2, i + 3))
    return [hoja_de_hierba(link_mesh("seto", v, f, c, 0.55)), *rellenos]


# ---------------------------------------------------------------- barro en el jardín (patina)
def barro_campo():
    """El mismo jardín de la siega con un charco de barro con roderas en el carril, bajo el robot (al patinar)."""
    scn = fresh()
    cam = side_camera(scn)
    cam.data.lens = 46
    RX, RY, CX = 0.46, 0.30, 0.15
    inside = lambda x, y: ((x - CX) / RX) ** 2 + (y / RY) ** 2
    back = Ribbons()
    for x, y, base, lean, j, c0, c1, h, w, curl in pradera(cam, skip=lambda x, y: inside(x, y) < 1.0 or y < LANE[0]):
        d = inside(x, y)
        if d < 3.0:      # alrededor del charco: hierba pisada, tumbada y salpicada de barro (deja ver el charco)
            t = (3.0 - d) / 2.0
            c1 = lerp(c1, (0.13, 0.085, 0.04), min(1.0, t) * 0.8)
            h *= 1.0 - 0.7 * min(1.0, t)
            curl += 1.2 * min(1.0, t)
        back.blade(base, h, w, lean, curl, c0, c1, 4)
    back.build("hierba", 0.6)
    # charco: rejilla hundida con dos roderas brillantes (agua) y bordes de tierra removida
    n = 150
    verts, faces, cols, idx = [], [], [], {}
    for i in range(n + 1):
        for k in range(n + 1):
            x, y = CX - RX * 1.15 + 2.3 * RX * i / n, -RY * 1.15 + 2.3 * RY * k / n
            q = noise.fractal(Vector((x * 4, y * 4, 1.3)), 0.55, 2.0, 4)
            d = inside(x, y) ** 0.5 * (1 + 0.22 * q)
            if d > 1.08:
                continue
            m = max(0.0, min(1.0, (1.08 - d) / 0.35))
            rut = sum(max(0.0, 1.0 - abs(y - yy) / 0.05) for yy in (-0.13, 0.13)) * m
            z = -0.010 * m - 0.022 * rut + 0.006 * noise.fractal(Vector((x * 30, y * 30, 4)), 0.5, 2, 3) * (1 - 0.6 * rut)
            idx[(i, k)] = len(verts)
            verts.append(Vector((x, y, z)))
            wet = min(1.0, 0.35 * m + 0.9 * rut)
            cols.append(lerp((0.20, 0.12, 0.06), (0.06, 0.035, 0.016), wet))
    for i in range(n):
        for k in range(n):
            q = [(i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1)]
            if all(t in idx for t in q):
                faces.append(tuple(idx[t] for t in q))
    ob = link_mesh("charco", verts, faces, cols, 0.25, {"Coat Weight": 0.35, "Coat Roughness": 0.08, "Specular IOR Level": 0.4})
    for p_ in ob.data.polygons:
        p_.use_smooth = True
    # terrones lisos alrededor (lo que arrancan las ruedas)
    for k in range(26):
        a = rnd.uniform(0, math.tau)
        r = rnd.uniform(0.85, 1.25)
        c = clump("terron%d" % k, (CX + math.cos(a) * RX * r, math.sin(a) * RY * r, 0.004), rnd.uniform(0.015, 0.034), k, rough=0.12)
    suelo_y_luz(scn).location.z = -0.04     # la tierra por debajo del charco (si no, lo tapa: el charco va hundido)
    render_setup(scn, 1050, 700, 24)
    shot(scn, "barro_fondo.png")


# ---------------------------------------------------------------- siega (fotogramas del corte)
# El carril del robot se parte en franjas de 2 % del ancho de la escena; cada franja tiene su hierba alta y su
# versión cortada. Cada fotograma enciende unas u otras. El borde del corte cae siempre bajo el robot (se tapa).
STAGE_W = 1.52                       # metros de ancho que ve la cámara (lens 46) a la altura del robot
LANE = (-0.45, 0.35)                 # carril en Y
P1 = [54 - 32 * i / 11 for i in range(12)]   # ida: cortado [a, 78]
P2 = [46 + 32 * i / 11 for i in range(12)]   # vuelta: cortado [22, b]


BRISA = 8                            # fotogramas del vaivén de la hierba de delante (bucle cerrado)


def siega(solo=None):
    """solo: nombres de imagen a sacar (para probar una sin esperar a todas)."""
    scn = fresh()
    cam = side_camera(scn)
    cam.data.lens = 46
    bins = list(range(14, 86, 2))
    fondo, delante, fondo_c, delante_c = Ribbons(), Ribbons(), Ribbons(), Ribbons()
    alto = {b: Ribbons() for b in bins}
    corto = {b: Ribbons() for b in bins}

    def corta(R, x, y, base, lean, j, w):
        # recién cortado: franjas de pasadas anteriores (la hierba peinada a un lado u otro refleja distinto)
        fr = 1.0 if math.sin((y + 0.05) * math.pi / 0.40) > 0 else 0.72
        R.blade(base, rnd.uniform(0.020, 0.036), w * (1.05 + 0.9 * max(0.0, y)), Vector((1 if fr == 1 else -1, 0, 0)) * 0.7 + lean * 0.5, rnd.uniform(0.2, 0.7),
                (0.028, 0.085, 0.016), tuple(q * fr * (1 + j) for q in (0.17, 0.36, 0.055)), 2)
        if rnd.random() < 0.035:             # recortes caídos encima
            R.blade(base + Vector((0, 0, 0.02)), 0.03, 0.004, lean, 3.0, (0.16, 0.30, 0.06), (0.26, 0.40, 0.09), 2)

    for x, y, base, lean, j, c0, c1, h, w, curl in pradera(cam):
        pct = 50 + (x - 0.15) / STAGE_W * 100
        b = next((b for b in bins if b <= pct < b + 2), None)
        if LANE[0] <= y <= LANE[1]:
            if b is not None:
                alto[b].blade(base, h, w, lean, curl, c0, c1, 4)
                corta(corto[b], x, y, base, lean, j, w)
            else:
                fondo.blade(base, h, w, lean, curl, c0, c1, 4)
            corta(fondo_c, x, y, base, lean, j, w)
        elif y < LANE[0]:
            delante.blade(base, h * (0.60 if y > -0.62 else 0.85), w,   # junto al robot, más baja: que se vean las ruedas
                          lean, curl, c0, c1, 4)
            if y < -0.80 and mancha(x, y, 3.2, 21.0) > 0.42:   # en primer plano queda un borde sin segar que se mece
                delante_c.blade(base, h * 0.85, w, lean, curl, c0, c1, 4)
            else:
                corta(delante_c, x, y, base, lean, j, w)
        else:
            fondo.blade(base, h, w, lean, curl, c0, c1, 4)
            corta(fondo_c, x, y, base, lean, j, w)
    mk = lambda n, R: hoja_de_hierba(R.build(n, 0.5))
    ob_fondo, ob_del, ob_fondo_c, ob_del_c = mk("fondo", fondo), mk("delante", delante), mk("fondo_c", fondo_c), mk("delante_c", delante_c)
    ob_alto = {b: mk("alto%d" % b, r) for b, r in alto.items()}
    ob_corto = {b: mk("corto%d" % b, r) for b, r in corto.items()}
    fl_fondo = margaritas(70, lambda: (0.15 + rnd.uniform(-1.6, 1.6), rnd.uniform(0.45, 2.3), rnd.uniform(0.105, 0.15)))
    fl_del = margaritas(16, lambda: (0.15 + rnd.uniform(-.62, .62), rnd.uniform(-0.90, -0.62), rnd.uniform(0.10, 0.135)))
    ob_seto = seto()
    soil = suelo_y_luz(scn)
    render_setup(scn, 1200, 800, 14)
    print("MONTADO", flush=True)
    todo = [ob_fondo, ob_del, ob_fondo_c, ob_del_c, fl_fondo, fl_del, *ob_seto, soil, *ob_alto.values(), *ob_corto.values()]

    def ver(*obs):
        for o in todo:
            o.hide_render = o not in obs

    def saca(nombre):
        if solo is None or nombre in solo:
            shot(scn, nombre + ".png")

    def carril(a, b):
        ver(ob_fondo, fl_fondo, *ob_seto, soil, *(ob_corto[k] if a <= k + 1 <= b else ob_alto[k] for k in bins))

    def franja(y0, y1):
        """Pinta solo las filas y0..y1 (0 arriba): el resto no cambia de un fotograma a otro y entorno_web lo recorta."""
        r = scn.render
        r.use_border, r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = True, 0, 1, 1 - y1, 1 - y0

    carril(200, 200)
    saca("siega_alto")                       # todo alto (atascado, y fondo de la siega)
    franja(0.39, 0.86)
    for i, a in enumerate(P1):
        carril(a, 78)
        saca("siega_ida_%02d" % i)
    for i, b in enumerate(P2):
        carril(22, b)
        saca("siega_vuelta_%02d" % i)
    scn.render.use_border = False
    ver(ob_fondo_c, *ob_seto, soil)
    saca("reposo")                           # todo segado (base, vuelta, parado)
    # brisa: una ola que cruza la hierba; cada brizna se dobla más cuanto más arriba (altura al cuadrado)
    franja(0.50, 1.0)
    for nombre, ob, extra in (("brisa_alto", ob_del, (fl_del,)), ("brisa_corto", ob_del_c, ())):
        ver(ob, *extra)
        quieto = {}
        for o in (ob, *extra):
            q = np.empty(len(o.data.vertices) * 3, "f")
            o.data.vertices.foreach_get("co", q)
            quieto[o] = q.reshape(-1, 3)
        for k in range(4):                   # media ola: la web va y vuelve por ella
            for o, q in quieto.items():
                m = q.copy()
                fase = math.tau * (k / BRISA - q[:, 0] * 0.75 - q[:, 1] * 0.5)
                m[:, 0] += (q[:, 2] / 0.13) ** 2 * (0.010 * np.sin(fase) + 0.004 * np.sin(2 * fase + q[:, 1] * 40))
                o.data.vertices.foreach_set("co", m.ravel())
                o.data.update()
            saca("%s_%d" % (nombre, k))


if MODE == "siega":
    siega(argv[2].split(",") if len(argv) > 2 else None)
if MODE == "barro_campo":
    barro_campo()
if MODE == "grumos":
    grumos()
if MODE == "recortes":
    recortes()
if MODE in ("cesped", "all"):
    cesped()
if MODE in ("hierba", "all"):
    hierba()
if MODE in ("barro", "all"):
    barro()
print("RENDER_OK", OUT)
