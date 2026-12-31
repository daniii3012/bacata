"""Pruebas de los GLB. Ejecutar con blender -b -P piezas/republicana/laminas.py -- A"""
from math import cos, radians, sin
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import muestra as m

# Centro del detalle (x, salida, cota) y ancho del encuadre a 79 cm.
DETAILS = {
    'A': {
        'ventana_fronton': (.04, -.07, .935, .44),
        'balcon': (.395, .489, .70, .74),
        'puerta_balcon': (.045, -.072, .95, .68),
        'cornisa_esquina': (.284, .32, .388, 1.02),
        'imposta': (0, .14, .15, .87), 'zocalo': (0, .108, .442, .78),
        'ventana_recta': (.52, .14, -.151, .85), 'ventana_arco': (0, .114, 2.39, .93),
        'balcon_tramo': (.02, .48, .492, .94),
    },
    'B': {
        'balcon_cabo': (0, .225, .487, .588), 'ventana_recta': (.53, .136, -.124, .811),
        'vitrina': (.309, -.123, .943, .77), 'persiana': (.055, .13, .238, .58),
        'portada': (.51, -.037, 1.879, .81), 'almohadillado': (.32, .111, .861, .8),
        'marquesina': (1.13, 1.008, .612, 1.17), 'farol': (0, .569, .515, .63),
        'reloj': (0, .677, .52, 1.053),
    },
    'C': {
        'pilastra_base': (.141, .167, .267, .73), 'pilastra_fuste': (.116, .153, .506, .538),
        'pilastra_capitel': (.057, .224, .284, .637), 'balaustrada': (0, -.118, .539, .81),
        'atico': (.053, .145, .572, .94), 'fronton': (0, .115, .459, 1.071),
        'copa': (.037, .167, .528, .788), 'mansarda': (.727, -.806, 2.346, 1.226),
        'buhardilla': (.031, .117, 1.944, 1.176), 'cupulin': (.013, .208, 1.914, 1.116),
    },
    'D': {
        'lievano_galeria': (0, .333, 5.885, 1.41), 'lievano_fondo': (.093, -3.861, 1.293, .719),
        'lievano_cuerpo': (.207, .644, .872, 1.206), 'lievano_mansarda': (.31, .116, 2.193, 1.389),
        'lievano_pabellon': (0, .426, 3.794, 1.385),
        'capitolio_columna': (1.195, 1.619, 15.94, 1.827),
        'capitolio_entablamento': (0, .144, 1.927, 1.415),
        'capitolio_gradas': (.876, 2.617, .522, 1.32), 'capitolio_ala': (0, .41, 19.83, 1.483),
        'capitolio_patio': (.15, .521, 8.193, 1.592), 'capitolio_piso': (0, -.16, .003, 1.207),
        'capitolio_salon': (0, .319, 1.319, 2.097),
        'colon_escalinata': (1.417, 2.637, .851, 1.211),
        'colon_portada': (.174, -.486, 1.533, .94), 'colon_balcon': (2.596, .997, -.676, 1.259),
        'colon_salon': (.034, .382, 7.046, 1.292), 'colon_lateral': (1.497, .19, 5.968, 1.207),
        'colon_remate': (1.271, .623, 1.639, 1.812),
    },
}


def clear():
    for obj in list(bpy.context.scene.objects):
        bpy.data.objects.remove(obj, do_unlink=True)


def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m.MATERIALS.clear()
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 5
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 2
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = 5
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    return scene


