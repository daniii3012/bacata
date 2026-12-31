"""Interior del Santuario del Carmen: pilares y nervios a franjas, bóvedas con estrellas, capillas, coro, crucero, presbiterio y altares.

El eje de la iglesia es x = 0 y el piso z = 0. Cada pieza dice dónde queda su origen.
"""
from cantera import corrida
from gotico import *
from gotico import _afuera
from naves import roseta
from mathutils import Vector
import tallas

GRANATE, CREMA, TURQ, HONDO = '#8d3431', '#f3e4b9', '#93b7b1', '#7c9e9a'
CELESTE, BASA, NOGAL, NOGAL_O = '#b4cdd3', '#4a3e39', '#7d5238', '#5d3a28'
BLANCO, ROSADO = '#f3ece0', '#d9ab9c'
RAYAS = (GRANATE, CREMA)
# Medio ancho de la nave, eje y muro de las laterales, medio tramo, arranques y alzadas.
A, EJE, LADO, B = 4.6, 4.9, 11.2, 3.5
Z1, Z2 = 5.9, 10.6
EJES = (-8.6, -15.6, -22.6, -29.6, -39.4)
CRUCE = -34.5
D = ((1, 0), (cos(pi/4), sin(pi/4)), (0, 1))


# ------------------------------------------------------------------ arcos, nervios y bóvedas
def alto(u, r, H):
    """Altura de un arco apuntado de medio ancho `r` y alzada `H`, a la fracción `u` del centro."""
    q = max(0, ((H/r)**2-1)/2)
    return sqrt(max(0, (r*(1+q))**2-(r*(u+q))**2))*H/(r*sqrt(1+2*q))


def ojiva(p, a, b, z, H, cada=.42, mitad=False):
    """Puntos y normales de un arco apuntado entre dos apoyos (x, f). Las normales miran hacia adentro."""
    dx, df = b[0]-a[0], b[1]-a[1]
    r = hypot(dx, df)/2*(2 if mitad else 1)
    ux, uf = dx/hypot(dx, df), df/hypot(dx, df)
    q = max(0, ((H/r)**2-1)/2)
    c, R = r*q, r*(1+q)
    e = H/(r*sqrt(1+2*q))
    g = acos(min(1, c/R))
    k = max(4, round(R*g/cada))
    if p.sencilla:
        k = max(4, k//4)
    izq = [(r+c-R*cos(g*i/k), z+R*sin(g*i/k)*e, cos(g*i/k), -sin(g*i/k)) for i in range(k+1)]
    todo = izq if mitad else izq+[(2*r-u, v, -m, n) for u, v, m, n in izq[-2::-1]]
    return [(a[0]+ux*u, a[1]+uf*u, v) for u, v, _, _ in todo], [(ux*m, uf*m, n) for _, _, m, n in todo]


NERVIO = [(-.13, -.14), (-.13, .05), (-.06, .15), (.06, .15), (.13, .05), (.13, -.14)]
FAJA = [(-.32, -.2), (-.32, .04), (-.2, .09), (-.13, .22), (.13, .22), (.2, .09), (.32, .04), (.32, -.2)]
MEDIO = [(-.02, -.14), (-.02, .1), (.08, .14), (.2, .06), (.2, -.14)]


def nervio(p, curva, perfil=NERVIO, tonos=RAYAS, m=E_, espejo=True):
    """Moldura de piezas alternadas tendida sobre la curva. `perfil` son pares (a lo ancho, hacia adentro)."""
    q, n = [Vector(a) for a in curva[0]], [Vector(a).normalized() for a in curva[1]]
    k, w = len(q), len(perfil)
    pts, caras, tinta = [], [], []
    for i in range(k):
        l = (q[min(k-1, i+1)]-q[max(0, i-1)]).cross(n[i]).normalized()
        for u, v in perfil:
            o = q[i]+l*u+n[i]*v
            pts.append(tuple(o))
    for i in range(k-1):
        j = min(i, k-2-i) if espejo else i
        for a in range(w):
            b = (a+1) % w
            caras.append((i*w+a, i*w+b, (i+1)*w+b, (i+1)*w+a))
            tinta.append(hexa(tonos[j % len(tonos)]))
    caras += [tuple(range(w)), tuple(range((k-1)*w, k*w))]
    tinta += [hexa(tonos[0])]*2
    p.malla(m, pts, caras, color=tinta, suave=30)


def estrellas(p, lista, r, hacia_, c=ORO):
    """Estrellas doradas sobre una superficie: cada una es (centro, tangente a, tangente b)."""
    if p.sencilla or not lista:
        return
    pts, caras = [], []
    for o, a, b in lista:
        a = a.normalized()
        n = a.cross(b).normalized()
        if n.dot(Vector(hacia_)-o) < 0:
            n = -n
        b = n.cross(a)
        k = len(pts)
        for i in range(10):
            g, d = pi*i/5, r*(1 if i % 2 == 0 else .42)
            q = o+a*(d*sin(g))+b*(d*cos(g))+n*.02
            pts.append(tuple(q))
        q = o+n*.045
        pts.append(tuple(q))
        caras += [(k+i, k+(i+1) % 10, k+10) for i in range(10)]
    p.malla(L_, pts, caras, color=c, suave=60)
    hacia(p, *hacia_)


def pano(p, S_, n, m, ojo, c, est=(4, 2), r=.15, salta=lambda s, t: False):
    """Superficie S_(s, t) con s y t de 0 a 1, sembrada de estrellas."""
    if p.sencilla:
        n, m = max(4, n//3), max(1, m//3)
    pts = [S_(i/n, j/m) for j in range(m+1) for i in range(n+1)]
    p.malla(E_, pts, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)], color=c, suave=50)
    hacia(p, *ojo)
    if p.sencilla:
        return
    lista = []
    for j in range(est[1]):
        k = est[0]-(j % 2)
        for i in range(k):
            s, t = (i+.5+.5*(j % 2))/est[0], (j+.55)/(est[1]+.4)
            if salta(s, t):
                continue
            o, a, b = Vector(S_(s, t)), Vector(S_(s+.01, t)), Vector(S_(s, t+.01))
            lista.append((o, a-o, b-o))
    estrellas(p, lista, r, ojo)


def boveda(p, cx, cf, a, b, z, Ha, Hb, Hd, c=TURQ, nervios=True, clave=True, est=(9, 4), r=.13):
    """Crucería de cuatro paños. `Ha` es la alzada de los arcos que cruzan en x y `Hb` la de los que corren en f."""
    d = hypot(a, b)
    ojo = (cx, cf, z)

    def lado(s, eje):
        def S_(u, t):
            w = 2*u-1
            k = abs(w)
            z0 = alto(k, a if eje else b, Ha if eje else Hb)
            z1 = alto(k, d, Hd)
            v = 1-(1-k)*t
            h = z+z0+(z1-z0)*t+.22*sin(pi*t)*(1-k)
            return (cx+a*w, cf+s*b*v, h) if eje else (cx+s*a*v, cf+b*w, h)
        return S_
    cerca = lambda s, t: abs(2*s-1) > .8 or abs(2*s-1)/(max(.01, 1-(1-abs(2*s-1))*t)) > .8
    for s in S:
        for eje in (1, 0):
            pano(p, lado(s, eje), 18, 6, ojo, c, est, r, cerca)
    if nervios:
        for s in S:
            nervio(p, ojiva(p, (cx-a, cf-s*b), (cx+a, cf+s*b), z, Hd))
    if clave:
        roseta(p, cx, cf, z+Hd-.2, .42, (0, 0, -1), ORO, 10)
        if not p.sencilla:
            p.torno(K, (cx, cf, z+Hd-.22), [(.5, 0), (.5, .16)], 14, color=CREMA)


# ------------------------------------------------------------------ apoyos
def contorno_(centros, nucleo, n):
    """Borde de un haz de columnas: el radio más lejano en cada dirección."""
    q = []
    for i in range(n):
        t = 2*pi*i/n
        d = nucleo
        for l, g, r in centros:
            s = l*sin(t-g)
            if abs(s) < r and cos(t-g) > 0:
                d = max(d, l*cos(t-g)+sqrt(r*r-s*s))
        q.append((d*sin(t), d*cos(t)))
    return q


def haz(p, x, f, planta, filas, m=E_, k=1.):
    """Fuste de sección constante por anillos de color (z0, z1, tono)."""
    n = len(planta)
    pts, caras, tinta = [], [], []
    for a, b, c in filas:
        o = len(pts)
        pts += [(x+u*k, f+v*k, z) for z in (a, b) for u, v in planta]
        caras += [(o+i, o+(i+1) % n, o+n+(i+1) % n, o+n+i) for i in range(n)]
        tinta += [hexa(c)]*n
    p.malla(m, pts, caras, color=tinta, suave=38)
    me = p.partes[-1][0]
    o = p.marco @ Vector((x, -f, 0))
    for q in me.polygons:
        if (q.center-o).to_2d().dot(q.normal.to_2d()) < 0:
            q.flip()


def anillos(z0, z1, claro=.62, rojo=.34, primero=0.):
    """Pie granate y luego franjas crema y granate."""
    filas = [(z0, z0+primero, GRANATE)] if primero else []
    z, i = z0+primero, 0
    while z < z1-.02:
        h = min(z1, z+(claro if i % 2 == 0 else rojo))
        filas.append((z, h, CREMA if i % 2 == 0 else GRANATE))
        z, i = h, i+1
    return filas


