"""Composición de los tramos de centro.glb con sol rasante y una persona de 1,72 m."""
from math import radians

import bpy

import muestra as m
from montaje import SITES


def shell(site):
    """Volúmenes de prueba detrás de los paños. No se exportan al kit."""
    stone = m.surface('piedra', '#ead8b5')
    if site == 'palacio-lievano':
        m.block(0, 8.21, 134, 16.42, m.surface('panete', '#e2aa67'), -4.38, 27.62)
        m.block(0, 17.707, 133.64, 2.615, m.surface('hierro', '#859ba5'), -3.425, 27.47)
        for s in (-1, 1):
            m.block(s*66.76, 8.21, .48, 16.42, stone, -.763, 3.633)
    elif site == 'capitolio':
        for s in (-1, 1):
            m.block(s*46.324, 11.214, 36.352, 22.428, stone, -1.032, 65.968)
            m.block(s*26.075, 11.214, 4.102, 22.428, stone, -1.032, 15.96)
        m.block(0, 11.214, 56.33, 22.428, stone, -45.21, 21.79)
        m.block(0, 23.61, 22.52, 2.38, stone, -44.7, 20.41)
    else:
        m.block(0, 8.1, 38, 16.2, stone, -1.045, 52.955)
        m.block(0, -.9, 38, 1.8, stone, -.015, 53.96)


def figure(meshes, x, f, z):
    person = m.put(meshes['universitaria_a'], x, z, f)
    lo, hi = min(v.co.z for v in person.data.vertices), max(v.co.z for v in person.data.vertices)
    person.scale = (1.72 / (hi-lo),)*3
    person.location.z -= lo*person.scale.z
    person.rotation_euler.z = radians(116)


def places(scene, meshes, clear, publish):
    # El segundo encuadre de cada lugar reúne dos ejes consecutivos.
    tests = {
        'palacio-lievano': ('lievano', (165, 11, 7, 169), (2.68, 15.6, 5.14, 17, 19), (1.86, 1, 0)),
        'capitolio': ('capitolio', (166, 11, -8, 178), (0, 25.6, 9.12, -13, 32), (2.28, 4.18, 0)),
        'teatro-colon': ('colon', (52.7, 9.55, 10, 56), (3.2, 17.5, 4.25, 19, 18), (2.66, 1.371, -.18)),
    }
    for site, (label, broad, close, actor) in tests.items():
        clear()
        m.light(False)
        for name, x, f, z, angle in SITES[site]():
            obj = m.put(meshes[name+'_a'], x, z, f)
            obj.rotation_euler.z = radians(angle)
        shell(site)
        floor = -1.8 if site == 'teatro-colon' else -.013
        m.block(0, floor-.12, 550, .24, m.surface('laja', '#c0b6aa'), 300, 545)
        figure(meshes, *actor)
        span, focus, angle, distance = broad
        for frame in ('frente', 'escala'):
            if frame == 'frente':
                m.camera(1850, 744 if label != 'colon' else 1050, span, (0, 0, focus), angle, -1.6, distance)
            else:
                x, span, z, angle, distance = close
                m.camera(1300, 1080, span, (x, 0, z), angle, 1.68-z, distance)
            scene.camera.data.clip_end = 500
            bpy.ops.render.render()
            publish(scene, bpy.data.images['Render Result'], f'd-{label}-{frame}')