def sight(meshes, name, detail, view, w, h):
    clear()
    m.light(view == 2)
    full = meshes[name + '_a']
    coords = np.asarray([tuple(v.co) for v in full.vertices])
    lo, hi = coords.min(axis=0), coords.max(axis=0)
    width, depth, height = hi-lo
    focus = (hi+lo)/2
    if view == 3:
        m.put(full)
        x, f, z, span = detail
        rise = -.285 if 'cornisa' in name else -.098
        if name.endswith(('gradas', 'escalinata', 'piso')):
            rise = .53
        m.camera(w, h, span, (x, -f, z), 67 if 'reloj' in name or 'balcon_cabo' in name else 27, rise, .79)
    else:
        a = (0, 45, -23)[view]
        rise = 0 if not view else (-3.1 if 'cornisa' in name else 1.46)
        if name.endswith(('gradas', 'escalinata', 'piso')):
            rise = (1.1, 6, 3.4)[view]
        angle = radians(a)
        eye = Vector((12*sin(angle), -12*cos(angle), rise))
        rotation = np.asarray(eye.to_track_quat('Z', 'Y').to_matrix())
        projected = (coords - focus) @ rotation
        dx, dy, _ = np.ptp(projected, axis=0)
        if view == 0:
            vertical = width > height * 1.52
            for s, level in ((-1, 'a'), (1, 'b')):
                obj = m.put(meshes[name + '_' + level], 0 if vertical else s*width*.582)
                if vertical:
                    obj.location = Vector(rotation[:, 1]) * (-s*dy*.64)
            dx, dy = (dx, dy*2.28) if vertical else (dx*2.164, dy)
        else:
            m.put(full)
            focus += rotation @ ((projected.min(axis=0)+projected.max(axis=0)) * .5)
        m.camera(w, h, 1.135*max(dx, dy*w/h), focus, a, rise)
        if name.startswith('cen_'):
            bpy.context.scene.camera.location += eye
    if view != 2 and not name.endswith(('gradas', 'escalinata', 'piso', 'entablamento', 'ala')):
        m.block(0, 1, 80, 80, m.surface('panete', '#deb180'), -max(hi[1]+.036, .04), .05)


def publish(scene, img, name):
    path = m.NOTES / (name + '.jpg')
    fmt = scene.render.image_settings
    fmt.file_format = 'JPEG'
    for quality in range(94, 59, -4):
        fmt.quality = quality
        img.save_render(str(path), scene=scene)
        if path.stat().st_size < 300_000:
            break
    else:
        raise ValueError(path)
    fmt.file_format = 'PNG'


