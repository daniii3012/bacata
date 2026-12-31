"""Estación de Monserrate, abajo: casona blanca de arcos con balcones verdes, ala con el café, torreón de la taquilla vieja, espadaña y las dos naves de donde se sube al cerro.

`x` corre hacia la derecha de quien llega, `f` hacia la calle y `z` se cuenta desde el piso del corredor. Las medidas son las de `src/mundo/estacion-baja.ts`.
"""
from math import cos, hypot, pi, sin

from albanil import ARENISCA, CAL, HUESO, caballete, cornisa, faldon, lienzo, marco, tapia, ventana
from monserrate import baranda_recta, tele
from quinta import letrero
from sitio import *

NAME, PREFIX, PITCH = 'funicular', 'fun_', (60, 60)
LIMITES = dict(casona=(125000, 11000), balcones=(60000, 6000), ala=(90000, 9000), espadana=(42000, 5000), nave=(80000, 9000), cable=(56000, 8000), sala=(60000, 6000), cafe=(40000, 5000))
SIN_PISO = ('casona', 'balcones', 'ala', 'espadana', 'nave', 'cable', 'sala', 'cafe', 'aplique', 'colgante', 'foto_a', 'foto_b', 'foto_c')
ALCANCE = dict(casona=1.3, ala=1.2, espadana=1.1, nave=1.2, cable=1.2, sala=1.1, cafe=1.)
PESO = 18_500_000
U_, G_ = 'estuco', 'pintada'
VERDE, VERDE2, CANES, RASO = '#35654a', '#457a5a', '#9a6c42', '#ffeccb'
TERRACOTA, PIEDRA_, HIERRO_ = '#b9603f', '#d2b98c', '#2a2f2d'
TERRAZA, ALTO, ALERO, CORONA = -1.02, 4.76, 9.85, 12.35


def cara(p, cual, x=0., f=0., z=0.):
    """Pone el lápiz sobre un muro: o frente, n costado norte, s costado sur, e espalda. Sobre `n` se mide con f, sobre `s` con -f y sobre `e` con -x."""
    p.mover(x, f, z, giro=dict(o=0, n=-90, s=90, e=180)[cual])


def reja(p, x, z, w, h, f=.1, c=HIERRO_):
    """Reja de barrotes con sus dos travesaños, volada del muro."""
    if p.sencilla:
        return
    n = max(3, round(w/.15))
    for i in range(n+1):
        rail(p, I, (x-w/2+w*i/n, f, z-.04), (x-w/2+w*i/n, f, z+h+.04), .024, c)
    for q in (.08, .5, .92):
        box(p, I, x, f, z+h*q, w+.1, .03, .035, c, 0)
    for s in S:
        for q in (.08, .92):
            rail(p, I, (x+s*w/2, -.02, z+h*q), (x+s*w/2, f, z+h*q), .026, c)


def hoja_verde(p, x, z, w, h, f=-.16, hojas=2, c=VERDE):
    """Portón de tablero ciego."""
    lienzo(p, G_, x, z, w, h, False, f, c)
    if p.sencilla:
        return
    a = w/hojas
    for i in range(hojas):
        u = x-w/2+a*(i+.5)
        for k, q in ((.27, .46), (.76, .4)):
            panel(p, G_, u, f, z+h*k, a*.74, h*q, .05, VERDE2)
        if i:
            box(p, M, x-w/2+a*i, f+.02, z+h/2, .05, .05, h, CANES, 0)


def canes(p, x0, x1, f, z, vuelo, paso=.78, c=CANES):
    """Cabezas de viga bajo el alero, y la solera donde se apoyan."""
    if p.sencilla:
        return
    n = max(1, round((x1-x0)/paso))
    for i in range(n+1):
        x = x0+(x1-x0)*i/n
        p.moldura(G_ if c == VERDE else M, (x, f, z), [(-.05, 0), (vuelo*.93, .02), (vuelo*.93, -.07), (vuelo*.6, -.13), (.1, -.19), (-.05, -.19)], .13, color=c)


def cuatro_aguas(p, x0, x1, f0, f1, z, sube, vuelo=1., solo=None, semilla=1):
    """Tejado de planta rectangular sobre los muros dados. `solo` deja la punta sur contra otro muro."""
    a, b, c, d = x0-vuelo, x1+(0 if solo else vuelo), f0-vuelo, f1+vuelo
    m, k = (c+d)/2, (d-c)/2
    za, zb = z, z+k*sube
    fin = b if solo else b-k
    faldon(p, (a, d, za), (b, d, za), (fin, m, zb), (a+k, m, zb), semilla=semilla)
    faldon(p, (b, c, za), (a, c, za), (a+k, m, zb), (fin, m, zb), semilla=semilla+1)
    faldon(p, (a, c, za), (a, d, za), (a+k, m, zb), (a+k, m, zb), semilla=semilla+2)
    if not solo:
        faldon(p, (b, d, za), (b, c, za), (fin, m, zb), (fin, m, zb), semilla=semilla+3)
    caballete(p, (a+k, m, zb+.05), (fin, m, zb+.05))
    for x, s in ((a, 1), (b, -1)):
        if s < 0 and solo:
            continue
        for f in (c, d):
            caballete(p, (x, f, za+.07), (x+s*k, m, zb+.05))


def falda(p, fuera, dentro, z, sube, semilla=1):
    """Tejadillo que da la vuelta a un cuerpo: rectángulos (x0, x1, f0, f1)."""
    (a, b, c, d), (e, g, h, i) = fuera, dentro
    for n, q in enumerate([((a, d), (b, d), (g, i), (e, i)), ((b, d), (b, c), (g, h), (g, i)), ((b, c), (a, c), (e, h), (g, h)), ((a, c), (a, d), (e, i), (e, h))]):
        faldon(p, (*q[0], z), (*q[1], z), (*q[2], z+sube), (*q[3], z+sube), semilla=semilla+n)
        caballete(p, (*q[0], z+.07), (*q[3], z+sube+.06))


def chimenea(p, x, f, z0, z1):
    box(p, U_, x, f, (z0+z1)/2, .82, .7, z1-z0, CAL, .02)
    box(p, U_, x, f, z1-.12, 1., .88, .14, HUESO, .02)
    for s in S:
        box(p, U_, x+s*.3, f, z1+.17, .18, .66, .34, CAL, .01)
    faldon(p, (x-.62, f+.56, z1+.32), (x+.62, f+.56, z1+.32), (x+.62, f, z1+.62), (x-.62, f, z1+.62), semilla=2)
    faldon(p, (x+.62, f-.56, z1+.32), (x-.62, f-.56, z1+.32), (x-.62, f, z1+.62), (x+.62, f, z1+.62), semilla=4)


def columna(p, x, f, h=2.62):
    if p.sencilla:
        box(p, K, x, f, h/2, .46, .46, h, PIEDRA_, 0)
        return
    box(p, K, x, f, .07, .72, .72, .14, '#bfa779', .02)
    p.torno(K, (x, f, .14), [(.34, 0), (.35, .05), (.31, .09), (.275, .13), (.27, .2), (.285, .85), (.245, h-.62), (.245, h-.56), (.285, h-.53), (.285, h-.48), (.25, h-.45), (.25, h-.4), (.33, h-.3), (.33, h-.28)], 22, color=PIEDRA_)
    box(p, K, x, f, h-.07, .7, .7, .14, '#d9c398', .015)


def arcada(p, centros, x0, x1, z1, f=0., w=2.42, nace=2.62, g=.55, altos=()):
    """Muro sobre arcos de medio punto que descansan en columnas."""
    tapia(p, U_, x0, x1, nace, z1, g, [(x, nace, w, w/2, True) for x in centros]+list(altos), CAL, f)
    for x in centros:
        marco(p, x, nace, w, w/2, True, HUESO, U_, f, .2, .06)


def balaustrada(p, a, b, z, c=VERDE, alto=1.):
    """Baranda de madera con bolillos torneados, entre dos puntos."""
    (x0, f0), (x1, f1) = a, b
    largo = hypot(x1-x0, f1-f0)
    for h, r in ((alto, .085), (alto-.13, .045), (.14, .06)):
        p.tubo(G_, [(x0, f0, z+h), (x1, f1, z+h)], r/2*1.2, 4 if p.sencilla else 6, color=c)
    n = max(1, round(largo/(.55 if p.sencilla else .15)))
    for i in range(1, n):
        k = i/n
        x, f = x0+(x1-x0)*k, f0+(f1-f0)*k
        if p.sencilla:
            box(p, G_, x, f, z+alto/2, .035, .035, alto-.2, c, 0)
        else:
            p.torno(G_, (x, f, z+.14), [(.014, 0), (.024, .14), (.026, .3), (.014, .42), (.022, .52), (.014, alto-.28)], 6, color=c, tapas=False)


