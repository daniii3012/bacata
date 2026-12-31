"""Interior de la Catedral por módulos: columnas, bóvedas con lunetos, naves laterales, capillas, crucero, coro y altar mayor.

Cada vano mide 6,2 m y tiene su origen en el centro del tramo, sobre el eje de la iglesia y a nivel del piso.
"""
from contextlib import contextmanager
from math import acos, asin, cos, hypot, pi, sin, sqrt
from random import Random

from mathutils import Vector

from albanil import contorno, lienzo, marco, tapia, ventana
from cantera import *
from sitio import I, K, M, S, V, box, disc, rail, strip, sweep
import tallas

U_ = 'estuco'
ORO, ORO_V = '#dab05a', '#a98244'
BLANCO, CREMA, PANO, HUESO_N = '#f8f1e0', '#f1dfb8', '#e2cfa0', '#eed9ae'
PINO, CAOBA = '#e6b072', '#cf8a50'
R0, R1, CL, MURO, PASO = 4.7, 3.175, 8.925, 12.1, 6.2
APOYO, IMPOSTA = 5.225, 9.8
NAVE = (4.7, 5.75)


@contextmanager
def en(p, *a, **k):
    """Marco dentro de otro marco: lo que se ponga adentro puede volver a moverse sin perder el de afuera."""
    antes, suelto = p.marco.copy(), p.__dict__.get('mover')
    p.mover(*a, **k)
    base, clase = p.marco.copy(), type(p).mover

    def relativo(*a, **k):
        clase(p, *a, **k)
        p.marco = base @ p.marco
        return p
    p.mover = relativo
    try:
        yield
    finally:
        p.marco = antes
        if suelto:
            p.mover = suelto
        else:
            del p.__dict__['mover']


def hacia(p, x, f, z):
    """Voltea cada cara de la última malla hacia el punto dado."""
    me, q = p.partes[-1][0], Vector((x, -f, z))
    q = p.marco @ q
    for c in me.polygons:
        if (q-c.center).dot(c.normal) < 0:
            c.flip()


def cinta(p, pts, nors, perfil, c, m='liso', cerrada=False, suave=40):
    """Moldura tendida sobre una superficie curva. `perfil` son pares (a lo ancho, hacia afuera)."""
    q, n = [Vector(a) for a in pts], [Vector(a).normalized() for a in nors]
    k = len(q)
    filas = []
    for i in range(k):
        a, b = (q[i-1], q[(i+1) % k]) if cerrada else (q[max(0, i-1)], q[min(k-1, i+1)])
        l = (b-a).cross(n[i]).normalized()
        filas.append([tuple(q[i]+l*u+n[i]*v) for u, v in perfil])
    if cerrada:
        filas.append(filas[0])
    sweep(p, filas, c, (), m, suave)


FILETE = [(-.055, -.01), (-.055, .03), (-.02, .055), (.02, .055), (.055, .03), (.055, -.01)]
BANDA = [(-.45, -.12), (-.45, .12), (-.37, .17), (-.29, .12), (-.27, .09), (.27, .09), (.29, .12), (.37, .17), (.45, .12), (.45, -.12)]


def roseta(p, x, f, z, r, n=(0, 0, -1), c=ORO, petalos=8):
    """Flor de dos coronas. `n` es hacia dónde mira."""
    n = Vector(n).normalized()
    u = n.cross(Vector((0, 1, 0)) if abs(n.y) < .9 else Vector((1, 0, 0))).normalized()
    v = n.cross(u)
    o = Vector((x, f, z))
    pts, caras = [], []
    for capa, (ra, h, giro) in enumerate(((r, .16*r, 0), (r*.6, .34*r, .5))):
        k = petalos if not p.sencilla else 5
        for i in range(k):
            a, w = 2*pi*(i+giro)/k, pi/k*.92
            b = len(pts)
            for q, s, t in ((.12*ra, 0, h*.7), (.62*ra, -w, h*.55), (ra, 0, h*.12), (.62*ra, w, h*.55), (.6*ra, 0, h*1.15)):
                d = u*cos(a+s)+v*sin(a+s)
                pts.append(tuple(o+d*q+n*t))
            caras += [(b, b+1, b+4), (b+1, b+2, b+4), (b+2, b+3, b+4), (b+3, b, b+4)]
    p.malla('liso', pts, caras, color=c, suave=50)
    hacia(p, *(o+n*9))
    if not p.sencilla:
        b = [tuple(o+(u*cos(2*pi*i/8)+v*sin(2*pi*i/8))*r*.2+n*r*.3) for i in range(8)]+[tuple(o+n*r*.48)]
        p.malla('liso', b, [(i, (i+1) % 8, 8) for i in range(8)], color=c, suave=60)
        hacia(p, *(o+n*9))


# ------------------------------------------------------------------ bóvedas
luneto = lambda f: .5+sqrt(max(0, 6.25-f*f))


