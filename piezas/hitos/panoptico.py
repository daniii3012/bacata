"""El Museo Nacional: la antigua cárcel en cruz, con su rotonda al centro y tres pisos de bóvedas, celdas y salas.

El edificio se arma por tramos de 4,2 m. En cada tramo `f` corre del centro de la cruz hacia afuera, `x` va de muro a muro y `z` sube desde el primer piso.
Es una versión propia del Panóptico: la cruz, los muros gruesos de piedra y ladrillo, el portal con sus columnas y los patios.
"""
from math import cos, hypot, pi, sin, sqrt, tan
from random import Random

from albanil import CAL, caballete, contorno, faldon, tapia
from cantera import _frente, columna, corrida, gola, silleria
from quinta import letrero
from sitio import *

NAME, PREFIX, PITCH = 'panoptico', 'mun_', (40, 40)
PESO = 40_000_000
Q, N_, VIEJO, COCIDO = 'liso', 'estuco', 'panete', 'juego26'
LARGO, A, G, N1, N2, ALERO, CUMBRE = 4.2, 8.2, .9, 6.0, 10.6, 15.1, 19.3
R0, CHAFLAN = 10.5, 18.7/sqrt(2)
TOSCA, PESOS_T = ('#b9a88a', '#a8967a', '#c6b698', '#978468', '#b3a07e', '#cbbda2', '#8c7c66'), (6, 6, 5, 3, 5, 3, 2)
CLARA, PESOS_C = ('#dccdae', '#d1c09e', '#e3d6ba', '#c7b591', '#d8c6a2'), (6, 5, 4, 3, 5)
LADRI = ('#b0634a', '#a4573f', '#bd7357', '#96503b', '#b86a4d')
FIERRO, OSCURO, MADERO, TABLA_ = '#23262b', '#4a3526', '#7a5233', ('#a9774a', '#9a6a40', '#b58355', '#8d6039')
CAL_, BLANCO, CRISTAL, ORO = '#efe8da', '#f5f0e6', '#cfdde2', '#c99a3e'
LUZ_ = '#ffd9a0'
BOVEDA, ARCO, DIA = '#bda38d', '#cf9c80', '#eef3f2'
VANOS = [(0, 1.9, 1.5, 2.4, True), (0, 7.5, .95, 1.75, True), (0, 11.9, 1.5, 2.3, True)]
LIMITES = dict(crujia=(12000, 1450), testero=(18000, 2250), fachada=(38000, 5200), tambor=(40000, 5900), rotonda=(30000, 5700), nave0=(9000, 900), nave1=(9000, 700), nave2=(7000, 600), escalera=(18000, 3000),
               cerca=(5000, 260), garita=(7000, 700), reja=(4000, 400))
SIN_PISO = ('crujia', 'testero', 'fachada', 'tambor', 'rotonda', 'nave1', 'nave2', 'escalera', 'cerca', 'garita')
ALCANCE = dict(crujia=1.1, testero=1.1, fachada=1.2, tambor=1.2, rotonda=1.2, nave0=1, nave1=.9, nave2=.9, escalera=1.2)


def ladrillos(p, x, z, w, h, arco, f=.0, ancho=.3, sale=.05, jamba=True):
    """Cerco de ladrillo de un vano: dovelas arriba y dientes a los lados."""
    if p.sencilla:
        b = contorno(x, z, w, h, arco, 0, 6), contorno(x, z, w, h, arco, ancho, 6)
        n = len(b[0])
        p.malla(K, [(u, f+sale, v) for q in b for u, v in q], [(i, i+1, n+i+1, n+i) for i in range(n-1)], color=LADRI[0])
        _frente(p)
        return
    a, y = w/2, z+h-w/2 if arco else z+h
    if arco:
        n = max(9, round(pi*(a+ancho/2)/.15) | 1)
        for i in range(n):
            t = pi*(i+.5)/n
            p.caja(K, (x-cos(t)*(a+ancho/2), f+sale/2-.02, y+sin(t)*(a+ancho/2)), (ancho, sale+.04, pi*(a+ancho/2)/n-.014), ladeo=-(180-t*180/pi), color=LADRI[i*3 % 5], bisel=0)
    else:
        n = round((w+.4)/.13)
        for i in range(n):
            box(p, K, x-(w+.4)/2+(w+.4)*(i+.5)/n, f+sale/2-.02, y+ancho/2, (w+.4)/n-.012, sale+.04, ancho, LADRI[i*3 % 5], 0)
    if jamba:
        m = max(2, round((y-z)/.3))
        for s in S:
            for i in range(m):
                d = ancho if i % 2 else ancho*.66
                box(p, K, x+s*(a+d/2), f+sale/2-.02, z+(y-z)*(i+.5)/m, d, sale+.04, (y-z)/m-.014, LADRI[(i*2+(s > 0)) % 5], 0)
    box(p, K, x, f+.06, z-.07, w+ancho*1.5, .2, .14, '#a8977a', .01)


def hueco(p, x, z, w, h, arco, hondo=.42, barras=True):
    """Lo que tapa el vano: marco de madera, vidrio y barrotes."""
    b = contorno(x, z, w, h, arco, -.02, 8)
    n = len(b)
    p.malla(Q if p.sencilla else V, [(u, -hondo, v) for u, v in b], [tuple(range(n))], **(dict(color='#565c5f') if p.sencilla else {}))
    me = p.partes[-1][0]
    for i, l in enumerate(me.loops):
        u, _, v = me.vertices[l.vertex_index].co
        me.uv_layers[0].data[i].uv = (.5+(u-x)/w, (v-z)/h)
    _frente(p)
    # Desde adentro el vidrio se ve claro: es el día que entra.
    p.malla('vitral', [(u, -hondo-.03, v) for u, v in b], [tuple(range(n))], color=DIA)
    _frente(p, 1)
    if p.sencilla:
        return
    for d in (-hondo+.02, -hondo-.05):
        box(p, M, x, d, z+h*.5, .05, .04, h-.04, OSCURO, 0)
        for k in range(1, 3 if h > 2 else 2):
            box(p, M, x, d, z+(h-w/2)*k/(2 if h > 2 else 1), w-.02, .04, .05, OSCURO, 0)
    if not barras:
        return
    m = max(3, round(w/.24))
    for i in range(1, m):
        u = -w/2+w*i/m
        y = h-w/2+sqrt(max(0, (w/2)**2-u*u)) if arco else h
        p.tubo(Q, [(x+u, -.14, z), (x+u, -.14, z+y)], .014, 5, color=FIERRO)
    for k in (1, 2):
        box(p, Q, x, -.14, z+(h-w/2)*k/2.3, w, .045, .02, FIERRO, 0)


def lienzo_exterior(p, x0, x1, vanos, semilla=0, z1=ALERO-.6, tonos=TOSCA, pesos=PESOS_T):
    """Muro completo: cal por dentro, mampostería con hiladas de ladrillo por fuera, y cada vano con su cerco."""
    tapia(p, N_, x0, x1, 0, z1+.6, G, vanos, CAL_, f=-.02)
    cortes = (0, N1-.15, N2-.15, z1)
    for i, (a, b) in enumerate(zip(cortes, cortes[1:])):
        suyos = [v for v in vanos if v[1]+v[3] > a and v[1] < b]
        silleria(p, x0, x1, a+(.3 if i else 0), b, 0, suyos, .74 if i else .68, .42 if i else .37, semilla+i, tonos, pesos, plana=i > 0, junta=.006 if i else .014)
        if i:
            box(p, K, (x0+x1)/2, .02, a+.15, x1-x0, .1, .3, LADRI[0], 0)
            if not p.sencilla:
                for s in (.04, .15, .26):
                    box(p, K, (x0+x1)/2, .05, a+s, x1-x0, .06, .085, LADRI[(i+int(s*20)) % 5], 0)
    for v in vanos:
        ladrillos(p, *v)
        hueco(p, *v)


