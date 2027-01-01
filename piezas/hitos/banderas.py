"""Monumento a las Banderas: las columnas con sus seis mujeres de piedra, las astas, las veintiuna banderas y las eras de flores.

Las banderas nacen pegadas al asta: `x` corre hacia la punta. El juego las mueve con el viento.
"""
from math import cos, pi, radians, sin
from random import Random

import tallas
from naves import en
from sitio import C, K, S, box
from tallas import bola, cabeza, mano, melena, tramo, tunica

NAME, PREFIX, PITCH, PESO = 'banderas', 'ban_', (14, 30), 7_000_000
# Concreto teñido que imita piedra: rosado en la columna, hueso en las mujeres. El asta es acero pintado.
E, I = 'estuco', 'liso'
ROSA, ROSA_V, ROSA_H, HUESO, GRIS = '#d2a78f', '#e0bda6', '#a2735f', '#e6dac2', '#e6ddcb'
BLANCO = '#e9e8e2'
ASTA, CENTRO = 23.5, 28.


# ------------------------------------------------------------------ las mujeres
def _mujer(tema):
    """Túnica ceñida bajo el pecho, pelo suelto y lo que trae en las manos."""
    def cuerpo(b):
        tunica(b, [(0, -.01, 1.56, .13, .09), (0, 0, 1.47, .2, .12), (0, .025, 1.34, .175, .145), (0, .005, 1.17, .135, .115), (0, 0, .98, .19, .145), (0, .01, .6, .165, .14), (0, .01, .25, .17, .15), (0, .02, .03, .215, .19)], 9, .017)
        for q in (-1, 1):
            bola(b, (q*.07, .15, .035), (.045, .09, .035))
        tramo(b, (0, -.005, 1.52), (0, .012, 1.66), .05, .045)
        # Un pliegue de la túnica cae del hombro a la cadera.
        for i in range(9):
            g = i/8
            tramo(b, (.15-.27*g, .1+.05*sin(pi*g), 1.5-.5*g), (.15-.27*(g+.125), .1+.05*sin(pi*(g+.125)), 1.5-.5*(g+.125)), .032, .032, 8)

    def rostro(b):
        cabeza(b, (0, .03, 1.76), .1)
        melena(b, (0, .025, 1.77), .103)

    def brazo(b, q, codo, puno, hacia=(0, .4, 1)):
        tramo(b, (q*.185, -.005, 1.46), codo, .056, .047)
        tramo(b, codo, puno, .046, .034)
        mano(b, puno, hacia, (q, 0, 0), .9)

    def cosa(b):
        if tema == 0:      # la espada, con la punta en el piso
            brazo(b, 1, (.25, .06, 1.2), (.05, .2, 1.1), (-.6, .3, -.6))
            brazo(b, -1, (-.25, .06, 1.2), (-.05, .2, 1.1), (.6, .3, -.6))
            tramo(b, (0, .23, 1.16), (0, .23, .05), .03, .018, 8)
            tramo(b, (-.13, .23, 1.02), (.13, .23, 1.02), .024, .024, 8)
            bola(b, (0, .23, 1.2), .04)
        elif tema == 1:    # el pergamino abierto
            brazo(b, 1, (.26, .06, 1.22), (.17, .2, 1.32))
            brazo(b, -1, (-.26, .06, 1.22), (-.17, .2, 1.0), (0, .5, -.8))
            for z in (1.36, .96):
                tramo(b, (-.19, .24, z), (.19, .24, z), .035, .035, 10)
            for i in range(9):
                tramo(b, (-.15+.0375*i, .235, 1.34), (-.15+.0375*i, .235, .98), .024, .024, 6)
        elif tema == 2:    # el libro contra el pecho
            brazo(b, 1, (.26, .05, 1.2), (.08, .19, 1.2), (-.9, .2, .2))
            brazo(b, -1, (-.26, .05, 1.2), (-.08, .19, 1.3), (.9, .2, .2))
            for i in range(7):
                tramo(b, (-.09+.03*i, .2, 1.17), (-.09+.03*i, .2, 1.41), .03, .03, 6)
        elif tema == 3:    # el maíz
            brazo(b, 1, (.27, .03, 1.18), (.2, .1, .94), (0, .3, -1))
            brazo(b, -1, (-.26, .08, 1.2), (-.1, .22, 1.3), (.3, .3, .9))
            for x in (-.12, -.02, .07):
                tramo(b, (x*.6, .2, 1.12), (x, .22, 1.34), .03, .05, 10)
                tramo(b, (x, .22, 1.34), (x*1.25, .22, 1.52), .05, .02, 10)
                for q in (-1, 1):
                    tramo(b, (x*.7, .2, 1.16), (x+q*.06, .24, 1.42), .028, .008, 6)
        elif tema == 4:    # la rueda
            brazo(b, 1, (.27, .06, 1.2), (.17, .19, 1.02), (-.3, .4, -.8))
            brazo(b, -1, (-.27, .06, 1.2), (-.17, .19, 1.02), (.3, .4, -.8))
            for i in range(20):
                a, c = 2*pi*i/20, 2*pi*(i+1)/20
                tramo(b, (.23*cos(a), .24, .98+.23*sin(a)), (.23*cos(c), .24, .98+.23*sin(c)), .03, .03, 7)
            for i in range(6):
                a = 2*pi*i/6+.3
                tramo(b, (0, .24, .98), (.23*cos(a), .24, .98+.23*sin(a)), .018, .018, 6)
            bola(b, (0, .24, .98), .055)
        else:              # el globo de la ciencia, en alto
            brazo(b, 1, (.27, .05, 1.21), (.07, .2, 1.27), (-.3, .2, .9))
            brazo(b, -1, (-.27, .02, 1.18), (-.21, .09, .93), (0, .3, -1))
            bola(b, (.02, .23, 1.45), .1)
            tramo(b, (-.09, .24, 1.38), (.13, .24, 1.52), .016, .016, 7)
    return [cuerpo, rostro, cosa]