def boveda(p, c, r, x0, x1, tono=CREMA, fondo=PANO):
    """Cañón de radio `r` sobre el eje `x = c`, cortado por los arcos que se abren a cada lado."""
    n = 5 if p.sencilla else 14
    m = 8 if p.sencilla else 26
    fs = [-2.5*cos(pi*i/n) for i in range(n+1)]
    corte = [asin(min(1, luneto(f)/r)) for f in fs]
    P = lambda a, f, d=0.: (c+(r-d)*cos(a), f, IMPOSTA+(r-d)*sin(a))
    pts = [P(t+(pi-2*t)*j/m, f) for f, t in zip(fs, corte) for j in range(m+1)]
    caras = [(i*(m+1)+j, i*(m+1)+j+1, (i+1)*(m+1)+j+1, (i+1)*(m+1)+j) for i in range(n) for j in range(m)]
    for a, b in ((-3.1, -2.5), (2.5, 3.1)):
        o = len(pts)
        pts += [P(pi*j/m, f) for f in (a, b) for j in range(m+1)]
        caras += [(o+j, o+j+1, o+m+2+j, o+m+1+j) for j in range(m)]
    p.malla(U_, pts, caras, color=tono, suave=40)
    hacia(p, c, 0, IMPOSTA)
    for s in S:
        fin = x1 if s > 0 else x0
        q = [(c+s*r, fs[0], IMPOSTA-.12), (fin, fs[0], IMPOSTA-.12)]
        for f, t in zip(fs, corte):
            q += [(c+s*r*cos(t), f, IMPOSTA+luneto(f)), (fin, f, IMPOSTA+luneto(f))]
        q += [(c+s*r, fs[-1], IMPOSTA-.12), (fin, fs[-1], IMPOSTA-.12)]
        p.malla(U_, q, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(q)//2-1)], color=HUESO_N, suave=40)
        hacia(p, (c+s*r+fin)/2, 0, IMPOSTA)
        if p.sencilla:
            continue
        # Filete dorado en la arista y banda por debajo del arco.
        pp = [(c+s*r*cos(t), f, IMPOSTA+luneto(f)) for f, t in zip(fs, corte)]
        cinta(p, pp, [(-s*.5, 0, -1) for _ in pp], FILETE, ORO)
        medio = (c+s*r+fin)/2 if r > 4 else fin-s*.42
        a = [(medio, 2.5*cos(g), IMPOSTA+.5+2.5*sin(g)) for g in (pi*i/22 for i in range(23))]
        cinta(p, a, [(0, -cos(pi*i/22), -sin(pi*i/22)) for i in range(23)], [(u*.5, v*.55) for u, v in BANDA], CREMA, U_)
        for i in range(1, 22, 2):
            g = pi*i/22
            roseta(p, medio, 2.44*cos(g), IMPOSTA+.5+2.44*sin(g), .13, (0, -cos(g), -sin(g)), ORO, 6)
    if p.sencilla:
        return
    en_curva = lambda a, f: (P(a, f), (-cos(a), 0, -sin(a)))
    if r > 4:
        # Paño hundido con sus esquinas recortadas, doble filete y medallón.
        lados = [(-1.02, 1.55), (-.9, 1.9), (-.62, 2.3), (.62, 2.3), (.9, 1.9), (1.02, 1.55), (1.02, -1.55), (.9, -1.9), (.62, -2.3), (-.62, -2.3), (-.9, -1.9), (-1.02, -1.55)]
        # El paño se angosta en la mitad, donde entran los lunetos.
        borde = []
        for (a0, f0), (a1, f1) in zip(lados, lados[1:]+lados[:1]):
            k = 10 if abs(a1-a0) > 1 or abs(f1-f0) > 2 else 2
            for i in range(k):
                a, f = a0+(a1-a0)*i/k, f0+(f1-f0)*i/k
                tope = pi/2-asin(min(1, luneto(f)/r))-.13
                borde.append((max(-tope, min(tope, a)), f))
        for quita, ancho in ((0, 1.), (.09, .55)):
            q = [en_curva(pi/2+a*(1-quita), f*(1-quita*.8)) for a, f in borde]
            cinta(p, [a for a, _ in q], [b for _, b in q], [(u*ancho, v*ancho) for u, v in FILETE], ORO if not quita else ORO_V, cerrada=True)
        g = 14
        pts, caras = [], []
        for i in range(g+1):
            f = -2.12+4.24*i/g
            tope = min(.93, pi/2-asin(min(1, luneto(f)/r))-.24)
            pts += [P(pi/2+tope*(2*j/12-1), f, .012) for j in range(13)]
        caras = [(i*13+j, i*13+j+1, i*13+14+j, i*13+13+j) for i in range(g) for j in range(12)]
        p.malla(U_, pts, caras, color=fondo, suave=60)
        hacia(p, c, 0, IMPOSTA)
    k = 1.08 if r > 4 else .82
    for rad, tono_, w in ((k, ORO, 1.3), (k*.8, ORO_V, .7), (k*.42, ORO, .6)):
        q = [en_curva(pi/2+rad*cos(t)/r, rad*sin(t)) for t in (2*pi*i/28 for i in range(28))]
        cinta(p, [a for a, _ in q], [b for _, b in q], [(u*w, v*w) for u, v in FILETE], tono_, cerrada=True)
    roseta(p, c, 0, IMPOSTA+r-.03, k*.36, petalos=10)
    for i in range(8):
        t = 2*pi*i/8
        q, d = en_curva(pi/2+k*.61*cos(t)/r, k*.61*sin(t))
        roseta(p, *q, k*.15, d, ORO, 6)


def fajon(r, c=0.):
    def hacer(p):
        """Arco de refuerzo entre bóvedas, con casetones."""
        n = 12 if p.sencilla else 34
        a = [pi*i/n for i in range(n+1)]
        cinta(p, [(c+r*cos(t), 0, IMPOSTA+r*sin(t)) for t in a], [(-cos(t), 0, -sin(t)) for t in a], BANDA if not p.sencilla else [(-.45, -.12), (-.45, .14), (.45, .14), (.45, -.12)], BLANCO, U_)
        if p.sencilla:
            return
        k = 13 if r > 4 else 9
        for i in range(k):
            t = pi*(i+.5)/k
            d = (-cos(t), 0, -sin(t))
            o = (c+(r-.09)*cos(t), 0, IMPOSTA+(r-.09)*sin(t))
            roseta(p, *o, .17, d, ORO)
            w = pi/k*.42
            q = [(t-w, -.22), (t+w, -.22), (t+w, .22), (t-w, .22)]
            pp = [(c+(r-.085)*cos(u), f, IMPOSTA+(r-.085)*sin(u)) for u, f in q]
            for (g, h) in zip(pp, pp[1:]+pp[:1]):
                cinta(p, [g, h], [d, d], [(-.016, 0), (-.016, .02), (.016, .02), (.016, 0)], ORO_V)
    return hacer


# ------------------------------------------------------------------ apoyos
def dado(p, x0, x1, f0, f1, cerrada=True, planta=None):
    """Trozo de entablamento sobre cada apoyo, con friso y dentículos dorados."""
    q = planta or [(x0, f1), (x1, f1), (x1, f0), (x0, f0)]
    if not planta:
        box(p, U_, (x0+x1)/2, (f0+f1)/2, 8.85, x1-x0-.02, f1-f0-.02, 1.88, BLANCO, 0)
    corrida(p, q, [(-.04, 7.9), (.02, 7.9), (.02, 8.06), (.05, 8.08), (.05, 8.24), (.11, 8.29), (.11, 8.35), (0, 8.38), (0, 8.96), (-.04, 8.96)], BLANCO, U_, cerrada=cerrada)
    corrida(p, q, [(-.04, 9.12), (.1, 9.12), (.13, 9.18), (.27, 9.22), (.27, 9.36), (.3, 9.39), (.36, 9.5), (.38, 9.6), (.38, 9.66), (-.04, 9.72)], BLANCO, U_, cerrada=cerrada)
    corrida(p, q, [(-.04, 9.7), (.04, 9.7), (.04, 9.82), (-.04, 9.82)], BLANCO, U_, cerrada=cerrada)
    if p.sencilla:
        return
    corrida(p, q, [(.0, 8.29), (.12, 8.29), (.13, 8.32), (.12, 8.35), (0, 8.35)], ORO, 'liso', cerrada=cerrada)
    corrida(p, q, [(.3, 9.58), (.385, 9.58), (.395, 9.62), (.385, 9.66), (.3, 9.66)], ORO, 'liso', cerrada=cerrada)
    lados = list(zip(q, q[1:]+q[:1] if cerrada else q[1:]))
    for a, b in lados:
        l = hypot(b[0]-a[0], b[1]-a[1])
        if l < .2:
            continue
        d = ((b[0]-a[0])/l, (b[1]-a[1])/l)
        n = (-d[1], d[0])
        k = max(2, round(l/.13))
        for i in range(k):
            t = (i+.5)*l/k
            ang = 0 if abs(n[1]) > .5 else 90
            box(p, 'liso', a[0]+d[0]*t+n[0]*.06, a[1]+d[1]*t+n[1]*.06, 9.04, .07, .12, .13, ORO, 0, giro=ang)
        if l > .6:
            roseta(p, (a[0]+b[0])/2+n[0]*.01, (a[1]+b[1])/2+n[1]*.01, 8.67, .22, (n[0], n[1], 0), ORO)
            for s in S:
                voluta(p, (a[0]+b[0])/2+d[0]*s*.36+n[0]*.02, (a[1]+b[1])/2+d[1]*s*.36+n[1]*.02, 8.66, (d[0]*s, d[1]*s), .12, ORO, 'liso', .3, n=9)


def apoyo(p):
    """Columna de la nave. Origen al centro de la basa."""
    y = columna(p, 0, 0, 0, .62, 6.62, BLANCO, 'liso', 34, .5)
    corintio(p, 0, 0, y-.02, .53, 1.3, ORO, 'liso', tabla=BLANCO)
    dado(p, -.525, .525, -.6, .6)


def pilastra_muro(p):
    """Pilastra de la nave lateral contra el muro de la derecha: mira a la izquierda."""
    with en(p, MURO, 0, 0, giro=270):
        box(p, U_, 0, .12, .26, 1.24, .36, .52, HUESO_N, .02)
        box(p, U_, 0, .1, 3.8, .92, .22, 5.8, BLANCO, .02)
        box(p, U_, 0, .215, 3.8, .62, .02, 5.2, CREMA, .006)
        pl = [(-.46, 0), (-.46, .21), (.46, .21), (.46, 0)]
        corrida(p, pl, [(-.02, .5), (.12, .5), (.14, .57), (.12, .64), (.05, .68), (.08, .74), (.05, .8), (-.02, .82)], BLANCO, U_)
        corintio_plano(p, 0, 6.6, .92, .21, 1.3, ORO, 'liso')
        dado(p, 0, 0, 0, 0, False, [(-.6, -.02), (-.6, .26), (.6, .26), (.6, -.02)])
        box(p, U_, 0, .1, 8.85, 1.18, .3, 1.88, BLANCO, 0)


# ------------------------------------------------------------------ pinturas y retablos
def cuadro(p, x, z, w, h, f=0., tema=0, marca=.16):
    """Óleo oscuro con su marco dorado: figura de manto, resplandor y fondo de tierra."""
    r = Random(tema*7+3)
    n, m = (7, 9) if p.sencilla else (30, max(14, round(30*h/w)))
    mantos = [('#27406b', '#8e2f28'), ('#7a2a20', '#c9a24c'), ('#3f5a3a', '#b98a4a'), ('#d9d0bd', '#2f3f66'), ('#5a3a24', '#8a7a5c'), ('#6a2f4a', '#d8c088')][tema % 6]
    H = lambda c: Vector((int(c[1:3], 16)/255, int(c[3:5], 16)/255, int(c[5:7], 16)/255))
    A, B = H(mantos[0]), H(mantos[1])
    fig = [(r.uniform(-.1, .1), 0, 1.)]+[(s*r.uniform(.5, .7), -.1, .62) for s in S if r.random() < .75]

    def tono(u, v):
        d = hypot(u-fig[0][0], (v-.42)*1.2)
        c = H('#2a1a10').lerp(H('#6b4a24'), max(0, min(1, .5+.5*v*.4+r.uniform(-.12, .12))))
        c = c.lerp(H('#e0b864'), max(0, 1-d*1.5)**1.4*.85)
        if v < -.72:
            c = H('#3a2616').lerp(H('#5c4226'), r.random())
        for i, (cx, cz, k) in enumerate(fig):
            a, b = (u-cx)/k, (v-cz+(1-k)*.4)/k
            ancho = .13+.17*(max(0, .34-b))+(.05 if b < -.5 else 0)
            if -.92 < b < .34 and abs(a) < ancho:
                t = A if (a > .02-b*.12) == (i % 2 == 0) else B
                c = t*(.72+.5*max(0, 1-abs(a/ancho+.35))+r.uniform(-.07, .07))
            if hypot(a, (b-.45)*.86) < .1:
                c = H('#c98f64')*(.9+.25*(a < 0))
            elif hypot(a, (b-.47)*.86) < .15:
                c = H('#e9c25f') if b > .4 else H('#3b2214')
            if .0 < b < .16 and abs(abs(a)-.13) < .05:
                c = H('#c08a60')
        return tuple(max(0, min(1, q)) for q in c)
    # La malla va temblada: así cada cara parece una pincelada y no un cuadrito.
    t = lambda i, k: r.uniform(-.42, .42) if 0 < i < k and not p.sencilla else 0
    pts = [(x-w/2+w*(i+t(i, n))/n, f+.05, z+h*(j+t(j, m))/m) for j in range(m+1) for i in range(n+1)]
    caras = [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)]
    p.malla('liso', pts, caras, color=[tono(*(sum(2*(pts[k][e]-o)/l-1 for k in q)/4 for e, o, l in ((0, x-w/2, w), (2, z, h)))) for q in caras], suave=30)
    hacia(p, x, f+9, z)
    marco(p, x, z, w, h, False, ORO, 'liso', f, marca, .13, .02)
    box(p, 'liso', x, f+.05, z-marca/2, w+2*marca, .12, marca, ORO, .015)
    if not p.sencilla:
        for s in S:
            for t in (0, 1):
                roseta(p, x+s*(w/2+marca*.5), f+.13, z-marca*.5+t*(h+marca), marca*.85, (0, 1, 0), ORO)