def alero_(p, x0, x1, z=ALERO-.6):
    """Cornisa de ladrillo volado con sus dientes."""
    for h, d, c in ((.0, .1, 0), (.14, .18, 2), (.42, .34, 1)):
        box(p, K, (x0+x1)/2, d/2-.02, z+h+.07, x1-x0, d+.04, .14, LADRI[c], 0)
    if p.sencilla:
        return
    n = round((x1-x0)/.3)
    for i in range(n):
        box(p, K, x0+(x1-x0)*(i+.5)/n, .13, z+.35, .14, .26, .15, LADRI[i % 5], 0)


def machon(p, x, z1=ALERO-.6, semilla=0, w=.8, sale=.24):
    box(p, K, x, sale/2-.03, z1/2, w-.02, sale, z1, TOSCA[1], 0)
    silleria(p, x-w/2, x+w/2, 0, z1, sale, (), .5, .37, 31+semilla, TOSCA, PESOS_T, plana=True)
    for s in S:
        box(p, K, x+s*(w/2-.004), sale/2, z1/2, .01, sale, z1, TOSCA[0], 0)
    box(p, K, x, sale/2+.02, .22, w+.1, sale+.08, .44, TOSCA[3], .015)


def crujia(p):
    """Un tramo de brazo, visto por fuera: los dos muros, el tejado y la claraboya de la cumbrera."""
    L2 = LARGO/2
    for s in S:
        p.mover(s*A, 0, 0, giro=s*90)
        lienzo_exterior(p, -L2, L2, VANOS, 3 if s > 0 else 8)
        machon(p, s*L2, semilla=s)
        alero_(p, -L2, L2)
        p.mover()
        faldon(p, (s*8.85, -L2, ALERO-.02), (s*8.85, L2, ALERO-.02), (s*1.35, L2, 18.6), (s*1.35, -L2, 18.6), semilla=2+s)
        box(p, Q, s*1.35, 0, 18.75, .08, LARGO, .5, OSCURO, 0)
        for m, d, c in ((V, .03, '#ffffff'), (Q, -.02, CRISTAL)):
            p.malla(m, [(s*1.42, -L2, 18.98+d), (s*1.42, L2, 18.98+d), (0, L2, CUMBRE+.3+d), (0, -L2, CUMBRE+.3+d)], [(0, 1, 2, 3)], color=c)
            if (p.partes[-1][0].polygons[0].normal.z < 0) == (d > 0):
                p.partes[-1][0].flip_normals()
        if not p.sencilla:
            for i in range(4):
                f = -L2+LARGO*(i+.5)/4
                p.tubo(Q, [(s*1.44, f, 19.02), (0, f, CUMBRE+.35)], .02, 4, color=FIERRO)
            p.tubo(Q, [(s*8.95, -L2, ALERO-.05), (s*8.95, L2, ALERO-.05)], .07, 8, color='#6f7d6c')
    box(p, Q, 0, 0, CUMBRE+.36, .12, LARGO, .08, FIERRO, 0)


def hastial(p, x1, z0, z1, f=0., grueso=G, semilla=5):
    """Triángulo de piedra que cierra el tejado, con su albardilla."""
    p.placa(N_, (0, f-grueso, 0), [(-x1, z0), (x1, z0), (0, z1)], grueso-.02, bisel=0, color=CAL_)
    n = 5 if p.sencilla else 11
    for i in range(n):
        a, b = z0+(z1-z0)*i/n, z0+(z1-z0)*(i+1)/n
        w = x1*(z1-a)/(z1-z0)
        if w > .25:
            silleria(p, -w, w, a, b, f, (), .74, (b-a), semilla+i, TOSCA, PESOS_T, plana=True)
    for s in S:
        strip(p, K, s*(x1+.35), z0-.05, 0, z1+.2, f-grueso/2, .34, grueso+.3, CLARA[1], .02)


def testero(p):
    """Cabeza de un brazo: el portón al jardín, las ventanas y el hastial. El origen es la cara de afuera."""
    vanos = [(0, 0, 2.6, 3.7, True), (0, 7.3, 1.5, 2.3, True), (0, 11.6, 2.4, 2.9, True)]
    vanos += [(s*5.2, z, w, h, a) for s in S for _, z, w, h, a in VANOS]
    tapia(p, N_, -A, A, 0, ALERO, G, vanos, CAL_, f=-.02)
    cortes = (0, N1-.15, N2-.15, ALERO)
    for i, (a, b) in enumerate(zip(cortes, cortes[1:])):
        silleria(p, -A, A, a+(.3 if i else 0), b, 0, [v for v in vanos if v[1]+v[3] > a and v[1] < b], .74 if i else .68, .42 if i else .37, 20+i, TOSCA, PESOS_T, plana=i > 0, junta=.006 if i else .014)
        if i:
            box(p, K, 0, .03, a+.15, 2*A, .12, .3, LADRI[0], 0)
    for v in vanos:
        ladrillos(p, *v, ancho=.42 if v[0] == 0 else .3, jamba=True)
        if v[1] > 0:
            hueco(p, *v)
    for s in S:
        machon(p, s*(A-.4), ALERO, 40+s)
        # Portón de hierro y madera, abierto hacia adentro.
        p.mover(s*1.28, -.5, 0, giro=s*-78)
        box(p, M, -s*.62, 0, 1.2, 1.2, .08, 2.34, MADERO, .01)
        if not p.sencilla:
            for k in range(4):
                box(p, M, -s*(.2+.28*k), .05, 1.2, .24, .03, 2.1, TABLA_[k], .006)
            for z in (.35, 1.2, 2.05):
                box(p, Q, -s*.62, .07, z, 1.16, .02, .08, FIERRO, .004)
        p.mover()
    hastial(p, A, ALERO, CUMBRE+.45)
    if not p.sencilla:
        p.torno(Q, (0, .02, 16.8), [(.72, 0), (.72, .05), (.56, .08), (.5, .02)], 24, cabeceo=90, color=LADRI[1])
        p.torno(Q, (0, .01, 16.8), [(.5, 0), (0, .01)], 20, cabeceo=90, color='#2b3138')


def escudo(p, x, f, z, k):
    """Escudo de la ciudad, a mi manera: águila negra en campo de oro y orla azul con granadas."""
    pl = lambda q, c, y: p.placa(Q, (x, f+y, z), [(u*k, v*k) for u, v in q], .03, bisel=0, color=c)
    forma = lambda e: [(-.5*e, .62*e), (.5*e, .62*e), (.5*e, -.1*e), (.42*e, -.36*e), (.2*e, -.56*e), (0, -.66*e), (-.2*e, -.56*e), (-.42*e, -.36*e), (-.5*e, -.1*e)]
    pl(forma(1.16), CLARA[3], -.02)
    pl(forma(1), '#2a4a86', .02)
    pl(forma(.74), ORO, .05)
    if p.sencilla:
        return
    pl([(0, .36), (.05, .3), (.09, .33), (.07, .25), (.05, .2), (.16, .3), (.3, .34), (.3, .1), (.24, -.02), (.2, -.1), (.1, -.06), (.08, -.16), (.15, -.3), (0, -.24), (-.15, -.3), (-.08, -.16), (-.1, -.06), (-.2, -.1), (-.24, -.02), (-.3, .1), (-.3, .34), (-.16, .3), (-.05, .2), (-.06, .28)], '#22211f', .08)
    for u, v in ((-.43, .54), (.43, .54), (0, .55), (-.44, .1), (.44, .1), (-.36, -.34), (.36, -.34), (0, -.57)):
        p.torno(Q, (x+u*k, f+.05, z+v*k), [(.05*k, 0), (.045*k, .02*k), (0, .045*k)], 9, cabeceo=90, color='#d6a445')


