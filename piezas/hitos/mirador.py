"""Mirador de aviones: letrero, catalejos, tablero de siluetas, cometas, mantas, sillas de camping, trípode y manga de viento.

Las cometas tienen el origen en el nudo de los hilos y la cara hacia -f; cuelgan de la cola hacia +f.
"""
from math import cos, pi, sin
from random import Random

from justicia import letras
from naves import en
from salitre import box
from sitio import *

NAME, PREFIX, PITCH, PESO = 'mirador', 'mir_', (90, 90), 3_000_000
L_, E_, G_, O_, LO, M_ = 'liso', 'esmalte', 'juego30', 'luz', 'juego27', 'madera'
BLANCO, ROJO, AZUL, AMAR, VERDE, NARANJA, LILA = '#f3f1e8', '#cf3f35', '#2f63b0', '#f2bf35', '#3c9a62', '#ee7d2f', '#8a5fb8'
PALO, PALO2, FIERRO = '#b98a5c', '#99703f', '#4a5157'


def silueta(p, x, f, z, k, c, hondo=.02, tipo=0):
    """Un avión visto desde abajo, con la nariz hacia arriba."""
    ancho = (.07, .09, .06)[tipo]
    cuerpo = [(0, 1.), (ancho*.7, .9), (ancho, .7), (ancho, -.6), (ancho*.4, -.95), (-ancho*.4, -.95), (-ancho, -.6), (-ancho, .7), (-ancho*.7, .9)]
    p.placa(L_, (x, f, z), [(a*k, b*k) for a, b in cuerpo], hondo, bisel=0, color=c)
    flecha = (.42, .3, .05)[tipo]
    for s in S:
        ala = [(s*ancho*.8, .25), (s*.95, .25-flecha-.02), (s*.95, .25-flecha-.14), (s*ancho*.8, -.12)]
        cola = [(s*ancho*.5, -.62), (s*.36, -.82), (s*.36, -.92), (s*ancho*.5, -.86)]
        for q in (ala, cola):
            p.placa(L_, (x, f, z), [(a*k, b*k) for a, b in (q if s > 0 else q[::-1])], hondo, bisel=0, color=c)
        for d in ((.36,), (.3, .58), (.42,))[tipo]:
            p.caja(L_, (x+s*d*k, f, z+(.2-d*flecha)*k), (.09*k, hondo, .2*k), color=c, bisel=0)


def letrero(p):
    """Aviso pintado a mano sobre tablones, con dos parales."""
    for s in S:
        p.caja(L_, (s*3.5, -.1, 1.7), (.16, .16, 3.4), color=PALO2, bisel=.01)
        p.caja(L_, (s*3.5, .25, .5), (.1, .8, .1), color=PALO2, bisel=.01, cabeceo=35)
    for i in range(5):
        p.caja(L_, (0, 0, 1.55+.38*i), (7.6-(.1 if i % 2 else 0), .06, .36), color=('#2c6f9e', '#2f78a8', '#2a6a97', '#3280b0', '#2c729f')[i], bisel=.008)
    letras(p, 'MIRADOR DE AVIONES', .5, .045, 2.57, .35, BLANCO, .025, lejos=True)
    letras(p, 'TRAIGA MANTA Y CUIDE EL PASTO', .5, .045, 1.78, .2, AMAR, .02)
    silueta(p, -3., .05, 2.35, .62, AMAR, .03)
    for i in range(3):
        p.caja(L_, (-3.3+.3*i, .05, 1.52), (.06, .02, .2+.1*(i == 1)), color=BLANCO, bisel=0)


