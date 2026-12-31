"""Torres del Parque: el gajo de quince grados que se repite, piso por piso, y todo lo que lo remata.

Cada pieza nace sobre el rayo del medio de su gajo. Las de adentro miran al patio (radio 15) y las de afuera a la calle
(radio 27,5): por fuera el muro sale en diente hacia la derecha de quien lo mira. Terrazas, culatas y pretiles nacen a mitad de fondo (radio 21,25).
"""
from math import atan2, cos, degrees, hypot, pi, radians, sin
from random import Random

from mathutils import Vector

from naves import en
from sitio import B, C, I, K, L, M, S, V, box, disc, rail

NAME, PREFIX, PITCH, PESO = 'torres', 'tor_', (24, 26), 8_000_000
PISO, PIE, RI, RO, DIENTE = 2.788, 3.672, 15., 27.5, 1.7
Q = radians(7.5)
# Cuerda del patio; por fuera, la esquina metida, la que sale y el pie de la vecina.
XI, FI = RI*sin(Q), RI*(1-cos(Q))
LQ, TQ, NQ = (-RO*sin(Q), RO*(cos(Q)-1)), ((RO+DIENTE)*sin(Q), (RO+DIENTE)*cos(Q)-RO), (RO*sin(Q), RO*(cos(Q)-1))
LARGO, SESGO = hypot(TQ[0]-LQ[0], TQ[1]-LQ[1]), -degrees(atan2(TQ[1]-LQ[1], TQ[0]-LQ[0]))
VUELTA = 97.5
# La textura trae el rojo del barro; aquí va cuánto se aclara. Los ladrillos sueltos llevan su color entero.
CLARO, MEDIO, HONDO = '#fff2de', '#f6dfc8', '#dcbfa8'
BARRO = ('#c07a55', '#b06a48', '#cb8a64', '#a25d3e', '#b9734f', '#c58058')
BRONCE, HUMO, LOSA = '#453a32', '#aebcc4', '#b9a690'
TIERRA = '#7d6146'
VERDES = ['#4f6b33', '#6d8440', '#38522a', '#7f9450']
VITRINA = 'juego29'


# ------------------------------------------------------------------ trazo
def caras(p, m, lista, c=CLARO, trama=1.35, suave=30):
    """Paños planos dados en el orden en que se ven de frente. Las hiladas salen de las medidas: casan de una pieza a otra."""
    pts, idx, malla, quiere = [], {}, [], []

    def v(q):
        k = tuple(round(a, 4) for a in q)
        if k not in idx:
            idx[k] = len(pts)
            pts.append(q)
        return idx[k]
    for q in lista:
        w = [Vector((a, -b, z)) for a, b, z in q]
        n = (w[1]-w[0]).cross(w[-1]-w[0])
        nu = nv = 1
        if len(q) == 4 and trama and not p.sencilla:
            nu = max(1, round(max((w[1]-w[0]).length, (w[2]-w[3]).length)/trama))
            nv = max(1, round(max((w[3]-w[0]).length, (w[2]-w[1]).length)/trama))
        if nu*nv == 1:
            malla.append([v(a) for a in q])
            quiere.append(n)
            continue
        def en_(i, j):
            s, t = i/nu, j/nv
            return tuple((q[0][k]*(1-s)+q[1][k]*s)*(1-t)+(q[3][k]*(1-s)+q[2][k]*s)*t for k in range(3))
        for i in range(nu):
            for j in range(nv):
                malla.append([v(en_(i, j)), v(en_(i+1, j)), v(en_(i+1, j+1)), v(en_(i, j+1))])
                quiere.append(n)
    if not malla:
        return
    p.malla(m, pts, malla, c, corrido=False, suave=suave)
    giro = p.marco.to_3x3()
    for f, n in zip(p.partes[-1][0].polygons, quiere):
        if f.normal.dot(giro @ n) < 0:
            f.flip()


def frente(x0, x1, z0, z1, f):
    return [(x0, f, z0), (x1, f, z0), (x1, f, z1), (x0, f, z1)]


def encima(x0, x1, f0, f1, z):
    """Cara que mira al cielo; f1 es el borde de adelante."""
    return [(x0, f1, z), (x1, f1, z), (x1, f0, z), (x0, f0, z)]


def debajo(x0, x1, f0, f1, z):
    return [(x0, f0, z), (x1, f0, z), (x1, f1, z), (x0, f1, z)]


def tramo(a, b, z0, z1):
    """Paño vertical entre dos puntos de la planta, con `a` a la izquierda de quien lo mira."""
    return [(*a, z0), (*b, z0), (*b, z1), (*a, z1)]


def muro(p, x0, x1, z0, z1, vanos=(), f=0., g=.24, c=CLARO, trama=1.35):
    """Ladrillo a la vista con vanos (x0, x1, z0, z1): su cara de afuera y el grueso de cada hueco."""
    xs = sorted({x0, x1, *[a for v in vanos for a in v[:2]]})
    out = []
    for a, b in zip(xs, xs[1:]):
        m, z = (a+b)/2, z0
        for v in sorted((v for v in vanos if v[0] < m < v[1]), key=lambda v: v[2]):
            if v[2] > z+.001:
                out.append(frente(a, b, z, v[2], f))
            z = v[3]
        if z < z1-.001:
            out.append(frente(a, b, z, z1, f))
    for a, b, u, w in vanos:
        out += [[(a, f, u), (a, f-g, u), (a, f-g, w), (a, f, w)], [(b, f-g, u), (b, f, u), (b, f, w), (b, f-g, w)], debajo(a, b, f-g, f, w)]
        if u > z0+.01:
            out.append(encima(a, b, f-g, f, u))
    caras(p, B, out, c, trama)


