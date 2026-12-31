"""Museo del Oro: cofre de mármol que vuela sobre un vestíbulo de vidrio, escalera que se angosta, salas oscuras de vitrinas encendidas y el cuarto redondo de la Ofrenda.

`x` corre hacia la derecha de quien llega del parque, `f` hacia el parque y `z` se cuenta desde el piso del vestíbulo. Las medidas son las de `src/mundo/museo-oro.ts`.
Las vitrinas, urnas y muebles se hacen sobre su propio origen: la espalda en `f = 0` y el piso en `z = 0`.
"""
from math import asin, atan2, cos, degrees, hypot, pi, radians, sin
from random import Random

from albanil import lienzo, tapia
from cantera import silleria
from muros import lado
from orfebre import *
from orfebre import AU
from quinta import letrero
from sitio import *
from taller import V as punto_, hexa
from mathutils import Matrix

NAME, PREFIX, PITCH = 'museo', 'oro_', (60, 60)
I, E_, R_, T_ = 'liso', 'liso', 'liso', 'tela'
CUBO, ALTO, LLEGA = (-22, 14, -44, 0, 4.7, 21.6), 4.76, -26.1
MARMOL, PESOS_M = ('#fbf8f1', '#f4efe5', '#ebe5d8', '#fffdf8', '#efe9dd', '#e2dacb'), (8, 7, 4, 6, 5, 2)
GRANITO, PESOS_G = ('#7b7368', '#6d665c', '#898075', '#625b52'), (6, 6, 3, 3)
PIEDRA_, PESOS_P = ('#dccdb0', '#d2c1a1', '#e4d7bd', '#c8b694'), (6, 6, 4, 3)
BRONCE, NEGRO, HUESO_, CARBON = '#4a3a2a', '#1d1b1b', '#f3eee4', '#2b2827'
LUZ_, TIBIA = '#ffe2b0', '#ffc878'
PIEZAS_ = ('cubo', 'anexo', 'vestibulo', 'escalera', 'salas', 'ofrenda', 'cafe')
VITRINAS_ = ('taller', 'discos', 'zinu', 'calima', 'quimbaya', 'tolima', 'tairona', 'aves', 'tunjos', 'caracoles')
URNAS_ = ('mascara', 'casco', 'ceramica', 'murcielago', 'balsa')
LIMITES = {**dict(cubo=(62000, 9000), anexo=(34000, 5000), vestibulo=(30000, 4000), escalera=(26000, 3000), salas=(40000, 5000), ofrenda=(160000, 14000), cafe=(22000, 3000), poporo=(14000, 900), mostrador=(13000, 1200), tienda=(26000, 1200), alacena=(12000, 1200), cacique=(16000, 900), vuelo=(42000, 4000)),
           **{f'v_{n}': (34000, 2600) for n in VITRINAS_}, **{f'u_{n}': (22000, 1500) for n in URNAS_}}
SIN_PISO = (*PIEZAS_, 'vuelo', 'poporo')
ALCANCE = dict(cubo=1.4, anexo=1.3, vestibulo=1.1, escalera=1.4, salas=1.3, ofrenda=1.1, cafe=1.1)
PESO = 30_000_000

angosta = lambda f: 3.7+(2.5-3.7)*(-16.5-f)/(-16.5-LLEGA)


def pared(p, hacia, en, a, b, z0, z1, vanos=(), c=HUESO_, m=E_, g=.12):
    """Cara interior de un cuarto. `vanos` van en la coordenada que corre: (centro, z, ancho, alto)."""
    g_, k = {'x+': (90, -1), 'x-': (-90, 1), 'f+': (0, 1), 'f-': (180, -1)}[hacia]
    p.mover(*((en, 0) if hacia[0] == 'x' else (0, en)), 0, giro=g_)
    u, v = sorted((a*k, b*k))
    corte = z0+3.4 if z1-z0 > 6 else z1  # En los muros altos la sombra de las puertas no debe subir hasta el techo.
    tapia(p, m, u, v, z0, corte, g, [(x*k, *r) for x, *r in vanos], c)
    if corte < z1:
        tapia(p, m, u, v, corte, z1, g, (), c)
    return k


def entablado(p, x0, x1, f0, f1, z, paso=.3, tonos=('#cdc4b5', '#c2b8a8', '#d6cdbf', '#b9ae9d'), m=R_, semilla=0, largo=3.4):
    """Cielo raso con la huella de las tablas de la formaleta, que corren hacia el parque."""
    if p.sencilla:
        p.malla(m, [(x0, f0, z), (x1, f0, z), (x1, f1, z), (x0, f1, z)], [(0, 1, 2, 3)], color=tonos[0])
        return
    r = Random(f'tabla{semilla}')
    n, pts, caras, tinta = round((x1-x0)/paso), [], [], []
    for i in range(n):
        a, b = x0+(x1-x0)*i/n, x0+(x1-x0)*(i+1)/n
        f, h = f0, r.choice((0, .006, .012))
        while f < f1-.01:
            w = min(f1, f+largo*r.uniform(.7, 1.3))
            if f1-w < .6:
                w = f1
            o = len(pts)
            pts += [(a, f, z+h), (b, f, z+h), (b, w, z+h), (a, w, z+h), (a, f, z+.05), (a, w, z+.05), (b, f, z+.05), (b, w, z+.05)]
            caras += [(o, o+1, o+2, o+3), (o, o+3, o+5, o+4), (o+1, o+6, o+7, o+2)]
            v = r.uniform(.93, 1.05)
            t = tuple(min(1, q*v) for q in hexa(r.choice(tonos)))
            tinta += [t]*3
            f, h = w, r.choice((0, .006, .012))
    p.malla(m, pts, caras, color=tinta, suave=10)


def foco(p, x, f, z, r=.09, c=LUZ_):
    """Ojo de luz metido en el cielo raso."""
    p.torno(L, (x, f, z-.012), [(r*1.35, .02), (r*1.35, 0), (r, 0), (r, .02)], 14, color=CARBON, fino=True, tapas=False)
    p.torno('lumbre', (x, f, z-.004), [(r, 0), (0, .001)], 6 if p.sencilla else 12, color=c)


def aplaca(p, cual, x0, x1, f0, f1, z0, z1, vanos=(), tonos=MARMOL, pesos=PESOS_M, largo=1.2, alto=.62, bisel=9., semilla=0, fondo='#a59c8c', g=.5):
    """Una cara forrada en losas: abajo con la junta hundida, arriba con la raya."""
    a, b = lado(p, cual, x0, x1, f0, f1)
    r = .3 if p.sencilla else .06
    tapia(p, K, a+r, b-r, z0, z1, g-r, vanos, fondo, -r)
    corte = max(z0, min(z1, z0+round((bisel-z0)/alto)*alto)) if bisel > z0 else z0
    if corte > z0:
        silleria(p, a, b, z0, corte, 0, vanos, largo, alto, semilla, tonos, pesos, junta=.008, plana=False)
    if corte < z1:
        silleria(p, a, b, corte, z1, 0, vanos, largo, alto, semilla+1, tonos, pesos, junta=.008, plana=True)
    return a, b