PABELLONES = [
    ('h', [('#f3c61d', 2), ('#1c3f94', 1), ('#c1272d', 1)]), ('h', [('#f3c61d', 1), ('#c1272d', 1)]), ('v', [('#1f7a45', 1), ('#f5f1e6', 1), ('#c1272d', 1)]), ('h', [('#74acdf', 1), ('#f7f4ea', 1), ('#74acdf', 1)]),
    ('v', [('#c1272d', 1), ('#f5f1e6', 1), ('#c1272d', 1)]), ('h', [('#1f8a4c', 1), ('#f2cb35', 1), ('#1f8a4c', 1)]), ('v', [('#23408f', 1), ('#f5f1e6', 1), ('#c1272d', 1)]), ('h', [('#f3c61d', 1), ('#23408f', 1), ('#c1272d', 1)]),
    ('h', [('#c1272d', 1), ('#f3c61d', 2), ('#c1272d', 1)]), ('h', [('#f5f1e6', 1), ('#c1272d', 1)]), ('h', [('#23408f', 1), ('#f5f1e6', 1), ('#23408f', 1)]), ('h', [('#c1272d', 1), ('#f3c61d', 1), ('#1f7a45', 1)])]


def bandera(p, x, f, z, cual, hacia=(0, 1)):
    """Banderín en asta inclinada, asomado al vacío y con la tela caída."""
    u, v = hacia
    A = (x, f, z)
    B = (x+u*.86, f+v*.86, z+.95)
    rail(p, M, A, B, .034, '#c9b48a', 5)
    if p.sencilla:
        return
    sentido, franjas = PABELLONES[cual % len(PABELLONES)]
    total, n = sum(q for _, q in franjas), 7
    va = 0.
    P = lambda s, t: (A[0]+(B[0]-A[0])*(.22+.76*s)+.05*sin(7*t+cual)*t*(v or .3), A[1]+(B[1]-A[1])*(.22+.76*s)+.05*sin(6*t+2*s+cual)*t*(u or .3), A[2]+(B[2]-A[2])*(.22+.76*s)-.78*t-.05*sin(pi*s)*t)
    for c, q in franjas:
        a, b = va/total, (va+q)/total
        va += q
        for lado in S:
            pts, caras = [], []
            for i in range(n+1):
                for j in range(2):
                    k = a+(b-a)*j
                    s, t = (1-k, i/n) if sentido == 'h' else (1-i/n, k)
                    pts.append(tuple(w+lado*.003*h for w, h in zip(P(s, t), (v, u, 0))))
            caras = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(n)]
            p.malla('tela', pts, caras, color=c, suave=80)
            me = p.partes[-1][0]
            if (sum(t.normal.x*t.area for t in me.polygons) < 0) != (lado > 0):
                me.flip_normals()


def balcon(p, x0, x1, z, vuelo=1.3, techo=2.95, postes=4, telas=(), puntas=True):
    """Balcón corrido de madera verde con su tejadillo, sobre el muro donde está el lápiz."""
    box(p, G_, (x0+x1)/2, vuelo/2, z-.09, x1-x0, vuelo, .13, VERDE, .01)
    box(p, G_, (x0+x1)/2, vuelo-.03, z-.13, x1-x0+.06, .1, .26, VERDE2, .015)
    canes(p, x0+.15, x1-.15, 0, z-.16, vuelo, .8, VERDE)
    balaustrada(p, (x0+.06, vuelo-.08), (x1-.06, vuelo-.08), z)
    for x in (x0+.06, x1-.06):
        balaustrada(p, (x, .02), (x, vuelo-.08), z)
    for i in range(postes+1):
        x = x0+.06+(x1-x0-.12)*i/postes
        box(p, G_, x, vuelo-.08, z+techo/2, .11, .11, techo, VERDE, .012)
        if not p.sencilla:
            p.moldura(G_, (x, vuelo-.08, z+techo-.12), [(-.05, -.16), (.05, -.16), (.05, .06), (-.05, .06)], .62, color=VERDE, bisel=.01)
    box(p, G_, (x0+x1)/2, vuelo-.08, z+techo+.02, x1-x0+.3, .14, .16, VERDE, .01)
    if puntas:
        faldon(p, (x0-.35, vuelo+.38, z+techo+.03), (x1+.35, vuelo+.38, z+techo+.03), (x1+.35, 0, z+techo+.8), (x0-.35, 0, z+techo+.8), semilla=int(x0*3) % 5)
        for x in (x0-.33, x1+.33):
            p.malla(G_, [(x, 0, z+techo+.02), (x, vuelo+.3, z+techo+.02), (x, 0, z+techo+.7)], [(0, 1, 2)], color=VERDE2)
            p.malla(G_, [(x, 0, z+techo+.02), (x, vuelo+.3, z+techo+.02), (x, 0, z+techo+.7)], [(2, 1, 0)], color=VERDE2)
    for x, c in telas:
        bandera(p, x, vuelo-.02, z+.9, c)


def farol(p, x=0., f=0., z=0.):
    """Farol de pared: brazo de hierro y caja de vidrio de cuatro caras."""
    box(p, I, x, f+.02, z, .12, .04, .42, HIERRO_, .01)
    p.tubo(I, [(x, f+.03, z+.1), (x, f+.28, z+.3), (x, f+.52, z+.26)], .017, 6, color=HIERRO_)
    if not p.sencilla:
        p.tubo(I, [(x, f+.03, z-.12), (x, f+.2, z-.04), (x, f+.3, z+.24)], .012, 5, color=HIERRO_)
    p.torno(I, (x, f+.52, z+.08), [(.17, 0), (.19, .02), (.03, .17), (.012, .22)], 4, giro=45, color=HIERRO_)
    p.torno('luz', (x, f+.52, z-.27), [(.09, 0), (.145, .35)], 4, giro=45, color='#ffd9a0')
    p.torno(I, (x, f+.52, z-.33), [(.03, 0), (.1, .05), (.1, .07)], 4, giro=45, color=HIERRO_)


# ------------------------------------------------------------------ casona
C0, C1, FONDO = -2.4, 22.4, -17.2
ARCOS, LADO = [-.5+3*i for i in range(8)], [-1.85, -4.85, -7.85]
PUERTAS_ALTAS, VENTANAS = (.2, 3., 5.8, 8.6, 11.4), (14.5, 16.25, 18.)


def casona(p):
    altos = [(x, ALTO+.14, 1.4, 2.5) for x in PUERTAS_ALTAS]+[(20.6, ALTO+.14, 1.4, 2.5)]+[(x, 5.75, .95, 1.9) for x in VENTANAS]
    arcada(p, ARCOS, C0, C1, ALERO, altos=altos)
    for x, z, w, h in altos:
        largo = h > 2
        ventana(p, x, z, w, h, False, 0, .28, 2, 4 if largo else 3, c=VERDE, m=G_, ancho=.1, sale=.05, repisa=not largo)
        if not largo:
            box(p, U_, x, .12, z-.14, w+.5, .34, .16, HUESO, .02)
            if not p.sencilla:
                p.moldura(U_, (x, 0, z-.22), [(-.02, 0), (.26, 0), (.2, -.12), (.06, -.26), (-.02, -.3)], w+.2, color=CAL)
    for i in range(9):
        columna(p, -2+3*i, -.35)
    cornisa(p, C0, C1, 4.42, .2, .1, HUESO, U_, 0, (1, 0))
    cornisa(p, C0, C1, ALERO-.42, .4, .22, HUESO, U_, 0, (1, 1))
    # Costado norte: tres arcos y encima el balcón que dobla la esquina.
    cara(p, 'n', C0)
    lados = [(-2.2, ALTO+.14, 1.4, 2.5), (-6., 5.75, .95, 1.9), (-8.3, 5.75, .95, 1.9)]
    arcada(p, LADO, -9.6, 0, ALERO, altos=lados)
    for x, z, w, h in lados:
        ventana(p, x, z, w, h, False, 0, .28, 2, 4 if h > 2 else 3, c=VERDE, m=G_, ancho=.1, sale=.05, repisa=h < 2)
        if h < 2:
            reja(p, x, z, w, h, .12)
    tapia(p, U_, -17.2, -9.6, 8.75, ALERO, .4)
    cornisa(p, -9.6, 0, 4.42, .2, .1, HUESO, U_, 0, (0, 1))
    cornisa(p, -17.2, 0, ALERO-.42, .4, .22, HUESO, U_, 0, (1, 1))
    p.mover()
    for f in (-3.35, -6.35):
        columna(p, -2, f)
    box(p, U_, -2., -9.38, 1.31, .7, .5, 2.62, CAL, .02)
    # Tejadillo del costado, sobre los arcos.
    cara(p, 'n', C0)
    faldon(p, (-9.6, .95, 4.5), (-4.75, .95, 4.5), (-4.75, 0, 4.92), (-9.6, 0, 4.92), semilla=3)
    canes(p, -9.4, -4.95, 0, 4.48, .85, .7)
    # Costado sur y espalda.
    cara(p, 's', C1)
    tapia(p, U_, 0, 17.2, -1.5, ALERO, .4, [(u, 7.3, 1., 1.5) for u in (6.6, 9.8, 13.)])
    for u in (6.6, 9.8, 13.):
        ventana(p, u, 7.3, 1., 1.5, False, 0, .22, 2, 3, c=VERDE, m=G_, ancho=.1)
    cornisa(p, 0, 17.2, ALERO-.42, .4, .22, HUESO, U_, 0, (1, 1))
    cara(p, 'e', 0, FONDO)
    tras = [(-x, 0, 2.8, 3.5, True) for x in (6.9, 10.5, 14.1)]+[(-x, 5.9, 1., 1.7) for x in (.4, 3., 18.2, 20.4)]
    tapia(p, U_, -22.4, 2.4, -1.5, ALERO, .4, tras)
    for x, z, w, h, *arco in tras:
        if arco:
            marco(p, x, z, w, h, True, ARENISCA, K, -.4, .2, -.36, .4)
        else:
            ventana(p, x, z, w, h, False, 0, .22, 2, 3, c=VERDE, m=G_, ancho=.1)
    cornisa(p, -22.4, 2.4, ALERO-.42, .4, .22, HUESO, U_, 0, (1, 1))
    p.mover()
    for x in (6.9, 10.5, 14.1):
        marco(p, x, 0, 2.8, 3.5, True, ARENISCA, K, FONDO+.4, .2, .07)
    # Tejadillo, cuerpo alto retirado y cubierta.
    for q, a, b, w in (('o', C0, C1, 0), ('n', FONDO, 0, C0), ('s', 0, 17.2, C1), ('e', -22.4, 2.4, FONDO)):
        cara(p, q, w if q in 'ns' else 0, w if q in 'oe' else 0)
        canes(p, a+.1, b-.1, 0, ALERO+.02, 1.)
    p.mover()
    falda(p, (C0-1, C1+1, FONDO-1, 1), (-.7, 20.7, -15.5, -1.7), ALERO, 1.05)
    bajas = [1.+3.15*i for i in range(7)]
    for q, a, b, w, vs in (('o', -.7, 20.7, -1.7, bajas), ('e', -20.7, .7, -15.5, [-x for x in bajas]), ('n', -15.5, -1.7, -.7, (-4.2, -8.6, -13.)), ('s', 1.7, 15.5, 20.7, (4.2, 8.6, 13.))):
        cara(p, q, w if q in 'ns' else 0, w if q in 'oe' else 0)
        v = [(x, 11.2, 1.9, .86) for x in vs]
        tapia(p, U_, a, b, 10.5, CORONA+.05, .3, v)
        for x, z, w_, h in v:
            ventana(p, x, z, w_, h, False, 0, .18, 4, 1, c=VERDE, m=G_, ancho=.07, sale=.04, repisa=False)
        canes(p, a+.1, b-.1, 0, CORONA+.02, 1.)
    p.mover()
    cuatro_aguas(p, -.7, 20.7, -15.5, -1.7, CORONA, .38, 1., semilla=3)
    chimenea(p, 3.6, -5.2, 12.8, 15.6)
    chimenea(p, 17., -9.6, 12.8, 15.9)


