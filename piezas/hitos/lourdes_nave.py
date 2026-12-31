"""Interior de la basílica: haces de columnas blancas con capiteles dorados, triforio, crucería, girola, capilla azul de la Virgen y muebles.

El eje de la iglesia es x = 0 y el piso z = 0. Cada pieza dice dónde queda su origen.
"""
from cantera import corrida, hoja
from carmen_nave import alto, derrame, nervio, ojiva, pano
from gotico import *
from gotico import _afuera
from naves import banca as banca_, cirio, figura_virgen, florero, roseta
from mathutils import Vector
from sitio import C as TELA
import tallas

BLANCO, CREMA, MARFIL, FILO = '#fff6dd', '#f0dfb6', '#fdf0d2', '#c9973f'
DORADO, BRONCE, AZUL_V, PIEDRA_V = '#dcab4c', '#a87a34', '#24468f', '#dccdab'
CEDRO, CEDRO_O, HIERRO = '#d9835c', '#b8674a', '#2c2a28'
# Medio ancho de la nave, eje de apoyos, muro lateral, medio tramo, arranques y alzadas.
A, EJE, LADO, B = 4.9, 5.2, 11.2, 3.5
Z1, Z2, H1, H2 = 5.6, 12.2, 4.1, 5.3
EJES = (-11.6, -18.6, -25.6, -32.6, -39.6)
G0 = EJES[-1]
# Apoyos del ábside y esquinas interiores de la girola y de la capilla del fondo.
PA, PB = (EJE, G0), (2.3, G0-3.1)
QA, QB = (LADO, G0), (3.3, G0-8.53)
FONDO = [(3.3, G0-15.13), (1.67, G0-16.9), (-1.67, G0-16.9), (-3.3, G0-15.13)]
GRADA = .6    # piso de la capilla de la Virgen y del presbiterio
LISO = (MARFIL, MARFIL)
VENTANA = dict(z=2.3, y=4.75)


# ------------------------------------------------------------------ apoyos
def capitel_oro(p, x, f, z, r, h, n=8):
    """Vaso con dos coronas de hojas doradas y su ábaco blanco. `z` es donde empieza."""
    if p.sencilla:
        p.torno(L_, (x, f, z), [(r, 0), (r*1.55, h*.86), (r*1.55, h)], 8, color=DORADO)
        return
    p.torno(L_, (x, f, z), [(r*1.0, 0), (r*1.2, .05*h), (r*1.2, .11*h), (r*.98, .16*h), (r*1.04, .6*h), (r*1.36, .84*h)], 14, color=BRONCE)
    p.torno(K, (x, f, z), [(r*1.4, .84*h), (r*1.56, .88*h), (r*1.56, .97*h), (r*1.4, h)], 8, giro=22.5, color=BLANCO)
    for k, (a, l) in enumerate(((.14, .5), (.38, .54))):
        for i in range(n):
            g = 2*pi*(i+.5*k)/n
            hoja(p, x+r*cos(g), f+r*sin(g), z+a*h, (cos(g), sin(g)), r*2.1*pi/n*.9, h*l, r*.42, DORADO, L_, False)


def columna_(p, x, f, r, z1, cap=.6, z0=0., n=8, plinto=.55):
    """Columnilla blanca con plinto, basa de dos toros y capitel dorado que termina en `z1`."""
    lados_ = 8 if p.sencilla else max(12, round(r*60))
    b = z0+plinto
    if plinto:
        p.torno(K, (x, f, z0), [(r*1.62+.04, 0), (r*1.62+.04, plinto-.08), (r*1.45+.02, plinto)], 8, giro=22.5, color=PIEDRA_V)
        if not p.sencilla:
            p.torno(E_, (x, f, b-.02), [(r*1.42, 0), (r*1.5, .05), (r*1.42, .11), (r*1.18, .14), (r*1.16, .2), (r*1.28, .25), (r*1.22, .31), (r, .35)], lados_, color=MARFIL)
    p.torno(L_, (x, f, b), [(r, .3 if plinto else 0), (r, z1-cap-b)], lados_, color=BLANCO)
    capitel_oro(p, x, f, z1-cap, r, cap, n)


def pilar(p):
    """Haz de la nave mayor. La nave queda hacia -x; origen en el eje del apoyo."""
    p.torno(K, (0, 0, 0), [(1.02, 0), (1.02, .4), (.94, .48)], 8, giro=22.5, color='#d2c2a0')
    p.torno(E_, (0, 0, 0), [(.68, .4), (.68, Z1+.05)], 8, giro=22.5, color=CREMA)
    columna_(p, -.52, 0, .33, Z2, .85, n=11, plinto=.75)
    for s in S:
        columna_(p, -.4, s*.42, .12, Z2, .85, n=6, plinto=.7)
        columna_(p, .04, s*.72, .19, Z1, .62)
        if not p.sencilla:
            columna_(p, -.26, s*.7, .1, Z1, .62, n=6)
            columna_(p, .34, s*.7, .1, Z1, .62, n=6)
        columna_(p, .56, s*.36, .12, Z1, .62, n=6)
    columna_(p, .68, 0, .2, Z1, .62)
    # Núcleo de arriba, delante del muro.
    box(p, E_, -.12, 0, (Z1+Z2+1.2)/2, .5, 1.2, Z2+1.2-Z1, CREMA, 0)


def media(p):
    """Haz contra el muro de la nave lateral. Mira a -x; origen en la cara del muro."""
    box(p, E_, .02, 0, Z1/2, .3, 1.15, Z1, CREMA, 0)
    box(p, K, -.03, 0, .22, .5, 1.5, .44, '#d2c2a0', 0 if p.sencilla else .02)
    columna_(p, -.2, 0, .19, Z1, .62)
    for s in S:
        columna_(p, -.1, s*.4, .12, Z1, .62, n=6)


# ------------------------------------------------------------------ bóvedas
RIB = [(-.11, -.14), (-.11, .04), (-.07, .08), (-.05, .14), (.05, .14), (.07, .08), (.11, .04), (.11, -.14)]
FAJON = [(-.36, -.2), (-.36, .03), (-.27, .09), (-.2, .03), (-.16, .2), (.16, .2), (.2, .03), (.27, .09), (.36, .03), (.36, -.2)]
FORMERO = [(-.16, -.12), (-.16, .06), (-.05, .14), (.08, .1), (.08, -.12)]


def hilo(p, curva, u=0., v=.15, r=.018):
    """Línea dorada sobre un nervio."""
    if p.sencilla:
        return
    nervio(p, curva, [(u-r, v-.01), (u-r, v+r), (u+r, v+r), (u+r, v-.01)], (FILO, FILO), L_)


def parra(p, curva, ancho=.13, v=.15, cada=.2):
    """Guirnalda de hojas doradas que sube por el nervio."""
    q, n = [Vector(a) for a in curva[0]], [Vector(a).normalized() for a in curva[1]]
    if p.sencilla:
        nervio(p, curva, [(-ancho*.6, v-.02), (0, v+.05), (ancho*.6, v-.02)], (DORADO, DORADO), L_)
        return
    pts, caras, lado, resto = [], [], 1, 0.
    for i in range(len(q)-1):
        t = q[i+1]-q[i]
        l, d = t.length, t.normalized()
        while resto < l:
            o, m = q[i]+d*resto, n[i].lerp(n[i+1], resto/l).normalized()
            b = d.cross(m).normalized()
            for s in (lado, -lado):
                k = 1. if s == lado else .7
                c = o+b*(s*ancho*.62*k)+m*v
                e = [c+d*(ancho*.8*k), c+b*(s*ancho*.75*k), c-d*(ancho*.8*k), c-b*(s*ancho*.6*k), c+m*(ancho*.55*k)]
                j = len(pts)
                pts += [tuple(w) for w in e]
                caras += [(j+a, j+(a+1) % 4, j+4) for a in range(4)]
            lado = -lado
            resto += cada
        resto -= l
    p.malla(L_, pts, caras, color=DORADO, suave=20)
    me = p.partes[-1][0]
    # Hacia adentro de la bóveda: las puntas de las hojas miran al centro de la curva.
    c = p.marco @ Vector((sum(a.x for a in q)/len(q), -sum(a.y for a in q)/len(q), min(a.z for a in q)))
    for w in me.polygons:
        if (c-w.center).dot(w.normal) < 0:
            w.flip()


def casco(p, esquinas, z, alzas, cima, H, c=BLANCO, hojas=False, est=None, clave=.62, formeros=(), rib=RIB):
    """Crucería sobre cualquier planta: un paño por lado, que va del arco de ese lado a los nervios. `alzas` es la altura de cada arco."""
    n = len(esquinas)
    O, ojo = cima, (cima[0], cima[1], z)
    for i in range(n):
        a, b, h = esquinas[i], esquinas[(i+1) % n], alzas[i]
        r = hypot(b[0]-a[0], b[1]-a[1])/2

        def S_(u, t, a=a, b=b, r=r, h=h):
            k = abs(2*u-1)
            q = a if u < .5 else b
            d = hypot(q[0]-O[0], q[1]-O[1])
            P0, P1 = (a[0]+(b[0]-a[0])*u, a[1]+(b[1]-a[1])*u), (O[0]+(q[0]-O[0])*k, O[1]+(q[1]-O[1])*k)
            v = alto(k, r, h)*(1-t)+alto(k, d, H)*t+.16*sin(pi*t)*(1-k)
            return P0[0]+(P1[0]-P0[0])*t, P0[1]+(P1[1]-P0[1])*t, z+v
        k = max(8, round(r*5))
        pano(p, S_, k+k % 2, 6, ojo, c, est or (0, 0), .06, lambda s, t: abs(2*s-1) > .82)
    for q in esquinas:
        curva = ojiva(p, q, O, z, H, .3, True)
        nervio(p, curva, rib, LISO, L_, False)
        parra(p, curva) if hojas else hilo(p, curva)
    for i in formeros:
        a, b = esquinas[i], esquinas[(i+1) % n]
        curva = ojiva(p, a, b, z, alzas[i], .34)
        nervio(p, curva, FORMERO, LISO, L_)
        hilo(p, curva, -.02, .13) if not hojas else parra(p, curva)
    if clave:
        # Flor grande de hojas doradas en la clave.
        roseta(p, O[0], O[1], z+H-.16, clave, (0, 0, -1), DORADO, 6)