def cirio(p, x, f, z, h=.55, pie=.42):
    p.torno('liso', (x, f, z), [(.1, 0), (.035, .06), (.028, pie*.5), (.045, pie*.55), (.028, pie*.62), (.026, pie*.92), (.075, pie)], 10, color=ORO)
    p.torno('liso', (x, f, z+pie), [(.032, 0), (.03, h)], 8, color='#f7f0dc')
    p.torno('luz', (x, f, z+pie+h), [(.012, 0), (.026, .04), (.002, .12)], 6, color='#ffcf7a')


def florero(p, x, f, z, k=1., flor='#f6efe6', semilla=0):
    p.torno('liso', (x, f, z), [(.07*k, 0), (.05*k, .04*k), (.11*k, .16*k), (.1*k, .26*k), (.06*k, .3*k), (.08*k, .34*k)], 12, color='#e9e2d0')
    if not p.sencilla:
        p.mata((x, f, z+.52*k), (.24*k, .2*k, .2*k), 60, .13*k, ['#2f5a2c', '#47743a', '#5f8a45'], flor, 26, semilla=semilla)


def retablo(tema, tono, cual, manto):
    def hacer(p):
        """Retablo de una capilla, con mesa, hornacina iluminada, columnas y remate pintado. Mira a f positivo."""
        c, o = tono, ORO
        box(p, K, 0, .55, .09, 4.4, 1.7, .18, '#d6cbb2', .02)
        box(p, K, 0, .3, .68, 2.5, .8, 1., '#cfc2a4', .02)
        box(p, K, 0, .32, 1.21, 2.8, 1.0, .08, '#e9e2d0', .015)
        box(p, 'tela', 0, .33, 1.26, 2.5, .96, .02, '#fbf7ec', .006)
        box(p, 'tela', 0, .82, 1.1, 2.5, .015, .3, '#fbf7ec', 0)
        box(p, 'pintada', 0, .04, 3.1, 4.3, .3, 6.0, c, .02)
        for s in S:
            box(p, 'pintada', s*1.72, .3, .95, .8, .62, 1.7, c, .03)
            box(p, 'liso', s*1.72, .62, 1.0, .5, .03, 1.1, o, .01)
            for x in (1.42, 2.0):
                salomon(p, s*x, .38, 1.8, .115, 2.75, o)
            box(p, 'pintada', s*1.72, .3, 4.72, .92, .58, .34, c, .02)
            corrida(p, [(s*1.72-.46, 0), (s*1.72-.46, .6), (s*1.72+.46, .6), (s*1.72+.46, 0)], gola(4.88, .3, .2), o, 'liso')
        corrida(p, [(-1.26, .19), (1.26, .19)], gola(4.88, .3, .2), o, 'liso')
        # Hornacina con su santo.
        nicho(p, 0, 1.75, 1.3, 2.75, .2, .1, '#2f4260')
        p.partes[-1]
        rosca(p, 0, 1.75, 1.3, 2.75, .2, .16, .09, o, True, 16)
        with en(p, 0, .42, 1.52, escala=.98):
            cual(p, manto)
        # Segundo cuerpo: óleo entre pilastras, frontón curvo y volutas.
        box(p, 'pintada', 0, .12, 6.05, 2.5, .34, 1.8, c, .02)
        cuadro(p, 0, 5.4, 1.2, 1.25, .3, tema, .1)
        for s in S:
            box(p, 'liso', s*1.02, .32, 6.05, .22, .1, 1.5, o, .015)
            if not p.sencilla:
                voluta(p, s*1.55, .3, 5.62, (s, 0), .36, o, 'liso', .24)
                voluta(p, s*1.42, .3, 6.3, (s, 0), .2, o, 'liso', .24)
                p.torno('liso', (s*1.9, .4, 5.2), [(.1, 0), (.06, .06), (.14, .2), (.13, .3), (.05, .38), (.09, .46), (.001, .66)], 10, color=o)
        n = 6 if p.sencilla else 18
        arco = [(-1.35+2.7*i/n, 6.9+.42*sin(pi*i/n)) for i in range(n+1)]
        sweep(p, [[(x, d, z+h) for d, h in ((-.04, 0), (.36, 0), (.46, .08), (.48, .18), (-.04, .2))] for x, z in arco], o, (), 'liso', 40)
        p.placa('pintada', (0, 0, 0), arco+[(1.35, 6.85), (-1.35, 6.85)], .3, bisel=0, color=c)
        if p.sencilla:
            return
        roseta(p, 0, .32, 7.08, .17, (0, 1, 0))
        for s in S:
            for i in range(2):
                cirio(p, s*(.62+.34*i), .3, 1.27)
            florero(p, s*1.72, .5, 1.8, .7, ('#f6efe6', '#e6b7b0')[tema % 2], tema+s)
            for z in (2.2, 3.1, 4.0):
                voluta(p, s*.86, .2, z, (s, 0), .13, o, 'liso', .3, n=9)
                voluta(p, s*.86, .2, z+.4, (-s, 0), .1, o, 'liso', .3, n=9)
    return hacer