def balcones(p):
    """El balcón largo que dobla la esquina, el chico de la punta y el del ala, con sus banderas."""
    z, v, x0, x1, t = ALTO+.14, 1.3, -3.7, 12.9, 2.9
    # Piso, vigas y baranda.
    box(p, G_, (x0+x1)/2, v/2, z-.09, x1-x0, v, .13, VERDE, .01)
    box(p, G_, (x0+C0)/2, -2.2, z-.09, C0-x0, 4.4, .13, VERDE, .01)
    box(p, G_, (x0+x1)/2, v-.03, z-.13, x1-x0+.06, .1, .26, VERDE2, .015)
    box(p, G_, x0+.03, -1.55, z-.13, .1, 5.76, .26, VERDE2, .015)
    canes(p, C0+.2, x1-.15, 0, z-.16, v, .8, VERDE)
    cara(p, 'n', C0)
    canes(p, -4.25, 0, 0, z-.16, v, .8, VERDE)
    p.mover()
    balaustrada(p, (x0+.08, v-.08), (x1-.06, v-.08), z)
    balaustrada(p, (x1-.06, .02), (x1-.06, v-.08), z)
    balaustrada(p, (x0+.08, -4.34), (x0+.08, v-.08), z)
    balaustrada(p, (x0+.08, -4.34), (C0, -4.34), z)
    postes = [(x0+.08+(x1-x0-.14)*i/6, v-.08, 0) for i in range(7)]+[(x0+.08, -1.5, 90), (x0+.08, -4.34, 90)]
    for x, f, g in postes:
        box(p, G_, x, f, z+t/2, .12, .12, t, VERDE, .012)
        if not p.sencilla:
            box(p, G_, x, f, z+t-.1, *((.66, .11) if not g else (.11, .66)), .15, VERDE, .03)
    box(p, G_, (x0+x1)/2, v-.08, z+t+.02, x1-x0+.2, .14, .16, VERDE, .01)
    box(p, G_, x0+.08, -1.55, z+t+.02, .14, 5.8, .16, VERDE, .01)
    e, za, zb = .4, z+t+.03, z+t+.82
    faldon(p, (x0-e, v+e, za), (x1+e, v+e, za), (x1+e, 0, zb), (C0, 0, zb), semilla=2)
    faldon(p, (x0-e, -4.75, za), (x0-e, v+e, za), (C0, 0, zb), (C0, -4.75, zb), semilla=4)
    caballete(p, (x0-e, v+e, za+.07), (C0, 0, zb+.06))
    for i, x in enumerate((-2.6, -1.2, .3, 1.7, 3.1, 4.6, 6., 7.4, 8.9, 10.3, 11.8)):
        bandera(p, x, v-.02, z+.9, i)
    for i, f in enumerate((-.5, -2.2, -3.6)):
        bandera(p, x0+.04, f, z+.9, 11-i, (-1, 0))
    balcon(p, 19., 22.3, z, 1.2, t, 2, ((19.6, 3), (20.6, 0), (21.6, 6)))
    p.mover(0, -9)
    balcon(p, -20.6, -10.2, ALTO, 1.25, 2.72, 4, ((-19.8, 1), (-18.2, 4), (-15.4, 0), (-12.6, 2), (-11., 9)))
    p.mover()


# ------------------------------------------------------------------ ala norte
def ala(p):
    a, b, f0, f1, ale = -21.4, -9.4, -17.6, -9., 9.35
    # Cuerpo del café.
    p.mover(0, f1)
    bajos = [(x, .1, 1.15, 1.6) for x in (-18.4, -15.4, -12.4)]
    puertas = [(x, ALTO, 1.3, 2.4) for x in (-19.3, -16.7, -14.1, -11.5)]
    atico = [(x, 8.02, .95, .84) for x in (-19.1, -17.9, -12.9, -11.7)]
    tapia(p, U_, a, b, -1.5, ale, .4, bajos+puertas+atico)
    for x, z, w, h in bajos:
        ventana(p, x, z, w, h, False, 0, .24, 2, 3, c=VERDE, m=G_, ancho=.12)
        reja(p, x, z, w, h, .12)
    for i, (x, z, w, h) in enumerate(puertas):
        if i in (0, 3):
            ventana(p, x, z, w, h, False, 0, .24, 2, 4, c=VERDE, m=G_, ancho=.1, sale=.05, repisa=False)
            continue
        marco(p, x, z, w, h, False, HUESO, K, 0, .1, .05)
        for s in S:
            # Hojas abiertas contra el muro de adentro.
            p.mover(x+s*w/2, f1-.4, 0, giro=s*8)
            frame(p, G_, s*.33, -.05, z+.02, .64, h-.05, .07, .05, VERDE)
            p.lamina(V, (s*.33, -.05, z+h/2), .52, h-.2)
            if not p.sencilla:
                for q in (.28, .52, .76):
                    box(p, G_, s*.33, -.05, z+h*q, .52, .04, .035, VERDE, 0)
            p.mover(0, f1)
    for x, z, w, h in atico:
        ventana(p, x, z, w, h, False, 0, .2, 2, 2, c=VERDE, m=G_, ancho=.07, sale=.04, repisa=False)
    for i in range(6):
        x = a+.18+(b-a-.36)*i/5
        if i in (0, 5):
            box(p, U_, x, .05, (ale-1.4)/2, .36, .12, ale+1.4, HUESO, .02)
    box(p, U_, (a+b)/2, .02, -.95, b-a, .05, 1.1, TERRACOTA, .01)
    cornisa(p, a, b, 7.7, .18, .08, HUESO, U_)
    cornisa(p, a, b, ale-.36, .34, .2, HUESO, U_, 0, (1, 0))
    canes(p, a+.1, -2.6, 0, ale+.02, .92)
    # Tramo de ladrillo a la vista con su zócalo de piedra.
    p.mover(0, -9.6)
    vs = [(-4.7, 5.15, 1., 1.95), (-4.7, 7.95, .95, .95)]
    tapia(p, B, b, -2.4, .5, ale, .8, vs, '#f0bb98')
    box(p, 'piedra', (b-2.4)/2, -.02, -.45, -2.4-b, .1, 1.9, '#7d6b4e', 0)
    if not p.sencilla:
        for j in range(5):
            for i in range(7):
                x0 = b+i+(.5 if j % 2 else 0)
                w = min(-2.42-x0, .97)
                if w > .2:
                    box(p, 'piedra', x0+w/2, .06, -1.3+j*.38+.18, w, .2, .36, ('#ead6ac', '#d9c090', '#f4e4c0', '#c9b083')[(i*3+j) % 4], .05)
    else:
        box(p, 'piedra', (b-2.4)/2, .06, -.45, -2.4-b, .2, 1.9, '#e2cda2', 0)
    for x, z, w, h in vs:
        ventana(p, x, z, w, h, False, 0, .24, 2, 3, c=VERDE, m=G_, cm='#b98563', ancho=.1)
        reja(p, x, z, w, h, .12)
    # Medallón: el sol asomado sobre las dos cimas.
    p.torno('piedra', (-7.2, .0, 2.1), [(.95, 0), (.95, .1), (.86, .14), (.8, .09), (.78, .09)], 40, cabeceo=90, color='#cbb489')
    p.placa('piedra', (-7.2, .06, 2.1), [(-.72, -.28), (-.4, .06), (-.24, -.06), (.12, .34), (.3, .16), (.42, .22), (.72, -.28), (.4, -.62), (-.4, -.62)], .1, bisel=.02, color='#a98d62')
    disc(p, 'piedra', .0-7.2-.26, .06, 2.42, .2, .1, '#d8c193', 18)
    if not p.sencilla:
        for i in range(9):
            g = pi*i/8
            rail(p, 'piedra', (-7.46+.26*cos(g), .13, 2.42+.26*sin(g)), (-7.46+.4*cos(g), .13, 2.42+.4*sin(g)), .035, '#d8c193')
    p.mover()
    # Costados y espalda.
    cara(p, 'n', a)
    tapia(p, U_, f0, f1, -1.5, ale, .4)
    cornisa(p, f0, f1, ale-.36, .34, .2, HUESO, U_, 0, (1, 1))
    canes(p, f0+.1, f1-.1, 0, ale+.02, .92)
    cara(p, 'e', 0, f0)
    detras = [(15., ALTO, 2.4, 2.6), (20., 5.6, 1., 1.6), (10.8, 5.6, 1., 1.6), (6.4, 5.6, 1., 1.6)]
    tapia(p, U_, 2.4, -a, -1.5, ale, .4, detras)
    for x, z, w, h in detras[1:]:
        ventana(p, x, z, w, h, False, 0, .22, 2, 3, c=VERDE, m=G_, ancho=.1)
    cornisa(p, 2.4, -a, ale-.36, .34, .2, HUESO, U_, 0, (0, 1))
    canes(p, 2.6, -a-.1, 0, ale+.02, .92)
    p.mover()
    marco(p, -15, ALTO, 2.4, 2.6, False, ARENISCA, K, f0+.4, .18, .06)
    cuatro_aguas(p, a, -.72, f0, f1, ale, .36, .95, solo=True, semilla=6)
    chimenea(p, -12.2, -11.4, 9.9, 12.4)
    torreon(p)