def arco(p, a, b, z, H, perfil=FAJON, oro=True):
    curva = ojiva(p, a, b, z, H, .34)
    nervio(p, curva, perfil, LISO, L_)
    if oro:
        for u in (-.24, .24) if perfil is FAJON else (0,):
            hilo(p, curva, u, .09 if perfil is FAJON else .15)


def fajon(p):
    """Arco mayor de lado a lado de la nave. Origen en el eje de los apoyos."""
    arco(p, (-A+.05, 0), (A-.05, 0), Z2, H2)


def lateral_arco(p):
    """Arco que cruza la nave lateral derecha."""
    arco(p, (EJE+.5, 0), (LADO-.1, 0), Z1, H1)


# ------------------------------------------------------------------ muros
def liso(p, x0, x1, z0, z1, vanos=(), c=CREMA, f=0., filo=None):
    hiladas(p, x0, x1, [(z0, z1, c, 60)], f, vanos, filo, E_, junta=0, trama=1.0)


def rebanco(p, L, x0=0., f=0.):
    """Pie de piedra a lo largo del muro."""
    box(p, K, x0+L/2, f+.03, .16, L, .14, .32, PIEDRA_V, 0 if p.sencilla else .015)


def friso_oro(p, x0, x1, z, h=.42, f=0.):
    """Cinta de follaje dorado a la altura de los capiteles."""
    L = x1-x0
    if L < .1:
        return
    box(p, L_, x0+L/2, f+.02, z+h/2, L, .06, h*.82, BRONCE, 0)
    for v, e in ((z+.03, .06), (z+h-.03, .09)):
        box(p, E_, x0+L/2, f+.03, v, L, .12, e, MARFIL, 0)
    if p.sencilla:
        return
    n = max(1, round(L/.26))
    pts, caras = [], []
    for i in range(n):
        x = x0+L*(i+.5)/n
        s = 1 if i % 2 else -1
        for u, v, k in ((0, .5, 1.), (.07*s, .24, .7), (-.07*s, .74, .7)):
            j, a = len(pts), h*.2*k
            cx, cz = x+u, z+h*v
            pts += [(cx-a*.9, f+.05, cz-a*s*.4), (cx, f+.05, cz-a), (cx+a*.9, f+.05, cz+a*s*.4), (cx, f+.05, cz+a), (cx, f+.1, cz)]
            caras += [(j, j+1, j+4), (j+1, j+2, j+4), (j+2, j+3, j+4), (j+3, j, j+4)]
    p.malla(L_, pts, caras, color=DORADO, suave=20)
    _afuera(p)


def recuadro(p, pts, f=0.):
    """Triángulo moldurado de las enjutas, con su filete dorado."""
    if p.sencilla:
        return
    c = (sum(x for x, _ in pts)/len(pts), sum(z for _, z in pts)/len(pts))
    for k, w, d, col, m in ((1., .05, .06, MARFIL, E_), (.74, .022, .04, FILO, L_)):
        q = [(c[0]+(x-c[0])*k, c[1]+(z-c[1])*k) for x, z in pts]
        for a, b in zip(q, q[1:]+q[:1]):
            l = hypot(b[0]-a[0], b[1]-a[1])
            n = (-(b[1]-a[1])/l*w, (b[0]-a[0])/l*w)
            t = ((b[0]-a[0])/l*w, (b[1]-a[1])/l*w)
            v = [(a[0]-t[0]+n[0], a[1]-t[1]+n[1]), (a[0]-t[0]-n[0], a[1]-t[1]-n[1]), (b[0]+t[0]-n[0], b[1]+t[1]-n[1]), (b[0]+t[0]+n[0], b[1]+t[1]+n[1])]
            p.malla(m, [(x, f+d, z) for x, z in v]+[(x, f, z) for x, z in v], [(0, 1, 2, 3), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)], color=col, suave=10)
            me = p.partes[-1][0]
            if (p.marco.to_3x3().inverted() @ me.polygons[0].normal).y > 0:
                me.flip_normals()


def arcada(p, L, r):
    """Arco entre dos apoyos con sus boceles, enjutas con recuadros, triforio y ventanas altas. Marco de `cara`, mirando a la nave."""
    fino, c = not p.sencilla, L/2
    boca = Vano(c, Z1, 2*r, .01, ((H1/r)**2-1)/2)
    liso(p, 0, L, Z1, 10.0, [boca])
    # La otra cara del muro, hacia la nave lateral o la girola.
    with en(p, L, -.72, 0, giro=180):
        liso(p, 0, L, Z1, 10.3, [boca])
    arquivolta(p, boca, [(0, -.72), (0, -.02), (.06, .04), (.12, -.02), (.16, .05), (.26, .1), (.34, .04), (.38, .04), (.44, .1), (.5, .0), (.5, -.72)], MARFIL, E_, 0, 12, False)
    if fino:
        arquivolta(p, boca, [(.55, 0), (.55, .03), (.59, .03), (.59, 0)], FILO, L_, 0, 12, False)
    # Enjutas.
    e = min(.55, L*.09)
    if r > 2.4:
        for s in S:
            recuadro(p, [(c+s*(L/2-e-.25), 9.62), (c+s*(L/2-e-.25), 7.55), (c+s*.72, 9.62)])
    # Cornisa con dentículos.
    corrida(p, [(0, 0), (L, 0)], [(-.02, 9.9), (.06, 9.92), (.1, 10.0), (.1, 10.12), (.24, 10.22), (.24, 10.34), (-1.3, 10.36)], MARFIL, E_)
    if fino:
        n = round(L/.22)
        cajitas(p, E_, [(L*(j+.5)/n, .12, 10.06, .1, .12, .12) for j in range(n)], MARFIL)
    # Triforio: columnas, dos planos de arcos lobulados, baranda y pared del fondo.
    n = max(3, round(L/1.36))
    w = L/n
    liso(p, 0, L, 10.3, 13.4, (), '#d9c391', -.92)
    for k, d in enumerate((0, -.36)):
        arquillos(p, L, 12.1, .98, w, d, .1, MARFIL)
        hiladas(p, 0, L, [(13.05, 13.2, MARFIL, 60)], d+.1, junta=0, m=E_)
    p.malla(E_, [(0, .1, 13.06), (L, .1, 13.06), (L, -.95, 13.06), (0, -.95, 13.06)], [(0, 1, 2, 3)], color=CREMA)
    hacia(p, c, 0, 0)
    for i in range(1, n):
        columna_(p, w*i, .02, .085, 12.16, .3, 10.36, 5, .1)
        if fino:
            columna_(p, w*i, -.38, .06, 12.16, .26, 10.36, 4, .1)
    box(p, I, c, .06, 11.2, L, .04, .04, HIERRO, 0)
    if fino:
        m = round(L/.15)
        cajitas(p, I, [(L*(j+.5)/m, .06, 10.8, .018, .018, .82) for j in range(m)]+[(c, .06, 10.5, L, .02, .025)], HIERRO)
    # Cinta de cuadrifolios de vidrio.
    corrida(p, [(0, 0), (L, 0)], [(.08, 13.1), (.16, 13.14), (.16, 13.22), (.08, 13.26), (.08, 13.6), (.16, 13.66), (.16, 13.74), (-.02, 13.78)], MARFIL, E_)
    if fino:
        m = max(4, round(L/.55))
        for j in range(m):
            x = L*(j+.5)/m
            p.torno('vitral', (x, .06, 13.43), [(.14, 0), (.14, .03)], 8, cabeceo=90, color='#5f86c4')
            aro(p, x, 13.43, .14, [(-.01, .06), (-.01, .12), (.035, .12), (.035, .06)], DORADO, L_, 0, 8)


def altas(p, L, u, z=13.7):
    """Luneto con sus ventanas, hasta la bóveda. `u` son las separaciones del centro."""
    c = L/2
    w = [Vano(c+x, 13.9, .74, h, .7) for x, h in u]
    liso(p, 0, L, z, 17.6, w)
    for v in w:
        lleno(p, v, -.1, '#a9cdf0', 'vitral')
        arquivolta(p, v, [(0, -.14), (0, .04), (.05, .08), (.1, .03), (.1, -.02)], MARFIL, E_, 0, 5)
        if not p.sencilla:
            box(p, I, v.x, -.07, v.z+v.h/2, .03, .03, v.h, HIERRO, 0)
            for i in range(1, 4):
                box(p, I, v.x, -.07, v.z+v.h*i/3.4, .74, .03, .025, HIERRO, 0)
    for (x, _), (y, _) in zip(u, u[1:]):
        columna_(p, c+(x+y)/2, .06, .055, 15.3, .22, 13.78, 5, .08)
    if not p.sencilla:
        for x in (-1.3, 0, 1.3):
            p.torno(E_, (c+x, .0, 16.75-abs(x)*.45), [(.16, 0), (.16, .04), (.1, .05), (.001, .03)], 10, cabeceo=90, color=MARFIL)


