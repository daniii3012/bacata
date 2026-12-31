"""Catedral Primada: frente de piedra, torres, cúpula, naves que se recorren, casa del Cabildo y capilla del Sagrario.

El origen es el centro del frente a nivel del atrio; `x` a la derecha de quien mira desde la Plaza y `f` hacia la Plaza.
"""
from math import cos, hypot, pi, sin, sqrt

from albanil import caballete, contorno, corona, cornisa, faldon, lienzo, marco, tapia, ventana
from cantera import *
from sitio import I, K, M, S, T, V, box, disc, frame, rail, roundel, strip, sweep
import tallas
from naves import NAVES, en

NAME, PREFIX, PITCH = 'catedral', 'cat_', (70, 70)
U_ = 'estuco'
# Cotas del frente, tomadas de fotos: primera cornisa, ático y cornisa del segundo cuerpo.
W, Z1, ZA, ZB = 21.5, 14.9, 17.6, 26.9
FONDO = -61.5
ESTATUA = '#b9ab8a'
# Tramos del primer piso (x0, x1, salida), de izquierda a derecha.
MEDIO = [(3.75, 5.3, .5), (5.3, 5.75, .2), (5.75, 7.3, .5), (7.3, 11.85, 0), (11.85, 13.35, .28), (13.35, 14.05, 0), (14.05, 15.65, .28), (15.65, 18.65, 0), (18.65, 20.8, .28), (20.8, W, 0)]
TRAMOS = [(-b, -a, f) for a, b, f in reversed(MEDIO)]+[(-3.75, 3.75, .2)]+MEDIO
# Las parejas de pilastras comparten un solo resalto en la cornisa.
RESALTOS = [(-W, -20.85, 0), (-20.85, -18.6, .28), (-18.6, -15.7, 0), (-15.7, -11.8, .28), (-11.8, -7.35, 0), (-7.35, -3.7, .5), (-3.7, 3.7, .2),
            (3.7, 7.35, .5), (7.35, 11.8, 0), (11.8, 15.7, .28), (15.7, 18.6, 0), (18.6, 20.85, .28), (20.85, W, 0)]
PUERTA, LADO = (0, 0, 3.75, 6.5), (3.1, 5.6)


def escudo(p, x, z, f, k=1.):
    """Escudo del Cabildo: cartela con cruz, capelo y roleos."""
    c = '#e6d6ae'
    borde = [(-.72, .95), (-.74, .1), (-.66, -.4), (-.4, -.85), (0, -1.12), (.4, -.85), (.66, -.4), (.74, .1), (.72, .95), (.36, .86), (0, 1.02), (-.36, .86)]
    p.placa(K, (x, f, z), [(a*k*1.16, b*k*1.12) for a, b in borde], .1*k, bisel=.02, color=c)
    p.placa(K, (x, f+.1*k, z), [(a*k*.92, b*k*.9) for a, b in borde], .07*k, bisel=.015, color='#d8c597')
    for u, w, h in ((0, .15, 1.2), (0, .74, .15)):
        box(p, K, x, f+.2*k, z+(.0 if w < .2 else .18)*k, w*k, .08*k, h*k, '#f0e4c4', .015)
    if p.sencilla:
        return
    for s in S:
        for (u, v), r, d in (((.98, .82), .24, 1), ((1.0, -.1), .2, 1), ((.72, -.86), .22, 1), ((.5, 1.2), .2, -1)):
            voluta(p, x+s*u*k, f+.1*k, z+v*k, (s*d, 0), r*k, c, K, .24)
        for i in range(6):
            a = -1.1+i*.42
            leaf = (x+s*(1.0+.18*cos(a))*k, z+(.35+.95*sin(a)*.8)*k)
            p.torno(K, (leaf[0], f+.07*k, leaf[1]), [(.001, -.13*k), (.055*k, -.04*k), (.05*k, .05*k), (.001, .16*k)], 6, ladeo=s*(70-i*20), color=c)
        p.tubo(K, [(x+s*.1*k, f+.12*k, z+1.5*k), (x+s*.5*k, f+.14*k, z+1.42*k), (x+s*.95*k, f+.12*k, z+1.12*k), (x+s*1.12*k, f+.1*k, z+.55*k)], .03*k, 6, color=c)
    p.torno(K, (x, f+.1*k, z+1.42*k), [(.5*k, 0), (.52*k, .06*k), (.24*k, .1*k), (.2*k, .26*k), (.001, .33*k)], 16, color=c)


def anfiteatro(p, x, z, w, alto, f, sale, c=MOLDURA, partido=0.):
    """Dos alas de cornisa inclinada. `partido` es cuánto hueco queda en la mitad."""
    perfil = gola(0, .34, sale)
    for s in S:
        a, b = (x+s*w/2, z), (x+s*partido/2, z+alto*(1-partido/w))
        l = hypot(b[0]-a[0], b[1]-a[1])
        nx, nz = -(b[1]-a[1])/l*s*-1, abs(b[0]-a[0])/l
        nx = -s*abs(b[1]-a[1])/l*-1
        filas = [[(q[0]+(0 if e else 0), f+d, q[1]+h/nz) for d, h in perfil] for e, q in enumerate((a, b))]
        sweep(p, filas if s < 0 else filas[::-1], c, (), K)
        if not p.sencilla:
            lomo = [[(q[0], f+d, q[1]+h/nz) for d, h in ((-.06, .33), (sale+.04, .33), (sale+.04, .39), (-.06, .44))] for q in (a, b)]
            sweep(p, lomo if s < 0 else lomo[::-1], OSCURA, (), K)


def portada(p, f):
    """Marco de la puerta mayor: columnitas, entablamento, frontón partido y escudo."""
    marco(p, 0, 0, 3.75, 6.5, False, MOLDURA, K, f, .42, .13, .04)
    for s in S:
        x = s*2.92
        box(p, K, x, f+.34, .8, .84, .74, 1.6, '#e0cfa3', .03)
        corrida(p, [(x-.42, f), (x-.42, f+.71), (x+.42, f+.71), (x+.42, f)], [(-.02, 1.42), (.07, 1.45), (.09, 1.55), (.09, 1.62), (-.02, 1.62)])
        corrida(p, [(x-.42, f), (x-.42, f+.71), (x+.42, f+.71), (x+.42, f)], [(-.02, 0), (.08, 0), (.08, .22), (.03, .3), (-.02, .3)])
        y = columna(p, x, f+.38, 1.62, .27, 5.35, '#e9dcb8', basa=.32)
        corintio(p, x, f+.38, y, .235, .72, '#e3d2a4', K)
        # Dado del entablamento sobre cada columna, con su cornisa.
        box(p, K, x, f+.33, 8.06, .7, .74, .76, '#dfcc9c', .015)
        corrida(p, [(x-.35, f), (x-.35, f+.7), (x+.35, f+.7), (x+.35, f)], gola(8.42, .36, .3))
        goteron(p, [(x-.35, f), (x-.35, f+.7), (x+.35, f+.7), (x+.35, f)], 8.78, .3)
        # Ala del frontón partido, con su roleo.
        q = [(x+s*.62, 8.86), (x-s*.05, 9.18), (x-s*.72, 9.96)]
        filas = [[(a, f+d, b+h) for d, h in ((0, -.26), (.55, -.26), (.62, -.1), (.8, -.02), (.86, .1), (0, .14))] for a, b in q]
        sweep(p, filas if s < 0 else filas[::-1], MOLDURA, (), K)
        p.placa(K, (0, f, 0), [(x+s*.55, 8.86), (x-s*.7, 8.86), (x-s*.7, 9.78), (x-s*.05, 9.02)], .42, bisel=0, color='#dcc896')
        if not p.sencilla:
            voluta(p, x-s*.78, f+.42, 9.78, (-s, 0), .26, MOLDURA, K, .3)
    corrida(p, [(-2.57, f), (-2.57, f+.16), (2.57, f+.16), (2.57, f)], [(-.02, 7.5), (.03, 7.5), (.03, 7.62), (0, 7.64), (0, 8.42), (.12, 8.5), (.2, 8.62), (.2, 8.74), (-.02, 8.74)])
    box(p, K, 0, f+.2, 8.0, 2.1, .1, .62, '#efe3c3', .02)
    if not p.sencilla:
        for i in range(4):
            box(p, K, 0, f+.255, 8.2-.13*i, (1.5, 1.72, 1.6, 1.2)[i], .012, .035, '#b9a777', 0)
    escudo(p, 0, 10.75, f, .98)