def torreon(p):
    """Cuerpo de la taquilla vieja, con remate de curva y contracurva."""
    a, b, f0, f1 = -27., -21.4, -16., -8.4
    c = (a+b)/2
    p.mover(0, f1)
    v = [(c, 4.1, 1.6, 2.2), (c+.35, TERRAZA, 1.5, 2.35)]
    tapia(p, U_, a, b, -1.5, 7.7, .4, v)
    ventana(p, *v[0], False, 0, .24, 2, 3, c=VERDE, m=G_, ancho=.12)
    reja(p, *v[0], .14)
    faldon(p, (c-1.15, .5, 6.52), (c+1.15, .5, 6.52), (c+1.15, 0, 6.8), (c-1.15, 0, 6.8), semilla=1)
    hoja_verde(p, *v[1])
    marco(p, *v[1], False, HUESO, K, 0, .14, .06)
    p.placa(M, (c+.35, .02, 1.78), [(-.78, -.2), (-.78, .16), (-.62, .24), (.62, .24), (.78, .16), (.78, -.2)], .06, bisel=.01, color='#26231d')
    if not p.sencilla:
        letrero(p, 'TAQUILLA', c+.35, .08, 1.7, .2, '#efe2c0')
    # Remate: hombros rectos, curva hundida y medio círculo con su óculo.
    n, r, zc = 4 if p.sencilla else 12, 1.2, 8.75
    arco = [(c+r*cos(pi*i/n), zc+r*sin(pi*i/n)) for i in range(n+1)]
    derecha = [(b, 7.7), (b, 8.32), (c+2.1, 8.32)]+[(c+2.1-.9*sin(pi/2*i/n), 8.32+.43*(1-cos(pi/2*i/n))) for i in range(1, n+1)]
    izquierda = [(2*c-x, z) for x, z in derecha[::-1]]
    perfil = derecha+arco[1:-1]+izquierda
    hueco = .42
    m = 6 if p.sencilla else 18
    for s in S:
        # Medio remate a cada lado del óculo.
        medio = [(x, z) for x, z in perfil if s*(x-c) > -1e-6]
        borde = medio if s > 0 else medio[::-1]
        ojo = [(c+s*hueco*sin(pi*i/m), 9.05+hueco*cos(pi*i/m)) for i in range(m+1)]
        p.placa(U_, (0, -.4, 0), [(c, 7.7), *borde, *([(c, zc+r)] if abs(borde[-1][0]-c) > .01 else []), *ojo], .4, bisel=0, color=CAL)
    disc(p, V, c, -.25, 9.05, hueco, .02, '#ffffff', 22)
    p.torno(U_, (c, 0, 9.05), [(.42, -.05), (.42, .06), (.5, .09), (.6, .09), (.64, .04), (.64, -.05), (.42, -.05)], 28, cabeceo=90, tapas=False, color=HUESO)
    filo = [(-.44, 0), (.09, 0), (.13, .04), (.13, .1), (-.44, .1)]
    puntos = [(x, z) for x, z in perfil[1:-1]]
    sweep(p, [[(x, d, z+h) for d, h in filo] for x, z in puntos], HUESO, (), U_)
    cornisa(p, a, b, 7.36, .3, .16, HUESO, U_, 0, (1, 0))
    box(p, U_, c, .02, -.95, b-a, .05, 1.1, TERRACOTA, .01) if p.sencilla else [box(p, U_, x, .02, -.95, w, .05, 1.1, TERRACOTA, .01) for x, w in ((a+1.15, 2.3-.05), (b-.55, 1.1))]
    cara(p, 'n', a)
    tapia(p, U_, f0, f1, -1.5, 8.3, .4, [(-12.2, 4.3, 1., 1.6)])
    ventana(p, -12.2, 4.3, 1., 1.6, False, 0, .22, 2, 3, c=VERDE, m=G_, ancho=.1)
    cornisa(p, f0, f1, 7.36, .3, .16, HUESO, U_, 0, (1, 1))
    cara(p, 'e', 0, f0)
    tapia(p, U_, -b, -a, -1.5, 8.3, .4)
    p.mover()
    faldon(p, (a+.4, f0-.3, 7.75), (b, f0-.3, 7.75), (b, f1-.45, 8.2), (a+.4, f1-.45, 8.2), semilla=4)
    # Tapia del jardín, con su albardilla de teja.
    p.mover(0, -9)
    tapia(p, U_, -31, a, -1.8, 1.05, .4)
    faldon(p, (-31.1, .2, 1.05), (a, .2, 1.05), (a, -.2, 1.26), (-31.1, -.2, 1.26), semilla=2, alero=True, canto=.05)
    faldon(p, (a, -.6, 1.05), (-31.1, -.6, 1.05), (-31.1, -.2, 1.26), (a, -.2, 1.26), semilla=3, alero=True, canto=.05)
    p.mover()


# ------------------------------------------------------------------ espadaña
def campana(p, x, f, z, k=1.):
    p.torno('esmalte', (x, f, z), [(.36*k, 0), (.33*k, .06*k), (.25*k, .2*k), (.2*k, .4*k), (.17*k, .5*k), (.06*k, .57*k), (0, .58*k)], 18, color='#8a6a35')
    box(p, M, x, f, z+.64*k, .8*k, .12, .13, '#5a3a22', .01)
    rail(p, I, (x, f, z-.1*k), (x, f, z+.3*k), .05, '#4a3a22')


