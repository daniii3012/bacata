"""Muestrario de los dos niveles del GLB, con los materiales y la escala de la ciudad.

blender -b -P piezas/republicana/muestra.py
blender -b -P piezas/republicana/muestra.py -- todo
Se pueden pedir vistas por nombre, por ejemplo: -- balcon-frente muro
"""
import argparse
from math import cos, radians, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fachada import ART, FACADE
from taller import MATERIALES, hexa

NOTES = ART.parents[2] / 'docs/encargos/notas/02-centro-republicano'
WINDOW, BALCONY, CORNICE = [name for name, *_ in FACADE[:3]]
MATERIALS = {}
# Color de muestra. En la ciudad estos dos tintes vienen de la casa.
PAINT, PLASTER = '#28565b', '#d69864'
CLOTHES = ['#bd7859', '#a23b2b', '#253445', '#281e23', '#edb458', '#ffffff']


def linear(hex_color):
    return tuple(c ** 2.2 for c in hexa(hex_color))


def surface(kind, tint='#ffffff', vertex=False):
    """Baldosas del proyecto a escala real. El taller guarda las UV en metros."""
    key = kind, tint, vertex
    if key in MATERIALS:
        return MATERIALS[key]
    mat = bpy.data.materials.new(kind)
    MATERIALS[key] = mat
    mat.use_nodes = True
    tree = mat.node_tree
    node, link = tree.nodes.new, tree.links.new
    shader = tree.nodes.get('Principled BSDF')
    shader.inputs['Roughness'].default_value = {'hierro': .39, 'pintada': .46, 'vidrio': .19}.get(kind, .83)
    shader.inputs['Metallic'].default_value = {'hierro': .61, 'vidrio': .35}.get(kind, 0)
    if kind == 'vidrio':
        # Sustituto de taller. En el navegador se usa el interior de pintura.ts.
        uv = node('ShaderNodeTexCoord')
        slope = node('ShaderNodeVectorMath')
        slope.operation = 'DOT_PRODUCT'
        slope.inputs[1].default_value = (.22, .81, 0)
        link(uv.outputs['UV'], slope.inputs[0])
        ramp = node('ShaderNodeValToRGB')
        stops = ramp.color_ramp.elements
        stops[0].color = (*linear('#7392ac'), 1)
        stops[1].color = (*linear('#4d3e38'), 1)
        for t, c in ((.39, '#3c5365'), (.405, '#18232c'), (.67, '#262933')):
            stops.new(t).color = (*linear(c), 1)
        link(slope.outputs['Value'], ramp.inputs[0])
        link(ramp.outputs[0], shader.inputs['Base Color'])
        return mat
    if vertex:
        attr = node('ShaderNodeVertexColor')
        attr.layer_name = 'Muestra'
        base = attr.outputs[0]
    else:
        base = node('ShaderNodeRGB').outputs[0]
        base.default_value = (*linear(tint), 1)
    scale = {'panete': 3, 'pintada': 1.6, 'madera': 1.6, 'hierro': .8, 'piedra': 2, 'laja': 2.9}
    if kind in scale:
        uv = node('ShaderNodeTexCoord')
        mapping = node('ShaderNodeVectorMath')
        mapping.operation = 'SCALE'
        mapping.inputs['Scale'].default_value = 1 / scale[kind]
        link(uv.outputs['UV'], mapping.inputs[0])
        tex = node('ShaderNodeTexImage')
        tex.image = bpy.data.images.load(str(ART.parent / 'materiales' / f'{kind}_color.webp'), check_existing=True)
        link(mapping.outputs[0], tex.inputs['Vector'])
        mix = node('ShaderNodeMixRGB')
        mix.blend_type = 'MULTIPLY'
        mix.inputs[0].default_value = 1
        link(tex.outputs['Color'], mix.inputs[1])
        link(base, mix.inputs[2])
        base = mix.outputs[0]
        bump = node('ShaderNodeBump')
        bump.inputs['Strength'].default_value = .36
        bump.inputs['Distance'].default_value = .012 if kind != 'hierro' else .003
        link(tex.outputs['Color'], bump.inputs['Height'])
        link(bump.outputs['Normal'], shader.inputs['Normal'])
    link(base, shader.inputs['Base Color'])
    return mat