def corona(p, x, f, z, r, h, n=14, c='#ecd7a0', cuadro=None):
    """Capitel ancho de dos coronas de hojas con su ábaco de ocho lados."""
    p.torno(K, (x, f, z), [(r*.98, 0), (r*1.1, .05*h), (r*1.1, .1*h), (r*.96, .14*h), (r*1.02, .6*h), (r*1.28, .84*h)], 20, color=c)
    p.torno(K, (x, f, z), [(r*1.3, .84*h), (r*1.42, .88*h), (r*1.42, .96*h), (r*1.3, h)], 8, giro=22.5, color=CREMA)
    if p.sencilla:
        return
    for k, (z_, l) in enumerate(((.14, .62), (.34, .66))):
        for i in range(n):
            g = 2*pi*(i+.5*k)/n
            hoja(p, x+r*cos(g), f+r*sin(g), z+z_*h, (cos(g), sin(g)), r*2.2*pi/n*.86, h*l, r*.34, ORO if k else c, K, False)


def basa(p, x, f, r):
    p.torno(K, (x, f, 0), [(r*1.42, 0), (r*1.42, .5), (r*1.34, .54)], 8, giro=22.5, color=BASA)
    p.torno(K, (x, f, .52), [(r*1.3, 0), (r*1.36, .06), (r*1.3, .13), (r*1.14, .17), (r*1.12, .24), (r*1.22, .3), (r*1.2, .37), (r*1.04, .42)], 24, color='#b98c5c')


def pilar_(r, subidas):
    """Pilar compuesto con columnillas que siguen hasta la bóveda por los lados `subidas` (grados desde +f, hacia +x)."""
    def hacer(p):
        k = r/.62
        n = 72 if not p.sencilla else 18
        c = [(.44, pi/2*i, .24) for i in range(4)]+[(.5, pi/4+pi/2*i, .13) for i in range(4)]
        basa(p, 0, 0, r)
        haz(p, 0, 0, contorno_(c, .46, n), anillos(.9, 5.05, primero=1.15), E_, k)
        corona(p, 0, 0, 5.05, r, .85)
        if len(subidas) > 1:
            box(p, E_, 0, 0, 9.0, .78, .78, 6.2, HONDO, 0)
        for g in subidas:
            with en(p, giro=-g):
                t = contorno_([(.0, 0, .17), (.16, pi/2, .1), (.16, -pi/2, .1)], .05, 30 if not p.sencilla else 10)
                f = r*.62
                haz(p, 0, f, t, anillos(Z1, 9.85), E_)
                p.torno(K, (0, f, Z1-.02), [(.3, 0), (.3, .08), (.22, .16)], 12, color=CREMA)
                corona(p, 0, f, 9.82, .22, .78, 8)
    return hacer


def lateral_arco(p):
    """Arco que cruza la nave lateral y su media pilastra contra el muro de la derecha. Origen en el eje del pilar, x = 0 en el centro de la iglesia."""
    nervio(p, ojiva(p, (EJE+.3, 0), (LADO-.1, 0), Z1, 4.3), FAJA)
    c = [(.3, pi/2*i, .22) for i in range(4)]+[(.34, pi/4+pi/2*i, .12) for i in range(4)]
    x = LADO-.05
    haz(p, x, 0, contorno_(c, .3, 48 if not p.sencilla else 14), anillos(.9, 5.15, primero=1.15), E_)
    basa(p, x, 0, .5)
    corona(p, x, 0, 5.13, .5, .77, 12)


def fajon(p):
    """Arco mayor entre dos pilares, de lado a lado de la nave."""
    nervio(p, ojiva(p, (-A+.06, 0), (A-.06, 0), Z2, 6.0), FAJA)


# ------------------------------------------------------------------ muros de adentro
def liso(p, x0, x1, filas, f=0., vanos=()):
    hiladas(p, x0, x1, [(a, b, c, 60) for a, b, c in filas], f, vanos, junta=0)


def arrimadero(p, x0, x1, vanos=(), f=0.):
    """Pie del muro: zócalo granate con su moldura, cortado en los vanos."""
    q = x0
    for w in list(sorted(vanos, key=lambda w: w.x))+[None]:
        b = w.x-w.r if w else x1
        if b-q > .05:
            box(p, E_, (q+b)/2, f+.02, .62, b-q, .06, 1.24, GRANATE, 0)
            box(p, K, (q+b)/2, f+.03, .11, b-q, .14, .22, BASA, 0)
            box(p, K, (q+b)/2, f+.04, 1.28, b-q, .14, .1, CREMA, 0 if p.sencilla else .02)
        q = w.x+w.r if w else x1


def derrame(p, w, hondo, c=CREMA, marco_=.22):
    """Canto del vano y marco plano alrededor."""
    arquivolta(p, w, [(0, -hondo), (0, .04), (marco_*.3, .07), (marco_, .07), (marco_, -.02)], c, K, 0, 8)


def medallon(p, x, z, r, c=CELESTE, f=0.):
    """Trébol de relieve en su aro."""
    if p.sencilla:
        return
    aro(p, x, z, r, [(-.05, 0), (-.05, .06), (.02, .08), (.05, 0)], c, E_, f, 18)
    for i in range(3):
        g = pi/2+2*pi*i/3
        aro(p, x+r*.42*cos(g), z+r*.42*sin(g), r*.36, [(-.03, 0), (-.03, .05), (.03, .05), (.03, 0)], CREMA, E_, f, 10)
    p.torno(L_, (x, f, z), [(r*.16, 0), (r*.1, .06), (.001, .07)], 8, cabeceo=90, color=ORO)


def rama(p, x, z, k, s=1, giro=0., c=CELESTE):
    """Voluta de yeso con hojas, en relieve sobre el muro."""
    if p.sencilla:
        return
    with en(p, x, 0, z, ladeo=giro):
        for largo, vueltas, q in ((1., 1.35, 1), (.62, 1.2, -1)):
            pts = []
            for i in range(17):
                t = i/16
                g = -pi/2+q*s*2*pi*vueltas*t
                r = k*largo*.42*(1-.82*t)
                pts.append((q*s*k*.16+s*k*.1*(1-t)+r*cos(g), .03, k*largo*.42+r*sin(g)-(0 if q > 0 else k*.25)))
            p.tubo(E_, pts, [.055*k*(1-.55*i/16) for i in range(17)], 5, color=c)
            p.torno(E_, (pts[-1][0], .02, pts[-1][2]), [(.075*k, 0), (.05*k, .04), (.001, .055)], 7, cabeceo=90, color=ORO)
        for i in range(3):
            g = .5+.55*i
            p.placa(E_, (s*k*(.38+.1*i), .0, k*(.05+.24*i)), [(0, 0), (s*k*.16, k*.03), (s*k*.24, k*.16), (s*k*.08, k*.12)], .035, bisel=0, color=c)


def nave(p):
    """Tramo de la nave mayor: arcada, muro alto con su óculo y bóveda. Origen en el centro del tramo."""
    for giro in (0, 180):
        with en(p, giro=giro):
            with cara(p, (A, -B), (A, B)) as L:
                arco, ojo = Vano(L/2, Z1, 5.86, .01, .42), Ojo(L/2, 14.75, .8)
                liso(p, 0, L, [(Z1, 10.3, HONDO), (10.3, 16.7, TURQ)], 0, [arco, ojo])
                dovelas(p, arco, [(0, -.66), (0, .06), (.1, .14), (.34, .14), (.4, .02), (.4, -.62), (.34, -.74), (.1, -.74)], RAYAS)
                arquivolta(p, arco, [(.4, 0), (.4, .07), (.54, .07), (.58, 0)], CELESTE, E_, 0, 9, False)
                for x0, x1 in ((.2, L-.2),):
                    corrida(p, [(x0, 0), (x1, 0)], [(-.02, 10.36), (.1, 10.38), (.16, 10.46), (.16, 10.54), (.05, 10.6), (-.02, 10.62)], CREMA, K)
                with en(p, .5, 0, 10.62):
                    cenefa(p, L-1, .02, .26, -.0, (ORO, GRANATE, '#4a5f9c'), CELESTE)
                for s in S:
                    medallon(p, L/2+s*2.55, 9.35, .42)
                    rama(p, L/2+s*1.72, 9.62, .62, s, 0)
                    rama(p, L/2+s*1.5, 11.15, 1.15, s, 0)
                    rama(p, L/2+s*.35, 11.05, .9, -s, 0)
                aro(p, ojo.x, ojo.z, ojo.r, [(-.02, -.8), (-.02, .06), (.24, .06), (.24, -.02)], n=24, m=E_, tonos=RAYAS)
                roseton(p, ojo.x, ojo.z, ojo.r, 0, .34, 6, True)
            nervio(p, ojiva(p, (A-.02, -B+.1), (A-.02, B-.1), Z2, 5.8), [(-.2, -.1), (-.2, .1), (0, .16), (.08, .1), (.08, -.1)])
    boveda(p, 0, 0, A, B, Z2, 6.0, 5.9, 6.4)


CAP_W, CAP_F, CAP_Z = 2.2, 1.65, 4.4   # capilla: medio ancho de la boca, medio ancho del fondo y arranque


