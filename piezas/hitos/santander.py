"""Parque Santander: pedestal de piedra para la estatua, fuente de dos tazas, las letras de la ciudad y las mesas de ajedrez.

`x` corre hacia la derecha de quien mira desde la Séptima y `f` hacia esa calle. Cada pieza nace sobre su propio origen, en el piso.
Todas bajan medio metro bajo tierra: el parque cae con la loma.
"""
from math import cos, pi, sin

import bpy

from quinta import letrero
from sitio import *

NAME, PREFIX, PITCH = 'santander', 'san_', (20, 20)
C_, L_ = 'canteria', 'liso'
PIEDRA, CLARA, HONDA = '#d9cbb0', '#e6dbc4', '#b9aa8c'
BRONCE, AGUA = '#5a4630', '#6f979c'
# Un color por letra, con el canto claro: los de las fachadas del centro.
TINTAS = ('#1f7f86', '#d39a2c', '#a8432f', '#4f7f45', '#7c3150', '#2f5f9a')
FRENTE = '#f3ead6'


def pedestal(p):
    """Dos gradas, zócalo, dado con su placa y cornisa. Lo de arriba queda a 3,53 m."""
    b = 0 if p.sencilla else .02
    box(p, C_, 0, 0, -.16, 4.6, 4.6, .68, HONDA, b)
    box(p, C_, 0, 0, .27, 3.7, 3.7, .18, PIEDRA, b)
    box(p, C_, 0, 0, .535, 2.4, 2.4, .35, PIEDRA, b)
    box(p, C_, 0, 0, .79, 2.16, 2.16, .16, CLARA, .05 if b else 0)
    box(p, C_, 0, 0, 1.92, 1.74, 1.74, 2.1, CLARA, b)
    box(p, C_, 0, 0, 3.03, 2.0, 2.0, .12, PIEDRA, .04 if b else 0)
    box(p, C_, 0, 0, 3.16, 2.26, 2.26, .14, CLARA, .03 if b else 0)
    box(p, C_, 0, 0, 3.38, 1.6, 1.6, .3, PIEDRA, b)
    if p.sencilla:
        return
    for g in (0, 90, 180, 270):
        p.mover(giro=g)
        box(p, C_, 0, .875, 1.92, 1.3, .03, 1.66, PIEDRA, .012)
    p.mover()
    box(p, L_, 0, .9, 1.96, 1.2, .035, .6, BRONCE, .01)
    for i, t in enumerate(('SANTANDER', '1792 · 1840')):
        letrero(p, t, 0, .916, 1.99-.24*i, .1 if i == 0 else .085, '#e8cf9a', .006)


def fuente(p):
    """Pila redonda y dos tazas: el agua rebosa de una a la otra."""
    n = 14 if p.sencilla else 40
    p.torno(C_, (0, 0, 0), [(2.98, -.9), (2.98, .04), (2.86, .1), (2.86, .33), (2.98, .39), (2.98, .48), (2.5, .48), (2.5, -.02), (0, -.02)], n, color=CLARA, tapas=False)
    p.torno('agua', (0, 0, .36), [(2.52, 0), (0, .001)], n, color=AGUA, tapas=False)
    p.torno(C_, (0, 0, 0), [(.52, -.02), (.52, .5), (.34, .6), (.2, .82), (.17, 1.0), (.26, 1.14), (.5, 1.24), (1.08, 1.42), (1.14, 1.5), (1.06, 1.5), (.5, 1.36), (.16, 1.4), (.12, 1.8), (.2, 1.9), (.52, 2.04), (.56, 2.1), (.5, 2.1), (.12, 2.0), (.08, 2.24), (0, 2.34)], n, color=PIEDRA)
    p.torno('agua', (0, 0, 1.46), [(1.05, 0), (0, .001)], n, color=AGUA, tapas=False)
    p.torno('agua', (0, 0, 2.07), [(.5, 0), (0, .001)], n, color=AGUA, tapas=False)
    if p.sencilla:
        return
    for k, r0, z0, r1, z1, w in ((9, .55, 2.09, .82, 1.47, .012), (15, 1.13, 1.49, 1.6, .37, .014)):
        for i in range(k):
            a = 2*pi*(i+.3*(i % 2))/k
            hilo = [((r0+(r1-r0)*t**.6)*sin(a), (r0+(r1-r0)*t**.6)*cos(a), z0+(z1-z0)*t**1.7) for t in (0, .12, .3, .5, .75, 1)]
            p.tubo(L_, hilo, w*(1.7 if r1 > 1 else 1.4), 6, color='#e4f0f2')


def _glifo(ch, alto, hondo, peso, vueltas):
    """Contorno de una letra gruesa, como malla: puntos (x, f, z), caras del frente y caras del canto."""
    cu = bpy.data.curves.new('letra', 'FONT')
    cu.body, cu.size, cu.extrude, cu.offset, cu.resolution_u = ch, 1, .5, peso, vueltas
    ob = bpy.data.objects.new('letra', cu)
    bpy.context.scene.collection.objects.link(ob)
    vista = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = vista.to_mesh()
    v = [tuple(q.co) for q in me.vertices]
    planas = [tuple(q.vertices) for q in me.polygons if abs(q.normal.z) > .7]
    canto = [tuple(q.vertices) for q in me.polygons if abs(q.normal.z) <= .7]
    vista.to_mesh_clear()
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(cu)
    e = alto/(.7+2*peso)
    x0, x1 = min(q[0] for q in v), max(q[0] for q in v)
    return [((q[0]-(x0+x1)/2)*e, q[2]*hondo, (q[1]+peso)*e) for q in v], planas, canto, (x1-x0)*e