def _hoja(p, r, g, z, alto, w, sale, c):
    """Hoja de acanto: sube pegada al fuste, con lóbulos en el borde y nervio al medio, y se enrosca hacia afuera en la punta."""
    n, m = (4, 2) if p.sencilla else (15, 4)
    pts, caras, ro = [], [], sale/1.87
    recto = alto-ro
    for i in range(n+1):
        t = i/n
        a = pi*.83*max(0, (t-.62)/.38)
        q, h = (0, recto*t/.62) if t <= .62 else (ro*(1-cos(a)), recto+ro*sin(a))
        ancho = w*(.66+.42*sin(pi*min(1, t*1.15)))*(1-.62*max(0, (t-.66)/.34)**1.4)*(1 if p.sencilla else 1+.17*abs(sin(t*3.5*pi)))
        for j in range(m+1):
            u = 2*j/m-1
            k = .034*(1-abs(u))**1.5+.012*(1-u*u)
            # El lomo de la hoja mira hacia donde va la curva.
            pts.append((ancho/2*u, r+.012+q+k*cos(a), z+h+k*sin(a)*.6-.03*u*u*t))
    for i in range(n):
        for j in range(m):
            o = i*(m+1)+j
            caras.append((o, o+1, o+m+2, o+m+1))
    with en(p, 0, 0, giro=g):
        p.malla(E, pts, caras, color=c, suave=46)
        if not p.sencilla:
            # El envés solo se ve en la punta que se enrosca.
            o = 9*(m+1)
            p.malla(E, [(x, f-.02, z_-.008) for x, f, z_ in pts[o:]], [q[::-1] for q in caras[:(n-9)*m]], color=ROSA_H, suave=50)


def _fuste(p, z0, z1, r0, r1, lobulos=12):
    """Fuste acanalado."""
    n = lobulos*(2 if p.sencilla else 6)
    filas = [(r, z) for r, z in ((r0, z0), (r1, z1))]
    pts = []
    for r, z in filas:
        for i in range(n):
            a = 2*pi*i/n
            k = r*(1-.055*(1-abs(cos(lobulos*a/2)))**1.5)
            pts.append((k*sin(a), k*cos(a), z))
    p.malla(E, pts, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], color=ROSA, suave=40)