def sardinel(p, x0, x1, z, f0, f1, alto=.075, semilla=0, paso=.074):
    """Hilera de ladrillos parados de canto que tapa un muro, cada uno con su quema."""
    if p.sencilla:
        caras(p, K, [encima(x0, x1, f0, f1, z+alto), frente(x0, x1, z, z+alto, f1), [(x1, f0, z), (x0, f0, z), (x0, f0, z+alto), (x1, f0, z+alto)]], BARRO[4], 0)
        return
    r, n = Random(semilla*31+round(x0*10)), max(1, round((x1-x0)/paso))
    pts, malla, tonos = [], [], []
    for i in range(n):
        a, b, e = x0+(x1-x0)*i/n, x0+(x1-x0)*(i+1)/n, r.uniform(-.004, .005)
        k, h = len(pts), z+alto+e
        pts += [(a, f1+e, z), (b, f1+e, z), (b, f1+e, h), (a, f1+e, h), (b, f0, h), (a, f0, h), (b, f0, z), (a, f0, z)]
        malla += [(k, k+1, k+2, k+3), (k+3, k+2, k+4, k+5), (k+5, k+4, k+6, k+7)]
        c = r.choice(BARRO)
        tonos += [tuple(int(c[j:j+2], 16)/255 for j in (1, 3, 5))]*3
    malla += [(0, 3, 5, 7), (k+1, k+6, k+4, k+2)]
    tonos += [tonos[0], tonos[-1]]
    p.malla(K, pts, malla, tonos, suave=20)


def vidrios(p, x0, x1, z0, z1, f, n, c=BRONCE, a=.05, m=V, trave=None):
    """Ventana corrida: `n` hojas, cada una con su vidrio, y su perfilería."""
    w = (x1-x0)/n
    for i in range(n):
        p.lamina(m, (x0+w*(i+.5), f-(.02 if i % 2 else 0), (z0+z1)/2), w, z1-z0, color=HUMO)
    if p.sencilla:
        return
    for z in (z0+a/2, z1-a/2):
        box(p, L, (x0+x1)/2, f+.015, z, x1-x0, .07, a, c, 0)
    for i in range(n+1):
        box(p, L, min(max(x0+w*i, x0+a/2), x1-a/2), f+.02, (z0+z1)/2, a, .08, z1-z0-2*a, c, 0)
    if trave:
        box(p, L, (x0+x1)/2, f+.015, trave, x1-x0, .06, a*.8, c, 0)


def planta_tapia(p, puntos, z0, z1, g, c=CLARO, dentro=True, remate=True, semilla=0, fuera=True):
    """Antepecho de ladrillo que sigue una quebrada vista desde afuera, con su sardinel."""
    for i, (a, b) in enumerate(zip(puntos, puntos[1:])):
        l = hypot(b[0]-a[0], b[1]-a[1])
        with en(p, a[0], a[1], 0, giro=-degrees(atan2(b[1]-a[1], b[0]-a[0]))):
            q = []
            if fuera:
                q.append(frente(0, l, z0, z1, 0))
            if dentro:
                q.append([(l, -g, max(z0, 0)), (0, -g, max(z0, 0)), (0, -g, z1), (l, -g, z1)])
            caras(p, B, q, c)
            if remate:
                sardinel(p, -.0, l, z1, -g-.02, .025, semilla=semilla+i)
            else:
                caras(p, B, [encima(0, l, -g, 0, z1)], c, 0)


def ramas(p, x0, x1, f, z, n, semilla=0, cae=.5, flor=None, hoja=.21):
    """Matas que se asoman y cuelgan de una jardinera."""
    r, de = Random(semilla), 2.6 if p.sencilla else 1
    hoja = .105 if p.sencilla else hoja
    for i in range(n):
        x, e = x0+(x1-x0)*(i+.5)/n, (x1-x0)/n
        h = r.uniform(.16, .3)
        brota = flor and r.random() < .6
        p.mata((x, f, z+h*.5), (e*.66, .24, h), 30*de, hoja, VERDES, flor, 7 if brota else 0, semilla=semilla*7+i)
        if cae and r.random() < .8:
            p.mata((x+r.uniform(-.1, .1), f+.24, z-cae*.45), (e*.46, .11, cae*r.uniform(.45, .8)), 22*de, hoja, VERDES, caida=1.2, semilla=semilla*7+i+50)


# ------------------------------------------------------------------ caras del patio
def patio(p, z1, vanos, g=.24, z0=0.):
    muro(p, -XI, XI, z0, z1, vanos, FI, g)


def dentro(p, mata=0):
    a, b = -1.748, 1.748
    patio(p, PISO, [(a, b, 1.0, 2.32)])
    vidrios(p, a, b, 1.0, 2.32, FI-.2, 4, trave=1.36)
    sardinel(p, a, b, .962, FI-.2, FI+.045, semilla=mata)
    if p.sencilla:
        if mata:
            ramas(p, -1.3, 1.3, FI+.05, 1.02, 3, mata, .4)
        return
    # Hilada volada sobre la ventana y goterón.
    box(p, K, 0, FI+.012, 2.355, 2*b+.1, .07, .07, BARRO[1], .006)
    if mata:
        box(p, 'liso', .3, FI+.12, 1.09, 2.3, .24, .22, '#9c5638', .02)
        ramas(p, -.8, 1.4, FI+.13, 1.18, 5, mata, .55, '#c8463a' if mata == 1 else '#e4b13d')