def cubo(p):
    """El cofre: mármol blanco en losas, la ventana corrida del parque, la ranura que lo separa del cuerpo de servicios y la terraza con su claraboya."""
    x0, x1, f0, f1, z0, z1 = CUBO
    m = -30.6
    cinta = (-4, 8., 32.6, 2.55)
    aplaca(p, 'frente', x0, x1, m, f1, z0, z1, [cinta], semilla=1)
    # La ventana corrida va metida, con las jambas en chaflán y la cortina plisada detrás del vidrio.
    x, z, w, h = cinta
    e, y = .9, -.95
    pts = [(x-w/2, 0, z), (x+w/2, 0, z), (x+w/2, 0, z+h), (x-w/2, 0, z+h), (x-w/2+e, y, z+.05), (x+w/2-e, y, z+.05), (x+w/2-e, y, z+h-.05), (x-w/2+e, y, z+h-.05)]
    p.malla(K, pts, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], color='#e6dfd1', suave=10)
    n = 11
    v = (w-2*e)/n
    for i in range(n):
        lienzo(p, V, x-w/2+e+v*(i+.5), z+.05, v-.05, h-.1, False, y+.02, '#aab6ba')
    if not p.sencilla:
        for i in range(n+1):
            box(p, I, x-w/2+e+v*i, y+.07, z+h/2, .06, .12, h-.1, BRONCE, 0)
        for q in (z+.08, z+h-.08):
            box(p, I, x, y+.07, q, w-2*e, .12, .07, BRONCE, 0)
    aplaca(p, 'izq', x0, x1, m, f1, z0, z1, semilla=3)
    aplaca(p, 'der', x0, x1, m, f1, z0, z1, semilla=5)
    # Ranura en sombra, y detrás el cuerpo de servicios, más alto y un paso adentro.
    p.mover()
    box(p, R_, x0+1.6, (m-31.6)/2, 13, .3, 1.2, 20, '#5d5850', 0)
    s0, s1, zt = -21.8, 14, 23.
    ventanas = [(f, z, 2., .75) for z in (9.2, 12.6, 16, 19.4) for f in (-34.4, -37.8, -41.2)]
    aplaca(p, 'izq', s0, s1, f0, -31.6, 4.7, zt, ventanas, semilla=7, largo=1.4, g=.32)
    for f, z, w_, h_ in ventanas:
        lienzo(p, V, f, z, w_, h_, False, -.2, '#8f9aa0')
        if not p.sencilla:
            frame(p, I, f, -.14, z, w_, h_, .06, .1, BRONCE, 0)
    puerta = [(-8.1, ALTO, 2.4, 2.5)]
    atras = [(-x_, z, 2., .75) for z in (9.2, 12.6, 16, 19.4) for x_ in (-17, -11, -5, 1, 7, 11)]
    aplaca(p, 'atras', s0, s1, f0, -31.6, 3.4, zt, puerta+atras, semilla=9, largo=1.4)
    for f, z, w_, h_ in atras:
        lienzo(p, V, f, z, w_, h_, False, -.3, '#8f9aa0')
    if not p.sencilla:
        frame(p, I, -8.1, .02, ALTO, 2.5, 2.55, .09, .16, BRONCE, .01)
        box(p, R_, -8.1, .7, ALTO+2.75, 3.6, 1.4, .16, '#c9c0b0', .02)
        letrero(p, 'SALIDA', -8.1, .02, ALTO+2.98, .2, CARBON)
    aplaca(p, 'der', s0, s1, f0, -31.6, 13., zt, semilla=11, largo=1.4)
    a, b = lado(p, 'frente', s0, s1, f0, -31.6)
    silleria(p, a, b, z1-1, zt, 0, (), 1.4, .62, 12, MARMOL, PESOS_M, plana=True)
    # Zócalo de granito, metido bajo el vuelo del mármol, con la loma subiéndole por delante.
    aplaca(p, 'izq', -21.4, 14, f0, -16.5, .6, 4.72, tonos=GRANITO, pesos=PESOS_G, largo=1.7, alto=.82, semilla=13, fondo='#4b463f')
    aplaca(p, 'frente', -22, -17, -20, -16.5, -.4, 4.72, tonos=GRANITO, pesos=PESOS_G, largo=1.7, alto=.82, semilla=14, fondo='#4b463f')
    p.mover()
    # Terraza: antepecho por dentro, placa, claraboya de la sala blanca y máquinas.
    for q0, q1, r0, r1, z in ((x0, x1, m, f1, z1), (s0, s1, f0, -31.6, zt)):
        box(p, R_, (q0+q1)/2, (r0+r1)/2, z-.75, q1-q0-.8, r1-r0-.8, .14, '#c9c3b6', 0)
        for a_, b_, c_, d_ in ((q0+.25, r0, q0+.25, r1), (q1-.25, r0, q1-.25, r1), (q0, r0+.25, q1, r0+.25), (q0, r1-.25, q1, r1-.25)):
            box(p, K, (a_+c_)/2, (b_+d_)/2, z-.3, max(.5, abs(c_-a_)), max(.5, abs(d_-b_)), .66, '#e2dbcc', 0 if p.sencilla else .02)
    box(p, E_, -4, -24, z1+.1, 8.4, 13., 1.7, '#ded6c8', .03)
    for i in range(3 if p.sencilla else 13):
        k = 3 if p.sencilla else 13
        f = -30.2+12.4*(i+.5)/k
        box(p, V, -4, f, z1+1.02, 7.6, 12.4/k-.1, .1, '#b9c9cf', 0)
    if not p.sencilla:
        for x, f, w, d, h in ((6, -8, 3, 2, 1.3), (6, -12, 3, 2, 1.3), (-15, -6, 4.4, 3, 1.1), (-15.6, -38, 5, 3.6, 2.2), (5, -37, 4, 3, 1.5), (9.6, -40.6, 2, 2, 1)):
            z = z1-.68 if f > -31 else zt-.68
            box(p, 'lamina', x, f, z+h/2, w, d, h, '#b8b7b0', .03)
            box(p, I, x, f, z+h+.04, w*.7, d*.7, .08, '#5b5a56', .01)
        for a_, b_ in (((-12.8, -6), (-4, -6)), ((-4, -6), (-4, -17.4)), ((6, -14), (6, -20))):
            p.tubo('lamina', [(a_[0], a_[1], z1-.4), (b_[0], b_[1], z1-.4)], .16, 8, color='#c2c0b8')
    # Cielo raso de concreto entablado, el mismo por fuera y por dentro del vidrio.
    entablado(p, x0+.02, x1-.02, -16.5, -.5, z0, semilla=1)
    box(p, K, -4, -.26, z0+.06, x1-x0-.04, .5, .13, '#e2dbcc', 0)
    for x in (-19.5, -14.4, -9.3, .4, 5.5, 10.6):
        for f in (-2.5, -7.6, -11.8, -14.9):
            if x > -18 or f > -13:
                foco(p, x, f, z0)
    for x in (-5.4, -2.6):
        for f in (-2.5, -7.6, -11.8, -14.9):
            foco(p, x, f, z0)


def anexo(p):
    """La ampliación: piedra dorada, el café con su vitrina a la plaza y las ranuras de las oficinas."""
    x0, x1, f0, f1, z1 = 17.6, 27, -44, -3, 14.6
    vitrina, alta = (22.3, .5, 7.8, 3.5), [(22.3, z, 7., .5) for z in (6.2, 8.2, 10.2, 12.2)]
    aplaca(p, 'frente', x0, x1, f0, f1, -.3, z1, [vitrina, *alta], PIEDRA_, PESOS_P, 1.5, .74, 5., 21, '#a08e6e', g=.25)
    for x, z, w, h in alta:
        lienzo(p, V, x, z, w, h, False, -.2, '#9fb0b5')
        if not p.sencilla:
            for i in range(1, 6):
                box(p, I, x-w/2+w*i/6, -.26, z+h/2, .05, .1, h, BRONCE, 0)
    if not p.sencilla:
        x, z, w, h = vitrina
        frame(p, I, x, -.12, z, w, h, .09, .16, BRONCE, .008)
        for i in (1, 2, 3):
            box(p, I, x-w/2+w*i/4, -.12, z+h/2, .07, .14, h-.18, BRONCE, 0)
        box(p, K, x, .06, z-.05, w+.3, .5, .1, '#e6dcc6', .012)
        for i in range(8):
            box(p, 'esmalte', x-w/2+w*(i+.5)/8, .62, z+h+.32, w/8-.02, 1.4, .05, '#b98a3c' if i % 2 else '#efe4cb', .004, cabeceo=12)
        letrero(p, 'CAFÉ', x, .01, z+h+.55, .42, BRONCE, .03)
    r = Random('ranuras')
    ran = [(-f, z, .55, 2.3) for z in (4.9, 8.2, 11.4) for f in [-7.5-2.35*i for i in range(15)] if r.random() < .8]
    bajas = [(6.8, .9, 2.6, 2.7), (10.6, .9, 2.6, 2.7), (14.4, .9, 2.6, 2.7)]
    aplaca(p, 'der', x0, x1, f0, f1, -.3, z1, ran+bajas, PIEDRA_, PESOS_P, 1.5, .74, 5., 23, '#a08e6e', g=.25)
    for x, z, w, h in ran:
        lienzo(p, V, x, z, w, h, False, -.2, '#9fb0b5')
        if not p.sencilla:
            box(p, I, x+w/2-.03, .1, z+h/2, .05, .42, h, BRONCE, 0)
    if not p.sencilla:
        for x, z, w, h in bajas:
            frame(p, I, x, -.12, z, w, h, .08, .16, BRONCE, .008)
    at = [(-x, z, 1.6, 1.1) for z in (6.4, 9.4, 12.) for x in (19.8, 22.3, 24.8)]
    aplaca(p, 'atras', x0, x1, f0, f1, 3., z1, at, PIEDRA_, PESOS_P, 1.5, .74, 5., 25, '#a08e6e')
    for x, z, w, h in at:
        lienzo(p, V, x, z, w, h, False, -.2, '#9fb0b5')
    # El costado que mira al cofre: abajo la entrada al café, arriba el patio de vidrio.
    aplaca(p, 'izq', x0, x1, f0, f1, -.05, z1, [(-10.8, 0, 2.8, 2.7)], PIEDRA_, PESOS_P, 1.5, .74, 5., 27, '#a08e6e', g=.16)
    if not p.sencilla:
        frame(p, I, -10.8, .02, -.05, 2.86, 2.78, .08, .3, BRONCE, .008)
        letrero(p, 'CAFÉ', -10.8, .02, 2.95, .26, BRONCE, .02)
    p.mover()
    box(p, R_, (x0+x1)/2, (f0+f1)/2, z1-.6, x1-x0-.7, f1-f0-.7, .14, '#c9c3b6', 0)
    for a_, b_, c_, d_ in ((x0+.2, f0, x0+.2, f1), (x1-.2, f0, x1-.2, f1), (x0, f0+.2, x1, f0+.2), (x0, f1-.2, x1, f1-.2)):
        box(p, K, (a_+c_)/2, (b_+d_)/2, z1-.2, max(.4, abs(c_-a_)), max(.4, abs(d_-b_)), .46, '#ddd0b6', 0 if p.sencilla else .02)
    # Techo y espalda del patio de vidrio.
    n = 4 if p.sencilla else 14
    for i in range(n):
        f = -5.2-38.4*(i+.5)/n
        box(p, V, 15.8, f, 13.1, 3.4, 38.4/n-.12, .08, '#b9c9cf', 0)
        if not p.sencilla:
            box(p, I, 15.8, f+19.2/n, 13.0, 3.6, .1, .24, BRONCE, 0)
    box(p, K, 15.8, -43.8, 8.2, 3.6, .3, 10, '#d9d1c2', 0)