def bandera(p, x, f, z, franjas):
    p.tubo(Q, [(x, f, z), (x, f, z+5.4)], [.06, .035], 8, color='#d9d6cd')
    p.torno(Q, (x, f, z+5.4), [(.02, 0), (.08, .05), (.08, .1), (0, .16)], 10, color=ORO)
    n, alto, largo = (3 if p.sencilla else 12), 1.6, 2.5
    y = 0
    for c, h in franjas:
        a, b = alto*(1-y), alto*(1-y-h)
        y += h
        pts = []
        for i in range(n+1):
            t = i/n
            d = .2*sin(t*6.2)*t**.6
            pts += [(x+.06+largo*t*.96, f+d, z+3.65+a-.25*t*t), (x+.06+largo*t*.96, f+d+.02*sin(t*9), z+3.65+b-.25*t*t)]
        q = [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(n)]
        p.malla(Q, pts, q, color=c, suave=60)
        m = len(pts)
        p.malla(Q, [(u, v-.012, w) for u, v, w in pts], [tuple(reversed(r)) for r in q], color=c, suave=60)
        for me in (p.partes[-2][0], p.partes[-1][0]):
            pass
        _frente(p, 1)
        me = p.partes[-2][0]
        if sum(g.normal.y*g.area for g in me.polygons) > 0:
            me.flip_normals()


def fachada(p):
    """El frente sobre la Séptima: portal de medio punto entre doce columnas, letras doradas y el escudo. El origen es la cara del muro."""
    W, D, H1, H2, T = 11.6, 3.4, 6.5, 12.5, 15.8
    portal, balcon = (0, 0, 3.9, 5.4, True), (0, 8.1, 2.1, 3.3, True)
    bajas, altas = [(s*7.5, 2.2, 1.7, 2.9, True) for s in S], [(s*7.5, 8.5, 1.4, 2.7, True) for s in S]
    vanos = [portal, balcon, *bajas, *altas]
    tapia(p, N_, -W, W, 0, T, G, vanos, CAL_, f=-.02)
    for a, b, l, h, pl in ((0, 1.1, 1.1, .55, False), (1.1, H1, .95, .46, False), (H1, T, .95, .46, True)):
        silleria(p, -W, W, a, b, .06 if a == 0 else 0, [v for v in vanos if v[1]+v[3] > a and v[1] < b], l, h, int(a*3), CLARA, PESOS_C, plana=pl, junta=.006 if pl else .011)
    # Costados, fondo y zaguán abovedado.
    for s in S:
        p.mover(s*W, -D/2, 0, giro=s*90)
        box(p, K, 0, -.3, T/2, D, .6, T, CLARA[1], 0)
        silleria(p, -D/2, D/2, 0, T, .02, (), .95, .46, 60+s, CLARA, PESOS_C, plana=True)
        p.mover()
        box(p, N_, s*(A+W)/2, -D+.1, T/2, W-A, .2, T, CAL_, 0)
        box(p, N_, s*2.15, -(D+G)/2, 2, .3, D-G, 4, CAL_, 0)
    n = 6 if p.sencilla else 18
    arco = [(-2.02*cos(pi*i/n), 3.55+1.95*sin(pi*i/n)) for i in range(n+1)]
    p.malla(B, [(u, f, v) for f in (-.5, -D+.5) for u, v in arco], [(i, i+1, n+2+i, n+1+i) for i in range(n)], color='#e9c9ad', suave=60)
    # El muro de atrás, que cierra las naves en los tres pisos, con su hastial contra el tejado.
    p.mover(0, -D+.52, 0)
    luces = [] if p.sencilla else [(0, 7.3, 1.5, 2.3, True), (0, 11.6, 2.4, 2.9, True), *[(s*5.2, z, w, h, a) for s in S for _, z, w, h, a in VANOS]]
    tapia(p, N_, -A, A, 0, ALERO, .5, [(0, 0, 4.04, 5.5, True), *luces], CAL_, f=-.02)
    for v in luces:
        hueco(p, *v, hondo=.25, barras=False)
    if p.sencilla:
        p.placa(N_, (0, -.5, 0), [(-A, ALERO), (A, ALERO), (0, CUMBRE+.45)], .48, bisel=0, color=TOSCA[0])
    else:
        hastial(p, A, ALERO, CUMBRE+.45, f=-.02, grueso=.5)
    p.mover()
    # Arco del portal, con dovelas grandes y clave.
    for i in range(15):
        t = pi*(i+.5)/15
        r = 1.95+.34
        p.caja(K, (-cos(t)*r, .08, 3.45+sin(t)*r), (.68, .24, pi*r/15-.016), ladeo=-(180-t*180/pi), color=CLARA[i % 5], bisel=.02)
    box(p, K, 0, .18, 5.78, .62, .4, .95, CLARA[2], .03)
    for s in S:
        box(p, K, s*2.27, .1, 1.72, .64, .26, 3.44, CLARA[4], .02)
        box(p, K, s*2.27, .14, 3.36, .8, .4, .22, CLARA[2], .02)
    # Rejas negras abiertas hacia el zaguán y abanico fijo arriba.
    for s in S:
        p.mover(s*1.9, -.55, 0, giro=s*-80)
        for i in range(3 if p.sencilla else 10):
            u = -s*(.05+1.78*i/(2 if p.sencilla else 9))
            p.tubo(Q, [(u, 0, .08), (u, 0, 3.15)], .02, 6, color=FIERRO)
            if not p.sencilla:
                p.torno(Q, (u, 0, 3.15), [(.02, 0), (.045, .04), (0, .18)], 6, color=ORO)
        for z in (.12, 1.1, 1.3, 3.0):
            box(p, Q, -s*.94, 0, z, 1.84, .05, .05, FIERRO, 0)
        if not p.sencilla:
            for i in range(5):
                p.torno(Q, (-s*(.28+.34*i), -.01, 1.2), [(.085, 0), (.085, .02), (.06, .02), (.06, 0)], 12, cabeceo=90, color=ORO)
        p.mover()
    for i in range(3 if p.sencilla else 9):
        t = pi*(i+1)/(4 if p.sencilla else 10)
        p.tubo(Q, [(-.5*cos(t), -.5, 3.45+.5*sin(t)), (-1.9*cos(t), -.5, 3.45+1.9*sin(t))], .018, 5, color=FIERRO)
    for r in (.5, 1.25):
        p.tubo(Q, [(-r*cos(pi*i/12), -.5, 3.45+r*sin(pi*i/12)) for i in range(13)], .022, 5, color=FIERRO)
    box(p, Q, 0, -.5, 3.45, 3.86, .06, .07, FIERRO, 0)
    # Dos órdenes de columnas: seis abajo y seis arriba.
    xs = [s*x for s in S for x in (3.35, 4.75, 10.3)]
    for s in S:
        for a, b in ((2.85, 5.25), (9.75, 10.85)):
            box(p, K, s*(a+b)/2, .48, .55, b-a, .96, 1.1, CLARA[1], .02)
            box(p, K, s*(a+b)/2, .5, 1.16, b-a+.1, 1.06, .14, CLARA[2], .015)
            box(p, K, s*(a+b)/2, .45, H1+1.02, b-a, .84, .62, CLARA[1], .02)
    for x in xs:
        for z, h, r in ((1.22, H1-1.62, .33), (H1+1.33, H2-H1-1.73, .28)):
            columna(p, x, .52, z, r, h, CLARA[2], K, 20)
            p.torno(K, (x, .52, z+h-.02), [(r*.9, 0), (r*1.3, .12), (r*1.3, .18)], 20, color=CLARA[2])
            box(p, K, x, .52, z+h+.24, r*3, r*3, .16, CLARA[2], .012)
    planta = [(-W-.02, -D), (-W-.02, .02), (-10.9, .02), (-10.9, 1.0), (-9.7, 1.0), (-9.7, .02), (-5.3, .02), (-5.3, 1.0), (-2.8, 1.0), (-2.8, .5), (2.8, .5), (2.8, 1.0), (5.3, 1.0), (5.3, .02), (9.7, .02), (9.7, 1.0), (10.9, 1.0), (10.9, .02), (W+.02, .02), (W+.02, -D)]
    for z in (H1-.02, H2-.02):
        corrida(p, planta, [(-.5, z), (0, z), (0, z+.5), (.05, z+.5), (.05, z+.56), (-.5, z+.56)], CLARA[1])
        corrida(p, planta, gola(z+.5, .42, .3, -.5), CLARA[2], basta=[(-.5, z+.5), (0, z+.5), (.3, z+.75), (.3, z+.92), (-.5, z+.92)])
        box(p, K, 0, .2, z+.25, 5.6, .6, .5, CLARA[1], 0)
    letrero(p, 'MUSEO NACIONAL', 0, .505, H1+.1, .35, ORO, .05)
    # Balcón, ático y hastial curvo con el escudo.
    for v in (*bajas, *altas, balcon):
        for i in range(13 if not p.sencilla else 0):
            t = pi*(i+.5)/13
            r = v[2]/2+.15
            p.caja(K, (v[0]-cos(t)*r, .05, v[1]+v[3]-v[2]/2+sin(t)*r), (.3, .18, pi*r/13-.012), ladeo=-(180-t*180/pi), color=CLARA[i % 5], bisel=.01)
        box(p, K, v[0], .1, v[1]-.1, v[2]+.6, .3, .2, CLARA[2], .02)
        hueco(p, *v, barras=v is not balcon)
    box(p, K, 0, .42, H1+.98, 3.3, .9, .16, CLARA[2], .02)
    for i in range(0 if p.sencilla else 21):
        p.tubo(Q, [(-1.5+.15*i, .8, H1+1.05), (-1.5+.15*i, .8, H1+1.95)], .012, 5, color=FIERRO)
    box(p, Q, 0, .8, H1+1.98, 3.1, .05, .05, FIERRO, 0)
    box(p, K, 0, -.3, T+.1, 2*W+.2, 1.2, .2, CLARA[2], .02)
    m = 8 if p.sencilla else 24
    curva = [(-4.6, T-.4)]+[(-3.4*cos(pi*i/m), T+.5+2.3*sin(pi*i/m)) for i in range(m+1)]+[(4.6, T-.4)]
    p.placa(K, (0, -.75, 0), curva, .9, bisel=0, color=CLARA[0])
    corrida(p, [(-3.4, .15), (3.4, .15)], [(0, T+.2), (.12, T+.2), (.12, T+.36), (0, T+.36)], CLARA[2])
    p.tubo(K, [(-3.45*cos(pi*i/m), -.3, T+.5+2.35*sin(pi*i/m)) for i in range(m+1)], .26, 8, color=CLARA[2])
    escudo(p, 0, .16, T+1.35, 1.5)
    for s in S:
        for x in (5.6, W-.5):
            box(p, K, s*x, -.3, T+.6, .8, .8, .9, CLARA[1], .02)
            p.torno(K, (s*x, -.3, T+1.05), [(.46, 0), (.46, .08), (.16, .16), (.14, .28), (.34, .5), (.36, .72), (.22, .94), (0, 1.02)], 16, color=CLARA[2])
    bandera(p, -8.4, -.9, T, (('#f2c230', .5), ('#26428b', .25), ('#c22f2b', .25)))
    bandera(p, 7.4, -.9, T, (('#f2c230', .5), ('#c8302c', .5)))
    box(p, K, 0, -D/2-.4, T-.1, 2*W-.2, D-.5, .2, '#8d7f6a', 0)


