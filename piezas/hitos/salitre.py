"""Salitre Mágico: la rueda, la montaña rusa, el avión parqueado, el carrusel, las sillas voladoras, el barco, los carros chocones, el trencito, las casetas, la carpa y la entrada.

Lo que gira o se mece va aparte de lo que lo sostiene, con el origen en su eje. Quien va montado mira hacia +f.
"""
from math import atan2, cos, degrees, exp, hypot, pi, radians, sin
from random import Random

from campin import bulto, figura
from justicia import letras
from naves import en, hacia
from sitio import *
from tallas import bola, talla, tramo as hueso

NAME, PREFIX, PITCH, PESO = 'salitre', 'sal_', (60, 60), 16_000_000
LO, L_, E_, G_, O_ = 'juego27', 'liso', 'esmalte', 'juego30', 'luz'
ROJO, AZUL, AMAR, BLANCO, GRIS, NEGRO = '#c8372f', '#2c5f9e', '#e6b432', '#f1eee4', '#9aa2a6', '#2a2b2f'
VERDE, NARANJA, ROSA, TURQ, TERRA, TERRA_H, CREMA = '#3d7d54', '#dd7a2c', '#d9698f', '#2f9a9a', '#c98a68', '#a8644a', '#eadcb6'
ARCO = (ROJO, AMAR, TURQ, ROSA, AZUL, NARANJA)
CALIDA = '#ffe2a8'


def aro(r, n, f=0., z=0., cx=0.):
    return [(cx+r*sin(2*pi*i/n), f, z+r*cos(2*pi*i/n)) for i in range(n+1)]


def gente(p, x, f, z, giro, hace, semilla, k=1.):
    """Alguien sentado: tallado de cerca y en pocas caras de lejos."""
    az = Random(f'sal{semilla}')
    with en(p, x, f, z, giro=giro, escala=k*az.uniform(.96, 1.04)):
        partes = figura(az, hace)
        cam = az.choice((ROJO, AZUL, AMAR, TURQ, ROSA, VERDE, BLANCO, NARANJA, '#6b5a8a'))
        if p.sencilla:
            bulto(p, hace, .5, .98, az.choice(('#2b3648', '#3a3a3e', '#4a5a72')), '#ab7e62', '#ab7e62')
        else:
            talla(p, f'sal{semilla}', [a for a, _ in partes], [(L_, cam) if isinstance(c, tuple) else c for _, c in partes], grano=.011, caras=1500, suave=3)
        # Pelo o cachucha con borde limpio, por encima de la cabeza tallada.
        gorra = isinstance(partes[-1][1], tuple)
        pelo = cam if gorra else '#231c18' if p.sencilla else next((c for _, c in partes if c in ('#1e1815', '#2b211b', '#3a2c22')), '#231c18')
        p.torno(L_, (0, -.008 if gorra else -.016, 1.25), [(1.02, -.3), (1.08, -.02), (1.0, .42), (.72, .8), (.36, 1.02), (.001, 1.09)], 14, cabeceo=-4 if gorra else -24, color=pelo, suave=80, tapas=False, escala=(.099, .111, .106))
        if not p.sencilla:
            for s in S:
                p.torno(L_, (s*.034, .104, 1.222), [(.001, -.006), (.011, 0), (.001, .006)], 8, cabeceo=-90, color='#241a16', escala=(1, 1.25, 1))
                p.tubo(L_, [(s*.018, .113, 1.243), (s*.05, .101, 1.245)], .0045, 4, color=pelo if not gorra else '#2b211b')
        if gorra and not p.sencilla:
            p.placa(L_, (0, .07, 1.226), [(-.07, -.01), (-.05, .01), (.05, .01), (.07, -.01)], .1, bisel=.004, color=cam)


def bombillos(p, pts, t=.09, c=CALIDA, salto=1):
    for i, (x, f, z) in enumerate(pts):
        if i % salto == 0:
            k = c if isinstance(c, str) else c[i % len(c)]
            if not p.sencilla and t >= .07 and len(pts) < 110:
                q = t*.62
                p.torno(O_, (x, f, z), [(.001, -q), (q*.8, -q*.55), (q, .1*q), (q*.6, q*.8), (.001, q)], 7, color=k, suave=80)
            else:
                p.caja(O_, (x, f, z), (t, t, t), color=k, bisel=0)