def dentro_logia(p):
    """El mismo paño con una terracita metida: puerta corrida, baranda y matas."""
    a, b = -1.748, 1.748
    patio(p, PISO, [(a, b, .0, 2.32)], .5)
    vidrios(p, a, b, .0, 2.32, FI-.46, 3)
    caras(p, B, [encima(a, b, FI-.5, FI+.55, .02)], CLARO)
    caras(p, C, [debajo(a, b, FI, FI+.55, -.16)], LOSA)
    planta_tapia(p, [(a, FI), (a+.12, FI+.55), (b-.12, FI+.55), (b, FI)], -.16, .82, .12)
    ramas(p, a+.3, b-.3, FI+.5, .9, 5 if not p.sencilla else 2, 5, .6, '#d4563f')


# ------------------------------------------------------------------ caras de afuera
def por_fuera(p, cual, z1=PISO, hasta=0.):
    """El paño largo en diente, con su puerta al balcón vecino o su ranura, y la vuelta de la esquina."""
    pie = z1 > PISO
    with en(p, *LQ, 0, giro=SESGO):
        if pie:
            vanos = [(.8, 2.2, 2.3, 3.0), (3.4, 4.8, 2.3, 3.0), (5.6, 7.0, 2.3, 3.0)] if cual == 'muro' else []
        else:
            vanos = [(3.3, 7.18, 1.0, 2.32), (.34, 2.86, 0., 2.32) if cual == 'puerta' else (1.1, 1.75, .9, 2.32)]
        muro(p, 0, LARGO, hasta, z1, vanos, 0, .24)
        for v in vanos:
            ancho = v[1]-v[0]
            vidrios(p, v[0], v[1], v[2], v[3], -.2, max(1, round(ancho/.95)), trave=None if pie or v[2] < .5 or ancho < 1 else 1.36)
            if v[2] > .5:
                sardinel(p, v[0], v[1], v[2]-.038, -.2, .045, semilla=round(v[0]))
            if not p.sencilla:
                box(p, K, (v[0]+v[1])/2, .012, v[3]+.035, ancho+.1, .07, .07, BARRO[1], .006)
        if pie and not p.sencilla:
            box(p, B, LARGO/2, .04, .28, LARGO-.02, .12, .56, HONDO, .01)
    d = Vector((NQ[0]-TQ[0], NQ[1]-TQ[1])).length
    with en(p, *TQ, 0, giro=VUELTA):
        muro(p, 0, d, hasta, z1, (), 0, .2, MEDIO)


def balcon(p, cual=0):
    """Cuña que ocupa el rincón entre un diente y el siguiente."""
    T1, Q1, E1, T0 = (3.876, 1.95), (6.72, .55), (6.687, -.353), TQ
    planta = [NQ, T0, T1, Q1, E1]
    # Losa: piso de tablón arriba y concreto por debajo, que es lo que se ve desde la calle.
    for z, m, c, arriba in ((.015, B, CLARO, 1), (-.17, C, LOSA, 0)):
        o = planta if arriba else planta[::-1]
        caras(p, m, [[(x, f, z) for x, f in o]], c, 0)
    planta_tapia(p, [T0, T1, Q1, E1], -.17, .92, .13, semilla=cual)
    if cual == 1:
        ramas(p, 4.3, 6.4, 1.02, .98, 5 if not p.sencilla else 2, 11, .7, '#cf4a3c')
    if p.sencilla:
        return
    if cual == 1:
        for x, f in ((4.35, .95), (4.7, .3)):
            p.torno('liso', (x, f, .02), [(.13, 0), (.18, .3), (.2, .3), (.2, .34), (.16, .34)], 12, color='#b0603c')
            p.mata((x, f, .55), (.26, .26, .28), 26, .15, VERDES)
    elif cual == 2:
        # Silla de mimbre, mesita y la ropa tendida.
        for z, w in ((.42, .5), (.82, .06)):
            box(p, M, 4.75, .55-(z > .5)*.24, z, .5, w, .05 if z < .5 else .5, '#b98a55', .01)
        for a in S:
            for b in S:
                rail(p, M, (4.75+a*.22, .55+b*.2, .02), (4.75+a*.22, .55+b*.2, .42), .035, '#8f6538')
        rail(p, I, (4.2, -.1, 2.05), (6.5, .2, 2.05), .012, '#d8d2c4')
        for i, c in enumerate(('#e8e0cf', '#6f8fa8', '#c9604a', '#e6c766')):
            x = 4.55+i*.5
            box(p, 'tela', x, -.1+(x-4.2)*.13, 1.78, .38, .015, .52, c, 0)
    else:
        p.torno('liso', (6.2, .15, .02), [(.12, 0), (.17, .28), (.19, .28), (.19, .32), (.15, .32)], 12, color='#a85a38')
        p.mata((6.2, .15, .62), (.24, .24, .36), 26, .16, VERDES)


# ------------------------------------------------------------------ culatas y terrazas
FONDO = (RO-RI)/2


def lado(p, z1=PISO, hasta=0., ranura=True, puerta=False):
    """Culata: ladrillo ciego con una sola fila de ranuras paradas."""
    if puerta:
        vanos = [(-.55, .55, 0, 2.25), (1.3, 3.7, .9, 2.25)]
    else:
        vanos = [(-.24, .24, .62, 2.2), (.72, 1.2, .62, 2.2)] if ranura else []
    muro(p, -FONDO, FONDO, hasta, z1, vanos, 0, .26, MEDIO, 1.5)
    for v in vanos:
        vidrios(p, *v, -.2, max(1, round((v[1]-v[0])/.8)), trave=None)
        if v[2] > .3:
            sardinel(p, v[0], v[1], v[2]-.038, -.2, .04)
    if puerta and not p.sencilla:
        box(p, C, 1.4, .45, 2.5, 5.4, .95, .14, LOSA, .02)
        disc(p, 'luz', .95, .05, 1.95, .09, .1, '#ffe6b0', 12)