def sheet(scene, meshes, name, detail, label):
    """Cuatro cámaras. La primera reúne los dos niveles con idéntica escala."""
    w, h, gap = 680, 454, 6
    width, height = w*2+gap, h*2+gap
    pixels = np.ones((height, width, 4), np.float32)
    with TemporaryDirectory() as tmp:
        for view in range(4):
            sight(meshes, name, detail, view, w, h)
            scene.render.filepath = str(Path(tmp) / f'{view}.png')
            bpy.ops.render.render(write_still=True)
            frame = bpy.data.images.load(scene.render.filepath)
            data = np.empty(w*h*4, np.float32)
            frame.pixels.foreach_get(data)
            x, y = (view % 2)*(w+gap), (1-view//2)*(h+gap)
            pixels[y:y+h, x:x+w] = data.reshape((h, w, 4))
            bpy.data.images.remove(frame)
    out = bpy.data.images.new(label, width=width, height=height, float_buffer=True)
    out.pixels.foreach_set(pixels.ravel())
    out.update()
    scene.view_settings.look = 'None'
    scene.view_settings.view_transform = 'Standard'
    publish(scene, out, label)
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    bpy.data.images.remove(out)


def facade(scene, meshes, stage, bays):
    clear()
    m.light(False)
    def put(key, x, z, f=0):
        return m.put(meshes['rep_' + key + '_a'], x, z, f)

    openings = {n[4:]: op['datos']['vano'] for n, _, op in m.FACADE if 'datos' in op}
    floors = 2 if bays == 2 else 3
    top = 4.2 + 3.5*(floors-1)
    for i in range(bays):
        x = 3*(i-(bays-1)*.5)
        for j in range(floors):
            bottom = 0 if not j else .7+3.5*j
            ceiling = 4.2+3.5*j
            if not j and stage != 'A':
                key = 'portada' if i == bays//2 else 'persiana' if i == 0 and bays > 2 else 'vitrina'
                sill = 0
            elif j == 1 and (i != 0 or bays == 2):
                key, sill = 'puerta_balcon', .08
                put('balcon' if bays > 2 and i < 3 else 'balcon_tramo', x, bottom+.07)
            else:
                key = ('ventana_recta', 'ventana_arco', 'ventana_fronton')[i % 3] if j else 'ventana_arco' if i%2 else 'ventana_recta'
                sill = .485 if j else 1.21
            w, h = openings[key]
            put(key, x, bottom+sill)
            mat = m.surface('panete', '#d8b587' if not j else m.PLASTER)
            for sign in (-1, 1):
                m.block(x+sign*(w+3)/4, (bottom+ceiling)/2, (3-w)/2, ceiling-bottom, mat)
            if sill:
                m.block(x, bottom+sill/2, w, sill, mat)
            m.block(x, (bottom+sill+h+ceiling)/2, w, ceiling-bottom-sill-h, mat)
        if stage != 'A' and (bays == 2 or i >= 3):
            if i == bays-2:
                put('balcon_cabo', x-1.47, 4.27)
            if i == bays-1:
                put('balcon_cabo', x+1.47, 4.27)
        put('imposta', x, 3.88)
        put('cornisa', x, top+.05)
        if stage == 'A':
            for sign in (-1, 1):
                put('zocalo', x+sign*.75, 0)
    if stage != 'A':
        left, right = -1.5*bays, 1.5*bays
        put('marquesina', right-1.5, 2.39)
        put('farol', right-.137, 1.986, .098)
        put('reloj', left+.132, 2.219, .098)
        for x in (left+.117, right-.117):
            for z in (0, 1.75):
                put('almohadillado', x, z).scale.x = .152
    m.block(0, top+.41, 3*bays, .82, m.surface('panete', m.PLASTER), -.005)
    put('cornisa_esquina', 1.5*bays, top+.05)
    put('cornisa', 1.5*bays, top+.05, -1.5).rotation_euler.z = radians(90)
    m.block(1.5*bays-.16, (top+.82)/2, .32, top+.82, m.surface('panete', m.PLASTER), -.302, 2.698)
    if stage == 'C':
        for j in range(1, bays):
            x = 3*j-1.5*bays
            put('pilastra_base', x, 4.2)
            n = 3 if bays == 2 else 6
            pitch = (top - 5.2) / n
            for k in range(n):
                put('pilastra_fuste', x, 4.66+k*pitch).scale.z = pitch
            put('pilastra_capitel', x, top-.54)
        roof = top+.85
        if bays == 2:
            put('buhardilla', -1.5, roof)
            put('mansarda', 1.5, roof)
        else:
            put('cupulin', -6, roof, -1.45)
            for x in (-3.75, -2.25):
                put('balaustrada', x, roof)
            for x in (-4.26, -1.74):
                put('copa', x, roof+.90, -.14)
            put('atico', 0, roof)
            put('fronton', 0, roof+1.299)
            put('mansarda', 3, roof)
            put('buhardilla', 6, roof)
        m.block(0, roof-.031, 3*bays, .062, m.surface('piedra'), -.005, 3.2)
    m.block(0, -.08, 100, .16, m.surface('laja', '#c5c4c9'), 50, 100)
    person = m.put(meshes['universitaria_a'], 1.5*bays-1.23, f=1.28)
    low, high = min(v.co.z for v in person.data.vertices), max(v.co.z for v in person.data.vertices)
    person.scale = (1.72 / (high-low),)*3
    person.location.z = -low * person.scale.z
    person.rotation_euler.z = radians(118)
    if stage == 'C':
        if bays == 2:
            m.camera(1040, 1310, 11.95, (0, 0, 5.37), 20, -1.72, 17)
        else:
            m.camera(1580, 1260, 22.9, (0, 0, 7.18), -13, -1.27, 31)
    elif bays == 2:
        m.camera(1030, 1190, 10.6, (0, 0, 3.93), 17, -2.16, 13)
    else:
        m.camera(1640, 1230, 21, (0, -.12, 5.87), 14, -2.5, 27)
    bpy.ops.render.render()
    publish(scene, bpy.data.images['Render Result'], f'{stage.lower()}-muro{bays}')


if __name__ == '__main__':
    stage, *wanted = sys.argv[sys.argv.index('--')+1:]
    scene = setup()
    meshes = m.library(True, 'centro' if stage == 'D' else 'republicana')
    for key, target in DETAILS[stage].items():
        if not wanted or key in wanted:
            sheet(scene, meshes, ('cen_' if stage == 'D' else 'rep_') + key, target,
                  stage.lower() + '-' + key.replace('_', '-'))
    if stage == 'D':
        if not wanted or 'muro' in wanted:
            from vistas import places
            places(scene, meshes, clear, publish)
    elif not wanted or 'muro' in wanted:
        for count in (2, 5):
            facade(scene, meshes, stage, count)