def _columna(p, asta):
    fino, n = not p.sencilla, 14 if p.sencilla else 44
    # Base de concreto en dos anillos y un cono bajo.
    p.torno(C, (0, 0, 0), [(1.62, -.3), (1.62, .1), (1.58, .14), (1.34, .14), (1.3, .2), (.94, .46), (.9, .46), (.9, .58), (.86, .62), (.5, .62)], n, color=GRIS)
    z = .62
    for i in range(6):
        g = i*60
        # Volutas entre una y otra mujer.
        with en(p, 0, 0, z, giro=g+30):
            p.torno(E, (0, .58, .125), [(.125, -.12), (.125, .12)], 10 if p.sencilla else 20, ladeo=90, color=ROSA_V)
            if fino:
                for s in S:
                    for r, a in ((.125, .03), (.08, .042), (.04, .055)):
                        p.torno(E, (s*.12, .58, .125), [(r, 0), (r-.012, a)], 18, ladeo=90*s, color=ROSA if r != .08 else ROSA_H)
        with en(p, 0, 0, z, giro=g):
            p.mover(0, .5, 0)
            tallas.talla(p, f'mujer{i}', _mujer(i), HUESO, E, grano=.0135, caras=3300, lejos=230, suave=2)
            p.mover()
    _fuste(p, z, 2.95, .5, .46)
    for zz, alto, r, sale, k in ((2.42, .66, .46, .36, 9), (3.28, .52, .41, .27, 8), (3.95, .44, .355, .22, 8)):
        w = 2*pi*r/k
        for j in range(k):
            # Dos órdenes: la de atrás asoma más alta entre las de adelante.
            _hoja(p, r-.02, 360*(j+.5)/k, zz+.05, alto, w*.95, sale*.8, ROSA)
            _hoja(p, r+.02, 360*j/k, zz, alto*.78, w*1.02, sale, ROSA_V)
        p.torno(E, (0, 0, 0), [(r, zz-.05), (r+.045, zz-.03), (r+.045, zz+.02), (r, zz+.04)], n, color=ROSA_V, tapas=False)
        p.torno(E, (0, 0, 0), [(r-.02, zz+alto+.05), (r+.07, zz+alto+.08), (r+.07, zz+alto+.13), (r-.06, zz+alto+.16)], n, color=ROSA_V, tapas=False)
    _fuste(p, 2.95, 3.78, .42, .39)
    _fuste(p, 3.78, 4.44, .36, .33)
    p.torno(E, (0, 0, 0), [(.33, 4.44), (.2, 4.58), (0, 4.58)], n, color=ROSA_V, tapas=False)
    # El asta, en tres tramos.
    p.torno(I, (0, 0, 0), [(.15, 4.45), (.15, 11), (.12, 11.15), (.12, 17.5), (.09, 17.65), (.075, asta)], 8 if p.sencilla else 16, color=BLANCO)
    if fino:
        for h in (4.7, 11.05, 17.55):
            p.torno(I, (0, 0, h), [(.19, -.07), (.19, .07)], 16, color='#d8d7d0')
        p.torno(I, (0, .17, 5.1), [(.03, 0), (.03, .3)], 8, color='#8d8b84')
    p.torno(I, (0, 0, asta), [(.05, 0), (.13, .09), (.13, .17), (.05, .27), (0, .29)], 8 if p.sencilla else 14, color='#d8b45a')


def asta(p):
    _columna(p, ASTA)


def centro(p):
    _columna(p, CENTRO)