def ochavo(ap, z, n=8):
    r = ap/cos(pi/n)
    return [(r*sin(2*pi*(i+.5)/n), r*cos(2*pi*(i+.5)/n), z) for i in range(n)]


def tambor(p):
    """Lo que se ve de la rotonda por fuera: los chaflanes, el encuentro de los cuatro tejados, el tambor, la cúpula y la linterna."""
    largo = 2*(R0-A)/sqrt(2)+.06
    for k in range(4):
        p.mover(CHAFLAN*sin(pi/4+k*pi/2), CHAFLAN*cos(pi/4+k*pi/2), 0, giro=45+90*k)
        lienzo_exterior(p, -largo/2, largo/2, VANOS, 70+k)
        alero_(p, -largo/2-.25, largo/2+.25)
        box(p, K, 0, -.9, ALERO+.05, largo+2.6, 2.6, .18, '#8d7f6a', 0)
        p.mover(0, 0, 0, giro=90*k)
        alto = lambda x: ALERO+(18.96-ALERO)*(8.85-abs(x))/7.5
        for s in S:
            faldon(p, (s*8.85, 8.85, ALERO-.02), (s*8.85, 10.5, ALERO-.02), (0, 10.5, alto(.02)), (0, 8.85, alto(.02)), semilla=k)
            q = [(0, 8.85), (s*8.85, 8.85), (s*5.59, 5.59), (s*3.27, 7.9), (0, 7.9)]
            p.malla(T, [(x, f, alto(x)) for x, f in q], [tuple(range(5))], color='#eccaa2', veta='y')
            if p.partes[-1][0].polygons[0].normal.z < 0:
                p.partes[-1][0].flip_normals()
            if not p.sencilla:
                p.tubo(Q, [(s*8.9, 8.9, ALERO+.02), (s*5.6, 5.6, alto(5.6)+.03)], .12, 6, color='#7d8a78')
        if not p.sencilla:
            caballete(p, (0, 10.5, alto(0)+.02), (0, 7.9, alto(0)+.02))
    # Tambor de ladrillo y cal con ventanales en los cuatro ochavos libres.
    Z0, Z1, lado = 15.05, 21.5, 2*7.9*tan(pi/8)
    for k in range(8):
        p.mover(7.9*sin(k*pi/4), 7.9*cos(k*pi/4), 0, giro=45*k)
        vanos = [(s*1.45, 17.0, 1.5, 3.5, True) for s in S] if k % 2 else [(0, 19.75, 1.3, 1.3, True)]
        tapia(p, N_, -lado/2, lado/2, Z0, Z1, .7, vanos, BLANCO)
        silleria(p, -lado/2, lado/2, Z0+.1, Z1-.5, .03, vanos, .5, .22, 80+k, LADRI, (5, 4, 4, 2, 4), plana=True)
        for v in vanos:
            ladrillos(p, *v, f=.03, ancho=.24, jamba=False)
            hueco(p, *v, barras=False, hondo=.3)
        for s in S:
            box(p, K, s*(lado/2-.16), .06, (Z0+Z1)/2, .36, .18, Z1-Z0, CLARA[1], .01)
        box(p, K, 0, .08, Z1-.4, lado+.1, .24, .2, CLARA[2], .01)
        box(p, K, 0, .18, Z1-.1, lado+.3, .44, .2, CLARA[2], .01)
    p.mover()
    # Cúpula de ocho aguas: teja por fuera, tablas y costillas por dentro, y la linterna de vidrio.
    a, b = ochavo(8.5, Z1), ochavo(2.5, 24.3)
    for k in range(8):
        i, j = (k-1) % 8, k
        faldon(p, a[i], a[j], b[j], b[i], forro='#e2cfae', semilla=k)
        p.tubo(Q if p.sencilla else T, [(a[j][0], a[j][1], Z1+.1), (b[j][0], b[j][1], 24.42)], .15, 7, color='#f1c79c')
        if not p.sencilla:
            c, d = ochavo(7.3, Z1-.1)[j], ochavo(2.5, 24.05)[j]
            p.tubo(M, [c, d], .13, 6, color=MADERO)
            for t in (.33, .66):
                u = [tuple(c_+(d_-c_)*t for c_, d_ in zip(ochavo(7.3, Z1-.1)[q], ochavo(2.5, 24.05)[q])) for q in (i, j)]
                p.tubo(M, u, .07, 5, color=MADERO)
    c, d, e = ochavo(2.45, 24.3), ochavo(2.45, 25.9), ochavo(2.8, 25.9)
    for k in range(8):
        i, j = (k-1) % 8, k
        for m, t, col in ((V, 1, '#ffffff'), (Q, .985, CRISTAL)):
            p.malla(m, [(x*t, f*t, z) for x, f, z in (c[i], c[j], d[j], d[i])], [(0, 1, 2, 3)], color=col)
            me = p.partes[-1][0]
            g = me.polygons[0]
            if (g.normal.x*g.center.x+g.normal.y*g.center.y < 0) == (t == 1):
                me.flip_normals()
        p.tubo(Q, [c[j], d[j]], .07, 6, color=FIERRO)
    p.torno(Q, (0, 0, 25.85), [(3.0, 0), (3.0, .12), (1.5, .8), (.3, 1.3), (.12, 1.5), (.22, 1.75), (.2, 1.95), (.03, 2.1), (.02, 3.1)], 8, giro=22.5, color='#5d7a6c', suave=20)
    p.torno('luz', (0, 0, 25.8), [(2.4, 0), (1.2, .03), (0, .04)], 8, giro=22.5, color='#dfeaf0')
    p.torno(Q, (0, 0, 24.28), [(2.45, 0), (2.62, 0), (2.62, .16), (2.45, .16)], 8, giro=22.5, color=FIERRO)