def capilla(p):
    """Nave lateral derecha con su capilla. Origen en el centro del tramo, x = 0 en el eje de la iglesia."""
    fino = not p.sencilla
    boveda(p, (EJE+.3+LADO)/2, 0, (LADO-EJE-.3)/2, B, Z1, 4.3, 4.5, 4.75, est=(7, 3), r=.11)
    boca = Vano(B, 0, 2*CAP_W, CAP_Z, ((3.9/CAP_W)**2-1)/2)
    with cara(p, (LADO, -B), (LADO, B)) as L:
        liso(p, 0, L, [(0, 2.05, GRANATE), (2.05, 10.5, TURQ)], 0, [boca])
        arrimadero(p, 0, L, [boca])
        dovelas(p, boca, [(0, -.16), (0, .05), (.08, .12), (.3, .12), (.34, -.02)], RAYAS)
        # Jambas de la boca: columnilla a cada lado.
        for s in S:
            x = L/2+s*(CAP_W+.17)
            haz(p, x, .06, contorno_([(0, 0, .15)], .15, 14 if fino else 8), anillos(.7, 4.0, .5, .3, 1.), E_)
            p.torno(K, (x, .06, 0), [(.25, 0), (.25, .5), (.19, .56), (.21, .64), (.16, .7)], 10, color=BASA)
            corona(p, x, .06, 3.98, .16, .46, 7)
        for s in S:
            medallon(p, L/2+s*2.6, 7.2, .34)
    # Boca, costados y techo de la capilla en una sola superficie.
    n = 10
    h1, h2 = 3.9, 3.75

    def perfil(r, h, x):
        v = Vano(0, 0, 2*r, CAP_Z, ((h/r)**2-1)/2)
        q = [(x, u, z) for u, z in v.borde(0, 4 if p.sencilla else n)]
        return [q[0], (x, -r, 2.05)]+q[1:-1]+[(x, r, 2.05), q[-1]]
    a, b = perfil(CAP_W, h1, LADO), perfil(CAP_F, h2, 13.1)
    p.malla(E_, a+b, [(i, i+1, len(a)+i+1, len(a)+i) for i in range(len(a)-1)], color=[hexa(GRANATE if i in (0, len(a)-2) else '#b8c9b4') for i in range(len(a)-1)], suave=40)
    hacia(p, 11.6, 0, 3.4)
    with cara(p, (13.1, -CAP_F), (13.1, CAP_F)) as L:
        w = Vano(CAP_F, 2.9, 1.0, 3.9, .6)
        liso(p, 0, L, [(0, 2.05, GRANATE), (2.05, 8.3, '#b8c9b4')], 0, [w])
        vitral(p, w, -.1, True)
        dovelas(p, w, [(0, -.3), (0, .05), (.2, .05), (.2, -.02)], RAYAS, .3)
        arquivolta(p, Vano(CAP_F, 2.9, 1.0, 3.9, .6), [(.2, 0), (.2, .08), (.28, .08), (.3, 0)], CREMA, K, 0, 8)
        box(p, K, CAP_F, .05, 2.84, 1.6, .24, .12, CREMA, 0)
        for s in S:
            rama(p, CAP_F+s*1.12, 5.2, .8, s, 0, '#d9a648')
            medallon(p, CAP_F+s*1.12, 6.7, .26, '#d9a648')


def mesa_capilla(tema):
    """Altar bajo de capilla: mesa de mármol, grada con cirios e imagen en su templete. Mira a -x; origen contra el fondo."""
    from naves import cirio, figura_virgen, florero

    def hacer(p):
        with en(p, giro=-90):
            fino = not p.sencilla
            box(p, K, 0, .5, .08, 2.5, 1.15, .16, '#cfc3ae', .02)
            box(p, K, 0, .42, .62, 2.1, .72, .92, BLANCO, .02)
            box(p, K, 0, .42, 1.12, 2.3, .86, .1, '#fbf6ea', .02)
            box(p, K, 0, .16, 1.32, 2.2, .3, .3, BLANCO, .02)
            if fino:
                for i in range(5):
                    x = -.8+.4*i
                    w = Vano(x, .3, .28, .4, .6)
                    lleno(p, w, .785, ROSADO)
                    arquivolta(p, w, [(0, .77), (0, .83), (.05, .83), (.06, .77)], '#fffaf0', n=4)
                with en(p, -1.05, .785, 1.0):
                    cenefa(p, 2.1, 0, .07)
            for s in S:
                for x in (.55, .85):
                    cirio(p, s*x, .16, 1.47, .4, .3)
            florero(p, -.32, .3, 1.17, .8, '#e6a0a6', 1)
            florero(p, .32, .3, 1.17, .8, '#f3ecd8', 2)
            p.torno(K, (0, .16, 1.46), [(.3, 0), (.34, .06), (.22, .14), (.2, .3), (.3, .4), (.3, .46)], 8, giro=22.5, color=BLANCO)
            with en(p, 0, .16, 1.9, escala=.72):
                if tema == 0:
                    figura_virgen(p, '#6b4630')
                else:
                    santo(p, tema)
    return hacer


def _santo(b, s):
    from tallas import bola, cabeza, mano, melena, tramo, tunica
    tunica(b, [(0, 0, 1.5, .12, .09), (0, 0, 1.38, .21, .13), (0, .01, 1.1, .17, .14), (0, .02, .7, .2, .18), (.02, .02, .3, .23, .21), (.02, .02, .03, .27, .25)], 9, .026)
    for q in S:
        tramo(b, (q*.18, 0, 1.36), (q*.27, .06, 1.08), .072, .064)
        tramo(b, (q*.27, .06, 1.08), (q*.1, .22, 1.16+.06*q*s), .056, .04)


def santo(p, tema):
    """Santo de vestido y capa, con la cara y las manos pintadas."""
    from tallas import banda, cabeza, mano, melena, tramo
    p.torno(L_, (0, 0, 0), [(.36, 0), (.38, .05), (.3, .12), (.3, .22), (.34, .28)], 12, color=ORO)
    capa, tela = ((None), ('#6a4a34', '#d8c49a'), ('#efe6d2', '#5a3c2a'))[tema]

    def manto(b):
        for q in S:
            banda(b, [(q*.18, .04, 1.42), (q*.27, .06, 1.0), (q*.27, .06, .5), (q*.3, .03, .1)], .1, .032)
        tallas.tunica(b, [(0, -.07, 1.46, .16, .06), (0, -.1, 1.2, .24, .08), (0, -.14, .7, .26, .1), (0, -.18, .04, .33, .13)], 8, .028)

    def piel(b):
        cabeza(b, (0, .04, 1.67), .1, barba=True)
        tramo(b, (0, 0, 1.46), (0, .03, 1.58), .05, .046)
        for q in S:
            mano(b, (q*.05, .24, 1.17+.06*q), (-q*.1, .08, 1), (0, 1, 0), 1.)
    with en(p, 0, 0, .27, escala=1.1):
        tallas.talla(p, f'santo{tema}', [lambda b: _santo(b, 1), manto, piel, lambda b: melena(b, (0, .03, 1.68), .104)], [tela, capa, '#d6a07a', '#3a2a20'], L_, grano=.016, caras=3400, lejos=240, suave=2)


# ------------------------------------------------------------------ pies de la iglesia y coro
def entrada(p):
    """Muro de los pies visto desde la nave, con las tres puertas y el rosetón. Origen en el centro del frente."""
    with cara(p, (LADO, -1.6), (-LADO, -1.6)) as L:
        c = L/2
        medio, lat, ojo = Vano(c, 0, 2.7, 4.25, None), [Vano(c+s*9.62, 0, 1.94, 3.06, None) for s in S], Ojo(c, 13.55, 1.5)
        liso(p, 0, L, [(0, 2.05, GRANATE), (2.05, Z2, HONDO)], 0, [medio]+lat)
        liso(p, c-A, c+A, [(Z2, 16.8, TURQ)], 0, [ojo])
        arrimadero(p, 0, L, [medio]+lat)
        for w in [medio]+lat:
            derrame(p, w, .5)
            box(p, K, w.x, .09, w.tope+.34, w.r*2+.7, .26, .16, CREMA, .02)
        aro(p, c, 13.55, 1.5, [(-.02, -1.3), (-.02, .06), (.34, .06), (.34, -.02)], n=36, m=E_, tonos=RAYAS)
        aro(p, c, 13.55, 1.84, [(0, 0), (0, .1), (.12, .1), (.16, 0)], CELESTE, E_, n=36)
        roseton(p, c, 13.55, 1.5, 0, .5, 8, True)
        for s in S:
            rama(p, c+s*2.3, 14.3, .9, s)
            rama(p, c+s*2.3, 11.2, 1.1, s)
            medallon(p, c+s*3.3, 13.2, .45)
    nervio(p, ojiva(p, (-A+.06, -1.7), (A-.06, -1.7), Z2, 6.0), FAJA)
    for s in S:
        haz(p, s*EJE, -1.75, contorno_([(.3, pi/2*i, .2) for i in range(4)], .3, 40 if not p.sencilla else 12), anillos(.9, 5.15, primero=1.15), E_)
        basa(p, s*EJE, -1.75, .48)
        corona(p, s*EJE, -1.75, 5.13, .48, .77, 12)
        nervio(p, ojiva(p, (s*(EJE+.3), -1.7), (s*(LADO-.1), -1.7), Z1, 4.3), FAJA)