def espadana(p):
    a, b, f0, f1 = 22.4, 26., -4.4, -1.2
    c = (a+b)/2
    for q, u0, u1, w, vs in (('o', a, b, f1, [(c, 5.6, 1.05, 2.3, True), (c, .2, 1.2, 2.2, True)]), ('s', -f1, -f0, b, [(2.8, 6.4, .8, 1.6, True)]), ('e', -b, -a, f0, [])):
        cara(p, q, w if q in 'ns' else 0, w if q in 'oe' else 0)
        tapia(p, U_, u0, u1, -1.6, 11.2, .45, vs)
        for v in vs:
            ventana(p, *v, 0, .3, 2, 3, c=VERDE, m=G_, ancho=.14)
        cornisa(p, u0, u1, 4.42, .2, .1, HUESO, U_, 0, (1, 1))
        cornisa(p, u0, u1, 10.7, .5, .32, HUESO, U_, 0, (1, 1))
        box(p, U_, (u0+u1)/2, .02, -.55, u1-u0, .05, 2., TERRACOTA, .01)
    cara(p, 'n', a)
    tapia(p, U_, f0, f1, ALERO-.2, 11.2, .4)
    cornisa(p, f0, f1, 10.7, .5, .32, HUESO, U_, 0, (1, 1))
    p.mover()
    box(p, U_, c, (f0+f1)/2, 11.22, b-a+.3, f1-f0+.3, .1, HUESO, .01)
    # Dos ojos abajo, uno arriba y remate redondo.
    g, fr = .95, -2.3
    p.mover(0, fr)
    v1, v2 = [(c-.85, 11.75, .95, 1.75, True), (c+.85, 11.75, .95, 1.75, True)], [(c, 14.35, .95, 1.7, True)]
    tapia(p, U_, a+.05, b-.05, 11.2, 13.9, g, v1)
    tapia(p, U_, c-1., c+1., 14.05, 16.1, g, v2)
    n = 5 if p.sencilla else 14
    p.placa(U_, (c, -g, 16.1), [(1.*cos(pi*i/n), .72*sin(pi*i/n)) for i in range(n+1)], g, bisel=0, color=CAL)
    for s in S:
        # Aleta curva que baja del cuerpo de arriba al de abajo.
        p.placa(U_, (c+s*.98, -g+.1, 14.05), [(0, 0), (s*.72, 0), (s*.72, .1)]+[(s*(.72-.72*sin(pi/2*i/n)), .1+1.15*(1-cos(pi/2*i/n))) for i in range(1, n+1)], g-.2, bisel=0, color=CAL)
        p.torno(U_, (c+s*1.5, -g/2, 14.05), [(.16, 0), (.16, .08), (.08, .16), (.17, .32), (.13, .48), (0, .56)], 14, color=HUESO)
    for x0, x1, z, h, d in ((a+.05, b-.05, 13.72, .34, .2), (c-1., c+1., 15.86, .26, .16)):
        cornisa(p, x0, x1, z, h, d, HUESO, U_, 0, (1, 1))
    for x, z, w, h, _ in v1+v2:
        marco(p, x, z, w, h, True, HUESO, U_, 0, .12, .05)
        campana(p, x, -g/2, z+.62, .82)
    cara(p, 'e', 0, fr-g)
    for x0, x1, z, h, d in ((-b+.05, -a-.05, 13.72, .34, .2), (-c-1., -c+1., 15.86, .26, .16)):
        cornisa(p, x0, x1, z, h, d, HUESO, U_, 0, (1, 1))
    for x, z, w, h, _ in v1+v2:
        marco(p, -x, z, w, h, True, HUESO, U_, 0, .12, .05)
    p.mover()
    for q, w in (('s', b-.05), ('n', a+.05)):
        cara(p, q, w)
        cornisa(p, *((-fr, -fr+g) if q == 's' else (fr-g, fr)), 13.72, .34, .2, HUESO, U_, 0, (1, 1))
    p.mover()
    p.torno(U_, (c, fr-g/2, 16.78), [(.24, 0), (.24, .1), (.13, .2), (.2, .38), (.16, .52), (0, .6)], 14, color=HUESO)
    cross(p, c, fr-g/2, 17.3, 1.2)
    # Anexo de servicio.
    d, e0, e1, al = 30., -14., -4.4, 4.5
    p.mover(0, e1)
    vs = [(28.4, .4, 1.1, 1.7)]
    tapia(p, U_, b, d, -1.6, al, .4, vs)
    ventana(p, *vs[0], False, 0, .24, 2, 3, c=VERDE, m=G_, ancho=.12)
    reja(p, *vs[0], .13)
    box(p, U_, (b+d)/2, .02, -.55, d-b, .05, 2., TERRACOTA, .01)
    canes(p, b+.1, d-.1, 0, al+.02, .82)
    cara(p, 's', d)
    vs = [(7., TERRAZA, 2.8, 2.9), (11.6, .4, 1.1, 1.7)]
    tapia(p, U_, -e1, -e0, -1.6, al, .4, vs)
    hoja_verde(p, *vs[0])
    marco(p, *vs[0], False, HUESO, K, 0, .16, .06)
    ventana(p, *vs[1], False, 0, .24, 2, 3, c=VERDE, m=G_, ancho=.12)
    canes(p, -e1+.1, -e0-.1, 0, al+.02, .82)
    cara(p, 'e', 0, e0)
    tapia(p, U_, -d, -a, -1.6, al, .4)
    canes(p, -d+.1, -a-.1, 0, al+.02, .82)
    p.mover()
    x0, x1, y0, y1, k = a, d+.85, e0-.85, e1+.85, .36
    m, h = (y0+y1)/2, (y1-y0)/2
    faldon(p, (x0, y1, al), (x1, y1, al), (x1-h, m, al+h*k), (x0, m, al+h*k), semilla=1)
    faldon(p, (x1, y0, al), (x0, y0, al), (x0, m, al+h*k), (x1-h, m, al+h*k), semilla=2)
    faldon(p, (x1, y1, al), (x1, y0, al), (x1-h, m, al+h*k), (x1-h, m, al+h*k), semilla=3)
    caballete(p, (x0, m, al+h*k+.05), (x1-h, m, al+h*k+.05))
    for f in (y0, y1):
        caballete(p, (x1, f, al+.07), (x1-h, m, al+h*k+.05))


# ------------------------------------------------------------------ sala
def zocalo(p, x0, x1, vanos=(), alto=1.05, f=0.):
    borde = x0
    for x, w in sorted(vanos)+[(x1, 0)]:
        if x-w/2 > borde+.02:
            box(p, U_, (borde+x-w/2)/2, f+.012, alto/2, x-w/2-borde, .03, alto, TERRACOTA, .006)
            box(p, U_, (borde+x-w/2)/2, f+.02, alto+.03, x-w/2-borde, .05, .06, HUESO, .008)
        borde = max(borde, x+w/2)


def sala(p):
    """Corredor de arcos, taquilla y sala de espera: lo que hay de los arcos para adentro."""
    m, techo = -3.7, 4.35
    entradas = [(x, 0, 2.2, 3.1, True) for x in (11.5, 14.5, 17.5)]
    cajas = [(x, 1.08, 1.75, 1.35) for x in (2.5, 5.5)]
    fijas = [(20.5, .95, 1.2, 1.9)]
    p.mover(0, m)
    tapia(p, U_, 1.3, 22.4, 0, techo, .4, entradas+cajas+fijas)
    zocalo(p, 1.3, 22.4, [(x, w+.4) for x, _, w, *_ in entradas])
    for q in entradas:
        marco(p, *q, ARENISCA, K, 0, .2, .07)
    ventana(p, *fijas[0], False, 0, .2, 2, 3, c=VERDE, m=G_, ancho=.12)
    for x, z, w, h in cajas:
        marco(p, x, z, w, h, False, ARENISCA, K, 0, .14, .06)
        p.lamina(V, (x, -.2, z+h/2+.12), w, h-.24)
        box(p, M, x, .02, z-.04, w+.34, .62, .07, '#7a4a2a', .015)
        for s in (-1, 0, 1):
            box(p, G_, x+s*(w/2-.03), -.18, z+h/2, .06, .07, h, VERDE, 0)
        box(p, G_, x, -.18, z+.27, w, .07, .05, VERDE, 0)
    p.placa(G_, (4., .02, 3.05), [(-1.7, -.2), (-1.7, .2), (-1.5, .32), (1.5, .32), (1.7, .2), (1.7, -.2)], .07, bisel=.012, color=VERDE)
    p.placa(M, (8.7, .02, 1.5), [(-.75, 0), (-.75, 1.7), (.75, 1.7), (.75, 0)], .06, bisel=.012, color='#6a3f24')
    p.placa('liso', (8.7, .08, 1.58), [(-.67, 0), (-.67, 1.54), (.67, 1.54), (.67, 0)], .012, bisel=0, color='#efe4c8')
    if not p.sencilla:
        letrero(p, 'TAQUILLA', 4., .09, 2.93, .26, '#f1e4c2')
        letrero(p, 'TARIFAS', 8.7, .1, 2.86, .13, '#5b2018')
        for i in range(6):
            box(p, 'liso', 8.7-.2, .097, 2.68-i*.17, .62, .006, .045, '#8a7a5e', 0)
            box(p, 'liso', 8.7+.42, .097, 2.68-i*.17, .24, .006, .05, '#a23a26', 0)
    cara(p, 'n', 1.3)
    lado = [(-6.7, 1.08, 1.75, 1.35)]
    tapia(p, U_, -9.6, m, 0, techo, .4, lado)
    zocalo(p, -9.6, m)
    for x, z, w, h in lado:
        marco(p, x, z, w, h, False, ARENISCA, K, 0, .14, .06)
        p.lamina(V, (x, -.2, z+h/2), w, h)
        for s in (-1, 0, 1):
            box(p, G_, x+s*(w/2-.03), -.18, z+h/2, .06, .07, h, VERDE, 0)
        box(p, M, x, .02, z-.04, w+.34, .5, .07, '#7a4a2a', .015)
    # Fondo del corredor del costado y paso a la escalera.
    p.mover(0, -9.6)
    tapia(p, U_, C0, 1.7, 0, techo, .8)
    zocalo(p, C0, 1.3)
    # Cuartito de la taquilla.
    p.mover()
    box(p, M, 4.1, -4.75, .52, 5.2, .55, 1.04, '#7a4a2a', .02)
    box(p, M, 4.1, -4.72, 1.06, 5.3, .7, .06, '#9a6238', .012)
    for x in (2.5, 5.5):
        box(p, 'liso', x+.45, -4.8, 1.27, .5, .06, .34, '#23282a', .02)
        box(p, 'liso', x+.45, -4.75, 1.14, .2, .2, .08, '#23282a', .01)
    tapia(p, U_, 1.7, 7.1, 0, techo, .2, f=-8.9)
    cara(p, 's', 7.1)
    tapia(p, U_, 4.1, 9.1, 0, techo, .2, [(7.6, 0, .95, 2.2)])
    zocalo(p, 4.1, 9.1, [(7.6, 1.2)])
    hoja_verde(p, 7.6, 0, .95, 2.2, -.05, 1)
    marco(p, 7.6, 0, .95, 2.2, False, ARENISCA, K, 0, .12, .05)
    cara(p, 'e', 0, -9.1)
    tapia(p, U_, -7.1, -1.3, 0, techo, .2)
    zocalo(p, -7.1, -1.3)
    p.mover(0, -4.1)
    # Zócalos de las caras de adentro.
    cara(p, 'e', 0, -4.1)
    zocalo(p, -22., -7.1, [(-x, 2.6) for x in (11.5, 14.5, 17.5)])
    for q in entradas:
        marco(p, -q[0], *q[1:], ARENISCA, K, 0, .2, .07)
    cara(p, 'n', 22.)
    zocalo(p, -16.8, -4.1)
    zocalo(p, -3.7, -.6)
    p.mover(0, -16.8)
    zocalo(p, 1.3, 22., [(x, 3.2) for x in (6.9, 10.5, 14.1)])
    p.mover()
    # Cielo raso de tabla con vigas.
    box(p, M, 10., -8.65, techo+.03, 24.8, 16.4, .06, RASO, 0)
    n = 6 if p.sencilla else 16
    for i in range(n+1):
        x = -2.+24.*i/n
        a = -9.6 if x < 1.4 else -16.8
        box(p, M, x, (a-.6)/2, techo-.1, .16, -.6-a, .22, '#b5845a', .012)
    box(p, M, 14.55, -10.3, techo-.27, 14.9, .24, .26, '#a3734a', .015)
    for x in (12., 17.4):
        box(p, M, x, -10.3, (techo-.4)/2, .22, .22, techo-.4, '#b5845a', .015)
        box(p, K, x, -10.3, .12, .42, .42, .24, PIEDRA_, .02)
        box(p, M, x, -10.3, techo-.5, 1.1, .2, .2, '#a3734a', .03)
    # Escalera: muro de atrás, dintel, peldaños de ladrillo con huella de piedra y pasamanos.
    p.mover(0, -13.6)
    tapia(p, U_, -9.4, 1.7, 0, 8.7, .3, c=CAL)
    p.mover()
    cara(p, 's', 1.3)
    tapia(p, U_, 9.6, 17.2, 0, 4.4, .3, [(12., 0, 3.2, 4.0)])
    cara(p, 'n', .95)
    tapia(p, U_, -13.6, -10.4, 4.3, 8.7, .2)
    p.mover()
    k = 0
    for i in range(28):
        x = 1.-.3*(i+.5)-(1.1 if i >= 14 else 0)
        z = .17*(i+1)
        box(p, 'ladrillo', x, -12, z/2-.03, .3, 3.2, z-.06, '#f0bb98', 0)
        box(p, K, x+.012, -12, z-.025, .325, 3.2, .05, '#d9c6a0', .012)
    box(p, K, 1.-4.2-.55, -12, .17*14-.03, 1.1, 3.2, .06, '#d9c6a0', 0)
    box(p, 'ladrillo', -3.75, -12, .17*7-.06, 1.1, 3.2, .17*14-.12, '#f0bb98', 0)
    box(p, K, -8.95, -12, ALTO-.03, .95, 3.2, .06, '#d9c6a0', 0)
    for f in (-10.48, -13.52):
        p.tubo(M, [(1., f, 1.0), (-3.2, f, 3.38), (-4.3, f, 3.38), (-8.5, f, 5.76), (-9.3, f, 5.76)], .035, 8, color='#7a4a2a')
    box(p, M, -4.1, -12, 8.7, 10.6, 3.2, .06, RASO, 0)
    for i in range(0 if p.sencilla else 8):
        box(p, M, -8.9+i*1.35, -12, 8.6, .14, 3.2, .18, '#b5845a', .01)