def tablero(p):
    """Para reconocerlos desde abajo: tres siluetas y su nombre."""
    for s in S:
        p.caja(L_, (s*1.25, 0, 1.1), (.1, .1, 2.2), color=PALO2, bisel=.01)
    p.caja(L_, (0, .02, 1.52), (2.9, .06, 1.34), color='#20353f', bisel=.01)
    for s in S:
        p.caja(L_, (0, .05, 1.52+s*.66), (2.96, .07, .06), color=PALO, bisel=.006)
        p.caja(L_, (s*1.46, .05, 1.52), (.06, .07, 1.34), color=PALO, bisel=.006)
    letras(p, '¿CUÁL ES ESE?', 0, .06, 1.95, .15, AMAR, .012)
    for i, n in enumerate(('DE DOS MOTORES', 'DE CUATRO', 'DE HÉLICE')):
        x = -.95+.95*i
        silueta(p, x, .06, 1.5, .33, BLANCO, .014, i)
        letras(p, n, x, .06, 1.02, .068, '#a9c4cf', .008)


def catalejo(p):
    """De moneda: dos tubos sobre una columna. Mira hacia +f."""
    p.torno(E_, (0, 0, 0), [(.2, 0), (.2, .04), (.08, .1), (.06, .5), (.06, 1.05), (.11, 1.1), (.11, 1.16), (.01, 1.17)], 8 if p.sencilla else 20, color='#33566b')
    p.caja(E_, (0, 0, 1.2), (.1, .12, .12), color='#33566b', bisel=.01)
    p.caja(E_, (0, -.02, 1.36), (.34, .34, .24), color='#3f6f89', bisel=.05)
    for s in S:
        p.tubo(E_, [(s*.085, .1, 1.38), (s*.085, .36, 1.385)], .07, 8 if p.sencilla else 16, color='#3f6f89')
        p.tubo('juego29', [(s*.085, .355, 1.385), (s*.085, .368, 1.385)], .056, 8 if p.sencilla else 16, color='#ffffff')
        p.tubo(L_, [(s*.045, -.18, 1.38), (s*.045, -.27, 1.38)], .032, 6 if p.sencilla else 12, color='#22262a')
    p.caja(L_, (.175, -.04, 1.36), (.02, .1, .1), color=AMAR, bisel=.004)


def manta(c0, c1, cosas):
    """Manta de cuadros con lo que se trajo de la casa."""
    def hacer(p):
        n = 3 if p.sencilla else 7
        for i in range(n):
            for j in range(n):
                p.caja(LO, (-.9+1.8*(i+.5)/n, -.75+1.5*(j+.5)/n, .022+.008*((i*3+j*5) % 4)/3), (1.8/n+.004, 1.5/n+.004, .02), color=c0 if (i+j) % 2 else c1, bisel=0)
        if cosas == 'canasto':
            p.caja(L_, (.45, .3, .15), (.44, .3, .24), color='#b5854b', bisel=.03)
            p.tubo(L_, [(.45, .3+.15*cos(pi*i/6), .26+.2*sin(pi*i/6)) for i in range(7)], .014, 6, color='#96693a')
            p.caja(LO, (.45, .3, .29), (.36, .22, .05), color=ROJO, bisel=.02)
        else:
            p.caja(E_, (.5, .25, .2), (.5, .32, .34), color='#3a78b8', bisel=.03)
            p.caja(E_, (.5, .25, .4), (.52, .34, .07), color=BLANCO, bisel=.02)
        p.torno(E_, (.05, .42, .03), [(.05, 0), (.05, .22), (.035, .25), (.035, .3), (.01, .31)], 8 if p.sencilla else 14, color=VERDE)
        for i, (x, f) in enumerate(((.12, .1), (-.1, .3))):
            p.torno(L_, (x, f, .03), [(.03, 0), (.038, .09), (.032, .09), (.028, .02)], 8 if p.sencilla else 12, color=BLANCO)
        p.torno(L_, (-.35, -.3, .03), [(.05, 0), (.13, .02), (.13, .025)], 8 if p.sencilla else 16, color=BLANCO)
        az = Random(len(c0)+ord(c0[2]))
        for i in range(5):
            p.caja(L_, (-.35+az.uniform(-.07, .07), -.3+az.uniform(-.07, .07), .07), (.06, .05, .04), color=az.choice(('#e2b45c', '#d99a45', '#c9803a')), bisel=.012, giro=az.uniform(0, 90))
    return hacer