def lateral(p, x):
    """Puerta de los lados con su cornisa y, encima, el nicho del santo."""
    marco(p, x, 0, 3.1, 5.6, False, MOLDURA, K, 0, .36, .1, .5)
    pl = [(x-2.0, 0), (x-2.0, .12), (x+2.0, .12), (x+2.0, 0)]
    corrida(p, pl, [(-.02, 5.98), (.02, 5.98), (.02, 6.12), (0, 6.14), (0, 6.66), (.1, 6.74), (.16, 6.82), (.34, 6.88), (.36, 7.04), (-.02, 7.04)])
    goteron(p, pl, 7.04, .36)
    nicho(p, x, 7.42, 1.5, 3.2, 0, .85)
    rosca(p, x, 7.42, 1.5, 3.2, 0, .42, .07, n=20)
    box(p, K, x, -.12, 7.3, 1.9, .5, .24, MOLDURA, .02)
    corrida(p, [(x-1.95, 0), (x-1.95, .06), (x+1.95, .06), (x+1.95, 0)], gola(11.5, .3, .2))
    # Hojas cerradas, al fondo del grueso del muro.
    for s in S:
        porton(p, x+s*.775, 0, 1.53, 5.58, -.5, filas=13, cols=5, bandas=6)


def frente(p):
    vanos = [PUERTA, (-9.5, 0, *LADO), (9.5, 0, *LADO), (-9.5, 7.42, 1.5, 3.2, True), (9.5, 7.42, 1.5, 3.2, True)]
    # Alma del muro: da los lados de los vanos y la cara de adentro.
    tapia(p, K, -12.6, 12.6, 0, Z1-.3, 1.7, vanos, '#cdb98c', -.02)
    for s in S:
        box(p, K, s*17.02, -4.42, Z1/2, 8.94, 8.04, Z1, '#cdb98c', 0)
        box(p, K, s*17.05, -4.3, (Z1+ZA)/2, 8.5, 7.9, ZA-Z1, '#cdb98c', 0)
        p.mover(s*(W+.012), 0, 0, giro=90*s)
        a, b = sorted((-s*-8.45, 0))
        if s < 0:
            silleria(p, a, b, 2.7, 12.6, 0, (), 1.1, .52, 5)
            silleria(p, a, b, 0, 2.5, .16, (), 1.3, .62, 6)
        silleria(p, a, b, Z1, ZA-.2, -.1, (), 1.2, .6, 7)
        p.mover()
        # Espalda de cada torre, por encima de las capillas.
        silleria_atras(p, s*17.02, 8.9, 7.6, ZA-.2, -8.46)
    box(p, K, 0, -.98, (Z1+ZA)/2-.2, 25.6, 1.5, ZA-Z1+.4, '#cdb98c', 0)
    silleria_atras(p, 0, 25.6, Z1, ZA-.2, -1.75)
    for i, (a, b, f) in enumerate(TRAMOS):
        dentro = [v for v in vanos if a <= v[0] <= b]
        if abs((a+b)/2) > 15.7 and b-a > 2.5:
            c = (a+b)/2+(.18 if a > 0 else -.18)
            dentro += [(c, 5.8, .84, 3.), (c, 0, 1.04, 2.2)]
        pil = f in (.28, .5)
        if pil:
            pilastra(p, a, b, 2.75, 12.6, f-.3, f, i, .95, .44)
            continue
        silleria(p, a, b, 2.5, 13.2, f, dentro, 1.05, .5, i)
        for x, z, w, h in dentro[len([v for v in vanos if a <= v[0] <= b]):]:
            marco(p, x, z, w, h, False, MOLDURA, K, f, .14, .05, .3)
            if z:
                lienzo(p, V, x, z, w, h, False, f-.28, '#ffffff')
                for j in range(1, 6):
                    box(p, I, x, f-.2, z+h*j/6, w, .03, .035, '#2b2622', 0)
                box(p, I, x, f-.2, z+h/2, .035, .03, h, '#2b2622', 0)
            else:
                porton(p, x, 0, w, h, f-.22, filas=6, cols=4, bandas=3)
    # Zócalo de bloques grandes; se abre en las puertas.
    for a, b, f in RESALTOS:
        libres = [(a, b)]
        for x, w in ((0, 4.6), (-9.5, 3.82), (9.5, 3.82), (17.33, 1.32), (-17.33, 1.32)):
            libres = [q for u, v in libres for q in ((u, min(v, x-w/2)), (max(u, x+w/2), v)) if q[1]-q[0] > .05]
        for u, v in libres:
            g = f+.16
            box(p, K, (u+v)/2, g/2-.02, 1.24, v-u-.02, g, 2.46, '#c7b486', 0)
            silleria(p, u, v, 0, 2.46, g, (), 1.35, .62, 3)
            corrida(p, [(u, -.02), (u, g), (v, g), (v, -.02)] if v-u < b-a-.01 or f else [(u, g), (v, g)], basamento(2.44, .34, .12))
    # Entablamento: dos fajas, friso con pares de ménsulas y cornisa que se quiebra en cada resalto.
    q = escalones(RESALTOS, -8.4, -.02)
    corrida(p, q, [(-.06, 12.55), (.04, 12.55), (.04, 12.78), (.08, 12.8), (.08, 13.04), (.15, 13.08), (.15, 13.18), (-.06, 13.18)])
    for a, b, f in RESALTOS:
        silleria(p, a, b, 13.18, 14.2, f+.02, (), 1.2, .5, 11)
    corrida(p, q, gola(14.12, .78, .86))
    goteron(p, q, 14.9, .86)
    n = 21
    for i in range(n):
        x = (i-(n-1)/2)*2.02
        for s in S:
            u = x+s*.33
            f = next((f for a, b, f in RESALTOS if a <= u <= b), 0)
            p.moldura(K, (u, f, 0), [(0, 13.24), (.09, 13.24), (.13, 13.36), (.13, 13.86), (.26, 14.0), (.3, 14.14), (0, 14.14)], .36, bisel=.01, color='#e9dbb6')
    # Ático corrido con la cartela al centro.
    q = escalones([(a, b, f*.6) for a, b, f in RESALTOS], -8.4, -.1)
    for a, b, f in RESALTOS:
        silleria(p, a, b, Z1, ZA-.3, f*.6-.04, (), 1.3, .62, 13)
    corrida(p, q, [(-.1, Z1), (.1, Z1), (.1, Z1+.42), (0, Z1+.52), (-.1, Z1+.52)], '#b7a67c')
    corrida(p, q, gola(ZA-.34, .34, .3))
    goteron(p, q, ZA, .3)
    p.torno(K, (0, .1, 16.25), [(1.0, 0), (1.0, .06), (.86, .09), (.82, .05), (.001, .05)], 28, cabeceo=90, color=MOLDURA)
    if not p.sencilla:
        for s in S:
            voluta(p, s*1.12, .16, 16.25, (s, 0), .34, MOLDURA, K, .24)
            box(p, K, s*1.75, .14, 16.2, .42, .12, 1.7, MOLDURA, .02)
    portada(p, .2)
    for x in (-9.5, 9.5):
        lateral(p, x)
    # Puerta mayor abierta de par en par, con las hojas contra los lados del muro.
    if p.sencilla:
        box(p, 'liso', 0, -1.6, 3.25, 3.75, .05, 6.5, '#2a2119', 0)
    for s in S:
        p.mover(s*1.86, -1.66, 0, giro=-s*90)
        porton(p, s*-.93, 0, 1.84, 6.44, .0, filas=15, cols=6, bandas=7)
        p.mover()


def silleria_atras(p, x, w, z0, z1, f):
    """La misma cara de sillares, vista desde el fondo."""
    p.mover(x, f, 0, giro=180)
    silleria(p, -w/2, w/2, z0, z1, 0, (), 1.6, .8, 17)
    p.mover()


def ala(p, s):
    """Voluta cóncava que baja del segundo cuerpo hasta el pedestal del santo."""
    cx, cz, r = 11.75, 21.6, 3.95
    n = 6 if p.sencilla else 18
    arco = [(s*(cx-r*cos(pi/2*i/n)), cz-r*sin(pi/2*i/n)) for i in range(n+1)]
    cont = [(s*7.4, ZA), (s*7.4, cz+.02)]+arco+[(s*cx, ZA)]
    p.placa(K, (0, -1., 0), cont, 1.1, bisel=0, color='#dcc896')
    if not p.sencilla:
        # Despiece: bloques recortados por la curva.
        pts, caras, tono = [], [], []
        z = ZA
        k = 0
        while z < 21.4:
            borde = cx-sqrt(max(0, r*r-(cz-z-.5)**2)) if cz-z-.5 < r else cx
            a = 7.55
            while a < borde-.25:
                b = min(borde, a+(.9 if (k+int(a)) % 2 else 1.25))
                o = len(pts)
                pts += [(s*a, .115, z+.012), (s*(b-.02), .115, z+.012), (s*(b-.02), .115, z+.49), (s*a, .115, z+.49)]
                caras.append((o, o+1, o+2, o+3))
                tono.append(hexa_(PIEDRAS[(k*3+int(a*2)) % 6]))
                a = b
            z += .5
            k += 1
        p.malla(K, pts, caras, color=tono, suave=8)
        from cantera import _frente
        _frente(p)
    perfil = [(-.02, -1.05), (-.02, .16), (.1, .3), (.2, .36), (.32, .4), (.32, -1.05)]
    filas = [[(s*(cx-(r-h)*cos(pi/2*i/n)), d, cz-(r-h)*sin(pi/2*i/n)) for h, d in perfil] for i in range(n+1)]
    sweep(p, filas if s > 0 else filas[::-1], MOLDURA, (), K, 40)
    # Pedestal con disco.
    x = s*12.55
    silleria(p, x-.75, x+.75, ZA, 19.75, .3, (), .8, .5, 21)
    box(p, K, x, -.3, (ZA+19.75)/2, 1.48, 1.18, 19.75-ZA, '#d8c594', .02)
    p.torno(K, (x, .3, 18.75), [(.62, 0), (.62, .1), (.5, .13), (.46, .07), (.001, .08)], 24, cabeceo=90, color=MOLDURA)
    pl = [(x-.75, -.9), (x-.75, .3), (x+.75, .3), (x+.75, -.9)]
    corrida(p, pl, gola(19.6, .34, .2))
    goteron(p, pl, 19.94, .2)