def nave(p):
    """Tramo de la nave mayor: dos arcadas con su triforio y la bóveda. Origen en el centro del tramo."""
    for giro in (0, 180):
        with en(p, giro=giro):
            with cara(p, (A, -B), (A, B)) as L:
                arcada(p, L, 2.7)
                altas(p, L, ((-1.75, 1.2), (-.6, 1.75), (.6, 1.75), (1.75, 1.2)))
    q = [(-A+.02, -B), (A-.02, -B), (A-.02, B), (-A+.02, B)]
    casco(p, q, Z2, (H2, 5.1, H2, 5.1), (0, 0), 5.6, BLANCO, clave=.8, formeros=(1, 3))


# ------------------------------------------------------------------ vidrieras
def _escena(d, tema, w, a):
    """Figuras de cada vidriera; `a` es el alto de la escena, con el piso en z = 0."""
    r = w.r
    P = lambda x, h, m, t, **k: persona(d, x*r, 0, a*h, m, t, **k)
    if tema == 0:      # Nacimiento
        P(.38, .86, '#7a4a86', '#8a5a34', velo=False)
        P(-.36, .7, '#3f7fc8', '#c9d8ea')
        d.ovalo(-.02*r, a*.13, .2*r, .07*a, '#f0d684')
        d.ovalo(-.02*r, a*.17, .07*r, .05*a, '#f0c49c')
        d.ovalo(0, a*.93, .1*r, .04*a, '#ffe9a0')
    elif tema == 1:    # Anunciación
        for s in (-1, 1):
            d.mancha([(-.4*r, a*.6), ((-.4+s*.3)*r, a*.86), ((-.4+s*.42)*r, a*.5), ((-.4+s*.26)*r, a*.2)], '#e9d9a4')
        P(-.4, .84, '#f1ead2', '#d9b04a', velo=False, pelo='#8a5a24')
        P(.42, .74, '#3a74c4', '#e6eef2')
        d.ovalo(.1*r, a*.94, .13*r, .035*a, '#ffffff')
    elif tema == 2:    # Bautismo
        d.mancha([(-r, 0), (-r, a*.2), (-.3*r, a*.25), (.4*r, a*.19), (r, a*.24), (r, 0)], '#4f9ccc')
        P(-.28, .8, '#f1ead2', '#e9dcc0', velo=False)
        P(.46, .84, '#5f7a3a', '#8a5a34', velo=False, manos=False)
        d.mancha([(-.42*r, a*.93), (-.28*r, a*.97), (-.14*r, a*.93), (-.28*r, a*.9)], '#ffffff')
    elif tema == 3:    # Con los niños
        P(0, .88, '#b3303a', '#f1ead2', velo=False)
        P(-.6, .5, '#4a8a6a', '#e0c070', velo=False, halo=False)
        P(.6, .46, '#c98a34', '#7fb0d8', velo=False, halo=False)
    elif tema == 4:    # Calvario
        d.mancha([(-.05*r, 0), (.05*r, 0), (.05*r, a*.98), (-.05*r, a*.98)], '#7a4a2a', recto=True)
        d.mancha([(-.5*r, a*.76), (.5*r, a*.76), (.5*r, a*.81), (-.5*r, a*.81)], '#7a4a2a', recto=True)
        d.mancha([(-.46*r, a*.8), (0, a*.73), (.46*r, a*.8), (.1*r, a*.62), (.07*r, a*.24), (-.07*r, a*.24), (-.1*r, a*.62)], '#f0cba4')
        d.ovalo(0, a*.83, .1*r, .05*a, '#8a5a34')
        P(-.6, .6, '#3a64b4', '#dfe6ee')
        P(.6, .62, '#b3303a', '#5a8a4a', velo=False)
    else:              # Asunción
        for i in range(12):
            g = 2*pi*i/12
            d.mancha([(0, a*.5), (r*1.1*cos(g-.1), a*.5+a*.62*sin(g-.1)), (r*1.1*cos(g+.1), a*.5+a*.62*sin(g+.1))], '#e9c866', recto=True)
        P(0, .92, '#3a74c4', '#f6f1e4')
        d.ovalo(0, a*.03, .5*r, .05*a, '#cfe2f2')


def vidriera(p, w, f, tema):
    """Vitral de figuras bajo dos doseles, con red de rombos arriba, orla de hojas y cuadrifolios al pie."""
    if p.sencilla:
        lleno(p, w, f, '#3b5fae', 'vitral')
        fig = Pintura(w.x, w.z)
        a = w.y-w.z
        for x, c in ((-.4, '#7fb0d8'), (.4, '#a8433c')):
            fig.mancha([(x*w.r-.2, .5), (x*w.r+.2, .5), (x*w.r+.12, a*.8), (x*w.r-.12, a*.8)], c, recto=True)
        fig.pintar(p, f+.01, w, m='vitral')
        return
    lleno(p, w, f, '#3f8fb4', 'vitral')
    d, r, H, y = Pintura(w.x, w.z), w.r, w.tope-w.z, w.y-w.z
    t = random_(tema)
    # Orla de vidrios de colores.
    k = round((y+.6)/.2)
    for s in S:
        for i in range(k):
            z = (y+.6)*(i+.5)/k
            m = w.medio(w.z+z)
            d.ovalo(s*(m-.055), z, .04, .07, t.choice(('#58b06a', '#e6c04a', '#c23a3f', '#7cc4e6')), 6)
    dentro = lambda z: max(.01, w.medio(w.z+z)-.12)
    zs = [.1+(H-.32)*i/16 for i in range(17)]
    d.mancha([(-dentro(z), z) for z in zs]+[(dentro(z), z) for z in zs[::-1]], '#2546a4', recto=True)
    # Red de rombos en la punta.
    z = y-.1
    while z < H-.3:
        m = dentro(z)
        n = max(1, round(m/.13))
        for i in range(-n, n+1):
            x = i*.15+(.075 if round(z/.13) % 2 else 0)
            if abs(x) < m-.05:
                d.mancha([(x-.045, z), (x, z-.06), (x+.045, z), (x, z+.06)], '#c23a3f' if (i+round(z/.13)) % 2 else '#6f9be0', recto=True)
        z += .13
    # Cuadrifolios del pie, doseles y escena.
    for i in range(4):
        x = (i-1.5)*r*.46
        for g in range(4):
            d.ovalo(x+.05*cos(pi/2*g), .3+.05*sin(pi/2*g), .045, .045, '#4f7fd4' if i % 2 else '#c23a3f', 8)
    b, a = .52, y-.62
    d.mancha([(-r+.14, b-.08), (r-.14, b-.08), (r-.14, b), (-r+.14, b)], '#9fdbe2', recto=True)
    d.mancha([(-r+.16, b), (r-.16, b), (r-.16, b+a), (-r+.16, b+a)], '#2b2448', recto=True)
    e = d.en(0, b)
    _escena(e, tema, w, a*.98)
    for s in S:
        x = s*r*.44
        d.mancha([(x-r*.42, b+a*.86), (x-r*.3, b+a*.98), (x, b+a*1.12), (x+r*.3, b+a*.98), (x+r*.42, b+a*.86), (x+r*.42, b+a*1.06), (x, b+a*1.36), (x-r*.42, b+a*1.06)], '#9fdbe2', recto=True)
        d.mancha([(x-.03, b+a*1.3), (x+.03, b+a*1.3), (x, b+a*1.5)], '#f0dc8a', recto=True)
        d.mancha([(s*(r-.2), b), (s*(r-.13), b), (s*(r-.13), b+a), (s*(r-.2), b+a)][::s], '#9fdbe2', recto=True)
    d.pintar(p, f+.004, w, .0016, 'vitral')
    box(p, I, w.x, f+.05, w.z+H*.48, .035, .03, H*.96, HIERRO, 0)
    for i in range(1, 7):
        q = w.z+H*i/7
        box(p, I, w.x, f+.05, q, 2*w.medio(q), .03, .03, HIERRO, 0)


def random_(s):
    return Random(s*13+5)


def ventana_baja(p, x, ancho, tema, f=0.):
    """Vano de la vidriera por dentro: derrame, columnilla a cada lado y repisa."""
    r = ancho/2
    q = ((1.95/.85)**2-1)/2
    v = Vano(x, VENTANA['z'], ancho, VENTANA['y']-VENTANA['z'], q)
    vidriera(p, v, f-.16, tema)
    arquivolta(p, v, [(0, -.2), (0, -.05), (.1, .02), (.16, .08), (.24, .06), (.28, 0), (.28, -.03)], MARFIL, E_, f, 9)
    box(p, E_, x, f+.02, v.z-.06, ancho+.6, .18, .12, MARFIL, 0 if p.sencilla else .015)
    return v