def pretil(p):
    """Antepecho del borde bajo de una terraza, con su jardinera por dentro."""
    caras(p, B, [frente(-FONDO, FONDO, 0, 1., 0), [(FONDO, -.22, 0), (-FONDO, -.22, 0), (-FONDO, -.22, 1.), (FONDO, -.22, 1.)]], MEDIO)
    sardinel(p, -FONDO, FONDO, 1., -.245, .03, semilla=3)
    ramas(p, -4.6, 4.6, -.3, .92, 9 if not p.sencilla else 4, 21, .7, '#d8a03a')
    if not p.sencilla:
        caras(p, B, [[(4.8, -.72, 0), (-4.8, -.72, 0), (-4.8, -.72, .72), (4.8, -.72, .72)], [(-4.8, -.72, 0), (-4.8, -.22, 0), (-4.8, -.22, .72), (-4.8, -.72, .72)], [(4.8, -.22, 0), (4.8, -.72, 0), (4.8, -.72, .72), (4.8, -.22, .72)]], CLARO)
        caras(p, 'juego28', [encima(-4.8, 4.8, -.72, -.22, .7)], TIERRA)
        for i in range(6):
            p.mata((-4+i*1.6, -.47, .78), (.78, .2, .15), 17, .17, VERDES, '#e9e2d0', 3, semilla=70+i)


# Esquinas del gajo contadas desde la mitad del fondo.
G_ = (RI+RO)/2
PI0, PI1 = (-XI, RI*cos(Q)-G_), (XI, RI*cos(Q)-G_)
PL, PT, PN = (LQ[0], LQ[1]+RO-G_), (TQ[0], TQ[1]+RO-G_), (NQ[0], NQ[1]+RO-G_)


def tapa(p, m, c, z=.02):
    caras(p, m, [[(x, f, z) for x, f in (PL, PT, PN, PI1, PI0)]], c, 0)


def barandas(p, alto=1., semilla=0):
    planta_tapia(p, [PL, PT, PN], 0, alto, .22, semilla=semilla)
    planta_tapia(p, [PI1, PI0], 0, alto, .22, semilla=semilla+4)


def terraza(p, verde=False):
    """La cubierta de un gajo es el patio del apartamento de al lado."""
    tapa(p, B, CLARO)
    barandas(p)
    with en(p, *PL, 0, giro=SESGO):
        ramas(p, .5, LARGO-.4, -.12, .98, 9 if not p.sencilla else 4, 31+verde, .85, '#c9473b' if verde else '#e8c04a')
        if not p.sencilla:
            caras(p, B, [[(LARGO-.3, -.78, 0), (.3, -.78, 0), (.3, -.78, .7), (LARGO-.3, -.78, .7)], [(.3, -.78, 0), (.3, -.22, 0), (.3, -.22, .7), (.3, -.78, .7)], [(LARGO-.3, -.22, 0), (LARGO-.3, -.78, 0), (LARGO-.3, -.78, .7), (LARGO-.3, -.22, .7)]], CLARO)
            caras(p, 'juego28', [encima(.3, LARGO-.3, -.78, -.22, .68)], TIERRA)
            n = 4
            for i in range(n):
                t = (LARGO-.6)/n
                p.mata((.3+t*(i+.5), -.5, .76), (t*.5, .23, .15), 18, .17, VERDES, '#e9e2d0', 3, semilla=80+i)
    if verde:
        # Pérgola de madera con enredadera.
        for x in (-1.7, 1.7):
            for f in (.6, 3.8):
                box(p, M, x, f, 1.2, .12, .12, 2.4, '#9a6a3e', .01)
            box(p, M, x, 2.2, 2.44, .1, 4.1, .16, '#a87646', .01)
        for i in range(8 if not p.sencilla else 4):
            f = .3+i*(3.8/(7 if not p.sencilla else 3))
            box(p, M, 0, f, 2.58, 4.2, .07, .12, '#b5824f', 0)
        for i in range(4):
            p.mata((-1.4+i*.95, 1+(i % 3)*1.1, 2.7), (.8, .9, .2), 40, .17, VERDES, '#b978b5', 10, semilla=60+i)
        if not p.sencilla:
            box(p, M, 0, 2.2, .72, 1.7, .85, .06, '#a87646', .01)
            for s in S:
                box(p, M, 0, 2.2+s*.72, .43, 1.6, .3, .05, '#a87646', .01)
                for x in (-.65, .65):
                    box(p, M, x, 2.2+s*.72, .21, .06, .26, .42, '#87592f', 0)
                    box(p, M, x, 2.2+s*.3, .35, .07, .07, .7, '#87592f', 0)
    elif not p.sencilla:
        for i, (x, f, e) in enumerate(((-1.2, -5.4, 1.), (1.1, -5.5, .8), (-2.4, 3.6, 1.15), (2.4, 4.4, .9))):
            p.torno('liso', (x, f, .02), [(.2*e, 0), (.27*e, .42*e), (.3*e, .42*e), (.3*e, .48*e), (.24*e, .48*e)], 14, color='#b0603c')
            p.mata((x, f, .85*e), (.4*e, .4*e, .45*e), 40, .18, VERDES, semilla=70+i)
        # Dos asoleadoras de lona.
        for x in (-.6, .7):
            box(p, M, x, 1.4, .3, .62, 1.5, .06, '#a87646', .01)
            box(p, 'tela', x, 1.35, .36, .56, 1.4, .05, '#e9dcc0', .01)
            box(p, 'tela', x, .42, .62, .56, .06, .72, '#e9dcc0', .01, cabeceo=-32)
            for a in S:
                for b in S:
                    box(p, M, x+a*.27, 1.4+b*.66, .14, .05, .05, .28, '#87592f', 0)