def coro(p):
    """Balcón del coro sobre la entrada: arcos rebajados, dos columnas y baranda calada que sale en curva. Origen en el centro del frente."""
    fino = not p.sencilla
    z = 5.35
    borde = [(4.35, -1.7), (4.35, -6.7), (3.5, -7.35), (2.4, -7.85), (1.2, -8.15), (0, -8.25)]
    borde += [(-x, f) for x, f in borde[-2::-1]]
    # `cara` mira hacia afuera al recorrer de izquierda a derecha: el borde va de -x a +x visto desde el altar.
    p.malla(E_, [(x, f, z) for x, f in borde], [tuple(range(len(borde)))], color='#d8c49a')
    hacia(p, 0, -5, -9)
    p.malla(M, [(x, f, z+.5) for x, f in borde], [tuple(range(len(borde)))], color='#8a5a3c')
    hacia(p, 0, -5, 99)
    corrida(p, borde[1:-1], [(-.3, z-.02), (.02, z-.02), (.02, z+.1), (.1, z+.16), (.12, z+.34), (.22, z+.42), (.22, z+.5), (-.3, z+.52)], CREMA, K)
    for a, b in lados(borde[1:-1]):
        with cara(p, a, b, z+.5) as L:
            parapeto(p, L, 0, 1.12, .02, '#ead9ae', False, .62)
        if fino:
            with cara(p, a, b, z+.17) as L:
                cenefa(p, L, 0, .15, .115)
    # Arcos de abajo: tres al frente y uno a cada lado, sobre dos columnas.
    for x in (-4.42, -2.5, 2.5, 4.42):
        haz(p, x, -7.0, contorno_([(.2, pi/2*i, .15) for i in range(4)], .2, 40 if fino else 12), anillos(.75, 3.5, .5, .3, 1.0), E_)
        basa(p, x, -7.0, .33)
        corona(p, x, -7.0, 3.48, .34, .56, 10)
    zc = 4.0
    for a, b in ((-4.4, -2.5), (-2.5, 2.5), (2.5, 4.4)):
        h = 1.2 if b-a > 3 else 1.1
        r = (b-a)/2-.12
        k = 14 if fino else 6
        # Arco rebajado: media elipse.
        el = [((a+b)/2+r*cos(pi-pi*i/k), zc+h*sin(pi*i/k)) for i in range(k+1)]
        nor = [(-cos(pi-pi*i/k), 0, -sin(pi*i/k)) for i in range(k+1)]
        nervio(p, ([(u, -7.0, v) for u, v in el], nor), [(-.16, -.1), (-.16, .06), (-.08, .12), (.08, .12), (.16, .06), (.16, -.1)])
        for giro, f in ((180, -7.1), (0, -6.9)):
            q = [(u, f, v) for u, v in el]+[(b, f, zc), (b, f, z), (a, f, z), (a, f, zc)]
            p.malla(E_, [(a, f, zc), (a, f, z)]+[(u, f, v) for u, v in el]+[(b, f, zc), (b, f, z)]+[(u, f, z) for u, _ in el], [(0, 1, 2+len(el)+2, 2), (2+len(el), 1+len(el), 3+2*len(el)+0, 3+len(el))]+[(2+i, 3+i, 5+len(el)+i, 4+len(el)+i) for i in range(len(el)-1)], color='#cdbf94')
            hacia(p, (a+b)/2, f+(-9 if giro else 9), 4)
    if fino:
        # Artesones de madera bajo la tribuna.
        cajitas(p, M, [(x, -4.3, z-.07, .14, 5.0, .16) for x in (-3.4, -1.7, 0, 1.7, 3.4)]+[(0, f, z-.07, 8.6, .14, .16) for f in (-2.4, -3.9, -5.4, -6.7)], '#9a6a46')
    # Ménsula curva bajo la panza.
    for x in (-2.5, 2.5):
        p.tubo(E_, [(x, -7.1, 4.1), (x, -7.35, 4.6), (x*.98, -7.75, 5.3)], [.14, .12, .1], 6, color=CREMA)
    # Atril y sillería arriba.
    for s in S:
        for i in range(3):
            box(p, M, s*(1.4+.95*i), -3.2, z+1.0, .8, .5, 1.0, NOGAL, .02)


# ------------------------------------------------------------------ crucero
def cruce(p):
    """Crucero con su linterna y los dos brazos. Origen en el centro del cruce."""
    fino = not p.sencilla
    H = 6.0
    for g in range(4):
        with en(p, giro=90*g):
            # Arco toral y muro que carga el tambor, mirando al centro.
            nervio(p, ojiva(p, (-A+.05, EJE), (A-.05, EJE), Z2, H), [(u*1.25, v*1.25) for u, v in FAJA])
            with cara(p, (EJE, EJE-.12), (-EJE, EJE-.12)) as L:
                w = Vano(L/2, Z2, 2*A, .01, ((H/A)**2-1)/2)
                liso(p, 0, L, [(Z2, 17.1, TURQ)], 0, [w])
                arquivolta(p, w, [(.3, 0), (.3, .06), (.44, .06), (.48, 0)], ORO, L_, 0, 10, False)
            # Pechina.
            q = [(EJE-.1, EJE-.1, 11.5), (EJE-.1, 2.0, 17.1), (2.0, EJE-.1, 17.1)]
            m = 5 if fino else 1
            pts, caras = [], []
            for j in range(m+1):
                t = j/m
                for i in range(j+1):
                    u = i/j if j else 0
                    a = [q[0][k]*(1-t)+(q[1][k]*(1-u)+q[2][k]*u)*t for k in range(3)]
                    e = .35*sin(pi*t)*1.
                    pts.append((a[0]+e*.42, a[1]+e*.42, a[2]))
            fila = lambda j: j*(j+1)//2
            for j in range(m):
                for i in range(j+1):
                    caras.append((fila(j)+i, fila(j+1)+i, fila(j+1)+i+1))
                    if i < j:
                        caras.append((fila(j)+i, fila(j+1)+i+1, fila(j)+i+1))
            p.malla(E_, pts, caras, color=HONDO, suave=60)
            hacia(p, 0, 0, 13)
            with en(p, 3.55, 3.55, 15.4, giro=225):
                p.torno(E_, (0, .12, 0), [(.95, 0), (.95, .06), (.8, .09)], 24, cabeceo=90, color=CREMA)
                medalla(p, Ojo_(0, 0, .8), .23, ('#8a4a34', '#3f5fa3', '#6b7d4a', '#7a4a6a')[g], g)
                aro(p, 0, 0, .8, [(0, .1), (0, .26), (.1, .28), (.15, .2), (.15, .1)], ORO, L_, 0, 24)
    # Tambor: antepecho con relieves dorados, ventanas y cornisas.
    a_ = 4.35
    R = a_/cos(pi/8)
    oct_ = [(R*sin(pi/8+pi/4*i), R*cos(pi/8+pi/4*i)) for i in range(9)]
    p.torno(E_, (0, 0, 17.0), [(5.3, .05), (R*1.0, 0)], 8, giro=22.5, color=CREMA, tapas=False)
    hacia(p, 0, 0, 2)
    for i, (a, b) in enumerate(lados(oct_)):
        with cara(p, b, a) as L:
            w = Vano(L/2, 19.4, 1.8, 1.7, .2)
            liso(p, 0, L, [(17.0, 19.2, GRANATE), (19.2, 23.6, CREMA)], 0, [w])
            vitral(p, w, -.1, True)
            dovelas(p, w, [(0, -.3), (0, .05), (.34, .05), (.34, -.02)], RAYAS, .3)
            haz(p, 0, .02, contorno_([(0, 0, .15)], .15, 12), anillos(17.4, 23.0, .5, .3), E_)
            corona(p, 0, .02, 22.9, .16, .5, 6)
            box(p, K, L/2, .08, 17.12, L, .3, .24, CREMA, 0)
            box(p, K, L/2, .06, 19.2, L, .24, .16, CREMA, 0)
            box(p, K, L/2, .08, 23.5, L, .36, .24, CREMA, 0)
            if fino:
                box(p, L_, L/2, .02, 18.2, L-.9, .06, 1.3, ORO, .02)
                box(p, E_, L/2, .03, 18.2, L-1.1, .07, 1.1, '#a4533f', .01)
                for s in S:
                    rama(p, L/2+s*.42, 17.85, .85, s, 0, ORO)
                roseta(p, L/2, .1, 18.25, .3, (0, 1, 0), ORO, 10)
                with en(p, 0, 0, 23.1):
                    cenefa(p, L, 0, .22, .02)
    # Cascarón.
    for i in range(8):
        a, b = oct_[i], oct_[i+1]

        def S_(u, t, a=a, b=b):
            g = t*pi/2*.86
            k = cos(g)
            x, f = a[0]+(b[0]-a[0])*u, a[1]+(b[1]-a[1])*u
            return (x*k, f*k, 23.6+3.7*sin(g))
        pano(p, S_, 3, 8, (0, 0, 20), TURQ, (3, 5), .13)
        pts = [S_(0, t/8) for t in range(9)]
        nervio(p, (pts, [(-a[0]*.6, -a[1]*.6, -(t/8)*3) for t in range(9)]), NERVIO, espejo=False)
    p.torno('luz', (0, 0, 27.12), [(1.0, 0), (1.0, .05)], 16, color='#fff3d8')
    p.torno(K, (0, 0, 26.87), [(1.0, 0), (1.2, 0), (1.25, .1), (1.2, .25), (1.0, .25)], 16, color=ORO, tapas=False)
    # Brazos.
    for giro in (0, 180):
        with en(p, giro=giro):
            brazo_adentro(p, 1 if not giro else -1)


def Ojo_(x, z, r):
    """Un ojo con las medidas que pide `fresco`."""
    o = Ojo(x, z, r)
    o.w, o.y, o.tope, o.z = 2*r, z, z+r, z-r
    o.medio = lambda v: sqrt(max(0, r*r-(v-z)**2))
    return o


def medalla(p, o, f, manto, g):
    """Evangelista de medio cuerpo sobre fondo dorado."""
    fresco(p, o, f, lambda u, v: mezcla('#f3dc9c', '#c08a3c', hypot(u, 2*v-1)), 14)
    if p.sencilla:
        return
    d = Pintura(o.x, o.z+o.w/2)
    persona(d, 0, -.95, 1.72, manto, '#e9dcc0', velo=False, manos=False, pelo=('#5a4634', '#3a251b', '#8a7f74', '#6b4326')[g])
    d.mancha([(-.34, .12), (-.02, .2), (.0, -.14), (-.3, -.24)], '#f3ead2', recto=True)
    d.mancha([(-.02, .2), (.3, .1), (.27, -.24), (.0, -.14)], '#d9c9a4', recto=True)
    d.trazo([(-.02, .19), (.0, -.13)], .02, '#7a5a3a')
    d.trazo([(.16, .02), (.3, .3), (.36, .44)], .035, '#fbf6e8')
    d.pintar(p, f, o)