def salomon(p, x, f, z, r, h, c=ORO):
    """Columnita torcida dorada."""
    n, m = (5, 5) if p.sencilla else (30, 8)
    p.torno('liso', (x, f, z), [(r*1.6, 0), (r*1.6, r*.6), (r*1.2, r*.9), (r*1.1, r*1.2)], 10, color=c)
    filas = []
    for i in range(n+1):
        t = i/n
        g, o = 2*pi*3.4*t, r*.3*min(1, 8*t, 8*(1-t))
        filas.append([(x+o*cos(g)+r*.86*cos(2*pi*k/m), f+o*sin(g)+r*.86*sin(2*pi*k/m), z+r+t*(h-r*3.4)) for k in range(m)])
    sweep(p, filas, c, (), 'liso', 60)
    p.torno('liso', (x, f, z+h-r*2.5), [(r, 0), (r*1.05, r*.4), (r*1.4, r*1.4), (r*1.75, r*2), (r*1.75, r*2.5)], 8, giro=22.5, color=c)


# ------------------------------------------------------------------ tramos
def central(p):
    boveda(p, 0, R0, -NAVE[1], NAVE[1])


def lateral(abierta, tema=0):
    def hacer(p):
        """Nave de la derecha; la de la izquierda es la misma pieza con media vuelta."""
        boveda(p, CL, R1, NAVE[1], MURO, HUESO_N)
        with en(p, MURO, 0, 0, giro=270):
            vanos = [(0, 0, 3.8, 7.1, True)] if abierta else []
            tapia(p, U_, -PASO/2, PASO/2, 0, 13, .4, vanos+[(0, 10.1, 1.7, 1.9)], CREMA, 0, 18)
            ventana(p, 0, 10.1, 1.7, 1.9, False, 0, .3, 3, 3, c='#4a3322', cm=ORO, ancho=.12, sale=.05, vidrio='#ffe9b8')
            rosca(p, 0, 0 if abierta else 1.2, 3.8, 7.1 if abierta else 5.9, 0, .34, .1, BLANCO, True, 22)
            for s in S:
                box(p, K, s*2.5, .04, .42, 1.1, .1, .84, '#b9a98a', .015)
            corrida(p, [(-2.6, 0), (2.6, 0)], [(-.02, 9.3), (.05, 9.3), (.1, 9.42), (.22, 9.5), (.24, 9.62), (-.02, 9.7)], BLANCO, U_)
            corrida(p, [(-2.6, 0), (2.6, 0)], [(-.02, 8.1), (.04, 8.1), (.06, 8.16), (.04, 8.22), (-.02, 8.22)], ORO, 'liso')
            if abierta:
                return
            # Tramo de la torre: arco ciego con un óleo grande y el confesionario debajo.
            lienzo(p, U_, 0, 1.2, 3.8, 5.9, True, .012, PANO, 18)
            cuadro(p, 0, 3.0, 2.2, 2.9, .02, tema, .2)
            confesionario(p)
    return hacer


def confesionario(p):
    c, d = CAOBA, '#b0693a'
    box(p, M, 0, .5, .08, 2.7, 1.1, .16, d, .02)
    box(p, M, 0, .12, 1.2, 2.6, .2, 2.2, c, .015)
    for x in (-1.25, -.46, .46, 1.25):
        box(p, M, x, .5, 1.2, .1, .94, 2.2, c, .02)
    box(p, M, 0, .52, 2.36, 2.76, 1.14, .16, d, .03)
    box(p, M, 0, .82, .58, .84, .06, .86, c, .015)
    box(p, 'tela', 0, .8, 1.6, .82, .03, 1.2, '#6b1f24', .01)
    if p.sencilla:
        return
    box(p, M, 0, .86, .58, .56, .04, .56, d, .012)
    for s in S:
        for i in range(6):
            strip(p, M, s*.46-.0, .7+.09*i-.1, s*.46, .7+.09*i, 1.0, .02, .02, c)
        box(p, M, s*.86, .3, .62, .62, .4, .06, c, .01)
    n = 12
    arco = [(-1.2+2.4*i/n, 2.44+.34*sin(pi*i/n)) for i in range(n+1)]
    p.placa(M, (0, .86, 0), arco+[(1.2, 2.42), (-1.2, 2.42)], .1, bisel=.01, color=c)
    roseta(p, 0, .97, 2.58, .11, (0, 1, 0))


def capilla(p):
    """Capilla abierta en el muro de la derecha: bóveda baja, reja torneada y paredes con zócalo."""
    x0, x1, a = MURO+.36, 20.7, 2.85
    n = 6 if p.sencilla else 16
    q = [(x, a*cos(pi*i/n), 4.8+a*sin(pi*i/n)) for x in (x0, x1) for i in range(n+1)]
    q += [(x, s*a, 0) for x in (x0, x1) for s in S]
    o = 2*(n+1)
    p.malla(U_, q, [(i, i+1, n+2+i, n+1+i) for i in range(n)]+[(n, o, o+2, 2*n+1), (0, o+1, o+3, n+1)], color=HUESO_N, suave=40)
    hacia(p, (x0+x1)/2, 0, 4)
    p.malla(U_, [(x1, a*cos(pi*i/n), 4.8+a*sin(pi*i/n)) for i in range(n+1)]+[(x1, -a, 0), (x1, a, 0)], [tuple(range(n+3))], color='#d3b98c', suave=20)
    hacia(p, x0, 0, 3)
    # Fondo del muro de la nave visto desde adentro.
    borde = contorno(0, 0, 3.8, 7.1, True, 0, n)
    fuera = [(max(-a, min(a, u*1.6)), max(0, v)) for u, v in borde]
    fuera = [(-a, 0)]+[(a*-cos(pi*i/n), 4.8+a*sin(pi*i/n)) for i in range(n+1)]+[(a, 0)]
    pts = [(x0, u, v) for u, v in borde]+[(x0, u, v) for u, v in fuera]
    k = len(borde)
    if len(fuera) == k:
        p.malla(U_, pts, [(i, i+1, k+i+1, k+i) for i in range(k-1)], color=HUESO_N, suave=20)
        hacia(p, x1, 0, 4)
    for s in S:
        for z, h, d, c in ((.45, .9, .06, '#a98f68'), (.95, .1, .1, '#e6d8b6'), (4.8, .16, .12, BLANCO)):
            box(p, K, (x0+x1)/2, s*(a-d/2), z, x1-x0, d, h, c, 0 if h > .5 else .012)
        with en(p, 16.8, s*a, 0, giro=180 if s > 0 else 0):
            cuadro(p, 0, 1.7, 1.9, 2.3, 0, 3+s, .14)
        if not p.sencilla:
            for x in (14.2, 16.6, 19.0):
                pp = [(x, a*cos(pi*i/n), 4.8+a*sin(pi*i/n)) for i in range(n+1)]
                if s > 0:
                    cinta(p, pp, [(0, -cos(pi*i/n), -sin(pi*i/n)) for i in range(n+1)], [(-.12, 0), (-.12, .05), (.12, .05), (.12, 0)], CREMA, U_)
    # Reja de madera torneada con copete.
    x = MURO+.2
    for z, h in ((.12, .24), (1.05, .1), (2.55, .12)):
        box(p, M, x, 0, z, .12, 3.78, h, CAOBA, .015)
    for i in range(21 if not p.sencilla else 8):
        f = -1.8+3.6*i/(20 if not p.sencilla else 7)
        if p.sencilla or abs(abs(f)-1.8) < .01 or abs(f) < .01:
            box(p, M, x, f, 1.35, .09, .09, 2.3, CAOBA, 0)
            continue
        p.torno(M, (x, f, .24), [(.032, 0), (.032, .1), (.018, .16), (.036, .34), (.016, .52), (.03, .7), (.032, .78)], 7, color=PINO)
        p.torno(M, (x, f, 1.1), [(.032, 0), (.03, .1), (.017, .2), (.034, .5), (.017, .84), (.022, 1.2), (.032, 1.4)], 7, color=PINO)
        p.torno('liso', (x, f, 2.6), [(.03, 0), (.045, .06), (.02, .13), (.001, .26)], 7, color=ORO)
    if not p.sencilla:
        p.tubo(I, [(16.6, 0, 7.6), (16.6, 0, 6.3)], .012, 5, color='#7d6537')
        p.torno('liso', (16.6, 0, 5.9), [(.03, 0), (.1, .06), (.16, .16), (.05, .3), (.03, .44)], 12, color=ORO)
        for i in range(6):
            g = pi*i/3
            p.tubo('liso', [(16.6, 0, 6.05), (16.6+.2*cos(g), .2*sin(g), 5.92), (16.6+.34*cos(g), .34*sin(g), 6.06)], .014, 5, color=ORO)
            p.torno('luz', (16.6+.34*cos(g), .34*sin(g), 6.08), [(.03, 0), (.06, .06), (.045, .14), (.01, .18)], 8, color='#ffe2a4')