def letras(p):
    """BACATÁ, en letras de metro y medio sobre un zócalo. Se leen desde la Séptima."""
    hechas = [_glifo(ch, 1.55, .5, .055, 1 if p.sencilla else 5) for ch in 'BACATÁ']
    aire = .13
    ancho = sum(h[3] for h in hechas)+aire*5
    box(p, 'concreto', 0, 0, -.13, ancho+.9, 1.0, .82, '#a9a397', 0 if p.sencilla else .02)
    x = -ancho/2
    for (pts, planas, canto, w), c in zip(hechas, TINTAS):
        q = [(a+x+w/2, b, z+.28) for a, b, z in pts]
        p.malla('esmalte', q, planas, color=c, suave=20)
        p.malla('esmalte', q, canto, color=FRENTE, suave=50)
        x += w+aire


def ajedrez(p):
    """Mesa de concreto con el tablero embutido y dos butacos. La partida va por la mitad."""
    box(p, 'concreto', 0, 0, .3, .34, .34, .9, '#aaa69c', 0 if p.sencilla else .015)
    box(p, 'concreto', 0, 0, .72, .86, .86, .08, '#bcb7ab', 0 if p.sencilla else .012)
    for s in S:
        p.torno(L_, (0, s*.82, 0), [(.17, -.2), (.15, .36), (.21, .4), (.21, .455), (.19, .47), (0, .47)], 8 if p.sencilla else 18, color='#b3aea2')
    if p.sencilla:
        box(p, L_, 0, 0, .762, .6, .6, .006, '#8a6c4c')
        return
    t = .075
    for i in range(8):
        for j in range(8):
            box(p, L_, (i-3.5)*t, (j-3.5)*t, .763, t, t, .007, '#efe2c4' if (i+j) % 2 else '#4a3223')
    # Peones regados y las piezas grandes todavía atrás.
    blancas = [(0, 6), (1, 6), (2, 5), (3, 4), (5, 6), (6, 6), (0, 7), (2, 7), (4, 7), (6, 7), (4, 5)]
    negras = [(0, 1), (1, 2), (3, 3), (4, 2), (6, 1), (7, 1), (0, 0), (3, 0), (4, 0), (7, 0), (5, 2)]
    for lista, c in ((blancas, '#f2e8d2'), (negras, '#2a201b')):
        for i, j in lista:
            h = 1.0 if j in (1, 2, 3, 4, 5, 6) else 1.6
            p.torno(L_, ((i-3.5)*t, (j-3.5)*t, .766), [(.024, 0), (.024, .008), (.011, .018), (.009, .034*h), (.016, .042*h), (.01, .056*h), (0, .062*h)], 7, color=c)


def capa(p):
    """Capa de paño que cae de los hombros a los talones, para la estatua. Talla de una persona; mira a +f."""
    n, filas = (9, 4) if p.sencilla else (40, 12)
    pts, caras = [], []
    for cara_ in (0, 1):
        for j in range(filas+1):
            t = j/filas
            z = 1.47-1.36*t
            w, d = .235+.13*t**.8, .15+.2*t**.9
            for i in range(n+1):
                a = pi*(-.5+(i/n))*1.16
                pliegue = 1+(.02+.075*t)*sin(i/n*pi*9+.6*sin(5*t))
                r = pliegue-(.035 if cara_ else 0)
                caida = .03*(1-t)*cos(a)
                pts.append((w*r*sin(a), -d*r*cos(a)*(1 if abs(a) < pi/2 else 1.3), z+caida))
    m = n+1
    for cara_ in (0, 1):
        b = cara_*(filas+1)*m
        for j in range(filas):
            for i in range(n):
                q = (b+j*m+i, b+j*m+i+1, b+(j+1)*m+i+1, b+(j+1)*m+i)
                caras.append(q if cara_ else q[::-1])
    t = (filas+1)*m
    for j in range(filas):
        for i in (0, n):
            q = (j*m+i, (j+1)*m+i, t+(j+1)*m+i, t+j*m+i)
            caras.append(q if i else q[::-1])
    for j in (0, filas):
        for i in range(n):
            q = (j*m+i, j*m+i+1, t+j*m+i+1, t+j*m+i)
            caras.append(q if j else q[::-1])
    p.malla(L_, pts, caras, color='#3f4a3f', suave=60)


PARTS = dict(pedestal=pedestal, fuente=fuente, letras=letras, ajedrez=ajedrez, capa=capa)
SIN_PISO = tuple(PARTS)
LIMITES = dict(pedestal=(6000, 600), fuente=(14000, 1800), letras=(9000, 1600), ajedrez=(9000, 500), capa=(4000, 400))
ALCANCE = {}
PESO = 4_000_000