def cafe(p):
    """El café del piso de arriba y el paso al teleférico."""
    a, b, f0, f1, z, t = -21., -9.8, -17.2, -9.4, ALTO, 7.86
    cara(p, 's', -9.4)
    tapia(p, U_, 9.4, 17.2, z-.3, t+.6, .4, [(12., z, 3.2, 2.7)])
    marco(p, 12., z, 3.2, 2.7, False, ARENISCA, K, 0, .18, .06)
    cara(p, 'n', b)
    marco(p, -12., z, 3.2, 2.7, False, ARENISCA, K, 0, .18, .06)
    p.mover()
    box(p, M, (a+b)/2, (f0+f1)/2, t+.03, b-a, f1-f0, .06, RASO, 0)
    for i in range(3 if p.sencilla else 9):
        x = a+.6+(b-a-1.2)*i/(2 if p.sencilla else 8)
        box(p, M, x, (f0+f1)/2, t-.1, .16, f1-f0, .2, '#b5845a', .012)
    for q, u0, u1, w, vs in (('e', -b, -a, f1, [(16.7, 1.4), (14.1, 1.4)]), ('s', -f1, -f0, a, []), ('n', f0, f1, b, [(-12., 3.4)]), ('o', a, b, f0, [(-15, 2.7)])):
        p.mover(*((0, w) if q in 'oe' else (w, 0)), z, giro=dict(o=0, n=-90, s=90, e=180)[q])
        zocalo(p, u0, u1, vs, .95)
    p.mover()
    # Barra con su vitrina, la estantería y el tablero de los precios.
    x0, x1, f = -21., -17.6, -16.2
    box(p, M, (x0+x1)/2, f, z+.5, x1-x0, .6, 1., '#7a4a2a', .02)
    box(p, K, (x0+x1)/2, f+.02, z+1.03, x1-x0+.1, .74, .06, '#e2d2ac', .015)
    if not p.sencilla:
        for i in range(4):
            panel(p, M, x0+.45+i*.83, f+.3, z+.5, .66, .74, .04, '#93592f')
        for i in range(5):
            # Vasos y tortas bajo campana.
            p.torno('liso', (x0+.4+i*.32, f+.05, z+1.06), [(.07, 0), (.085, .11), (.07, .11)], 10, color=('#efe4cc', '#d9b98a')[i % 2])
        p.torno(V, (x1-.5, f, z+1.08), [(.2, 0), (.2, .16), (.12, .26), (0, .3)], 18, color='#ffffff')
        p.torno('liso', (x1-.5, f, z+1.08), [(.16, 0), (.16, .1), (.1, .13)], 14, color='#8a4a2a')
        box(p, 'esmalte', x0+2.35, f-.05, z+1.3, .62, .42, .46, '#b9b4a6', .03)
        for s in S:
            p.torno('liso', (x0+2.35+s*.16, f+.2, z+1.24), [(.035, 0), (.035, .06)], 10, color='#26231d')
    for i in range(3):
        box(p, M, (x0+x1)/2, f0+.18, z+1.35+i*.45, x1-x0, .3, .045, '#7a4a2a', .01)
        if not p.sencilla:
            for j in range(11):
                c = ('#7c9a52', '#c9a24a', '#a23a26', '#3f6f7d', '#e9dfc6')[(i*3+j) % 5]
                p.torno('liso', (x0+.2+j*.3, f0+.18, z+1.375+i*.45), [(.05, 0), (.055, .16), (.02, .24), (.022, .31)] if (i+j) % 3 else [(.075, 0), (.08, .17), (.04, .2)], 9, color=c)
    p.placa(M, (-12.7, f0+.02, z+1.2), [(-.95, 0), (-.95, 1.35), (.95, 1.35), (.95, 0)], .05, bisel=.01, color='#26302a')
    if not p.sencilla:
        letrero(p, 'TINTO Y AGUAPANELA', -12.7, f0+.075, z+2.28, .12, '#f1e4c2', .008)
        for i in range(5):
            box(p, 'liso', -13., f0+.076, z+2.02-i*.17, .8, .006, .04, '#cfc7ae', 0)
            box(p, 'liso', -12.12, f0+.076, z+2.02-i*.17, .26, .006, .045, '#e2b33c', 0)
    # Vestíbulo: dos muros, cubierta plana y su antepecho.
    v = [(-19.67, -17.6), (-10.33, -17.6), (-10.33, -22.19), (-19.67, -18.61)]
    cara(p, 's', -10.33)
    tapia(p, U_, 17.6, 22.19, -1.5, 8.35, .3, [(19.6, z+.95, 1.1, 1.7)])
    ventana(p, 19.6, z+.95, 1.1, 1.7, False, 0, .2, 2, 3, c=VERDE, m=G_, ancho=.1)
    cara(p, 'n', -19.67)
    tapia(p, U_, -18.61, -17.6, -1.5, 8.35, .3)
    p.mover()
    p.malla(K, [(x, f, 8.05) for x, f in v]+[(x, f, 7.85) for x, f in v], [(0, 1, 2, 3), (7, 6, 5, 4)], color='#b9a98a')
    for x, f in ((-10.33, -19.9), (-19.67, -18.1)):
        box(p, K, x, f, 8.4, .5, 4.7 if f < -19 else 1.1, .12, HUESO, .02)