def vestibulo(p):
    """Marcos del vidrio, dintel blanco con el nombre, zócalo que acompaña la loma, columnas y el muro del fondo con el pórtico de la escalera."""
    f1 = -5
    xs = [-17, -14.2, -11.4, -8.6, -5.95, -2.05, .7, 3.4, 6.1, 8.8, 11.5, 14.2, 17.5]
    for x in xs:
        alto = 13. if x > 14 else 4.7
        box(p, I, x, f1, alto/2, .08, .16, alto, BRONCE, 0 if p.sencilla else .008)
    for a, b in zip(xs, xs[1:]):
        if a == -5.95:
            continue
        box(p, K, (a+b)/2, f1+.05, .13, b-a-.08, .42, .3, '#efe9dc', .015)
        box(p, I, (a+b)/2, f1, .31, b-a-.08, .12, .06, BRONCE, 0)
    box(p, E_, .25, f1+.02, 2.86, 34.5, .24, .26, HUESO_, .012)
    if not p.sencilla:
        for z in (5.4, 8, 10.6, 12.9):
            box(p, I, 15.85, f1, z, 3.3, .12, .1, BRONCE, 0)
    # Pórtico de la entrada.
    box(p, E_, -4, f1+.14, 3.2, 4.7, .62, .95, '#fbf8f1', .02)
    if not p.sencilla:
        letrero(p, 'MUSEO DEL ORO', -4, f1+.46, 3.2, .34, '#8a6a2c', .03)
        letrero(p, 'BACATÁ', -4, f1+.46, 2.86, .17, '#8a6a2c', .02)
        for x in (-5, -4, -3):
            foco(p, x, f1+.1, 2.72, .07)
        for s in S:  # Hojas abiertas hacia adentro.
            x = -4+s*1.95
            for f, w in ((f1-.05, .07), (f1-1.3, .07)):
                box(p, I, x, f, 1.3, .06, w, 2.6, BRONCE, .006)
            for z in (.08, 2.56):
                box(p, I, x, f1-.68, z, .06, 1.25, .12, BRONCE, .006)
            rail(p, L, (x-s*.09, f1-1.16, .8), (x-s*.09, f1-1.16, 1.7), .04, '#c79a4a', 8)
            for z in (.86, 1.64):
                rail(p, L, (x, f1-1.16, z), (x-s*.09, f1-1.16, z), .022, '#c79a4a', 6)
    # Costado de la calle 16: zócalo de mármol que sube con la loma.
    zoc = lambda f: .34+(-5-f)*.098
    n = 4 if p.sencilla else 9
    for i in range(n):
        a, b = -16.5+11.5*i/n, -16.5+11.5*(i+1)/n-(0 if p.sencilla else .012)
        pts = [(x, f, z) for x in (-17.22, -16.84) for f, z in ((a, -.5), (b, -.5), (b, zoc(b)), (a, zoc(a)))]
        p.malla(K, pts, [(0, 1, 2, 3), (4, 7, 6, 5), (3, 2, 6, 7), (0, 4, 5, 1), (1, 5, 6, 2), (0, 3, 7, 4)], color=('#f1ebdf', '#e7dfd0', '#ded5c5')[i % 3], bisel=.012, suave=20)
    for i in range(5):
        f = -16.4+11.4*i/4
        box(p, I, -17, f, (zoc(f)+4.7)/2, .16, .08, 4.7-zoc(f), BRONCE, 0)
    # Columnas de concreto a la vista, con la huella de los listones.
    for x, f in ((-13, -9.5), (6, -9.5), (14.4, -9.5)):
        if p.sencilla:
            p.torno(R_, (x, f, 0), [(.4, 0), (.4, 4.7 if x < 14 else 13)], 8, color='#cfc6b7')
            continue
        n, h = 22, (4.7 if x < 14 else 13)
        pts = [(x+r*cos(a), f+r*sin(a), z) for z in (0, h) for i in range(n) for r, a in ((.4, 2*pi*(i+.06)/n), (.4, 2*pi*(i+.94)/n), (.385, 2*pi*(i+1)/n))]
        k = 3*n
        p.malla(R_, pts, [(j, (j+1) % k, k+(j+1) % k, k+j) for j in range(k)], color='#efe8da', suave=14)
        p.torno(L, (x, f, 0), [(.45, 0), (.45, .1), (.41, .12)], 24, color=BRONCE)
    # Muro del fondo: losas grandes de mármol y el pórtico oscuro.
    p.mover(0, -16.5, 0)
    for a, b in ((-17, -7.7), (-.3, 14)):
        silleria(p, a, b, 0, 4.7, 0, (), 1.9, 1.17, 31, MARMOL, PESOS_M, junta=.006, plana=False)
    silleria(p, 14, 17.6, 0, 13, 0, (), 1.9, 1.17, 32, MARMOL, PESOS_M, junta=.006, plana=False)
    for s in S:
        box(p, L, -4+s*3.62, .06, 2.35, .26, .5, 4.7, BRONCE, .012)
    box(p, L, -4, .06, 4.52, 7.4, .5, .36, BRONCE, .012)
    letrero(p, 'TAQUILLA', 9.6, .012, 3.1, .3, BRONCE, .02)
    letrero(p, 'TIENDA', -13, .012, 3.1, .3, BRONCE, .02)
    letrero(p, 'SALAS', -4, .32, 4.4, .22, '#e9c67a', .015)
    p.mover()


def escalera(p):
    """Peldaños de mármol que se angostan hacia arriba, muros blancos, pasamanos de tabla y la sala blanca con su claraboya."""
    E, h, a = 28, .3, .17
    f = -16.5
    for i in range(1, E+1):
        if i == 15:
            f -= 1.2
        f0, z = f-h, i*a
        w0, w1 = angosta(f), angosta(f0)
        hondo = 1.5 if i == 14 else h
        w2 = angosta(f-hondo)
        t = MARMOL[(0, 3, 1, 0, 4)[i % 5]]
        pts = [(-4-w0, f, z-a), (-4+w0, f, z-a), (-4+w0, f, z-.035), (-4-w0, f, z-.035), (-4-w0, f+.03, z-.035), (-4+w0, f+.03, z-.035), (-4+w0, f+.03, z), (-4-w0, f+.03, z), (-4+w2, f-hondo, z), (-4-w2, f-hondo, z)]
        p.malla(L, pts, [(0, 1, 2, 3), (3, 2, 5, 4), (4, 5, 6, 7), (7, 6, 8, 9)], color=t, suave=10)
        f = f0
    z1 = 17.6
    for s in S:
        # Muro oblicuo, de la boca a la llegada; arriba dobla hacia la sala blanca.
        a_, b_ = (-4+s*3.7, -16.5), (-4+s*2.5, LLEGA)
        n = 1 if p.sencilla else 8
        for i in range(n):
            u, v = i/n, (i+1)/n
            x0, f0, x1, f1 = a_[0]+(b_[0]-a_[0])*u, a_[1]+(b_[1]-a_[1])*u, a_[0]+(b_[0]-a_[0])*v, a_[1]+(b_[1]-a_[1])*v
            for z0, zt in (((-.1, z1),) if p.sencilla else ((-.1, 4.), (4., 8.), (8., 12.6), (12.6, z1))):
                p.malla(E_, [(x0, f0, z0), (x1, f1, z0), (x1, f1, zt), (x0, f0, zt)], [(0, 1, 2, 3)], color=HUESO_, corrido=False)
        p.malla(E_, [(b_[0], LLEGA, ALTO), (-4+s*4, LLEGA, ALTO), (-4+s*4, LLEGA, z1), (b_[0], LLEGA, z1)], [(0, 1, 2, 3)], color=HUESO_, corrido=False)
        # Pasamanos: tabla oscura sobre apoyos, quebrada en el descanso.
        hitos = [(-16.3, 0.), (-16.5-14*h, 14*a), (-16.5-14*h-1.2, 14*a), (LLEGA-.1, 28*a)]
        for (fa, za), (fb, zb) in zip(hitos, hitos[1:]):
            xa, xb = -4+s*(angosta(fa)-.1), -4+s*(angosta(fb)-.1)
            pts = [(x+s*g, q, z+k) for x, q, z in ((xa, fa, za), (xb, fb, zb)) for g, k in ((-.03, .8), (.03, .8), (.03, 1.), (-.03, 1.))]
            p.malla(M, pts, [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], color='#7a5236', bisel=.008, suave=20)
            if not p.sencilla:
                for u in (.15, .5, .85):
                    x, q, z = xa+(xb-xa)*u, fa+(fb-fa)*u, za+(zb-za)*u+.88
                    rail(p, I, (x, q, z), (x+s*.1, q, z), .03, NEGRO)
    # Frente alto, sobre el dintel.
    pared(p, 'f-', -16.5, -7.7, -.3, 4.4, z1)
    # Sala blanca.
    paso = [(-29, ALTO, 2.4, 2.6)]
    pared(p, 'x+', -8, -31.2, LLEGA, ALTO, z1, paso)
    pared(p, 'x-', 0, -31.2, LLEGA, ALTO, z1, paso)
    pared(p, 'f+', -31.2, -8, 0, ALTO, z1, [(-4, ALTO+.75, 1.9, 2.2)])
    # Nicho del poporo, forrado en oscuro.
    for q0, q1, q2 in (((-4.95, 0), (-4.95, -.42), 0), ((-4.95, -.42), (-3.05, -.42), 0), ((-3.05, -.42), (-3.05, 0), 0)):
        z = ALTO+.75
        p.malla(T_, [(q0[0], q0[1], z), (q1[0], q1[1], z), (q1[0], q1[1], z+2.2), (q0[0], q0[1], z+2.2)], [(0, 1, 2, 3)], color='#6b2f24')
    box(p, L, -4, -.21, ALTO+.72, 1.9, .42, .06, NEGRO, 0)
    box(p, L, -4, -.21, ALTO+2.98, 1.9, .42, .06, NEGRO, 0)
    if not p.sencilla:
        box(p, 'lumbre', -4, -.1, ALTO+2.94, 1.6, .06, .03, LUZ_, 0)
        frame(p, I, -4, .01, ALTO+.7, 2., 2.3, .05, .05, BRONCE, .006)
        letrero(p, 'POPORO QUIMBAYA', -4, .002, ALTO+.4, .13, '#5a4a36', .008)
        # Texto del muro, en renglones de letra chica.
        r = Random('muro')
        for j in range(7):
            x = -7.1
            while x < -5.6-r.random()*.3:
                w = r.uniform(.05, .2)
                box(p, L, x+w/2, .004, ALTO+2.5-.13*j, w, .006, .035, '#8d8474', 0)
                x += w+.04
    p.mover()
    for x, s, txt in ((-8, 1, 'EL TRABAJO DE LOS METALES'), (0, -1, 'LA BALSA')):
        p.mover(x, 0, 0, giro=90*s)
        letrero(p, txt, 29*s, .002, ALTO+2.85, .2, '#8a6a2c', .012)
        if not p.sencilla:
            frame(p, I, 29*s, .03, ALTO-.02, 2.46, 2.66, .05, .2, BRONCE, .006)
    p.mover()
    # Claraboya: vigas de concreto y el cielo detrás.
    n = 4 if p.sencilla else 15
    for i in range(n):
        q = -31.2+14.7*(i+.5)/n
        box(p, R_, -4, q, z1+.1, 8, .16, .7, '#d8d0c2', 0)
    box(p, 'vitral', -4, -23.9, z1+.62, 8, 14.8, .06, '#cfe0ee', 0)
    for x in (-8.1, .1):
        box(p, E_, x, -23.85, z1+.3, .2, 14.7, .8, HUESO_, 0)


