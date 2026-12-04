"""Entorno 3D de la app, hecho en Blender (Cycles) para que el robot y su jardín se vean del mismo mundo.

Piezas (todas con la cámara lateral del robot, salvo el césped que es una baldosa vista desde arriba):
  cesped.png          baldosa de césped SIN costuras, con franjas de corte (la web la repite sobre el suelo)
  hierba_atras.png    mata de hierba alta, parte de detrás del robot
  hierba_delante.png  mata de hierba alta, parte que tapa el morro y la rueda por delante
  barro_charco.png    charco de barro con roderas, para el suelo bajo las ruedas
  grumos.png          tira con 6 grumos de barro distintos (la web los lanza al patinar)
  campo_corto.png     el jardín entero ya cortado, visto con la cámara del robot pero más abierta (cubre la escena)
  campo_alto.png      el mismo jardín con la hierba alta (detrás del carril del robot y el suelo)
  campo_delante.png   la hierba alta de delante del carril: tapa la parte baja de las ruedas

Uso:
  blender -b -P tools/blender/entorno.py -- <carpeta_salida> [cesped|hierba|barro|campo|siega|barro_campo|all]
Luego: python tools/blender/entorno_web.py <carpeta_salida> robot_panel/robot/escenas
"""
import math
import random
import sys
from pathlib import Path

import bpy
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
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    for i, c in enumerate(cols):
        ca.data[i].color = (*c, 1)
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
        self.v, self.f, self.c = [], [], []

    def blade(self, base, height, width, lean, curl, c0, c1, seg=5):
        # lean: dirección horizontal hacia la que se dobla; curl: cuánto se dobla (0 recta)
        n0 = len(self.v)
        side = Vector((-lean.y, lean.x, 0)).normalized() if lean.length > 1e-6 else Vector((1, 0, 0))
        for i in range(seg + 1):
            t = i / seg
            w = width * (1.0 - t ** 1.4)
            drop = curl * t * t
            p = base + Vector((0, 0, 1)) * (height * t * (1 - 0.35 * drop)) + lean * (height * drop * 0.9)
            col = lerp(c0, c1, t)
            self.v.append(p - side * w / 2)
            self.v.append(p + side * w / 2)
            self.c += [col, col]
        for i in range(seg):
            a = n0 + 2 * i
            self.f.append((a, a + 1, a + 3))
            self.f.append((a, a + 3, a + 2))

    def build(self, name, rough=0.5):
        return link_mesh(name, self.v, self.f, self.c, rough, {"Subsurface Weight": 0.3, "Specular IOR Level": 0.25})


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


# ---------------------------------------------------------------- campo (alto / cortado)
LANE_FRONT = -0.20   # borde del carril más cercano a la cámara: lo de delante va en su propia capa


