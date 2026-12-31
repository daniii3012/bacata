"""Vistas desde el GLB y láminas de control de la tanda."""
import sys
from math import sin, cos
from math import ceil, radians
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'republicana'))
from laminas import clear, setup, publish, m

ESCALAS = {'ladrillo': 2.04, 'bloque': 2.04, 'concreto': 3, 'enchape': 1.6,
           'lamina': 1.52, 'teja': 1.2, 'tela': 1, 'tablon': 2, 'tierra': 2}
base = m.surface


def material(kind, tint='#ffffff', vertex=False):
    if kind == 'esmalte':
        return base('pintada', tint, vertex)
    if kind == 'canteria':
        return base('piedra', tint, vertex)
    if kind not in ESCALAS:
        return base(kind, tint, vertex)
    key = kind, tint, vertex
    if key in m.MATERIALS:
        return m.MATERIALS[key]
    mat = base('piedra', tint, vertex).copy()
    mat.name = kind
    for n in mat.node_tree.nodes:
        if n.type == 'TEX_IMAGE':
            path = m.ART.parent / 'materiales' / (kind+'_color.webp')
            n.image = bpy.data.images.load(str(path), check_existing=True)
        elif n.type == 'VECT_MATH' and n.operation == 'SCALE':
            n.inputs['Scale'].default_value = 1/ESCALAS[kind]
    m.MATERIALS[key] = mat
    return mat


def dibujar(t, etapa):
    scene = setup()
    scene.cycles.samples = 2
    m.NOTES = m.ART.parents[2]/'docs/encargos/notas'/t.notas
    m.NOTES.mkdir(parents=True, exist_ok=True)
    m.surface = material
    meshes, cache = {}, {}
    for archivo in (t.archivo, 'personas', 'menudo'):
        bpy.ops.import_scene.gltf(filepath=str(m.ART/(archivo+'.glb')))
        for obj in list(scene.objects):
            if obj.type == 'MESH' and (archivo == t.archivo or obj.name in ('universitaria_a', 'arbol_a')):
                meshes[obj.name] = obj.data
            bpy.data.objects.remove(obj, do_unlink=True)

    def get(name, a='#2b6464', b='#efd29f'):
        if (name, a, b) not in cache:
            m.PAINT, m.PLASTER = a, b
            mesh = meshes[name].copy()
            m.paint(mesh, name == 'universitaria_a')
            # La muestra del Centro tiñe la madera. La lámina lleva el mismo tinte A.
            layers = mesh.color_attributes
            data, colors = layers[:2]
            for i, c in enumerate(data.data):
                if round(c.color[3]*255) == 23:
                    r, g, b0, _ = layers['Muestra'].data[i].color
                    layers['Muestra'].data[i].color = (*(v*k for v, k in zip((r, g, b0), m.linear(a))), 1)
            cache[name, a, b] = mesh
        return cache[name, a, b]

    def foto(label):
        scene.camera.data.clip_end = 2000
        bpy.ops.render.render()
        publish(scene, bpy.data.images['Render Result'], etapa.lower()+'-'+label)

    m.light(False)
    for mat, x, z, f, w, h, d, tint in t.cajas:
        m.block(x, z, w, h, material(mat, tint), f, d)
    for name, x, z, f, angle, a, b, scale in t.piezas:
        obj = m.put(get(name+'_a', a, b), x, z, f)
        obj.name = name+'_a'
        obj['base'] = name
        obj.scale = scale[0], scale[2], scale[1]
        obj.rotation_euler.z = radians(angle)
    for x, z, f, angle in t.gente:
        obj = m.put(get('universitaria_a'), x, z, f)
        lo, hi = min(v.co.z for v in obj.data.vertices), max(v.co.z for v in obj.data.vertices)
        obj.scale = (1.72/(hi-lo),)*3
        obj.location.z -= lo*obj.scale.z
        obj.rotation_euler.z = radians(angle)
    m.block(0, t.suelo[0]-.072, 650, .14, material('laja', '#aea09a'), 320, 644)
    x, z, span, az, dist, altura = t.vista
    centro = {"santamaria":46, "torres":52.5, "justicia":31, "lourdes":27}.get(t.archivo)
    def ver(nombre, cam, fondo=0):
        u,h,w,ang,d,z0 = cam
        m.camera(1120,700,w,(u,fondo,h),ang,z0-h,d)
        foto(nombre)
    ver("conjunto", t.vista, centro or 0)
    ver('detalle', t.ojo)
    ver('frente', (x,z,span,0,dist*1.8,z*.85))
    ver('giro', (x,z,span*1.12,45,dist*1.25,z*1.16),centro or min(23,dist*.084))
    ver("espalda", (x,z,span*1.22,(168 if t.archivo=="torres" else 148),dist*1.54,z*1.36),centro or min(30,dist*.136))
    if etapa.startswith('ajuste-'):
        centre = centro or {'catedral':31, 'monserrate':14.5, 'carmen':31}[t.archivo]
        sun = next(ob for ob in scene.objects if ob.type=='LIGHT')
        for nombre, ang in [('derecha',96),('izquierda',-96),('fondo',180)]:
            a = radians(ang-59)
            sun.rotation_euler = (-Vector((sin(a),-cos(a),.742))).to_track_quat('-Z','Y').to_euler()
            ver(nombre,(x,z,span*1.13,ang,dist*1.55,z*1.13),centre)
    for ob in list(scene.objects):
        if ob.type=='LIGHT':
            bpy.data.objects.remove(ob,do_unlink=True)
        elif 'base' in ob:
            ob.data = get(ob['base']+'_b','#403728','#fffaf0')
    m.light(True)
    ver('silueta', (x,z,span*1.11,-9,300,2.1))