# ------------------------------------------------------------------ la rueda
def rueda(p):
    R, n = 22., 24 if p.sencilla else 72
    for f in (-.85, .85):
        p.tubo(E_, aro(R, n, f), .13, 6, color=BLANCO)
        p.tubo(E_, aro(R-1.5, n, f), .08, 5, color=BLANCO)
        p.tubo(E_, aro(7.5, n//2, f*1.15), .06, 5, color=BLANCO)
        m = 24 if p.sencilla else 48
        for i in range(m):
            g = 2*pi*i/m
            p.tubo(E_, [(1.1*sin(g), f*1.7, 1.1*cos(g)), (R*sin(g), f, R*cos(g))], .035 if not p.sencilla else .06, 4, color='#dfe2e2')
            h = g+pi/m
            if not p.sencilla:
                p.tubo(E_, [(R*sin(g), f, R*cos(g)), ((R-1.5)*sin(h), f, (R-1.5)*cos(h)), (R*sin(g+2*pi/m), f, R*cos(g+2*pi/m))], .03, 4, color='#dfe2e2')
    for i in range(24):
        g = 2*pi*i/24
        p.tubo(E_, [(R*sin(g), -1., R*cos(g)), (R*sin(g), 1., R*cos(g))], .07, 6, color=GRIS)
        if not p.sencilla:
            p.tubo(E_, [(R*sin(g), -.85, R*cos(g)), ((R-1.5)*sin(g), .85, (R-1.5)*cos(g))], .035, 4, color='#dfe2e2')
    p.torno(E_, (0, -1.9, 0), [(.01, 0), (1.25, 0), (1.35, .25), (1.35, 3.55), (1.25, 3.8), (.01, 3.8)], 24, cabeceo=90, color=ROJO)
    # Luces: el borde, y doce rayos que se ven como estrella de noche.
    for f in (-1.02, 1.02):
        bombillos(p, aro(R, 48 if p.sencilla else 144, f)[:-1], .15, (CALIDA, '#ffd0b0', '#fff2d8'))
        for i in range(12):
            g = 2*pi*i/12
            for k in range(6 if p.sencilla else 16):
                r = 2.4+(R-4.6)*k/(5 if p.sencilla else 15)
                p.caja(O_, (r*sin(g), f*(1.55-.5*r/R), r*cos(g)), (.14, .1, .14), color=('#ffb08a', '#a8d8ff')[i % 2], bisel=0)


def patas(p):
    for s in S:
        for t in S:
            a, b = (s*9.6, t*7.4, .7), (s*.5, t*2.5, 24.6)
            p.tubo(E_, [a, b], .42, 12, color=BLANCO)
            box(p, K, a[0], a[1], .45, 2., 2., 1.1, '#a8a498', .05)
            p.torno(E_, (a[0], a[1], .9), [(.7, 0), (.7, .1), (.46, .3)], 12, color=GRIS)
        p.tubo(E_, [(s*6.8, -5.9, 7.9), (s*6.8, 5.9, 7.9)], .2, 8, color=BLANCO)
        p.tubo(E_, [(s*3.9, -4.3, 15.5), (s*3.9, 4.3, 15.5)], .16, 8, color=BLANCO)
    for t in S:
        for z, x, f in ((7.9, 6.8, 5.9), (15.5, 3.9, 4.3)):
            p.tubo(E_, [(-x, t*f, z), (x, t*f, z)], .15, 8, color=BLANCO)
        # Estrella en el cubo, hacia cada lado.
        p.torno(E_, (0, t*2.3, 24.8), [(.01, 0), (1.9, 0), (1.9, .18), (.01, .18)], 24, cabeceo=90 if t > 0 else -90, color=AZUL)
        with en(p, 0, t*2.55, 24.8, giro=0 if t > 0 else 180):
            pts = [((1.5 if i % 2 == 0 else .62)*sin(pi*i/5), (1.5 if i % 2 == 0 else .62)*cos(pi*i/5)) for i in range(10)]
            p.placa(E_, (0, 0, 0), pts, .1, bisel=0, color=AMAR)
            bombillos(p, [(1.72*sin(2*pi*i/20), .05, 1.72*cos(2*pi*i/20)) for i in range(20)], .11)
    p.tubo(E_, [(0, -2.5, 24.8), (0, 2.5, 24.8)], .5, 16, color=GRIS)
    # Ruedas de caucho que la empujan desde abajo.
    for s in S:
        for t in S:
            p.torno(E_, (s*3.4, t*.95-.14, 2.95), [(.01, 0), (.42, 0), (.42, .28), (.01, .28)], 16, cabeceo=90, color=NEGRO)
            box(p, E_, s*3.4, t*1.5, 1.5, .5, .5, 3., AZUL, .03)


def cabina(p):
    n = 10 if p.sencilla else 24
    p.torno(G_, (0, 0, 0), [(.04, -.2), (.5, -.27), (.95, -.46), (1.06, -.62), (1.03, -.66), (.5, -.4), (.02, -.36)], n, color='#ffffff', suave=50)
    p.tubo(L_, [(0, -1.02, 0), (0, 1.02, 0)], .05, 8, color=GRIS)
    for s in S:
        p.tubo(L_, [(0, s*.9, 0), (0, s*.8, -.34)], .05, 6, color=GRIS)
    p.torno(G_, (0, 0, 0), [(.01, -2.1), (.72, -2.08), (.94, -1.96), (1.03, -1.72), (1.05, -1.34), (1., -1.32), (.97, -1.7), (.88, -1.9), (.01, -1.96)], n, color='#ffffff', suave=50)
    p.torno(L_, (0, 0, 0), [(1.05, -1.38), (1.09, -1.36), (1.09, -1.29), (1.0, -1.29)], n, color=BLANCO)
    for i in range(6):
        g = 2*pi*(i+.5)/6
        p.tubo(L_, [(1.02*sin(g), 1.02*cos(g), -1.35), (1.0*sin(g), 1.0*cos(g), -.62)], .025, 5, color=BLANCO)
    for s in S:
        box(p, M, s*.66, 0, -1.55, .42, 1.3, .06, '#a9794c', .01)
    bombillos(p, [(1.07*sin(2*pi*i/10), 1.07*cos(2*pi*i/10), -.62) for i in range(10)], .06)
    gente(p, -.6, -.28, -2.05, 90, 'sienta', 'ca', .94)
    gente(p, .6, .25, -2.05, -90, 'sienta', 'cb', .9)


# ------------------------------------------------------------------ la montaña rusa
def carro(p, frente=False):
    """Carro de dos filas. Origen en el eje de los rieles; corre hacia +f."""
    for f in (-.72, .72):
        box(p, E_, 0, f, .06, 1.25, .5, .18, NEGRO, .02)
        for s in S:
            p.torno(E_, (s*.56-.06, f, -.02), [(.01, 0), (.13, 0), (.13, .12), (.01, .12)], 12, ladeo=90, color='#4a4d52')
            p.torno(E_, (s*.56-.05, f, -.3), [(.01, 0), (.09, 0), (.09, .1), (.01, .1)], 10, ladeo=90, color='#4a4d52')
    box(p, E_, 0, 0, .2, 1.16, 2.1, .1, NEGRO, .02)
    for s in S:
        lado = [(-1.04, .22), (1.06, .22), (1.12, .5), (.98, .72), (.62, .74), (.3, .96), (.05, .98), (-.08, .72), (-.42, .74), (-.72, 1.0), (-1.02, 1.02)]
        p.moldura(E_, (s*.63, 0, 0), lado if s > 0 else lado, .09, bisel=.02, color=ROJO, suave=40)
        p.moldura(E_, (s*.68, 0, 0), [(-.98, .34), (1.04, .34), (1.07, .44), (-.98, .44)], .02, color=AMAR)
    for f in (.06, -1.0):
        p.moldura(E_, (0, 0, 0), [(f, .28), (f+.56, .28), (f+.56, .42), (f+.14, .46), (f+.04, 1.14), (f-.06, 1.14), (f-.04, .4)], 1.14, bisel=.02, color=NEGRO, suave=40)
        p.tubo(E_, [(-.56, f+.3, .5), (-.5, f+.42, .8), (.5, f+.42, .8), (.56, f+.3, .5)], .035, 6, color=AMAR)
    p.moldura(E_, (0, 0, 0), [(.98, .22), (1.12, .24), (1.2, .5), (1.0, .76), (.92, .74)], 1.2, bisel=.02, color=ROJO, suave=40)
    k = 'f' if frente else 't'
    for i, (x, f) in enumerate(((-.28, .16), (.28, .16), (-.28, -.9), (.28, -.9))):
        gente(p, x, f, .02, 0, 'vuela' if i != 2 else 'sienta', k+str(i), .92)
    if frente:
        p.torno(E_, (0, 1.02, .48), [(.58, 0), (.52, .3), (.34, .62), (.1, .8), (.005, .83)], 18, cabeceo=90, escala=(1.06, .62, 1), color=ROJO, suave=60)
        p.torno(E_, (0, 1.3, .48), [(.545, 0), (.53, .07), (.5, .07)], 18, cabeceo=90, escala=(1.09, .66, 1), color=AMAR, suave=60)
        for s in S:
            p.caja(O_, (s*.3, 1.58, .52), (.16, .12, .1), color='#fff3d8', bisel=.01)


def embarque(p):
    """Cubierta de la estación: dos arcos azules sobre la vía y la plataforma, con su letrero. Origen en el centro de la plataforma."""
    for x in (-10.3, -4.5, 4.1, 10.3):
        box(p, E_, x, .1, 2.6, .18, .18, 5.2, BLANCO, .01)
        box(p, E_, x, -7.6, 2.4, .18, .18, 4.8, BLANCO, .01)
        p.tubo(E_, [(x, -7.6, 4.7), (x, -3.7, 6.1), (x, .1, 5.1)], .07, 6, color=BLANCO)
    for x0, x1 in ((-11.3, -.1), (.1, 11.3)):
        n = 8 if p.sencilla else 20
        arco = [(-8.4+9.4*i/n, 4.5+1.75*sin(pi*(.08+.84*i/n))) for i in range(n+1)]
        p.moldura(LO, ((x0+x1)/2, 0, 0), arco+[(f, z-.07) for f, z in arco[::-1]], x1-x0, color='#3f74b8', suave=40)
        for x in (x0, (x0+x1)/2, x1):
            p.tubo(E_, [(x, f, z+.03) for f, z in arco[::2]], .05, 5, color=BLANCO)
    box(p, E_, 0, 1.2, 4.7, 10.6, .16, 1.3, AZUL, .03)
    letras(p, 'DOBLE VÉRTIGO', 0, 1.29, 4.35, .74, AMAR, .05, lejos=True)
    bombillos(p, [(-5.2+10.4*i/22, 1.3, z) for z in (4.12, 5.28) for i in range(23)], .09)
    box(p, O_, 0, -3.5, 5.7, 16, .2, .05, CALIDA, 0)
    # Filas de espera.
    for x in (-8.6, -7.4, 7.2, 8.6):
        for z in (1.5, 2.0):
            p.tubo(E_, [(x, -2.9, z), (x, -.5, z)], .025, 6, color=AMAR)
        for f in (-2.9, -1.7, -.5):
            p.tubo(E_, [(x, f, 1.05), (x, f, 2.0)], .025, 6, color=AMAR)


# ------------------------------------------------------------------ sillas voladoras, carrusel y barco
def voladoras(p):
    """Lo que gira: la columna pintada y la corona de bombillos."""
    n = 12 if p.sencilla else 24
    p.torno(E_, (0, 0, .8), [(1.05, 0), (.9, .3), (.78, 1.4), (.78, 4.6), (1.1, 5.4), (1.5, 5.9)], n, color=CREMA, suave=40)
    for i in range(8):
        with en(p, 0, 0, 0, giro=45*i):
            box(p, E_, 0, .79, 3.6, .5, .05, 3.2, ARCO[i % 6], .01)
            if not p.sencilla:
                box(p, O_, 0, .825, 3.6, .1, .02, 2.8, CALIDA, 0)
    for i in range(16):
        a, b = 2*pi*i/16, 2*pi*(i+1)/16
        q = lambda r, z, g: (r*sin(g), r*cos(g), z)
        c = ROJO if i % 2 else AMAR
        m = (a+b)/2
        p.malla(LO, [q(.5, 9.3, a), q(.5, 9.3, b), q(5.1, 8.1, b), q(5.1, 8.1, a)], [(0, 3, 2, 1)], color=c)
        p.malla(LO, [q(5.1, 8.1, a), q(5.1, 8.1, b), q(5.16, 7.55, b), q(5.16, 7.3, m), q(5.16, 7.55, a)], [(0, 4, 3, 2, 1)], color=c)
        p.malla(LO, [q(5.1, 8.05, a), q(5.1, 8.05, b), q(5.1, 7.5, b), q(5.1, 7.28, m), q(5.1, 7.5, a)], [(0, 1, 2, 3, 4)], color=c)
        p.malla(E_, [q(1.2, 7.5, a), q(1.2, 7.5, b), q(5.05, 7.85, b), q(5.05, 7.85, a)], [(0, 1, 2, 3)], color=CREMA)
        p.tubo(E_, [q(1.2, 7.35, m), q(4.9, 7.4, m)], .05, 5, color=BLANCO)
    bombillos(p, [(5.2*sin(2*pi*i/48), 5.2*cos(2*pi*i/48), 8.02) for i in range(48)], .12, (CALIDA, '#ffc08a'))
    for r, z in ((2.2, 7.5), (3.4, 7.62), (4.6, 7.72)):
        bombillos(p, [(r*sin(2*pi*i/24), r*cos(2*pi*i/24), z) for i in range(24)], .09)
    p.torno(E_, (0, 0, 9.2), [(.6, 0), (.5, .3), (.2, .6), (.06, 1.3), (.01, 1.32)], 12, color=AMAR, suave=50)


def base(p):
    p.torno(E_, (0, 0, 0), [(2.3, 0), (2.3, .5), (1.6, .8), (.01, .8)], 24, color=AZUL)
    bombillos(p, [(2.32*sin(2*pi*i/24), 2.32*cos(2*pi*i/24), .4) for i in range(24)], .1)


def silla(p, sola=False):
    """Silla colgada de cadenas; cuelga de z = 0 y vuela hacia +f."""
    for s in S:
        for f in (-.12, .2):
            p.tubo(E_, [(s*.03, .02, 0), (s*.27, .04, -3.3), (s*.27, f, -4.12)], .012, 4, color='#c9cdd0')
    p.moldura(E_, (0, 0, 0), [(.28, -4.24), (.28, -4.2), (-.1, -4.2), (-.19, -3.72), (-.23, -3.72), (-.15, -4.24)], .52, bisel=.01, color=AMAR)
    p.tubo(E_, [(-.27, .22, -3.94), (.27, .22, -3.94)], .018, 6, color=ROJO)
    if not sola:
        gente(p, 0, -.06, -4.72, 0, 'sienta', 'si', .96)


def carrusel(p):
    n = 16
    p.torno(M, (0, 0, .08), [(.01, .27), (5.6, .27), (5.6, 0), (5.3, 0)], 32, color='#a9794c')
    p.torno(E_, (0, 0, .05), [(5.62, 0), (5.66, .1), (5.62, .3), (5.56, .31)], 32, color=AMAR)
    for i in range(n):
        a, b = 2*pi*i/n, 2*pi*(i+1)/n
        m = (a+b)/2
        q = lambda r, z, g: (r*sin(g), r*cos(g), z)
        c = ROJO if i % 2 else BLANCO
        p.malla(LO, [q(.4, 6., a), q(.4, 6., b), q(3., 4.75, b), q(3., 4.75, a)], [(0, 3, 2, 1)], color=c)
        p.malla(LO, [q(3., 4.75, a), q(3., 4.75, b), q(6., 4.1, b), q(6., 4.1, a)], [(0, 3, 2, 1)], color=c)
        p.malla(E_, [q(1.5, 3.72, a), q(1.5, 3.72, b), q(5.95, 3.78, b), q(5.95, 3.78, a)], [(0, 1, 2, 3)], color=CREMA)
        with en(p, 0, 0, 0, giro=degrees(m)):
            w = 6.02*sin(pi/n)*2
            box(p, E_, 0, 5.95, 3.96, w, .1, .5, (AZUL, TURQ)[i % 2], .02)
            p.torno(E_, (0, 6.0, 3.96), [(.01, 0), (.17, 0), (.15, .05), (.01, .06)], 12, cabeceo=90, color=AMAR)
            # Tambor de espejos del centro.
            box(p, E_, 0, 1.42, 2.05, .56, .08, 3.3, CREMA, .01)
            if i % 2 == 0:
                box(p, 'juego29', 0, 1.47, 2.2, .4, .02, 1.7, '#ffffff', 0)
            else:
                box(p, E_, 0, 1.47, 2.2, .4, .02, 1.7, ARCO[(i//2) % 6], 0)
    bombillos(p, [(6.04*sin(2*pi*i/48), 6.04*cos(2*pi*i/48), z) for z in (3.74, 4.2) for i in range(48)], .09, (CALIDA, '#ffc08a'))
    for r in (2.6, 4.2):
        bombillos(p, [(r*sin(2*pi*i/20), r*cos(2*pi*i/20), 3.72) for i in range(20)], .08)
    p.torno(E_, (0, 0, 5.9), [(.5, 0), (.42, .3), (.16, .5), (.2, .66), (.05, 1.1), (.01, 1.12)], 14, color=AMAR, suave=50)


def caballo(jinete):
    def hacer(p):
        """Caballo de madera pintada a galope, en su barra de bronce. Corre hacia +f."""
        p.tubo(L_, [(0, 0, -.9), (0, 0, 2.9)], .03, 8, color='#d9ab45')
        t = (lambda b: (hueso(b, (0, -.42, .98), (0, .36, 1.0), .21, .2, 12), bola(b, (0, -.46, 1.0), (.2, .2, .22)), bola(b, (0, .4, 1.02), (.19, .2, .22)), hueso(b, (0, .46, 1.1), (0, .74, 1.56), .16, .1, 10), hueso(b, (0, .72, 1.6), (0, 1.02, 1.42), .105, .062, 10), bola(b, (0, .78, 1.58), (.1, .13, .12))), '#f1e9d8')
        pa = lambda s, f0, q: (lambda b: (hueso(b, (s*.1, f0, .92), (s*.12, q[0][0], q[0][1]), .09, .055, 8), hueso(b, (s*.12, q[0][0], q[0][1]), (s*.12, q[1][0], q[1][1]), .05, .035, 8)), '#f1e9d8')
        ca = lambda s, q: (lambda b: hueso(b, (s*.12, q[1][0], q[1][1]), (s*.12, q[1][0]+.03, q[1][1]-.09), .045, .058, 8), '#3a2a22')
        dl, dr = ((.72, .7), (.62, .42)), ((.66, .56), (.42, .36))
        al, ar = ((-.62, .58), (-.9, .42)), ((-.5, .5), (-.78, .28))
        partes = [t]+[pa(-1, .36, dl), pa(1, .34, dr), pa(-1, -.48, al), pa(1, -.46, ar)]+[ca(-1, dl), ca(1, dr), ca(-1, al), ca(1, ar)]
        partes += [(lambda b: [hueso(b, (0, .5-.02+.06*i, 1.34+.075*i), (0, .38+.06*i, 1.28+.085*i), .05, .03, 6) for i in range(5)], '#c98a3a'), (lambda b: (hueso(b, (0, -.62, 1.1), (0, -.86, .98), .06, .08, 8), hueso(b, (0, -.86, .98), (0, -.96, .6), .08, .03, 8)), '#c98a3a')]
        partes += [(lambda b: [hueso(b, (s*.05, .76, 1.68), (s*.06, .75, 1.79), .03, .012, 6) for s in S], '#f1e9d8')]
        if p.sencilla:
            m = '#f1e9d8'
            p.caja(L_, (0, -.02, 1.), (.38, 1.1, .4), color=m, bisel=0)
            p.caja(L_, (0, .62, 1.34), (.2, .26, .66), color=m, bisel=0, cabeceo=30)
            p.caja(L_, (0, .88, 1.5), (.16, .42, .17), color=m, bisel=0, cabeceo=28)
            for s, q in ((-1, dl), (1, dr), (-1, al), (1, ar)):
                p.tubo(L_, [(s*.12, .36 if q[0][0] > 0 else -.48, .9), (s*.12, *q[0]), (s*.12, *q[1])], .05, 3, color=m)
            p.tubo(L_, [(0, -.6, 1.1), (0, -.86, .98), (0, -.96, .6)], .06, 3, color='#c98a3a')
        else:
            talla(p, 'caballo', [a for a, _ in partes], [(L_, c) for _, c in partes], grano=.016, caras=2600, suave=2)
        # Silla y arreos: cada copia trae su color.
        p.moldura(G_, (0, 0, 0), [(-.34, 1.21), (-.3, 1.34), (-.2, 1.25), (.1, 1.24), (.2, 1.33), (.24, 1.22), (.1, 1.18), (-.2, 1.18)], .3, bisel=.02, color='#ffffff', suave=50)
        for s in S:
            p.moldura(G_, (s*.215, 0, 0), [(-.3, 1.16), (.2, 1.16), (.14, .8), (-.22, .8)], .03, bisel=.008, color='#ffffff')
            p.moldura(L_, (s*.235, 0, 0), [(-.24, 1.1), (.14, 1.1), (.09, .88), (-.18, .88)], .012, color='#d9ab45')
        p.torno(L_, (0, .36, 1.0), [(.2, 0), (.235, .03), (.2, .06)], 16, cabeceo=90, color='#d9ab45', fino=True)
        if jinete:
            with en(p, 0, -.06, .78):
                gente(p, 0, 0, 0, 0, 'maneja', 'ni', .74)
    return hacer


def horca(p):
    for t in S:
        for s in S:
            p.tubo(E_, [(s*5, t*2.6, .2), (0, t*2.1, 9.5)], .24, 10, color=AZUL)
            box(p, K, s*5, t*2.6, .2, 1.1, 1.1, .5, '#a8a498', .04)
            bombillos(p, [(s*5*(1-k/16), t*(2.6-.5*k/16)+t*.26, .2+9.3*k/16) for k in range(1, 16)], .11, (CALIDA, '#ffb08a'))
        p.tubo(E_, [(-2.9, t*2.4, 4.1), (2.9, t*2.4, 4.1)], .13, 8, color=AZUL)
        with en(p, 0, t*2.4, 9.5, giro=0 if t > 0 else 180):
            p.torno(E_, (0, 0, 0), [(.01, 0), (1.15, 0), (1.15, .14), (.01, .16)], 20, cabeceo=90, color=AMAR)
            pts = [((.95 if i % 2 == 0 else .42)*sin(pi*i/8), (.95 if i % 2 == 0 else .42)*cos(pi*i/8)) for i in range(16)]
            p.placa(E_, (0, .2, 0), pts, .06, bisel=0, color=ROJO)
    p.tubo(E_, [(0, -2.3, 9.5), (0, 2.3, 9.5)], .26, 12, color=GRIS)
    # Andén de embarque a cada punta.
    for s in S:
        box(p, M, s*6.2, 0, .31, 2., 5.6, .62, '#8a5a3a', .02)
    box(p, E_, 0, 4.6, 3.6, 5.2, .12, .9, ROJO, .03)
    letras(p, 'EL GALEÓN', 0, 4.67, 3.34, .55, AMAR, .04, lejos=True)
    bombillos(p, [(-2.5+5*i/14, 4.68, z) for z in (3.2, 4.) for i in range(15)], .08)
    for s in S:
        p.tubo(E_, [(s*2.3, 4.6, 0), (s*2.3, 4.6, 3.4)], .07, 8, color=AMAR)


def barco(p):
    """El galeón: cuelga de su eje en z = 0 y se mece a lo largo de x."""
    n, L = 10 if p.sencilla else 22, 5.7
    est = [-L+2*L*i/n for i in range(n+1)]
    quilla, borda, w = lambda x: -8.3+.062*x*x, lambda x: -6.75+.05*x*x, lambda x: 1.18*(1-abs(x/(L+.35))**2.6)+.05
    for c, a0, a1, m in (('#7a4a2c', 0, .55, M), (ROJO, .55, .8, E_), (AMAR, .8, 1, E_)):
        for s in S:
            r = lambda u: [(x, s*w(x)*(u**.45 if u else 0), quilla(x)+(borda(x)-quilla(x))*u) for x in est]
            A, B_ = r(a0), r(a1)
            p.malla(m, A+B_, [((i, i+1, n+2+i, n+1+i) if s < 0 else (i+1, i, n+1+i, n+2+i)) for i in range(n)], color=c, suave=60)
            hacia(p, 0, s*60, -24)
            C = [(x, f*.93, z) for x, f, z in B_]
            D = [(x, f*.93, z) for x, f, z in A]
            p.malla(M, D+C, [((i+1, i, n+1+i, n+2+i) if s < 0 else (i, i+1, n+2+i, n+1+i)) for i in range(n)], color='#9a6a42', suave=60)
            hacia(p, 0, -s*4, 2)
    for s in S:
        p.tubo(E_, [(x, s*w(x), borda(x)+.04) for x in est], .07, 6, color='#d9ab45')
        bombillos(p, [(x, s*(w(x)+.1), borda(x)-.12) for x in [-5+10*i/18 for i in range(19)]], .08)
        for f in S:
            p.tubo(E_, [(0, f*1.5, 0), (s*3.3, f*w(3.3)*.98, borda(3.3))], .1, 8, color=BLANCO)
        p.tubo(E_, [(0, 0, 0), (s*.9, 0, -7.6)], .1, 8, color=BLANCO)
        # Mascarón de cada punta.
        p.tubo(E_, [(s*5.5, 0, -6.3), (s*6.1, 0, -5.6), (s*6.2, 0, -4.9), (s*5.9, 0, -4.5)], .2, 10, color='#d9ab45')
        p.torno(E_, (s*6.0, 0, -4.55), [(.01, -.3), (.26, -.12), (.3, .06), (.18, .26), (.01, .32)], 12, color='#d9ab45', suave=60)
        p.torno(E_, (s*6.22, 0, -4.55), [(.16, 0), (.05, .42), (.01, .45)], 10, ladeo=s*90, color=ROJO)
    p.tubo(E_, [(0, -1.55, 0), (0, 1.55, 0)], .3, 12, color=ROJO)
    k = 0
    for s in S:
        for j in range(4):
            x = s*(1.35+.98*j)
            z = quilla(x)+.72
            box(p, M, x+s*.16, 0, z+.1, .12, 2*w(x)*.8, .5, '#8a3b2c', .01)
            box(p, M, x-s*.06, 0, z-.05, .44, 2*w(x)*.8, .07, '#8a3b2c', .01)
            p.tubo(E_, [(x-s*.34, -.8*w(x), z+.28), (x-s*.34, .8*w(x), z+.28)], .03, 6, color=AMAR)
            for f in ((-.5, .05, .56) if j < 3 else (-.3, .32)):
                k += 1
                gente(p, x, f, z-.53, -s*90, 'vuela' if k % 3 else 'sienta', f'ba{k}', .92)


# ------------------------------------------------------------------ carros chocones y trencito
def pabellon(p):
    """23 × 14, con el origen en el centro del piso."""
    w, d = 23., 14.
    for x in (-w/2+.4, 0, w/2-.4):
        for f in (-d/2+.4, d/2-.4):
            p.torno(E_, (x, f, .2), [(.24, 0), (.2, .25), (.16, .3), (.16, 4.3), (.3, 4.5)], 12, color=AZUL)
            bombillos(p, [(x+.18*sin(k*1.1), f+.18*cos(k*1.1), .7+.36*k) for k in range(10)], .07)
    box(p, E_, 0, 0, 4.62, w, d, .1, '#9a9ea0', 0)
    for i in range(6 if p.sencilla else 16):
        k = 6 if p.sencilla else 16
        box(p, E_, -w/2+w*(i+.5)/k, 0, 4.55, .05, d-.4, .05, GRIS, 0)
    for s in S:
        box(p, E_, 0, s*d/2, 5.1, w+.4, .16, 1.1, ROJO, .03)
        box(p, E_, s*(w/2+.1), 0, 5.1, .16, d+.3, 1.1, ROJO, .03)
        for z in (4.6, 5.6):
            bombillos(p, [(-w/2+w*i/46, s*(d/2+.12), z) for i in range(47)], .1, (CALIDA, '#ffc08a'))
            bombillos(p, [(s*(w/2+.22), -d/2+d*i/28, z) for i in range(29)], .1, (CALIDA, '#ffc08a'))
        with en(p, 0, s*(d/2+.1), 4.72, giro=0 if s > 0 else 180):
            letras(p, 'CARROS CHOCONES', 0, 0, 0, .78, AMAR, .05, lejos=True)
    p.moldura(LO, (0, 0, 0), [(-d/2-.2, 5.65), (0, 6.9), (d/2+.2, 5.65), (d/2+.2, 5.55), (0, 6.75), (-d/2-.2, 5.55)], w+.5, color=AZUL)
    a, b = w/2-1.6, d/2-1.6
    box(p, E_, 0, 0, .21, 2*a, 2*b, .03, '#8b8f92', 0)
    for s in S:
        for m, z0, h, c, g in ((E_, .2, .55, AMAR, .2), (E_, .75, .1, ROJO, .26)):
            box(p, m, 0, s*(b+.1), z0+h/2, 2*a+.4, g, h, c, .02)
            box(p, m, s*(a+.1), 0, z0+h/2, g, 2*b+.4, h, c, .02)
    for x in (-7.5, 0, 7.5):
        for f in (-3.4, 3.4):
            box(p, O_, x, f, 4.5, 2.2, .3, .05, CALIDA, 0)
    with en(p, w/2+1.1, 2.5, 0):
        box(p, E_, 0, 0, 1.3, 1.3, 1.5, 2.6, TURQ, .03)
        box(p, 'juego29', -.66, 0, 1.7, .03, 1.1, .8, '#ffffff', 0)


def chocon(p, solo=False):
    """Carrito con su antena. Corre hacia +f."""
    pts = [(.72*sin(2*pi*i/20)*(1 if abs(cos(2*pi*i/20)) < .99 else 1), .98*cos(2*pi*i/20)) for i in range(20)]
    for z0, z1, k, m, c in ((.12, .36, 1.06, L_, NEGRO), (.2, .28, 1.1, L_, GRIS)):
        q = [(x*k, f*k) for x, f in pts]
        n = len(q)
        p.malla(m, [(x, f, z0) for x, f in q]+[(x, f, z1) for x, f in q], [((i+1) % n, i, n+i, n+(i+1) % n) for i in range(n)]+[tuple(range(2*n-1, n-1, -1))], color=c, suave=40)
    p.torno(G_, (0, .0, .34), [(1., 0), (1.0, .12), (.9, .3), (.72, .34), (.66, .2), (.6, .06), (.01, .06)], 22, escala=(.66, .92, 1), color='#ffffff', suave=50)
    p.moldura(G_, (0, 0, 0), [(-.78, .5), (-.5, .46), (-.44, .5), (-.56, 1.12), (-.68, 1.14), (-.84, .7)], .84, bisel=.03, color='#ffffff', suave=50)
    p.moldura(L_, (0, 0, 0), [(.42, .6), (.72, .7), (.6, .84), (.4, .78)], .7, bisel=.03, color=NEGRO, suave=50)
    p.tubo(L_, [(.2*sin(2*pi*i/12), .34+.06*cos(2*pi*i/12), .92+.19*cos(2*pi*i/12)) for i in range(13)], .022, 6, color=NEGRO)
    p.tubo(L_, [(0, -.82, .6), (0, -.86, 4.25)], .022, 6, color=GRIS)
    box(p, L_, 0, -.86, 4.27, .05, .3, .05, NEGRO, 0)
    for s in S:
        p.caja(O_, (s*.3, .82, .6), (.14, .1, .1), color='#fff3d8', bisel=.01)
    if not solo:
        gente(p, .02, -.34, .08, 0, 'maneja', 'ch', .9)


def ruedita(p, x, f, r, c=ROJO, m=E_):
    p.torno(m, (x-.05, f, r), [(.01, 0), (r, 0), (r, .1), (.01, .1)], 16, ladeo=90, color=NEGRO)
    p.torno(m, (x-.06, f, r), [(.01, 0), (r*.72, 0), (r*.72, .12), (.01, .12)], 16, ladeo=90, color=c)


def loco(p):
    """Locomotora de parque; corre hacia +f."""
    box(p, E_, 0, 0, .42, .9, 2.5, .16, NEGRO, .02)
    p.torno(E_, (0, -.35, .95), [(.01, 0), (.36, 0), (.36, 1.45), (.38, 1.47), (.38, 1.56), (.3, 1.64), (.01, 1.66)], 20, cabeceo=90, color=ROJO)
    for f in (.0, .5, 1.):
        p.torno(E_, (0, f, .95), [(.365, 0), (.385, .02), (.365, .06)], 20, cabeceo=90, color='#d9ab45')
    p.torno(E_, (0, .95, 1.26), [(.1, 0), (.09, .4), (.2, .62), (.2, .68), (.12, .68)], 14, color=NEGRO)
    p.torno(E_, (0, .35, 1.28), [(.15, 0), (.15, .12), (.08, .24), (.01, .27)], 14, color='#d9ab45', suave=60)
    for s in S:
        for f in (-.8, -.35):
            box(p, E_, s*.42, f-.4, 1.3, .06, .07, 1.3, AZUL, .005)
        box(p, E_, s*.43, -.98, .82, .05, .62, .7, AZUL, .01)
        for f, r in ((.85, .22), (.25, .22), (-.75, .3)):
            ruedita(p, s*.42, f, r)
        p.tubo(E_, [(s*.52, .85, .22), (s*.52, -.75, .26)], .025, 6, color='#d9ab45')
    box(p, E_, 0, -.95, 2.0, 1.2, 1.1, .08, AZUL, .03)
    box(p, E_, 0, -1.22, .85, .84, .06, .75, AZUL, .01)
    p.malla(E_, [(-.44, 1.25, .5), (.44, 1.25, .5), (.0, 1.62, .1), (-.5, 1.3, .1), (.5, 1.3, .1)], [(0, 3, 2), (1, 2, 4), (0, 2, 1)], color=AMAR)
    p.caja(O_, (0, 1.36, 1.3), (.2, .1, .2), color='#fff3d8', bisel=.02)
    gente(p, 0, -1.0, .35, 0, 'maneja', 'lo', .95)


def vagon(p):
    """Vagón abierto con toldo: dos bancas, cuatro pasajeros."""
    box(p, M, 0, 0, .4, 1.0, 2.1, .12, '#8a5a3a', .02)
    for s in S:
        box(p, G_, s*.5, 0, .66, .05, 2.05, .42, '#ffffff', .01)
        box(p, L_, s*.53, 0, .84, .03, 2.1, .06, AMAR, .005)
        for f in (-.98, .98):
            p.tubo(L_, [(s*.48, f, .45), (s*.48, f, 1.95)], .022, 6, color=BLANCO)
            ruedita(p, s*.4, f*.68, .2, AMAR, L_)
    n = 8
    arco = [(-.62+1.24*i/n, 1.92+.2*sin(pi*i/n)) for i in range(n+1)]
    p.placa(LO, (0, 0, 0), arco+[(x, z-.05) for x, z in arco[::-1]], 2.3, bisel=0, color=CREMA)
    for f, g in ((-.75, 0), (.75, 180)):
        with en(p, 0, f, 0, giro=g):
            box(p, M, 0, .02, .72, .9, .36, .05, '#a9794c', .01)
            box(p, M, 0, -.17, .98, .9, .05, .4, '#a9794c', .01)
            for i, x in enumerate((-.23, .23)):
                gente(p, x, -.02, .25, 0, 'sienta', f'va{g}{i}', .8 if (i+g) % 2 == 0 else .95)
    box(p, L_, 0, -1.12, .4, .1, .3, .06, NEGRO, 0)


def parada(p):
    """Alero de la estación del trencito: 16 m, con el frente hacia la carrilera (+f)."""
    for x in (-7.5, 0, 7.5):
        box(p, M, x, -1.05, 1.9, .18, .18, 3.2, '#7a4a2c', .01)
        p.tubo(M, [(x, -1.05, 2.5), (x, .2, 3.35)], .06, 6, color='#7a4a2c')
    p.moldura(T, (0, 0, 0), [(-1.6, 3.2), (-.4, 3.95), (1.2, 3.3), (1.2, 3.22), (-.4, 3.85), (-1.6, 3.1)], 16.2, color='#a4492f')
    box(p, E_, 0, 1.1, 3.1, 5., .08, .6, VERDE, .02)
    letras(p, 'EL TRENCITO', 0, 1.15, 2.93, .36, '#f2dfa6', .03)
    bombillos(p, [(-7.8+15.6*i/24, 1.2, 3.18) for i in range(25)], .08)
    for x in (-5, 5):
        box(p, M, x, -.9, .75, 2.6, .4, .06, '#a9794c', .01)
        for u in (-1.1, 1.1):
            box(p, E_, x+u, -.9, .52, .06, .34, .44, NEGRO, 0)


# ------------------------------------------------------------------ el avión
def avion(p):
    """Trirreactor parqueado, nariz hacia +f. Se entra por la puerta izquierda, del lado +x."""
    ej, R = 4., 1.7
    perfil = [(-13.6, .28, .95), (-11.6, .72, .72), (-9., 1.24, .38), (-7., 1.56, .12), (-5.6, R, 0), (9.95, R, 0), (10.85, R, 0), (11.6, 1.66, -.02), (12.8, 1.42, -.14), (13.8, 1.05, -.3), (14.5, .62, -.44), (14.85, .28, -.5), (14.95, .02, -.52)]
    n = 16 if p.sencilla else 40
    # La puerta cae entre dos ángulos fijos.
    g0, g1 = atan2(.9, -1.28), atan2(1.55, .62)
    paso = [g0+(g1-g0)*i/4 for i in range(5)] if not p.sencilla else [g0, (g0+g1)/2, g1]
    resto = n-len(paso)+1
    ang = paso+[g1-(2*pi-(g0-g1))*i/resto for i in range(1, resto)]
    est = []
    for (f0, r0, z0), (f1, r1, z1) in zip(perfil, perfil[1:]):
        m = 1 if p.sencilla or f1-f0 < 1.3 else max(1, round((f1-f0)/2.2))
        est += [(f0+(f1-f0)*i/m, r0+(r1-r0)*i/m, z0+(z1-z0)*i/m) for i in range(m)]
    est.append(perfil[-1])
    pt = lambda e, g, k=1.: (e[1]*k*sin(g), e[0], ej+e[2]+e[1]*k*cos(g))
    grupos = {}
    for a, b in zip(est, est[1:]):
        for i in range(len(ang)):
            h0, h1 = ang[i], ang[(i+1) % len(ang)]
            if abs(a[0]-9.95) < .01 and i < len(paso)-1:
                continue
            zc = cos((h0+h1)/2) if i < len(ang)-1 else cos(h0+((h1-h0+pi) % (2*pi)-pi)/2)
            c = ROJO if zc > .3 or a[0] < -9 else BLANCO if zc > -.72 else '#b9bec2'
            grupos.setdefault(c, []).append((pt(a, h0), pt(a, h1), pt(b, h1), pt(b, h0)))
    for c, l in grupos.items():
        p.malla(E_, [q for t in l for q in t], [(4*i+3, 4*i+2, 4*i+1, 4*i) for i in range(len(l))], color=c, suave=40)
    # Cabina por dentro: forro, piso, mamparos y portaequipajes.
    dentro = [e for e in est if -6.7 < e[0] < 11.7]
    l = []
    for a, b in zip(dentro, dentro[1:]):
        for i in range(len(ang)):
            if abs(a[0]-9.95) < .01 and i < len(paso)-1:
                continue
            h0, h1 = ang[i], ang[(i+1) % len(ang)]
            l.append((pt(a, h0, .955), pt(a, h1, .955), pt(b, h1, .955), pt(b, h0, .955)))
    p.malla(L_, [q for t in l for q in t], [(4*i, 4*i+1, 4*i+2, 4*i+3) for i in range(len(l))], color='#e9e3d2', suave=40)
    hacia(p, 0, 2.5, ej)
    box(p, 'juego27', 0, 2.5, 2.69, 2.2, 18.3, .06, '#3f5f86', 0)
    box(p, 'juego27', -.18, 2.5, 2.725, .7, 18.2, .01, '#7a2f2c', 0)
    for f in (-6.65, 11.65):
        p.torno(L_, (0, f-.04, ej), [(.01, 0), (1.62, 0), (1.62, .08), (.01, .08)], 32, cabeceo=90, color='#dcd5c2')
    box(p, E_, -.2, 11.58, 3.66, .74, .04, 1.86, '#8fa0ad', .01)
    for s in S:
        p.caja(L_, (s*.86, 1.7, 4.9), (.56, 15.6, .3), color='#f0ebdc', bisel=.04, ladeo=s*-16)
        box(p, O_, s*.42, 1.7, 5.42, .1, 15.4, .04, '#fff0cf', 0)
        m = 12 if p.sencilla else 31
        for i in range(m):
            f = -5.4+14.6*i/(m-1)
            # Por fuera, el vidrio; por dentro, el marco redondeado a ras del forro y la claridad de la ventanilla.
            g = 1.36
            for k, m_, w, h, c, b in ((1.012, 'juego29', .24, .34, '#ffffff', 0), (.951, L_, .36, .46, '#d6cfbd', .05), (.945, L_, .22, .32, '#cfe7f3', .04)):
                if k > 1 or not p.sencilla:
                    p.caja(m_, (s*R*k*sin(g), f, ej+R*k*cos(g)), (.03 if k > 1 else .014, w, h), color=c, bisel=b, ladeo=s*-12)
    # Parabrisas.
    for x, g in ((-.62, -28), (-.22, -9), (.22, 9), (.62, 28)):
        p.caja('juego29', (x, 13.42-.42*abs(x), ej+.5), (.38, .05, .42), giro=-g, cabeceo=-38, color='#ffffff', bisel=0)
    # Marco y hoja de la puerta, abierta hacia adelante.
    for f in (9.93, 10.87):
        p.tubo(E_, [pt((f, R, 0), g, 1.01) for g in paso], .045, 6, color=GRIS)
    p.caja(E_, (1.95, 11.32, 3.72), (.1, .88, 1.86), color=BLANCO, bisel=.04, giro=8)
    for s in S:
        with en(p, s*1.69, 3.3 if s > 0 else 3.3, 3.62, giro=s*90):
            letras(p, 'AEROVÍAS DEL CÓNDOR', 0, 0, 0, .52, ROJO, .02, lejos=True)
        # Ala: borde de ataque, borde de salida, perfil grueso en la raíz.
        pts = []
        for x, f0, f1, z, h in ((1.2, -4.6, 4., 2.75, .42), (5., -5.4, 1.1, 3.0, .28), (12.4, -8.7, -6.2, 3.35, .1)):
            pts += [(s*x, f1, z), (s*x, f1-(f1-f0)*.3, z+h*.6), (s*x, f0, z), (s*x, f1-(f1-f0)*.3, z-h*.5)]
        cs = [(4*i+j, 4*i+(j+1) % 4, 4*i+4+(j+1) % 4, 4*i+4+j) for i in range(2) for j in range(4)]+[(8, 9, 10, 11)]
        p.malla(E_, pts, [c[::-1] for c in cs] if s < 0 else cs, color='#d3d7d8', suave=30)
        for x in (3.2, 6.2, 9.):
            k = (x-1.2)/11.2
            p.caja(E_, (s*x, -4.9-3.6*k, 2.82+.5*k), (.2, 1.3, .2), color='#c2c7c9', bisel=.04)
        p.caja(O_, (s*12.42, -7.2, 3.36), (.08, .2, .08), color='#ff8a7a' if s > 0 else '#9affb0', bisel=0)
        # Motores de atrás.
        p.torno(E_, (s*2.35, -11.2, 4.75), [(.3, 0), (.42, .3), (.6, 1.2), (.66, 2.6), (.64, 3.7), (.56, 3.8), (.5, 3.6), (.01, 3.3)], 20, cabeceo=90, color=BLANCO, suave=50)
        p.torno(E_, (s*2.35, -8.2, 4.75), [(.665, 0), (.675, .1), (.665, .8)], 20, cabeceo=90, color=ROJO, suave=50)
        box(p, E_, s*1.55, -9.3, 4.75, .9, 1.6, .2, BLANCO, .03)
        # Estabilizador arriba del timón.
        q = [(s*.1, -14.2, 9.6), (s*.1, -12., 9.6), (s*4.6, -15.3, 9.75), (s*4.6, -14.2, 9.75)]
        r = [(a, b, c+.16) for a, b, c in q]
        caras = [(0, 1, 3, 2), (4, 6, 7, 5), (1, 5, 7, 3), (0, 2, 6, 4), (2, 3, 7, 6)]
        p.malla(E_, q+r, [c[::-1] for c in caras] if s > 0 else caras, color='#d3d7d8')
        # Tren principal.
        p.tubo(E_, [(s*2.3, -2., 3.), (s*2.3, -2., .5)], .13, 8, color=GRIS)
        for a in (-.24, .24):
            p.torno(E_, (s*2.3+a-.11, -2., .5), [(.01, 0), (.46, 0), (.5, .05), (.5, .17), (.46, .22), (.01, .22)], 18, ladeo=90, color=NEGRO)
            p.torno(E_, (s*2.3+a-.12, -2., .5), [(.01, 0), (.2, 0), (.2, .24), (.01, .24)], 12, ladeo=90, color=GRIS)
    with en(p, 0, 0, 0, giro=90):
        # Aquí x corre hacia atrás del avión.
        p.placa(E_, (0, 0, 0), [(7., 5.4), (8.4, 5.9), (12., 9.7), (14.4, 9.7), (13.2, 5.6), (12.6, 4.8)], .3, bisel=.04, color=ROJO)
        p.placa(E_, (0, 0, 0), [(10.2, 7.3), (11.1, 8.3), (13.95, 8.3), (13.65, 7.3)], .33, bisel=0, color=AMAR)
    p.torno(E_, (0, -8.6, 5.95), [(.3, -3.4), (.5, -2.6), (.62, -.8), (.66, 0), (.58, .1), (.5, -.1), (.01, -.3)], 20, cabeceo=90, color=ROJO, suave=50)
    p.tubo(E_, [(0, 10.6, 2.6), (0, 10.6, .36)], .1, 8, color=GRIS)
    for a in (-.2, .2):
        p.torno(E_, (a-.08, 10.6, .36), [(.01, 0), (.36, 0), (.36, .16), (.01, .16)], 16, ladeo=90, color=NEGRO)


def asiento(p):
    """Silla de avión; mira hacia +f."""
    p.moldura('juego27', (0, 0, 0), [(.26, .36), (.27, .46), (.1, .46), (-.1, .44), (-.18, .6), (-.26, 1.08), (-.34, 1.1), (-.3, .7), (-.2, .36)], .42, bisel=.03, color='#35557f', suave=50)
    p.moldura('juego27', (0, 0, 0), [(-.2, .92), (-.24, 1.09), (-.27, 1.09), (-.235, .92)], .34, color='#e9e3d2')
    for s in S:
        box(p, E_, s*.235, -.02, .6, .045, .4, .05, GRIS, .01)
        box(p, E_, s*.17, 0, .18, .04, .34, .36, '#4a4c50', 0)


def escalerilla(p):
    """Escalera de aeropuerto: baja hacia +x desde la puerta. Origen en el piso, bajo la puerta."""
    n, L, h = 14, 4.05, 2.72
    for i in range(n):
        x = L-L*(i+.5)/n
        z = h*(i+1)/n
        box(p, H, x, 0, z-.02, L/n+.03, 1.2, .045, '#aab0b3', 0)
        if not p.sencilla:
            box(p, E_, x+L/n/2-.02, 0, z+.005, .03, 1.2, .012, AMAR, 0)
    for s in S:
        with en(p, 0, s*.64, 0):
            p.placa(E_, (0, 0, 0), [(0, h-.3), (0, h+.02), (L, .1), (L, -.02), (L-.3, 0)], .06, bisel=0, color=BLANCO)
        for z in (.5, .95):
            p.tubo(E_, [(0, s*.66, h+z), (L-.1, s*.66, z+.1)], .025, 6, color=ROJO)
        for i in range(6):
            x = L*i/5*.97
            p.tubo(E_, [(x, s*.66, h*(1-i/5)), (x, s*.66, h*(1-i/5)+.97)], .02, 5, color=ROJO)
        p.tubo(E_, [(.35, s*.55, 2.3), (1.3, s*.55, .35)], .05, 6, color=GRIS)
        for x in (.5, 2.6):
            ruedita(p, x, s*.62, .24, GRIS)
    box(p, E_, 1.5, 0, .4, 2.8, 1.1, .14, AZUL, .02)


# ------------------------------------------------------------------ carpa, casetas y mobiliario
def carpa(p):
    """Carpa blanca de dos picos: 18 × 18."""
    m, n = 9., 8 if p.sencilla else 42
    def s(u, v):
        x, f = -m+2*m*u, -m+2*m*v
        a, b = abs(x)/m, abs(f)/m
        X, F = x*(1-.13*(1-b*b)*a*a), f*(1-.13*(1-a*a)*b*b)
        z = 3.3+.25*(a*b)**2+.9*(1-max(a, b)**2)
        for q in S:
            d = hypot(X-q*4, F)
            z += 4.4*exp(-d/2.3)
        return X, F, z
    pts = [s(i/n, j/n) for j in range(n+1) for i in range(n+1)]
    caras = [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(n) for i in range(n)]
    p.malla(LO, pts, caras, color='#f6f3ea', suave=60)
    # Costuras de los paños y ribete del borde.
    for i in range(0, n+1, max(1, n//6)):
        for borde in ((lambda k, i=i: (i/n, k/n)), (lambda k, i=i: (k/n, i/n))):
            if i in (0, n):
                p.tubo(LO, [s(*borde(k)) for k in range(n+1)], .05, 5, color=AMAR)
            else:
                p.tubo(LO, [tuple(c+(.015 if e == 2 else 0) for e, c in enumerate(s(*borde(k)))) for k in range(n+1)], .022, 4, color='#d9d3c2', fino=True)
    for q in S:
        p.tubo(E_, [(q*4, 0, 0), (q*4, 0, 9.)], .13, 10, color=BLANCO)
        p.torno(E_, (q*4, 0, 8.05), [(.5, 0), (.3, .4), (.12, .7)], 12, color=AMAR, suave=50)
        p.malla('tela', [(q*4, 0, 9.), (q*4+.9, .1, 8.8), (q*4, 0, 8.55)], [(0, 1, 2)], color=ROJO)
        for t in S:
            p.tubo(E_, [(q*m, t*m, 0), (q*m*1.0, t*m*1.0, 3.7)], .1, 8, color=BLANCO)
            p.tubo(E_, [(q*m, t*m, 3.6), (q*(m+1.6), t*(m+1.6), .05)], .018, 4, color=GRIS)
    for j in range(5):
        bombillos(p, [(-7+14*i/12, -6+3*j, 3.75+.25*abs(i-6)/6) for i in range(13)], .1)


def mesa(som):
    def hacer(p):
        p.torno(E_, (0, 0, 0), [(.34, 0), (.34, .03), (.05, .06), (.05, .72), (.3, .74), (.62, .75), (.62, .79), (.01, .8)], 20, color=AMAR if som else BLANCO)
        for i in range(4):
            g = pi/2*i+pi/4
            p.torno(E_, (.95*sin(g), .95*cos(g), 0), [(.2, 0), (.03, .04), (.03, .42), (.19, .44), (.19, .48), (.01, .49)], 14, color=ROJO if som else TURQ)
        if not som:
            p.torno(L_, (.2, .1, .8), [(.04, 0), (.05, .14), (.045, .14)], 10, color=ROJO)
            p.torno(L_, (-.15, .22, .8), [(.06, 0), (.085, .12), (.07, .12)], 8, color=BLANCO)
            return
        p.tubo(E_, [(0, 0, .8), (0, 0, 2.6)], .025, 6, color=BLANCO)
        for i in range(8):
            a, b = pi/4*i, pi/4*(i+1)
            q = [(0, 0, 2.7), (1.5*sin(a), 1.5*cos(a), 2.2), (1.5*sin(b), 1.5*cos(b), 2.2)]
            c = ROJO if i % 2 else BLANCO
            p.malla(LO, q+[(x, f, z-.18) for x, f, z in q[1:]], [(0, 1, 2), (1, 3, 4, 2)], color=c)
    return hacer


def peluche(p, x, f, z, c, k=1.):
    with en(p, x, f, z, escala=k):
        for q, r in (((0, 0, 0), (.15, .13, .17)), ((0, .02, .25), (.13, .12, .12)), ((-.1, 0, .36), (.05, .03, .05)), ((.1, 0, .36), (.05, .03, .05)), ((-.17, .06, .04), (.055, .07, .09)), ((.17, .06, .04), (.055, .07, .09)), ((-.09, .12, -.13), (.06, .11, .06)), ((.09, .12, -.13), (.06, .11, .06)))[:2 if p.sencilla else 8]:
            p.torno('tela', q, [(.01*r[0], -r[2]), (r[0]*.75, -r[2]*.66), (r[0], 0), (r[0]*.75, r[2]*.66), (.01*r[0], r[2])], 5 if p.sencilla else 10, escala=(1, r[1]/r[0], 1), color=c, suave=80)
        if not p.sencilla:
            p.torno('tela', (0, .13, .23), [(.06, 0), (.045, .03), (.005, .045)], 10, cabeceo=90, color='#f0e2c8', suave=80)
            for s in S:
                box(p, L_, s*.045, .135, .29, .02, .02, .025, NEGRO, 0)


def caseta(texto, c0, c1, adentro):
    """Caseta de feria de 3,8 × 2,3 m con mostrador, toldo de rayas y letrero de bombillos."""
    def hacer(p):
        w, d = 3.8, 2.3
        box(p, M, 0, 0, .06, w, d, .12, '#8a5a3a', .01)
        box(p, E_, 0, -d/2+.05, 1.5, w, .1, 2.9, c0, .01)
        for s in S:
            box(p, E_, s*(w/2-.05), -.25, 1.5, .1, d-.6, 2.9, c0, .01)
            box(p, E_, s*(w/2-.06), d/2-.06, 1.5, .12, .12, 2.9, BLANCO, .01)
        for i in range(8):
            x = -w/2+w*(i+.5)/8
            box(p, E_, x, d/2-.1, .56, w/8-.01, .08, .98, c0 if i % 2 else BLANCO, .004)
        box(p, M, 0, d/2-.14, 1.08, w, .5, .06, '#a9794c', .01)
        box(p, L_, 0, 0, 2.93, w+.1, d+.1, .1, c0, .01)
        for i in range(10):
            x = -w/2-.1+(w+.2)*(i+.5)/10
            c = c0 if i % 2 else BLANCO
            p.caja(LO, (x, d/2+.42, 2.62), ((w+.2)/10, 1.0, .02), color=c, bisel=0, cabeceo=20)
            p.placa(LO, (x, d/2+.89, 2.44), [(-(w+.2)/20, 0), ((w+.2)/20, 0), ((w+.2)/20, -.14), (0, -.24), (-(w+.2)/20, -.14)], .015, bisel=0, color=c)
        box(p, E_, 0, d/2+.02, 3.32, w-.1, .1, .72, c1, .03)
        letras(p, texto, 0, d/2+.08, 3.16, min(.4, (w-.5)/(len(texto)*.68)), BLANCO if c1 != BLANCO else ROJO, .025)
        bombillos(p, [(-w/2+.1+(w-.2)*i/16, d/2+.1, z) for z in (2.99, 3.65) for i in range(17)], .07)
        box(p, O_, 0, .2, 2.85, 1.8, .2, .04, CALIDA, 0)
        adentro(p, w, d)
    return hacer


def a_crispetas(p, w, d):
    with en(p, -1., .75, 1.11):
        box(p, E_, 0, 0, .08, .72, .5, .16, ROJO, .01)
        for x in (-.34, .34):
            for f in (-.22, .22):
                box(p, E_, x, f, .5, .03, .03, .7, '#d9ab45', 0)
        box(p, E_, 0, 0, .9, .78, .56, .1, ROJO, .02)
        az = Random(1)
        for i in range(10 if p.sencilla else 70):
            p.caja(L_, (az.uniform(-.3, .3), az.uniform(-.18, .18), .2+az.random()**2*.3), (.06, .06, .05), color=az.choice(('#f6edcf', '#f2dfa0', '#fbf6e6')), bisel=0, giro=az.uniform(0, 90))
    for i in range(7):
        x = -.2+.3*i
        p.torno(L_, (x, .8, 1.11), [(.06, 0), (.085, .24), (.08, .24)], 8, color=ROJO if i % 2 else BLANCO)
        p.torno(L_, (x, .8, 1.34), [(.085, 0), (.07, .05), (.01, .08)], 7, color='#f6edcf', suave=80)
    box(p, M, 0, -.85, 1.7, 3.4, .3, .04, '#a9794c', 0)
    for i in range(8):
        p.torno(L_, (-1.5+.42*i, -.85, 1.72), [(.07, 0), (.07, .3), (.05, .34)], 8, color=ARCO[i % 6])


def a_tiro(p, w, d):
    for j in range(3):
        z = 1.2+.55*j
        box(p, M, 0, -.8+.0*j, z-.04, 3.4, .14, .05, '#6b4a30', 0)
        for i in range(7):
            x = -1.4+.47*i
            p.torno(E_, (x, -.78, z+.16), [(.01, 0), (.15, 0), (.15, .02), (.01, .03)], 12, cabeceo=90, color=(ROJO, AMAR, AZUL)[j])
            p.torno(E_, (x, -.75, z+.16), [(.01, 0), (.08, 0), (.08, .01), (.01, .015)], 10, cabeceo=90, color=BLANCO)
    for i in range(5 if p.sencilla else 9):
        k = 4 if p.sencilla else 8
        peluche(p, -1.6+3.2*i/k, .55+.2*(i % 2), 2.35, (ROSA, '#b98a5a', TURQ, AMAR, '#f0e9da')[i % 5], .85)
    for x in (-.8, .2, 1.1):
        p.caja(M, (x, .98, 1.17), (.05, .7, .06), color='#5a3a26', bisel=.01, giro=8)
        p.tubo(E_, [(x-.03, 1.1, 1.2), (x-.08, 1.6, 1.22)], .016, 6, color=NEGRO)


def a_pesca(p, w, d):
    box(p, E_, 0, .2, .95, 3.2, 1.2, .2, AZUL, .03)
    box(p, 'juego29', 0, .2, 1.04, 3.0, 1.05, .03, '#ffffff', 0)
    az = Random(5)
    for i in range(6 if p.sencilla else 14):
        x, f = -1.3+.2*i, .2+az.uniform(-.4, .4)
        with en(p, x, f, 1.06, giro=az.uniform(0, 360)):
            p.torno(L_, (0, 0, .05), [(.01, -.05), (.08, -.02), (.085, .02), (.05, .06), (.01, .07)], 8, color=AMAR, suave=80)
            p.torno(L_, (0, .06, .14), [(.005, -.045), (.045, 0), (.005, .045)], 8, color=AMAR, suave=80)
            box(p, L_, 0, .115, .135, .03, .04, .015, NARANJA, 0)
    for i in range(5):
        peluche(p, -1.5+.75*i, -.8, 2.2, ARCO[i], .9)
    for x in (-1.2, 1.2):
        p.tubo(M, [(x, .9, 1.1), (x*.8, .4, 1.9)], .012, 5, color='#a9794c')


def a_algodon(p, w, d):
    p.torno(E_, (-1.1, .7, 1.11), [(.12, 0), (.16, .15), (.42, .22), (.46, .42), (.44, .42), (.4, .25), (.01, .2)], 20, color='#c9cdce')
    for i in range(6 if p.sencilla else 11):
        x, z = -1.6+.32*i, 1.75+.22*(i % 2)
        c = ('#f2a8c4', '#a9d3ee', '#f7e3a8')[i % 3]
        p.tubo(M, [(x, .95, z-.35), (x, .95, z)], .01, 4, color='#e8d8b8')
        p.torno('tela', (x, .95, z+.12), [(.02, -.18), (.13, -.08), (.16, .04), (.1, .17), (.01, .21)], 7 if p.sencilla else 12, color=c, suave=80)
    for i in range(5):
        p.torno(L_, (.1+.33*i, .75, 1.11), [(.09, 0), (.1, .22), (.06, .26), (.06, .3)], 10, color=ARCO[i])


def a_argollas(p, w, d):
    for j in range(4):
        for i in range(5 if p.sencilla else 9):
            k = 4 if p.sencilla else 8
            x, f, z = -1.5+3*i/k, .35-.34*j, .75+.14*j
            p.torno(L_, (x, f, z), [(.045, 0), (.05, .18), (.018, .26), (.018, .33), (.022, .34)], 8, color=(VERDE, '#7a4a2c', TURQ, ROJO)[(i+j) % 4])
    box(p, M, 0, -.2, .7, 3.4, 1.4, .06, '#8a5a3a', 0)
    for i in range(8):
        x = -1.2+.34*i
        p.tubo(E_, [(x+.08*sin(2*pi*k/10), .95+.08*cos(2*pi*k/10), 1.13+.02*(i % 3)) for k in range(11)], .01, 4, color=ARCO[i % 6])
    for i in range(6):
        peluche(p, -1.5+.6*i, -.82, 2.1, ('#b98a5a', ROSA, AMAR, '#f0e9da', TURQ, ROJO)[i], 1.)


def a_perros(p, w, d):
    box(p, H, -.9, .6, 1.17, 1.3, .55, .12, '#8f979b', .01)
    for i in range(7):
        p.caja(L_, (-1.4+.16*i, .6, 1.26), (.05, .3, .05), color='#a9482c', bisel=.01)
    for i in range(5):
        x = .1+.34*i
        p.caja(L_, (x, .82, 1.15), (.13, .28, .07), color='#dba04e', bisel=.02)
        p.caja(L_, (x, .82, 1.19), (.05, .3, .05), color='#b0482c', bisel=.01)
        p.caja(L_, (x, .82, 1.225), (.02, .24, .02), color=AMAR, bisel=0)
    for i, c in enumerate((ROJO, AMAR, '#f0e9da', VERDE)):
        p.torno(L_, (.35+.16*i, .42, 1.11), [(.04, 0), (.04, .16), (.012, .22)], 8, color=c)
    box(p, E_, 1.2, -.7, 1.1, .8, .6, 2., ROJO, .02)
    box(p, 'juego29', 1.2, -.39, 1.2, .66, .02, 1.5, '#ffffff', 0)
    box(p, L_, -.6, -1.06, 2., 1.8, .03, .9, '#2f3a34', .01)


def a_helados(p, w, d):
    box(p, E_, -.7, .6, 1.25, 1.8, .6, .3, BLANCO, .02)
    for i in range(6):
        for j in range(2):
            p.torno(L_, (-1.4+.28*i, .5+.24*j, 1.4), [(.1, 0), (.08, .05), (.01, .08)], 10, color=('#f2a8c4', '#f7efd8', '#6b4026', '#bfe3c4', AMAR, '#e2583e')[(i+j*3) % 6], suave=80)
    for i in range(5):
        p.torno(L_, (.6+.25*i, .8, 1.11), [(.01, 0), (.05, .16)], 8, color='#dba04e')
        p.torno(L_, (.6+.25*i, .8, 1.3), [(.06, -.03), (.065, .02), (.01, .09)], 8, color=('#f2a8c4', '#6b4026', '#f7efd8')[i % 3], suave=80)
    # El cono gigante del techo.
    p.torno(L_, (1.2, .2, 2.98), [(.05, 0), (.42, 1.25), (.44, 1.27)], 16, color='#d9a050')
    for z, r, c in ((4.45, .5, '#f2a8c4'), (4.95, .4, '#f7efd8'), (5.35, .28, '#6b4026')):
        p.torno(L_, (1.2, .2, z), [(.02, -r*.6), (r*.9, -r*.4), (r, 0), (r*.7, r*.5), (.02, r*.72)], 16, color=c, suave=80)


def muro(p):
    """Ala de la entrada: 17 m de terracota con escalones redondos, taquillas y rombos de color."""
    w, d = 17., 3.4
    box(p, 'estuco', 0, 0, 2.3, w, d, 4.6, TERRA, .04)
    box(p, K, 0, 0, .2, w+.1, d+.1, .5, '#8f887b', .02)
    box(p, 'estuco', 0, 0, 4.66, w+.3, d+.3, .2, TERRA_H, .03)
    for x, a, h in ((0, 9.4, 1.0), (0, 5.4, 1.9)):
        box(p, 'estuco', x, .15, 4.7+h/2, a, d-.5, h, TERRA if h < 1.5 else '#d6a37c', .05)
        box(p, 'estuco', x, .15, 4.7+h+.05, a+.2, d-.3, .14, TERRA_H, .02)
    for i, x in enumerate((-5.6, -2.8, 2.8, 5.6)):
        box(p, E_, x, d/2+.02, 1.75, 1.5, .1, 1.4, (AZUL, TURQ)[i % 2], .02)
        box(p, 'juego29', x, d/2+.08, 1.85, 1.24, .03, 1.1, '#ffffff', 0)
        box(p, K, x, d/2+.22, 1.06, 1.7, .5, .08, '#cfc8b9', .015)
        for k in range(6):
            p.caja(LO, (x-.72+.29*k, d/2+.48, 2.66), (.29, .95, .02), color=AMAR if k % 2 else BLANCO, bisel=0, cabeceo=22)
        box(p, O_, x, d/2+.3, 2.54, .8, .12, .04, CALIDA, 0)
    # Puerta de servicio de dos hojas, con tableros, manijas y marco.
    box(p, K, 0, d/2+.03, 1.62, 1.86, .12, 2.54, '#cfc8b9', .02)
    for s in S:
        box(p, M, s*.39, d/2+.08, 1.48, .76, .08, 2.2, '#6a4630', .01)
        for z, h in ((.86, .66), (1.62, .56), (2.24, .42)):
            box(p, M, s*.39, d/2+.12, z, .54, .03, h, '#7d563c', .012)
        p.tubo(E_, [(s*.08, d/2+.16, 1.3), (s*.08, d/2+.19, 1.45), (s*.08, d/2+.16, 1.6)], .018, 6, color='#d9ab45', fino=True)
    box(p, K, 0, d/2+.14, .42, 1.9, .5, .06, '#a8a195', .01)
    for i in range(9):
        x = -7.4+14.8*i/8
        with en(p, x, d/2+.02, 3.85):
            p.placa(E_, (0, 0, 0), [(0, -.42), (.3, 0), (0, .42), (-.3, 0)], .06, bisel=0, color=ARCO[i % 6])
    for s in S:
        for x, r in ((-1.5, .34), (0, .5), (1.5, .34)):
            p.torno(E_, (x, s*(d/2-.06)+(.0 if s > 0 else 0), 5.75), [(.01, 0), (r, 0), (r*.9, .06), (.01, .1)], 16, cabeceo=90 if s > 0 else -90, color=ARCO[int(x+2) % 6])
    bombillos(p, [(-w/2+w*i/40, d/2+.18, 4.62) for i in range(41)], .09, (CALIDA, '#ffc08a'))


def portico(p):
    """Letrero de la entrada sobre los torniquetes: 12 m de luz."""
    for s in S:
        p.torno(E_, (s*6.1, 0, 0), [(.5, 0), (.5, .4), (.34, .5), (.3, 5.6), (.5, 5.8), (.5, 6.), (.3, 6.1), (.24, 8.6), (.42, 8.8), (.3, 9.2), (.01, 9.9)], 18, color=AZUL, suave=40)
        for k in range(5):
            p.torno(E_, (s*6.1, 0, .9+.95*k), [(.345, 0), (.37, .04), (.345, .34)], 18, color=AMAR if k % 2 else ROJO)
        p.malla('tela', [(s*6.1, 0, 10.9), (s*6.1+1.1, .15, 10.6), (s*6.1, 0, 10.2)], [(0, 1, 2)], color=ROJO)
        p.tubo(E_, [(s*6.1, 0, 9.8), (s*6.1, 0, 10.95)], .03, 5, color=BLANCO)
    n = 24
    arriba = [(-5.7+11.4*i/n, 7.9+1.15*sin(pi*i/n)) for i in range(n+1)]
    abajo = [(5.7-11.4*i/n, 5.75+.5*sin(pi*i/n)) for i in range(n+1)]
    p.placa(E_, (0, -.18, 0), arriba+abajo, .36, bisel=.03, color='#264f8c')
    p.placa(E_, (0, -.21, 0), [(x*.965, z-.14) for x, z in arriba]+[(x*.965, z+.14) for x, z in abajo], .42, bisel=0, color=AZUL)
    for s in S:
        with en(p, 0, s*.22, 0, giro=0 if s > 0 else 180):
            letras(p, 'SALITRE', 0, 0, 7.42, .92, AMAR, .07, lejos=True)
            letras(p, 'MÁGICO', 0, 0, 6.42, .86, BLANCO, .07, lejos=True)
            for x, k in ((-4.5, .5), (4.5, .5), (-3.9, .28), (3.9, .28)):
                with en(p, x, .02, 7.2 if k > .4 else 6.5):
                    p.placa(E_, (0, 0, 0), [((k if i % 2 == 0 else k*.42)*sin(pi*i/5), (k if i % 2 == 0 else k*.42)*cos(pi*i/5)) for i in range(10)], .08, bisel=0, color=AMAR)
            bombillos(p, [(x*.99, .02, z-.04) for x, z in arriba]+[(x*.99, .02, z+.05) for x, z in abajo], .12)


def torniquete(p):
    box(p, E_, 0, 0, .5, .5, 1.3, 1., '#c9cdce', .04)
    box(p, E_, 0, 0, 1.03, .56, 1.36, .08, AZUL, .02)
    for i in range(3):
        g = 2*pi*i/3+.5
        p.tubo(E_, [(.27, .0, .78), (.27+.1+.55*abs(cos(g*.5)), .2*sin(g), .78+.34*cos(g))], .025, 6, color=GRIS)
    box(p, O_, 0, .66, .85, .2, .03, .1, '#a8ffb8', 0)


def reja(p):
    """Tramo de 2,5 m de reja de parque."""
    w = 2.5
    box(p, K, 0, 0, .14, w, .26, .32, '#9a9486', .015)
    for z in (.42, 2.1):
        box(p, E_, 0, 0, z, w, .05, .06, VERDE, 0)
    n = 9 if p.sencilla else 18
    for i in range(n):
        x = -w/2+w*(i+.5)/n
        p.tubo(E_, [(x, 0, .3), (x, 0, 2.3)], .014 if not p.sencilla else .022, 4, color=VERDE)
    box(p, E_, -w/2, 0, 1.25, .1, .1, 2.3, VERDE, .01)
    p.torno(E_, (-w/2, 0, 2.38), [(.07, 0), (.08, .06), (.01, .14)], 8, color=AMAR)


def valla(p):
    """Tramo de 2 m de la baranda de las filas."""
    for z in (.5, .82, 1.12):
        p.tubo(E_, [(-1, 0, z), (1, 0, z)], .024, 6, color='#ffffff' if z > 1 else '#dfe2e2')
    for x in (-1, 0):
        p.tubo(E_, [(x, 0, 0), (x, 0, 1.12)], .03, 6, color='#dfe2e2')
    box(p, E_, 0, .03, .66, 1.1, .015, .2, AMAR, 0, fino=True)


def globos(p):
    az = Random(2)
    p.tubo(M, [(0, 0, 0), (0, 0, 1.5)], .03, 6, color='#8a5a3a')
    p.torno(M, (0, 0, 0), [(.3, 0), (.26, .12), (.01, .16)], 12, color='#8a5a3a')
    for i in range(10 if p.sencilla else 20):
        g, r, z = i*2.4, .12+.62*(i/20)**.5, 2.5+.62*az.random()+(.5 if i < 6 else 0)
        x, f = r*sin(g), r*cos(g)
        p.torno(E_, (x, f, z), [(.01, -.2), (.1, -.12), (.155, .02), (.13, .13), (.06, .19), (.01, .2)], 8 if p.sencilla else 14, color=ARCO[i % 6], suave=80)
        p.tubo(L_, [(0, 0, 1.45), (x*.7, f*.7, z-.5), (x, f, z-.2)], .004, 3, color=BLANCO, fino=True)


def farola(p):
    p.torno(E_, (0, 0, 0), [(.16, 0), (.15, .4), (.08, .5), (.06, 3.9), (.1, 4.)], 12, color=AZUL)
    for s in S:
        p.tubo(E_, [(0, 0, 3.7), (s*.35, 0, 3.95), (s*.6, 0, 3.8)], .03, 6, color=AZUL)
        p.torno(O_, (s*.6, 0, 3.55), [(.01, -.17), (.14, -.1), (.17, .02), (.1, .15), (.03, .2)], 12, color='#ffe9c0', suave=80)
    p.torno(E_, (0, 0, 4.), [(.1, 0), (.05, .15), (.01, .4)], 10, color=AMAR)
    for s in S:
        p.malla('tela', [(s*.07, 0, 3.3), (s*.55, .02, 3.3), (s*.55, .02, 2.5), (s*.31, .02, 2.3), (s*.07, 0, 2.5)], [(0, 1, 2, 3, 4)], color=ROJO if s > 0 else AMAR)


def guirnalda(p):
    """Diez metros de bombillos y banderines entre dos postes."""
    n = 10 if p.sencilla else 26
    z = lambda u: -1.1*(1-(2*u-1)**2)
    q = [(-5+10*i/n, 0, z(i/n)) for i in range(n+1)]
    p.tubo(E_, q, .012, 3, color=NEGRO)
    bombillos(p, [(x, 0, h-.07) for x, _, h in q[1:-1]], .09, (CALIDA, '#ffc08a', '#ffe9c0'))
    for i in range(n-1):
        x, _, h = q[i+1]
        x += 5/n
        p.malla('tela', [(x-.13, 0, h-.02), (x+.13, 0, h-.02), (x, .01, h-.36)], [(0, 1, 2)], color=ARCO[i % 6])


def banca(p):
    for s in S:
        for pts in ([(s*.78, .22, .0), (s*.78, .2, .42), (s*.78, -.24, .42), (s*.78, -.3, .9)], [(s*.78, -.3, 0), (s*.78, -.2, .42)], [(s*.78, .24, .42), (s*.78, .24, .66), (s*.78, -.26, .68)]):
            p.tubo(E_, pts, .024, 6, color=AZUL)
    for i in range(4):
        box(p, M, 0, -.16+.11*i, .44, 1.85, .09, .04, '#b07a45', .006)
    for i in range(3):
        p.caja(M, (0, -.24-.02*i, .56+.12*i), (1.85, .035, .1), color='#b07a45', bisel=.006, cabeceo=-8)


PARTS = dict(rueda=rueda, patas=patas, cabina=cabina, carro=carro, frente=lambda p: carro(p, True), embarque=embarque, voladoras=voladoras, base=base, silla=silla, silla_v=lambda p: silla(p, True), carrusel=carrusel, caballo=caballo(False), caballo_n=caballo(True), horca=horca, barco=barco, pabellon=pabellon, chocon=chocon, chocon_v=lambda p: chocon(p, True), loco=loco, vagon=vagon, parada=parada,
             avion=avion, asiento=asiento, escalerilla=escalerilla, carpa=carpa, mesa=mesa(False), sombrilla=mesa(True), crispetas=caseta('CRISPETAS', ROJO, '#8a2a24', a_crispetas), tiro=caseta('TIRO AL BLANCO', AZUL, '#1f4474', a_tiro), pesca=caseta('PESCA MILAGROSA', TURQ, '#1f6e70', a_pesca), algodon=caseta('ALGODÓN DE AZÚCAR', ROSA, '#a8456a', a_algodon), argollas=caseta('ARGOLLAS', NARANJA, '#a8521c', a_argollas), perros=caseta('PERROS CALIENTES', AMAR, ROJO, a_perros), helados=caseta('HELADOS', '#8fc4dc', AZUL, a_helados),
             muro=muro, portico=portico, torniquete=torniquete, reja=reja, valla=valla, globos=globos, farola=farola, guirnalda=guirnalda, banca=banca)
SIN_PISO = tuple(n for n in PARTS if n not in ('muro', 'mesa', 'sombrilla', 'banca', 'base', 'torniquete'))
LIMITES = {n: (26000, 3600) for n in PARTS} | dict(vagon=(20000, 2400), cabina=(14000, 1400),rueda=(60000, 9000), avion=(40000, 7000), barco=(60000, 6000), carro=(18000, 1600), frente=(18000, 1800), carrusel=(26000, 6000), voladoras=(26000, 6000), pabellon=(26000, 6000), muro=(20000, 4000), portico=(26000, 4000), reja=(900, 200))
ALCANCE = {n: .9 for n in PARTS} | dict(rueda=1.2, patas=1.2, avion=1., caballo=.4, caballo_n=.4, cabina=.5, carro=.4, frente=.4, silla=.4, chocon=.4, asiento=.3, reja=.4, valla=.4)