def entrada(p):
    """Muro de los pies, visto desde la nave. Origen en el eje de la iglesia, sobre la cara de adentro."""
    with en(p, giro=180):
        vanos = [(0, 0, 3.75, 6.5)]
        tapia(p, U_, -MURO-.1, MURO+.1, 0, 14.7, .28, vanos, CREMA, 0)
        marco(p, 0, 0, 3.75, 6.5, False, BLANCO, U_, 0, .4, .12, .05)
        pl = [(-2.4, 0), (-2.4, .1), (2.4, .1), (2.4, 0)]
        corrida(p, pl, [(-.02, 6.95), (.05, 6.95), (.08, 7.1), (.0, 7.14), (.0, 7.5), (.16, 7.58), (.3, 7.68), (.32, 7.82), (-.02, 7.86)], BLANCO, U_)
        corrida(p, pl, [(.0, 7.02), (.09, 7.02), (.1, 7.06), (.09, 7.1), (0, 7.1)], ORO, 'liso')
        cuadro(p, 0, 8.7, 3.0, 3.7, .03, 2, .24)
        rosca(p, 0, 8.3, 4.1, 5.2, 0, .24, .1, BLANCO, True, 22)
        for s in S:
            x = s*9.1
            marco(p, x, 0, 2.7, 5.2, False, BLANCO, U_, 0, .3, .1, .02)
            box(p, U_, x, .02, 2.6, 2.7, .04, 5.2, '#3a2a1c', 0)
            for d in S:
                porton(p, x+d*.675, 0, 1.34, 5.18, .1, PINO, filas=12, cols=4, bandas=6)
            corrida(p, [(x-1.75, 0), (x-1.75, .08), (x+1.75, .08), (x+1.75, 0)], gola(5.55, .4, .28), BLANCO, U_)
            cuadro(p, x, 6.7, 1.9, 2.5, .02, 4+s, .16)
            # Pila de agua bendita.
            q = s*3.3
            p.torno(K, (q, .62, 0), [(.3, 0), (.32, .06), (.2, .16), (.11, .3), (.1, .62), (.16, .72), (.34, .82), (.42, .96), (.42, 1.02), (.36, 1.02), (.25, .92), (.001, .9)], 24, color='#e4dcc8')