def silla(p):
    """Silla plegable de lona."""
    for s in S:
        p.tubo(G_, [(s*.27, -.24, 0), (s*.27, .22, .44)], .013, 6, color='#c9ced1')
        p.tubo(G_, [(s*.27, .24, 0), (s*.27, -.2, .44), (s*.27, -.34, .95)], .013, 6, color='#c9ced1')
        p.caja(L_, (s*.29, -.02, .64), (.05, .44, .03), color='#2b2f33', bisel=.008)
        p.tubo(G_, [(s*.29, .17, .44), (s*.29, .17, .63)], .01, 6, color='#c9ced1')
    p.malla(LO, [(-.26, .22, .44), (.26, .22, .44), (.26, 0, .4), (-.26, 0, .4), (.26, -.2, .43), (-.26, -.2, .43)], [(0, 1, 2, 3), (3, 2, 4, 5)], color='#ffffff', suave=60)
    p.malla(LO, [(-.26, .215, .425), (.26, .215, .425), (.26, 0, .385), (-.26, 0, .385), (.26, -.195, .415), (-.26, -.195, .415)], [(3, 2, 1, 0), (5, 4, 2, 3)], color='#ffffff', suave=60)
    p.caja(LO, (0, -.285, .74), (.52, .015, .4), color='#ffffff', bisel=0, cabeceo=-15)


def tripode(p):
    """Cámara con teleobjetivo, hacia +f."""
    for g in (0, 120, 240):
        a = g*pi/180
        p.tubo(G_, [(.02*sin(a), .02*cos(a), 1.3), (.42*sin(a), .42*cos(a), 0)], .014, 6, color='#3a3f44')
    p.tubo(G_, [(0, 0, 1.2), (0, 0, 1.46)], .018, 8, color='#3a3f44')
    p.caja(L_, (0, 0, 1.49), (.08, .12, .04), color='#1f2225', bisel=.006)
    p.caja(L_, (0, -.08, 1.58), (.15, .1, .11), color='#1f2225', bisel=.014)
    p.caja(L_, (0, -.08, 1.65), (.06, .08, .05), color='#1f2225', bisel=.012)
    p.torno(L_, (0, 0, 0), [(.01, 0), (.012, .001)], 6, color='#1f2225')
    with en(p, 0, -.03, 1.58, cabeceo=-90):
        p.torno(L_, (0, 0, 0), [(.045, 0), (.05, .12), (.062, .2), (.075, .34), (.085, .36), (.085, .46), (.078, .46), (.07, .42), (.01, .41)], 8 if p.sencilla else 18, color='#e9e7df')


def manga(p):
    """Manga de viento en su mástil: el viento la lleva hacia +x."""
    p.torno(E_, (0, 0, 0), [(.16, 0), (.16, .1), (.055, .12), (.04, 6.2), (.01, 6.25)], 8 if p.sencilla else 14, color=BLANCO)
    n = 8 if p.sencilla else 16
    est = [(.12+.48*i, .34-.032*i, -.018*i*i) for i in range(6)]
    for i, ((x0, r0, z0), (x1, r1, z1)) in enumerate(zip(est, est[1:])):
        q = [(x, r*cos(2*pi*j/n), 5.95+z+r*sin(2*pi*j/n)) for x, r, z in ((x0, r0, z0), (x1, r1, z1)) for j in range(n)]
        cs = [(j, (j+1) % n, n+(j+1) % n, n+j) for j in range(n)]
        p.malla(LO, q, cs, color=NARANJA if i % 2 == 0 else BLANCO, suave=60)
        p.malla(LO, [(x, f*.985, 5.95+(z-5.95)*.99) for x, f, z in q], [c[::-1] for c in cs], color='#b85a1c' if i % 2 == 0 else '#c9c6bb', suave=60)
    p.tubo(E_, [(.12, .34*cos(2*pi*j/12), 5.95+.34*sin(2*pi*j/12)) for j in range(13)], .014, 5, color=FIERRO)
    p.tubo(E_, [(0, 0, 5.95), (.12, .33, 5.95)], .012, 5, color=FIERRO)
    p.tubo(E_, [(0, 0, 5.95), (.12, -.33, 5.95)], .012, 5, color=FIERRO)