def cubierta(p):
    tapa(p, C, '#d9cdb9')
    barandas(p, .8, 9)
    if not p.sencilla:
        for x, f in ((-.8, -4.6), (.9, 4.9), (-1.6, 5.2)):
            box(p, B, x, f, .5, .8, .55, 1., HONDO, .01)
            box(p, C, x, f, 1.04, .95, .7, .1, LOSA, .01)


def corona(p):
    """Cuarto redondo de máquinas y tanques, con sus alas."""
    r, h, n = 4.4, 5.44, 32 if not p.sencilla else 24
    aro = [(r*sin(2*pi*i/n), r*cos(2*pi*i/n)) for i in range(n+1)]
    caras(p, B, [tramo(aro[i], aro[i+1], 0, h) for i in range(n)], CLARO, 1.4, 40)
    caras(p, C, [[(x, f, h-.7) for x, f in aro[:-1]]], '#d9cdb9', 0)
    # Antepecho del borde y aleros.
    p.torno(K, (0, 0, h), [(r-.3, -.7), (r-.3, .1), (r+.06, .1), (r+.06, -.06), (r, -.06)], n if not p.sencilla else 2*n, color=BARRO[4], tapas=False)
    p.torno(B, (0, 0, h-.7), [(2.1, 0), (2.1, 1.75), (1.9, 1.75), (1.9, 1.5)], 24, color=MEDIO, tapas=False)
    p.torno(C, (0, 0, h+.8), [(1.95, 0), (1.95, .02), (0, .02)], 24, color='#d9cdb9')
    if p.sencilla:
        for i in range(8):
            a = 2*pi*(i+.5)/8+.24
            p.lamina(V, ((r+.03)*sin(a), (r+.03)*cos(a), 3.6), .5, 1.9, giro=degrees(a), color=HUMO)
        return
    for i in range(8):
        a = 2*pi*(i+.5)/8
        with en(p, r*sin(a), r*cos(a), 0, giro=degrees(a)):
            box(p, B, 0, .1, h*.5-.2, .5, .34, h-.6, MEDIO, .012)
            p.lamina(V, (1.05, .02, 3.6), .42, 1.8, color=HUMO)
            box(p, K, 1.05, .02, 2.66, .56, .14, .07, BARRO[1], .006)
            box(p, K, 1.05, .02, 4.54, .56, .14, .07, BARRO[1], .006)
    for x in (-.9, .9):
        rail(p, I, (x, .2, h+.8), (x, .2, h+3.4), .05, '#6f6a62')
    for z in (1.4, 2., 2.6):
        rail(p, I, (-.9, .2, h+z), (.9, .2, h+z), .03, '#6f6a62')
    for s in S:
        disc(p, 'luz', s*.9, .2, h+3.42, .06, .06, '#ff6a4a', 8)


def aleta(p, z1=PISO, hasta=0., ranura=True):
    """Caja de la escalera: sale entre dos cuerpos y remata en redondo."""
    r, f1, n = 1.55, 4.6, 14 if not p.sencilla else 8
    punta = [(r*cos(pi*i/n), f1+r*sin(pi*i/n)) for i in range(n+1)]
    caras(p, B, [tramo(punta[i+1], punta[i], hasta, z1) for i in range(n)], CLARO, 1.4, 40)
    for s in S:
        with en(p, s*r, 0, 0, giro=90*s):
            a, b = (-f1, .3) if s > 0 else (-.3, f1)
            m = -3.2 if s > 0 else 3.2
            v = [(m-.2, m+.2, .5, 2.1)] if ranura else []
            muro(p, a, b, hasta, z1, v, 0, .2, MEDIO)
            for q in v:
                vidrios(p, *q, -.16, 1)


def aleta_tapa(p):
    r, f1, n = 1.55, 4.6, 14
    borde = [(r, -.3)]+[(r*cos(pi*i/n), f1+r*sin(pi*i/n)) for i in range(n+1)]+[(-r, -.3)]
    caras(p, C, [[(x, f, .0) for x, f in borde][::-1]], '#d9cdb9', 0)
    planta_tapia(p, borde[::-1], 0, .5, .2, dentro=True, semilla=2)
    planta_tapia(p, [(r, -.3), (-r, -.3)], 0, .5, .2, semilla=2)


# ------------------------------------------------------------------ primer piso
HUECO = -2.6


def pie_muro(p):
    vanos = [(-1.3, -.35, 2.35, 3.05), (.35, 1.3, 2.35, 3.05)]
    patio(p, PIE, vanos, z0=-.8)
    for v in vanos:
        vidrios(p, *v, FI-.2, 1)
        sardinel(p, v[0], v[1], v[2]-.038, FI-.2, FI+.045)
    # Poyo corrido para sentarse al sol.
    caras(p, B, [frente(-XI+.05, XI-.05, -.8, .44, FI+.42)], CLARO)
    sardinel(p, -XI+.05, XI-.05, .44, FI-.02, FI+.45, semilla=7)


