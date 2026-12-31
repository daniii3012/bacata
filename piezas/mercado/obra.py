"""Perfiles en metros. El eje f positivo sale hacia el observador."""
from math import atan2, cos, degrees, hypot, pi, sin
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'republicana'))
from oficio import ART, escribir, sweep
from fachada import save_source

P, I, M, C, V, L, H = 'esmalte', 'hierro', 'madera', 'concreto', 'vidrio', 'liso', 'lamina'
S = (-1, 1)
W = '#ffffff'


def box(p, m, x, f, z, w, d, h, c=W, b=.008, **kw):
    p.caja(m, (x, f, z), (w, d, h), color=c, bisel=b, **kw)


def rail(p, m, a, b, size=.022, c=W, sides=7, **kw):
    p.tubo(m, [a, b], size/2, sides, color=c, **kw)


def strip(p, m, x, z, u, v, f, w, d, c=W, bevel=.004):
    box(p, m, (x+u)/2, f, (z+v)/2, w, d, hypot(x-u, z-v), c, bevel,
        ladeo=degrees(atan2(u-x, v-z)))


def frame(p, m, x, f, z, w, h, a, d, c=W, b=.006):
    """Medidas exteriores. Z en la arista inferior."""
    for s in S:
        box(p, m, x+s*(w-a)/2, f, z+h/2, a, d, h, c, b)
        box(p, m, x, f, z+h/2+s*(h-a)/2, w-2*a, d, a, c, b)


def disc(p, m, x, f, z, r, d, c, n=16):
    p.torno(m, (x, f, z), [(r, 0), (r, d*.72), (r*.84, d)], n, cabeceo=90, color=c)


def weather(build):
    def finish(p):
        build(p)
        for me, mat, _, _, marks, _ in p.partes:
            # Materiales sin dibujo direccional. Una coordenada por punto evita
            # duplicar la fruta y el follaje en los cambios de cara de la caja UV.
            if mat in (L,'hoja','luz'):
                uv=me.uv_layers.active.data
                for loop in me.loops:
                    x,y,z=me.vertices[loop.vertex_index].co
                    uv[loop.index].uv=(x+.45*y,z+.16*y)
            if p.nombre == "ofi_silla":
                marks[:] = 0
                continue
            if mat != P:
                continue
            # El óxido de los cantos se concentra abajo y en las uniones.
            for face in me.polygons:
                x, y, z = face.center
                if z > .44 and not (.865 < z < .899 and abs(x) > .55):
                    marks[face.index] = 0
                elif z < .1 and abs(x) > .33:
                    marks[face.index] = 1
    return finish


def piece(name, build, opening=None, **op):
    if opening:
        op['datos'] = {'vano': list(opening)}
    return name, weather(build), op


def bake(stem, pieces, limits, columns=5, pitch=(3.8, 4)):
    path = ART / (stem+'.glb')
    counts = escribir(path, pieces)
    for name, (a, b) in counts.items():
        print(f'{name:28} {a:5} / {b:4}')
    for name, (a, b) in counts.items():
        near, far = limits(name)
        assert a <= near and b <= far, f'{name} supera {near} / {far}'
    size = path.stat().st_size
    print(path.name, size)
    assert size <= 5_000_000
    # El nombre de origen se resuelve desde el directorio de la familia del Centro.
    save_source(pieces, '../'+HERE.name+'/'+stem, columns=columns, pitch=pitch)