def sala(p, x0, x1, f0, f1, tono, techo='#26221f', **vanos):
    """Cuarto oscuro: muros de color, zócalo, cielo negro con rieles de luz."""
    z0, z1 = ALTO, ALTO+4.4
    for hacia, en, a, b in (('x+', x0, f0, f1), ('x-', x1, f0, f1), ('f+', f0, x0, x1), ('f-', f1, x0, x1)):
        w = vanos.get(hacia.replace('+', 'a').replace('-', 'b'), ())
        k = pared(p, hacia, en, a, b, z0, z1, w, tono)
        if not p.sencilla:
            cortes = sorted((c*k-d/2, c*k+d/2) for c, _, d, _ in w)
            u, v = sorted((a*k, b*k))
            for q0, q1 in zip([u]+[c[1] for c in cortes], [c[0] for c in cortes]+[v]):
                if q1-q0 > .05:
                    box(p, L, (q0+q1)/2, .012, z0+.07, q1-q0, .03, .14, NEGRO, 0)
            for c, z, d, h in w:
                frame(p, I, c*k, .0, z-.03, d+.02, h+.04, .05, .26, BRONCE, .006)
    p.mover()
    p.malla(E_, [(x0, f0, z1), (x1, f0, z1), (x1, f1, z1), (x0, f1, z1)], [(0, 1, 2, 3)], color=techo)
    if p.sencilla:
        return
    for x in (x0+2.4, (x0+x1)/2, x1-2.4):
        box(p, I, x, (f0+f1)/2, z1-.16, .05, f1-f0-1, .05, NEGRO, 0)
        for i in range(5):
            f = f0+1.6+(f1-f0-3.2)*i/4
            s = 1 if x > (x0+x1)/2+.1 else -1 if x < (x0+x1)/2-.1 else 0
            p.tubo(L, [(x, f, z1-.17), (x, f, z1-.27)], .018, 6, color=NEGRO)
            p.tubo(L, [(x-s*.05, f, z1-.24), (x+s*.1, f, z1-.42)], .055, 10, color='#38332f')
            p.tubo('lumbre', [(x+s*.1, f, z1-.42), (x+s*.104, f, z1-.425)], .045, 8, color=LUZ_)


def montanas(p, x0, x1, z0):
    """Mural de la laguna: capas de cerros recortados, el sol y su reflejo, en el muro del frente de la sala de la balsa."""
    if p.sencilla:
        return
    r = Random('laguna')
    n = 26
    p.torno('lumbre', (0, .02, z0+2.35), [(.42, 0), (0, .004)], 26, cabeceo=90, color='#f0b457')
    for j, (c, base, alto) in enumerate((('#6fa09a', 1.5, 1.1), ('#4b8482', 1.35, .85), ('#33686a', 1.2, .6), ('#21494c', 1.05, .4))):
        a, b = r.uniform(0, 6), r.uniform(0, 6)
        borde = [(x0+(x1-x0)*i/n, z0+base+alto*(.45+.3*sin(i*.45+a)+.2*sin(i*1.1+b)+.05*r.random())) for i in range(n+1)]
        p.placa(L, (0, .012+.018*j, 0), [(x0, z0+.75), *borde, (x1, z0+.75)][::-1], .016, color=c, bisel=0)
    p.placa(L, (0, .09, 0), [(x0, z0+.2), (x1, z0+.2), (x1, z0+1.), (x0, z0+1.)], .012, color='#2f7a7c', bisel=0)
    for i in range(16):
        z, w = z0+.94-.044*i, .5+.9*abs(sin(i*1.7))
        box(p, 'lumbre' if i < 12 else L, .25*sin(i*2.3), .106, z, w*(1-i/22), .006, .014, '#d99a45', 0)


def petroglifos(p, x0, x1, z0, z1, c, semilla=0, m=L):
    """Espirales, ranas y soles de los pictogramas de la sabana, en línea delgada."""
    if p.sencilla:
        return
    r = Random(f'roca{semilla}')
    n = max(1, round((x1-x0)/1.15))
    for i in range(n):
        x, z, k = x0+(x1-x0)*(i+.5)/n+r.uniform(-.1, .1), r.uniform(z0, z1), r.uniform(.26, .4)
        t = (i+semilla) % 4
        if t == 0:
            lineas = [[(k*(.08+.92*j/30)*cos(j*.62), k*(.08+.92*j/30)*sin(j*.62)) for j in range(31)]]
        elif t == 1:
            lineas = [[(k*.5*cos(2*pi*j/18), k*.5*sin(2*pi*j/18)) for j in range(19)], *[[(k*.6*cos(2*pi*j/10), k*.6*sin(2*pi*j/10)), (k*cos(2*pi*j/10), k*sin(2*pi*j/10))] for j in range(10)]]
        elif t == 2:
            lineas = [[(0, k), (k*.35, k*.4), (0, -k*.3), (-k*.35, k*.4), (0, k)], *[[(s*k*.25, k*.55), (s*k*.75, k*.9), (s*k*.95, k*.55)] for s in S], *[[(s*k*.12, -k*.1), (s*k*.75, -k*.3), (s*k*.55, -k*.8)] for s in S]]
        else:
            lineas = [[(-k+2*k*j/8, k*(.35 if j % 2 else -.05)+q) for j in range(9)] for q in (-.16, 0, .16)]
        for w in lineas:
            p.tubo(m, [(x+u, .006, z+v) for u, v in w], .013, 4, color=c)


def salas(p):
    """Las cuatro salas, cada una con su color, y los umbrales entre ellas."""
    F0, M0, M1, F1 = -43.4, -30.8, -30.4, -17.3
    paso, cruce = (-29, ALTO, 2.4, 2.6), lambda x: (x, ALTO, 2.4, 2.6)
    sala(p, -21.4, -10.4, M1, F1, '#7a5140', xb=[paso], fa=[cruce(-19.4)])
    sala(p, -21.4, -10.4, F0, M0, '#8a5a2e', xb=[(-37.5, ALTO, 2.4, 2.6)], fb=[cruce(-19.4)])
    sala(p, 2.4, 13.4, F0, M0, '#33476b', xa=[(-37.5, ALTO, 2.4, 2.6)], fb=[cruce(11.4)], fa=[(8.1, ALTO, 2.4, 2.5)])
    sala(p, 2.4, 13.4, M1, F1, '#2c5552', xa=[paso], fa=[cruce(11.4)])
    # Umbrales gruesos, en oscuro.
    for (x0, x1, f0, f1) in ((-10.4, -8, -30.2, -27.8), (0, 2.4, -30.2, -27.8), (-20.6, -18.2, M0, M1), (10.2, 12.6, M0, M1), (6.9, 9.3, -44, F0)):
        z = ALTO+2.6
        largo = x1-x0 > 2.39 and f1-f0 < 1
        for i in range(2):
            if largo:
                q = (x0, x1)[i]
                pts = [(q, f0, ALTO), (q, f1, ALTO), (q, f1, z), (q, f0, z)]
            else:
                q = (f0, f1)[i]
                pts = [(x0, q, ALTO), (x1, q, ALTO), (x1, q, z), (x0, q, z)]
            p.malla(E_, pts, [(0, 1, 2, 3)], color='#3b322b')
        p.malla(E_, [(x0, f0, z), (x1, f0, z), (x1, f1, z), (x0, f1, z)], [(0, 1, 2, 3)], color='#2a2420')
    p.mover(0, M0, 0, giro=180)
    letrero(p, 'LA GENTE Y EL ORO', 14.6, .002, ALTO+3.5, .26, '#e6bf73', .012)
    letrero(p, 'COSMOLOGÍA Y SIMBOLISMO', -6, .002, ALTO+3.5, .26, '#e6bf73', .012)
    p.mover(7.9, F1, 0, giro=180)
    montanas(p, -5.4, 5.4, ALTO)
    p.mover(0, M1, 0)
    petroglifos(p, -17.4, -10.8, ALTO+1.2, ALTO+3, '#e2b98a', 1)
    letrero(p, 'EL TRABAJO DE LOS METALES', -14.2, .002, ALTO+3.6, .2, '#e6bf73', .012)
    petroglifos(p, 3, 9.6, ALTO+1.2, ALTO+3, '#9fc7bd', 2)
    p.mover(0, M0, 0, giro=180)
    petroglifos(p, 11, 17.6, ALTO+1.2, ALTO+2.9, '#e9c48f', 3)
    petroglifos(p, -9.4, -3, ALTO+1.2, ALTO+2.9, '#9db4e0', 0)
    p.mover(13.4, 0, 0, giro=-90)
    petroglifos(p, -29.6, -27.6, ALTO+1.4, ALTO+2.6, '#9fc7bd', 5)
    p.mover()