# ------------------------------------------------------------------ naves laterales
def lateral(tema=None, boca=False, torre=False):
    def hacer(p):
        """Tramo de la nave lateral derecha: bóveda, muro con su vidriera o la boca de la capilla. Origen en el eje de la iglesia, al centro del tramo."""
        x0 = EJE+.32
        casco(p, [(x0, -B), (LADO, -B), (LADO, B), (x0, B)], Z1, (H1, H1, H1, H1), ((x0+LADO)/2, 0), 4.35, BLANCO, clave=.5, formeros=(1, 3) if torre else (1,))
        with cara(p, (LADO, -B), (LADO, B)) as L:
            if boca:
                q = ((4.15/2.75)**2-1)/2
                w = Vano(L/2, 0, 5.5, 5.0, q)
                liso(p, 0, L, 0, 10.0, [w])
                arquivolta(p, w, [(0, -.7), (0, .0), (.08, .06), (.16, 0), (.2, .08), (.3, .08), (.34, 0), (.34, -.7)], MARFIL, E_, 0, 12, True)
                for s in S:
                    columna_(p, L/2+s*2.9, .06, .15, 5.02, .5)
                    columna_(p, L/2+s*2.86, -.4, .12, 5.02, .5, n=6)
            else:
                w = Vano(L/2, VENTANA['z'], 1.7, VENTANA['y']-VENTANA['z'], ((1.95/.85)**2-1)/2)
                liso(p, 0, L, 0, 10.0, [w])
                ventana_baja(p, L/2, 1.7, tema)
                rebanco(p, L)
        if torre:
            # Costado de la torre, con la puerta de la escalera.
            with cara(p, (5.36, B), (5.36, -B)) as L:
                w = Vano(L*.5, 0, 1.1, 2.2, .6)
                liso(p, 0, L, 0, 10.0, [w])
                lleno(p, w, -.18, CEDRO, M)
                derrame(p, w, .2, MARFIL, .2)
                rebanco(p, L*.5-.8)
                rebanco(p, L*.5-.8, L*.5+.8)
                for x in (.0, L):
                    columna_(p, x, .1, .16, Z1, .62)
    return hacer


SALA = [(LADO+.12, 2.9), (13.05, 2.9), (14.65, 1.17), (14.65, -1.17), (13.05, -2.9), (LADO+.12, -2.9)]


def capilla(p):
    """Capilla de cinco lados: tres vidrieras y nervios de hojas doradas que se juntan arriba. Origen como el tramo."""
    q = SALA[::-1]
    # Recorrida desde adentro, la pared queda siempre a la izquierda.
    temas = {1: 1, 2: 3, 3: 2}
    for i, (a, b) in enumerate(lados(q)):
        with cara(p, a, b) as L:
            ven = i in temas
            w = [Vano(L/2, VENTANA['z'], 1.4, VENTANA['y']-VENTANA['z'], ((1.95/.85)**2-1)/2)] if ven else []
            liso(p, 0, L, 0, 9.4, w)
            rebanco(p, L)
            if ven:
                ventana_baja(p, L/2, 1.4, temas[i])
            if 0 < i:
                columna_(p, 0, .04, .12, 5.0, .46, n=6)
    r = [hypot(b[0]-a[0], b[1]-a[1])/2 for a, b in lados(q)]
    casco(p, q, 5.0, [min(3.6, max(2.2, k*1.9)) for k in r]+[4.15], (12.75, 0), 4.25, BLANCO, True, clave=.42)


# ------------------------------------------------------------------ pies
def pies(p):
    """Muro de los pies con el arco de entrada y la tribuna, y la cara de adentro de las dos portadas menores. Origen en el centro del frente."""
    fino = not p.sencilla
    q = ((3.0/1.75)**2-1)/2
    with cara(p, (A, EJES[0]-.12), (-A, EJES[0]-.12)) as L:
        c = L/2
        puerta, alta = Vano(c, 0, 3.5, 4.1, q), Vano(c, 10.4, 4.4, 2.3, .02)
        liso(p, 0, L, 0, 17.6, [abierto(puerta, 1.04), abierto(alta, .72)])
        ordenes_(p, puerta, 4, .26, .9)
        for s in S:
            for k in range(3):
                columna_(p, c+s*(1.86+.26*k), -.72+.225*k, .1, 4.12, .42, n=6)
            recuadro(p, [(c+s*4.1, 9.2), (c+s*4.1, 6.9), (c+s*2.0, 9.2)])
        corrida(p, [(0, 0), (L, 0)], [(-.02, 9.9), (.06, 9.92), (.1, 10.0), (.1, 10.12), (.24, 10.22), (.24, 10.34), (-1.3, 10.36)], MARFIL, E_)
        ordenes_(p, alta, 3, .24, .8, .0)
        # Balcón curvo de la tribuna.
        n = 6 if p.sencilla else 14
        b = [(c-2.75+5.5*i/n, .1+.75*sin(pi*i/n)) for i in range(n+1)]
        p.malla(E_, [(x, f, 10.36) for x, f in b]+[(x, f*.7, 10.05) for x, f in b], [tuple(range(n+1))]+[(i, i+1, n+2+i, n+1+i) for i in range(n)], color=MARFIL)
        hacia(p, c, 6, 10.2)
        p.malla(E_, [(x, f, 10.37) for x, f in b], [tuple(range(n+1))], color=CREMA)
        hacia(p, c, 0, 99)
        for z in (10.5, 11.3):
            p.tubo(I, [(x, f-.04, z) for x, f in b], .025, 5, color=HIERRO)
        if fino:
            for i in range(4*n+1):
                u = i/(4*n)
                x, f = c-2.75+5.5*u, .1+.75*sin(pi*u)-.04
                p.tubo(I, [(x, f, 10.38), (x, f, 11.3)], .011, 4, color=HIERRO)
        # Cámara detrás de la tribuna con la vidriera del frente.
        box(p, E_, c, -2.4, 12.9, 6.2, .1, 5.4, '#d6c190', 0)
        for s in S:
            box(p, E_, c+s*3.05, -1.6, 12.6, .1, 1.8, 5.0, '#cdb886', 0)
        box(p, E_, c, -1.6, 10.32, 6.2, 1.8, .1, '#9a8158', 0)
        box(p, E_, c, -1.6, 15.6, 6.2, 1.8, .1, '#c9b482', 0)
        w = Vano(c, 10.9, 1.5, 1.7, 1.2)
        vidriera(p, w, -2.3, 5)
        arquivolta(p, w, [(0, -2.34), (0, -2.24), (.12, -2.22), (.14, -2.34)], MARFIL, E_, 0, 8)
    arco(p, (-A+.05, EJES[0]-.3), (A-.05, EJES[0]-.3), Z2, H2)
    # Portadas menores por dentro.
    q = ((2.1/1.15)**2-1)/2
    for s in S:
        a, b = ((LADO, -4.84), (5.36, -4.84)) if s > 0 else ((-5.36, -4.84), (-LADO, -4.84))
        with cara(p, a, b) as L:
            x = LADO-8.5 if s > 0 else 8.5-5.36
            w = Vano(x, 0, 2.3, 3.1, q)
            liso(p, 0, L, 0, 10.0, [w])
            arquivolta(p, w, [(0, -.5), (0, .02), (.1, .08), (.22, .08), (.26, 0)], MARFIL, E_, 0, 9)
            tim = Vano(x, 2.86, 2.3, .24, q)
            rueda(p, tim, -.22)
            rebanco(p, x-1.5)
            rebanco(p, L-x-1.5, x+1.5)
        # Estribo del rincón, que recibe el machón de la punta.
        box(p, E_, s*10.98, -5.3, 5.0, .56, 1.2, 10.0, CREMA, 0)
        box(p, K, s*10.96, -5.32, .16, .66, 1.3, .32, PIEDRA_V, 0 if p.sencilla else .015)
        columna_(p, s*10.68, -5.94, .15, Z1, .62)


def abierto(w, t):
    """El mismo vano, `t` metros más ancho por todos lados: el hueco que piden sus boceles."""
    v = Vano(w.x, w.z, 2*w.r, w.h, w.q)
    v.r, v.c, v.R = w.r+t, w.c, w.R+t
    v.tope = v.y+sqrt(v.R**2-v.c**2)
    v.cortes = (v.z, v.y, v.tope)
    return v


def ordenes_(p, w, n, paso, hondo, f=0.):
    """Boceles que entran por escalones, del lado de adentro."""
    d = hondo/n
    perfil = [(n*paso+.06, -.02), (n*paso+.06, .07), (n*paso, .1)]
    for k in range(n):
        t, y = (n-k)*paso, -d*k
        perfil += [(t-paso*.3, y+.03), (t-paso*.55, y+.03), (t-paso*.7, y-d*.3), (t-paso*.95, y-d*.4)] if not p.sencilla else [(t-paso*.9, y)]
    arquivolta(p, w, perfil+[(0, -hondo), (0, -hondo-.1), (n*paso+.06, -hondo-.1)], MARFIL, E_, f, 11)


def rueda(p, tim, f):
    """Tímpano de madera por dentro, con la rueda de vidrio encendida por el día."""
    lleno(p, tim, f, CEDRO, M)
    r = tim.r*.56
    z = tim.y+(tim.tope-tim.y)*.3
    n = 10
    p.torno('vitral', (tim.x, f+.01, z), [(r, 0), (r, .02)], 10 if p.sencilla else 24, cabeceo=90, color='#4f86d8')
    aro(p, tim.x, z, r, [(-.03, 0), (-.03, .06), (.05, .08), (.1, .03), (.1, 0)], CEDRO_O, M, f, 24)
    if p.sencilla:
        return
    for i in range(n):
        a = 2*pi*(i+.5)/n
        aro(p, tim.x+r*.76*cos(a), z+r*.76*sin(a), r*.15, [(-.01, .02), (-.01, .06), (.07, .06), (.07, .02)], CEDRO_O, M, f, 8)
        p.tubo(M, [(tim.x+r*.24*cos(a), f+.05, z+r*.24*sin(a)), (tim.x+r*.58*cos(a), f+.05, z+r*.58*sin(a))], .024, 4, color=CEDRO_O)
    aro(p, tim.x, z, r*.58, [(-.02, .02), (-.02, .07), (.05, .07), (.05, .02)], CEDRO_O, M, f, 20)