# ------------------------------------------------------------------ las banderas
AZUL, CIELO, ROJO, VERDE, ORO, NEGRO, B = '#24468f', '#7fb4dc', '#c4353a', '#2f7d4b', '#f0c33c', '#22201f', '#f5f2ea'
horiz = lambda *fr: ('h', fr)
vert = lambda *fr: ('v', fr)
PAISES = {
    'colombia': (horiz((.5, ORO), (.25, AZUL), (.25, ROJO)), []),
    'venezuela': (horiz((1/3, ORO), (1/3, AZUL), (1/3, ROJO)), [('arco', .5, .5, B)]),
    'ecuador': (horiz((.5, ORO), (.25, AZUL), (.25, ROJO)), [('disco', .5, .52, .15, '#a9794a'), ('disco', .5, .52, .1, CIELO)]),
    'argentina': (horiz((1/3, CIELO), (1/3, B), (1/3, CIELO)), [('sol', .5, .5, .1, ORO)]),
    'bolivia': (horiz((1/3, ROJO), (1/3, ORO), (1/3, VERDE)), []),
    'brasil': (horiz((1, VERDE),), [('rombo', .5, .5, .4, .4, ORO), ('disco', .5, .5, .2, AZUL)]),
    'chile': (horiz((.5, B), (.5, ROJO)), [('caja', 0, .5, .333, 1, AZUL), ('estrella', .167, .75, .13, B)]),
    'costa_rica': (horiz((1/6, AZUL), (1/6, B), (1/3, ROJO), (1/6, B), (1/6, AZUL)), []),
    'cuba': (horiz((.2, AZUL), (.2, B), (.2, AZUL), (.2, B), (.2, AZUL)), [('cuña', .5, ROJO), ('estrella', .16, .5, .12, B)]),
    'salvador': (horiz((1/3, AZUL), (1/3, B), (1/3, AZUL)), [('disco', .5, .5, .09, '#cfae55'), ('disco', .5, .5, .055, '#8fb7a0')]),
    'estados_unidos': (horiz(*[(1/13, ROJO if i % 2 == 0 else B) for i in range(13)]), [('caja', 0, 6/13, .4, 1, AZUL), *[('estrella', .05+.075*i, .54+.1*j, .03, B) for i in range(5) for j in range(5)]]),
    'guatemala': (vert((1/3, CIELO), (1/3, B), (1/3, CIELO)), [('disco', .5, .5, .1, '#6f9a5a'), ('disco', .5, .5, .06, B)]),
    'haiti': (horiz((.5, AZUL), (.5, ROJO)), [('caja', .36, .32, .64, .68, B), ('disco', .5, .5, .09, VERDE)]),
    'honduras': (horiz((1/3, CIELO), (1/3, B), (1/3, CIELO)), [('estrella', x, y, .05, CIELO) for x, y in ((.5, .5), (.38, .58), (.62, .58), (.38, .42), (.62, .42))]),
    'mexico': (vert((1/3, VERDE), (1/3, B), (1/3, ROJO)), [('disco', .5, .5, .11, '#8a6a3c'), ('disco', .5, .45, .06, '#5f8a54')]),
    'nicaragua': (horiz((1/3, CIELO), (1/3, B), (1/3, CIELO)), [('disco', .5, .5, .09, ORO), ('disco', .5, .5, .065, B)]),
    'panama': (horiz((1, B),), [('caja', .5, .5, 1, 1, ROJO), ('caja', 0, 0, .5, .5, AZUL), ('estrella', .25, .75, .12, AZUL), ('estrella', .75, .25, .12, ROJO)]),
    'paraguay': (horiz((1/3, ROJO), (1/3, B), (1/3, AZUL)), [('disco', .5, .5, .1, '#7fa06a'), ('disco', .5, .5, .07, B), ('estrella', .5, .5, .05, ORO)]),
    'peru': (vert((1/3, ROJO), (1/3, B), (1/3, ROJO)), []),
    'dominicana': (horiz((1, B),), [('caja', 0, .59, .41, 1, AZUL), ('caja', .59, .59, 1, 1, ROJO), ('caja', 0, 0, .41, .41, ROJO), ('caja', .59, 0, 1, .41, AZUL)]),
    'uruguay': (horiz(*[(1/9, B if i % 2 == 0 else AZUL) for i in range(9)]), [('caja', 0, 4/9, .36, 1, B), ('sol', .18, .72, .12, ORO)]),
}
LARGO, ALTO = 3.6, 2.3


def _corta(pol, e, v, mayor):
    """Lo que queda de un polígono convexo de un lado de la recta `x[e] = v`."""
    fuera, n = [], len(pol)
    for i in range(n):
        a, b = pol[i], pol[(i+1) % n]
        da, db = (a[e]-v, b[e]-v) if mayor else (v-a[e], v-b[e])
        if da >= 0:
            fuera.append(a)
        if da*db < 0:
            k = da/(da-db)
            fuera.append((a[0]+(b[0]-a[0])*k, a[1]+(b[1]-a[1])*k))
    return fuera