def paint(mesh, person=False):
    """Decodifica los dos juegos de color del taller sin alterar la geometría."""
    mesh.materials.clear()
    data, colors = mesh.color_attributes[:2]
    out = mesh.color_attributes.new(name='Muestra', type='FLOAT_COLOR', domain='CORNER')
    slots = {}
    joinery = '#f3ead2' if mesh.name.startswith('cen_colon_') else PAINT
    plaster = '#e2ac66' if mesh.name.startswith('cen_lievano_') else PLASTER
    for poly in mesh.polygons:
        kind = 'ropa' if person else MATERIALES[round(data.data[poly.loop_start].color[3] * 255)]
        if kind not in slots:
            slots[kind] = len(slots)
            mesh.materials.append(surface(kind, vertex=True))
        poly.material_index = slots[kind]
        for i in poly.loop_indices:
            occlusion, wear, seed, _ = data.data[i].color
            r, g, b, alpha = colors.data[i].color
            tint = CLOTHES[round(alpha * 255)] if person else {'pintada': joinery, 'panete': plaster}.get(kind, '#ffffff')
            k = (.67 + .33 * occlusion) * (1 + .22 * wear)
            if kind == 'piedra':
                k *= .86 + .30 * seed
            out.data[i].color = (*(v ** 2.2 * t * k for v, t in zip((r, g, b), linear(tint))), 1)


def library(with_person, stem='republicana'):
    for name in ((stem, 'personas') if with_person else (stem,)):
        bpy.ops.import_scene.gltf(filepath=str(ART / (name + '.glb')))
    meshes = {}
    for obj in list(bpy.context.scene.objects):
        if obj.name == 'universitaria_a' or obj.name.startswith(('rep_', 'cen_')):
            meshes[obj.name] = obj.data
            paint(obj.data, obj.name == 'universitaria_a')
        bpy.data.objects.remove(obj, do_unlink=True)
    return meshes