def nartex(p):
    """Paso bajo la torre: paredes con arcos ciegos, bóveda y la rueda de la puerta mayor. Origen en el centro del frente."""
    f0, f1, x = -1.45, EJES[0]+.9, 3.2
    m, b = (f0+f1)/2, (f0-f1)/2
    for giro in (0, 180):
        with en(p, 0, m, giro=giro):
            with cara(p, (x, -b), (x, b)) as L:
                w = [Vano(L*k, .9, 2.4, 2.6, .8) for k in (.27, .73)]
                liso(p, 0, L, 0, 9.2, w)
                for v in w:
                    lleno(p, v, -.16, '#dcc692', E_)
                    arquivolta(p, v, [(0, -.16), (0, .02), (.08, .08), (.16, .02), (.16, -.02)], MARFIL, E_)
                rebanco(p, L)
                for k in (0, 1):
                    columna_(p, L*k, .08, .16, 4.6, .55)
    casco(p, [(-x, f1), (x, f1), (x, f0), (-x, f0)], 4.6, (3.6, 3.6, 3.6, 3.6), (0, m), 3.8, MARFIL, clave=.45)
    q = ((2.6/1.5)**2-1)/2
    with cara(p, (x, f0), (-x, f0)) as L:
        w = Vano(L/2, 0, 3.0, 3.9, q)
        liso(p, 0, L, 0, 9.2, [w], '#dcc692')
        arquivolta(p, w, [(0, -.2), (0, .02), (.1, .08), (.22, .08), (.26, 0)], MARFIL, E_, 0, 9)
        rueda(p, Vano(L/2, 3.72, 3.0, .18, q), -.1)
    with cara(p, (-x, f1), (x, f1)) as L:
        w = Vano(L/2, 0, 3.5, 4.1, ((3.0/1.75)**2-1)/2)
        liso(p, 0, L, 0, 9.2, [w], '#dcc692')


# ------------------------------------------------------------------ cabecera
def abside(p):
    """Tres arcos alrededor del altar, con triforio, ventanas y bóveda. Origen en el centro del frente."""
    k = .3
    # Cara de adentro: el paño queda a un palmo del eje de los apoyos.
    a, b = (A, G0), (2.12, G0-2.86)
    q = [(-a[0], a[1]), (-b[0], b[1]), b, a]
    for u, v in lados(q):
        with cara(p, u, v) as L:
            arcada(p, L, L/2-.82)
            altas(p, L, ((-.55, 1.45), (.55, 1.45)))
    casco(p, q, Z2, (5.0, 5.0, 5.0, H2), (0, G0-.05), 5.6, BLANCO, clave=.7, formeros=(0, 1, 2))


def girola(p):
    """Pasillo que rodea el altar: tres tramos de bóveda, muros con vidrieras y friso dorado. Origen en el centro del frente."""
    ia, ib = (PA[0]+.35, PA[1]-.2), (PB[0]+.3, PB[1]-.2)
    for s in S:
        q = [(s*x, f) for x, f in (ia, QA, QB, ib)]
        r = hypot(QA[0]-QB[0], QA[1]-QB[1])/2
        O = (sum(x for x, _ in q)/4, sum(f for _, f in q)/4)
        casco(p, q, Z1, (H1, 4.6, H1, 4.0), O, 4.5, BLANCO, clave=.5, formeros=(1,))
        a, b = ((QB, QA) if s > 0 else ((-QA[0], QA[1]), (-QB[0], QB[1])))
        with cara(p, a, b) as L:
            ejes = [L*(1-k) if s > 0 else L*k for k in (.3, .7)]
            w = [Vano(x, VENTANA['z'], 1.7, VENTANA['y']-VENTANA['z'], ((1.95/.85)**2-1)/2) for x in ejes]
            liso(p, 0, L, 0, 10.4, w)
            for x, t in zip(ejes, (0, 4) if s > 0 else (4, 2)):
                ventana_baja(p, x, 1.7, t)
            rebanco(p, L)
            m = sorted([0]+[y for x in ejes for y in (x-1.15, x+1.15)]+[L])
            for u, v in zip(m[::2], m[1::2]):
                friso_oro(p, u, v, 5.1)
            columna_(p, L/2, .1, .15, Z1, .5)
    q = [(-ib[0], ib[1]), ib, QB, (-QB[0], QB[1])]
    casco(p, q, Z1, (4.0, H1, 4.3, H1), (0, (ib[1]+QB[1])/2), 4.5, BLANCO, True, clave=.5, formeros=(2,))
    for s in S:
        # Haz que recibe la boca de la capilla del fondo.
        for u, v, r in ((QB[0]+.05, QB[1]+.1, .2), (QB[0]-.28, QB[1]-.12, .13), (QB[0]+.42, QB[1]+.42, .12)):
            columna_(p, s*u, v, r, Z1, .62)


def virgen(p):
    """Capilla de la Virgen: bóveda azul sembrada de estrellas, nervios de hojas, gradas con baranda y altar con su nicho de luz. Origen en el centro del frente."""
    fino, z = not p.sencilla, GRADA
    x, f0, fm = QB[0], QB[1], QB[1]-3.7
    arco(p, (-x, f0-.1), (x, f0-.1), Z1, 4.3)
    casco(p, [(-x, fm), (x, fm), (x, f0-.4), (-x, f0-.4)], Z1, (4.3, 3.9, 4.3, 3.9), (0, (fm+f0-.4)/2), 4.4, AZUL_V, True, (7, 4), .42, formeros=(1, 3))
    arco(p, (-x, fm), (x, fm), Z1, 4.3)
    q = [(-x, fm-.1)]+[(-u, v) for u, v in FONDO[:2]]+[(FONDO[1][0], FONDO[1][1]), FONDO[0], (x, fm-.1)]
    r = [hypot(b[0]-a[0], b[1]-a[1])/2 for a, b in lados(q)]
    casco(p, q, Z1, [min(4., max(2.6, k*2.0)) for k in r]+[4.3], (0, fm-1.6), 4.4, AZUL_V, True, (5, 4), .42)
    # Muros: el largo lleva una ventana de vidrios azules.
    for s in S:
        a, b = ((x, FONDO[0][1]), (x, f0)) if s > 0 else ((-x, f0), (-x, FONDO[0][1]))
        with cara(p, a, b) as L:
            u = lambda v: L-v if s > 0 else v
            w = [Vano(u(c), 2.3+.3, 1.7, 2.15, ((1.95/.85)**2-1)/2) for c in (1.85, 4.75)]
            liso(p, 0, L, 0, 10.0, w)
            for v in w:
                vitral(p, v, -.16, True, 3, .34, ('#2f6fd0', '#5fb0e8', '#2546a4', '#8fd0ee', '#3f8fd8'))
                arquivolta(p, v, [(0, -.2), (0, -.05), (.1, .02), (.16, .08), (.24, .06), (.28, 0), (.28, -.03)], MARFIL, E_, 0, 9)
            for a_, b_ in ((.0, .85), (2.85, 3.75), (5.75, L)):
                friso_oro(p, *sorted((u(a_), u(b_))), 5.1)
            columna_(p, u(3.4), .1, .17, Z1, .62, z)
            columna_(p, u(3.05), .06, .1, Z1, .62, z, 6)
            columna_(p, u(3.75), .06, .1, Z1, .62, z, 6)
    for a, b in lados([FONDO[3], FONDO[2], FONDO[1], FONDO[0]]):
        with cara(p, a, b) as L:
            liso(p, 0, L, 0, 9.8)
            friso_oro(p, 0, L, 5.1)
            columna_(p, 0, .06, .13, Z1, .5, z)
            columna_(p, L, .06, .13, Z1, .5, z)
    # Gradas.
    for i in range(4):
        box(p, K, 0, f0-.55-.36*i-.6, .15*i+.075, 3.6, 1.2, .15, '#cdbf9f', 0 if p.sencilla else .012)
    for s in S:
        box(p, K, s*2.0, f0-1.2, .36, .22, 1.75, .74, PIEDRA_V, .015)
        # Baranda que baja con los escalones y cierra hacia el muro.
        a, b, c = (s*2.0, f0-.35), (s*2.0, f0-1.95), (s*3.2, f0-1.95)
        for (u, zu), (v, zv) in (((a, .72), (b, .72)), ((b, z), (c, z))):
            L = hypot(v[0]-u[0], v[1]-u[1])
            p.tubo(M, [(u[0], u[1], zu+.92), (v[0], v[1], zv+.92)], .045, 6, color=CEDRO)
            n = round(L/.14)
            for i in range(n+1):
                k = i/n
                X, F, Z = u[0]+(v[0]-u[0])*k, u[1]+(v[1]-u[1])*k, zu+(zv-zu)*k
                if fino or i % 4 == 0:
                    p.tubo(I, [(X, F, Z), (X, F, Z+.9)], .012, 4, color=HIERRO)
    altar_virgen(p, 0, FONDO[1][1]+.1, z)