def _area(q):
    return sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(q, q[1:]+q[:1]))/2


def bandera(nombre):
    (sentido, franjas), encima = PAISES[nombre]
    K = ALTO/LARGO

    def capas(sencilla):
        """Cada color como polígonos convexos en (u, v), del fondo hacia arriba."""
        q = 0
        for ancho, color in franjas:
            a, b = q, q+ancho
            q = b
            yield 0, color, [[(0, 1-b), (1, 1-b), (1, 1-a), (0, 1-a)] if sentido == 'h' else [(a, 0), (b, 0), (b, 1), (a, 1)]]
        for j, (tipo, *d) in enumerate(encima):
            z, color = 1+min(j, 2), d[-1]
            if tipo == 'caja':
                x0, y0, x1, y1 = d[:4]
                yield z, color, [[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]]
            elif tipo == 'cuña':
                yield z, color, [[(0, 0), (d[0], .5), (0, 1)]]
            elif tipo == 'rombo':
                x, y, rx, ry = d[:4]
                yield z, color, [[(x-rx, y), (x, y-ry), (x+rx, y), (x, y+ry)]]
            elif tipo in ('disco', 'sol'):
                x, y, r = d[:3]
                n = 8 if sencilla else 24
                aro = [(x+r*(1 if tipo == 'disco' or i % 2 else .66)*cos(2*pi*i/n)*K, y+r*(1 if tipo == 'disco' or i % 2 else .66)*sin(2*pi*i/n)) for i in range(n)]
                yield z, color, [aro] if tipo == 'disco' else [[(x, y), aro[i], aro[(i+1) % n]] for i in range(n)]
            elif sencilla:
                continue
            else:
                centros = [(d[0], d[1], d[2])] if tipo == 'estrella' else [(d[0]+.19*cos(radians(20+20*i))*K, d[1]-.09+.19*sin(radians(20+20*i)), .028) for i in range(8)]
                for x, y, r in centros:
                    aro = [(x+r*(1 if i % 2 == 0 else .42)*sin(pi*i/5)*K, y+r*(1 if i % 2 == 0 else .42)*cos(pi*i/5)) for i in range(10)]
                    yield z, color, [[(x, y), aro[i], aro[(i+1) % 10]] for i in range(10)]

    def hacer(p):
        # Una tela al aire no se hace sombra a sí misma.
        p.alcance = .001
        # Todo se corta con la misma cuadrícula: así el escudo se dobla igual que la tela que lleva debajo.
        nu, nv = (8, 2) if p.sencilla else (20, 6)
        for z, color, pols in capas(p.sencilla):
            pts, caras = [], []
            for pol in pols:
                if _area(pol) < 0:
                    pol = pol[::-1]
                us, vs = [a for a, _ in pol], [b for _, b in pol]
                for i in range(int(min(us)*nu+1e-6), nu):
                    if i/nu >= max(us)-1e-6:
                        break
                    tira = _corta(_corta(pol, 0, i/nu, True), 0, (i+1)/nu, False)
                    for j in range(int(min(vs)*nv+1e-6), nv):
                        if j/nv >= max(vs)-1e-6 or len(tira) < 3:
                            break
                        q = _corta(_corta(tira, 1, j/nv, True), 1, (j+1)/nv, False)
                        q = [a for a, b in zip(q, q[1:]+q[:1]) if abs(a[0]-b[0])+abs(a[1]-b[1]) > 1e-6]
                        if len(q) < 3 or _area(q) < 1e-7:
                            continue
                        for lado in S:
                            o = len(pts)
                            # Cae un poco hacia la punta; el resto lo pone el viento.
                            pts += [(LARGO*u, lado*(.004+.01*z), (v-1)*ALTO-.16*u*u) for u, v in q]
                            c = tuple(range(o, o+len(q)))
                            caras.append(c if lado > 0 else c[::-1])
            p.malla('tela', pts, caras, color=color, suave=60)
    hacer.__doc__ = f'Bandera: {nombre}.'
    return hacer


# ------------------------------------------------------------------ las eras de flores
ERA0, ERA1, ABRE = 6.6, 13.1, radians(11.6)
ERA = (ERA0+ERA1)/2