def pie_local(p):
    a, b = -1.748, 1.748
    patio(p, PIE, [(a, b, 0, 2.75)], .4, z0=-.8)
    # Vitrina con antepecho y puerta de vidrio.
    vidrios(p, a, .62, .46, 2.75, FI-.34, 2, m=VITRINA)
    vidrios(p, .7, b, .0, 2.75, FI-.34, 1, m=VITRINA, trave=2.2)
    caras(p, B, [frente(a, .66, 0, .46, FI-.26), encima(a, .66, FI-.4, FI-.26, .46)], CLARO)
    # Tablero del local y toldo de lona.
    box(p, 'pintada', 0, FI+.06, 3.12, 3.3, .1, .46, '#ffffff', .015)
    n = 14 if not p.sencilla else 7
    for i in range(n):
        x0, x1 = a+(b-a)*i/n, a+(b-a)*(i+1)/n
        c = '#c9553f' if i % 2 else '#f0e4c8'
        caras(p, 'tela', [[(x0, FI+1.15, 2.3), (x1, FI+1.15, 2.3), (x1, FI+.02, 2.86), (x0, FI+.02, 2.86)], frente(x0, x1, 2.1, 2.3, FI+1.15), [(x0, FI+.02, 2.84), (x1, FI+.02, 2.84), (x1, FI+1.14, 2.28), (x0, FI+1.14, 2.28)]], c, 0)
    if not p.sencilla:
        for s in S:
            rail(p, I, (s*1.7, FI+.02, 2.2), (s*1.7, FI+1.12, 2.28), .025, BRONCE)
            box(p, L, s*1.1, FI+.16, 3.5, .04, .34, .04, BRONCE, 0)
            box(p, 'luz', s*1.1, FI+.3, 3.45, .16, .14, .06, '#ffe2a6', 0)
        rail(p, L, (.86, FI-.27, .9), (.86, FI-.27, 1.5), .035, '#b9b2a4')


def pie_portal(p):
    a, b = -1.35, 1.35
    patio(p, PIE, [(a, b, 0, 2.7)], .5, z0=-.8)
    vidrios(p, a, b, 0, 2.7, FI-.42, 4, m=VITRINA, trave=2.2)
    # Marquesina de ladrillo con canto redondo.
    n = 10 if not p.sencilla else 6
    arco = [(1.9*sin(-pi/2+pi*i/n), FI+1.5*cos(-pi/2+pi*i/n)) for i in range(n+1)]
    for z, arriba in ((2.84, 0), (3.2, 1)):
        o = [(x, f, z) for x, f in arco]
        caras(p, C, [o if arriba else o[::-1]], LOSA, 0)
    caras(p, B, [tramo(arco[i], arco[i+1], 2.84, 3.2) for i in range(n)], CLARO, 0, 40)
    for s in S:
        box(p, 'luz', s*.7, FI+.6, 2.82, .24, .24, .05, '#ffe6b0', 0)
    if p.sencilla:
        return
    for s in S:
        rail(p, L, (s*.1, FI-.33, .8), (s*.1, FI-.33, 1.7), .04, '#b9a26a')
        p.torno('liso', (s*1.62, FI+.36, 0), [(.22, 0), (.29, .5), (.32, .5), (.32, .56), (.26, .56)], 14, color='#b0603c')
        p.mata((s*1.62, FI+.36, .95), (.36, .36, .45), 46, .17, VERDES, semilla=80+s)
    box(p, L, 1.62, FI+.02, 1.45, .2, .05, .34, '#8d8a80', .01)


def arcada(p, x0, x1, z0, z1, m, w, nace, clave, f=0., n=12, c=CLARO):
    """Muro con un arco rebajado de medio ancho `w` centrado en `m`."""
    k = n if not p.sencilla else 6
    arco = [(m-w*cos(pi*i/k), nace+(clave-nace)*sin(pi*i/k)) for i in range(k+1)]
    q = [frente(x0, m-w, z0, z1, f), frente(m+w, x1, z0, z1, f)]
    q += [[(a[0], f, a[1]), (b[0], f, b[1]), (b[0], f, z1), (a[0], f, z1)] for a, b in zip(arco, arco[1:])]
    caras(p, B, q, c, 1.2)
    # Rosca de ladrillos parados.
    if not p.sencilla:
        r, d = Random(3), .24
        for i in range(k*3):
            t0, t1 = pi*i/(k*3), pi*(i+1)/(k*3)
            u = [(m-(w+e)*cos(t), f+.03, nace+(clave-nace+e)*sin(t)) for t, e in ((t0, 0), (t1, 0), (t1, d), (t0, d))]
            caras(p, K, [u], r.choice(BARRO), 0)
    return arco