def cometa(lados, tonos, cola, k=1.):
    """Papel sobre palos de caña, con fleco y cola de trapos."""
    def hacer(p):
        if lados == 4:
            pts = [(0, .85), (.62, .2), (0, -.85), (-.62, .2)]
        else:
            pts = [(.8*sin(2*pi*(i+.5)/lados), .8*cos(2*pi*(i+.5)/lados)) for i in range(lados)]
        pts = [(x*k, z*k) for x, z in pts]
        # La vela va echada hacia atrás, como cuando agarra viento.
        P = lambda x, z, d=0.: (x, -.34*k+z*.42+d-abs(x)*.1, .5*k+z*.9)
        n = len(pts)
        for i in range(n):
            a, b = pts[i], pts[(i+1) % n]
            medio = ((a[0]+b[0])*.25, (a[1]+b[1])*.25)
            c0, c1 = tonos[i % len(tonos)], tonos[(i+1) % len(tonos)]
            for c, t in ((c0, [(0, 0), a, medio]), (c1, [a, b, medio]), (c0, [(0, 0), medio, b])):
                p.malla(LO, [P(*q) for q in t], [(0, 1, 2)], color=c)
                p.malla(LO, [P(q[0], q[1], .006) for q in t], [(2, 1, 0)], color=c)
            p.tubo(L_, [P(*a, .01), P(0, 0, .01)], .012*k, 5, color=PALO)
            if not p.sencilla:
                for j in range(5):
                    u = (j+.5)/5
                    x, z = a[0]+(b[0]-a[0])*u, a[1]+(b[1]-a[1])*u
                    r = 1.13
                    q = [P(x-.03, z), P(x+.03, z), P(x*r, z*r, .03)]
                    p.malla(LO, q, [(0, 1, 2)], color=tonos[(i+j) % len(tonos)])
                    p.malla(LO, q, [(2, 1, 0)], color=tonos[(i+j) % len(tonos)])
        for q in (pts[0], pts[n//2], pts[n//3]):
            p.tubo(L_, [P(*q), (0, 0, 0)], .005, 4, color='#e9e4d4')
        bajo = min(pts, key=lambda q: q[1])
        x0, f0, z0 = P(*bajo)
        m = 6 if p.sencilla else 14
        tira = [(x0+.16*k*sin(i*.9), f0+.19*k*i, z0-.17*k*i-.004*i*i) for i in range(m)]
        p.tubo(LO, tira, .012, 4, color='#e9e4d4')
        for i, (x, f, z) in enumerate(tira[1:]):
            for s in S:
                q = [(x, f, z), (x+s*.16*k, f, z+.07*k), (x+s*.16*k, f, z-.07*k)]
                p.malla(LO, q, [(0, 1, 2)], color=cola[i % len(cola)])
                p.malla(LO, q, [(2, 1, 0)], color=cola[i % len(cola)])
    return hacer


PARTS = dict(letrero=letrero, tablero=tablero, catalejo=catalejo, manta_a=manta('#c8453c', '#f0ead9', 'canasto'), manta_b=manta('#3f7f8c', '#e9dfc2', 'nevera'), manta_c=manta('#e0a63a', '#7a3d5c', 'canasto'), silla=silla, tripode=tripode, manga=manga,
             cometa_a=cometa(6, (ROJO, AMAR), (AZUL, BLANCO), 1.15), cometa_b=cometa(4, (AZUL, BLANCO, VERDE, AMAR), (ROJO, AMAR), 1.2), cometa_c=cometa(8, (LILA, NARANJA, '#35a3a8', BLANCO), (LILA, NARANJA), 1.25))
SIN_PISO = ('cometa_a', 'cometa_b', 'cometa_c', 'letrero')
LIMITES = {n: (16000, 3200) for n in PARTS} | dict(letrero=(40000, 9000), tablero=(40000, 3600))
ALCANCE = {n: .6 for n in PARTS} | dict(letrero=.9, manga=.9, cometa_a=1.2, cometa_b=1.2, cometa_c=1.2)