def era(p):
    """Una raya del sol de flores: sardinel de ladrillo claro, tierra y matas bajas. Nace en la mitad de su largo."""
    def q(r, t):
        return r*sin(t), r*cos(t)-ERA
    n, h = (1, 1) if p.sencilla else (6, 3), ABRE/2
    for s in S:
        a, b = q(ERA0, s*h), q(ERA1, s*h)
        giro = s*h*180/pi
        box(p, K, (a[0]+b[0])/2, (a[1]+b[1])/2, .05, .14, ERA1-ERA0, .22, '#d8c8a4', .012, giro=giro)
    for r in (ERA0+.07, ERA1-.07):
        box(p, K, 0, r*cos(h/2)-ERA, .05, 2*r*sin(h)+.1, .14, .22, '#cdbb94', .012)
    for j in range(2):
        r0, r1 = ERA0+(ERA1-ERA0)*j/2, ERA0+(ERA1-ERA0)*(j+1)/2
        p.malla('tierra', [(*q(r0, -h), .1), (*q(r0, h), .1), (*q(r1, h), .1), (*q(r1, -h), .1)], [(0, 1, 2, 3)], color='#8a6a4e')
    az = Random('era')
    VERDES = ('#4f7a35', '#6a9444', '#3f6a30', '#7aa352')

    def sitio_():
        while True:
            r, t = (ERA0**2+(ERA1**2-ERA0**2)*az.random())**.5, h*.93*(2*az.random()-1)
            if ERA0+.28 < r < ERA1-.28:
                return q(r, t)

    def flor(x, f, z, e, g):
        """Corola de cinco pétalos recogidos hacia el centro."""
        pts = [(x, f, z-.012)]+[(x+e*(1 if u % 2 else .55)*cos(g+pi*u/5), f+e*(1 if u % 2 else .55)*sin(g+pi*u/5), z+(.006 if u % 2 else .016)) for u in range(10)]
        p.malla('esmalte', pts, [(0, 1+u, 1+(u+1) % 10) for u in range(10)], color='#ffffff')
    if p.sencilla:
        for i in range(190):
            x, f = sitio_()
            g, k = az.random()*6.28, .2*az.uniform(.8, 1.3)
            c, s = k*cos(g), k*sin(g)
            p.malla('liso', [(x-c, f-s, .12), (x+s*.6, f-c*.6, .15), (x+c, f+s, .22), (x-s*.6, f+c*.6, .2)], [(0, 1, 2, 3)], color=VERDES[i % 4])
            p.malla('esmalte', [(x-c*.6, f-s*.6, .25), (x+s*.5, f-c*.5, .25), (x+c*.6, f+s*.6, .27), (x-s*.5, f+c*.5, .26)], [(0, 1, 2, 3)], color='#ffffff')
        return
    for i in range(235):
        # Mata redonda: hojas angostas que salen del pie y se abren, y un ramo de flores arriba.
        x, f = sitio_()
        alto = az.uniform(.13, .24)
        for w in range(7):
            g, l = w*2*pi/7+az.random()*.6, az.uniform(.1, .17)
            c, s, a = cos(g), sin(g), .032
            p.malla('hoja' if w % 2 else 'liso', [(x+.015*c, f+.015*s, .1), (x+l*.55*c+a*s, f+l*.55*s-a*c, .1+alto*.62), (x+l*c, f+l*s, .1+alto*.7), (x+l*.55*c-a*s, f+l*.55*s+a*c, .1+alto*.62)], [(0, 1, 2, 3)], color=VERDES[(i+w) % 4])
        for w in range(3):
            g, l = az.random()*6.28, az.uniform(.02, .1)
            flor(x+l*cos(g), f+l*sin(g), .1+alto+az.uniform(-.02, .04), az.uniform(.04, .062), az.random()*6.28)


PARTS = dict(asta=asta, centro=centro, era=era, **{n: bandera(n) for n in PAISES})
SIN_PISO = set(PARTS)
LIMITES = {n: (42000, 5200) if n in ('asta', 'centro') else (11500, 1600) for n in PARTS}
ALCANCE = {n: .9 for n in PARTS}