def paso(p):
    """Pasaje abovedado que cruza la torre de lado a lado y se va abriendo con el gajo."""
    fi, wi, wo, nace, clave = RI*cos(Q)-G_, 1.5, 2.5, 2.05, 2.95
    # Boca del patio, que mira hacia atrás.
    with en(p, 0, 0, 0, giro=180):
        ai = arcada(p, -XI, XI, -.8, PIE, 0, wi, nace, clave, -fi)
    with en(p, PL[0], PL[1], 0, giro=SESGO):
        mitad = LARGO/2-.05
        ao = arcada(p, 0, LARGO, HUECO, PIE, mitad, wo, nace, clave)
    d = Vector((PN[0]-PT[0], PN[1]-PT[1])).length
    with en(p, *PT, 0, giro=VUELTA):
        muro(p, 0, d, HUECO, PIE, (), 0, .2, MEDIO)
    # La bóveda une las dos bocas.
    g = radians(-SESGO)
    A = [(-x, fi, z) for x, z in ai]
    O = [(PL[0]+x*cos(g), PL[1]+x*sin(g), z) for x, z in ao][::-1]
    n = 7 if not p.sencilla else 2
    filas = [[tuple(a[k]*(1-j/n)+b[k]*j/n for k in range(3)) for a, b in zip(A, O)] for j in range(n+1)]
    q = []
    for u, v in zip(filas, filas[1:]):
        for i in range(len(u)-1):
            q.append([u[i], u[i+1], v[i+1], v[i]])
    caras(p, B, q, CLARO, 0, 50)
    me, giro = p.partes[-1][0], p.marco
    eje = giro @ Vector((0, 0, 1.2))
    for c in me.polygons:
        w = eje.copy()
        w.y = c.center.y
        if (w-c.center).dot(c.normal) < 0:
            c.flip()
    # Muros de los costados hasta el arranque.
    for s, a, b in ((1, A[0], O[0]), (-1, A[-1], O[-1])):
        x = [(*a[:2], -.8), (*b[:2], -.8), (*b[:2], nace), (*a[:2], nace)]
        if s < 0:
            x = [x[1], x[0], x[3], x[2]]
        caras(p, B, [x], MEDIO)
        c = p.partes[-1][0]
        for f in c.polygons:
            w = eje.copy()
            w.y = f.center.y
            if (w-f.center).dot(f.normal) < 0:
                f.flip()
    for f in (-3.6, .2, 4.):
        box(p, 'luz', 0, f, clave-.08, .34, .34, .08, '#ffe2a6', 0)
        if not p.sencilla:
            box(p, L, 0, f, clave-.03, .46, .46, .08, BRONCE, .01)


# ------------------------------------------------------------------ jardín y plaza
def farola(p):
    """Poste con tres globos blancos."""
    p.torno(L, (0, 0, 0), [(.17, 0), (.17, .1), (.09, .2), (.06, .5), (.045, 2.9), (.06, 2.95), (.03, 3.1)], 12, color='#2f2c29')
    for i in range(3):
        a = 2*pi*i/3
        x, f = .42*sin(a), .42*cos(a)
        z = 2.95+(.32 if i == 0 else 0)
        p.tubo(L, [(0, 0, 2.6), (x*.5, f*.5, 2.62), (x, f, 2.72), (x, f, z-.14)], .02, 6, color='#2f2c29')
        p.torno(L, (x, f, z-.17), [(.03, 0), (.09, .03), (.08, .06)], 10, color='#2f2c29')
        p.torno('luz', (x, f, z), [(.02, -.17), (.1, -.14), (.165, -.05), (.17, .03), (.12, .13), (.02, .175)], 14, color='#fff3dc', tapas=False)


def fuente(p):
    """Espejo de agua redondo: borde de ladrillo, taza de adentro y surtidor bajo."""
    R, n = 4.3, 48 if not p.sencilla else 20
    aro = lambda r: [(r*sin(2*pi*i/n), r*cos(2*pi*i/n)) for i in range(n+1)]
    for r, h, g in ((R, .48, .42), (1.7, .72, .3)):
        o, d = aro(r), aro(r-g)
        caras(p, B, [tramo(o[i], o[i+1], 0, h-.07) for i in range(n)]+[tramo(d[i+1], d[i], .05, h-.07) for i in range(n)], CLARO, 0, 40)
        az, pts, malla, tonos = Random(5), [], [], []
        k = n*(3 if r > 3 else 1) if not p.sencilla else n
        for i in range(k):
            a, b = 2*pi*i/k, 2*pi*(i+1)/k
            q = len(pts)
            for t, rr, z in ((a, r+.03, h-.07), (b, r+.03, h-.07), (b, r+.03, h), (a, r+.03, h), (b, r-g-.03, h), (a, r-g-.03, h), (b, r-g-.03, h-.07), (a, r-g-.03, h-.07)):
                pts.append((rr*sin(t), rr*cos(t), z))
            malla += [(q, q+1, q+2, q+3), (q+3, q+2, q+4, q+5), (q+5, q+4, q+6, q+7)]
            c = az.choice(BARRO)
            tonos += [tuple(int(c[j:j+2], 16)/255 for j in (1, 3, 5))]*3
        p.malla(K, pts, malla, tonos, suave=20)
    for r0, r1, z in ((1.68, R-.4, .33), (.42, 1.42, .6)):
        a, b = aro(r0), aro(r1)
        caras(p, 'agua', [[(*b[i], z), (*b[i+1], z), (*a[i+1], z), (*a[i], z)] for i in range(n)], '#8fb4b0', 0)
    p.torno(B, (0, 0, 0), [(.45, 0), (.45, .8), (.36, .86), (.2, .86), (.2, .8)], 20, color=MEDIO)
    # Los chorros caen en campana.
    for i in range(10 if not p.sencilla else 5):
        a = 2*pi*i/(10 if not p.sencilla else 5)
        camino = [(.12+.95*t, .84+1.5*t-2.0*t*t*1.15) for t in (0, .2, .4, .6, .8, .93)]
        p.tubo('liso', [(r*sin(a), r*cos(a), z) for r, z in camino], [.01, .014, .017, .02, .024, .03], 5, color='#dcebea')


def banca(p):
    """Poyo de ladrillo con listones de madera."""
    for s in S:
        box(p, B, s*.72, 0, .2, .3, .42, .4, CLARO, .012)
    for i in range(4 if not p.sencilla else 1):
        box(p, M, 0, -.18+i*.12 if not p.sencilla else 0, .43, 2.05, .1 if not p.sencilla else .46, .055, '#b5824f', .01)


