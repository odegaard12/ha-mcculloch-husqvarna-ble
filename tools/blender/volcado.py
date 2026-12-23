"""El robot volcado de verdad: la panza con su disco y sus cuchillas, apoyado en el lomo y algo ladeado hacia la cámara.

Lo usan rob_model.py y landroid_model.py con el modo «volcado» (sale volcado.png, con la misma cámara que las vistas).
"""
import math

import bpy
import numpy as np


def _mat(nombre, color, rough, metal=0.0):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value, p.inputs["Metallic"].default_value = rough, metal
    return m


def panza(root, z, x, r, ancho, largo):
    """Bajos del robot a la altura z: tapa con nervios y tornillos, y el disco de corte (radio r, centrado en x)."""
    plastico, gris = _mat("tapa_bajos", (.035, .038, .041), .55), _mat("disco", (.16, .17, .18), .45)
    acero, hueco = _mat("cuchilla", (.75, .77, .79), .25, 1.0), _mat("hueco_disco", (.006, .006, .007), .9)
    piezas = []

    def cil(rad, alto, px, py, pz, m):
        bpy.ops.mesh.primitive_cylinder_add(radius=rad, depth=alto, location=(px, py, pz), vertices=96)
        piezas.append(bpy.context.object)
        piezas[-1].data.materials.append(m)

    def caja(tam, px, py, pz, m, giro=0.0, canto=.002):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(px, py, pz), rotation=(0, 0, giro))
        o = bpy.context.object
        o.scale = tam
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        b = o.modifiers.new("canto", "BEVEL")
        b.width, b.segments = canto, 3
        o.data.materials.append(m)
        piezas.append(o)

    caja((largo, ancho, .010), x + .02, 0, z - .002, plastico, canto=.004)
    for k in (-1, 1):                                  # nervios a los lados y tornillos en las esquinas
        for j in range(3):
            caja((largo * .8, .004, .005), x + .02, k * (ancho / 2 - .010 - j * .009), z - .008, plastico, canto=.001)
        for d in (-1, 1):
            cil(.006, .004, x + .02 + d * (largo / 2 - .014), k * (ancho / 2 - .040), z - .008, acero)
    cil(r + .016, .004, x, 0, z - .008, hueco)
    cil(r, .009, x, 0, z - .014, gris)
    cil(r * .42, .007, x, 0, z - .020, plastico)
    cil(.009, .006, x, 0, z - .025, acero)
    for k in range(3):                                 # tres cuchillas sueltas en el borde, cada una con su tornillo
        a = math.radians(20 + 120 * k)
        caja((.036, .019, .0014), x + math.cos(a) * (r + .002), math.sin(a) * (r + .002), z - .0195, acero, a + .5, canto=.0004)
        cil(.0055, .005, x + math.cos(a) * (r - .010), math.sin(a) * (r - .010), z - .022, acero)
    bpy.context.view_layer.update()
    for o in piezas:
        mw = o.matrix_world.copy()
        o.parent = root
        o.matrix_world = mw


def vuelca(root, ladeo=16, tope=9):
    """Pone el robot patas arriba, con el morro caído hasta que toca el suelo (como mucho `tope` grados)."""
    def puntos():
        bpy.context.view_layer.update()
        dg, t = bpy.context.evaluated_depsgraph_get(), []
        for o in root.children_recursive:
            if o.type in ("MESH", "FONT", "CURVE"):
                ev = o.evaluated_get(dg)
                me = ev.to_mesh()
                v = np.empty(len(me.vertices) * 3)
                me.vertices.foreach_get("co", v)
                m = np.array(ev.matrix_world)
                t.append(v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3])
                ev.to_mesh_clear()
        return np.vstack(t)

    def cabeceo(g):
        root.rotation_euler = (math.pi + math.radians(ladeo), math.radians(g), 0)
        p = puntos()
        return p[p[:, 0] < -.12][:, 2].min() - p[p[:, 0] > .02][:, 2].min(), p[:, 2].min()   # morro - trasera

    signo = -1 if cabeceo(-1)[0] < cabeceo(1)[0] else 1
    g = next((g for g in np.arange(0, tope, .5) if cabeceo(signo * g)[0] <= 0), tope)
    root.location.z = -cabeceo(signo * g)[1] - .012       # hundido un dedo en la hierba
    print("VOLCADO cabeceo", signo * g)
