"""Vistas desde el GLB y láminas de control de la tanda."""
import sys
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
    clientes = [n+'_a' for n in t.reparto]
    for archivo in (t.archivo, 'personas', 'oficios' if etapa=='c' else 'menudo'):
        bpy.ops.import_scene.gltf(filepath=str(m.ART/(archivo+'.glb')))
        for obj in list(scene.objects):
            if obj.type == 'MESH' and (archivo == t.archivo or obj.name in clientes+['ofi_guacales_b','ofi_bultos_b']):
                meshes[obj.name] = obj.data
            bpy.data.objects.remove(obj, do_unlink=True)

    def get(name, a='#2b6464', b='#efd29f'):
        if (name, a, b) not in cache:
            m.PAINT, m.PLASTER = a, b
            mesh = meshes[name].copy()
            m.paint(mesh, name in clientes)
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
    # Luz fría que entra por el lucernario, bombillos cálidos en los puestos.
    def foco(pos,tipo,color,potencia,tam):
        luz=bpy.data.lights.new('Puesto' if tipo=='POINT' else 'Lucernario',tipo)
        luz.energy,luz.color=potencia,color
        if tipo=='AREA':
            luz.shape='RECTANGLE'
            luz.size,luz.size_y=tam,10.6
        else:
            luz.shadow_soft_size=tam
        obj=bpy.data.objects.new(luz.name,luz)
        scene.collection.objects.link(obj)
        obj.location=pos
    foco((0,3,6.209),'AREA',(.734,.866,1),1264,2.1)
    for x,z,f in t.luces:
        foco((x,-f,z),'POINT',(1,.632,.345),51,.115)
    for mat, x, z, f, w, h, d, tint in t.cajas:
        m.block(x, z, w, h, material(mat, tint), f, d)
    for name, x, z, f, angle, a, b, scale in t.piezas:
        obj = m.put(get(name+'_a', a, b), x, z, f)
        obj.scale = scale[0], scale[2], scale[1]
        obj.rotation_euler.z = radians(angle)
    for j, (x, z, f, angle) in enumerate(t.gente):
        obj = m.put(get(clientes[j%len(clientes)]), x, z, f)
        lo, hi = min(v.co.z for v in obj.data.vertices), max(v.co.z for v in obj.data.vertices)
        obj.scale = (1.72/(hi-lo),)*3
        obj.location.z -= lo*obj.scale.z
        obj.rotation_euler.z = radians(angle)
    m.block(0, t.suelo[0]-.075, 650, .14, material('laja', '#aea09a'), 320, 644)
    for label, (x, z, span, az, dist, altura) in [('conjunto', t.vista), ('detalle', t.ojo)]:
        m.camera(1160, 725, span, (x, 0, z), az, altura-z, dist)
        foto(label)
    if etapa=='c':
        # El Centro también tiene un montaje. Importar siempre el de esta carpeta.
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        m.camera(1160,725,15.21,(0,-6,3.69),-9,-1.81,15)
        foto('portada')
        m.camera(940,814,2.027,(4.5,8.613,1.862),14,-.167,2.851)
        foto('altar')
        from montaje import replanteo
        for nombre in ('restrepo','la-perseverancia'):
            clear()
            m.light(False)
            planta=replanteo(nombre)
            w,d=planta['planta']
            m.block(0,-.257,w,.261,material('laja','#ae9e91'),0,d)
            for n,x,f,z,a in planta['piezas']:
                if n in ('mer_techo','mer_cercha'):
                    continue
                obj=m.put(get(n+'_b','#345749','#e4bb82'),x,z,f)
                obj.rotation_euler.z=radians(a)
            m.camera(1438,1152,w*1.046,(0,d/2,0),0,130)
            scene.camera.data.type='ORTHO'
            scene.camera.data.ortho_scale=w*1.046
            scene.camera.location=(0,d/2,134)
            scene.camera.rotation_euler=(0,0,0)
            foto(nombre)
    if '--' not in sys.argv:
        return
    args = sys.argv[sys.argv.index('--')+2:]
    names = [t.prefijo+n for n in args]
    if not names:
        return
    # Tres tableros. En el primero va la completa junto a la sencilla a la misma escala.
    for view, angle, back in [('frente', 0, False), ('giro', 45, False), ('silueta', -16, True)]:
        clear()
        m.light(back)
        cols = (1 if len(names) <= 2 else 2 if len(names) <= 8 else 3) + (view != 'frente')
        rows = ceil(len(names)/cols)
        w = 2 if view == 'frente' else 1.29
        for i, name in enumerate(names):
            rot = Matrix.Rotation(radians(angle), 3, 'Z') @ Matrix.Rotation(radians(49 if name.startswith('mer_plato') else 12 if angle else 5), 3, 'X')
            pts = [rot @ v.co for v in meshes[name+'_a'].vertices]
            lo, hi = [Vector([fn(a[j] for a in pts) for j in range(3)]) for fn in (min, max)]
            scale = .875/max((hi.x-lo.x)/(1 if not angle else w), hi.z-lo.z)
            mid = (lo+hi)*(.5*scale)
            for level, offset in ([('a', -.5), ('b', .5)] if not angle else [('a', 0)]):
                obj = m.put(get(name+'_'+level))
                obj.rotation_euler = rot.to_euler()
                obj.scale = (scale,)*3
                obj.location = Vector(((i%cols-(cols-1)/2)*w+offset, 0, (rows-1)/2-i//cols))-mid
        ratio = w*cols/rows
        m.camera(min(1470, round(1250*ratio)), min(1250, round(1470/ratio)), w*cols*1.02,
                 (0, 0, 0))
        scene.camera.data.sensor_fit = 'HORIZONTAL'
        foto(view)