def rebanado(p, m, span, arranca, sube, f0, f1, grueso, c, n=12, abajo=True, tope=None):
    """Arco rebajado de lado a lado en `x`: su cara de abajo, los frentes y, con `tope`, el muro que carga encima."""
    n = 5 if p.sencilla else n
    R = ((span/2)**2+sube**2)/(2*sube)
    t0 = asin_(span/2/R)
    q = [(R*sin(-t0+2*t0*i/n), arranca+sube-R+R*cos(-t0+2*t0*i/n)) for i in range(n+1)]
    arriba = [(u, tope if tope is not None else v+grueso) for u, v in q]
    caras, k = [], n+1
    pts = [(u, f, v) for f in (f0, f1) for fila in (q, arriba) for u, v in fila]
    for i in range(n):
        caras += [(i, i+1, k+i+1, k+i), (2*k+i, 2*k+i+1, 3*k+i+1, 3*k+i), (i, i+1, 2*k+i+1, 2*k+i)]
        if not abajo:
            caras.append((k+i, k+i+1, 3*k+i+1, 3*k+i))
    p.malla(m, pts, caras, color=c, suave=40, corrido=False)
    return q


def asin_(v):
    from math import asin
    return asin(max(-1, min(1, v)))


def tablado(p, x0, x1, f0, f1, z, semilla=0, ancho=.24, tonos=TABLA_):
    """Piso de tabla que se mira desde arriba."""
    if p.sencilla:
        p.malla(Q, [(x0, f0, z), (x1, f0, z), (x1, f1, z), (x0, f1, z)], [(0, 1, 2, 3)], color=tonos[0])
    else:
        r, pts, caras, tinta = Random(f'piso{semilla}{x0}{f0}'), [], [], []
        n = max(1, round((x1-x0)/ancho))
        for i in range(n):
            a, b, f = x0+(x1-x0)*i/n, x0+(x1-x0)*(i+1)/n, f0
            while f < f1-.01:
                g = min(f1, f+r.uniform(1.4, 3))
                if f1-g < .5:
                    g = f1
                o = len(pts)
                pts += [(a+.003, f+.003, z), (b-.003, f+.003, z), (b-.003, g-.003, z), (a+.003, g-.003, z)]
                caras.append((o, o+1, o+2, o+3))
                t, v = hexa_(r.choice(tonos)), r.uniform(.92, 1.06)
                tinta.append(tuple(min(1, c*v) for c in t))
                f = g
        p.malla(Q, [(x0, f0, z-.006), (x1, f0, z-.006), (x1, f1, z-.006), (x0, f1, z-.006)], [(0, 1, 2, 3)], color='#3a281b')
        if p.partes[-1][0].polygons[0].normal.z < 0:
            p.partes[-1][0].flip_normals()
        p.malla(Q, pts, caras, color=tinta)
    me = p.partes[-1][0]
    for g in me.polygons:
        if g.normal.z < 0:
            g.flip()


def recorte(q, n, d):
    """Lo que queda de un polígono convexo del lado donde n·p >= d."""
    s = []
    for i, b in enumerate(q):
        a = q[i-1]
        u, v = a[0]*n[0]+a[1]*n[1]-d, b[0]*n[0]+b[1]*n[1]-d
        if (u >= 0) != (v >= 0):
            k = u/(u-v)
            s.append((a[0]+(b[0]-a[0])*k, a[1]+(b[1]-a[1])*k))
        if v >= 0:
            s.append(b)
    return s


def entablado(p, q, g, z, semilla, ancho=.22):
    """Tablas atravesadas que llenan un polígono convexo; `g` es hacia dónde corren las hiladas."""
    r, n, t = Random(semilla), (sin(g), cos(g)), (cos(g), -sin(g))
    en = lambda w: [a[0]*w[0]+a[1]*w[1] for a in q]
    (f0, f1), (u0, u1) = ((min(w), max(w)) for w in (en(n), en(t)))
    pts, caras, tinta, f = [], [], [], f0
    while f < f1-.01:
        fila, u = recorte(recorte(q, n, f+.003), (-n[0], -n[1]), -(f+ancho-.003)), u0-r.uniform(0, 1.5)
        while fila and u < u1:
            l = r.uniform(1.4, 3)
            c = recorte(recorte(fila, t, u+.003), (-t[0], -t[1]), -(u+l-.003))
            if len(c) > 2:
                o = len(pts)
                pts += [(x, y, z) for x, y in c]
                caras.append(tuple(range(o, o+len(c))))
                tono, v = hexa_(r.choice(TABLA_)), r.uniform(.92, 1.06)
                tinta.append(tuple(min(1, k*v) for k in tono))
            u += l
        f += ancho
    p.malla(Q, pts, caras, color=tinta)
    for c in p.partes[-1][0].polygons:
        if c.normal.z < 0:
            c.flip()


def hexa_(c):
    from taller import hexa
    return hexa(c)


def riel(p, a, b, z, alto=1.02, paso=.16, pasamanos=MADERO):
    """Baranda de hierro con pasamanos de madera, entre dos puntos de la planta."""
    L = hypot(b[0]-a[0], b[1]-a[1])
    at = lambda t, h: (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, z+h)
    p.tubo(M, [at(0, alto), at(1, alto)], .035, 8, color=pasamanos)
    p.tubo(Q, [at(0, .1), at(1, .1)], .016, 5, color=FIERRO)
    p.tubo(Q, [at(0, alto-.12), at(1, alto-.12)], .016, 5, color=FIERRO)
    n = max(1, round(L/(1.2 if p.sencilla else paso)))
    for i in range(n+1):
        gordo = i % 8 == 0 or i == n
        p.tubo(Q, [at(i/n, 0), at(i/n, alto-.02)], .02 if gordo else .009, 6 if gordo else 4, color=FIERRO)