def crucero(p):
    """Cruce de naves con la cúpula, y los brazos con su cañón. Origen en el centro del cruce."""
    a, zc = 4.77, 14.57
    R = a*sqrt(2)
    # Pechinas.
    n, m = (6, 3) if p.sencilla else (18, 9)
    for q in range(4):
        pts, tono = [], []
        for i in range(n+1):
            g = pi/2*i/n
            d = a/max(cos(g), sin(g))
            for j in range(m+1):
                r = a+(d-a)*j/m
                h = g+pi/2*q
                pts.append((r*cos(h), r*sin(h), IMPOSTA+sqrt(max(0, R*R-r*r))))
        caras = [(i*(m+1)+j, i*(m+1)+j+1, (i+1)*(m+1)+j+1, (i+1)*(m+1)+j) for i in range(n) for j in range(m)]
        p.malla(U_, pts, caras, color=PANO, suave=60)
        hacia(p, 0, 0, IMPOSTA-3)
        if p.sencilla:
            continue
        h = pi/4+pi/2*q
        # Medallón de cada evangelista.
        d0 = Vector((cos(h), sin(h), 0))
        o = Vector((0, 0, IMPOSTA))
        alto = asin(.62)
        eje = (d0*cos(alto)+Vector((0, 0, 1))*sin(alto)).normalized()
        u = Vector((0, 0, 1)).cross(eje).normalized()
        v = eje.cross(u)
        def en_esfera(x, y, dentro=0.):
            w = (eje*sqrt(max(0, 1-(x*x+y*y)/(R*R)))+u*(x/R)+v*(y/R)).normalized()
            return tuple(o+w*(R-dentro)), tuple(-w)
        for k, w, c in ((1., 1.5, ORO), (.88, .7, ORO_V)):
            q_ = [en_esfera(.92*k*cos(t), 1.08*k*sin(t)) for t in (2*pi*i/30 for i in range(30))]
            cinta(p, [e for e, _ in q_], [e for _, e in q_], [(s*w, t*w) for s, t in FILETE], c, cerrada=True)
        pts, caras, tono = [en_esfera(0, 0, .02)[0]], [], []
        aros, radios = 13, 40
        azar = Random(q)
        A, B = [((.17, .28, .5), (.62, .2, .16)), ((.45, .16, .14), (.8, .62, .3)), ((.2, .38, .26), (.76, .5, .26)), ((.72, .68, .6), (.2, .26, .46))][q]
        for i in range(1, aros+1):
            for j in range(radios):
                tt, rr = 2*pi*(j+azar.uniform(-.4, .4))/radios, (i+(azar.uniform(-.4, .4) if i < aros else 0))/aros
                pts.append(en_esfera(.84*rr*cos(tt), .98*rr*sin(tt), .02)[0])
        def pinta(x, y):
            if hypot(x, y-.42) < .17:
                return (.78, .56, .4)
            if hypot(x, y-.42) < .27:
                return (.93, .78, .42)
            if y < .3 and abs(x) < .26+.42*(.3-y):
                return A if x+.3*y > 0 else B
            return (.86, .72, .46) if y > -.1 else (.5, .4, .26)
        for i in range(aros):
            for j in range(radios):
                k = (j+1) % radios
                t = 2*pi*(j+.5)/radios
                rr = (i+.5)/aros
                caras.append((0, 1+j, 1+k) if i == 0 else (1+(i-1)*radios+j, 1+i*radios+j, 1+i*radios+k, 1+(i-1)*radios+k))
                luz = azar.uniform(.84, 1.1)
                tono.append(tuple(min(1, e*luz) for e in pinta(-rr*cos(t), rr*sin(t))))
        p.malla('liso', pts, caras, color=tono, suave=60)
        hacia(p, 0, 0, IMPOSTA)
    # Anillo, tambor con ventanas y media naranja.
    lados = 20 if p.sencilla else 48
    def anillo(perfil, c, m=U_, suave=30):
        p.torno(m, (0, 0, 0), perfil, lados, tapas=False, color=c, suave=suave)
        hacia(p, 0, 0, (perfil[0][1]+perfil[-1][1])/2)
    anillo([(a+.02, zc-.02), (a-.06, zc), (a-.06, zc+.14), (a-.1, zc+.18), (a-.1, zc+.3), (a, zc+.34), (a, zc+.62), (a-.14, zc+.7), (a-.34, zc+.78), (a-.38, zc+.94), (a-.38, zc+.98), (a, zc+1.0)], BLANCO)
    anillo([(a-.09, zc+.3), (a-.13, zc+.33), (a-.09, zc+.36)], ORO, 'liso')
    anillo([(a-.38, zc+.86), (a-.41, zc+.9), (a-.38, zc+.94)], ORO, 'liso')
    anillo([(a, zc+.98), (a, 20.1)], CREMA)
    anillo([(a, 20.0), (a-.06, 20.02), (a-.06, 20.2), (a, 20.24), (a, 20.42), (a-.12, 20.48), (a-.3, 20.58), (a-.32, 20.72), (a-.05, 20.78)], BLANCO)
    anillo([(a-.3, 20.62), (a-.34, 20.66), (a-.3, 20.7)], ORO, 'liso')
    # Baranda del anillo.
    k = 16 if p.sencilla else 64
    anillo([(a-.3, zc+1.72), (a-.36, zc+1.74), (a-.36, zc+1.8), (a-.24, zc+1.8), (a-.24, zc+1.74), (a-.3, zc+1.72)], ORO, 'liso')
    for i in range(k):
        g = 2*pi*i/k
        rail(p, I, ((a-.3)*cos(g), (a-.3)*sin(g), zc+1.), ((a-.3)*cos(g), (a-.3)*sin(g), zc+1.74), .024, '#3a2f22')
    for i in range(8):
        g = 45*i
        t = pi*i/4
        with en(p, (a-.02)*sin(t), (a-.02)*cos(t), 0, giro=180+g):
            ventana(p, 0, 17.0, 1.5, 2.5, True, .06, .05, 2, 4, c='#4a3322', cm=BLANCO, ancho=.18, sale=.1, vidrio='#ffeec6')
        t += pi/8
        with en(p, (a-.0)*sin(t), (a-.0)*cos(t), 0, giro=180+g+22.5):
            for s in S:
                box(p, U_, s*.42, .06, 17.9, .34, .14, 3.7, BLANCO, .01)
                corintio_plano(p, s*.42, 19.55, .34, .12, .46, ORO, 'liso', fino=False)
    zb, alto = 20.75, 4.55
    curva = [(a*cos(t), zb+alto*sin(t)) for t in (pi/2*.9*i/12 for i in range(13))]
    anillo(curva, '#cfd6cf', U_, 60)
    rl = curva[-1][0]
    anillo([(rl+.05, curva[-1][1]-.1), (rl-.02, curva[-1][1]-.12), (rl-.1, curva[-1][1]), (rl-.1, curva[-1][1]+1.6)], BLANCO)
    p.torno('luz', (0, 0, curva[-1][1]+1.5), [(rl, 0), (.001, .02)], 20, color='#fff1cf')
    hacia(p, 0, 0, 10)
    k = 8 if p.sencilla else 16
    for i in range(k):
        g = 2*pi*(i+.5)/k
        pp = [(r*cos(g), r*sin(g), z) for r, z in curva]
        nn = [(-cos(g)*cos(t), -sin(g)*cos(t), -sin(t)) for t in (pi/2*.9*j/12 for j in range(13))]
        cinta(p, pp, nn, [(-.13, -.02), (-.13, .05), (-.07, .09), (.07, .09), (.13, .05), (.13, -.02)], BLANCO, U_)
        if p.sencilla:
            continue
        cinta(p, pp, nn, [(-.03, .06), (-.03, .11), (.03, .11), (.03, .06)], ORO)
        g += pi/k
        for j, (h, r) in enumerate(((.12, .2), (.3, .22), (.48, .19), (.64, .15), (.78, .1))):
            t = pi/2*.9*h
            roseta(p, a*cos(t)*cos(g)*.997, a*cos(t)*sin(g)*.997, zb+alto*sin(t)-.01, r, (-cos(g)*cos(t), -sin(g)*cos(t), -sin(t)), ORO, 6 if j % 2 else 8)
    # Brazos: cañón de lado a lado, testero con ventana y muros que dan a las naves.
    b, x0 = 4.7, NAVE[0]
    n, k = (8, 1) if p.sencilla else (26, 4)
    for s in S:
        xs = [x0+(MURO-x0)*i/k for i in range(k+1)]
        P = lambda x, t: (s*x, b*cos(t), IMPOSTA+b*sin(t))
        p.malla(U_, [P(x, pi*i/n) for x in xs for i in range(n+1)], [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(k) for i in range(n)], color=CREMA, suave=40)
        hacia(p, s*8, 0, IMPOSTA)
        for x in (x0+.5, 8.6, MURO-.4):
            t = [pi*i/n for i in range(n+1)]
            cinta(p, [P(x, g) for g in t], [(0, -cos(g), -sin(g)) for g in t], [(u*.8, v*.8) for u, v in BANDA] if not p.sencilla else [(-.4, 0), (-.4, .12), (.4, .12), (.4, 0)], BLANCO, U_)
            if not p.sencilla:
                for i in range(11):
                    g = pi*(i+.5)/11
                    roseta(p, s*x, (b-.08)*cos(g), IMPOSTA+(b-.08)*sin(g), .15, (0, -cos(g), -sin(g)), ORO)
        with en(p, s*MURO, 0, 0, giro=270 if s > 0 else 90):
            tapia(p, U_, -4.75, 4.75, 0, 14.6, .4, [(0, 10.6, 2.4, 2.8, True)], HUESO_N, 0, 18)
            ventana(p, 0, 10.6, 2.4, 2.8, True, 0, .3, 4, 4, c='#4a3322', cm=ORO, ancho=.16, sale=.07, vidrio='#ffe3ab')
            marco(p, 0, 0, 2.3, 4.2, False, BLANCO, U_, 0, .3, .1, .02)
            for d in S:
                porton(p, d*.575, 0, 1.14, 4.18, .08, PINO, filas=10, cols=4, bandas=5)
            corrida(p, [(-1.55, 0), (-1.55, .08), (1.55, .08), (1.55, 0)], gola(4.55, .4, .28), BLANCO, U_)
            cuadro(p, 0, 5.7, 2.6, 3.0, .02, 1+s, .2)
            corrida(p, [(-4.7, 0), (4.7, 0)], [(-.02, 9.1), (.05, 9.1), (.1, 9.3), (.28, 9.44), (.34, 9.66), (-.02, 9.8)], BLANCO, U_)
            corrida(p, [(-4.7, 0), (4.7, 0)], [(-.02, 8.0), (.05, 8.0), (.07, 8.08), (.05, 8.16), (-.02, 8.16)], ORO, 'liso')
        # Muro hacia la nave lateral, con arco, y testero oriental donde va el retablo.
        u0, u1 = sorted((s*NAVE[1], s*(MURO+.1)))
        c = s*CL
        with en(p, 0, 5.65, 0):
            tapia(p, U_, u0, u1, 0, 13.0, .95, [(c, 0, 4.2, 8.2, True)], CREMA, 0, 22)
            rosca(p, c, 0, 4.2, 8.2, 0, .3, .1, BLANCO, True, 22)
        with en(p, 0, 4.7, 0, giro=180):
            tapia(p, U_, -u1, -u0, 0, 9.85, .12, [(-c, 0, 4.2, 8.2, True)], CREMA, .0, 22)
            rosca(p, -c, 0, 4.2, 8.2, 0, .3, .1, BLANCO, True, 22)
            corrida(p, [(-u1, 0), (-u0, 0)], [(-.02, 9.1), (.05, 9.1), (.1, 9.3), (.28, 9.44), (.34, 9.66), (-.02, 9.8)], BLANCO, U_)
        with en(p, 0, -4.7, 0):
            tapia(p, U_, u0, u1, 0, 9.85, .3, (), CREMA, 0)
            lienzo(p, U_, c, 0, 4.9, 8.7, True, .012, PANO, 20)
            rosca(p, c, 0, 4.9, 8.7, 0, .3, .12, BLANCO, True, 24)
            corrida(p, [(u0, 0), (u1, 0)], [(-.02, 9.1), (.05, 9.1), (.1, 9.3), (.28, 9.44), (.34, 9.66), (-.02, 9.8)], BLANCO, U_)