BX = 12.75


def brazo_adentro(p, s):
    """Brazo derecho. `s` dice si la nave lateral queda hacia +f (1) o hacia -f (-1)."""
    boveda(p, (EJE+.2+BX)/2, 0, (BX-EJE-.2)/2, A, Z2, 5.8, 6.0, 6.25, est=(8, 4))
    with cara(p, (BX, -A-.1), (BX, A+.1)) as L:
        ojo, lan = Ojo(L/2, 11.5, 1.35), [Vano(L/2+q*1.75, 2.8, 1.0, 4.8, .6) for q in S]
        liso(p, 0, L, [(0, 2.05, GRANATE), (2.05, 16.9, TURQ)], 0, [ojo]+lan)
        arrimadero(p, 0, L)
        for w in lan:
            vitral(p, w, -.1, True)
            dovelas(p, w, [(0, -.3), (0, .05), (.24, .05), (.24, -.02)], RAYAS, .3)
        aro(p, ojo.x, ojo.z, ojo.r, [(-.02, -.4), (-.02, .06), (.34, .06), (.34, -.02)], n=32, m=E_, tonos=RAYAS)
        aro(p, ojo.x, ojo.z, ojo.r+.34, [(0, 0), (0, .1), (.12, .1), (.16, 0)], CELESTE, E_, n=32)
        roseton(p, ojo.x, ojo.z, ojo.r, 0, .16, 8, True)
        for q in S:
            rama(p, L/2+q*2.2, 12.2, 1., q)
            medallon(p, L/2+q*3.4, 9.6, .5)
            haz(p, L/2+q*(A-.1), .1, contorno_([(0, 0, .24)], .24, 16), anillos(.7, 9.85, primero=1.35), E_)
            corona(p, L/2+q*(A-.1), .1, 9.82, .25, .78, 9)
        nervio(p, ojiva(p, (.3, .02), (L-.3, .02), Z2, 5.9), [(-.1, -.1), (-.1, .12), (0, .18), (.14, .1), (.14, -.1)])
    # Muro hacia las naves: el arco de la lateral. Al otro lado, la puerta de la sacristía.
    x0, x1 = EJE+.2, BX
    for q in S:
        a, b = ((x1, A), (x0, A)) if q > 0 else ((x0, -A), (x1, -A))
        with cara(p, a, b) as L:
            f_ = lambda v: (0, L)
            if q == s:
                xc = (x1-8.2) if q > 0 else (8.2-x0)
                w = Vano(xc, 0, 5.5, Z1, ((4.1/2.75)**2-1)/2)
                liso(p, 0, L, [(0, 2.05, GRANATE), (2.05, Z2, HONDO), (Z2, 16.8, TURQ)], 0, [w])
                dovelas(p, Vano(xc, Z1, 5.5, .01, w.q), [(0, -.5), (0, .06), (.1, .14), (.34, .14), (.4, .02)], RAYAS)
            else:
                xc = (x1-8.9) if q > 0 else (8.9-x0)
                w = Vano(xc, 0, 1.3, 2.7, None)
                liso(p, 0, L, [(0, 2.05, GRANATE), (2.05, Z2, HONDO), (Z2, 16.8, TURQ)], 0, [w])
                arrimadero(p, 0, L, [w])
                derrame(p, w, .2)
                box(p, M, xc, -.12, 1.35, 1.3, .08, 2.7, NOGAL, 0)
                if not p.sencilla:
                    for u in S:
                        for z, h in ((.75, 1.0), (1.95, 1.1)):
                            box(p, M, xc+u*.31, -.07, z, .46, .04, h, NOGAL_O, .015)
                gablete(p, xc, 2.75, 2.1, 1.5, -.02, .12, None, CREMA, 3, .6)
                # Pintura grande sobre la puerta.
                ciego = Vano(xc, 5.25, 3.1, 2.3, .5)
                fresco_figuras(p, ciego, .03, [(-.42, .86, '#3f5fa3', '#e9dcc0'), (.4, .66, '#efe4cc', '#6f4a33', dict(velo=False)), (.78, .6, '#7a5a3a', '#c9b48a', dict(velo=False))] if s > 0 else [(-.5, .74, '#a4533f', '#d9c08c', dict(velo=False)), (.02, .88, '#efe4cc', '#6f4a33'), (.56, .72, '#4d6a8a', '#e4d6b4')], cielo=('#c98f4a', '#f3dfa6') if s > 0 else ('#6f93a8', '#efe2b8'), suelo=('#8f9a62', '#6f7f4c'))
                dovelas(p, ciego, [(0, 0), (0, .07), (.3, .07), (.3, -.02)], RAYAS, .3, jamba=True)
                box(p, K, xc, .08, 5.16, 3.9, .28, .16, CREMA, .02)
            corrida(p, [(.1, 0), (L-.1, 0)], [(-.02, 10.36), (.1, 10.38), (.16, 10.46), (.16, 10.54), (.05, 10.6), (-.02, 10.62)], CREMA, K)
            for u in S:
                rama(p, L/2+u*1.2, 11.4, 1.25, u)


# ------------------------------------------------------------------ presbiterio
CEN, RA = -45.6, 4.95
POLI = [(RA*cos(pi*i/5), CEN-RA*sin(pi*i/5)) for i in range(6)]


def presbiterio(p):
    """Tramo del presbiterio y ábside de cinco lados. Origen en el centro del frente de la iglesia."""
    x, f0, f1 = 4.75, -39.5, CEN
    c = (f0+f1)/2
    boveda(p, 0, c, x, (f0-f1)/2, Z2, 6.0, 5.6, 6.3, est=(7, 4))
    for s in S:
        a, b = ((x, f1), (x, f0)) if s > 0 else ((-x, f0), (-x, f1))
        with cara(p, a, b) as L:
            puerta = Vano(L/2+s*1.2, .48, 1.15, 2.6, None)
            ciego = Vano(L/2, 5.6, 2.6, 2.2, .5)
            liso(p, 0, L, [(.0, 2.5, GRANATE), (2.5, Z2, HONDO), (Z2, 16.7, TURQ)], 0, [puerta])
            derrame(p, puerta, .2)
            box(p, M, puerta.x, -.12, 1.78, 1.15, .08, 2.6, NOGAL, 0)
            gablete(p, puerta.x, 3.15, 1.9, 1.4, -.02, .12, None, CREMA, 3, .6)
            fresco_figuras(p, ciego, .03, ([(-.46, .8, '#7a4a34', '#e9dcc0', dict(velo=False)), (.46, .76, '#8a7a4a', '#c9b48a', dict(velo=False)), (0, .9, '#f3ead6', '#6f4a33')] if s > 0 else [(-.4, .82, '#3f5fa3', '#e9dcc0'), (.42, .84, '#a4533f', '#d9c08c', dict(velo=False))]), suelo=('#8f9a62', '#6f7f4c'))
            dovelas(p, ciego, [(0, 0), (0, .07), (.3, .07), (.3, -.02)], RAYAS, .3, jamba=True)
            corrida(p, [(0, 0), (L, 0)], [(-.02, 10.36), (.1, 10.38), (.16, 10.46), (.16, 10.54), (.05, 10.6), (-.02, 10.62)], CREMA, K)
            for u in S:
                rama(p, L/2+u*.9, 11.2, 1.1, u)
            box(p, K, L/2, .03, .6, L, .14, .24, BASA, 0)
    # Ábside.
    for i, (a, b) in enumerate(lados(POLI)):
        with cara(p, b, a) as L:
            w = [Vano(L/2, 5.4, 1.0, 6.0, .6)] if i != 2 else []
            liso(p, 0, L, [(0, 2.5, GRANATE), (2.5, 14.4, HONDO)], 0, w)
            box(p, K, L/2, .03, .6, L, .14, .24, BASA, 0)
            box(p, K, L/2, .04, 2.5, L, .14, .12, CREMA, 0)
            for h in w:
                vitral(p, h, -.12, True)
                dovelas(p, h, [(0, -.3), (0, .05), (.24, .05), (.24, -.02)], RAYAS, .3)
                box(p, K, L/2, .06, 5.32, 1.7, .26, .14, CREMA, 0)
            nervio(p, ojiva(p, (.12, .02), (L-.12, .02), Z2, 3.5), [(-.1, -.1), (-.1, .1), (0, .14), (.12, .08), (.12, -.1)])

        def S_(u, t, a=a, b=b):
            k = abs(2*u-1)
            x0, y0 = a[0]+(b[0]-a[0])*u, a[1]+(b[1]-a[1])*u
            q = a if u < .5 else b
            h0, h1 = Z2+alto(k, 1.53, 3.5), Z2+alto(k, RA, 6.2)
            x1, y1 = q[0]*k, CEN+(q[1]-CEN)*k
            return (x0+(x1-x0)*t, y0+(y1-y0)*t, h0+(h1-h0)*t+.18*sin(pi*t)*(1-k))
        pano(p, S_, 14, 7, (0, CEN+1, Z2), TURQ, (6, 5), .12, lambda s, t: abs(2*s-1)/(max(.01, 1-(1-abs(2*s-1))*t)) > .72)
    for i, q in enumerate(POLI):
        if 0 < i < 5:
            nervio(p, ojiva(p, q, (0, CEN), Z2, 6.2, mitad=True), espejo=False)
        l = hypot(q[0], q[1]-CEN)
        x, f = q[0]*(1-.12/l), CEN+(q[1]-CEN)*(1-.12/l)
        haz(p, x, f, contorno_([(0, 0, .19), (.14, 0, .1), (.14, 2.1, .1), (.14, -2.1, .1)], .15, 24 if not p.sencilla else 8), anillos(.9, 9.85, primero=1.6), E_)
        corona(p, x, f, 9.82, .22, .78, 8)
    nervio(p, ojiva(p, (-RA+.2, CEN), (RA-.2, CEN), Z2, 6.05), FAJA)
    roseta(p, 0, CEN-.1, Z2+6.0, .5, (0, 0, -1), ORO, 12)