def hexa_(c):
    return tuple(int(c[i:i+2], 16)/255 for i in (1, 3, 5))


def segundo(p):
    f = .1
    a = 7.5
    tapia(p, K, -a+.03, a-.03, ZA, ZB-.3, 1.86, [(0, 18.55, 2.15, 3.75, True)], '#d3c092', f-.02, 20)
    silleria_atras(p, 0, 2*a, ZA, ZB-.6, -1.8)
    for s in S:
        p.mover(s*a, 0, 0, giro=90*s)
        x0, x1 = sorted((s*1.8, -s*f))
        silleria(p, x0, x1, ZA, ZB-.9, 0, (), 1.2, .5, 23)
        p.mover()
    silleria(p, -a, a, 18.1, 25.05, f, [(0, 18.55, 2.15, 3.75, True)], 1.05, .5, 25)
    # Zócalo del cuerpo.
    pares = [(-a, -6.9, f), (-6.9, -3.95, f+.3), (-3.95, 3.95, f), (3.95, 6.9, f+.3), (6.9, a, f)]
    q = escalones(pares, -1.8, -1.8)
    corrida(p, q, [(-.06, ZA), (.16, ZA), (.16, ZA+.36), (.1, ZA+.44), (.05, ZA+.6), (-.06, ZA+.6)])
    for i, (x, z) in enumerate(((-6.25, 0), (-4.6, 0), (4.6, 0), (6.25, 0))):
        w = 1.04
        box(p, K, x, f+.13, 21.2, w-.03, .32, 6.3, '#d8c497', 0)
        silleria(p, x-w/2, x+w/2, 18.55, 24.3, f+.3, (), 1.2, .55, 30+i)
        pl = [(x-w/2, f-.02), (x-w/2, f+.3), (x+w/2, f+.3), (x+w/2, f-.02)]
        corrida(p, pl, [(-.02, 18.15), (.1, 18.15), (.1, 18.3), (.05, 18.36), (.08, 18.44), (.02, 18.55), (-.02, 18.55)])
        jonico(p, x, 24.3, w, .32, .72, f=f)
    # Entablamento, cornisa y frontón.
    corrida(p, q, [(-.06, 25.02), (.05, 25.02), (.05, 25.2), (.09, 25.22), (.09, 25.42), (.15, 25.46), (.15, 25.54), (-.06, 25.54)])
    for x0, x1, g in pares:
        silleria(p, x0, x1, 25.54, 26.2, g+.02, (), 1.3, .66, 33)
    corrida(p, q, gola(26.16, .74, .78))
    anc, sube = 2*a+1.56, 2.95
    p.placa(K, (0, f-1.6, ZB-.05), [(-a-.72, 0), (a+.72, 0), (0, sube+.04)], 1.62, bisel=0, color='#dcc896')
    if not p.sencilla:
        for s in S:
            frame_tri(p, s, ZB, f+.02)
    p.torno(K, (0, f+.02, ZB+1.2), [(.78, 0), (.78, .12), (.62, .15), (.58, .06), (.001, .06)], 26, cabeceo=90, color=MOLDURA)
    box(p, K, 0, f+.1, ZB+1.2, .1, .06, .8, MOLDURA, 0)
    box(p, K, 0, f+.1, ZB+1.2, .8, .06, .1, MOLDURA, 0)
    anfiteatro(p, 0, ZB-.02, anc, sube, f, .78)
    # Aguas del frontón hacia atrás.
    for s in S:
        p.malla(K, [(s*(anc/2), f, ZB+.3), (0, f, ZB+sube+.34), (0, -1.9, ZB+sube+.34), (s*anc/2, -1.9, ZB+.3)], [(0, 1, 2, 3)], color=OSCURA, suave=10)
        if p.partes[-1][0].polygons[0].normal.z < 0:
            p.partes[-1][0].flip_normals()
        ala(p, s)
        # Dados con pináculos sobre las aguas.
        x = s*5.3
        silleria(p, x-1.3, x+1.3, ZB+.6, 29.1, f-.1, (), .9, .5, 36)
        box(p, K, x, f-.72, 28.25, 2.58, 1.2, 1.7, '#d5c293', .02)
        pl = [(x-1.3, f-1.3), (x-1.3, f-.1), (x+1.3, f-.1), (x+1.3, f-1.3)]
        corrida(p, pl, gola(28.95, .22, .16))
        goteron(p, pl, 29.17, .16)
        for d in S:
            pinaculo(p, x+d*.85, f-.7, 29.22, 2.0)
    # Nicho de la patrona, con su propio templete.
    nicho(p, 0, 18.55, 2.15, 3.75, f, .95, concha=True)
    rosca(p, 0, 18.55, 2.15, 3.75, f, .2, .07, n=22, clave=False)
    box(p, K, 0, f-.3, 18.5, 2.3, .7, .16, MOLDURA, .02)
    box(p, K, 0, f-.35, 18.86, .86, .6, .62, '#e4d4aa', .03)
    for s in S:
        x = s*1.72
        box(p, K, x, f+.1, 20.4, .56, .22, 3.7, '#ddca9b', .012)
        box(p, K, x, f+.12, 20.4, .34, .24, 3.2, '#e9dab3', .012)
        jonico(p, x, 22.25, .56, .22, .42, f=f)
        if not p.sencilla:
            voluta(p, x+s*.52, f+.12, 18.95, (s, 0), .32, MOLDURA, K, .28)
            voluta(p, x+s*.46, f+.1, 22.0, (s, 0), .2, MOLDURA, K, .28)
    pl = [(-2.1, f), (-2.1, f+.24), (2.1, f+.24), (2.1, f)]
    corrida(p, pl, [(-.02, 22.66), (.04, 22.66), (.04, 22.86), (.0, 22.9), (.0, 23.1), (.12, 23.16), (.3, 23.22), (.32, 23.36), (-.02, 23.36)])
    n = 6 if p.sencilla else 20
    R, h = 3.6, 1.15
    arco = [(R*sin(-.72+1.44*i/n), 23.36+R*cos(-.72+1.44*i/n)-R*cos(.72)) for i in range(n+1)]
    p.placa(K, (0, f, 0), arco+[(arco[-1][0], 23.34), (arco[0][0], 23.34)], .22, bisel=0, color='#dcc998')
    sweep(p, [[(x*(1+h/R), f+d, 23.36+(z-23.36)+h) for d, h in ((-.02, 0), (.3, .02), (.36, .12), (.52, .18), (.56, .3), (-.02, .34))] for x, z in arco], MOLDURA, (), K, 40)
    sweep(p, [[(x*(1+h/R), f+d, z+h) for d, h in ((-.02, .33), (.6, .33), (.6, .39), (-.02, .44))] for x, z in arco], OSCURA, (), K, 40)
    # Pedestal del grupo de la cruz.
    silleria(p, -.95, .95, 29.4, 31.3, f+.1, (), .9, .5, 38)
    box(p, K, 0, f-.72, 30.2, 1.88, 1.62, 2.2, '#d5c293', .02)
    pl = [(-.95, f-1.5), (-.95, f+.1), (.95, f+.1), (.95, f-1.5)]
    corrida(p, pl, gola(31.1, .3, .22))
    goteron(p, pl, 31.4, .22)


def frame_tri(p, s, z, f):
    """Recuadro triangular a cada lado del óculo del frontón."""
    a, b, c = (s*1.35, z+.72), (s*4.6, z+.72), (s*1.35, z+1.95)
    for u, v in ((a, b), (b, c), (c, a)):
        strip(p, K, u[0], u[1], v[0], v[1], f+.04, .13, .08, MOLDURA)


PLANO_T = [(-2.35, 3.05), (2.35, 3.05), (2.35, 2.6), (2.6, 2.6), (2.6, 2.35), (3.05, 2.35), (3.05, -2.35), (2.6, -2.35), (2.6, -2.6), (2.35, -2.6), (2.35, -3.05), (-2.35, -3.05), (-2.35, -2.6), (-2.6, -2.6), (-2.6, -2.35), (-3.05, -2.35), (-3.05, 2.35), (-2.6, 2.35), (-2.6, 2.6), (-2.35, 2.6)]