def campo():
    import bpy_extras
    scn = fresh()
    cam = side_camera(scn)
    cam.data.lens = 46          # la vuelta del robot (lens 70) ocupa el 68 % del ancho de la escena
    alto, delante, corto = Ribbons(), Ribbons(), Ribbons()
    cpos = Vector(cam.location)
    n = 0
    while n < 300000:
        y = -0.95 + 3.6 * rnd.random() ** 1.6
        hw = 0.75 + 0.45 * (y + 0.95)   # algo más ancho que el encuadre: sin bordes a la vista
        x = 0.15 + rnd.uniform(-hw, hw)
        d = (Vector((x, y, 0)) - cpos).length
        if rnd.random() > (1.1 / d) ** 2:     # menos briznas a lo lejos: allí se ven diminutas
            continue
        n += 1
        base = Vector((x, y, 0))
        lean = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), 0))
        lean = lean.normalized() if lean.length > 1e-6 else Vector((1, 0, 0))
        j = rnd.uniform(-0.15, 0.15)
        straw = rnd.random() < 0.06
        c0 = (0.02, 0.06, 0.015)
        c1 = (0.30, 0.30, 0.10) if straw else (0.17 * (1 + j), 0.36 * (1 + j), 0.06)
        (delante if y < LANE_FRONT else alto).blade(base, rnd.uniform(0.07, 0.14), rnd.uniform(0.004, 0.007),
                                                     lean, rnd.uniform(0.3, 1.1), c0, c1, 4)
        if rnd.random() < 0.8:                 # el mismo sitio cortado: tallo corto con la punta clara del corte
            corto.blade(base, rnd.uniform(0.015, 0.03), rnd.uniform(0.004, 0.007), lean, rnd.uniform(0.0, 0.3),
                        (0.03, 0.08, 0.02), (0.30 * (1 + j), 0.45 * (1 + j), 0.12), 2)
        if rnd.random() < 0.05:                # recortes tirados encima
            corto.blade(base + Vector((0, 0, 0.012)), 0.025, 0.004, lean, 3.0, (0.22, 0.36, 0.08), (0.32, 0.42, 0.12), 2)
    obs = {"alto": alto.build("alto", 0.5), "delante": delante.build("delante", 0.5), "corto": corto.build("corto", 0.55)}
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0.15, 0.85, -0.001))
    soil = bpy.context.object
    soil.scale = (4.0, 3.7, 1)
    sm = bpy.data.materials.new("tierra")
    sm.use_nodes = True
    sm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.03, 0.045, 0.015, 1)
    sm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.95
    soil.data.materials.append(sm)
    world(scn)
    area(scn, "principal", (1.0, -1.2, 1.4), 45, 1.2, (1.0, 0.97, 0.9))
    area(scn, "relleno", (-1.4, -0.6, 0.7), 14, 1.5, (0.85, 0.9, 1.0))
    area(scn, "contra", (-0.6, 1.4, 1.0), 40, 1.0)
    area(scn, "cenital", (0, 0, 2.0), 30, 3.0)
    render_setup(scn, 1500, 1000, 24)
    # filas de la imagen (0 arriba, 1 abajo) donde caen el carril del robot y el centro: la web las usa para la máscara
    for yy in (-0.45, 0.0, 0.35):
        v = bpy_extras.object_utils.world_to_camera_view(scn, cam, Vector((0.15, yy, 0)))
        print("FILA y=%.2f -> %.3f" % (yy, 1 - v.y))
    for nm, vis, soil_vis in (("corto", ("corto",), True), ("alto", ("alto",), True), ("delante", ("delante",), False)):
        for k, ob in obs.items():
            ob.hide_render = k not in vis      # oculto del todo: si no, la hierba alta invisible sigue dando sombra
        soil.visible_camera = soil_vis
        shot(scn, f"campo_{nm}.png")


def pradera(cam, n_max=300000, skip=None):
    """Briznas de hierba alta repartidas por lo que ve la cámara (menos a lo lejos). skip(x, y) -> True las quita."""
    cpos = Vector(cam.location)
    n = 0
    while n < n_max:
        y = -0.95 + 3.6 * rnd.random() ** 1.6
        hw = 0.75 + 0.45 * (y + 0.95)
        x = 0.15 + rnd.uniform(-hw, hw)
        if rnd.random() > (1.1 / (Vector((x, y, 0)) - cpos).length) ** 2:
            continue
        n += 1
        if skip and skip(x, y):
            continue
        lean = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), 0))
        lean = lean.normalized() if lean.length > 1e-6 else Vector((1, 0, 0))
        j = rnd.uniform(-0.15, 0.15)
        c1 = (0.27, 0.27, 0.09) if rnd.random() < 0.05 else (0.15 * (1 + j), 0.33 * (1 + j), 0.055)
        yield (x, y, Vector((x, y, 0)), lean, j, (0.02, 0.06, 0.015), c1,
               rnd.uniform(0.08, 0.15), rnd.uniform(0.004, 0.007), rnd.uniform(0.3, 1.1))