def ofrenda(p):
    """Cuarto redondo: cientos de piezas detrás del vidrio y una laguna de ofrendas en el centro. Cada una guarda el turno en que se enciende."""
    X, F, R, B, z = -4, -37.5, 5.3, 5.8, ALTO
    p.mover(X, F, 0)
    a0 = asin(1.2/R)
    arcos = [(a0, pi-a0), (pi+a0, 2*pi-a0)]
    n = 6 if p.sencilla else 24
    negro, vino = '#251a12', '#3a1a12'
    for a, b in arcos:
        q = lambda r, i: (r*cos(a+(b-a)*i/n), r*sin(a+(b-a)*i/n))
        for r0, r1, z0, z1, c, m in ((R, R, 0, .62, negro, L), (R, B, .62, .62, vino, T_), (B, B, .62, 3.6, vino, T_), (B, R, 3.6, 3.6, negro, L), (R, R, 3.6, 4.5, negro, L)):
            p.malla(m, [(*q(r, i), z+h) for r, h in ((r0, z0), (r1, z1)) for i in range(n+1)], [(i, i+1, n+2+i, n+1+i) for i in range(n)], color=c, suave=40, corrido=False)
        # Aristas del vidrio y filo de cobre arriba y abajo.
        for i in range(0, n+1, max(1, n//6)):
            x, f = q(R, i)
            p.tubo(L, [(x, f, z+.62), (x, f, z+3.6)], .014, 5, color='#6f6256')
        for h in (.62, 3.6):
            p.tubo(L, [(*q(R, i), z+h) for i in range(n+1)], .02, 5, color='#8a5a34')
        for s, e in ((a, 1), (b, -1)):
            x, f = R*cos(s), R*sin(s)
            p.malla(L, [(x, f, z), (B*1.12*cos(s), f, z), (B*1.12*cos(s), f, z+4.5), (x, f, z+4.5)], [(0, 1, 2, 3)], color=negro)
    for s in (0, 1):  # Dinteles de las dos bocas y su paso hacia las salas.
        for i in range(4):
            t0, t1 = s*pi-a0+2*a0*i/4, s*pi-a0+2*a0*(i+1)/4
            p.malla(L, [(R*cos(t0), R*sin(t0), z+2.6), (R*cos(t1), R*sin(t1), z+2.6), (R*cos(t1), R*sin(t1), z+4.5), (R*cos(t0), R*sin(t0), z+4.5)], [(0, 1, 2, 3)], color=negro)
        u, v = (5.1, 6.4) if s == 0 else (-6.4, -5.1)
        p.malla(L, [(u, -1.2, z+2.6), (v, -1.2, z+2.6), (v, 1.2, z+2.6), (u, 1.2, z+2.6)], [(0, 1, 2, 3)], color=negro)
        for e in S:
            p.malla(L, [(u, e*1.2, z), (v, e*1.2, z), (v, e*1.2, z+2.6), (u, e*1.2, z+2.6)], [(0, 1, 2, 3)], color='#241c19')
    # Bóveda.
    m = 10 if p.sencilla else 32
    filas = [(R*1.09, 4.42), (4.7, 5.05), (3.4, 5.6), (1.8, 5.9), (0.02, 6.)]
    pts = [(r*cos(2*pi*j/m), r*sin(2*pi*j/m), z+h) for r, h in filas for j in range(m)]
    p.malla(L, pts, [(i*m+j, i*m+(j+1) % m, (i+1)*m+(j+1) % m, (i+1)*m+j) for i in range(4) for j in range(m)], color=negro, suave=60)
    # Las ofrendas.
    AU[0] = 'ofrenda'
    r = Random('ofrenda')
    leve = Leve(p)
    try:
        def cuelga(a, h, detalle):
            """Una pieza en el ángulo `a`, mirando al centro."""
            q = p if detalle and not p.sencilla else leve
            rad = r.uniform(5.44, 5.68)
            en = (rad*cos(a), rad*sin(a), z+h)
            g = degrees(atan2(-cos(a), -sin(a)))+r.uniform(-9, 9)
            c, t = r.choice(TONOS), r.random()
            desde = len(p.partes)
            if t < .2:
                disco(q, en, r.uniform(.07, .15), g, c, 12)
            elif t < .32:
                nariguera(q, en, r.uniform(1.4, 2.2), g, c, 5)
            elif t < .46:
                tunjo(q, en, r.uniform(1.3, 1.8), g, c, r.randint(0, 1))
            elif t < .58:
                ave(q, en, r.uniform(1.2, 2.), g, c, r.randint(0, 1))
            elif t < .68:
                orejera(q, en, r.uniform(1.5, 2.2), g, c)
            elif t < .78:
                pectoral(q, en, r.uniform(.9, 1.3), g, c, r.randint(0, 1))
            elif t < .87:
                tolima(q, en, r.uniform(1., 1.4), g, c)
            elif t < .94:
                rana(q, en, r.uniform(2.2, 3.4), g, c)
            else:
                mascara(q, en, r.uniform(.8, 1.05), g, c, False)
            # Se prende desde la entrada hacia la salida, subiendo.
            avance = abs(((a-pi+pi) % (2*pi))-pi)/pi
            turno(p, desde, .08+.62*(1-avance)+.16*(h-.8)/2.7+r.uniform(0, .12))
        k = 0
        for a, b in arcos:
            filas_ = (.98, 1.36, 1.76, 2.16, 2.56, 2.94, 3.28) if not p.sencilla else (1.2, 2., 2.8)
            for j, h in enumerate(filas_):
                cuantas = 33 if not p.sencilla else 11
                for i in range(cuantas):
                    k += 1
                    if r.random() < .1:
                        continue
                    cuelga(a+.05+(b-a-.1)*(i+.5+(.25 if j % 2 else -.25))/cuantas, h+r.uniform(-.06, .06), j in (1, 2, 3, 4) and k % 2 == 0)
        # La laguna del centro: espiral de piezas sobre fondo negro.
        N = 26 if p.sencilla else 150
        for i in range(N):
            t = i/N
            a, rad = i*2.39996, .1+1.08*t**.5
            en = (rad*cos(a), rad*sin(a), z+.34+r.uniform(0, .05))
            desde = len(p.partes)
            u, c, q = r.random(), r.choice(TONOS), (p if i % 9 == 0 and not p.sencilla else leve)
            if u < .4:
                disco(q, en, r.uniform(.04, .085), r.uniform(0, 360), c, 0, cab=90)
            elif u < .62:
                rana(q, en, r.uniform(1.3, 2.2), r.uniform(0, 360), c)
            elif u < .82:
                ave(q, en, r.uniform(.9, 1.3), r.uniform(0, 360), c, i % 2, cab=90)
            else:
                bola(q, puesto(en), 0, 0, 0, r.uniform(.02, .04), c, 8)
            turno(p, desde, .02+.3*t)
    finally:
        AU[0] = 'oro'
    n = 12 if p.sencilla else 36
    p.torno(L, (0, 0, z), [(1.45, 0), (1.45, .82), (1.47, .86), (1.42, .9), (1.32, .9), (1.3, .86), (1.3, .3), (0, .3)], n, color='#2b1f17')
    p.torno(L, (0, 0, z), [(1.335, .905), (1.4, .905)], n, color='#a9743f', tapas=False)
    p.mover()


# ---- vitrinas ----

def vitrina(p, tono, titulo):
    """Mueble de pared: base y copete oscuros, fondo de tela y la luz escondida arriba."""
    w, d, h = 3.6, .8, 2.95
    box(p, L, 0, d/2, .3, w, d, .6, CARBON, .01)
    box(p, L, 0, d/2-.03, .04, w-.1, d-.02, .08, NEGRO, 0)
    box(p, L, 0, d/2, h-.17, w, d, .34, CARBON, .01)
    for s in S:
        box(p, L, s*(w/2-.03), d/2, h/2, .06, d, h-.9, CARBON, 0)
    p.malla(T_, [(-w/2+.06, .05, .6), (w/2-.06, .05, .6), (w/2-.06, .05, h-.34), (-w/2+.06, .05, h-.34)], [(0, 1, 2, 3)], color=tono)
    box(p, T_, 0, d/2, .605, w-.12, d-.08, .012, tono, 0)
    if p.sencilla:
        return
    box(p, 'lumbre', 0, .16, h-.352, w-.3, .05, .02, LUZ_, 0)
    box(p, 'lumbre', 0, d-.1, h-.352, w-.3, .03, .02, TIBIA, 0)
    letrero(p, titulo, 0, d, h-.24, .12, '#d9b36c', .006)
    for i, x in enumerate((-1.2, 0, 1.2)):  # Fichas.
        box(p, L, x, d-.12, .625, .42, .1, .03, '#d8cbb2', .004, cabeceo=25)
        for j in range(3):
            box(p, L, x-.02*j, d-.1+.02*j, .647-.008*j, .3-.05*j, .006, .004, '#5b5145', 0, cabeceo=25)
    for s in S:
        box(p, L, s*(w/2-.012), d-.004, 1.6, .02, .012, 1.98, '#9fb3ac', 0)


def varilla(p, x, f, z):
    """Soporte que sale del fondo y deja la pieza en el aire."""
    if not p.sencilla:
        p.tubo(L, [(x, .05, z), (x, f, z)], .004, 4, color=NEGRO)


def v_taller(p):
    vitrina(p, '#c9b592', 'MARTILLO, CERA Y FUEGO')
    # La cera perdida, paso a paso: modelo, molde, vaciado y pieza.
    for i, c in enumerate(('#c98f3e', '#b9703a', '#6e5142')):
        x = -1.35+.42*i
        if i < 2:
            p.torno(L, (x, .4, .61), [(.09, 0), (.1, .03), (.085, .06), (.05, .075), (0, .08)], 14, color='#8d7a5c')
            p.torno(L, (x, .4, .69), [(.012, 0), (.03, .02), (.036, .05), (.02, .085), (.014, .1), (.02, .115), (.0, .13)], 12, color=c)
        else:
            p.torno(L, (x, .4, .61), [(.07, 0), (.11, .05), (.12, .13), (.09, .2), (.05, .23), (.06, .25), (.035, .25), (.02, .2)], 16, color=c)
    rana(p, (-.05, .42, .72), 3.2, 20)
    p.torno(L, (-.05, .42, .61), [(.09, 0), (.1, .03), (.085, .06), (.05, .075), (0, .08)], 14, color='#8d7a5c')
    # Crisoles, sopletes, yunques y cinceles.
    for x, k in ((.55, 1.1), (.86, .8), (1.12, .95)):
        vasija(p, (x, .38, .61), k, 0, '#7c4a34', 2, '#5e3526')
        if not p.sencilla:
            p.torno('oro', (x, .38, .61+.085*k), [(.09*k, 0), (0, .004)], 14, color=FINO)
    for i in range(4):
        p.tubo(L, [(.4+.16*i, .3, 1.5), (.62+.16*i, .34, 2.4)], [.012, .016], 7, color='#8a5b34')
        p.torno(L, (.4+.16*i, .3, 1.44), [(.018, 0), (.024, .04), (.014, .08)], 8, color='#9a6a4a')
    for i in range(6):
        x = -1.45+.2*i
        varilla(p, x, .2, 1.5)
        p.tubo('oro', [(x, .2, 1.3), (x, .2, 1.62)], [.008, .013], 6, color=COBRE)
    for i in range(3):
        x = -1.3+.5*i
        varilla(p, x, .2, 2.1)
        if i < 2:
            disco(p, (x, .22, 2.1), .13+.04*i, 0, (COBRE, TUMBAGA)[i], 0 if i == 0 else 10)
        else:
            pectoral(p, (x, .22, 2.1), 1.25)
    for x, f in ((1.42, .4), (1.5, .26), (1.36, .24)):
        p.torno(L, (x, f, .61), [(.05, 0), (.065, .03), (.05, .07), (0, .085)], 10, color='#59544c')


def v_discos(p):
    vitrina(p, '#7e2f25', 'SOLES')
    for x, z, r, c in ((-1.1, 1.65, .34, FINO), (0, 1.75, .42, PALIDO), (1.12, 1.62, .34, TUMBAGA)):
        varilla(p, x, .3, z)
        disco(p, (x, .3, z), r, 0, c, 26)
    for i in range(7):
        x = -1.45+2.9*i/6
        varilla(p, x, .24, .98+.05*(i % 2))
        disco(p, (x, .24, .98+.05*(i % 2)), .1, 0, TONOS[i % 6], 12)
        if i % 2 == 0:
            varilla(p, x*.94, .24, 2.32)
            nariguera(p, (x*.94, .24, 2.34), 1.9, 0, TONOS[(i+2) % 6])


def v_zinu(p):
    vitrina(p, '#5e6a4a', 'FILIGRANA ZENÚ')
    for i in range(5):
        x = -.66+.33*i
        p.torno(L, (x, .4, .61), [(.05, 0), (.05, .04), (.012, .05), (.01, .16)], 10, color=NEGRO, fino=True)
        baston(p, (x, .4, .76), 2.2, -18+9*i, TONOS[i], i % 2)
    for i in range(6):
        x, z = (-1.42, -1.06, 1.06, 1.42)[i] if i < 4 else (-1.24, 1.24)[i-4], (1.35 if i < 4 else .95)
        varilla(p, x, .22, z)
        orejera(p, (x, .22, z+.03), 2.7, 0, TONOS[i])
    for x, c in ((-1.05, 0), (1.05, 1)):
        varilla(p, x, .24, 2.)
        pectoral(p, (x, .24, 2.), 1.7, 0, (FINO, TUMBAGA)[c], 1)
    varilla(p, 0, .24, 2.05)
    collar(p, (0, .24, 2.25), 2.4, 0, PALIDO, 2)


def v_calima(p):
    vitrina(p, '#3d3a52', 'CALIMA')
    varilla(p, 0, .26, 1.62)
    mascara(p, (0, .28, 1.62), 2.2)
    for s in S:
        varilla(p, s*1.02, .24, 1.75)
        pectoral(p, (s*1.02, .24, 1.75), 2., 0, FINO if s > 0 else TUMBAGA)
        varilla(p, s*1.45, .24, 1.12)
        nariguera(p, (s*1.4, .24, 1.15), 2.4, 0, PALIDO, 7)
        orejera(p, (s*.72, .24, 1.12), 2.2, 0, TUMBAGA)
        disco(p, (s*.55, .24, 2.35), .1, 0, FINO, 12)
    vasija(p, (-1.3, .42, .61), 1.1, 20, '#8d4a30', 0)
    vasija(p, (1.3, .42, .61), 1.05, 0, '#a5623c', 1)


def v_quimbaya(p):
    vitrina(p, '#24423f', 'QUIMBAYA')
    for x, k, c in ((-.95, 2.3, TUMBAGA), (0, 2.9, FINO), (.95, 2.3, PALIDO)):
        p.torno(L, (x, .4, .61), [(.2, 0), (.2, .1 if x else .22)], 18, color=NEGRO)
        poporo(p, (x, .4, .71 if x else .83), k, 20*x, c)
    for s in S:
        varilla(p, s*1.1, .24, 2.1)
        collar(p, (s*1.1, .24, 2.3), 2.1, 0, FINO, 0 if s > 0 else 1)
        varilla(p, s*1.5, .2, 1.1)
        tunjo(p, (s*1.5, .22, .98), 2., 0, TUMBAGA, s > 0)
    varilla(p, 0, .24, 2.18)
    disco(p, (0, .24, 2.16), .2, 0, FINO, 18)


def v_tolima(p):
    vitrina(p, '#8c4f2a', 'TOLIMA')
    for i, (x, z, k) in enumerate(((-1.15, 1.7, 3.), (0, 1.75, 3.8), (1.15, 1.7, 3.))):
        varilla(p, x, .24, z)
        tolima(p, (x, .24, z), k, 0, TONOS[(i*2+1) % 6])
    for i in range(6):
        x = -1.4+2.8*i/5
        varilla(p, x, .22, .95)
        tolima(p, (x, .22, .97), 1.05, 0, TONOS[i])
    collar(p, (-.58, .24, 2.3), 1.5, 0, PALIDO, 2, 15)
    collar(p, (.58, .24, 2.3), 1.5, 0, FINO, 0, 15)


def v_tairona(p):
    vitrina(p, '#26364a', 'TAIRONA')
    for x, z, k in ((-.95, 1.5, 3.4), (0, 1.6, 4.4), (.95, 1.5, 3.4)):
        varilla(p, x, .22, z)
        murcielago(p, (x, .24, z), k, 0, TUMBAGA if x else FINO)
    for i in range(5):
        x = -1.4+.7*i
        varilla(p, x, .22, .95)
        nariguera(p, (x, .22, .98), 1.9, 0, TONOS[i], 5)
    collar(p, (-1.35, .24, 2.35), 1.7, 0, FINO, 1)
    collar(p, (1.35, .24, 2.35), 1.7, 0, PALIDO, 1)
    vasija(p, (-1.42, .5, .61), .9, 0, '#2e2826', 2, '#7c6a58')
    vasija(p, (1.42, .5, .61), .9, 30, '#2e2826', 0, '#7c6a58')


def v_aves(p):
    vitrina(p, '#6f8ea3', 'EL VUELO')
    r = Random('aves')
    for i in range(21):
        t = i/20
        x, z = -1.5+3.*t, 1.05+1.05*t+.32*sin(i*2.1)
        k = 1.5+1.5*r.random()
        f = r.uniform(.16, .5)
        varilla(p, x, f, z)
        ave(p, (x, f, z), k, -20+40*r.random(), TONOS[i % 6], i % 3 == 1, -20+30*r.random())
    for x in (-1.2, -.4, .4, 1.2):
        p.torno(L, (x, .46, .61), [(.04, 0), (.04, .03), (.01, .04), (.008, .12)], 10, color=NEGRO, fino=True)
        baston(p, (x, .46, .72), 1.2, 30*x, FINO, 1)


def v_tunjos(p):
    vitrina(p, '#3b2b20', 'TUNJOS')
    r = Random('tunjos')
    for j, (z, n, k) in enumerate(((.68, 11, 2.), (1.15, 10, 2.1), (1.66, 9, 2.3), (2.2, 8, 1.9))):
        for i in range(n):
            x = -1.5+3.*(i+(.5 if j % 2 else 0)+.1)/n
            if abs(x) > 1.6:
                continue
            varilla(p, x, .2+.04*(3-j), z+.08*k)
            tunjo(p, (x, .22+.04*(3-j), z), k*r.uniform(.85, 1.1), r.uniform(-8, 8), TONOS[(i+j) % 6], (i+j) % 3)
    if not p.sencilla:
        vasija(p, (1.35, .5, .61), 1.3, 0, '#a7714a', 1)


def v_caracoles(p):
    vitrina(p, '#2a5358', 'EL MAR EN LA MONTAÑA')
    for x, z, k, g in ((-1.05, 1.2, 3., 20), (.05, 1.5, 3.8, -15), (1.1, 1.2, 3., 30)):
        p.tubo(L, [(x, .4, .61), (x, .4, z-.14*k*.3)], .012, 6, color=NEGRO)
        caracol(p, (x, .42, z), k, g, FINO if x < 1 else TUMBAGA, 25)
    for s in S:
        varilla(p, s*.62, .2, 2.2)
        collar(p, (s*.62, .2, 2.36), 1.7, 0, PALIDO, 0)
        varilla(p, s*1.4, .2, 2.05)
        disco(p, (s*1.4, .22, 2.05), .16, 0, FINO, 16)
        rana(p, (s*.5, .5, .66), 2.6, s*30, TUMBAGA, -70)


def urna(p, w=.9, alto=1.02, techo=2.3, tono='#d8c9ab'):
    """Vitrina suelta de cuatro vidrios."""
    box(p, L, 0, 0, alto/2, w, w, alto, CARBON, .012)
    box(p, L, 0, 0, .03, w-.12, w-.12, .1, NEGRO, 0)
    box(p, T_, 0, 0, alto+.008, w-.08, w-.08, .016, tono, 0)
    box(p, L, 0, 0, techo+.04, w, w, .1, CARBON, .012)
    if p.sencilla:
        return
    for a in S:
        for b in S:
            box(p, L, a*(w/2-.008), b*(w/2-.008), (alto+techo)/2, .014, .014, techo-alto, '#9fb3ac', 0)
    p.torno('lumbre', (0, 0, techo-.012), [(w*.2, 0), (0, .001)], 16, color=LUZ_)
    for g in (0, 90, 180, 270):
        s, c = sin(radians(g)), cos(radians(g))
        box(p, L, s*(w/2+.005), c*(w/2+.005), alto-.16, .34 if c else .01, .01 if c else .34, .12, '#d8cbb2', 0)


def u_mascara(p):
    urna(p, tono='#5a2a22')
    p.tubo(L, [(0, 0, 1.03), (0, 0, 1.5)], .014, 6, color=NEGRO)
    for g in ((0, 180) if not p.sencilla else (0,)):
        s = 1 if g == 0 else -1
        mascara(p, (0, .02*s, 1.68), 1.75, g, FINO if s > 0 else TUMBAGA)


def u_casco(p):
    urna(p, tono='#24423f')
    p.torno(L, (0, 0, 1.03), [(.16, 0), (.16, .03), (.05, .05), (.05, .28), (.16, .34)], 18, color=NEGRO)
    casco(p, (0, 0, 1.38), 2.4)


def u_ceramica(p):
    urna(p, tono='#c9b592')
    vasija(p, (-.12, .06, 1.03), 2., 30, '#9a5b38', 0)
    vasija(p, (.2, -.12, 1.03), 1.9, 0, '#7d3f2a', 1)


def u_murcielago(p):
    urna(p, tono='#26364a')
    p.tubo(L, [(0, -.03, 1.03), (0, -.03, 1.6)], .014, 6, color=NEGRO)
    murcielago(p, (0, 0, 1.5), 4.4)
    if not p.sencilla:
        murcielago(p, (0, -.06, 1.5), 4.4, 180, FINO)


def u_balsa(p):
    urna(p, 1.9, .82, 2.3, '#12201f')
    p.torno(L, (0, 0, .84), [(.78, 0), (.78, .015), (.7, .03), (0, .03)], 30, color='#1a4042')
    balsa(p, (0, 0, .885), 6.6)


def poporo_nicho(p):
    p.torno(L, (0, 0, 0), [(.2, 0), (.2, .5), (.18, .54), (0, .54)], 24, color=NEGRO)
    poporo(p, (0, 0, .54), 4.2, 0, FINO)


def cacique(p):
    """Busto oscuro que lleva puesto el oro: casco, nariguera, orejeras, collar, pecho y brazaletes."""
    c = '#4a382d'
    p.torno(I, (0, 0, 0), [(.2, 0), (.2, .02), (.03, .035), (.025, .5)], 16, color=NEGRO)
    n = 10 if p.sencilla else 26
    def cuerpo(filas):
        pts = [(a*cos(2*pi*j/n), b*sin(2*pi*j/n)+d, z) for a, b, d, z in filas for j in range(n)]
        p.malla(L, pts, [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(len(filas)-1) for j in range(n)]+[tuple(range(n))[::-1], tuple(range((len(filas)-1)*n, len(filas)*n))], color=c, suave=60)
    cuerpo([(.15, .1, 0, .48), (.165, .11, 0, .56), (.15, .1, 0, .7), (.17, .115, .01, .86), (.2, .13, .015, 1.), (.215, .125, .005, 1.1), (.19, .1, -.005, 1.18), (.1, .075, -.01, 1.225), (.062, .062, 0, 1.25), (.058, .06, .008, 1.31)])
    cuerpo([(.05, .055, .012, 1.29), (.07, .08, .02, 1.33), (.082, .1, .015, 1.4), (.086, .108, .005, 1.47), (.08, .1, 0, 1.54), (.05, .06, 0, 1.59), (.01, .01, 0, 1.6)])
    for s in S:
        p.tubo(L, [(s*.2, 0, 1.13), (s*.27, .0, 1.02), (s*.3, .01, .86), (s*.27, .1, .74), (s*.18, .19, .74)], [.062, .058, .048, .042, .03], 5 if p.sencilla else 10, color=c)
        disco(p, (s*.098, .03, 1.4), .05, s*62, FINO, 8)
        if not p.sencilla:
            for q in (.0, .03, .06):
                p.tubo('oro', [(s*.3+.056*cos(a), .01+.056*sin(a), .9+q) for a in (2*pi*j/14 for j in range(14))], .009, 5, color=TONOS[int(q*33) % 6], cerrado=True)
    p.malla(L, [(-.012, .1, 1.45), (.012, .1, 1.45), (.018, .125, 1.395), (-.018, .125, 1.395), (0, .13, 1.4)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], color=c)
    nariguera(p, (0, .13, 1.385), .95, 0, PALIDO, 7)
    pectoral(p, (0, .15, 1.), 1.15, 0, FINO, 0)
    collar(p, (0, .125, 1.24), .95, 0, PALIDO, 2)
    casco(p, (0, 0, 1.5), .86, 0, FINO)
    if not p.sencilla:
        for i in range(11):  # Plumas detrás del casco.
            a = pi*(.08+.84*i/10)
            u, v = cos(a), sin(a)
            col = ('#c2402e', '#d98a2c', '#2f7a5c', '#2e5f8f')[i % 4]
            p.malla(T_, [(u*.07-v*.012, -.06, 1.55+v*.07+u*.012), (u*.07+v*.012, -.06, 1.55+v*.07-u*.012), (u*.24+v*.026, -.085, 1.55+v*.27-u*.026), (u*.3, -.1, 1.55+v*.34), (u*.24-v*.026, -.085, 1.55+v*.27+u*.026)], [(0, 1, 2, 3, 4)], color=col)


def vuelo(p):
    """Bandada de oro colgada del cielo de la sala: espiral de aves y mariposas."""
    r = Random('vuelo')
    n = 22 if p.sencilla else 64
    for i in range(n):
        t = i/n
        a, rad = i*.52, .5+2.*t
        x, f, z = rad*cos(a), rad*sin(a), 3.75-1.05*t+.12*sin(i*1.9)
        if not p.sencilla:
            p.tubo(L, [(x, f, z), (x, f, 4.36)], .0015, 3, color='#6b6459')
        ave(p, (x, f, z), r.uniform(1.8, 2.9), -degrees(a)+90+r.uniform(-15, 15), TONOS[i % 6], i % 3 == 0, 62+r.uniform(-14, 14))


# ---- muebles ----

def mesa(p):
    """Mesa de vidrio con herramientas y piezas a medio hacer."""
    box(p, L, 0, 0, .4, 2.2, .8, .72, CARBON, .012)
    box(p, L, 0, 0, .8, 2.4, 1., .1, '#38332f', .01)
    box(p, T_, 0, 0, .855, 2.24, .84, .012, '#d6c7a6', 0)
    if p.sencilla:
        return
    for i in range(7):
        x = -.95+.31*i
        (disco if i % 2 else rana)(p, (x, .16, .885), *((.085, 0, TONOS[i % 6], 8) if i % 2 else (2.2, 0, TONOS[i % 6])), cab=80 if i % 2 else -80)
        p.tubo('oro', [(x-.05, -.2, .87), (x+.08, -.12, .87)], .009, 6, color=COBRE)
    for x in (-.7, 0, .7):
        p.torno(L, (x, -.27, .86), [(.05, 0), (.06, .02), (.045, .045), (0, .05)], 10, color='#5d574e')
    for s in S:
        for t in S:
            box(p, L, s*1.18, t*.48, .95, .014, .014, .2, '#9fb3ac', 0)


def tarima(p):
    box(p, L, 0, 0, .12, 1.3, 3.4, .24, CARBON, .015)
    box(p, T_, 0, 0, .246, 1.2, 3.3, .012, '#6d2f22', 0)
    if not p.sencilla:
        for f in (-1.1, 0, 1.1):
            p.torno('lumbre', (.5, f, .255), [(.05, 0), (0, .002)], 10, color=TIBIA)


def banca(p):
    """Banca de tablón sobre dos dados de piedra."""
    for s in S:
        box(p, K, s*.6, 0, .19, .3, .38, .38, '#d9d1c2', .015)
    for i in range(3):
        box(p, M, 0, -.155+.155*i, .42, 1.9, .148, .06, '#b98a5a', .008)


def taquilla(p):
    """Mostrador de mármol con frente de listones y tres puestos."""
    box(p, M, 0, .02, .5, 5.1, .7, 1., '#7a5236', .01)
    box(p, K, 0, 0, 1.05, 5.2, .9, .07, '#f1ebdf', .012)
    if p.sencilla:
        return
    for i in range(42):
        box(p, M, -2.5+5.*i/41, .385, .5, .06, .05, .96, ('#8f6240', '#7f5538', '#9a6d48')[i % 3], .006)
    for x in (-1.6, 0, 1.6):
        box(p, L, x, -.2, 1.32, .5, .03, .32, NEGRO, .008, cabeceo=-10)
        box(p, 'lumbre', x, -.222, 1.32, .44, .004, .26, '#7f98a0', 0, cabeceo=-10)
        box(p, L, x, -.2, 1.12, .06, .06, .12, NEGRO, 0)
        box(p, L, x+.5, .1, 1.1, .2, .26, .02, '#efe4cb', .004)
    for x in (-.8, .8):
        p.torno(L, (x, .12, 1.085), [(.06, 0), (.08, .05), (.05, .14), (.06, .16)], 14, color='#b0693c')
        p.mata((x, .12, 1.36), (.16, .16, .14), 26, .16, ['#4c6b3a', '#5d7f45', '#3f5b33'])


def mostrador(p):
    """Mesa de la tienda: réplicas, libros y mochilas."""
    box(p, M, 0, 0, .42, 1.8, .8, .8, '#b98a5a', .012)
    box(p, M, 0, 0, .86, 1.9, .9, .06, '#cfa06c', .01)
    if p.sencilla:
        return
    r = Random('tienda')
    for i in range(4):
        z = .89
        for j in range(3+i % 2):
            box(p, L, -.68+.3*i, .2, z+.02, .24, .3, .038, r.choice(('#8a2f25', '#d8b45a', '#2f5a57', '#efe4cb', '#33476b')), .004, giro=r.uniform(-8, 8))
            z += .039
    for i in range(3):
        x = -.6+.4*i
        poporo(p, (x, -.2, .89), .9, 0, TUMBAGA)
    for x, c in ((.62, '#b5532f'), (.42, '#e0cfa8')):
        p.torno(T_, (x, -.12, .89), [(.12, 0), (.15, .06), (.14, .2), (.12, .26), (.09, .2)], 14, color=c)
        for q in (.07, .13, .19):
            p.torno(T_, (x, -.12, .89+q), [(.147, 0), (.15, .015), (.146, .03)], 14, color='#3a2a22', tapas=False)


def estante(p, w=8, libros=True):
    """Estantería de pared, en tramos."""
    h = 2.4
    box(p, M, 0, .03, h/2, w, .06, h, '#8f6240', 0)
    n = round(w/1.3)
    for i in range(n+1):
        box(p, M, -w/2+w*i/n, .22, h/2, .05, .42, h, '#a87850', .006)
    for z in (.06, .5, .94, 1.38, 1.82, 2.37):
        box(p, M, 0, .22, z, w, .42, .045, '#a87850', .006)
    if p.sencilla:
        return
    r = Random(f'estante{libros}')
    for i in range(n):
        x0 = -w/2+w*i/n+.08
        for z in (.09, .53, .97, 1.41, 1.85):
            x, t = x0, r.random()
            if t < .45:
                while x < x0+w/n-.2:
                    a, b = r.uniform(.03, .06), r.uniform(.2, .33)
                    box(p, L, x+a/2, .24, z+b/2, a-.003, .22, b, r.choice(('#8a2f25', '#d8b45a', '#2f5a57', '#efe4cb', '#33476b', '#5e6a4a', '#b5532f', '#3a2a22')), 0)
                    x += a
            elif t < .8:
                for j in range(3):
                    vasija(p, (x0+.22+.34*j, .24, z), r.uniform(.8, 1.05), r.uniform(0, 90), r.choice(('#9a5b38', '#7d3f2a', '#c08a55', '#2e2826')), r.randint(0, 2), None)
            else:
                for j in range(3):
                    box(p, L, x0+.22+.34*j, .2, z+.14, .2, .015, .26, '#efe4cb', .003, cabeceo=-10)
                    disco(Leve(p), (x0+.22+.34*j, .215, z+.15), .075, 0, TONOS[j], 0)


def tienda(p):
    estante(p, 7.6)


def alacena(p):
    """Estantería del café: frascos, tazas y la greca."""
    w, h = 7.4, 2.6
    box(p, L, 0, .03, h/2, w, .06, h, '#2f4a42', 0)
    for z in (.9, 1.4, 1.9, 2.4):
        box(p, M, 0, .24, z, w, .42, .05, '#b98a5a', .008)
    box(p, M, 0, .24, .44, w, .44, .88, '#8f6240', .01)
    if p.sencilla:
        return
    r = Random('cafe')
    for z in (1.43, 1.93):
        x = -w/2+.2
        while x < w/2-.2:
            t, k = r.random(), r.uniform(.8, 1.1)
            if t < .5:
                p.torno(L, (x, .24, z), [(.055*k, 0), (.06*k, .02), (.06*k, .15*k), (.04*k, .18*k), (.045*k, .2*k), (0, .21*k)], 10, color=r.choice(('#6b3b22', '#8a5230', '#c9a15e', '#efe4cb', '#4c6b3a')))
            else:
                for j in range(2):
                    p.torno(L, (x, .24, z+.07*j), [(.03, 0), (.045, .03), (.05, .065), (.044, .065)], 10, color='#f3eee4')
            x += r.uniform(.15, .24)
    p.torno('lamina', (-1.2, .26, .925), [(.17, 0), (.17, .05), (.14, .07), (.14, .4), (.16, .42), (.12, .5), (.03, .56), (.02, .62)], 18, color='#d7b06a')
    box(p, 'lamina', .6, .26, 1.12, .8, .36, .38, '#c9cbc8', .03)
    for x in (.35, .6, .85):
        p.tubo(L, [(x, .44, 1.12), (x, .52, 1.08)], .025, 7, color=NEGRO)


def barra(p):
    """Barra del café con vitrina de amasijos."""
    box(p, L, 0, 0, .5, 5.9, .66, 1., '#35574c', .012)
    box(p, K, 0, 0, 1.05, 6, .8, .08, '#f1ebdf', .012)
    if p.sencilla:
        return
    for i in range(30):
        box(p, M, -2.85+5.7*i/29, .345, .5, .1, .03, .9, ('#3f6659', '#35574c', '#2f4d44')[i % 3], .006)
    box(p, L, -1.7, 0, 1.12, 1.8, .6, .05, CARBON, 0)
    box(p, L, -1.7, 0, 1.52, 1.8, .6, .03, CARBON, 0)
    r = Random('amasijo')
    for i in range(14):
        x, f = -2.45+.25*(i % 7), -.12 if i < 7 else .12
        p.torno(L, (x, f, 1.145), [(.06, 0), (.075, .03), (.05, .06), (0, .07)] if i % 3 else [(.02, .01), (.045, 0), (.075, .025), (.045, .05), (.02, .04)], 10, color=r.choice(('#d9a04e', '#c98535', '#e3b86a')))
    for x in (1.2, 1.5):
        p.torno(L, (x, .1, 1.09), [(.06, 0), (.065, .006), (.03, .01), (.036, .05), (.04, .07), (.034, .07)], 12, color='#f3eee4')


def mesita(p):
    """Mesa redonda del café: tintos, una almojábana a medias y el azucarero."""
    p.torno(I, (0, 0, 0), [(.26, 0), (.26, .015), (.05, .04), (.032, .08), (.032, .7), (.12, .72)], 18, color='#2b2622')
    p.torno(M, (0, 0, .715), [(.36, 0), (.375, .012), (.375, .03), (.36, .04), (0, .04)], 28, color='#cfa06c')
    if p.sencilla:
        return
    for a, r in ((.5, .21), (2.7, .2), (4.5, .22)):
        x, f, z = r*cos(a), r*sin(a), .756
        p.torno(L, (x, f, z), [(.03, 0), (.062, .008), (.066, .012), (.03, .008)], 16, color='#f3eee4')
        p.torno(L, (x, f, z+.008), [(.02, 0), (.028, .012), (.036, .045), (.033, .045), (.027, .036), (0, .036)], 14, color='#f3eee4')
        p.torno(L, (x, f, z+.04), [(.031, .001), (0, .0015)], 12, color='#2a1409')
        p.tubo(L, [(x+.034, f, z+.018), (x+.052, f, z+.026), (x+.034, f, z+.042)], .004, 5, color='#f3eee4')
    p.torno(L, (-.02, .02, .756), [(.05, 0), (.085, .008), (.09, .014), (.05, .009)], 18, color='#d9b36c')
    p.torno(L, (-.03, .02, .766), [(.03, 0), (.045, .014), (.034, .034), (0, .042)], 12, color='#dca650')
    p.torno('lamina', (.1, -.05, .756), [(.024, 0), (.028, .04), (.024, .06), (.008, .068), (0, .07)], 12, color='#d8dad6')


def cafe(p):
    """Cuarto del café: muros claros, zócalo de listón, cielo con vigas y las lámparas de barro."""
    x0, x1, f0, f1 = 17.9, 26.6, -16.5, -3.35
    z1 = 4.5
    pared(p, 'x+', x0, f0, f1, 0, z1, [(-10.8, 0, 2.8, 2.7)], '#efe4cd')
    pared(p, 'x-', x1, f0, f1, 0, z1, [(-6.8, .9, 2.6, 2.7), (-10.6, .9, 2.6, 2.7), (-14.4, .9, 2.6, 2.7)], '#efe4cd')
    pared(p, 'f+', f0, x0, x1, 0, z1, (), '#efe4cd')
    pared(p, 'f-', f1, x0, x1, 0, z1, [(22.3, .5, 7.8, 3.5)], '#efe4cd')
    p.mover()
    entablado(p, x0, x1, f0, f1, z1, .22, ('#c08a55', '#b27d49', '#cb9762', '#a5713f'), L, 5)
    if p.sencilla:
        return
    for f in (-6, -9, -12, -15):
        box(p, M, 22.25, f, z1-.12, 8.7, .16, .24, '#8f6240', .012)
    for x, f in ((20, -5.6), (24.4, -5.4), (22.2, -8.2), (25.2, -9.4), (20.6, -13.2), (22.2, -13.2), (23.8, -13.2)):
        p.tubo(L, [(x, f, z1-.02), (x, f, 2.75)], .008, 5, color=NEGRO)
        p.torno(L, (x, f, 2.45), [(.21, 0), (.2, .02), (.12, .16), (.05, .27), (.04, .32)], 18, color='#b0592f', tapas=False)
        p.torno('lumbre', (x, f, 2.47), [(.05, 0), (.06, .06), (0, .1)], 10, color=TIBIA)


def centrada(hacer, x, f):
    """La misma obra con el origen en su centro, para que la cercanía se mida desde ahí."""
    def hecha(p):
        hacer(p)
        t = Matrix.Translation(-punto_(x, f, 0))
        for me, *_ in p.partes:
            me.transform(t)
    return hecha


PARTS = dict(cubo=cubo, anexo=anexo, vestibulo=vestibulo, escalera=centrada(escalera, -4, -23), salas=centrada(salas, -4, -30), ofrenda=centrada(ofrenda, -4, -37.5), cafe=centrada(cafe, 22.2, -10), poporo=poporo_nicho, cacique=cacique, vuelo=vuelo, mesa=mesa, tarima=tarima, banca=banca, taquilla=taquilla, mostrador=mostrador, tienda=tienda, alacena=alacena, barra=barra, mesita=mesita,
             **{f'v_{n}': globals()[f'v_{n}'] for n in VITRINAS_}, **{f'u_{n}': globals()[f'u_{n}'] for n in URNAS_})