def matera(p):
    """Cilindro grande de barro con su palma o su mata."""
    p.torno('liso', (0, 0, 0), [(.42, 0), (.46, .05), (.46, .62), (.5, .64), (.5, .74), (.42, .74), (.42, .66)], 22, color='#b4633f')
    p.torno('tierra', (0, 0, .64), [(.43, 0), (.43, .02), (0, .03)], 14, color=TIERRA)
    p.mata((0, 0, 1.15), (.62, .62, .5), 120, .2, VERDES, '#d9593f', 14)
    for i in range(5):
        a = i*1.26
        p.mata((.46*sin(a), .46*cos(a), .62), (.16, .16, .26), 16, .13, VERDES, caida=1.2, semilla=i+3)


def hiedra(p):
    """Enredadera que trepa: tupida al pie y deshilachada arriba."""
    r = Random(8)
    for i in range(30 if not p.sencilla else 16):
        t = (i+.5)/(30 if not p.sencilla else 16)
        z = .15+3.1*t**1.35
        x = r.uniform(-1, 1)*(1.5-.95*t)+.35*sin(z*1.7)
        p.mata((x, .05, z), (.42, .06, .36), 40, .17 if not p.sencilla else .11, VERDES+['#5b7a3a', '#94783e'], semilla=i, caida=.7)


def mesa(p):
    """Mesa de café con sombrilla y tres sillas."""
    p.torno(I, (0, 0, 0), [(.24, 0), (.24, .03), (.035, .06), (.035, .7), (.12, .72)], 14, color='#3b3733')
    p.torno(M, (0, 0, .72), [(.42, 0), (.43, .015), (.42, .035), (0, .035)], 20, color='#b5824f')
    rail(p, I, (0, 0, .72), (0, 0, 2.5), .04, '#d8d0bf')
    n = 8
    for i in range(n):
        a, b = 2*pi*i/n, 2*pi*(i+1)/n
        P0, P1, c = (1.25*sin(a), 1.25*cos(a), 2.12), (1.25*sin(b), 1.25*cos(b), 2.12), '#f1e6cc' if i % 2 else '#c65a40'
        caras(p, 'tela', [[P0, P1, (0, 0, 2.56)], [P1, P0, (0, 0, 2.53)], [(P0[0], P0[1], 1.98), (P1[0], P1[1], 1.98), P1, P0]], c, 0)
    for i in range(3):
        a = 2*pi*i/3+.4
        with en(p, .82*sin(a), .82*cos(a), 0, giro=degrees(a)):
            box(p, M, 0, 0, .45, .42, .42, .04, '#a87646', .01)
            box(p, M, 0, .2, .72, .42, .035, .3, '#a87646', .01)
            for s in S:
                for t in S:
                    box(p, I, s*.18, t*.18, .22, .03, .03, .44, '#3b3733', 0)


TRAZOS = dict(a=[(-.3, 0, 0, 1), (.3, 0, 0, 1), (-.17, .4, .17, .4)], b=[(-.28, 0, -.28, 1), (-.28, .96, .16, .96), (-.28, .52, .2, .52), (-.28, .04, .18, .04), (.27, .62, .27, .86), (.3, .14, .3, .42)], c=[(-.3, .2, -.3, .8), (-.24, .92, .26, .96), (-.24, .08, .26, .04)])


def letra(cual):
    def hacer(p):
        for x0, z0, x1, z1 in TRAZOS[cual]:
            l = hypot(x1-x0, z1-z0)
            box(p, L, (x0+x1)/2, .06, (z0+z1)/2, .13, .1, l+.09, '#e9dfc8', .01, ladeo=degrees(atan2(x1-x0, z1-z0)))
    return hacer


PARTS = dict(
    dentro=dentro, dentro_mata=lambda p: dentro(p, 1), dentro_flor=lambda p: dentro(p, 2), dentro_logia=dentro_logia,
    fuera=lambda p: por_fuera(p, 'puerta'), fuera_ciega=lambda p: por_fuera(p, 'ranura'),
    balcon=balcon, balcon_mata=lambda p: balcon(p, 1), balcon_estar=lambda p: balcon(p, 2),
    lado=lado, lado_ciego=lambda p: lado(p, ranura=False), lado_puerta=lambda p: lado(p, puerta=True), pretil=pretil,
    terraza=terraza, terraza_verde=lambda p: terraza(p, True), cubierta=cubierta, corona=corona,
    aleta=aleta, aleta_pie=lambda p: aleta(p, PIE, HUECO, False), aleta_tapa=aleta_tapa,
    pie_muro=pie_muro, pie_local=pie_local, pie_portal=pie_portal, pie_paso=paso,
    pie_fuera=lambda p: por_fuera(p, 'muro', PIE, HUECO), pie_lado=lambda p: lado(p, PIE, HUECO, False),
    farola=farola, fuente=fuente, banca=banca, matera=matera, hiedra=hiedra, mesa=mesa,
    letra_a=letra('a'), letra_b=letra('b'), letra_c=letra('c'))
SIN_PISO = {n for n in PARTS if n not in ('farola', 'fuente', 'banca', 'matera', 'mesa')}
LIMITES = {n: (1700, 330) for n in PARTS}
LIMITES.update(terraza=(5200, 700), terraza_verde=(6000, 900), pretil=(3500, 420), corona=(3600, 800), fuente=(4200, 900), matera=(2200, 420), hiedra=(5200, 500), pie_paso=(3200, 420), mesa=(1400, 500), farola=(1500, 420),
               dentro_mata=(2200, 330), dentro_flor=(2200, 330), dentro_logia=(2400, 330), balcon_mata=(2400, 420), pie_portal=(2600, 330))
ALCANCE = {n: .9 for n in ('balcon', 'balcon_mata', 'balcon_estar', 'pie_paso', 'pie_portal', 'dentro_logia')}