def lampara(p, x, f, z, cuelga=.9):
    """Campana de hierro con su bombillo."""
    p.tubo(Q, [(x, f, z), (x, f, z-cuelga)], .01, 4, color='#1c1d20')
    p.torno(Q, (x, f, z-cuelga-.24), [(.26, 0), (.25, .03), (.1, .2), (.04, .26), (.035, .32)], 16, color='#2f4a44', tapas=False)
    p.torno('luz', (x, f, z-cuelga-.27), [(0, 0), (.06, .02), (.075, .07), (.04, .13)], 10, color=LUZ_)


def rotonda(p):
    """El centro de la cruz por dentro: ocho machones con sus arcos, dos balcones corridos y el piso en estrella."""
    AP, LADO = 7.1, 2*7.1*tan(pi/8)
    r = AP/cos(pi/8)
    for k in range(8):
        g = (k+.5)*pi/4
        x, f = r*sin(g), r*cos(g)
        p.mover(x, f, 0, giro=g*180/pi)
        box(p, K, 0, 0, .3, 1.12, 1.12, .6, TOSCA[3], .02)
        silleria_pilar(p, 0, 0, .6, ALERO-.05, .46, 90+k)
        for z in (3.0, 7.9, 12.3):
            box(p, K, 0, 0, z, 1.08, 1.08, .16, CLARA[2], .02)
        p.mover()
    fuera = [(-A, R0), (A, R0), (R0, A), (R0, -A), (A, -R0), (-A, -R0), (-R0, -A), (-R0, A)]
    for k in range(8):
        p.mover(0, 0, 0, giro=45*k)
        for z0, sube, tope in ((3.08, 2.15, N1-.35), (7.98, 2.0, N2-.35), (12.38, 2.05, ALERO-.05)):
            rebanado(p, COCIDO, LADO-.5, z0, sube, AP-.32, AP+.32, .3, BOVEDA, 14, tope=tope)
            if not p.sencilla:
                rebanado(p, COCIDO, LADO-.5, z0-.005, sube, AP-.36, AP+.36, .26, ARCO, 14, abajo=False)
        p.mover()
    # Los dos pisos altos dan la vuelta; en el medio queda el vacío hasta la cúpula.
    den = ochavo(6.62, 0)
    for z in (N1, N2):
        for k in range(8):
            i, j = (k-1) % 8, k
            a, b = den[i], den[j]
            c, d = fuera[(k*1) % 8], fuera[(k+1) % 8]
            c, d = _sector(k)
            q = [(a[0], a[1]), (b[0], b[1]), (d[0], d[1]), (c[0], c[1])]
            p.malla(Q, [(u, v, z-.34) for u, v in q], [(0, 1, 2, 3)], color=BLANCO)
            if p.partes[-1][0].polygons[0].normal.z > 0:
                p.partes[-1][0].flip_normals()
            p.malla(Q, [(u, v, z) for u, v in q], [(0, 1, 2, 3)], color=TABLA_[0] if p.sencilla else '#3a281b')
            if p.partes[-1][0].polygons[0].normal.z < 0:
                p.partes[-1][0].flip_normals()
            p.mover(0, 0, 0, giro=45*k)
            w = 2*6.62*tan(pi/8)
            box(p, K, 0, 6.6, z-.17, w+.03, .1, .36, CLARA[1], 0)
            box(p, K, 0, 6.55, z-.03, w+.08, .1, .1, CLARA[2], .01)
            riel(p, (-w/2, 6.74), (w/2, 6.74), z)
            p.mover()
            if not p.sencilla:
                entablado(p, q, k*pi/4, z+.004, f'{k}{z}')
    for k in range(8):
        c, d = _sector(k)
        a, b = ochavo(6.9, 0)[(k-1) % 8], ochavo(6.9, 0)[k]
        p.malla(Q, [(u, v, ALERO-.06) for u, v, *_ in (a, b, d, c)], [(0, 1, 2, 3)], color=BLANCO)
        if p.partes[-1][0].polygons[0].normal.z > 0:
            p.partes[-1][0].flip_normals()
    # Estrella del piso.
    for k in range(16):
        g0, g1, gm = k*pi/8, (k+1)*pi/8, (k+.5)*pi/8
        P = lambda g, d: (d*sin(g), d*cos(g), .012)
        p.malla(Q, [P(g0, 1.3), P(gm, 5.4 if k % 2 else 4.4), P(g1, 1.3)], [(0, 1, 2)], color=('#7d3b2b', '#b98d55')[k % 2])
        if p.partes[-1][0].polygons[0].normal.z < 0:
            p.partes[-1][0].flip_normals()
        p.malla(Q, [P(g0, 5.9), P(g1, 5.9), P(g1, 6.2), P(g0, 6.2)], [(0, 1, 2, 3)], color=('#3f3a36', '#7d3b2b')[k % 2])
        if p.partes[-1][0].polygons[0].normal.z < 0:
            p.partes[-1][0].flip_normals()
    for k in range(8):
        g = k*pi/4
        for z in (N1-.36, N2-.36):
            lampara(p, 8.7*sin(g), 8.7*cos(g), z, .45)