def suelo_y_luz(scn):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0.15, 0.85, -0.001))
    soil = bpy.context.object
    soil.scale = (4.0, 3.7, 1)
    sm = bpy.data.materials.new("tierra")
    sm.use_nodes = True
    sm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.03, 0.045, 0.015, 1)
    sm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.95
    soil.data.materials.append(sm)
    world(scn)
    area(scn, "principal", (1.0, -1.2, 1.4), 40, 1.2, (1.0, 0.97, 0.9))
    area(scn, "relleno", (-1.4, -0.6, 0.7), 14, 1.5, (0.85, 0.9, 1.0))
    area(scn, "contra", (-0.6, 1.4, 1.0), 40, 1.0)
    area(scn, "cenital", (0, 0, 2.0), 30, 3.0)
    return soil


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


def siega():
    import bpy_extras
    scn = fresh()
    cam = side_camera(scn)
    cam.data.lens = 46
    x_of = lambda pct: 0.15 + (pct - 50) / 100 * STAGE_W
    bins = list(range(14, 86, 2))
    fondo, delante = Ribbons(), Ribbons()
    alto = {b: Ribbons() for b in bins}
    corto = {b: Ribbons() for b in bins}
    for x, y, base, lean, j, c0, c1, h, w, curl in pradera(cam):
        pct = 50 + (x - 0.15) / STAGE_W * 100
        b = next((b for b in bins if b <= pct < b + 2), None)
        if LANE[0] <= y <= LANE[1] and b is not None:
            alto[b].blade(base, h, w, lean, curl, c0, c1, 4)
            corto[b].blade(base, rnd.uniform(0.018, 0.03), w * 1.1, lean, rnd.uniform(0, 0.25),
                           (0.03, 0.08, 0.02), (0.20 * (1 + j), 0.36 * (1 + j), 0.07), 2)
            if rnd.random() < 0.06:          # recortes caídos encima de lo segado
                corto[b].blade(base + Vector((0, 0, 0.02)), 0.03, 0.004, lean, 3.0, (0.16, 0.30, 0.06), (0.24, 0.38, 0.09), 2)
        elif y < LANE[0]:
            delante.blade(base, h, w, lean, curl, c0, c1, 4)
        else:
            fondo.blade(base, h, w, lean, curl, c0, c1, 4)
    ob_fondo, ob_del = fondo.build("fondo", 0.6), delante.build("delante", 0.6)
    ob_alto = {b: r.build("alto%d" % b, 0.6) for b, r in alto.items()}
    ob_corto = {b: r.build("corto%d" % b, 0.6) for b, r in corto.items()}
    soil = suelo_y_luz(scn)
    render_setup(scn, 1050, 700, 16)
    for yy in LANE:
        v = bpy_extras.object_utils.world_to_camera_view(scn, cam, Vector((0.15, yy, 0)))
        print("FILA y=%.2f -> %.3f" % (yy, 1 - v.y))

    def state(a, b, front=False):
        ob_del.hide_render = not front
        soil.hide_render = ob_fondo.hide_render = front
        for k in bins:
            cut = a <= k + 1 <= b
            ob_alto[k].hide_render = front or cut
            ob_corto[k].hide_render = front or not cut
    state(0, 0, front=True)
    shot(scn, "siega_delante.png")
    for i, a in enumerate(P1):
        state(a, 78)
        shot(scn, "siega_ida_%02d.png" % i)
    for i, b in enumerate(P2):
        state(22, b)
        shot(scn, "siega_vuelta_%02d.png" % i)
    state(200, 200)
    shot(scn, "siega_alto.png")      # todo alto (atascado)


if MODE == "siega":
    siega()
if MODE == "barro_campo":
    barro_campo()
if MODE == "grumos":
    grumos()
if MODE == "recortes":
    recortes()
if MODE in ("campo", "all"):
    campo()
if MODE in ("cesped", "all"):
    cesped()
if MODE in ("hierba", "all"):
    hierba()
if MODE in ("barro", "all"):
    barro()
print("RENDER_OK", OUT)