# ------------------------------------------------------------------ altares
def aguja(p, x, f, z, w, h, c=BLANCO, k=.6):
    """Pilarcillo con gabletes y su punta."""
    box(p, K, x, f, z+h*.22, w, w, h*.44, c, .01)
    box(p, K, x, f, z+h*.45, w*1.3, w*1.3, h*.03, c, .008)
    if not p.sencilla:
        for i in range(4):
            with en(p, x, f, z+h*.46, giro=90*i):
                p.placa(K, (0, w*.46, 0), [(-w*.6, 0), (w*.6, 0), (0, w*1.3)], w*.14, bisel=0, color=c)
        for i in range(2):
            with en(p, x, f, z, giro=0):
                q = Vano(0, h*(.05+.2*i), w*.5, h*.1, .6)
                lleno(p, q, w/2+.004, ROSADO)
    sweep(p, [[(x+a*u, f+a*v, y) for u, v in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for a, y in ((w*.42, z+h*.46), (w*.05, z+h*.94))], c, (), K)
    floron(p, x, f, z+h*.92, k*.5, ORO)


def patrona(p, w, f):
    """La Virgen del Carmen con el Niño sobre las nubes, ángeles a los lados y las ánimas al pie."""
    fresco(p, w, f, lambda u, v: mezcla('#fbe9ae', '#c98a34', min(1, hypot(u*.9, (v-.66)*1.5))), 16)
    alto_, r = w.tope-w.z, w.r
    d = Pintura(w.x, w.z, alto_)
    k = r/alto_
    if p.sencilla:
        d.mancha([(-.13, .27), (.13, .27), (.1, .8), (0, .88), (-.1, .8)], '#8a7358', recto=True)
        d.mancha([(-k, 0), (k, 0), (k, .22), (-k, .22)], '#b5482c', recto=True)
        d.pintar(p, f+.01, w)
        return
    for i in range(26):
        a = 2*pi*(i+.5)/26
        d.mancha([(0, .68), (.7*cos(a-.045), .68+.7*sin(a-.045)), (.7*cos(a+.045), .68+.7*sin(a+.045))], '#fff2c4' if i % 2 else '#f3d587', recto=True)
    nube = lambda x, z, e, c1, c2: [d.ovalo(x+e*u, z+e*v-.012*e/.05*0, e*g, e*g*.72, c) for c, dz in ((c2, 0), (c1, .18)) for u, v, g in ((-.9, dz, .6), (-.2, .32+dz, .8), (.6, .1+dz, .72), (0, -.15+dz, .8))]
    for x, z, e in ((-.3, .5, .07), (.31, .52, .07), (-.29, .76, .06), (.3, .78, .06), (-.24, .3, .1), (.25, .3, .1), (0, .27, .13)):
        nube(x, z, e, '#fbf3e0', '#d3bfa6')
    # Querubines entre las nubes.
    for x, z, s in ((-.29, .53, 1), (.3, .55, -1), (-.27, .79, 1), (.28, .81, -1)):
        h = d.en(x, z, .036, s)
        for q in S:
            for j, c in enumerate(('#cfe0e6', '#f6f1e2')):
                h.mancha([(q*.4, -.4), (q*1.5, .5-.3*j), (q*2.5, .9-.3*j), (q*2.1, -.1-.2*j), (q*1.1, -1.)], c)
        rostro(d, x, z, .03, '#ecb995', '#8a5a34', .25*s)
    # La Señora, de hábito pardo y capa blanca, con corona.
    v = d.en(0, .27, .56)
    v.ovalo(0, .86, .2, .2, '#fff6cf', 28)
    for i in range(24):
        a = 2*pi*i/24
        v.mancha([(.19*cos(a-.06), .86+.19*sin(a-.06)), (.25*cos(a), .86+.25*sin(a)), (.19*cos(a+.06), .86+.19*sin(a+.06))], '#e2a93c', recto=True)
    persona(d, 0, .27, .56, '#f6eedd', '#6f4a33', halo=False, manos=False)
    v.mancha([(-.05, .72), (.05, .72), (.055, .3), (-.055, .3)], '#8a6044')
    v.mancha([(-.03, .5), (.03, .5), (.03, .42), (0, .39), (-.03, .42)], '#f3e6c4')
    v.trazo([(0, .485), (0, .42)], .01, '#9a4a30')
    v.trazo([(-.018, .465), (.018, .465)], .01, '#9a4a30')
    v.mancha([(-.08, .955), (-.095, 1.05), (-.05, 1.0), (0, 1.08), (.05, 1.0), (.095, 1.05), (.08, .955), (0, .975)], '#e7b43e', recto=True)
    v.mancha([(-.08, .955), (0, .975), (.08, .955), (.078, .985), (0, 1.0), (-.078, .985)], '#b8791f', recto=True)
    # Brazo que sostiene al Niño y la otra mano con el escapulario.
    v.mancha([(.2, .66), (.24, .56), (.16, .48), (.02, .5), (.04, .56), (.12, .58)], '#dccdb2')
    n = v.en(.15, .5, .38)
    n.ovalo(0, .84, .17, .17, '#e2a93c', 22)
    n.ovalo(0, .84, .15, .15, '#fff0b8', 22)
    n.mancha([(-.13, .7), (-.2, .4), (-.16, .1), (0, .02), (.2, .08), (.24, .36), (.14, .7)], '#f3dcc8')
    n.mancha([(.04, .7), (.14, .7), (.24, .36), (.2, .08), (.08, .06), (.12, .36)], '#cfa58f')
    n.trazo([(-.12, .6), (-.3, .52), (-.38, .62)], .09, '#e8b793')
    n.trazo([(.0, .1), (-.06, -.06), (-.03, -.14)], .09, '#e8b793')
    rostro(v, .15, .82, .052, '#efbd98', '#9a6a3c', -.25)
    v.mancha([(-.2, .62), (-.26, .5), (-.24, .4), (-.17, .41), (-.13, .52), (-.12, .62)], '#e9dcc2')
    v.mancha([(-.2, .61), (-.255, .5), (-.24, .41), (-.215, .41), (-.215, .5), (-.165, .6)], '#fdf8ea')
    v.mancha([(-.25, .41), (-.23, .35), (-.19, .33), (-.165, .37), (-.175, .42)], '#e3b08a')
    v.trazo([(-.205, .35), (-.215, .24), (-.2, .16)], .012, '#6f4a33')
    v.mancha([(-.235, .17), (-.17, .17), (-.17, .08), (-.235, .08)], '#7d5338', recto=True)
    v.mancha([(-.22, .155), (-.185, .155), (-.185, .095), (-.22, .095)], '#f3e6c4', recto=True)
    # Ánimas entre las llamas.
    rr = __import__('random').Random(3)
    for capa, (c, h, n_) in enumerate((('#7f231a', .25, 9), ('#b83a20', .21, 10), )):
        for i in range(n_):
            x = -k+2*k*(i+.5)/n_
            e, t = h*rr.uniform(.8, 1.15), rr.uniform(-.03, .03)
            d.mancha([(x-.055, 0), (x-.05, e*.45), (x-.01+t, e*.75), (x+t, e), (x+.03, e*.66), (x+.055, e*.4), (x+.055, 0)], c)
    for x, s, c, pl in ((-.25, 1, '#e0a67c', '#4a2c1c'), (.24, -1, '#d99a72', '#2c1a14'), (-.02, 1, '#e8b48c', '#6b4326')):
        a = d.en(x, .02, .2, s)
        a.mancha([(-.24, 0), (-.27, .34), (-.16, .5), (.12, .5), (.25, .36), (.24, 0)], c)
        a.mancha([(.04, .48), (.12, .5), (.25, .36), (.24, 0), (.1, 0), (.12, .3)], mezcla(c, '#7a2f1c', .4))
        a.trazo([(.2, .4), (.33, .66), (.24, .98)], .1, c)
        a.trazo([(-.2, .4), (-.06, .6), (.06, .9)], .1, mezcla(c, '#fff0d0', .12))
        rostro(d, x-.012*s, .02+.2*.64, .03, c, pl, .3*s)
    for c, h, n_ in (('#e2622a', .13, 11), ('#f4a63c', .085, 13), ('#ffe08a', .045, 12)):
        for i in range(n_):
            x = -k+2*k*(i+.5)/n_
            e, t = h*rr.uniform(.75, 1.2), rr.uniform(-.02, .02)
            d.mancha([(x-.042, 0), (x-.036, e*.45), (x+t, e), (x+.026, e*.6), (x+.042, 0)], c)
    d.pintar(p, f, w, .0016)


def mayor(p):
    """Altar mayor de mármol: gradas, sagrario, cuadro de la patrona entre agujas y dos ángeles. Origen al centro del piso del presbiterio, contra el ábside."""
    from naves import cirio, florero
    fino = not p.sencilla
    c = BLANCO
    # Gradas y mesa pegada.
    for w, d, z, h in ((6.0, 3.4, 0, .16), (5.4, 2.7, .16, .16)):
        box(p, K, 0, d/2-.1, z+h/2, w, d, h, '#d6cbb6', .02)
    box(p, K, 0, .75, .85, 4.7, 1.2, 1.06, c, .02)
    box(p, K, 0, .8, 1.42, 4.95, 1.4, .12, '#fffaf0', .02)
    for i, (w, d, z) in enumerate(((4.5, .95, 1.48), (4.2, .7, 1.78))):
        box(p, K, 0, d/2, z+.15, w, d, .3, c, .015)
        if fino:
            with en(p, -w/2, d, z+.06):
                cenefa(p, w, 0, .14, -.01, (ORO, ROSADO, ORO, '#8fb0b4'))
    if fino:
        for i in range(9):
            w = Vano(-2.0+.5*i, .5, .34, .42, .6)
            lleno(p, w, 1.355, ROSADO)
            arquivolta(p, w, [(0, 1.34), (0, 1.41), (.05, 1.41), (.07, 1.34)], '#fffaf0', n=4)
    # Sagrario con gablete.
    box(p, K, 0, .72, 2.35, .8, .6, 1.1, c, .02)
    puerta = Vano(0, 1.98, .44, .5, .5)
    lleno(p, puerta, 1.03, ORO, L_)
    arquivolta(p, puerta, [(0, 1.0), (0, 1.08), (.06, 1.1), (.09, 1.0)], '#fffaf0', n=6)
    gablete(p, 0, 2.88, .95, 1.0, .78, .2, None, c, 3, .45)
    for s in S:
        aguja(p, s*.5, .86, 1.85, .14, 1.9, c, .5)
    # Cuerpo del retablo.
    marco_ = Vano(0, 3.0, 2.3, 3.15, .4)
    box(p, K, 0, .14, 5.0, 4.0, .3, 5.8, c, 0)
    patrona(p, marco_, .33)
    arquivolta(p, marco_, [(0, .3), (0, .4), (.05, .43), (.1, .36), (.1, .3)], ORO, L_, 0, 14)
    arquivolta(p, marco_, [(.1, .28), (.1, .46), (.18, .54), (.26, .5), (.3, .56), (.42, .56), (.46, .28)], c, K, 0, 14)
    if fino:
        b = marco_.borde(.36, 15)
        for u, v in b[1:-1]:
            p.torno(L_, (u, .56, v), [(.055, 0), (.035, .04), (.001, .05)], 6, cabeceo=90, color=ORO)
    for s in S:
        for x, w, h in ((1.72, .42, 6.6), (2.2, .32, 5.2)):
            aguja(p, s*x, .34, 2.08, w, h, c, .8)
        for k in range(2):
            torcida(p, s*1.72, .62, 2.12+1.42*k, .07, 1.3, '#f6e8c8', cap=.24, vuelta=.6)
        p.torno(K, (s*1.98, .55, 5.05), [(.02, 0), (.1, .1), (.16, .24), (.2, .3)], 8, color=ORO)
        tallas.angel(p, s*1.98, .55, 5.34, -s, .62, '#efe3c8')
    gablete(p, 0, 6.35, 3.5, 3.3, .3, .24, Vano(0, 6.35, 2.9, .02, .3), c, 6, .9)
    aro(p, 0, 7.95, .42, [(-.03, .5), (-.03, .62), (.05, .66), (.1, .5)], ORO, L_, 0, 18)
    estrella(p, 0, 7.95, .32, .56)
    # Ángeles de pie sobre sus pedestales, con una luz en alto.
    for s in S:
        x, f = s*2.75, 2.0
        box(p, K, x, f, .12, .95, .95, .24, '#d6cbb6', .02)
        box(p, K, x, f, 1.05, .66, .66, 1.7, c, .02)
        box(p, K, x, f, 1.95, .86, .86, .14, '#fffaf0', .02)
        if fino:
            for g in range(4):
                with en(p, x, f, 0, giro=90*g):
                    w = Vano(0, .45, .34, .8, .6)
                    lleno(p, w, .335, ROSADO)
                    arquivolta(p, w, [(0, .32), (0, .38), (.05, .38), (.06, .32)], '#fffaf0', n=4)
                    gablete(p, 0, 1.35, .6, .42, .33, .06, None, c, 0, .22)
        angel_pie(p, x, f, 2.02, -s, 1.25)
    for s in S:
        for x in (.75, 1.2, 1.65, 2.05):
            cirio(p, s*x, .5, 2.08, .5+.1*(x > 1.5), .4)
        florero(p, s*.95, 1.15, 1.48, 1.1, '#f6efe6', 3)
        florero(p, s*1.7, 1.15, 1.48, 1.1, '#e58f9a', 4)


def angel_pie(p, x, f, z, s, k, c='#f3ece0'):
    """Ángel de mármol de pie, con las alas recogidas y una lámpara en alto."""
    from tallas import bola, cabeza, tramo, tunica

    def todo(b):
        tunica(b, [(0, 0, 1.5, .11, .09), (0, 0, 1.38, .19, .12), (0, .01, 1.1, .15, .12), (0, .02, .75, .19, .17), (.02*s, .03, .35, .23, .21), (.03*s, .04, .03, .3, .28)], 9, .03)
        cabeza(b, (0, .04, 1.67), .1, mira=(s*.4, .92))
        bola(b, (-s*.012, -.012, 1.705), (.108, .112, .1))
        for q in S:
            tramo(b, (q*.085, -.02, 1.7), (q*.1, -.03, 1.5), .045, .03)
        tramo(b, (0, 0, 1.46), (0, .03, 1.58), .05, .046)
        tramo(b, (s*.17, .02, 1.36), (s*.3, .14, 1.52), .062, .052)
        tramo(b, (s*.3, .14, 1.52), (s*.34, .24, 1.8), .048, .034)
        tramo(b, (-s*.17, .02, 1.36), (-s*.26, .08, 1.12), .062, .052)
        tramo(b, (-s*.26, .08, 1.12), (-s*.08, .22, 1.18), .05, .036)
        for q in S:
            for i in range(15):
                g = i/14
                tramo(b, (q*.08, -.12, 1.3-.12*g), (q*(.16+.2*sin(pi*g*.7)), -.2-.05*g, 1.82-1.5*g), .055, .034, 8)
        tramo(b, (s*.34, .24, 1.7), (s*.34, .24, 2.05), .02, .05)
    with en(p, x, f, z, escala=k):
        tallas.talla(p, f'angel_pie{s}', [todo], c, K, grano=.015, caras=3600, lejos=240, suave=2)
        p.torno('luz', (s*.34, .24, 2.08), [(.05, 0), (.075, .07), (.004, .22)], 8, color='#ffe0a0')


def altar_lateral(tema):
    """Altar gótico de crucero: mesa, tres nichos entre agujas y gablete. Origen contra el muro, mira a +f."""
    from naves import cirio, figura_virgen, florero

    def hacer(p):
        c, fino = BLANCO, not p.sencilla
        box(p, K, 0, .75, .08, 3.7, 1.7, .16, '#d6cbb6', .02)
        box(p, K, 0, .5, .66, 2.7, .85, 1.0, c, .02)
        box(p, K, 0, .54, 1.21, 2.9, 1.0, .1, '#fffaf0', .02)
        box(p, K, 0, .2, 1.46, 2.9, .4, .42, c, .015)
        if fino:
            for i in range(5):
                w = Vano(-1.0+.5*i, .38, .34, .4, .6)
                lleno(p, w, .93, ROSADO)
                arquivolta(p, w, [(0, .92), (0, .98), (.05, .98), (.07, .92)], '#fffaf0', n=4)
            with en(p, -1.45, .41, 1.52):
                cenefa(p, 2.9, 0, .14, -.01, (ORO, ROSADO, ORO, '#8fb0b4'))
        nicho = Vano(0, 1.75, 1.15, 1.75, .45)
        box(p, K, 0, .06, 3.3, 3.1, .14, 3.3, c, 0)
        lleno(p, nicho, .14, '#6f8f9a' if tema else '#7a3f3a')
        arquivolta(p, nicho, [(0, .1), (0, .52), (.06, .58), (.14, .52), (.2, .56), (.26, .5), (.28, .1)], c, K, 0, 10)
        arquivolta(p, nicho, [(-.03, .5), (-.03, .56), (.02, .56), (.02, .5)], ORO, L_, 0, 10)
        gablete(p, 0, 3.5, 2.0, 2.3, .36, .2, Vano(0, 3.5, 1.7, .02, .3), c, 5, .7)
        estrella(p, 0, 4.75, .22, .58)
        for s in S:
            aguja(p, s*.98, .34, 1.67, .3, 4.6, c, .7)
            aguja(p, s*1.5, .26, 1.67, .24, 3.5, c, .6)
            w = Vano(s*1.24, 2.1, .3, 1.0, .6)
            lleno(p, w, .14, ROSADO)
            torcida(p, s*.8, .46, 1.68, .05, 1.85, '#f6e8c8', cap=.2, vuelta=.5)
            for x in (.7, 1.15):
                cirio(p, s*x, .62, 1.26, .42, .3)
            florero(p, s*.35, .72, 1.26, .85, ('#f6efe6', '#e58f9a')[s > 0], 5+s)
        with en(p, 0, .34, 1.72, escala=.86):
            if tema == 0:
                figura_virgen(p, '#2f5fa8')
            else:
                santo(p, tema)
    return hacer


def altar_mesa(p):
    """Mesa del altar con su mantel, el ambón y las sedes. Origen en el centro de la mesa."""
    from naves import cirio, florero
    fino = not p.sencilla
    box(p, K, 0, 0, .06, 3.4, 1.5, .12, '#d6cbb6', .02)
    for s in S:
        box(p, K, s*1.1, 0, .52, .5, .8, .82, '#e6cfa6', .02)
        if fino:
            for t in S:
                w = Vano(s*1.1, .24, .26, .3, .6)
                with en(p, giro=0 if t > 0 else 180):
                    w = Vano(t*s*1.1, .24, .26, .3, .6)
                    lleno(p, w, .405, '#7a5a40')
                    arquivolta(p, w, [(0, .39), (0, .44), (.04, .44), (.05, .39)], BLANCO, n=4)
    box(p, K, 0, 0, .55, 1.4, .3, .7, '#e6cfa6', .02)
    box(p, K, 0, 0, .98, 2.9, .95, .1, '#efe0c2', .02)
    box(p, 'tela', 0, 0, 1.04, 3.0, 1.05, .03, '#fbf8f0', .01)
    for s in S:
        box(p, 'tela', 0, s*.52, .88, 3.0, .02, .32, '#fbf8f0', 0)
        box(p, 'tela', s*1.5, 0, .82, .02, 1.05, .44, '#fbf8f0', 0)
        cirio(p, s*1.25, 0, 1.05, .34, .16)
    florero(p, 0, .95, .0, 1.5, '#e6a0b0', 9)
    # Ambón.
    with en(p, -3.0, 1.0, 0):
        p.torno(K, (0, 0, 0), [(.36, 0), (.36, .1), (.2, .18), (.18, .85), (.32, 1.0)], 8, giro=22.5, color='#e6cfa6')
        box(p, M, 0, -.02, 1.12, .66, .5, .05, NOGAL, .015, cabeceo=-22)
        box(p, 'tela', 0, .02, 1.16, .44, .32, .04, '#f6f0df', .01, cabeceo=-22)
    # Sedes de terciopelo rojo.
    for i, x in enumerate((2.6, 3.35, 4.05)):
        with en(p, x, -1.2, 0, giro=-18):
            h = 1.35 if i == 1 else 1.1
            for s in S:
                box(p, M, s*.27, .22, .24, .06, .06, .48, NOGAL_O, .008)
                box(p, M, s*.27, -.24, h/2, .06, .06, h, NOGAL_O, .008)
                box(p, M, s*.27, 0, .68, .06, .5, .05, NOGAL, .01)
            box(p, 'tela', 0, 0, .48, .54, .5, .1, '#a32a2c', .03)
            box(p, 'tela', 0, -.24, .82, .46, .07, h-.68, '#a32a2c', .03)
            box(p, M, 0, -.24, h, .62, .08, .1, NOGAL, .02)


def pulpito(p):
    """Púlpito de nogal con escalera y tornavoz de agujas. Origen en el eje de un pilar de la derecha; se asoma a la nave."""
    fino = not p.sencilla
    x, f, z = -1.45, 0, 2.3
    p.torno(M, (x, f, 0), [(.42, 0), (.42, .16), (.2, .3), (.17, 1.3), (.24, 1.5), (.55, 2.1), (.86, 2.3)], 8, giro=22.5, color=NOGAL)
    R = .92
    oc = [(x+R*sin(pi/8+pi/4*i), f+R*cos(pi/8+pi/4*i)) for i in range(9)]
    p.torno(M, (x, f, z), [(.98, 0), (.98, .1), (.9, .14)], 8, giro=22.5, color=NOGAL_O)
    p.torno(M, (x, f, z+1.06), [(.92, 0), (1.0, .05), (1.0, .12), (.8, .12), (.8, 0)], 8, giro=22.5, color=NOGAL_O, tapas=False)
    for i, (a, b) in enumerate(lados(oc)):
        if i == 1:
            continue
        with cara(p, a, b) as L:
            box(p, M, L/2, -.05, z+.6, L, .07, 1.0, NOGAL, 0)
            if fino:
                w = Vano(L/2, z+.24, L*.5, .42, .6)
                lleno(p, w, -.008, NOGAL_O, M)
                arquivolta(p, w, [(0, -.02), (0, .04), (.05, .05), (.08, -.02)], '#9a6a46', M, 0, 6)
                p.torno(M, (0, 0, z+.12), [(.06, 0), (.045, .1), (.05, .86), (.07, .94)], 8, color='#9a6a46')
    # Espaldar y tornavoz.
    box(p, M, x+.86, f, z+1.7, .08, 1.0, 2.1, NOGAL, .01)
    t = z+2.75
    p.torno(M, (x, f, t), [(1.1, 0), (1.18, .08), (1.18, .22), (1.05, .26), (.6, .3)], 8, giro=22.5, color=NOGAL)
    sweep(p, [[(x+r*sin(pi/8+pi/4*i), f+r*cos(pi/8+pi/4*i), h) for i in range(8)] for r, h in ((.62, t+.28), (.3, t+1.1), (.05, t+2.5))], NOGAL, (), M)
    floron(p, x, f, t+2.45, .4, ORO)
    for i in range(8):
        g = pi/8+pi/4*i
        if fino:
            aguja_m(p, x+1.04*sin(g), f+1.04*cos(g), t+.22, .1, .85)
        with cara(p, (x+1.1*sin(g), f+1.1*cos(g)), (x+1.1*sin(g+pi/4), f+1.1*cos(g+pi/4)), t+.24) as L:
            if fino:
                p.placa(M, (L/2, -.06, 0), [(-L/2+.08, 0), (L/2-.08, 0), (0, .62)], .05, bisel=0, color='#9a6a46')
                arquillos(p, L, -.34, .3, L/3, 0, .04, '#9a6a46')
    # Escalera que sube por detrás del pilar.
    for i in range(10):
        g = -1.15+1.75*i/9
        r = 1.5
        u, v = r*sin(g+pi), r*cos(g+pi)
        with en(p, u, v, .22*i, giro=degrees(-(g+pi))):
            box(p, M, 0, 0, .19, .34, .95, .05, NOGAL, .01)
            box(p, M, 0, .44, .62, .035, .035, .86, NOGAL_O, 0)
    paso = lambda i, r, z: (r*sin(-1.15+1.75*i/9+pi), r*cos(-1.15+1.75*i/9+pi), .22*i+z)
    for r_, z_, g_ in ((1.86, 1.08, .04), (1.95, .12, .06), (1.05, .12, .06)):
        p.tubo(M, [paso(i/2, r_, z_) for i in range(-1, 20)], g_, 6, color=NOGAL_O)


def aguja_m(p, x, f, z, w, h):
    box(p, M, x, f, z+h*.25, w, w, h*.5, NOGAL_O, 0)
    p.torno(M, (x, f, z+h*.5), [(w*.8, 0), (.004, h*.5)], 4, giro=45, color=NOGAL_O)


def banca(p):
    from naves import banca as pino
    pino(p, 3.0, '#8a5b40', '#6a4330', '#7a2f2a', .55)


def confesionario(p):
    from naves import confesionario as cajon
    cajon(p)


def tapete(p):
    """Baldosa hidráulica del pasillo: rombos verdes y crema entre dos orlas. Dos metros por dos."""
    v, c, r, g = '#7f9a7c', '#e8dcb8', '#b06a4c', '#5d7a62'
    if p.sencilla:
        for x, a, t in ((0, 1.5, '#a9b08f'), (-.875, .25, g), (.875, .25, g)):
            box(p, L_, x, 0, .004, a, 2, .008, t, 0)
        return
    pts, caras, tinta = [], [], []

    def cuadro(q, tono):
        o = len(pts)
        pts.extend((x, f, .008) for x, f in q)
        caras.append(tuple(range(o, o+len(q))))
        tinta.append(hexa(tono))
    e = .25
    for i in range(8):
        for j in range(8):
            x, f = -1+e*(i+.5), -1+e*(j+.5)
            h = e/2-.003
            borde = i in (0, 7)
            if borde:
                cuadro([(x-h, f-h), (x+h, f-h), (x+h, f+h), (x-h, f+h)], g)
                continue
            m = .062
            par = (i+j) % 2
            cuadro([(x-m, f-h), (x+m, f-h), (x+h, f-m), (x+h, f+m), (x+m, f+h), (x-m, f+h), (x-h, f+m), (x-h, f-m)], c if par else v)
            for s in S:
                for t in S:
                    cuadro([(x+s*h, f+t*h), (x+s*m, f+t*h), (x+s*h, f+t*m)], r)
    p.malla(L_, pts, caras, color=tinta, suave=10)
    hacia(p, 0, 0, 9)
    pts, caras, tinta = [], [], []
    for i in range(8):
        for j in range(8):
            x, f, m = -1+e*(i+.5), -1+e*(j+.5), .05
            o = len(pts)
            pts += [(x, f-m, .011), (x+m, f, .011), (x, f+m, .011), (x-m, f, .011)]
            caras.append((o, o+1, o+2, o+3))
            tinta.append(hexa(c if i in (0, 7) else ORO if (i+j) % 2 else c))
    p.malla(L_, pts, caras, color=tinta, suave=10)
    hacia(p, 0, 0, 9)


INTERIOR = dict(nave=nave, capilla=capilla, pilar=pilar_(.62, (90, )), pilar_c=pilar_(.72, (90, 0, 180)), lateral=lateral_arco, fajon=fajon, entrada=entrada, coro=coro, cruce=cruce, presbiterio=presbiterio, mayor=mayor, mesa=altar_mesa,
                altar_a=altar_lateral(0), altar_b=altar_lateral(1), cap_a=mesa_capilla(0), cap_b=mesa_capilla(1), cap_c=mesa_capilla(2), pulpito=pulpito, banca=banca, confesionario=confesionario, tapete=tapete)