# ------------------------------------------------------------------ nave del funicular
def nave(p):
    """El andén sube en escalera al lado del vagón, bajo tres techos escalonados. Aquí `f` va de 0 a -18, cerro arriba."""
    A, L = 11, 18
    cuerpos = [(0, 6.2, 5.35), (6.2, 12.2, 7.95), (12.2, L, 10.55)]
    base = '#b7a27e'
    piso_en = lambda u: max(0, .4438*(u-2))
    ven = [(1.4, 1.1), (4.4, 1.9), (7.9, 3.5), (10.7, 4.7), (13.9, 6.1), (16.4, 7.2)]
    for sur in (0, 1):
        if sur:
            cara(p, 's', A)
        else:
            cara(p, 'n', 0)
        s = 1 if sur else -1
        for a, b, alto in cuerpos:
            x0, x1 = sorted((s*a, s*b))
            pie = piso_en(a)-.1 if a else -.1
            v = [(s*q, z, 1.2, 2.2, True) for q, z in ven if a < q < b]
            tapia(p, U_, x0, x1, pie, alto, .4, v)
            tapia(p, K, x0, x1, -2.2, pie, .5, f=.1, c=base)
            cornisa(p, x0, x1, pie-.08, .2, .16, HUESO, K, .08)
            cornisa(p, x0, x1, alto-.34, .34, .26, CAL, U_)
            for x, z, w, h, _ in v:
                ventana(p, x, z, w, h, True, 0, .2, 2, 3, c=VERDE, m=G_)
            for q in (a+.2, b-.2):
                box(p, U_, s*q, .06, (pie+alto-.3)/2, .4, .16, alto-.3-pie, CAL, .02)
    p.mover()
    # Techos a dos aguas y los triángulos que asoman entre uno y otro.
    for i, (a, b, alto) in enumerate(cuerpos):
        f0, f1 = -b-(.5 if i == 2 else -.02), -a+(.45 if i else 0)
        sube, e = 2.3, .55
        k = e*sube/(A/2)
        faldon(p, (-e, f0, alto-k), (-e, f1, alto-k), (A/2, f1, alto+sube), (A/2, f0, alto+sube), semilla=i*2)
        faldon(p, (A+e, f1, alto-k), (A+e, f0, alto-k), (A/2, f0, alto+sube), (A/2, f1, alto+sube), semilla=i*2+1)
        caballete(p, (A/2, f0, alto+sube+.05), (A/2, f1, alto+sube+.05))
        for f in (-a-1.4, -(a+b)/2-.2, -b+1.2):
            box(p, M, A/2, f, alto-.14, A-.4, .2, .26, '#a3734a', .015)
            box(p, M, A/2, f, alto+1.05, .18, .18, 2.2, '#a3734a', .015)
            for s in S:
                rail(p, M, (A/2, f, alto+2.1), (A/2+s*(A/2-.35), f, alto+.02), .11, '#a3734a', 4)
        if i:
            bajo = cuerpos[i-1][2]
            p.mover(0, -a)
            tapia(p, U_, 0, A, bajo-.05, alto, .35)
            p.placa(U_, (0, -.35, 0), [(0, alto), (A, alto), (A/2, alto+sube)], .35, bisel=0, color=CAL)
            cornisa(p, 0, A, alto-.34, .34, .26, CAL, U_, 0, (1, 1))
            p.torno(U_, (A/2, 0, alto+.85), [(.4, -.05), (.4, .07), (.44, .1), (.54, .1), (.58, .05), (.58, -.05), (.4, -.05)], 24, cabeceo=90, tapas=False, color=HUESO)
            disc(p, V, A/2, .02, alto+.85, .4, .02, '#ffffff', 20)
            p.mover()
    # Boca de la vía, hacia el cerro.
    alto = cuerpos[2][2]
    cara(p, 'e', A, -L)
    boca = [(A-7, 4.6, 4.2, 5.6, True), (A-2.5, 7.6, 1.5, 2.2, True)]
    tapia(p, U_, 0, A, 3.4, alto, .5, boca)
    tapia(p, K, 0, A, -2.5, 3.4, .6, f=.1, c=base)
    p.placa(U_, (0, -.5, 0), [(0, alto), (A, alto), (A/2, alto+2.3)], .5, bisel=0, color=CAL)
    marco(p, *boca[0], ARENISCA, K, 0, .36, .12)
    ventana(p, *boca[1], 0, .24, 2, 3, c=VERDE, m=G_)
    cornisa(p, 0, A, alto-.36, .36, .3, CAL, U_, 0, (1, 1))
    p.torno(K, (A/2, 0, alto+.95), [(.42, -.05), (.42, .07), (.46, .1), (.56, .1), (.6, .05), (.6, -.05), (.42, -.05)], 24, cabeceo=90, tapas=False, color=ARENISCA)
    disc(p, V, A/2, .02, alto+.95, .42, .02, '#ffffff', 20)
    p.mover()
    # Descanso, andén en escalera, foso y pasillo de servicio.
    laja, gris = '#e2d4b6', '#cfc4ae'
    box(p, K, A/2, -1., -.5, A, 2., 1., laja, .01)
    for i in range(37):
        z, u = .15*(i+1), 2+.338*(i+.5)
        box(p, K, 2.43, -u, z-.9, 4.86, .338, 1.8, laja, .012)
        box(p, K, 10., -u, z-.9, 2., .338, 1.8, gris, 0)
        if not p.sencilla:
            box(p, 'liso', 2.43, -u+.139, z+.003, 4.7, .05, .01, '#d9a62b', 0)
    alto_ = .15*37
    box(p, K, 2.43, -16.25, alto_-.9, 4.86, 3.5, 1.8, laja, .01)
    box(p, K, 10., -16.25, alto_-.9, 2., 3.5, 1.8, gris, 0)
    en = lambda u: min(alto_, max(0, .4438*(u-2)))
    baranda_recta(p, (4.82, -11.6, en(11.6)), (4.82, -14.6, en(14.6)), VERDE)
    baranda_recta(p, (4.82, -14.6, alto_), (4.82, -17.4, alto_), VERDE)
    baranda_recta(p, (4.9, -1.95, 0), (9., -1.95, 0), VERDE)
    baranda_recta(p, (9.05, -2., 0), (9.05, -14.6, en(14.6)), VERDE)
    # Pasamanos junto al muro.
    p.tubo(M, [(.12, -2., 1.), (.12, -14.5, alto_+1.), (.12, -17.3, alto_+1.)], .035, 8, color='#7a4a2a')
    # Topes de la vía, tablero de mando y banca.
    for s in S:
        box(p, I, 7+s*.72, -2.2, -.72, .34, .3, .6, '#a23a26', .02)
        p.torno(I, (7+s*.72, -2.35, -.62), [(.1, 0), (.1, -.16), (.16, -.2)], 14, cabeceo=90, color=HIERRO_)
    box(p, M, 9.9, -.75, .55, 1.4, .6, 1.1, '#6a3b22', .02)
    box(p, 'liso', 9.9, -.8, 1.13, 1.3, .5, .06, '#39424a', .01)
    if not p.sencilla:
        for i in range(6):
            p.torno('luz' if i % 3 == 0 else 'liso', (9.45+i*.18, -.72, 1.16), [(.035, 0), (.035, .03), (.02, .045)], 10, color=('#e2b33c', '#a23a26', '#3f8f5b')[i % 3])
        rail(p, I, (9.5, -.95, 1.14), (9.42, -.95, 1.5), .03, '#c9ccc8')
        rail(p, I, (10.3, -.95, 1.14), (10.38, -.95, 1.5), .03, '#c9ccc8')


def cable(p):
    tele(p, 7, True)


# ------------------------------------------------------------------ lo que se repite
def baranda(p):
    """Un tramo de la baranda de la calle: mojón de piedra y tres tubos. Dos metros con cuarenta."""
    if p.sencilla:
        box(p, K, 0, 0, .5, .36, .36, 1., '#b9ab8c', 0)
    else:
        p.torno(K, (0, 0, 0), [(.25, 0), (.25, .1), (.21, .14), (.195, .8), (.22, .84), (.22, .9), (.16, .98), (0, 1.01)], 16, color='#c4b592')
    for z, r in ((.88, .075), (.58, .055), (.28, .055)):
        rail(p, 'esmalte', (.1, 0, z), (2.3, 0, z), r, '#a9adaa', 8)


def maceta(p):
    """Matera de barro con su ciprés chiquito."""
    p.torno(T, (0, 0, 0), [(.3, 0), (.32, .05), (.42, .56), (.48, .58), (.48, .7), (.42, .7), (.4, .62)], 24, color='#f0b48e')
    p.torno('tierra', (0, 0, .6), [(.4, 0), (0, .04)], 16, color='#5b4634')
    azar = p.azar
    poco = p.sencilla
    tonos = ('#41602f', '#577a3e', '#365228', '#688a48')
    for k, c in enumerate(tonos):
        pts, caras = [], []
        for i in range(24 if poco else 95):
            h = azar.random()**.8
            z = .68+1.5*h
            r = .36*(1-h)**.75*(.75+.35*azar.random())+.02
            g = azar.random()*2*pi
            x, f = r*cos(g), r*sin(g)
            o = len(pts)
            t = (.2 if poco else .1)+.05*azar.random()
            pts += [(x-t*.45*sin(g), f+t*.45*cos(g), z), (x+t*.45*sin(g), f-t*.45*cos(g), z), (x+.05*cos(g), f+.05*sin(g), z+t*1.5)]
            caras.append((o, o+1, o+2))
        p.malla('hoja', pts, caras, color=c, suave=80)
    p.torno('hoja', (0, 0, .62), [(.18, 0), (.29, .28), (.18, .9), (0, 1.42)], 8 if poco else 10, color='#3a5a2c')