def altar_virgen(p, x, f, z):
    """Nicho azul entre arcos dorados con la Virgen de blanco, su peana, la mesa y los floreros."""
    fino = not p.sencilla
    with en(p, x, f, z):
        w = Vano(0, 1.35, 1.7, 2.0, 1.3)
        lleno(p, w, .06, '#2f5fc0', L_)
        for k, (t, d) in enumerate(((.0, .5), (.3, .4), (.6, .3))):
            arquivolta(p, w, [(t, .0), (t, d), (t+.1, d+.07), (t+.2, d), (t+.3, d-.06), (t+.3, .0)], MARFIL, E_, 0, 12)
            if fino:
                b = w.borde(t+.12, 16)
                for (u, v), (u2, v2) in zip(b, b[1:]):
                    l = hypot(u2-u, v2-v)
                    for j in range(max(1, round(l/.17))):
                        q = (j+.5)/max(1, round(l/.17))
                        p.torno('luz' if k == 0 and j % 2 else L_, (u+(u2-u)*q, d+.05, v+(v2-v)*q), [(.055, 0), (.04, .045), (.001, .06)], 6, cabeceo=90, color='#ffe9b8' if k == 0 and j % 2 else DORADO)
            else:
                arquivolta(p, w, [(t+.06, d), (t+.06, d+.1), (t+.18, d+.1), (t+.18, d)], DORADO, L_, 0, 6)
        # Hojas que coronan el conjunto.
        if fino:
            for i, (u, v) in enumerate(w.borde(1.05, 14, False)):
                hoja(p, u, .22, v-.1, (0, 1), .3, .36, .16, DORADO, L_, False)
        box(p, K, 0, .5, .5, 3.4, .95, 1.0, BLANCO, .02)
        box(p, K, 0, .5, 1.05, 3.6, 1.1, .1, MARFIL, .02)
        box(p, L_, 0, .55, 1.11, 3.3, 1.06, .02, '#fbf8f0', 0)
        if fino:
            for i in range(7):
                q = Vano(-1.35+.45*i, .2, .32, .4, .6)
                arquivolta(p, q, [(0, .96), (0, 1.02), (.05, 1.02), (.06, .96)], DORADO, L_, n=4)
        p.torno(L_, (0, .36, 1.1), [(.34, 0), (.36, .06), (.24, .14), (.22, .34), (.34, .46), (.34, .54)], 8, giro=22.5, color=DORADO)
        with en(p, 0, .34, 1.62, escala=.98):
            figura_virgen(p, '#f4f0e4')
            for s in S:
                p.tubo(L_, [(s*.02, .2, 1.32), (s*.05, .24, 1.05), (s*.07, .27, .72)], [.045, .04, .05], 6, color='#5f93d8')
        # Aureola.
        aro(p, 0, 3.35, .3, [(-.02, .2), (-.02, .24), (.02, .24), (.02, .2)], DORADO, L_, 0, 20)
        if fino:
            for i in range(12):
                g = 2*pi*i/12
                p.torno('luz', (.32*cos(g), .24, 3.35+.32*sin(g)), [(.025, 0), (.001, .03)], 5, cabeceo=90, color='#fff1c8')
        for s in S:
            florero(p, s*1.05, .5, 1.1, 1.5, '#f6f1e6', 1 if s > 0 else 4)
            cirio(p, s*.62, .7, 1.1, .45, .4)
            cirio(p, s*1.5, .7, 1.1, .45, .4)


# ------------------------------------------------------------------ presbiterio
def curva_(r, x, n):
    """Arco de la grada de radio `r` centrado detrás del altar, de -x a x."""
    g = asin_(x/r)
    return [(r*sin(-g+2*g*i/n), PC+r*cos(-g+2*g*i/n)) for i in range(n+1)]


def asin_(v):
    return atan2(v, sqrt(max(1e-9, 1-v*v)))


PC, RADIOS, PX = G0+1.2, (7.2, 6.84, 6.48, 6.12), 4.72


def presbiterio(p):
    """Gradas curvas de piedra y piso del altar, hasta los apoyos del ábside. Origen en el centro del frente."""
    n = 8 if p.sencilla else 24
    atras = [(PX, G0+.1), (2.2, G0-2.9), (-2.2, G0-2.9), (-PX, G0+.1)]
    for i, r in enumerate(RADIOS):
        z, b = .15*(i+1), curva_(r, PX, n)
        k = len(b)
        p.malla(K, [(x, f, z) for x, f in b]+[(x, f, z-.17) for x, f in b], [(j, j+1, k+j+1, k+j) for j in range(k-1)], color='#cbbd9d')
        hacia(p, 0, 30, z)
        q = b+(atras if i == 3 else curva_(r-.6, PX, n)[::-1])
        if i == 3:
            p.malla(K, [(x, f, z) for x, f in q], [tuple(range(len(q)))], color='#d8caa8')
        else:
            p.malla(K, [(x, f, z) for x, f in q], [(j, j+1, 2*k-2-j, 2*k-1-j) for j in range(k-1)], color='#d3c5a3')
        hacia(p, 0, 0, 99)
    # Cantos hacia las naves laterales y la girola.
    c = curva_(RADIOS[3], PX, n)
    borde = [c[-1]]+atras+[c[0]]
    for a, b in lados(borde):
        l = hypot(b[0]-a[0], b[1]-a[1])
        p.malla(K, [(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], GRADA), (a[0], a[1], GRADA)], [(0, 1, 2, 3)], color='#cbbd9d')
        hacia(p, (a[0]+b[0])*9, G0-3+(a[1]+b[1]-2*G0+6)*9, .3)
    # Tapetes.
    box(p, 'tela', 0, G0+3.55, GRADA+.012, 2.7, 1.5, .02, '#9c2430', 0)
    box(p, 'tela', 0, G0-1.1, GRADA+.012, 2.2, 1.7, .02, '#9c2430', 0)