# ------------------------------------------------------------------ presbiterio
def coro(p):
    """Tramo del coro: muro detrás de las columnas a cada lado, con su sillería tallada."""
    for s in S:
        with en(p, s*5.77, 0, 0, giro=270 if s > 0 else 90):
            tapia(p, U_, -3.1, 3.1, 0, 12.9, .3, (), CREMA, 0)
            cuadro(p, 0, 6.0, 2.6, 3.2, .02, 5-s, .2)
            corrida(p, [(-2.55, 0), (2.55, 0)], [(-.02, 5.2), (.06, 5.2), (.1, 5.3), (.2, 5.36), (.2, 5.46), (-.02, 5.5)], BLANCO, U_)
            sillas = 6
            w = .8
            c, d = '#dc9a5c', '#b87442'
            box(p, M, 0, .5, .68, sillas*w+.3, 1.0, .16, d, .02)
            box(p, M, 0, .1, 2.35, sillas*w+.1, .14, 3.2, c, 0)
            box(p, M, 0, .42, 4.02, sillas*w+.24, .84, .14, d, .02)
            corrida(p, [(-sillas*w/2-.1, .1), (-sillas*w/2-.1, .84), (sillas*w/2+.1, .84), (sillas*w/2+.1, .1)], gola(4.06, .3, .16), c, M)
            for i in range(sillas+1):
                x = (i-sillas/2)*w
                box(p, M, x, .4, 1.35, .08, .6, 1.2, c, .02)
                box(p, M, x, .5, 1.7, .11, .56, .07, d, .025)
                box(p, M, x, .2, 3.0, .1, .12, 1.9, c, .015)
                if not p.sencilla:
                    p.torno(M, (x, .32, 1.96), [(.05, 0), (.05, .08), (.03, .14), (.045, .6), (.03, 1.3), (.05, 1.4), (.06, 1.9)], 8, color=d)
                    p.torno('liso', (x, .8, 4.34), [(.05, 0), (.07, .07), (.03, .14), (.05, .2), (.001, .36)], 8, color=ORO)
            for i in range(sillas):
                x = (i-(sillas-1)/2)*w
                box(p, M, x, .42, 1.2, w-.1, .56, .07, c, .015)
                box(p, M, x, .19, 1.62, w-.12, .05, .7, d, .01)
                if p.sencilla:
                    continue
                marco(p, x, 2.05, w-.22, 1.7, True, c, M, .18, .05, .04, n=10)
                box(p, 'liso', x, .185, 2.2, .34, .02, .1, ORO, 0)
                p.torno(M, (x, .19, 2.75), [(.13, 0), (.11, .05), (.001, .07)], 12, cabeceo=90, color=PINO)
                p.torno(M, (x, .2, 2.98), [(.001, -.1), (.065, -.04), (.07, .04), (.001, .11)], 10, color=PINO)
                voluta(p, x, .19, 3.45, (1, 0), .1, PINO, M, .3, n=9)


def mayor(p):
    """Altar mayor: arco del fondo, retablo blanco y oro con la patrona, mesa, sede, ambón y gradas. Origen en el centro del arco, piso de la nave."""
    zp = .48
    with en(p):
        tapia(p, U_, -6.1, 6.1, 0, 14.7, .6, [(0, zp, 6.6, 11.6, True)], CREMA, 0, 26)
        rosca(p, 0, zp, 6.6, 11.6, 0, .5, .16, BLANCO, True, 30)
        for s in S:
            box(p, U_, s*5.95, .3, 6.5, .36, .72, 13., CREMA, 0)
        # Nicho del fondo.
        n, a = (8 if p.sencilla else 24), 3.3
        borde = contorno(0, zp, 6.6, 11.6, True, 0, n)
        q = [(u, f, v) for f in (-.5, -4.0) for u, v in borde]
        k = len(borde)
        p.malla(U_, q, [(i, i+1, k+i+1, k+i) for i in range(k-1)], color=HUESO_N, suave=40)
        hacia(p, 0, -2, 5)
        lienzo(p, U_, 0, zp, 6.6, 11.6, True, -4.0, '#b98d4c', n)
        if not p.sencilla:
            # Resplandor de rayos dorados detrás de la patrona.
            for i in range(44):
                g = 2*pi*i/44
                l = 2.7 if i % 2 else 2.05
                if sin(g) < -.55:
                    continue
                o = (0, -3.9, 7.4)
                w = .045
                pts = [(o[0]+cos(g)*.9-sin(g)*w, o[1], o[2]+sin(g)*.9+cos(g)*w), (o[0]+cos(g)*.9+sin(g)*w, o[1], o[2]+sin(g)*.9-cos(g)*w), (o[0]+cos(g)*l, o[1]+.1, o[2]+sin(g)*l), (o[0]+cos(g)*.95, o[1]+.1, o[2]+sin(g)*.95)]
                p.malla('liso', pts, [(0, 2, 3), (1, 2, 3), (0, 1, 2), (0, 1, 3)], color='#e2b856', suave=10)
    b, c, o = '#efe8d6', '#d9cba8', ORO
    f0 = -2.9
    # Cuerpo del retablo.
    box(p, K, 0, f0, zp+.9, 5.9, 1.5, 1.8, c, .02)
    corrida(p, [(-2.95, f0-.7), (-2.95, f0+.75), (2.95, f0+.75), (2.95, f0-.7)], gola(zp+1.7, .26, .16), b, K)
    for s in S:
        for x in (1.35, 2.45):
            y = columna(p, s*x, f0+.35, zp+1.96, .2, 3.5, b, K, 18, .22)
            corintio(p, s*x, f0+.35, y, .175, .5, o, 'liso', fino=False)
            box(p, 'liso', s*x, f0+.77, zp+.95, .5, .03, 1.1, o, .01)
        # Santos entre las columnas.
        with en(p, s*1.9, f0+.1, zp+1.98, escala=.86):
            figura_apostol(p, s, '#c9b486')
        box(p, K, s*1.9, f0-.3, zp+4.0, 1.7, .5, 4.1, c, .01)
        florero(p, s*2.6, f0+1.3, zp, 1.5, '#f6efe6', 5+s)
    box(p, K, 0, f0-.42, zp+4.0, 2.5, .3, 4.1, '#7f97a6', .01)
    pl = [(-2.8, f0-.5), (-2.8, f0+.62), (-1.05, f0+.62), (-1.05, f0+.2), (1.05, f0+.2), (1.05, f0+.62), (2.8, f0+.62), (2.8, f0-.5)]
    box(p, K, 0, f0-.2, zp+6.3, 5.5, .8, .6, c, .01)
    corrida(p, pl, [(-.3, zp+5.98), (.02, zp+5.98), (.02, zp+6.14), (.06, zp+6.17), (.06, zp+6.24), (0, zp+6.28), (0, zp+6.55), (-.3, zp+6.55)], b, K)
    corrida(p, pl, gola(zp+6.5, .36, .32, -.3), b, K)
    corrida(p, pl, [(.2, zp+6.8), (.33, zp+6.8), (.34, zp+6.84), (.33, zp+6.88), (.2, zp+6.88)], o, 'liso')
    # La patrona, pintada, en su peana dorada.
    p.torno('liso', (0, f0+.1, zp+1.96), [(.7, 0), (.72, .08), (.5, .2), (.46, .5), (.6, .62), (.6, .7)], 20, color=o)
    with en(p, 0, f0+.1, zp+2.64, escala=1.5):
        tallas.talla(p, 'patrona_color', _patrona_color(), ['#f4efe6', '#2f5fa8', '#d6a07a', '#e2b856'], 'liso', grano=.015, caras=4200, lejos=300, suave=2)
    # Remate: frontón curvo, gloria y ángeles.
    n = 7 if p.sencilla else 22
    arco = [(-1.5+3.0*i/n, zp+6.86+.75*sin(pi*i/n)) for i in range(n+1)]
    sweep(p, [[(x, f0+d, z+h) for d, h in ((-.5, 0), (.5, 0), (.62, .1), (.66, .24), (-.5, .27))] for x, z in arco], b, (), K, 40)
    p.placa(K, (0, f0-.4, 0), arco+[(1.5, zp+6.84), (-1.5, zp+6.84)], .7, bisel=0, color=c)
    p.torno('liso', (0, f0+.32, zp+7.2), [(.3, 0), (.32, .05), (.22, .08), (.001, .12)], 20, cabeceo=90, color=o)
    for s in S:
        tallas.angel(p, s*2.1, f0+.2, zp+6.86, -s, .8)
        p.torno(K, (s*2.62, f0+.3, zp+6.86), [(.14, 0), (.08, .08), (.2, .28), (.18, .42), (.06, .52), (.12, .62), (.001, .9)], 12, color=o)
    # Gradas del retablo y sagrario.
    for i in range(3):
        box(p, K, 0, f0+1.05+.34*(2-i), zp+.09+.18*i, 4.4-.4*i, .9, .18, '#d6cbb2', .015)
    box(p, 'liso', 0, f0+.85, zp+1.4, .8, .5, .8, o, .03)
    p.torno('liso', (0, f0+.85, zp+1.8), [(.36, 0), (.38, .06), (.3, .2), (.12, .32), (.05, .4), (.08, .46), (.001, .6)], 16, color=o)
    for s in S:
        for i in range(3):
            cirio(p, s*(.62+.28*i), f0+.95, zp+1.02, .5, .5)
    # Mesa de celebrar, sede y ambón.
    g = 3.4
    box(p, K, 0, g, zp+.06, 4.4, 2.6, .12, '#cfc3a6', .02)
    box(p, K, 0, g, zp+.56, 2.3, .8, .9, '#e9e2d0', .03)
    for s in S:
        box(p, K, s*.9, g, zp+.56, .34, .9, .92, c, .03)
    p.torno('liso', (0, g+.41, zp+.6), [(.24, 0), (.24, .03), (.17, .05), (.001, .06)], 20, cabeceo=90, color=o)
    box(p, K, 0, g, zp+1.08, 2.9, 1.1, .12, '#f1ebdc', .02)
    box(p, 'tela', 0, g, zp+1.15, 2.5, 1.14, .02, '#fbf7ec', .006)
    for s in S:
        cirio(p, s*1.75, g, zp+.12, .8, .95)
        cirio(p, s*1.02, g, zp+1.16, .35, .25)
    florero(p, 0, g+.9, zp+.12, 1.1, '#e6b7b0', 9)
    with en(p, 3.55, g+1.1, zp, giro=-14):
        box(p, K, 0, 0, .55, .5, .5, 1.1, '#e9e2d0', .04)
        box(p, K, 0, 0, .06, .72, .72, .12, c, .02)
        box(p, M, 0, .05, 1.2, .74, .56, .07, CAOBA, .01, cabeceo=-24)
        box(p, 'liso', 0, .06, 1.26, .44, .34, .03, '#f7f2e4', .006, cabeceo=-24)
        rail(p, I, (.22, .1, 1.24), (.12, .3, 1.62), .016, '#2a2622')
    with en(p, -3.7, g-.9, zp, giro=58):
        box(p, M, 0, 0, .5, .86, .78, .14, CAOBA, .02)
        box(p, 'tela', 0, .02, .62, .72, .66, .12, '#8e2a24', .04)
        for s in S:
            box(p, M, s*.42, .0, .55, .09, .74, 1.0, CAOBA, .02)
        box(p, M, 0, -.36, 1.3, .92, .1, 1.7, CAOBA, .02)
        box(p, 'tela', 0, -.3, 1.32, .66, .05, 1.1, '#8e2a24', .03)
        p.torno(M, (0, -.36, 2.12), [(.3, -.05), (.3, .05)], 16, cabeceo=90, color=CAOBA)
        roseta(p, 0, -.29, 2.12, .16, (0, 1, 0))