def torre(p):
    """De la cornisa del ático para arriba. El origen es el eje de la torre a nivel del atrio."""
    h0, a = ZA, 3.5
    cuad = lambda q: [(-q, q), (q, q), (q, -q), (-q, -q)]
    # Primer cuerpo: arcos a los cuatro lados y pilastras jónicas en las esquinas.
    for i in range(4):
        p.mover(0, 0, 0, giro=90*i)
        vano = [(0, 19.25, 2.26, 4.2, True)]
        tapia(p, K, -a+.01, a-.01, h0, 25.4, .75, vano, '#cfbb8d', a-.02, 12)
        silleria(p, -a, a, h0+.5, 25.3, a, vano, 1.05, .5, 40+i)
        rosca(p, 0, 19.25, 2.26, 4.2, a, .36, .1, n=20)
        box(p, K, 0, a-.2, 19.17, 2.9, .85, .16, MOLDURA, .02)
        silleria(p, -1.2, 1.2, 18.35, 19.0, a+.05, (), .8, .6, 44)
        for s in S:
            x = s*(a-.62)
            box(p, K, x, a+.08, 21.5, 1.0, .24, 5.4, '#d8c497', 0)
            silleria(p, x-.52, x+.52, 18.7, 24.1, a+.22, (), 1.1, .52, 46+i)
            pl = [(x-.52, a-.02), (x-.52, a+.22), (x+.52, a+.22), (x+.52, a-.02)]
            corrida(p, pl, [(-.02, 18.3), (.1, 18.3), (.1, 18.45), (.04, 18.5), (.07, 18.58), (.01, 18.7), (-.02, 18.7)])
            jonico(p, x, 24.1, 1.04, .24, .66, f=a)
        if not p.sencilla:
            # Baranda de hierro y, adentro, la escalera del campanero.
            for k in range(9):
                box(p, I, -1.0+.25*k, a-.45, 19.75, .025, .025, .95, '#2b2622', 0)
            box(p, I, 0, a-.45, 20.2, 2.26, .05, .04, '#2b2622', 0)
        p.mover()
    corrida(p, cuad(a), [(-.05, h0), (.16, h0), (.16, h0+.4), (.08, h0+.52), (0, h0+.56), (-.05, h0+.56)], cerrada=True)
    corrida(p, cuad(a+.2), [(-.25, 24.78), (.04, 24.78), (.04, 24.98), (.08, 25.0), (.08, 25.24), (.14, 25.28), (.14, 25.36), (-.03, 25.4), (-.03, 25.98), (-.25, 25.98)], cerrada=True)
    for i in range(4):
        p.mover(0, 0, 0, giro=90*i)
        silleria(p, -a-.2, a+.2, 25.38, 25.97, a+.2, (), 1.2, .6, 80+i)
        p.mover()
    corrida(p, cuad(a+.2), gola(25.95, .92, .98, -.3), cerrada=True)
    goteron(p, cuad(a+.2), ZB-.03, .98, -1.2, cerrada=True)
    box(p, K, 0, 0, ZB-.1, 2*a, 2*a, .22, OSCURA, 0)
    box(p, K, 0, 0, h0+.06, 2*a-1.4, 2*a-1.4, .12, '#a99a76', 0)
    # Dado del reloj.
    b = 2.86
    for i in range(4):
        p.mover(0, 0, 0, giro=90*i)
        silleria(p, -b, b, ZB+.3, 28.75, b, (), 1.05, .5, 50+i)
        box(p, K, 0, b-.4, 27.9, 2*b-.02, .78, 2., '#cdb98c', 0)
        n = 8 if p.sencilla else 26
        # Guardapolvo del disco, levantado sobre la cornisa.
        filas = [[(r*cos(g), b+d, 28.5+r*sin(g)) for r, d in ((1.02, -.4), (1.02, .16), (1.16, .24), (1.26, .24), (1.3, .08), (1.3, -.4))] for g in (pi+.35-(pi+.7)*k/n for k in range(n+1))]
        sweep(p, filas, MOLDURA, (), K, 40)
        p.torno(K, (0, b, 28.5), [(1.03, 0), (1.03, .07), (.001, .07)], 28, cabeceo=90, color='#e8dab4')
        for s in S:
            box(p, K, s*2.05, b+.12, 28.0, 1.0, .3, 1.9, '#d9c698', .015)
            silleria(p, s*2.05-.5, s*2.05+.5, ZB+.1, 28.75, b+.28, (), .8, .5, 54+i)
        p.mover()
    corrida(p, cuad(b), basamento(ZB+.02, .4, .3), cerrada=True)
    corrida(p, cuad(b+.2), gola(28.7, .24, .16, -.5), cerrada=True)
    goteron(p, cuad(b+.2), 28.94, .16, -.7, cerrada=True)
    for i in range(4):
        for s in S:
            c, d = (2.72*S[i % 2], 2.72*S[i//2])
            pinaculo(p, c-(0 if s > 0 else .72*S[i % 2]), d-(0 if s < 0 else .72*S[i//2]), 28.95, 1.95, lado=.5)
    # Cuerpo de campanas.
    e = 2.3
    for i in range(4):
        p.mover(0, 0, 0, giro=90*i)
        vano = [(0, 29.95, 1.5, 2.95, True)]
        tapia(p, K, -e+.01, e-.01, 28.9, 33.9, .55, vano, '#cfbb8d', e-.02, 12)
        silleria(p, -e, e, 28.9, 33.6, e, vano, .9, .46, 60+i)
        rosca(p, 0, 29.95, 1.5, 2.95, e, .26, .08, n=16)
        for s in S:
            x = s*1.62
            box(p, K, x, e+.36, 29.2, .82, .78, .5, '#d9c698', .02)
            y = columna(p, x, e+.38, 29.45, .29, 3.75, '#e2cf9f', n=20)
            corintio(p, x, e+.38, y, .255, .66, '#e6d5a8', K, fino=False)
        p.mover()
    corrida(p, PLANO_T, [(-.6, 33.82), (.03, 33.82), (.03, 34.0), (.07, 34.02), (.07, 34.2), (.12, 34.24), (.12, 34.3), (0, 34.34), (0, 34.62), (-.6, 34.62)], cerrada=True)
    corrida(p, PLANO_T, gola(34.6, .62, .62, -.6), cerrada=True)
    goteron(p, PLANO_T, 35.22, .62, -1.6, cerrada=True)
    box(p, K, 0, 0, 34.9, 4.4, 4.4, .7, '#cdb98c', 0)
    # Remate: dado con cartelas y bolas, cúpula con óculos, linterna y aguja.
    g = 2.15
    for i in range(4):
        p.mover(0, 0, 0, giro=90*i)
        silleria(p, -g, g, 35.3, 36.25, g, (), .9, .48, 70+i)
        p.torno(K, (0, g+.01, 35.8), [(.46, 0), (.46, .07), (.36, .09), (.33, .03), (.001, .03)], 20, cabeceo=90, color=MOLDURA)
        for s in S:
            box(p, K, s*1.25, g+.05, 35.8, .7, .1, .62, MOLDURA, .015)
        p.mover()
    box(p, K, 0, 0, 35.8, 2*g-.02, 2*g-.02, 1., '#cdb98c', 0)
    corrida(p, cuad(g), gola(36.2, .24, .24), cerrada=True)
    goteron(p, cuad(g), 36.44, .24, -.8, cerrada=True)
    for u in S:
        for v in S:
            box(p, K, u*2.2, v*2.2, 36.0, .62, .62, 1.3, '#d9c698', .02)
            box(p, K, u*2.2, v*2.2, 36.7, .74, .74, .12, OSCURA, .015)
            p.torno(K, (u*2.2, v*2.2, 36.75), [(.1, 0), (.1, .08), (.24, .2), (.28, .36), (.2, .54), (.001, .64)], 14, color='#a89a78')
    p.torno(K, (0, 0, 36.4), [(2.02, 0), (2.02, .5), (2.1, .54), (2.1, .66), (1.98, .7)], 32, color='#d6c394')
    curva = [(1.98*cos(q), 37.08+2.62*sin(q)) for q in (pi/2*k/12*.86 for k in range(13))]
    p.torno(K, (0, 0, 0), curva, 32, color='#c3b28a', suave=50)
    if not p.sencilla:
        for i in range(8):
            q = pi*i/4+pi/8
            p.tubo(K, [((r+.03)*cos(q), (r+.03)*sin(q), z) for r, z in curva], .07, 6, color='#d9c99f')
        for i in range(4):
            q = pi*i/2
            p.torno(K, (1.74*sin(q), 1.74*cos(q), 38.35), [(.36, -.1), (.36, .2), (.26, .24), (.24, .1), (.001, .1)], 18, cabeceo=62, giro=180-90*i if i % 2 else 90*i+180*(i == 2)*0, color=MOLDURA)
    rl = curva[-1][0]
    z = curva[-1][1]
    p.torno(K, (0, 0, z-.05), [(rl+.42, 0), (rl+.46, .14), (rl+.36, .2), (rl+.36, .34)], 22, color=MOLDURA)
    for i in range(8):
        q = pi*i/4
        p.torno(K, (.56*cos(q), .56*sin(q), z+.28), [(.14, 0), (.14, .1), (.1, .16), (.085, 1.45), (.13, 1.5), (.13, 1.6)], 9, color='#e2d0a2')
    p.torno(K, (0, 0, z+.28), [(.3, 0), (.3, 1.6)], 12, color='#b7a67d')
    p.torno(K, (0, 0, z+1.86), [(.74, 0), (.8, .08), (.8, .18), (.9, .24), (.92, .32), (.72, .38), (.6, .66), (.34, .92), (.16, 1.02), (.15, 1.2), (.2, 1.26), (.05, 3.1)], 20, color='#c9b88f')
    y = z+4.9
    p.torno(I, (0, 0, y), [(.03, 0), (.16, .1), (.17, .22), (.05, .34)], 12, color='#8d7a4a')
    box(p, I, 0, 0, y+.85, .07, .07, 1.2, '#2b2622', 0)
    box(p, I, 0, 0, y+1.05, .7, .07, .07, '#2b2622', 0)


def reloj(p):
    """Esfera del reloj; va sobre el disco de la torre izquierda."""
    p.torno('liso', (0, 0, 0), [(.92, 0), (.92, .03), (.001, .03)], 36, cabeceo=90, color='#f4f0e4')
    p.torno(I, (0, .02, 0), [(.9, 0), (.95, 0), (.95, .04), (.9, .04), (.9, 0)], 36, cabeceo=90, tapas=False, color='#3a332b')
    for i in range(12):
        a = pi*i/6
        for d in ((-.035, .035) if i % 3 else (-.06, 0, .06)):
            box(p, 'liso', .74*sin(a)+d*cos(a), .038, .74*cos(a)-d*sin(a), .026, .012, .17, '#231d18', 0, ladeo=i*30)
    for g, l, w in ((-52, .42, .05), (118, .64, .036)):
        a = pi*g/180
        box(p, 'liso', l*.42*sin(a), .06, l*.42*cos(a), w, .016, l, '#231d18', 0, ladeo=g)
    p.torno(I, (0, .05, 0), [(.05, 0), (.05, .03), (.001, .04)], 10, cabeceo=90, color='#231d18')


def campana(p):
    """Campana con su yugo. El origen es el eje de donde cuelga."""
    c = '#7f8f7c'
    p.torno(I, (0, 0, -1.22), [(.52, 0), (.54, .03), (.5, .1), (.42, .26), (.35, .5), (.31, .78), (.27, .94), (.16, 1.03), (.001, 1.05)], 24, color=c)
    p.torno(I, (0, 0, -1.22), [(.35, .52), (.37, .54), (.35, .57)], 24, tapas=False, color=c)
    box(p, M, 0, 0, .02, 1.5, .24, .26, '#5d3f28', .03)
    rail(p, I, (0, 0, -.5), (0, 0, -1.2), .05, '#3a3530')
    p.torno(I, (0, 0, -1.3), [(.001, 0), (.09, .06), (.06, .14), (.001, .18)], 10, color='#3a3530')
    if not p.sencilla:
        for s in S:
            box(p, I, s*.2, 0, -.1, .05, .3, .3, '#3a3530', .01)



# ------------------------------------------------------------------ santos
def _apostol(b, s=1, libro=True):
    from tallas import banda, cabeza, mano, tramo, tunica
    tunica(b, [(0, 0, 1.5, .13, .1), (0, 0, 1.4, .23, .15), (0, .01, 1.08, .2, .16), (s*.02, .01, .7, .24, .2), (s*.03, .02, .3, .27, .23), (s*.03, .02, .03, .31, .27)], 11, .026, fase=s)
    cabeza(b, (0, .03, 1.68), .11, (s*.25, .97), True)
    tramo(b, (0, 0, 1.46), (0, .02, 1.58), .06, .056)
    for q in (-1, 1):
        tramo(b, (q*.2, 0, 1.38), (q*.31, .07, 1.12), .082, .07)
    tramo(b, (s*.31, .07, 1.12), (s*.2, .25, 1.24), .06, .045)
    mano(b, (s*.19, .26, 1.25), (-s*.4, .3, .8), (1, 0, 0), 1.1)
    tramo(b, (-s*.31, .07, 1.12), (-s*.12, .22, 1.08), .06, .045)
    if libro:
        for i in range(5):
            tramo(b, (-s*.2+.03*i, .23, 1.0), (-s*.2+.03*i, .24, 1.3), .022, .022, 6)
    else:
        tramo(b, (s*.17, .3, .02), (s*.17, .3, 2.05), .022, .022, 8)
    # Manto terciado.
    banda(b, [(-s*.2, .1, 1.42), (-s*.05, .19, 1.2), (s*.14, .2, .96), (s*.27, .1, .8)], .12, .03)
    for i in range(4):
        tramo(b, (s*(.1+.05*i), .2-.02*i, .9), (s*(.02+.07*i), .27-.03*i, .16), .042, .05)
    tunica(b, [(0, -.1, 1.45, .2, .07), (0, -.13, 1.0, .25, .09), (0, -.17, .1, .32, .12)], 8, .026, fase=2)


def _patrona(b):
    from tallas import banda, cabeza, mano, melena, tramo, tunica
    tunica(b, [(0, 0, 1.5, .11, .09), (0, 0, 1.38, .2, .13), (0, .01, 1.12, .16, .13), (0, .02, .75, .22, .2), (.02, .03, .3, .27, .25), (.02, .03, .03, .32, .3)], 10, .028)
    cabeza(b, (.0, .04, 1.67), .1)
    melena(b, (.0, .04, 1.67), .1)
    tramo(b, (0, 0, 1.46), (0, .03, 1.58), .052, .048)
    for q in (-1, 1):
        tramo(b, (q*.17, 0, 1.36), (q*.25, .08, 1.12), .072, .062)
        tramo(b, (q*.25, .08, 1.12), (q*.03, .24, 1.26), .055, .038)
        mano(b, (q*.02, .245, 1.27), (-q*.1, .05, 1), (0, 1, 0), 1.)
        banda(b, [(q*.19, .06, 1.38), (q*.27, .1, 1.0), (q*.3, .1, .5), (q*.33, .06, .12)], .1, .034)
    tunica(b, [(0, -.08, 1.62, .13, .06), (0, -.11, 1.3, .24, .08), (0, -.16, .7, .3, .11), (0, -.22, .04, .4, .15)], 9, .03)
    for i in range(12):
        a, c = 2*pi*i/12, 2*pi*(i+1)/12
        tramo(b, (.09*cos(a), .04+.09*sin(a), 1.79), (.09*cos(c), .04+.09*sin(c), 1.79), .018, .018, 6)
        if i % 2 == 0:
            tramo(b, (.09*cos(a), .04+.09*sin(a), 1.79), (.12*cos(a), .04+.12*sin(a), 1.9), .018, .008, 6)


def santo(s, libro, c=ESTATUA, k=1.28):
    def hacer(p):
        """Santo de piedra sobre su peana."""
        p.torno(K, (0, 0, 0), [(.5, 0), (.52, .05), (.44, .12), (.42, .24), (.47, .3), (.47, .34)], 8, giro=22.5, color=c)
        p.mover(0, 0, .33, escala=k)
        tallas.talla(p, f'apostol{s}{libro}', [lambda b: _apostol(b, s, libro)], c, K, grano=.016, caras=3400, lejos=240, suave=2)
        p.mover()
    return hacer


def patrona(p):
    p.torno(K, (0, 0, 0), [(.42, 0), (.44, .05), (.36, .12), (.36, .2), (.4, .25)], 8, giro=22.5, color=ESTATUA)
    p.torno(K, (0, 0, .24), [(.3, 0), (.36, .1), (.33, .24), (.2, .3)], 14, color=ESTATUA)
    p.mover(0, 0, .5, escala=1.22)
    tallas.talla(p, 'patrona', [_patrona], '#c4b694', K, grano=.015, caras=3600, lejos=240, suave=2)
    p.mover()


def grupo(p):
    """La cruz del remate con dos santos al pie."""
    c = ESTATUA
    box(p, K, 0, 0, .1, 1.5, 1.0, .2, c, .03)
    box(p, K, 0, -.1, 1.9, .2, .16, 3.4, c, .02)
    box(p, K, 0, -.1, 2.75, 1.25, .16, .2, c, .02)
    for s in S:
        p.mover(s*.42, .12, .2, giro=s*16, escala=1.12)
        tallas.talla(p, f'apostol{s}True', [lambda b, s=s: _apostol(b, s, True)], c, K, grano=.016, caras=3400, lejos=240, suave=2)
        p.mover()


# ------------------------------------------------------------------ cuerpo de atrás
CX, H0, H1 = 12.9, 14.9, 18.2   # medio ancho del cuerpo alto, alero y cumbrera
EJES = [-2.3-6.2*i for i in range(5)]
CRUCERO = -32.3
PINTURA = '#e6d3a4'


def cuerpo(p):
    """Costados, tejados, ábside y cúpula: lo que se ve desde las calles y desde el aire."""
    f0, f1 = -8.4, FONDO
    for s in S:
        # Muro de las capillas y su media agua.
        p.mover(s*W, 0, 0, giro=90*s)
        en = lambda f: -s*f
        a, b = sorted((en(f0), en(f1)))
        vanos = [(en(f), 3.4, 1.1, 2.6, True) for f in [e-3.1 for e in EJES[1:]]+[-40.6, -46.8, -54, -58.4]]
        tapia(p, U_, a, b, -4.5, 7.9, .45, (), PINTURA)
        box(p, K, (a+b)/2, .05, -1.7, b-a, .24, 5.6, '#cbb78a', .02)
        cornisa(p, a, b, 7.6, .42, .4, '#d9c9a0', K)
        for v in vanos:
            ventana(p, *v[:4], True, .05, .05, 2, 3, c='#5a4632', cm='#d9c9a0', vidrio='#c9d2d6')
        for q in [e for e in EJES[1:]]+[-37.5, -43.7, -49.9, -56.2]:
            box(p, K, en(q), .06, 3.6, .8, .3, 7.8, '#d6c497', .02)
        p.mover()
        x0, x1 = s*(W+.5), s*CX
        q0, q1 = (x0, f0, 7.95), (x0, f1-.2, 7.95)
        a, b = ((x1, f1-.2, 9.75), (x1, f0, 9.75))
        faldon(p, *((q0, q1, a, b) if s < 0 else (q1, q0, b, a)), semilla=3+s, paso=.42, r=.13, canto=.13)
        # Cuerpo alto con sus claraboyas.
        p.mover(s*CX, 0, 0, giro=90*s)
        a, b = sorted((en(-1.8), en(f1)))
        altos = [(en(e-3.1), 10.1, 1.7, 1.9) for e in EJES[:4]]+[(en(-40.6), 10.1, 1.7, 1.9), (en(-46.8), 10.1, 1.7, 1.9), (en(CRUCERO), 10.6, 2.4, 2.8, True), (en(-54), 10.6, 1.5, 2.), (en(-58.6), 10.6, 1.5, 2.)]
        tapia(p, U_, a, b, 7.4, H0, .5, (), PINTURA)
        cornisa(p, a, b, H0-.5, .5, .5, '#d9c9a0', K)
        for v in altos:
            ventana(p, *v[:4], len(v) > 4, .05, .05, 3, 3, c='#5a4632', cm='#d9c9a0', vidrio='#c9d2d6')
        p.mover()
        # El tejado se abre alrededor de la cúpula: por dentro el tambor queda libre.
        x0, u = s*(CX+.62), 5.0
        cota = lambda x: H1-(H1-H0+.02)*abs(x)/(CX+.62)
        for g, h, tope, fin in ((-1.8, CRUCERO+u, 0, None), (CRUCERO+u, CRUCERO-u, u, None), (CRUCERO-u, f1-.6, 0, f1+6.2)):
            q0, q1 = (x0, g, H0-.02), (x0, h, H0-.02)
            a, b = (s*tope, fin or h, cota(tope)), (s*tope, g, cota(tope))
            faldon(p, *((q0, q1, a, b) if s < 0 else (q1, q0, b, a)), semilla=8+s, paso=.42, r=.13, canto=.13)
    # Culata del fondo, a tres aguas.
    p.mover(0, f1, 0, giro=180)
    atras = [(x, z, 1.5, 2.2, True) for x in (-8, 0, 8) for z in (2.6, 9.6)]
    tapia(p, U_, -CX, CX, -4.5, H0, .5, (), PINTURA)
    for s in S:
        tapia(p, U_, *sorted((s*CX, s*W)), -4.5, 9.7, .45, (), PINTURA)
        ventana(p, s*17.2, 3.2, 1.3, 2.2, True, .05, .05, 2, 3, c='#5a4632', cm='#d9c9a0', vidrio='#c9d2d6')
        box(p, K, s*(CX-.4), .08, 5.2, .9, .3, 19.4, '#d6c497', .02)
    for v in atras:
        ventana(p, *v[:4], True, .05, .05, 2, 3, c='#5a4632', cm='#d9c9a0', vidrio='#c9d2d6')
    cornisa(p, -CX, CX, H0-.5, .5, .5, '#d9c9a0', K, inglete=(1, 1))
    p.mover()
    faldon(p, (CX+.62, f1-.6, H0-.02), (-CX-.62, f1-.6, H0-.02), (0, f1+6.2, H1), (0, f1+6.2, H1), semilla=5, paso=.42, r=.13, canto=.13)
    caballete(p, (0, -1.8, H1+.05), (0, CRUCERO+5.6, H1+.05))
    caballete(p, (0, CRUCERO-5.6, H1+.05), (0, f1+6.2, H1+.05))
    for s in S:
        caballete(p, (0, f1+6.2, H1+.05), (s*(CX+.5), f1-.5, H0+.05))
    cupula(p, CRUCERO)


def cupula(p, f):
    """Tambor de ocho ventanas y media naranja con linterna."""
    n = 16
    c = '#e0cfa2'
    R = 5.5
    p.torno(K, (0, f, 0), [(R+.35, 14.6), (R+.35, 17.9), (R+.5, 18.0), (R+.5, 18.2), (R+.1, 18.35), (R, 18.4), (R, 21.0)], 32, tapas=False, color=c, suave=30)
    for i in range(8):
        g = 45*i
        a = pi*i/4
        p.mover(R*sin(a), f+R*cos(a), 0, giro=g)
        ventana(p, 0, 18.75, 1.2, 1.75, True, .12, .2, 2, 3, c='#5a4632', cm='#e9dab3', ancho=.2, sale=.1, vidrio='#c9d2d6')
        p.mover()
        a += pi/8
        for d in (-.09, .09):
            x, y = (R+.1)*sin(a+d), f+(R+.1)*cos(a+d)
            p.torno(K, (x, y, 18.35), [(.24, 0), (.24, .18), (.18, .24), (.16, 2.05), (.24, 2.12), (.24, 2.3)], 12, color='#eadbb4')
    p.torno(K, (0, f, 0), [(R, 20.55), (R+.42, 20.6), (R+.42, 20.8), (R+.5, 20.86), (R+.86, 21.1), (R+.9, 21.3), (R+.1, 21.42), (R+.02, 21.5), (R+.02, 21.9)], 40, tapas=False, color=c, suave=30)
    curva = [((R-.05)*cos(q), 21.9+4.7*sin(q)) for q in (pi/2*k/14*.88 for k in range(15))]
    p.torno(K, (0, f, 0), curva, 40, tapas=False, color='#9c8a68', suave=50)
    if not p.sencilla:
        for i in range(16):
            a = pi*i/8+pi/16
            p.tubo(K, [((r+.03)*cos(a), f+(r+.03)*sin(a), z) for r, z in curva], .075, 6, color='#c8b78d')
    r, z = curva[-1]
    p.torno(K, (0, f, z-.1), [(r+.55, 0), (r+.62, .2), (r+.42, .3), (r+.42, .55)], 24, color=c)
    p.torno(K, (0, f, z+.4), [(.5, 0), (.5, 2.1)], 14, color='#4a463e')
    for i in range(8):
        a = pi*i/4
        p.torno(K, (.86*cos(a), f+.86*sin(a), z+.44), [(.19, 0), (.19, .14), (.13, .2), (.115, 1.8), (.18, 1.88), (.18, 2.0)], 10, color='#e6d6ac')
    p.torno(K, (0, f, z+2.4), [(1.1, 0), (1.2, .1), (1.34, .24), (1.36, .34), (1.05, .42), (.9, .8), (.5, 1.2), (.2, 1.35), (.18, 1.6), (.26, 1.7), (.2, 1.86), (.04, 2.6)], 22, color='#a8966f')
    box(p, I, 0, f, z+5.5, .08, .08, 1.5, '#2b2622', 0)
    box(p, I, 0, f, z+5.75, .85, .08, .08, '#2b2622', 0)


# ------------------------------------------------------------------ Sagrario y Cabildo
OCRES = ('#d9bd86', '#caa56c', '#e2cb9b', '#b98f5a', '#d2b47e', '#e8d6ad', '#a97f50', '#c9ab78')
TALLA = '#c9a985'


def salomonica(p, x, f, z, r, h, c=TALLA):
    """Columna torcida sobre basa, con capitel de hojas."""
    n = 6 if p.sencilla else 40
    p.torno(K, (x, f, z), [(r*1.5, 0), (r*1.5, r*.4), (r*1.2, r*.6), (r*1.1, r*.8)], 12, color=c)
    m = 5 if p.sencilla else 9
    filas = []
    for i in range(n+1):
        t = i/n
        g = 2*pi*3.2*t
        o = r*.24*min(1, 8*t, 8*(1-t))
        filas.append([(x+o*cos(g)+r*.86*cos(2*pi*k/m), f+o*sin(g)+r*.86*sin(2*pi*k/m), z+r*.7+t*(h-r*2.3)) for k in range(m)])
    sweep(p, filas, c, (), K, 60)
    corintio(p, x, f, z+h-r*1.7, r*.86, r*1.7, c, K, fino=False)


def espadana(p, x, z, f):
    """Dos arcos con campanas y encima uno más, entre frontones y pináculos."""
    c = '#d6bd8a'
    vanos = [(x-1.0, z+.9, 1.15, 2.6, True), (x+1.0, z+.9, 1.15, 2.6, True)]
    tapia(p, K, x-2.25, x+2.25, z, z+4.4, 1.0, vanos, c, f, 12)
    silleria(p, x-2.25, x+2.25, z, z+4.3, f+.02, vanos, .9, .46, 90, OCRES)
    for v in vanos:
        rosca(p, *v[:4], f, .22, .07, c, n=14)
    pl = [(x-2.25, f-1.), (x-2.25, f), (x+2.25, f), (x+2.25, f-1.)]
    corrida(p, pl, gola(z+4.2, .36, .34), c)
    goteron(p, pl, z+4.56, .34)
    corrida(p, pl, [(-.02, z), (.1, z), (.1, z+.3), (0, z+.42), (-.02, z+.42)], c)
    alto = [(x, z+4.95, .95, 1.75, True)]
    tapia(p, K, x-.95, x+.95, z+4.6, z+7.2, .8, alto, c, f-.1, 12)
    silleria(p, x-.95, x+.95, z+4.6, z+7.1, f-.08, alto, .7, .44, 91, OCRES)
    rosca(p, *alto[0][:4], f-.1, .18, .06, c, n=12)
    p.mover(0, f-.1, 0)
    anfiteatro(p, x, z+7.1, 2.7, .95, 0, .3, c)
    p.mover()
    p.placa(K, (0, f-.9, 0), [(x-1.25, z+7.08), (x+1.25, z+7.08), (x, z+8.0)], .8, bisel=0, color=c)
    pinaculo(p, x, f-.5, z+8.2, 1.25, lado=.36)
    for s in S:
        p.placa(K, (0, f-.8, 0), [(x+s*2.3, z+4.6), (x+s*1.0, z+4.6), (x+s*1.0, z+5.75)], .66, bisel=.01, color=c)
        q = [(x+s*2.5, z+4.62), (x+s*1.0, z+5.92)]
        filas = [[(a, f+d, b+h) for d, h in ((-.86, 0), (.06, 0), (.12, .1), (.12, .2), (-.86, .26))] for a, b in q]
        sweep(p, filas if s < 0 else filas[::-1], OSCURA, (), K)
        pinaculo(p, x+s*2.05, f-.45, z+4.95, 1.2, lado=.36)
    for v in vanos:
        p.mover(v[0], f-.5, z+3.0, escala=.72)
        campana(p)
        p.mover()
    p.mover(x, f-.5, z+6.35, escala=.5)
    campana(p)
    p.mover()


def sagrario(p):
    """Capilla del Sagrario. Origen al centro de su frente."""
    a, zc = 5.35, 16.5
    vanos = [(0, 0, 2.5, 6.6, True), (0, 13.6, 1.2, 1.2)]
    tapia(p, K, -a, a, -.0, zc, 1.3, vanos, '#c9ab78', -.02)
    silleria(p, -a, a, 0, zc, 0, vanos, .95, .5, 95, OCRES)
    for s in S:
        p.mover(s*a, 0, 0, giro=90*s)
        x0, x1 = sorted((0, s*3.2))
        silleria(p, x0, x1, 0, zc, 0, (), .95, .5, 96, OCRES)
        p.mover()
        box(p, K, s*(a-.5), -1.6, zc/2, .98, 3.1, zc, '#c9ab78', 0)
        # Nave de la capilla detrás del frente.
        p.mover(s*(a-.35), 0, 0, giro=90*s)
        x0, x1 = sorted((s*3.1, s*38))
        tapia(p, U_, x0, x1, -4, 13.2, .4, (), PINTURA)
        for q in (8, 14, 20, 26, 32):
            ventana(p, s*q, 9.4, 1.1, 1.9, True, .05, .05, 2, 3, c='#4c3a28', cm='#d9c9a0', vidrio='#c9d2d6')
        cornisa(p, x0, x1, 12.9, .4, .35, '#d9c9a0', K)
        # Zócalo de piedra que sube con la calle, contrafuertes y una puerta de servicio.
        for q in range(4, 38, 6):
            box(p, K, s*(q+3), .07, .4+q*.075, 6, .22, 2.6+q*.05, '#c7b184', 0)
            box(p, K, s*(q+3), .09, 1.74+q*.1, 6.02, .3, .14, '#dcca9e', .02)
        for q in (4.6, 11, 17, 23, 29, 35):
            box(p, K, s*q, .12, 4.3, .8, .34, 17, '#d6c497', .02)
            box(p, K, s*q, .16, 12.6, .96, .44, .24, '#e2d1a6', .02)
        if s > 0:
            marco(p, s*14, 1.2, 1.5, 2.9, False, '#e2d1a6', K, .18, .2, .08, .02)
            porton(p, s*14, 1.2, 1.5, 2.9, .24, '#7a4c2c', filas=7, cols=5, bandas=4)
        p.mover()
        q0, q1, b0, b1 = (s*(a+.1), -3.1, 13.3), (s*(a+.1), -38.2, 13.3), (0, -38.2, 15.3), (0, -3.1, 15.3)
        faldon(p, *((q0, q1, b0, b1) if s < 0 else (q1, q0, b1, b0)), semilla=21+s, paso=.42, r=.13, canto=.13)
    caballete(p, (0, -3.1, 15.35), (0, -38.1, 15.35))
    p.mover(0, -38, 0, giro=180)
    tapia(p, U_, -a+.35, a-.35, -4, 13.3, .4, (), PINTURA)
    p.placa(U_, (0, -.3, 0), [(-a+.35, 13.2), (a-.35, 13.2), (0, 15.3)], .3, bisel=0, color=PINTURA)
    p.mover()
    pl = [(-a, -3.1), (-a, 0), (a, 0), (a, -3.1)]
    corrida(p, pl, gola(zc, .95, .85), '#cdb07c')
    if not p.sencilla:
        for i in range(48):
            box(p, K, -a+.12+i*(2*a-.24)/47, .16, zc+.3, .13, .26, .16, '#dcc393', 0)
    goteron(p, pl, zc+.95, .85, -2.)
    silleria(p, -a+.3, a-.3, zc+1.0, zc+2.45, -.25, (), 1.1, .5, 97, OCRES)
    box(p, K, 0, -1.4, zc+1.7, 2*a-.62, 2.2, 1.5, '#c9ab78', 0)
    pl = [(-a+.3, -2.4), (-a+.3, -.25), (a-.3, -.25), (a-.3, -2.4)]
    corrida(p, pl, gola(zc+2.4, .28, .22), '#cdb07c')
    goteron(p, pl, zc+2.68, .22, -1.8)
    for s in S:
        espadana(p, s*2.55, zc+2.7, -.5)
    pinaculo(p, 0, -1.0, zc+2.7, 2.3, lado=.7)
    # Óculo y portada tallada en tres cuerpos.
    p.torno(K, (0, 0, 14.2), [(.6, -.3), (.6, .1), (.72, .16), (.86, .16), (.94, .05), (.94, -.05)], 30, cabeceo=90, tapas=False, color=TALLA)
    disc(p, V, 0, -.25, 14.2, .62, .02, '#ffffff', 24)
    for i in range(3):
        box(p, I, (i-1)*.32, -.2, 14.2, .03, .03, 1.2, '#2b2622', 0)
        box(p, I, 0, -.2, 14.2+(i-1)*.32, 1.2, .03, .03, '#2b2622', 0)
    c = TALLA
    rosca(p, 0, 0, 2.5, 6.6, 0, .5, .13, c, n=26)
    if not p.sencilla:
        for i in range(9):
            g = pi*(i+.5)/9
            p.caja(K, (1.52*cos(g), .16, 5.35+1.52*sin(g)), (.3, .1, .34), ladeo=90-180*g/pi, color='#d8bb95', bisel=.02)
    for s in S:
        porton(p, s*.62, 0, 1.22, 6.5, -.7, '#4e3524', filas=14, cols=4, bandas=6)
        x = s*1.98
        box(p, K, x, .32, .9, .78, .74, 1.8, c, .03)
        y = columna(p, x, .36, 1.8, .25, 3.9, c, basa=.3)
        corintio(p, x, .36, y, .22, .6, c, K, fino=False)
        box(p, K, x, .3, 6.55, .66, .68, .5, c, .015)
        pl = [(x-.36, 0), (x-.36, .7), (x+.36, .7), (x+.36, 0)]
        corrida(p, pl, gola(6.95, .42, .28), c)
        box(p, K, x, .28, 7.6, .62, .56, .5, c, .02)
        salomonica(p, x, .34, 7.85, .2, 2.0, c)
        box(p, K, x, .26, 10.05, .6, .6, .44, c, .015)
        pinaculo(p, x*1.02, .25, 10.7, 1.5, c, .34)
        if not p.sencilla:
            voluta(p, x*.86, .2, 10.9, (-s, 0), .3, c, K, .3)
        salomonica(p, s*.95, .24, 11.05, .14, 1.35, c)
        nicho(p, s*1.18, 8.05, .56, 1.4, .1, .3, c, concha=True)
        marco(p, s*1.18, 8.05, .56, 1.4, True, c, K, .1, .1, .06, n=12)
        with en(p, s*1.18, .0, 8.08, escala=.5):
            santo(s, True, '#d8c7ab', 1.1)(p)
    box(p, K, 0, .04, 8.6, 3.1, .14, 1.9, '#cfae88', 0)
    corrida(p, [(-2.35, 0), (-2.35, .3), (2.35, .3), (2.35, 0)], gola(7.05, .34, .24), c)
    corrida(p, [(-2.35, 0), (-2.35, .4), (2.35, .4), (2.35, 0)], [(-.02, 9.84), (.04, 9.84), (.04, 10.0), (0, 10.04), (0, 10.3), (.2, 10.42), (.28, 10.55), (.28, 10.68), (-.02, 10.68)], c)
    box(p, K, 0, .06, 11.6, 1.7, .16, 1.7, '#cfae88', 0)
    box(p, K, 0, .16, 8.7, .86, .1, 1.0, '#dcc09a', .03)
    box(p, K, 0, .16, 11.6, .9, .1, 1.25, '#dcc09a', .03)
    if not p.sencilla:
        for z, h in ((8.7, .8), (11.6, 1.0)):
            for s in S:
                for i in range(3):
                    voluta(p, s*.2, .24, z+(i-1)*h*.32, (s, 0), h*.15, '#e6cfab', K, .28, n=9)
            p.torno(K, (0, .22, z), [(.001, 0), (.13, 0), (.1, .06), (.001, .08)], 10, cabeceo=90, color='#e6cfab')
    corrida(p, [(-1.25, 0), (-1.25, .32), (1.25, .32), (1.25, 0)], gola(12.4, .3, .22), c)
    anfiteatro(p, 0, 12.7, 2.9, .75, .24, .2, c)
    p.placa(K, (0, 0, 0), [(-1.3, 12.68), (1.3, 12.68), (0, 13.42)], .26, bisel=0, color=c)


VERDE = '#23372f'
CREMA_C = '#f0e4c4'


def cabildo(p):
    """Casa del Cabildo Eclesiástico: tres pisos de cal crema, tejadillo intermedio y teja. Origen al centro."""
    a = 4.0
    bajas = [(-2.15, 1.35, 1.1, 2.7), (2.2, 1.35, 1.1, 2.7), (.05, 0, 1.45, 3.0)]
    medias = [(s*2.0, 5.7, 1.15, 2.9) for s in S]
    altas = [(s*2.0, 10.95, 1.1, 1.9) for s in S]
    tapia(p, U_, -a, a, 0, 14.3, .55, bajas+medias+altas, CREMA_C)
    for x, z, w, h in bajas[:2]+medias+altas:
        ventana(p, x, z, w, h, False, 0, .3, 2, 5, VERDE, CREMA_C, ancho=.16, sale=.05, vidrio='#ffffff')
        if not p.sencilla:
            for i in range(9):
                box(p, I, x-w/2+w*(i+.5)/9, -.06, z+.42, .022, .022, .84, '#1c1f1d', 0)
            for q in (.03, .84):
                box(p, I, x, -.06, z+q, w, .03, .03, '#1c1f1d', 0)
    marco(p, .05, 0, 1.45, 3.0, False, '#e6d3a8', K, 0, .3, .09, .06)
    for s in S:
        porton(p, .05+s*.36, 0, .71, 2.98, -.3, '#5c3b24', filas=7, cols=3, bandas=4)
        # Arcos de descarga y pilastras del último piso.
        n = 5 if p.sencilla else 16
        x = s*2.0
        rosca_plana(p, x, 10.9, 3.1, 3.0, n)
    box(p, K, 0, .05, .4, 2*a, .16, .8, '#cbb68b', .02)
    corrida(p, [(-a, 0), (a, 0)], gola(9.55, .4, .32), CREMA_C, U_)
    faldon(p, (-a, .75, 9.98), (a, .75, 9.98), (a, -.02, 10.45), (-a, -.02, 10.45), semilla=31)
    corrida(p, [(-a, 0), (a, 0)], gola(13.95, .5, .42), CREMA_C, U_)
    f1 = -30
    for s in S:
        p.mover(s*a, 0, 0, giro=90*s)
        x0, x1 = sorted((0, -s*f1))
        tapia(p, U_, x0, x1, -4, 14.3, .4, (), CREMA_C)
        p.mover()
    p.mover(0, f1, 0, giro=180)
    vs = [(x, z, 1.1, 2.) for x in (-2, 2) for z in (5.6, 10.6)]
    tapia(p, U_, -a, a, -4, 14.3, .4, vs, CREMA_C)
    for v in vs:
        ventana(p, *v, False, 0, .24, 2, 4, VERDE, CREMA_C)
    p.mover()
    faldon(p, (-a, .8, 14.45), (a, .8, 14.45), (a, -9, 17.4), (-a, -9, 17.4), semilla=32)
    faldon(p, (a, f1-.5, 11.8+2.6), (-a, f1-.5, 11.8+2.6), (-a, -9, 17.4), (a, -9, 17.4), semilla=33)
    caballete(p, (-a, -9, 17.45), (a, -9, 17.45))


def rosca_plana(p, x, z, w, h, n):
    """Arco rebajado apenas saliente entre pilastras."""
    a, r = w/2, w*.72
    y = z+h-(r-sqrt(r*r-a*a))
    arco = [(x-a+w*i/n, y-sqrt(r*r-a*a)+sqrt(max(0, r*r-(w*i/n-a)**2))) for i in range(n+1)]
    sweep(p, [[(u, d, v+t) for t, d in ((0, -.02), (0, .06), (.14, .06), (.14, -.02))] for u, v in arco], '#f7eed6', (), U_, 40)
    for s in S:
        box(p, U_, x+s*(a+.13), .04, z+(y-z)/2, .26, .12, y-z, '#f7eed6', .01)
        box(p, U_, x+s*(a+.13), .07, y, .38, .18, .14, '#f7eed6', .015)


PARTS = dict(frente=frente, segundo=segundo, torre=torre, reloj=reloj, campana=campana, santo_a=santo(1, True), santo_b=santo(-1, False), patrona=patrona, grupo=grupo,
             cuerpo=cuerpo, sagrario=sagrario, cabildo=cabildo, **NAVES)
# Techo de triángulos de cada pieza, de cerca y de lejos.
LIMITES = dict(frente=(56000, 9000), segundo=(20000, 4500), torre=(60000, 9500), cuerpo=(76000, 9000), sagrario=(72000, 9000), cabildo=(18000, 3500), grupo=(9000, 1500),
               crucero=(82000, 11000), entrada=(24000, 3000), coro=(24000, 3000), mayor=(38000, 6000), ciega=(16000, 2400), ciega_b=(16000, 2400), lateral=(9000, 1600), capilla=(16000, 2400),
               retablo_a=(18000, 2600), retablo_b=(18000, 2600), retablo_c=(18000, 2600), apoyo=(8000, 1400), central=(8000, 1500), santo_a=(4500, 900), santo_b=(4500, 900), patrona=(4500, 900))
SIN_PISO = tuple(k for k in PARTS if k not in ('apoyo', 'pilastra', 'coro', 'entrada', 'ciega', 'ciega_b', 'capilla', 'retablo_a', 'retablo_b', 'retablo_c', 'sagrario', 'cabildo', 'frente'))
ALCANCE = dict(frente=1.2, segundo=1.2, torre=1.2, cuerpo=1.4, sagrario=1.2, cabildo=1., crucero=2.4, central=1.6, lateral=1.5, ciega=1.4, ciega_b=1.4, capilla=1.6, entrada=1.4, mayor=1.4, coro=1.1, apoyo=1.)
PESO = 34_000_000