def baranda(p, pts, z=0., cerrar=True):
    """Comulgatorio de hierro: barrotes, encaje de arquitos y pasamano de cedro."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = hypot(x1-x0, y1-y0)
        with en(p, x0, y0, z, giro=degrees(atan2(-(y1-y0), x1-x0))):
            box(p, M, L/2, 0, .97, L+.03, .11, .07, CEDRO, 0 if p.sencilla else .012)
            box(p, I, L/2, 0, .1, L, .03, .03, HIERRO, 0)
            if p.sencilla:
                box(p, I, L/2, 0, .84, L, .02, .2, '#4a463f', 0)
                cajitas(p, I, [(L*(i+.5)/3, 0, .5, .03, .03, .9) for i in range(3)], HIERRO)
                continue
            n = max(1, round(L/.15))
            w = L/n
            cajitas(p, I, [(w*(i+.5), 0, .52, .02, .02, .86) for i in range(n)], HIERRO)
            arquillos(p, L, .74, .18, w, -.01, .025, '#6d6a5c')
            box(p, I, 0, 0, .48, .045, .045, .96, HIERRO, 0)


def comulgatorio(p):
    """Baranda curva delante del altar, con paso al centro, y las que cierran los arcos de los lados."""
    n = 5 if p.sencilla else 10
    b = curva_(7.75, 4.55, 2*n)
    izq, der = [q for q in b if q[0] < -.85], [q for q in b if q[0] > .85]
    baranda(p, izq)
    baranda(p, der)
    for s in S:
        baranda(p, [(s*(PX+.06), G0+1.0), (s*(PX+.06), G0+4.6)], GRADA)
        baranda(p, [(s*4.05, G0-1.0), (s*3.0, G0-2.15)], GRADA)
    baranda(p, [(-1.3, G0-2.95), (1.3, G0-2.95)], GRADA)


def altar(p):
    """Mesa de mármol con siete figuras en relieve y su mantel de encaje. Mira a +f."""
    fino = not p.sencilla
    box(p, K, 0, 0, .06, 3.0, 1.1, .12, '#cfc6b4', .015)
    box(p, K, 0, 0, .5, 2.7, .8, .78, '#c9bfab', .01)
    box(p, K, 0, 0, .93, 3.0, 1.0, .1, '#ddd5c4', .015)
    box(p, L_, 0, 0, .99, 3.3, 1.14, .035, '#fbf8f0', .01)
    for s in S:
        box(p, L_, s*1.66, 0, .62, .03, 1.14, .74, '#fbf8f0', 0)
    box(p, L_, 0, .575, .93, 3.3, .02, .13, '#f1ecdf', 0)
    if fino:
        cajitas(p, L_, [(-1.62+.09*i, .578, .85, .05, .015, .05) for i in range(37)], '#fbf8f0')
        for i in range(7):
            x = -1.14+.38*i
            q = Vano(x, .18, .3, .5, .6)
            arquivolta(p, q, [(0, .4), (0, .44), (.03, .44), (.035, .4)], '#ddd5c4', n=4)

        def siete(b):
            from tallas import bola, tramo
            for i in range(7):
                x, k = -1.14+.38*i, 1 if i % 2 else -1
                tallas.tunica(b, [(x, .42, .6, .055, .04), (x, .43, .5, .07, .045), (x+.008*k, .43, .36, .062, .045), (x, .43, .18, .095, .055)], 7, .007, 30, i)
                bola(b, (x+.008*k, .43, .665), (.036, .036, .045))
                bola(b, (x+.008*k, .418, .675), (.046, .038, .046))
                for t in S:
                    tramo(b, (x+t*.062, .43, .58), (x+t*.07, .46, .47), .022, .02)
                    tramo(b, (x+t*.07, .46, .47), (x+.012*k, .485, .5+.02*t*k), .019, .014)
        tallas.talla(p, 'siete_lourdes', [siete], '#ddd4c2', K, grano=.0085, caras=5200, lejos=300, suave=1)
        p.torno(L_, (0, .1, 1.0), [(.1, 0), (.03, .03), (.03, .12), (.09, .2), (.1, .3)], 10, color=DORADO)
        p.placa(L_, (.5, .0, 1.02), [(-.2, 0), (.2, 0), (.18, .28), (-.18, .28)], .03, cabeceo=-35, bisel=0, color='#f3ead2')
    for s in S:
        cirio(p, s*1.3, .1, 1.0, .42, .36)


def ambon(p):
    """Atril de piedra blanca con micrófono. Mira a +f."""
    box(p, K, 0, 0, .08, .8, .62, .16, '#ddd5c4', .02)
    box(p, K, 0, 0, .62, .5, .38, .96, BLANCO, .02)
    box(p, K, 0, .02, 1.14, .74, .54, .1, BLANCO, .02, cabeceo=-14)
    if not p.sencilla:
        q = Vano(0, .3, .3, .42, .6)
        arquivolta(p, q, [(0, .18), (0, .22), (.04, .22), (.05, .18)], DORADO, L_, n=5)
        p.tubo(I, [(.2, .0, 1.18), (.22, -.05, 1.4), (.14, -.12, 1.5)], .01, 5, color=HIERRO)
        p.torno(I, (.14, -.12, 1.48), [(.018, 0), (.022, .03), (.012, .07)], 6, color=HIERRO)


def sede(p):
    """Silla blanca de respaldo en punta, con dos bancas al lado y biombo calado. Mira a +f."""
    c = '#f4efe3'
    for x, w, h in ((0, .8, .46), (-1.0, .7, .42), (1.0, .7, .42)):
        box(p, M, x, 0, h, w, .55, .08, c, .015)
        for s in S:
            box(p, M, x+s*(w/2-.05), 0, h/2, .08, .5, h, c, .01)
        box(p, 'tela', x, 0, h+.07, w-.12, .48, .08, '#b3242f', .02)
    p.placa(M, (0, -.3, .4), [(-.4, 0), (.4, 0), (.4, .7), (.22, 1.05), (0, 1.4), (-.22, 1.05), (-.4, .7)], .08, bisel=.015, color=c)
    if not p.sencilla:
        box(p, L_, 0, -.2, 1.15, .07, .03, .34, '#b3242f', 0)
        box(p, L_, 0, -.2, 1.2, .24, .03, .07, '#b3242f', 0)
        for s in S:
            for i in range(4):
                x = s*(.75+.32*i)
                with en(p, x, -.75, 0):
                    p.placa(M, (0, 0, 0), [(-.14, 0), (.14, 0), (.14, 1.35), (0, 1.62), (-.14, 1.35)], .05, bisel=0, color=c)
                    p.placa(E_, (0, .055, .2), [(-.09, 0), (.09, 0), (.09, .5), (-.09, .5)], .01, bisel=0, color='#c98a7a')
                    lleno(p, Vano(0, .85, .16, .35, .7), .056, '#8a7a60')


def conopeo(p):
    """Sombrilla de gajos rojos y ocres sobre su trípode, insignia de las basílicas."""
    r0, r1, z0, z1, n = .82, .06, 1.75, 3.3, 12
    pts = [(r*cos(2*pi*i/n), r*sin(2*pi*i/n), z) for r, z in ((r0, z0), (r1, z1)) for i in range(n)]
    p.malla('tela', pts, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], color=[hexa('#b3242f' if i % 2 else '#b98a34') for i in range(n)], suave=10)
    me, o = p.partes[-1][0], p.marco @ Vector((0, 0, 2))
    for q in me.polygons:
        if (q.center-o).to_2d().dot(q.normal.to_2d()) < 0:
            q.flip()
    for i in range(n):
        g = 2*pi*(i+.5)/n
        with en(p, r0*.97*sin(g), r0*.97*cos(g), 0, giro=degrees(g)):
            c = '#b3242f' if i % 2 else '#b98a34'
            p.placa('tela', (0, -.01, z0), [(-.2, 0), (-.2, -.34), (-.1, -.46), (.1, -.46), (.2, -.34), (.2, 0)], .02, bisel=0, color=c)
            if not p.sencilla:
                p.torno(L_, (0, .012, z0-.22), [(.07, 0), (.05, .012), (.001, .015)], 8, cabeceo=90, color=DORADO)
                p.torno(L_, (.21, .0, z0-.3), [(.02, 0), (.03, .1), (.012, .16)], 6, color=DORADO)
    p.tubo(I, [(0, 0, .5), (0, 0, z1+.1)], .025, 6, color=HIERRO)
    p.torno(L_, (0, 0, z1), [(.09, 0), (.05, .1), (.1, .2), (.08, .3), (.02, .36), (.02, .6)], 10, color=DORADO)
    p.torno(M, (0, 0, .5), [(.26, 0), (.28, .03), (.26, .06)], 14, color=HIERRO)
    for i in range(4):
        g = pi/2*i+pi/4
        p.tubo(M, [(.18*cos(g), .18*sin(g), .5), (.22*cos(g), .22*sin(g), .3), (.36*cos(g), .36*sin(g), .02)], [.04, .035, .04], 6, color=HIERRO)


def cristo(p):
    """Cruz de madera con puntas trebolladas que cuelga sobre el altar. Origen en el pie; mira a +f."""
    c = '#6b3a24'
    box(p, M, 0, 0, 1.6, .2, .1, 3.2, c, .01)
    box(p, M, 0, 0, 2.25, 2.1, .1, .2, c, .01)
    for x, z in ((0, .05), (0, 3.2), (-1.1, 2.25), (1.1, 2.25)):
        for g in range(3):
            a = pi/2+2*pi*g/3
            p.torno(M, (x+.1*cos(a), -.05, z+.1*sin(a)), [(.12, 0), (.12, .1)], 10, cabeceo=90, color=c)
            if not p.sencilla:
                aro(p, x+.1*cos(a), z+.1*sin(a), .1, [(0, .05), (0, .07), (.025, .07), (.025, .05)], DORADO, L_, 0, 10)

    def cuerpo(b):
        from tallas import bola, tramo
        tramo(b, (0, .12, 1.3), (0, .12, 1.95), .13, .17)
        for s in S:
            tramo(b, (s*.14, .12, 2.02), (s*.52, .1, 2.16), .062, .05)
            tramo(b, (s*.52, .1, 2.16), (s*.9, .08, 2.27), .05, .035)
            tramo(b, (s*.07, .12, 1.28), (s*.06, .2, .82), .085, .062)
            tramo(b, (s*.06, .2, .82), (s*.02, .1, .4), .06, .036)
        tramo(b, (0, .12, 2.0), (.03, .16, 2.16), .055, .05)

    def paño(b):
        tallas.tunica(b, [(0, .13, 1.4, .15, .13), (0, .14, 1.25, .17, .15), (.02, .15, 1.02, .16, .14)], 7, .02)
    tallas.talla(p, 'cristo_lourdes', [cuerpo, paño, lambda b: tallas.cabeza(b, (.05, .19, 2.27), .1, barba=True), lambda b: tallas.melena(b, (.05, .18, 2.28), .104)], ['#d9ab80', '#f1ead8', '#d9ab80', '#3a251b'], L_, grano=.016, caras=2600, lejos=220, suave=2)
    for s in S:
        p.tubo(I, [(s*.9, 0, 2.34), (s*.5, 0, 9.0)], .008, 4, color=HIERRO)


def ramo(p):
    """Arreglo grande de flores blancas y amarillas sobre su base de bronce."""
    r = Random(3)
    for a in range(4):
        g = pi/4+pi/2*a
        p.tubo(L_, [(.2*cos(g), .2*sin(g), 0), (.18*cos(g), .18*sin(g), .95)], .018, 5, color=DORADO)
    box(p, L_, 0, 0, .96, .42, .42, .04, DORADO, 0)
    box(p, L_, 0, 0, .18, .32, .32, .03, DORADO, 0)
    p.torno(L_, (0, 0, .97), [(.1, 0), (.16, .1), (.13, .22)], 10, color=BRONCE)
    if p.sencilla:
        p.torno('hoja', (0, 0, 1.15), [(.1, 0), (.42, .3), (.3, .6), (.001, .8)], 7, color='#7a9a4a')
        return
    p.torno('hoja', (0, 0, 1.2), [(.04, 0), (.2, .1), (.31, .3), (.3, .5), (.18, .7), (.001, .78)], 11, color='#56743a')
    for i in range(54):
        # Flores en racimo, cada una con su corola abierta hacia afuera.
        h = 1-2*(i+r.random())/54*.82
        g = i*2.399+r.uniform(-.3, .3)
        d = .36*sqrt(max(0, 1-h*h))*r.uniform(.9, 1.1)
        q, k = Vector((d*cos(g), d*sin(g), 1.62+.42*h)), r.uniform(.055, .1)
        n = Vector((cos(g)*sqrt(max(0, 1-h*h)), sin(g)*sqrt(max(0, 1-h*h)), h+.15)).normalized()
        u = n.cross(Vector((.3, .1, 1))).normalized()
        v = n.cross(u)
        aro_ = lambda t, z, m: [tuple(q+(u*cos(pi*j/5+i)+v*sin(pi*j/5+i))*k*t*(1 if j % 2 else m)+n*k*z) for j in range(10)]
        pts = aro_(.4, -.35, 1)+aro_(1.25, .2, .5)+aro_(.42, .3, .8)+[tuple(q+n*k*.6)]
        c = hexa(r.choice(('#f7f3e6', '#f2d254', '#fbf9f0', '#f3c9c4', '#fbf9f0', '#f0e2b4')))
        p.malla('tela', pts, [(e*10+j, e*10+(j+1) % 10, e*10+10+(j+1) % 10, e*10+10+j) for e in range(2) for j in range(10)]+[(20+j, 20+(j+1) % 10, 30) for j in range(10)], color=c, suave=50)
        me = p.partes[-1][0]
        o = p.marco @ q
        for w in me.polygons:
            if (w.center-o).dot(w.normal) < 0:
                w.flip()
    for i in range(34):
        # Hojas delgadas que caen por los lados.
        g, l = i*2.399, r.uniform(.34, .62)
        z = r.uniform(1.2, 1.5)
        t, w = Vector((cos(g), sin(g), 0)), Vector((-sin(g), cos(g), 0))*r.uniform(.02, .032)
        a, b, c = Vector((0, 0, z))+t*.1, Vector((0, 0, z+l*.34))+t*l*.62, Vector((0, 0, z+l*r.uniform(-.25, .3)))+t*l
        p.malla('hoja', [tuple(a), tuple(b+w), tuple(c), tuple(b-w), tuple(b+Vector((0, 0, .02)))], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], color=r.choice(('#5f7f3a', '#4d6f34', '#7c9446')))


# ------------------------------------------------------------------ muebles y lámparas
def banca(p):
    banca_(p, 3.5, '#e8a67c', '#c98660', '#9a2f34', .7)


def confesionario(p):
    """Confesionario de cedro con tres gabletes y pináculos. Mira a +f; origen contra el muro."""
    fino = not p.sencilla
    box(p, M, 0, .55, .08, 2.9, 1.1, .16, CEDRO_O, .02)
    box(p, M, 0, .06, 1.35, 2.7, .1, 2.4, CEDRO_O, 0)
    for x in (-1.32, -.5, .5, 1.32):
        box(p, M, x, .52, 1.35, .12, .95, 2.4, CEDRO, .01)
        box(p, M, x, 1.0, 2.75, .14, .14, .5, CEDRO, .01)
        sweep(p, [[(x+k*a, 1.0+k*b, z) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for k, z in ((.11, 2.98), (.01, 3.45))], CEDRO, (), M)
    box(p, M, 0, .55, 2.55, 2.9, 1.06, .12, CEDRO, .02)
    box(p, M, 0, .95, .62, .92, .07, .95, CEDRO, .01)
    p.malla('tela', [(-.44+.88*i/10, .9+.03*(-1)**i, z) for z in (1.1, 2.48) for i in range(11)], [(i, i+1, 12+i, 11+i) for i in range(10)], color='#5d2130')
    _afuera(p)
    for x, w, h in ((-.91, .84, .8), (0, 1.0, 1.15), (.91, .84, .8)):
        p.placa(M, (x, .98, 2.6), [(-w/2, 0), (w/2, 0), (0, h)], .06, bisel=.01, color=CEDRO)
        if fino:
            aro(p, x, 2.6+h*.36, .13, [(0, 1.04), (0, 1.08), (.03, 1.08), (.03, 1.04)], DORADO, L_, 0, 12)
            q = Vano(x, .28 if x == 0 else 1.0, .5, .42, .6)
            if x == 0:
                arquivolta(p, q, [(0, .98), (0, 1.02), (.05, 1.02), (.06, .98)], '#9c5236', M, n=5)
    cruz_m(p, 0, 1.0, 3.72, .34)
    for s in S:
        box(p, M, s*.91, .62, .3, .74, .5, .07, CEDRO, .01)
        box(p, 'tela', s*.91, .7, .36, .66, .34, .07, '#8a2a34', .02)


def cruz_m(p, x, f, z, h):
    box(p, L_, x, f, z+h/2, h*.14, .04, h, DORADO, 0)
    box(p, L_, x, f, z+h*.66, h*.6, .04, h*.14, DORADO, 0)


def viacrucis(tema):
    def hacer(p):
        """Estación del viacrucis: cuadro pintado en un templete de cedro. Mira a +f."""
        box(p, M, 0, .05, 0, .62, .12, .1, CEDRO, .01)
        box(p, L_, 0, .115, 0, .46, .01, .06, DORADO, 0)
        for s in S:
            p.torno(M, (s*.27, .08, .05), [(.045, 0), (.03, .06), (.03, .58), (.05, .66)], 8, color=CEDRO)
            sweep(p, [[(s*.27+k*a, .08+k*b, z) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for k, z in ((.045, .7), (.005, .92))], CEDRO, (), M)
        p.placa(M, (0, .03, .68), [(-.33, 0), (.33, 0), (0, .4)], .08, bisel=.01, color=CEDRO)
        cruz_m(p, 0, .07, 1.06, .16)
        w = Vano(0, .07, .44, .34, .6)
        fresco(p, w, .03, lambda u, v: mezcla('#c9b98a', '#5f7f94', v), 6)
        d = Pintura(0, .07)
        r = Random(tema)
        d.mancha([(-.22, 0), (-.22, .12), (0, .16), (.22, .1), (.22, 0)], '#6b5a3c')
        if not p.sencilla:
            persona(d, -.03, .02, .44, '#a8343c' if tema % 2 else '#efe6d2', '#d9c9a4', velo=False, manos=False)
            persona(d, .13, .02, .38, ('#4a6a94', '#5f7a3a', '#8a5a34')[tema % 3], '#7a6a4a', velo=tema % 2 == 0, halo=False, manos=False)
            d.mancha([(-.2, .2), (-.17, .17), (.12, .42), (.09, .45)], '#5a3a22', recto=True)
        d.pintar(p, .04, w, .0012)
        arquivolta(p, w, [(0, .02), (0, .07), (.02, .075), (.03, .02)], DORADO, L_, 0, 6)
    return hacer


def arana(p):
    """Araña de cristal de tres pisos. Origen en el gancho: cuelga hacia abajo."""
    fino = not p.sencilla
    p.tubo(I, [(0, 0, 0), (0, 0, -4.4)], .015, 5, color=HIERRO)
    p.torno('luz', (0, 0, -6.55), [(.03, 0), (.12, .08), (.28, .3), (.3, .42), (.12, .55), (.08, .9), (.17, 1.05), (.07, 1.2), (.06, 1.6), (.12, 1.75), (.03, 2.1)], 8 if p.sencilla else 14, color='#f3ead6')
    for r, z, n in ((1.05, -6.2, 12), (.76, -5.5, 9), (.44, -4.95, 6)):
        for i in range(n if fino else max(3, n//3)):
            g = 2*pi*i/(n if fino else max(3, n//3))
            u, v = cos(g), sin(g)
            if fino:
                p.tubo('luz', [(u*.1, v*.1, z), (u*r*.45, v*r*.45, z-.16), (u*r*.85, v*r*.85, z-.08), (u*r, v*r, z+.1)], .016, 4, color='#e9e2d2')
                p.torno('luz', (u*r, v*r, z+.1), [(.02, 0), (.07, .03), (.03, .06)], 6, color='#f3ead6')
                p.torno('luz', (u*r*.72, v*r*.72, z-.42), [(.002, 0), (.022, .05), (.002, .26)], 4, color='#dfe6ee')
            p.torno('luz', (u*r, v*r, z+.15), [(.03, 0), (.075, .06), (.08, .13), (.04, .2), (.002, .23)], 5 if p.sencilla else 7, color='#fff4dc')


def lampara(p):
    """Racimo de seis globos de vidrio. Origen en el gancho."""
    p.tubo(I, [(0, 0, 0), (0, 0, -1.7)], .012, 5, color=HIERRO)
    p.torno(L_, (0, 0, -2.0), [(.03, 0), (.09, .06), (.06, .16), (.03, .3)], 8, color=DORADO)
    n = 3 if p.sencilla else 6
    for i in range(n):
        g = 2*pi*i/n
        u, v = cos(g), sin(g)
        if not p.sencilla:
            p.tubo(L_, [(u*.04, v*.04, -1.9), (u*.24, v*.24, -1.82), (u*.34, v*.34, -1.94)], .012, 4, color=DORADO)
        p.torno('luz', (u*.34, v*.34, -2.14), [(.002, 0), (.075, .05), (.09, .11), (.05, .18), (.03, .2)], 6 if p.sencilla else 9, color='#fff1d6')


def pila(p):
    """Pila de agua bendita: concha de mármol sobre una columnilla."""
    p.torno(K, (0, 0, 0), [(.24, 0), (.24, .08), (.12, .16), (.09, .5), (.12, .72), (.3, .86), (.36, .98), (.33, 1.0), (.26, .93), (.001, .9)], 8 if p.sencilla else 18, color='#e2dac8')
    p.torno('agua', (0, 0, .95), [(.27, 0), (.001, .003)], 12, color='#a9c0c4')


INTERIOR = dict(nave=nave, fajon=fajon, pilar=pilar, media=media, lateral_arco=lateral_arco, lateral_a=lateral(0), lateral_b=lateral(2), lateral_c=lateral(4), lateral_t=lateral(1, False, True), lateral_boca=lateral(None, True), capilla=capilla, pies=pies, nartex=nartex,
                abside=abside, girola=girola, virgen=virgen, presbiterio=presbiterio, comulgatorio=comulgatorio, altar=altar, ambon=ambon, sede=sede, conopeo=conopeo, cristo=cristo, ramo=ramo, banca=banca, confesionario=confesionario,
                estacion_a=viacrucis(1), estacion_b=viacrucis(2), estacion_c=viacrucis(3), arana=arana, lampara=lampara, pila=pila)