def banca(p, w=3.3, c='#eab274', d='#cc8a50', cojin='#9a3a30', perilla=1.):
    """Banca de madera con reclinatorio. Mira hacia el altar, que queda en f negativo."""
    for s in S:
        x = s*(w/2-.03)
        box(p, M, x, 0, .24, .06, .46, .48, d, .01)
        box(p, M, x, .2, .62, .06, .09, .62, d, .012, cabeceo=8)
        box(p, M, x, .03, .66, .07, .5, .05, c, .012)
        if not p.sencilla:
            box(p, M, x, -.19, .57, .06, .07, .18, d, .012)
            p.torno('liso', (x, .25, .97), [(a*perilla, b*perilla) for a, b in ((.03, 0), (.045, .03), (.03, .08), (.001, .1))], 8, color=ORO)
    box(p, M, 0, -.02, .46, w-.08, .42, .04, c, .012)
    box(p, M, 0, .215, .72, w-.08, .03, .36, c, .01, cabeceo=8)
    box(p, M, 0, .25, .93, w, .1, .045, d, .014)
    box(p, M, 0, .42, .2, w-.3, .16, .05, d, .012)
    if not p.sencilla:
        box(p, 'tela', 0, .42, .245, w-.34, .15, .04, cojin, .014)
        for s in S:
            box(p, M, s*(w/2-.3), .34, .12, .05, .2, .05, d, .008)
        for i in range(3):
            marco(p, (i-1)*1.05, .6, .84, .22, False, d, M, .232, .04, .012, .01)


def _patrona_color():
    from tallas import banda, cabeza, mano, melena, tramo, tunica
    vestido = lambda b: tunica(b, [(0, 0, 1.5, .11, .09), (0, 0, 1.38, .2, .13), (0, .01, 1.12, .16, .13), (0, .02, .75, .22, .2), (.02, .03, .3, .27, .25), (.02, .03, .03, .32, .3)], 10, .028)

    def manto(b):
        for q in (-1, 1):
            tramo(b, (q*.17, 0, 1.36), (q*.25, .08, 1.12), .074, .066)
            tramo(b, (q*.25, .08, 1.12), (q*.05, .23, 1.25), .058, .042)
            banda(b, [(q*.19, .06, 1.38), (q*.27, .1, 1.0), (q*.3, .1, .5), (q*.33, .06, .12)], .1, .034)
        tunica(b, [(0, -.08, 1.62, .13, .06), (0, -.11, 1.3, .24, .08), (0, -.16, .7, .3, .11), (0, -.22, .04, .4, .15)], 9, .03)
        melena(b, (.0, .02, 1.69), .112)

    def piel(b):
        cabeza(b, (.0, .04, 1.67), .1)
        tramo(b, (0, 0, 1.46), (0, .03, 1.58), .052, .048)
        for q in (-1, 1):
            mano(b, (q*.02, .245, 1.27), (-q*.1, .05, 1), (0, 1, 0), 1.)

    def corona_(b):
        for i in range(12):
            a, c = 2*pi*i/12, 2*pi*(i+1)/12
            tramo(b, (.1*cos(a), .03+.1*sin(a), 1.8), (.1*cos(c), .03+.1*sin(c), 1.8), .02, .02, 6)
            if i % 2 == 0:
                tramo(b, (.1*cos(a), .03+.1*sin(a), 1.8), (.13*cos(a), .03+.13*sin(a), 1.92), .02, .008, 6)
    return [vestido, manto, piel, corona_]


def figura_apostol(p, s=1, c='#c9b486'):
    """Santo de bulto redondo sobre una peana baja."""
    from catedral import _apostol
    p.torno('liso', (0, 0, 0), [(.42, 0), (.44, .05), (.36, .12), (.36, .24), (.4, .3)], 14, color=ORO)
    with en(p, 0, 0, .29, escala=1.1):
        tallas.talla(p, f'apostol{s}True', [lambda b: _apostol(b, s, True)], c, 'liso', grano=.016, caras=3400, lejos=240, suave=2)


def figura_virgen(p, c='#2f5fa8'):
    p.torno('liso', (0, 0, 0), [(.42, 0), (.44, .05), (.36, .12), (.36, .24), (.4, .3)], 14, color=ORO)
    with en(p, 0, 0, .29, escala=1.12):
        tallas.talla(p, 'patrona_color', _patrona_color(), ['#f4efe6', c, '#d6a07a', '#e2b856'], 'liso', grano=.015, caras=4200, lejos=300, suave=2)


santo_de = lambda s: (lambda p, c: figura_apostol(p, s, c))

NAVES = dict(central=central, lateral=lateral(True), ciega=lateral(False, 0), ciega_b=lateral(False, 3), capilla=capilla, entrada=entrada, fajon=fajon(R0), fajon_lat=fajon(R1, CL), apoyo=apoyo,
             pilastra=pilastra_muro, crucero=crucero, coro=coro, mayor=mayor, banca=banca, retablo_a=retablo(0, '#a5553a', figura_virgen, '#2f5fa8'), retablo_b=retablo(4, '#5b7a66', santo_de(1), '#8a5a3a'),
             retablo_c=retablo(1, '#ece2ca', santo_de(-1), '#7a6a52'))