def put(mesh, x=0, z=0, f=0):
    obj = bpy.data.objects.new(mesh.name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = (x, -f, z)
    return obj


def block(x, z, w, h, mat, f=0, d=.3):
    """Soporte de la prueba. Las coordenadas son continuas a ambos lados de un vano."""
    mesh = bpy.data.meshes.new('Muro de muestra')
    verts = [(x + s * w / 2, y - f, z + t * h / 2) for y in (0, d)
             for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    mesh.from_pydata(verts, [], [(0, 1, 2, 3), (7, 6, 5, 4), (4, 5, 1, 0),
                               (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
    uv = mesh.uv_layers.new()
    for face in mesh.polygons:
        for i in face.loop_indices:
            a, b, c = verts[mesh.loops[i].vertex_index]
            uv.data[i].uv = (b if abs(face.normal.x) > .5 else a, b if abs(face.normal.z) > .5 else c)
    mesh.materials.append(mat)
    return put(mesh)


def wall(x, bottom, width, top, sill=None, tint=PLASTER):
    mat = surface('panete', tint)
    if sill is None:
        block(x, (top + bottom) / 2, width, top - bottom, mat)
        return
    for s in (-1, 1):
        block(x + s * (width + 1.2) / 4, (bottom + top) / 2, (width - 1.2) / 2, top - bottom, mat)
    for a, b in ((bottom, sill), (sill + 2.2, top)):
        block(x, (a + b) / 2, 1.2, b - a, mat)


def assembly(meshes, bays, floors):
    height, width = floors * 3.5, bays * 3
    for col in range(bays):
        x = (col - (bays - 1) / 2) * 3
        for level in range(floors):
            z = level * 3.5
            wall(x, z, 3, z + 3.5, z + .485)
            put(meshes[WINDOW + '_a'], x, z + .485)
            if level and (level + col) % 2:
                put(meshes[BALCONY + '_a'], x, z + .316)
        put(meshes[CORNICE + '_a'], x, height)
    block(0, height + .37, width, .74, surface('panete', PLASTER), f=-.002)
    block(0, .139, width, .278, surface('piedra', '#998777'), f=.024)
    block(0, -.08, 100, .16, surface('laja', '#c5c4c9'), f=50, d=100)
    person = put(meshes['universitaria_a'], width / 2 - .41, f=.84)
    low, high = min(v.co.z for v in person.data.vertices), max(v.co.z for v in person.data.vertices)
    person.scale = (1.72 / (high - low),) * 3
    person.location.z = -low * person.scale.z
    person.rotation_euler.z = radians(118)


def light(back):
    scene = bpy.context.scene
    scene.world = bpy.data.worlds.new('Luz de altura')
    world = scene.world
    world.use_nodes = True
    sky = world.node_tree.nodes.get('Background')
    sky.inputs['Color'].default_value = (.49, .67, 1., 1)
    sky.inputs['Strength'].default_value = 1.05 if back else .76
    sun = bpy.data.lights.new('Sol de costado', 'SUN')
    sun.energy = 8.5 if back else 6.4
    sun.color = (1, .68, .39) if back else (1, .89, .73)
    sun.angle = radians(2)
    obj = bpy.data.objects.new(sun.name, sun)
    scene.collection.objects.link(obj)
    direction = Vector((-.85, .76, .45) if back else (-.92, -.85, 1.04))
    obj.rotation_euler = (-direction).to_track_quat('-Z', 'Y').to_euler()


def camera(w, h, span, focus, azimuth=0, rise=0, distance=None):
    lens = bpy.data.cameras.new('Cámara')
    cam = bpy.data.objects.new(lens.name, lens)
    scene = bpy.context.scene
    scene.collection.objects.link(cam)
    scene.camera = cam
    render = scene.render
    render.resolution_x, render.resolution_y = w, h
    if distance:
        lens.lens = lens.sensor_width * distance / span
    else:
        lens.type = 'ORTHO'
        lens.ortho_scale = span
        distance = 12
    a = radians(azimuth)
    eye = Vector((distance * sin(a), -distance * cos(a), rise))
    cam.location = Vector(focus) + eye
    cam.rotation_euler = (-eye).to_track_quat('-Z', 'Y').to_euler()


def stage(meshes, shot):
    light(shot.endswith('contraluz'))
    if shot in ('fachada', 'muro'):
        full = shot == 'fachada'
        assembly(meshes, 5 if full else 2, 3 if full else 2)
        if full:
            camera(1560, 1110, 21, (0, -.1, 5.5), 13, -1.65, 26)
        else:
            camera(1050, 1260, 10.6, (0, 0, 3.42), -10, -1.82, 10)
        return
    if shot == 'ventana-detalle':
        put(meshes[WINDOW + '_a'])
        wall(0, -2, 6, 5, 0)
        camera(1280, 855, 1.15, (0, -.17, 2.526), 22, -.165, .86)
        return
    if shot == 'cornisa-detalle':
        put(meshes[CORNICE + '_a'])
        wall(0, -2, 6, 3, tint='#e3b88e')
        camera(1280, 855, 1.05, (.375, -.40, .322), -30, -.34, .8)
        return
    if shot == 'balcon-detalle':
        put(meshes[BALCONY + '_a'])
        wall(0, -2, 6, 2, tint='#edc091')
        camera(1280, 950, 1.03, (0, -.49, .525), 25, -.105, .78)
        return
    part, angle = shot.split('-')
    name, center, span, w, h, pitch = {
        'ventana': (WINDOW, 1.36, 3.53, 825, 1200, .0),
        'balcon': (BALCONY, .25, 2.44, 1152, 940, .8),
        'cornisa': (CORNICE, .405, 3.58, 1344, 660, -4.4),
    }[part]
    pair, back = angle == 'niveles', angle == 'contraluz'
    turn = {'frente': 0, '45': 45, 'contraluz': 28, 'niveles': 0}[angle]
    sep = {'ventana': 2.29, 'balcon': 2.25, 'cornisa': 3.38}[part]
    for level, x in ([('a', -sep / 2), ('b', sep / 2)] if pair else [('a', 0)]):
        put(meshes[name + '_' + level], x)
        if not back:
            wall(x, -5, sep if pair else 10, 6, 0 if name == WINDOW else None,
                 PLASTER if name == WINDOW else '#e3b88e')
    if pair:
        for s in (-1, 1):
            wall(s * (sep + 1), -5, 2, 6, tint=PLASTER if name == WINDOW else '#e3b88e')
        w, h, span = {'ventana': (1460, 1020, 5.05), 'balcon': (1460, 710, 4.68),
                      'cornisa': (1560, 425, 7.04)}[part]
    if name == CORNICE and turn:
        h = 838
    camera(w, h, span, (0, -.26 if name != WINDOW else -.06, center), turn,
           pitch if turn or (pair and name == CORNICE) else 0)


def draw(shot, options):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATERIALS.clear()
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = options.samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 3
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = 5
    scene.view_settings.look = 'AgX - Medium High Contrast'
    stage(library(shot in ('fachada', 'muro')), shot)
    render = scene.render
    render.resolution_percentage = options.scale
    render.image_settings.file_format = 'JPEG'
    render.image_settings.quality = 94
    path = options.salida / f'{shot}.jpg'
    render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    while path.stat().st_size >= 300_000 and render.image_settings.quality > 60:
        render.image_settings.quality -= 4
        bpy.data.images['Render Result'].save_render(str(path))
    if path.stat().st_size >= 300_000:
        raise ValueError(f'{path.name} excede los 300 kB')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('shots', nargs='*', default=['fachada'])
    parser.add_argument('--salida', type=Path, default=NOTES)
    parser.add_argument('--scale', type=int, default=100)
    parser.add_argument('--samples', type=int, default=12)
    options = parser.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
    options.salida.mkdir(parents=True, exist_ok=True)
    shots = options.shots
    if 'todo' in shots:
        shots = [f'{part}-{angle}' for part in ('ventana', 'balcon', 'cornisa')
                 for angle in ('frente', '45', 'contraluz', 'niveles', 'detalle')] + ['muro', 'fachada']
    for shot in shots:
        draw(shot, options)