def _sector(k):
    """Esquinas de afuera que le tocan a cada ochavo, de izquierda a derecha."""
    e = [(-A, R0), (A, R0)]
    if k % 2:
        e = [(A, R0), (R0, A)]
    t = -(k//2)*pi/2
    return [(x*cos(t)-f*sin(t), x*sin(t)+f*cos(t)) for x, f in e]


def silleria_pilar(p, x, f, z0, z1, m, semilla):
    """Machón cuadrado de piedra con las cuatro caras labradas."""
    for g in range(4):
        base = p.marco.copy()
        from mathutils import Matrix
        p.marco = base @ Matrix.Translation((x, -f, 0)) @ Matrix.Rotation(g*pi/2, 4, 'Z')
        silleria(p, -m, m, z0, z1, m, (), .5, .4, semilla+g, CLARA, PESOS_C, plana=True)
        p.marco = base
    box(p, K, x, f, (z0+z1)/2, 2*m-.03, 2*m-.03, z1-z0, CLARA[3], 0)


def nave0(p):
    """Tramo del primer piso: nave abovedada de ladrillo entre machones y dos naves bajas a los lados. Los machones van al comienzo."""
    L2 = LARGO/2
    for s in S:
        x = s*3.3
        box(p, K, x, -L2, .22, .96, .96, .44, TOSCA[3], .02)
        silleria_pilar(p, x, -L2, .44, 2.5, .4, 7+s)
        box(p, K, x, -L2, 2.58, .98, .98, .18, CLARA[2], .02)
        box(p, N_, x, -L2, 3.5, .78, .78, 1.7, CAL_, 0)
        # Arco a lo largo, con el muro que carga.
        p.mover(x, 0, 0, giro=90)
        rebanado(p, N_, LARGO-.8, 2.66, 1.6, -.32, .32, .3, CAL_, 14, tope=4.5)
        if not p.sencilla:
            rebanado(p, COCIDO, LARGO-.8, 2.655, 1.6, -.36, .36, .24, ARCO, 14, abajo=False)
        p.mover()
        # Bóveda de la nave baja.
        p.mover(s*5.48, 0, 0)
        rebanado(p, COCIDO, 3.72, 4.45, .85, -L2, L2, .1, BOVEDA, 10)
        p.mover()
        box(p, N_, s*3.3, 0, 5.0, .64, LARGO, 1.1, CAL_, 0)
        p.mover(s*5.48, -L2, 0)
        rebanado(p, COCIDO, 3.72, 4.3, .85, -.2, .2, .16, ARCO, 10, abajo=False, tope=5.5)
        p.mover()
        lampara(p, s*5.5, 0, 5.25, .7)
    rebanado(p, COCIDO, 5.98, 4.45, 1.2, -L2, L2, .1, BOVEDA, 16)
    p.mover(0, -L2, 0)
    rebanado(p, COCIDO, 5.9, 4.25, 1.2, -.3, .3, .2, ARCO, 16, abajo=False, tope=5.72)
    p.mover()
    lampara(p, 0, 0, 5.6, .8)


def nave1(p):
    """Tramo del segundo piso: el corredor y una celda a cada lado, con su reja abierta. Cota cero en el piso."""
    L2, x0, x1, H = LARGO/2, 2.2, A-G, N2-N1-.34
    box(p, Q, 0, 0, -.17, 2*x1, LARGO, .32, BLANCO, 0)
    tablado(p, -x1, x1, -L2, L2, .004, 1)
    for s in S:
        p.mover(s*x0, 0, 0, giro=-s*90)
        tapia(p, VIEJO, -L2, L2, 0, H, .38, [(0, 0, 1.25, 2.45, True)], CAL_)
        ladrillos(p, 0, 0, 1.25, 2.45, True, 0, .22, .03)
        p.mover(s*x0, -s*.6, 0, giro=-s*90+s*(-84))
        # Reja de la celda, abierta contra el muro.
        for i in range(3 if p.sencilla else 7):
            u = s*(.06+.17*i)*(1 if not p.sencilla else 2.9)
            p.tubo(Q, [(u, 0, .05), (u, 0, 2.0)], .014, 5, color=FIERRO)
        for z in (.08, .95, 1.1, 1.98):
            box(p, Q, s*.57, 0, z, 1.1, .035, .04, FIERRO, 0)
        if not p.sencilla:
            box(p, Q, s*1.02, .02, 1.02, .18, .06, .2, '#3a3d43', .01)
        p.mover()
        box(p, VIEJO, s*(x0+.38+x1)/2, -L2, H/2, x1-x0-.38, .32, H, CAL_, 0)
        box(p, Q, s*(x0+.06), -L2, H/2, .2, .5, H, '#e2d8c4', 0)
        box(p, M, s*(x0-.02), 0, .07, .04, LARGO, .14, OSCURO, 0) if p.sencilla else None
    box(p, Q, 0, 0, H+.02, 2*x1, LARGO, .04, BLANCO, 0)
    for f in (-L2, 0):
        box(p, M, 0, f, H-.12, 2*x0, .2, .24, MADERO, .01)
    lampara(p, 0, L2/2, H, .5)


def nave2(p, hueco_=None):
    """Tramo del tercer piso: sala abierta bajo cerchas de madera y la claraboya corrida. Cota cero en el piso."""
    L2, x1 = LARGO/2, A-G
    box(p, Q, 0, 0, -.17, 2*x1, LARGO, .32, BLANCO, 0)
    tablado(p, -x1, x1, -L2, L2, .004, 2)
    cercha(p, -L2)


def cercha(p, f, z=0.):
    """Par, nudillo y tornapuntas. `z` es el piso de la sala."""
    zb, x1 = z+ALERO-N2, A-G
    box(p, M, 0, f, zb-.02, 2*x1, .2, .28, MADERO, .012)
    for s in S:
        strip(p, M, s*(x1+.1), zb+.35, s*1.2, zb+3.3, f, .24, .18, MADERO, .01)
        if not p.sencilla:
            strip(p, M, s*3.9, zb+.1, s*2.6, zb+2.4, f, .16, .14, MADERO, .008)
            box(p, K, s*(x1-.06), f, zb-.36, .3, .4, .44, CLARA[1], .02)
    box(p, M, 0, f, zb+2.3, 5.6, .14, .2, MADERO, .01)
    box(p, M, 0, f, zb+3.25, 2.6, .18, .2, MADERO, .01)
    if not p.sencilla:
        box(p, M, 0, f, zb+1.2, .18, .16, 2.3, MADERO, .01)
        for s in S:
            box(p, Q, s*2.4, f, zb+1.2, .05, .04, 2.2, FIERRO, 0)
        for s in S:
            p.tubo(Q, [(s*3.2, f+.02, zb-.16), (s*3.2, f+.02, zb-.55)], .01, 4, color='#1c1d20')
            p.torno(Q, (s*3.2, f+.02, zb-.72), [(.09, 0), (.1, .02), (.07, .16), (.03, .18)], 12, color='#26282c')
            p.torno('luz', (s*3.2, f+.02, zb-.74), [(0, 0), (.08, .012), (.08, .03)], 10, color=LUZ_)


def escalera(p):
    """Tres tramos del brazo de atrás: la escalera grande, que sube de piso en piso por el mismo ojo. El origen es el centro de los tres tramos y `f` corre hacia afuera."""
    F0, L3 = -6.3, LARGO*1.5
    for i in range(3):
        m = F0+LARGO*(i+.5)
        for s in S:
            x = s*3.3
            box(p, K, x, m-LARGO/2, .22, .96, .96, .44, TOSCA[3], .02)
            silleria_pilar(p, x, m-LARGO/2, .44, 2.5, .4, 17+i+s)
            box(p, K, x, m-LARGO/2, 2.58, .98, .98, .18, CLARA[2], .02)
            box(p, N_, x, m-LARGO/2, 4.1, .78, .78, 2.95, CAL_, 0)
            p.mover(x, m, 0, giro=90)
            rebanado(p, N_, LARGO-.8, 2.66, 1.6, -.32, .32, .3, CAL_, 12, tope=5.66)
            p.mover()
            p.mover(s*5.48, m, 0)
            rebanado(p, COCIDO, 3.72, 4.45, .85, -LARGO/2, LARGO/2, .1, BOVEDA, 10)
            p.mover()
            lampara(p, s*5.5, m, 5.25, .7)
        cercha(p, m-LARGO/2, N2)
    x1, W = A-G, 1.7
    for z, a, b, k in ((N1, F0+6.0, F0+11.0, 1), (N2, F0+5.5, F0+10.6, 2)):
        # Losa en U alrededor del ojo.
        for u, v, c, d in ((-x1, -W, -L3, L3), (W, x1, -L3, L3), (-W, W, -L3, a), (-W, W, b, L3)):
            box(p, Q, (u+v)/2, (c+d)/2, z-.17, v-u, d-c, .32, BLANCO, 0)
            tablado(p, u, v, c, d, z+.004, k)
        for s in S:
            box(p, K, s*(W+.03), (a+b)/2, z-.15, .07, b-a, .34, CLARA[2], 0)
        if k == 2:
            riel(p, (-W-.08, a-.08), (W+.08, a-.08), z)
            for s in S:
                riel(p, (s*(W+.08), a-.08), (s*(W+.08), b), z)
    # Dos tiros rectos de piedra, uno encima del otro.
    for z0, f0, n, alza, hasta in ((0, F0+.5, 35, N1/35, None), (N1, F0+2.5, 27, (N2-N1)/27, F0+6.0)):
        g = .3
        for i in range(n):
            f, h = f0+g*(i+.5), z0+alza*(i+1)
            suelo = z0 if hasta is None or f < hasta else max(z0, h-.62)
            if p.sencilla and i % 3:
                continue
            k = 3 if p.sencilla else 1
            box(p, K, 0, f+(g if p.sencilla else 0), (h+suelo)/2-.02, 2*W-.1, g*k+.01, h-suelo-.03, CLARA[3], 0)
            box(p, K, 0, f+.02+(g if p.sencilla else 0), h-.025, 2*W-.06, g*k+.05, .05, CLARA[i % 5], 0 if p.sencilla else .012)
        for s in S:
            a, b = (s*(W-.02), f0, z0), (s*(W-.02), f0+g*n, z0+alza*n)
            alto = .96
            p.tubo(M, [(a[0], a[1]-.1, a[2]+alto), (b[0], b[1], b[2]+alto+.02)], .045, 9, color=MADERO)
            m = n//3 if p.sencilla else n
            for i in range(m):
                t = (i+.5)/m
                f, z = a[1]+(b[1]-a[1])*t, a[2]+(b[2]-a[2])*t
                p.tubo(Q, [(a[0], f, z+.02), (a[0], f, z+alto)], .012, 5, color=FIERRO)
            box(p, K, a[0], a[1]-.12, z0+.58, .3, .3, 1.16, CLARA[1], .02)
            p.torno(K, (a[0], a[1]-.12, z0+1.16), [(.2, 0), (.2, .05), (.08, .1), (.15, .24), (.1, .36), (0, .4)], 14, color=CLARA[2])
            # El costado macizo del tiro.
            q = [(a[1], z0), (b[1], z0 if hasta is None else b[2]-.6), (b[1], b[2]), (a[1], z0+.1)]
            if hasta is not None:
                q = [(a[1], z0), (hasta, z0), (hasta, a[2]+(hasta-a[1])*(b[2]-a[2])/(b[1]-a[1])-.62), (b[1], b[2]-.5), (b[1], b[2]), (a[1], z0+.1)]
            p.malla(N_, [(s*(W+.02), f, z) for f, z in q], [tuple(range(len(q)))], color=CAL_)
            me = p.partes[-1][0]
            if me.polygons[0].normal.x*s < 0:
                me.flip_normals()
        if hasta is None:
            box(p, N_, 0, f0+g*n-.05, N1/2-.2, 2*W, .1, N1-.4, CAL_, 0)
        else:
            a, b = hasta, f0+g*n
            za, zb = z0+(a-f0)/g*alza-.62, z0+(b-f0)/g*alza-.62
            p.malla(N_, [(-W, a, za), (W, a, za), (W, b, zb), (-W, b, zb)], [(0, 1, 2, 3)], color=CAL_)
            if p.partes[-1][0].polygons[0].normal.z > 0:
                p.partes[-1][0].flip_normals()
            box(p, N_, 0, hasta-.05, (z0+za)/2, 2*W, .1, max(.1, za-z0), CAL_, 0)
    box(p, Q, 0, 0, N2-.345, 2*x1, LARGO*3, .01, BLANCO, 0) if False else None


def cerca(p):
    """Tramo del muro que encierra los patios. El cero es el terreno de afuera; por dentro el muro puede bajar más."""
    L2, Z0, Z1 = LARGO/2, -7.2, 3.1
    for g, k in ((0, 1), (180, 2)):
        p.mover(0, 0, 0, giro=g)
        silleria(p, -L2, L2, Z0, Z1, .3, (), .95, .52, 100+k, TOSCA, PESOS_T, plana=True, junta=.014)
        p.mover()
    box(p, K, 0, 0, (Z0+Z1)/2, LARGO, .56, Z1-Z0, TOSCA[1], 0)
    for s in S:
        strip_f(p, s)
    for z in (Z1-.42, Z1-.05):
        box(p, K, 0, 0, z, LARGO, .72, .12, LADRI[0], 0)
    box(p, K, -L2, 0, (Z0+Z1)/2+.1, .8, .86, Z1-Z0+.2, TOSCA[0], .02)
    box(p, K, -L2, 0, Z1+.3, .98, 1.04, .18, CLARA[1], .02)


def strip_f(p, s):
    """Albardilla de teja, una vertiente por lado."""
    L2 = LARGO/2
    faldon(p, (-L2, s*.5, 3.08), (L2, s*.5, 3.08), (L2, 0, 3.4), (-L2, 0, 3.4), paso=.27, forro='#b0634a', semilla=s+3)


def garita(p):
    """Torreón de esquina con troneras y techo de cono, desde donde vigilaban."""
    n = 8 if p.sencilla else 20
    p.torno(K, (0, 0, -7.2), [(1.35, 0), (1.35, 10.2), (1.35, 10.3)], n, color=TOSCA[0], suave=50)
    p.torno(K, (0, 0, 3.0), [(1.35, 0), (1.5, .15), (1.5, .3), (1.66, .45), (1.66, .62), (1.58, .66), (1.58, 2.7), (1.72, 2.8), (1.72, 3.0)], n, color=TOSCA[2], suave=30)
    p.torno(T, (0, 0, 5.95), [(1.95, 0), (1.9, .06), (.12, 1.55), (.1, 1.6)], n, color='#eccaa2', suave=40)
    p.torno(K, (0, 0, 7.45), [(.12, 0), (.16, .1), (.18, .22), (.1, .36), (.02, .44), (.015, .8)], 10, color=CLARA[2])
    for i in range(6):
        g = i*pi/3+.3
        p.mover(1.585*sin(g), 1.585*cos(g), 0, giro=g*180/pi)
        box(p, Q, 0, 0, 4.7, .17, .03, 1.1, '#1d1f22', 0)
        if not p.sencilla:
            for s in S:
                box(p, K, s*.16, .01, 4.7, .15, .06, 1.3, LADRI[i % 5], 0)
            box(p, K, 0, .01, 5.33, .5, .07, .16, LADRI[2], 0)
        p.mover()
    if p.sencilla:
        return
    r, pts, caras, tinta = Random('garita'), [], [], []
    for j in range(20):
        z = -7.2+.5*j
        for i in range(12):
            a, b = (i+(j % 2)*.5)*pi/6+.012, (i+1+(j % 2)*.5)*pi/6-.012
            o = len(pts)
            pts += [(1.375*sin(a), 1.375*cos(a), z+.015), (1.375*sin(b), 1.375*cos(b), z+.015), (1.375*sin(b), 1.375*cos(b), z+.485), (1.375*sin(a), 1.375*cos(a), z+.485)]
            caras.append((o, o+1, o+2, o+3))
            tinta.append(hexa_(r.choice(TOSCA)))
    p.malla(K, pts, caras, color=tinta, suave=50)
    me = p.partes[-1][0]
    for g in me.polygons:
        if g.normal.x*g.center.x+g.normal.y*g.center.y < 0:
            g.flip()


def reja(p):
    """Tramo del cerramiento sobre la Séptima: zócalo de piedra, barrotes y su machón."""
    L2 = LARGO/2
    box(p, K, 0, 0, .2, LARGO, .5, 1.1, CLARA[3], 0)
    for g in (0, 180):
        p.mover(0, 0, 0, giro=g)
        silleria(p, -L2, L2, -.35, .75, .262, (), .9, .36, 120+g, CLARA, PESOS_C)
        p.mover()
    box(p, K, 0, 0, .82, LARGO, .64, .16, CLARA[2], .02)
    box(p, K, -L2, 0, 1.55, .76, .76, 3.8, CLARA[1], .02)
    box(p, K, -L2, 0, 3.5, .94, .94, .16, CLARA[2], .02)
    p.torno(K, (-L2, 0, 3.58), [(.3, 0), (.14, .06), (.14, .14), (.28, .3), (.3, .44), (.2, .6), (0, .68)], 14, color=CLARA[2])
    n = 6 if p.sencilla else 24
    for i in range(n):
        x = -L2+.5+(LARGO-.9)*i/(n-1)
        p.tubo(Q, [(x, 0, .88), (x, 0, 2.95)], .016, 5, color=FIERRO)
        if not p.sencilla:
            p.torno(Q, (x, 0, 2.95), [(.016, 0), (.036, .04), (0, .17)], 5, color=ORO if i % 4 == 0 else FIERRO)
    for z in (1.05, 2.3, 2.75):
        box(p, Q, .02, 0, z, LARGO-.7, .05, .045, FIERRO, 0)


PARTS = dict(crujia=crujia, testero=testero, fachada=fachada, tambor=tambor, rotonda=rotonda, nave0=nave0, nave1=nave1, nave2=nave2, escalera=escalera, cerca=cerca, garita=garita, reja=reja)