def torniquete(p):
    box(p, 'esmalte', 0, 0, .5, .26, 1.1, .96, '#3d6b50', .03)
    box(p, 'esmalte', 0, 0, .06, .3, 1.14, .12, '#2a2f2d', .01)
    box(p, 'esmalte', 0, 0, 1., .3, 1.14, .06, '#c9a24a', .02)
    box(p, 'liso', 0, .4, 1.05, .16, .2, .05, '#23282a', .01)
    box(p, 'luz', 0, .56, .74, .1, .02, .1, '#7fd18a', .01)
    if not p.sencilla:
        p.torno('esmalte', (.15, .1, .8), [(.07, 0), (.07, .06), (.05, .09)], 14, ladeo=90, color='#8f948f')
        for i in range(3):
            g = 2*pi*i/3+.5
            rail(p, 'esmalte', (.2, .1, .8), (.24, .1+.36*cos(g), .8+.36*sin(g)-.05), .036, '#d5d8d3', 8)


def banca(p):
    """Banca de espera, de tabla y pie de hierro."""
    for s in S:
        for f in (-.2, .2):
            rail(p, I, (s*.85, f, 0), (s*.82, f*.8, .42), .045, HIERRO_)
        rail(p, I, (s*.82, -.2, .4), (s*.86, -.34, .9), .045, HIERRO_)
    for i in range(4):
        box(p, M, 0, -.17+i*.12, .45, 2., .1, .045, '#a8683a', .012)
    for i in range(3):
        box(p, M, 0, -.27-i*.03, .6+i*.13, 2., .035, .1, '#a8683a', .012)


def rueda(p):
    """La polea vieja del funicular, puesta de recuerdo sobre su base."""
    box(p, K, 0, 0, .14, 2.3, .95, .28, '#cbb78f', .03)
    for s in S:
        for u in S:
            strip(p, I, u*.62, .28, u*.1, 1.42, s*.26, .1, .1, '#3b3f42')
        box(p, I, 0, s*.26, 1.42, .3, .14, .26, '#3b3f42', .02)
    rail(p, I, (0, -.4, 1.42), (0, .4, 1.42), .13, '#5b5f60', 12)
    n = 20 if p.sencilla else 44
    p.torno(I, (0, 0, 1.42), [(.92, -.1), (1.08, -.13), (1.02, -.03), (1.02, .03), (1.08, .13), (.92, .1), (.92, -.1)], n, cabeceo=90, tapas=False, color='#a23a26')
    p.torno(I, (0, 0, 1.42), [(.2, -.14), (.2, .14)], 16, cabeceo=90, color='#a23a26')
    for i in range(4 if p.sencilla else 8):
        g = pi*i/(2 if p.sencilla else 4)
        strip(p, I, .16*cos(g), 1.42+.16*sin(g), .95*cos(g), 1.42+.95*sin(g), 0, .1, .07, '#a23a26')
    p.placa('esmalte', (0, .49, .06), [(-.45, 0), (-.45, .17), (.45, .17), (.45, 0)], .02, bisel=.005, color='#b08d4c')
    if not p.sencilla:
        letrero(p, '1929', 0, .51, .09, .1, '#4a3a1c', .008)


SEPIA = '#f3dfb6', '#cda578', '#8d6844', '#54381f'


def foto(cual):
    def hacer(p):
        """Foto vieja en sepia con paspartú: la vía recién hecha, la ermita o el cable."""
        w, h, (cielo, lejos, cerca, tinta) = 1.3, .98, SEPIA
        frame(p, M, 0, .03, 0, w, h, .055, .05, '#c08a5a')
        p.placa('liso', (0, 0, 0), [(-w/2+.03, .03), (-w/2+.03, h-.03), (w/2-.03, h-.03), (w/2-.03, .03)], .012, bisel=0, color='#fbf4e2')
        a, b0, b1 = w/2-.17, .17, h-.16
        L = lambda q, f, c: p.placa('liso', (0, f, 0), q, .004, bisel=0, color=c)
        L([(-a, b0), (-a, b1), (a, b1), (a, b0)], .012, cielo)
        L([(-a, b0), (-a, .4), (-.3, .56), (-.1, .47), (.16, .7), (.34, .55), (a, .6), (a, b0)], .016, lejos)
        L([(-a, b0), (-a, .27), (-.16, .38), (.24, .29), (a, .42), (a, b0)], .02, cerca)
        if p.sencilla:
            return
        if cual == 0:
            strip(p, 'liso', -.38, b0+.01, .13, .68, .026, .02, .004, tinta, 0)
            box(p, 'liso', -.1, .029, .47, .1, .006, .08, tinta, 0, ladeo=-45)
        elif cual == 1:
            box(p, 'liso', .16, .028, .74, .12, .006, .09, '#fbf1da', 0)
            box(p, 'liso', .12, .028, .79, .04, .006, .13, '#fbf1da', 0)
        else:
            for s in S:
                strip(p, 'liso', -a, .27+s*.01, .24, .74+s*.01, .026, .006, .004, tinta, 0)
            box(p, 'liso', -.14, .029, .43, .1, .006, .085, tinta, 0)
        box(p, 'esmalte', 0, .016, .1, .3, .008, .05, '#c9a24a', 0)
    hacer.__name__ = f'foto{cual}'
    return hacer


def aviso(p):
    """Tablero de madera con el perfil del cerro y las tres maneras de subir."""
    for s in S:
        box(p, M, s*.98, 0, 1.25, .14, .14, 2.5, '#b5845a', .015)
        box(p, K, s*.98, 0, .1, .34, .34, .2, '#b9ab8c', .02)
    p.placa(M, (0, -.04, .75), [(-.95, 0), (-.95, 1.55), (.95, 1.55), (.95, 0)], .08, bisel=.01, color='#8a5a34')
    p.placa('liso', (0, .04, .82), [(-.88, 0), (-.88, 1.41), (.88, 1.41), (.88, 0)], .012, bisel=0, color='#cfdccf')
    p.placa('liso', (0, .052, .82), [(-.88, 0), (-.88, .2), (-.3, .34), (.1, .78), (.34, .98), (.56, .86), (.88, .5), (.88, 0)], .006, bisel=0, color='#4f7350')
    faldon(p, (-1.25, .42, 2.42), (1.25, .42, 2.42), (1.25, 0, 2.72), (-1.25, 0, 2.72), semilla=1)
    faldon(p, (1.25, -.42, 2.42), (-1.25, -.42, 2.42), (-1.25, 0, 2.72), (1.25, 0, 2.72), semilla=2)
    if p.sencilla:
        return
    letrero(p, 'MONSERRATE', 0, .054, 2.02, .15, '#5b2018', .008)
    strip(p, 'liso', -.7, 1.02, .3, 1.78, .064, .022, .006, '#a23a26', 0)
    strip(p, 'liso', -.62, 1.2, .3, 1.83, .066, .01, .006, '#23282a', 0)
    q = [(-.5, .9), (-.2, 1.0), (-.32, 1.1), (.02, 1.16), (-.06, 1.3), (.24, 1.42), (.2, 1.58), (.4, 1.74)]
    for a, b in zip(q, q[1:]):
        strip(p, 'liso', *a, *b, .066, .018, .006, '#e9d59a', 0)
    box(p, 'liso', .34, .066, 1.86, .09, .008, .08, '#f7f1e3', 0)


def cruz(p):
    """Cruz de piedra donde empiezan los peregrinos."""
    for i, (w, h) in enumerate(((1.6, .28), (1.15, .28), (.75, .3))):
        box(p, K, 0, 0, .14+.28*i, w, w, h, '#c4b592', .03)
    box(p, K, 0, 0, 2.6, .34, .3, 3.6, '#d3c4a0', .04)
    box(p, K, 0, 0, 3.55, 1.9, .28, .34, '#d3c4a0', .04)
    for s in S:
        box(p, K, s*.98, 0, 3.55, .12, .36, .44, '#c4b592', .03)
    box(p, K, 0, 0, 4.42, .44, .38, .12, '#c4b592', .03)


def colgante(p):
    """Farol que cuelga de la viga. El origen queda en el gancho."""
    rail(p, I, (0, 0, 0), (0, 0, -.55), .018, HIERRO_, 5)
    p.torno(I, (0, 0, -.75), [(.24, 0), (.26, .025), (.05, .18), (.015, .22)], 6, color=HIERRO_)
    p.torno('luz', (0, 0, -1.18), [(.13, 0), (.21, .43)], 6, color='#ffd9a0')
    p.torno(I, (0, 0, -1.26), [(.02, 0), (.13, .05), (.14, .08)], 6, color=HIERRO_)
    for i in range(0 if p.sencilla else 6):
        g = pi*i/3
        rail(p, I, (.135*cos(g), .135*sin(g), -1.18), (.215*cos(g), .215*sin(g), -.75), .02, HIERRO_, 4)


PARTS = dict(casona=casona, balcones=balcones, ala=ala, espadana=espadana, sala=sala, cafe=cafe, nave=nave, cable=cable, baranda=baranda, maceta=maceta, torniquete=torniquete, banca=banca, rueda=rueda, aviso=aviso, cruz=cruz,
             aplique=farol, colgante=colgante, foto_a=foto(0), foto_b=foto(1), foto_c=foto(2))
