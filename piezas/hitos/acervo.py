"""Lo que guarda el Museo Nacional: el aerolito de la rotonda, la piedra y el barro antiguos, los oficios, las celdas y los cuadros.

Todo es invención propia en el espíritu de lo que hay en un museo así: ninguna pieza copia una obra con autor.
Las piezas de piso nacen en su centro; los cuadros, en el medio de su espalda, contra el muro.
"""
from math import cos, pi, sin
from random import Random

from cantera import _frente
from quinta import letrero
from sitio import *

NAME, PREFIX, PITCH = 'acervo', 'ace_', (12, 12)
PESO = 20_000_000
Q = 'liso'
PIEDRA, BARRO, NEGRO, ORO, CAOBA, CREMA = '#9b8f7d', '#a5603c', '#1f2024', '#c99a3e', '#5b3524', '#efe7d6'
BASE, GRIS = '#dcd3c2', '#6f747b'
CUADROS = ('sabana', 'tranvia', 'frutas', 'tejedora', 'boyero', 'paramo', 'condor', 'plaza', 'rio', 'salto', 'gato', 'noche', 'colibri', 'cafetal', 'baile')
LIMITES = {**dict(meteorito=(12000, 900), busto_a=(9000, 900), busto_b=(9000, 900), busto_c=(9000, 900), guardian=(9000, 900), felino=(8000, 800), urnas=(9000, 1000), vasijas=(12000, 1200), telar=(9000, 900), bici=(9000, 1100), chiva=(12000, 1500), radio=(9000, 900),
                  mascaras=(9000, 1000), musica=(11000, 1200), celda_presa=(7000, 800), celda_hojas=(8000, 900), celda_mapa=(8000, 900), celda_hilos=(9000, 1150), atril=(1500, 200), panel=(600, 100)),
           **{f'c_{n}': (5000, 900) for n in CUADROS}}
SIN_PISO = tuple(f'c_{n}' for n in CUADROS)


def liso(p, pts, c, y=0.):
    """Mancha plana de color que mira al frente."""
    p.malla(Q, [(x, y, z) for x, z in pts], [tuple(range(len(pts)))], color=c)
    _frente(p)


def elipse(x, z, a, b=None, n=18, g=0.):
    b = b or a
    return [(x+a*cos(t)*cos(g)-b*sin(t)*sin(g), z+a*cos(t)*sin(g)+b*sin(t)*cos(g)) for t in (2*pi*i/n for i in range(n))]


def pedestal(p, w=.9, d=.9, h=.9, c=BASE):
    box(p, Q, 0, 0, .05, w-.06, d-.06, .1, NEGRO, 0)
    box(p, Q, 0, 0, .1+(h-.1)/2, w, d, h-.1, c, .012)


def rotulo(p, x, f, z, w=.24, h=.14):
    """Ficha de sala: un cartón claro con sus renglones."""
    p.caja(Q, (x, f, z), (w, .012, h), cabeceo=-35, color='#f4efe4', bisel=.003)
    for i in range(0 if p.sencilla else 4):
        box(p, Q, x-.02*(i % 2), f+.006+.012*(1.5-i)*.6, z+.009+.018*(1.5-i), w*(.7 if i else .5), .002, .006, '#4a4540', 0, cabeceo=-35)


def torneado(p, x, f, z, perfil, c, n=22, m=Q):
    p.torno(m, (x, f, z), perfil, n, color=c, suave=50)


def meteorito(p):
    """Un trozo de hierro del cielo, con los dedazos que le dejó el aire, sobre su dado de piedra."""
    p.torno(K, (0, 0, 0), [(1.5, 0), (1.5, .16), (1.4, .2), (1.18, .2), (1.18, .34), (1.1, .38)], 8, giro=22.5, color='#cbbd9f', suave=20)
    p.torno(K, (0, 0, .38), [(.72, 0), (.64, .08), (.6, .42), (.72, .5), (.74, .56)], 8, giro=22.5, color='#b9a988', suave=20)
    r, n, m = Random('aerolito'), (10 if p.sencilla else 44), (6 if p.sencilla else 26)
    hoyos = []
    for _ in range(46):
        a, b = r.uniform(0, 2*pi), r.uniform(-.9, 1.4)
        hoyos.append((cos(a)*cos(b), sin(a)*cos(b), sin(b), r.uniform(.14, .34), r.uniform(.04, .1)))
    pts = []
    for j in range(m+1):
        b = -pi/2+pi*j/m
        for i in range(n):
            a = 2*pi*i/n
            x, y, z = cos(a)*cos(b), sin(a)*cos(b), sin(b)
            d = 1+.09*sin(3*a+1)*cos(b)+.07*sin(2*b+a*2)+.05*cos(5*a-b*3)
            for u, v, w, t, h in hoyos:
                q = ((x-u)**2+(y-v)**2+(z-w)**2)**.5/t
                if q < 1:
                    d -= h*(1-q*q)**1.5
                elif q < 1.3:
                    d += h*.12*(1.3-q)/.3
            pts.append((x*.62*d, y*.5*d, 1.36+z*.47*d))
    caras = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(m) for i in range(n)]
    tinta = []
    for c in caras:
        v = .8+.3*r.random()
        tinta.append((.27*v, .25*v, .245*v) if r.random() > .16 else (.42*v, .28*v, .19*v))
    p.malla(Q, pts, caras, color=tinta, suave=70)
    for k in range(8):
        g = k*pi/4
        p.tubo(Q, [(2.1*sin(g), 2.1*cos(g), .0), (2.1*sin(g), 2.1*cos(g), .82)], .025, 8, color=ORO)
        p.torno(Q, (2.1*sin(g), 2.1*cos(g), .82), [(.02, 0), (.045, .03), (.045, .07), (0, .1)], 10, color=ORO)
        h = g+pi/4
        q = [(2.1*(sin(g)*(1-t)+sin(h)*t), 2.1*(cos(g)*(1-t)+cos(h)*t), .8-.5*t*(1-t)) for t in (i/8 for i in range(9))]
        p.tubo(Q, q, .018, 6, color='#7d2430')
    p.mover(0, 1.32, 0)
    rotulo(p, 0, 0, .5, .5, .24)
    p.mover()


def busto(p, quien=0):
    """Tres retratos sobre columna: el militar de casaca, la mujer de rebozo y moño, y el sabio de barba."""
    p.torno(K, (0, 0, 0), [(.34, 0), (.34, .1), (.27, .16), (.24, .22), (.215, 1.0), (.26, 1.06), (.32, 1.1), (.32, 1.2)], 24, color=('#cdbf9f', '#a9978a', '#d8d0c0')[quien])
    c, d, e = (('#5d5138', '#4a4130', '#8a7440'), ('#d9d2c3', '#c2b9a8', '#cbbfa6'), ('#6b4a3a', '#52372b', '#7d5a45'))[quien]
    ancho = (1, .86, 1.04)[quien]
    filas = [(0, .25*ancho, .13), (.08, .27*ancho, .15), (.2, .25*ancho, .145), (.28, .17*ancho, .12), (.33, .1, .1), (.42, .088, .092)]
    n = 10 if p.sencilla else 24
    sweep_(p, filas, 1.2, n, c)
    cabeza = [(.42, .07, .075, 0), (.46, .09, .1, .01), (.52, .1, .118, .015), (.58, .105, .125, .012), (.64, .1, .12, .004), (.7, .075, .092, -.004), (.735, .03, .04, -.008)]
    sweep_(p, cabeza, 1.2, n, c)
    # El pelo: un casquete echado hacia atrás, y encima los mechones.
    sweep_(p, [(.5, .098, .1, -.03), (.57, .112, .12, -.028), (.64, .112, .128, -.018), (.7, .094, .108, -.012), (.745, .05, .06, -.01), (.757, .01, .012, -.01)], 1.2, n, d)
    if p.sencilla:
        return
    p.caja(Q, (0, .135, 1.75), (.028, .05, .07), color=c, bisel=.012, afina=(.5, .5))
    box(p, Q, 0, .118, 1.685, .05, .02, .012, d, .005)
    r = Random(f'busto{quien}')
    for s in S:
        p.torno(Q, (s*.04, .112, 1.785), [(.016, 0), (.012, .006), (0, .008)], 8, cabeceo=90, color=d)
        box(p, Q, s*.04, .117, 1.808, .04, .018, .01, d if quien else c, .004)
        p.torno(Q, (s*.107, -.005, 1.76), [(.03, 0), (.028, .012), (0, .014)], 8, ladeo=s*90, color=c)
        if quien == 0:
            strip(p, Q, s*.02, 1.25, s*.1, 1.58, .125, .07, .03, c, .008)
            p.torno(Q, (s*.2, 0, 1.405), [(.085, 0), (.085, .022), (.055, .05), (0, .06)], 16, ladeo=s*16, color=e)
            for i in range(4):
                p.torno(Q, (s*.06, .135, 1.25+.06*i), [(.014, 0), (0, .01)], 7, cabeceo=90, color=e)
        elif quien == 1:
            for i in range(5):
                p.tubo(Q, [(s*(.1+.03*i), .06+.01*i, 1.55-.035*i), (s*(.13+.02*i), .145, 1.44-.035*i), (0, .175, 1.3-.02*i)], .012, 5, color=(d, c)[i % 2])
            p.torno(Q, (s*.115, .005, 1.715), [(.006, 0), (.014, .012), (0, .03)], 8, color=e)
        else:
            strip(p, Q, s*.005, 1.3, s*.09, 1.57, .13, .06, .035, d, .01)
            p.tubo(Q, [(s*.018, .135, 1.79), (s*.04, .14, 1.812), (s*.066, .132, 1.79), (s*.04, .136, 1.768), (s*.018, .135, 1.79)], .004, 4, color='#3b3a37')
            p.tubo(Q, [(s*.066, .13, 1.79), (s*.11, .02, 1.8)], .004, 4, color='#3b3a37')
    def mechon(a, z, k, alto=.026):
        p.torno(Q, (-sin(a)*k*.93, cos(a)*k*1.04-.012, 1.2+z), [(0, -.016), (.02, -.008), (.021, .008), (0, .019)], 8, color=d)
    if quien == 1:
        for i in range(90):
            a, z = r.uniform(.62, 2*pi-.62), r.uniform(.56, .735)
            mechon(a, z, .108*(1-((z-.58)/.2)**2*.5))
        for a in (.15, .35, -.15, -.35):
            mechon(a, .7, .1)
        p.torno(Q, (0, -.13, 1.86), [(.02, -.05), (.06, -.03), (.07, .01), (.045, .05), (0, .065)], 14, color=d)
    else:
        for i in range(90):
            a, z = r.uniform(.95, 2*pi-.95) if z_baja(i) else r.uniform(0, 2*pi), r.uniform(.56, .67) if z_baja(i) else r.uniform(.68, .735)
            mechon(a, z, .11*(1-((z-.6)/.2)**2*.6))
    if quien == 2:
        for i in range(46):
            a, z = r.uniform(-1.25, 1.25), r.uniform(.38, .5)
            p.torno(Q, (-sin(a)*(.1-.02*(z < .43)), .02+cos(a)*.105, 1.2+z), [(.018, .012), (.02, -.006), (0, -.04)], 6, color=d)


def z_baja(i):
    return i % 3 != 0


def sweep_(p, filas, z0, n, c, m=Q):
    """Cuerpo de secciones ovaladas: (z, medio ancho, medio fondo[, corrido al frente])."""
    pts = [((a*cos(2*pi*i/n)), (q[0] if q else 0)+b*sin(2*pi*i/n), z0+z) for z, a, b, *q in filas for i in range(n)]
    k = len(filas)
    caras = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(k-1) for i in range(n)]
    p.malla(m, pts, caras+[tuple(range(n))[::-1], tuple((k-1)*n+i for i in range(n))], color=c, suave=60)


def guardian(p):
    """Guardián de piedra: cabeza grande, colmillos, manos al pecho. Labrado apenas sobre la laja."""
    c, d = '#8f8473', '#7a705f'
    box(p, K, 0, 0, .12, 1.3, 1.0, .24, '#4b4741', .03)
    p.caja(K, (0, 0, .24+.95), (.92, .5, 1.9), color=c, bisel=.11, afina=(1.06, .9), segmentos=3)
    p.caja(K, (0, .06, 2.2), (.96, .56, .84), color=c, bisel=.14, segmentos=3)
    p.caja(K, (0, 0, 2.68), (1.1, .62, .2), color=d, bisel=.07, segmentos=2)
    if p.sencilla:
        return
    f = .35
    for s in S:
        p.torno(K, (s*.23, f-.05, 2.34), [(.15, 0), (.15, .05), (.1, .07), (.09, .04), (.05, .05), (0, .055)], 18, cabeceo=90, color=c)
        p.tubo(K, [(s*.36, f-.03, 2.12), (s*.2, f+.02, 2.16), (0, f+.03, 2.14)], .035, 7, color=d)
        p.tubo(K, [(s*.36, f-.03, 2.12), (s*.34, f-.02, 1.96), (s*.15, f+.01, 1.9), (0, f+.02, 1.9)], .035, 7, color=d)
        for x, z0, z1 in ((.22, 2.13, 1.97), (.1, 1.91, 2.05)):
            p.caja(K, (s*x, f+.01, (z0+z1)/2), (.07, .05, abs(z0-z1)), color='#cfc4ae', bisel=.012, afina=(.3, .6) if z1 > z0 else None)
        p.tubo(K, [(s*.46, .2, 1.7), (s*.47, .24, 1.3), (s*.4, .27, 1.12), (s*.14, .29, 1.2)], .075, 9, color=c)
        for i in range(4):
            p.tubo(K, [(s*.16, .3, 1.13+.05*i), (s*.03, .31, 1.15+.05*i)], .022, 6, color=d)
        p.tubo(K, [(s*.24, .26, .28), (s*.25, .27, .62)], .1, 9, color=c)
        for i in range(4):
            box(p, K, s*(.14+.07*i), .32, .3, .055, .14, .09, d, .02)
        p.torno(K, (s*.52, 0, 2.3), [(.1, 0), (.1, .04), (.05, .05)], 14, ladeo=s*90, color=d)
    p.caja(K, (0, f, 2.27), (.2, .1, .22), color=c, bisel=.04, afina=(.5, .6))
    for i in range(7):
        p.torno(K, (-.33+.11*i, .285+.02*cos((i-3)*.5), 1.62-.1*cos((i-3)*.5)), [(.04, 0), (.035, .02), (0, .03)], 9, cabeceo=90, color=d)
    for i in range(9):
        box(p, K, -.44+.11*i, .305, 2.68, .05, .04, .15, c, .012)
    box(p, K, 0, .27, .9, .7, .05, .09, d, .015)


def felino(p):
    """Jaguar echado, de piedra, con las manchas en círculo."""
    c, d = '#a1957f', '#81765f'
    box(p, K, 0, 0, .25, 2.0, 1.0, .5, '#4b4741', .03)
    filas = [(-.78, .2, .2, .78), (-.6, .3, .27, .8), (-.2, .3, .26, .82), (.2, .3, .28, .84), (.42, .28, .27, .9), (.58, .24, .23, 1.02), (.7, .2, .2, 1.1)]
    n = 10 if p.sencilla else 20
    pts = [(x, a*cos(2*pi*i/n), z+b*sin(2*pi*i/n)) for x, a, b, z in filas for i in range(n)]
    k = len(filas)
    p.malla(K, pts, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(k-1) for i in range(n)]+[tuple(range(n)), tuple((k-1)*n+i for i in range(n))], color=c, suave=60)
    p.caja(K, (.76, .0, 1.16), (.42, .44, .4), color=c, bisel=.13, segmentos=3)
    p.caja(K, (.97, .0, 1.07), (.2, .28, .22), color=c, bisel=.07, segmentos=3)
    for s in S:
        p.tubo(K, [(.35, s*.24, .72), (.5, s*.28, .58), (.95, s*.26, .57)], .09, 9, color=c)
        p.tubo(K, [(-.55, s*.28, .78), (-.3, s*.34, .62), (.0, s*.33, .57)], .1, 9, color=c)
        p.torno(K, (.68, s*.17, 1.33), [(.075, 0), (.07, .035), (.04, .06), (0, .066)], 12, color=c)
    for s in S:
        p.caja(K, (.98, s*.26, .565), (.2, .19, .13), color=c, bisel=.05, segmentos=2)
        p.caja(K, (.03, s*.33, .565), (.2, .2, .13), color=c, bisel=.05, segmentos=2)
    p.tubo(K, [(-.76, 0, .8), (-.92, .15, .66), (-.8, .4, .58), (-.3, .46, .56)], [.07, .06, .055, .045], 8, color=c)
    if p.sencilla:
        return
    for s in S:
        p.torno(K, (.955, s*.12, 1.22), [(.05, 0), (.04, .02), (0, .025)], 10, ladeo=90, color=d)
        p.caja(K, (1.075, s*.07, .99), (.03, .03, .08), color='#d6cbb4', bisel=.008)
        for i in range(3):
            p.tubo(K, [(1.02, s*.1, 1.08-.02*i), (.98, s*.17, 1.09-.03*i)], .008, 4, color=d)
    p.tubo(K, [(1.0, -.145, 1.02), (1.08, -.05, 1.03), (1.08, .05, 1.03), (1.0, .145, 1.02)], .014, 6, color=d)
    p.caja(K, (1.075, 0, 1.13), (.04, .1, .06), color=d, bisel=.015)
    for x, z in ((-.55, .98), (-.3, 1.02), (-.05, 1.02), (.2, 1.06), (-.42, .8), (-.15, .82), (.1, .84)):
        for s in S:
            g = s*.25
            p.torno(K, (x, s*.285 if z < .9 else s*.2, z), [(.07, 0), (.07, .02), (.045, .025), (.04, .012)], 12, cabeceo=s*(90 if z < .9 else 48), color=d)


def urnas(p):
    """Tres urnas funerarias de barro, con sus tapas de figura sentada."""
    box(p, Q, 0, 0, .25, 2.6, 1.1, .5, BASE, .015)
    box(p, Q, 0, 0, .04, 2.5, 1.0, .08, NEGRO, 0)
    for i, (x, k, c) in enumerate(((-.82, 1.0, '#a5603c'), (.02, 1.25, '#b87347'), (.84, .9, '#93512f'))):
        torneado(p, x, 0, .5, [(.14*k, 0), (.24*k, .1*k), (.3*k, .3*k), (.29*k, .5*k), (.22*k, .64*k), (.2*k, .68*k), (.235*k, .72*k)], c, 26)
        torneado(p, x, 0, .5+.72*k, [(.235*k, 0), (.24*k, .03*k), (.12*k, .1*k), (.03, .12*k)], c, 24)
        if p.sencilla:
            continue
        z = .5+.82*k
        p.caja(Q, (x, 0, z+.1*k), (.14*k, .1*k, .2*k), color=c, bisel=.03, segmentos=2)
        torneado(p, x, .01, z+.19*k, [(.04*k, 0), (.066*k, .05*k), (.06*k, .1*k), (.075*k, .13*k), (.07*k, .15*k)], c, 14)
        for s in S:
            p.tubo(Q, [(x+s*.07*k, 0, z+.18*k), (x+s*.12*k, .04*k, z+.1*k), (x+s*.08*k, .1*k, z+.06*k)], .018*k, 7, color=c)
            p.tubo(Q, [(x+s*.04*k, .04*k, z+.02*k), (x+s*.07*k, .14*k, z+.05*k), (x+s*.07*k, .15*k, z-.06*k)], .022*k, 7, color=c)
        for j in range(18):
            g = 2*pi*j/18
            p.torno(Q, (x+.302*k*cos(g), .302*k*sin(g), .5+.4*k), [(.018, 0), (.014, .008), (0, .012)], 6, giro=g*180/pi+90, cabeceo=-90, color='#e0c8a0')
        for z_ in (.3, .5):
            p.torno(Q, (x, 0, .5+z_*k), [(.303*k, 0), (.303*k, .018)], 26, color='#5d2f1c', tapas=False)
    rotulo(p, 0, .5, .56, .3, .16)


def vasijas(p):
    """Vitrina larga con vasijas, copas y figuras de barro."""
    W, D = 2.6, .8
    box(p, Q, 0, 0, .04, W-.08, D-.08, .08, NEGRO, 0)
    box(p, Q, 0, 0, .46, W, D, .76, '#35443f', .012)
    box(p, Q, 0, 0, .85, W-.06, D-.06, .02, '#efe6d3', 0)
    box(p, Q, 0, 0, 2.02, W, D, .1, '#35443f', .012)
    for s in S:
        for t in S:
            box(p, Q, s*(W/2-.02), t*(D/2-.02), 1.42, .035, .035, 1.12, '#35443f', 0)
    box(p, 'luz', 0, 0, 1.965, W-.2, .08, .01, '#ffe7c2', 0)
    r = Random('barro')
    formas = ([(.05, 0), (.13, .08), (.15, .18), (.09, .27), (.06, .31), (.085, .36)], [(.09, 0), (.05, .05), (.04, .16), (.14, .24), (.16, .3)], [(.06, 0), (.16, .07), (.17, .13), (.1, .19), (.11, .21)], [(.04, 0), (.1, .1), (.04, .2), (.1, .3), (.045, .4), (.055, .44)], [(.08, 0), (.12, .12), (.12, .24), (.14, .3)])
    for i in range(7):
        x, q, c = -1.08+.36*i, formas[i*3 % 5], ('#a5603c', '#c08552', '#7e3f27', '#d4a874', '#4b3830')[i*2 % 5]
        h = .12 if i % 2 else .0
        if h:
            box(p, Q, x, -.05, .86+h/2, .26, .26, h, '#efe6d3', .004)
        torneado(p, x, -.05, .86+h, q, c, 20)
        if p.sencilla:
            continue
        zt = q[len(q)//2][1]
        for k in range(8):
            g = 2*pi*k/8
            R = q[len(q)//2][0]+.003
            p.malla(Q, [(x+R*sin(g-.2), -.05+R*cos(g-.2), .86+h+zt-.02), (x+R*sin(g+.2), -.05+R*cos(g+.2), .86+h+zt-.02), (x+R*sin(g), -.05+R*cos(g), .86+h+zt+.03)], [(0, 1, 2)], color='#efdcb4')
        rotulo(p, x, .25, .87, .12, .07)


def telar(p):
    """Telar vertical de horcones, con la ruana a medio tejer."""
    for s in S:
        p.tubo(M, [(s*.85, 0, 0), (s*.84, 0, 2.15)], .055, 9, color='#8a6240')
        p.tubo(M, [(s*.85, -.45, 0), (s*.84, -.02, 1.3)], .035, 8, color='#8a6240')
    for z in (.45, 1.95):
        p.tubo(M, [(-1, .05, z), (1, .05, z)], .045, 9, color='#a47850')
    n = 12 if p.sencilla else 60
    for i in range(n):
        x = -.68+1.36*i/(n-1)
        p.tubo(Q, [(x, .06, .5), (x, .08, 1.92)], .0035, 3, color='#efe6d2')
    franjas = [('#7d3b2b', .16), ('#e5d8bd', .05), ('#33454c', .14), ('#e5d8bd', .03), ('#c08a3c', .09), ('#7d3b2b', .1), ('#e5d8bd', .04), ('#33454c', .1)]
    z = .52
    for c, h in franjas:
        p.caja('tela', (0, .07, z+h/2), (1.4, .03, h), color=c, bisel=.004)
        z += h
    if p.sencilla:
        return
    for k in range(9):
        q = [(-.6+.15*k-.05, .69), (-.6+.15*k, .76), (-.6+.15*k+.05, .69), (-.6+.15*k, .62)]
        liso(p, [(u, v+.1) for u, v in q], '#e5d8bd', .088)
    p.tubo(M, [(-.8, .1, 1.35), (.8, .1, 1.35)], .018, 7, color='#c79d69')
    p.caja(M, (.1, .11, z+.03), (.9, .02, .06), color='#c79d69', bisel=.008)
    for i, c in enumerate(('#7d3b2b', '#33454c', '#c08a3c', '#e5d8bd')):
        torneado(p, .5+.17*(i % 2), .42+.17*(i//2), 0, [(.02, 0), (.075, .03), (.09, .08), (.075, .13), (.02, .16)], c, 14, 'tela')
    p.torno(M, (.58, .5, 0), [(.24, 0), (.27, .1), (.255, .1), (.225, .012)], 20, color='#b78a55')


def rin(p, x, z, R, f=0.):
    n = 14 if p.sencilla else 32
    p.tubo(Q, [(x+R*cos(2*pi*i/n), f, z+R*sin(2*pi*i/n)) for i in range(n)], .014, 6, color='#1e1f22', cerrado=True)
    p.tubo(Q, [(x+(R-.02)*cos(2*pi*i/n), f, z+(R-.02)*sin(2*pi*i/n)) for i in range(n)], .009, 5, color='#c9ccd1', cerrado=True)
    for i in range(6 if p.sencilla else 24):
        g = 2*pi*i/(6 if p.sencilla else 24)
        p.tubo(Q, [(x+.02*cos(g+1.3), f+.02*(1 if i % 2 else -1), z+.02*sin(g+1.3)), (x+(R-.025)*cos(g), f, z+(R-.025)*sin(g))], .0016, 3, color='#d8dade')
    p.torno(Q, (x, f-.04, z), [(.02, 0), (.014, .01), (.014, .07), (.02, .08)], 10, cabeceo=90, color='#9a9da3')


def bici(p):
    """La bicicleta de un escarabajo: acero delgado, manubrio curvo y el número en la espalda del asiento."""
    box(p, Q, 0, 0, .06, 2.3, .8, .12, NEGRO, 0)
    box(p, Q, 0, 0, .24, 2.4, .9, .26, BASE, .015)
    z0, R, c = .37, .335, '#c9302a'
    a, b = (-.5, z0+R), (.5, z0+R)
    rin(p, a[0], a[1], R)
    rin(p, b[0], b[1], R)
    ped, sill, dire, baja = (-.08, z0+.28), (-.24, z0+.78), (.33, z0+.8), (.36, z0+.68)
    t = lambda u, v, r=.0155, k=c: p.tubo(Q, [(u[0], 0, u[1]), (v[0], 0, v[1])], r, 9, color=k)
    for u, v in ((ped, sill), (sill, dire), (ped, baja), (dire, baja)):
        t(u, v)
    for s in S:
        for u, v in ((a, ped), (a, sill), (b, baja)):
            p.tubo(Q, [(u[0], s*.045, u[1]), (v[0], s*.02, v[1])], .008, 7, color=c if v != baja else '#d9dbe0')
    t(sill, (-.265, z0+.88), .012, '#c9ccd1')
    p.caja(Q, (-.24, 0, z0+.9), (.27, .13, .045), color=CAOBA, bisel=.02, segmentos=2, afina=(.9, .7))
    t(dire, (.325, z0+.86), .012, '#c9ccd1')
    for s in S:
        p.tubo(Q, [(.325, 0, z0+.86), (.33, s*.19, z0+.865), (.41, s*.21, z0+.85), (.44, s*.21, z0+.78), (.4, s*.21, z0+.72), (.33, s*.21, z0+.715)], .011, 7, color='#e9dfc8')
    p.torno(Q, (ped[0], .03, ped[1]), [(.095, 0), (.095, .006), (.075, .006), (.072, 0)], 26, cabeceo=90, color='#b9bcc2')
    p.torno(Q, (a[0], .03, a[1]), [(.045, 0), (.045, .02), (.03, .02)], 16, cabeceo=90, color='#b9bcc2')
    for s in S:
        p.tubo(Q, [(a[0], .034, a[1]+s*.045), (ped[0], .034, ped[1]+s*.095)], .004, 4, color='#3a3c41')
        p.tubo(Q, [(ped[0], s*.05, ped[1]), (ped[0]+s*.12, s*.06, ped[1]-s*.11)], .008, 6, color='#b9bcc2')
        box(p, Q, ped[0]+s*.12, s*.1, ped[1]-s*.11, .08, .09, .018, '#2b2d31', .004)
    p.tubo(Q, [(.06, 0, z0+.35), (.16, 0, z0+.48)], .034, 10, color='#e6ca3e')
    p.caja(Q, (-.33, 0, z0+.74), (.16, .01, .13), color='#f5f1e6', bisel=.004)
    if not p.sencilla:
        letrero(p, '31', -.33, .008, z0+.7, .085, '#1b1c1f', .003)
    rotulo(p, .8, .36, .4, .26, .14)


def chiva(p):
    """Una chiva en miniatura, pintada a mano, cargada hasta el techo."""
    pedestal(p, 1.5, .8, .86)
    z = .86
    box(p, Q, 0, 0, z+.11, 1.1, .36, .06, '#2b2d31', .01)
    box(p, 'esmalte', -.1, 0, z+.2, .92, .4, .14, '#c8322b', .01)
    box(p, 'esmalte', -.1, 0, z+.3, .92, .41, .05, '#f0c23a', .006)
    box(p, 'esmalte', -.1, 0, z+.35, .92, .4, .05, '#2a62ae', .006)
    box(p, 'esmalte', -.1, 0, z+.68, 1.0, .44, .035, '#c8322b', .01)
    box(p, 'esmalte', .47, 0, z+.22, .24, .3, .16, '#f0c23a', .04)
    box(p, Q, .6, 0, z+.2, .02, .24, .12, '#d9dce0', .004)
    for s in S:
        for x in (-.52, -.3, -.08, .14, .34):
            box(p, 'esmalte', x, s*.19, z+.52, .03, .025, .3, '#2f8f4f', .004)
        for x in (-.38, .42):
            p.torno(Q, (x, s*.2, z+.085), [(.085, 0), (.085, .05), (.05, .055), (.045, .04), (0, .045)], 18, cabeceo=-s*90, color='#1b1c1f')
        p.torno(Q, (.59, s*.11, z+.24), [(.035, 0), (.03, .012), (0, .018)], 12, ladeo=90, color='#fff2cc')
        if not p.sencilla:
            for i in range(9):
                x = -.5+.1*i
                liso_lado(p, [(x-.035, z+.3), (x, z+.345), (x+.035, z+.3), (x, z+.255)], ('#f5f1e6', '#2f8f4f', '#c8322b')[i % 3], s*.207, s)
                p.torno('esmalte', (x, s*.201, z+.2), [(.03, 0), (.03, .004), (.018, .007), (0, .007)], 10, cabeceo=-s*90, color=('#f0c23a', '#f5f1e6')[i % 2])
    for i in range(4):
        box(p, 'esmalte', -.45+.2*i, 0, z+.42, .06, .36, .1, '#8a5c38', .006)
    r = Random('carga')
    for i in range(5 if p.sencilla else 16):
        x, f = r.uniform(-.5, .3), r.uniform(-.14, .14)
        c = r.choice(('#c9a46a', '#5d8b45', '#dcb92f', '#8f5b35', '#b8492f', '#e7dcc0'))
        if i % 3:
            torneado(p, x, f, z+.7, [(.03, 0), (.055, .03), (.05, .09), (.02, .12)], c, 9)
        else:
            p.caja(Q, (x, f, z+.74), (.14, .1, .08), giro=r.uniform(-40, 40), color=c, bisel=.02)
    if not p.sencilla:
        for s in S:
            p.tubo(Q, [(-.58, s*.2, z+.7), (-.58, s*.2, z+.8), (.38, s*.2, z+.8), (.38, s*.2, z+.7)], .006, 5, color='#d9dce0')
    rotulo(p, .55, .32, .87, .2, .1)


def liso_lado(p, pts, c, f, s):
    p.malla(Q, [(x, f, z) for x, z in pts], [tuple(range(len(pts)))], color=c)
    me = p.partes[-1][0]
    if me.polygons[0].normal.y*-s < 0:
        me.flip_normals()


def radio(p):
    """Escritorio de una emisora: radio de capilla, máquina de escribir, teléfono y micrófono."""
    box(p, M, 0, 0, .78, 1.7, .75, .05, '#7a5233', .01)
    for s in S:
        box(p, M, s*.62, 0, .39, .42, .66, .74, '#6a452b', .01)
        for i in range(0 if p.sencilla else 3):
            box(p, M, s*.62, .335, .15+.23*i, .36, .02, .2, '#7a5233', .008)
            p.torno(Q, (s*.62, .345, .15+.23*i), [(.018, 0), (.022, .015), (0, .025)], 8, cabeceo=90, color=ORO)
    z, n = .805, 8 if p.sencilla else 18
    q = [(-.17, 0), *[(-.17*cos(pi*i/n), .24+.2*sin(pi*i/n)) for i in range(n+1)], (.17, 0)]
    p.placa(M, (-.5, -.2, z), q, .2, bisel=.008, color='#8a5a34')
    p.placa(Q, (-.5, .001, z), [(-.12, .2), *[(-.12*cos(pi*i/n), .25+.14*sin(pi*i/n)) for i in range(n+1)], (.12, .2)], .004, bisel=0, color='#c9ab6c')
    for s in (-.06, 0, .06):
        strip(p, M, -.5+s, z+.2, -.5+s*.7, z+.38, .008, .014, .01, '#5b3524', 0)
    p.torno(Q, (-.5, .0, z+.12), [(.055, 0), (.055, .008), (0, .012)], 18, cabeceo=90, color='#f4dda0')
    for s in S:
        p.torno(Q, (-.5+s*.11, 0, z+.08), [(.022, 0), (.02, .02), (0, .024)], 10, cabeceo=90, color=CAOBA)
    # Máquina de escribir.
    c = '#26292e'
    p.caja(Q, (.06, .02, z+.05), (.34, .32, .1), color=c, bisel=.02, segmentos=2)
    p.caja(Q, (.06, -.06, z+.13), (.3, .16, .1), color=c, bisel=.03, segmentos=2, afina=(.9, .6))
    p.tubo(Q, [(-.14, -.1, z+.2), (.26, -.1, z+.2)], .024, 10, color='#111215')
    box(p, Q, .06, -.115, z+.29, .22, .004, .2, '#f6f1e4', 0, cabeceo=8)
    if not p.sencilla:
        for j in range(4):
            for i in range(10):
                p.torno(Q, (-.075+.03*i+.008*j, .07+.03*j, z+.12-.012*j), [(.0105, 0), (.0105, .006), (0, .008)], 7, color='#efe7d2')
        for i in range(5):
            box(p, Q, .05, -.108+.001*i, z+.25+.02*i, .16-.03*(i % 3), .002, .005, '#3a3835', 0, cabeceo=8)
    # Teléfono y micrófono.
    p.caja(Q, (.55, .05, z+.05), (.2, .18, .1), color='#17181b', bisel=.03, segmentos=2, afina=(.6, .6))
    p.torno(Q, (.55, .1, z+.085), [(.055, 0), (.05, .012), (.02, .014)], 16, cabeceo=35, color='#d8d2c2')
    p.tubo(Q, [(.42, .05, z+.13), (.45, .05, z+.15), (.65, .05, z+.15), (.68, .05, z+.13)], [.034, .018, .018, .034], 10, color='#17181b')
    torneado(p, .36, .22, z, [(.06, 0), (.055, .012), (.012, .02), (.01, .2)], '#b9bcc2', 16)
    p.torno(Q, (.36, .19, z+.27), [(.05, 0), (.06, .015), (.06, .045), (.05, .06)], 18, cabeceo=90, color='#c9ccd1')
    p.torno('luz', (0, -.28, z+.4), [(0, 0), (.05, .02), (.05, .06)], 12, color='#ffe2ae')
    torneado(p, 0, -.28, z, [(.07, 0), (.06, .015), (.01, .03), (.01, .42)], ORO, 14)
    p.torno(Q, (0, -.28, z+.38), [(.15, 0), (.08, .13), (.075, .13), (.145, 0)], 20, color='#3c6b52')


def mascaras(p):
    """Tres máscaras de carnaval sobre un panel: el toro, la marimonda de tela y el diablo de espejos."""
    box(p, Q, 0, 0, 1.25, 2.9, .12, 2.5, '#33454c', .01)
    for s in S:
        box(p, Q, s*1.2, 0, .03, .1, .8, .06, NEGRO, .01)
    y = .06
    # Toro.
    p.caja('esmalte', (-.92, y+.14, 1.5), (.34, .26, .5), color='#f1ece0', bisel=.09, segmentos=3, afina=(1.1, 1))
    p.caja('esmalte', (-.92, y+.28, 1.34), (.26, .16, .2), color='#d98a86', bisel=.06, segmentos=3)
    for s in S:
        p.tubo('esmalte', [(-.92+s*.15, y+.1, 1.74), (-.92+s*.33, y+.12, 1.8), (-.92+s*.36, y+.14, 1.98)], [.045, .035, .008], 9, color='#e9d9b0')
        p.torno('esmalte', (-.92+s*.1, y+.26, 1.56), [(.045, 0), (.04, .012), (.02, .02), (0, .02)], 14, cabeceo=90, color='#1d1e22')
        p.torno('esmalte', (-.92+s*.06, y+.35, 1.36), [(.02, 0), (0, .004)], 8, cabeceo=90, color='#3a1d1c')
        p.caja('esmalte', (-.92+s*.23, y+.08, 1.66), (.14, .05, .09), ladeo=s*20, color='#f1ece0', bisel=.02)
    for i in range(5):
        torneado(p, -.92+(-.1+.05*i), y+.27, 1.7+.03*cos((i-2)*.8), [(.02, 0), (.035, .01), (.02, .03), (0, .032)], ('#c8322b', '#f0c23a', '#2a62ae')[i % 3], 9)
    # Marimonda.
    torneado(p, 0, y+.14, 1.22, [(.1, 0), (.17, .1), (.18, .3), (.13, .46), (.03, .54)], '#3f9a57', 20, 'tela')
    p.tubo('tela', [(0, y+.3, 1.5), (0, y+.42, 1.44), (0, y+.46, 1.28), (0, y+.43, 1.16)], [.035, .035, .03, .025], 10, color='#e8862e')
    for s in S:
        p.torno('tela', (s*.17, y+.13, 1.5), [(.13, 0), (.13, .02), (.02, .03)], 18, cabeceo=80, giro=s*14, color='#e8c23a')
        p.torno(Q, (s*.075, y+.3, 1.58), [(.045, 0), (.045, .012), (.02, .014)], 12, cabeceo=90, color='#f5f1e6')
        p.torno(Q, (s*.075, y+.31, 1.58), [(.018, 0), (0, .01)], 8, cabeceo=90, color='#1d1e22')
    p.tubo('tela', [(-.07, y+.3, 1.36), (0, y+.32, 1.33), (.07, y+.3, 1.36)], .018, 7, color='#c8322b')
    # Diablo.
    p.caja('esmalte', (.92, y+.1, 1.48), (.36, .2, .5), color='#b3231f', bisel=.08, segmentos=3, afina=(1.15, 1))
    for s in S:
        p.tubo('esmalte', [(.92+s*.12, y+.1, 1.7), (.92+s*.2, y+.14, 1.9), (.92+s*.1, y+.18, 2.05)], [.04, .03, .006], 9, color='#1d1e22')
        p.torno(Q, (.92+s*.09, y+.2, 1.56), [(.05, 0), (.045, .01), (0, .012)], 12, cabeceo=90, color='#f0c23a')
        p.torno(Q, (.92+s*.09, y+.21, 1.56), [(.016, 0), (0, .01)], 8, cabeceo=90, color='#1d1e22')
        p.caja(Q, (.92+s*.08, y+.215, 1.32), (.03, .03, .09), color='#f5f1e6', bisel=.008, afina=(.3, .5))
    p.caja('esmalte', (.92, y+.23, 1.47), (.07, .09, .13), color='#8e1a17', bisel=.025, afina=(.5, .5))
    box(p, Q, .92, y+.2, 1.36, .22, .03, .035, '#1d1e22', .01)
    if p.sencilla:
        return
    for i in range(11):
        g = pi*(i/10)
        p.torno(Q, (.92-.19*cos(g), y+.17, 1.74+.06*sin(g)), [(.024, 0), (.02, .008), (0, .009)], 8, cabeceo=90, color='#dfe7ee')
    for x in (-.92, 0, .92):
        rotulo(p, x, y+.03, .95, .22, .12)


def musica(p):
    """Tiple, tambor alegre, marimba de chonta y gaitas contra su panel."""
    box(p, Q, 0, -.3, 1.25, 2.9, .1, 2.5, '#5a2f2a', .01)
    box(p, Q, 0, .05, .08, 2.9, .8, .16, NEGRO, .01)
    n = 12 if p.sencilla else 34
    def caja_tiple(x, z, k, c):
        q = []
        for i in range(n):
            t = 2*pi*i/n
            r = .17+.035*cos(2*t)-.03*cos(t)*0
            w = (.16+.03*(sin(t) < 0))*k*(1-.16*(abs(sin(t)) < .3))
            q.append((w*cos(t), .24*k*sin(t)))
        p.placa(M, (x, -.24, z), q, .09, bisel=.008, color=c)
        p.torno(Q, (x, -.149, z+.06*k), [(.045*k, 0), (.045*k, .002), (0, .002)], 18, cabeceo=90, color='#1d1411')
        box(p, M, x, -.16, z+.5*k, .05, .04, .56*k, '#3b2519', .006)
        box(p, M, x, -.17, z+.84*k, .075, .03, .16, '#3b2519', .008)
        box(p, M, x, -.145, z-.1*k, .12, .012, .02, '#3b2519', .003)
        for i in range(0 if p.sencilla else 6):
            p.tubo(Q, [(x-.016+.0065*i, -.138, z-.1*k), (x-.016+.0065*i, -.138, z+.8*k)], .0011, 3, color='#e6e0cf')
    caja_tiple(-1.05, 1.15, .92, '#c98f4e')
    caja_tiple(-.55, 1.12, 1.1, '#a8642f')
    # Tambor alegre.
    torneado(p, .0, .08, .16, [(.11, 0), (.19, .55), (.205, .6), (.205, .64)], '#8a5a34', 24, M)
    torneado(p, .0, .08, .8, [(.2, 0), (.2, .012), (0, .014)], '#ead9b6', 24)
    p.torno(M, (0, .08, .68), [(.212, 0), (.225, .02), (.212, .04)], 24, color='#5b3524')
    for i in range(0 if p.sencilla else 10):
        g = 2*pi*i/10
        p.tubo(Q, [(.2*cos(g), .08+.2*sin(g), .78), (.16*cos(g+.25), .08+.16*sin(g+.25), .42), (.2*cos(g+.6), .08+.2*sin(g+.6), .78)], .005, 4, color='#efe6d2')
    # Marimba.
    for s in S:
        p.tubo(M, [(.85+s*.5, .05, .16), (.85+s*.46, .05, .74)], .022, 7, color='#6a452b')
        box(p, M, .85, .05+s*.12, .74, 1.12, .03, .05, '#6a452b', .006)
    m = 6 if p.sencilla else 15
    for i in range(m):
        t = i/(m-1)
        box(p, M, .35+t, .05, .79, .055 if not p.sencilla else .14, .44-.18*t, .022, ('#4d2f1e', '#5d3a25')[i % 2], .004)
        if not p.sencilla:
            p.tubo(M, [(.35+t, .05, .72), (.35+t, .05, .66-.34*(1-t))], .024, 8, color='#c9a365')
    for i in range(3):
        p.tubo(M, [(.5+.28*i, -.2, 1.25), (.52+.28*i, -.22, 2.0+.05*i)], .016, 8, color='#b98a52')
        torneado(p, .52+.28*i, -.22, 2.0+.05*i, [(.018, 0), (.03, .01), (.03, .05), (.012, .07)], '#2a211b', 10)
    rotulo(p, -.8, .36, .18, .3, .15)


def catre(p, c):
    box(p, M, 0, 0, .42, .85, 1.95, .05, '#6a452b', .006)
    for s in S:
        for t in S:
            box(p, M, s*.38, t*.9, .2, .06, .06, .4, '#6a452b', .004)
    p.caja('tela', (0, 0, .5), (.8, 1.9, .11), color='#cfc3a8', bisel=.03)
    p.caja('tela', (0, .28, .57), (.84, 1.2, .05), color=c, bisel=.02)
    p.caja('tela', (0, -.75, .6), (.6, .32, .12), color='#e5dcc6', bisel=.04, segmentos=2)


def celda_presa(p):
    """La celda como era: catre, balde, banco, una vela y los días contados en el muro. `f` mira a la puerta."""
    p.mover(-1.35, -.9, 0)
    catre(p, '#5d5a55')
    p.mover(1.4, -1.7, 0)
    box(p, M, 0, 0, .7, .6, .5, .04, '#6a452b', .006)
    for s in S:
        for t in S:
            box(p, M, s*.26, t*.2, .34, .05, .05, .68, '#6a452b', 0)
    torneado(p, .1, 0, .72, [(.05, 0), (.06, .01), (.02, .015), (.02, .02)], '#8d8a80', 12)
    torneado(p, .1, 0, .735, [(.014, 0), (.014, .1), (.004, .115)], '#efe6cf', 8)
    torneado(p, -.14, .05, .72, [(.035, 0), (.045, .07), (.042, .07), (.032, .008)], '#8d8a80', 14)
    p.mover(1.5, .2, 0)
    p.torno(M, (0, 0, 0), [(.13, 0), (.17, .3), (.155, .3), (.12, .02)], 16, color='#7a5233')
    p.tubo(Q, [(-.16, 0, .29), (-.12, 0, .48), (0, 0, .54), (.12, 0, .48), (.16, 0, .29)], .007, 5, color='#4b4d52')
    p.mover(.55, -1.1, 0)
    box(p, M, 0, 0, .42, .36, .3, .04, '#6a452b', .006)
    for g in range(4):
        p.tubo(M, [(.13*(1 if g % 2 else -1), .1*(1 if g > 1 else -1), .41), (.17*(1 if g % 2 else -1), .13*(1 if g > 1 else -1), 0)], .018, 6, color='#6a452b')
    p.mover()
    if p.sencilla:
        return
    # Días contados: cuatro palos y una raya, en el muro del lado.
    r = Random('dias')
    for j in range(5):
        for i in range(6):
            f, z = -1.7+.3*i, 1.85-.17*j
            for k in range(4):
                box(p, Q, 1.935, f+.045*k, z+r.uniform(-.008, .008), .004, .008, .1, '#57504a', 0)
            p.caja(Q, (1.933, f+.066, z), (.004, .2, .008), cabeceo=r.uniform(24, 34), color='#57504a', bisel=0)
    for s in (-.3, .3):
        p.tubo(Q, [(1.92, .8+s, 1.3), (1.86, .8+s, 1.1), (1.84, .8+s*.8, .8)], .012, 5, color='#3a3c41')
        p.torno(Q, (1.84, .8+s*.8, .76), [(.05, 0), (.05, .03), (.035, .03), (.035, 0)], 12, color='#3a3c41')


def hoja_(p, x, z, k, c, tipo):
    """Lámina de botánica: una planta dibujada sobre papel."""
    w, h = .42*k, .58*k
    box(p, M, x, .012, z, w+.05, .024, h+.05, CAOBA, .005)
    liso(p, [(x-w/2, z-h/2), (x+w/2, z-h/2), (x+w/2, z+h/2), (x-w/2, z+h/2)], '#f3ead2', .026)
    if p.sencilla:
        return
    p.tubo(Q, [(x, .028, z-h*.42), (x+.02*k, .028, z-.05), (x-.01*k, .028, z+h*.28)], .003, 3, color='#5d6b3a')
    for i in range(7):
        s = 1 if i % 2 else -1
        u = z-h*.34+h*.085*i
        q = elipse(x+s*.075*k, u+.03*k, (.085 if tipo else .07)*k, (.022 if tipo else .034)*k, 12, s*.6)
        liso(p, q, c, .0275+.0003*i)
    for i in range(6 if tipo else 8):
        g = 2*pi*i/(6 if tipo else 8)
        liso(p, elipse(x-.01*k+.032*k*cos(g), z+h*.3+.032*k*sin(g), .026*k, .012*k, 10, g), ('#b5443a', '#d98f3a')[tipo], .031+.0002*i)
    liso(p, elipse(x-.01*k, z+h*.3, .014*k, None, 10), '#f0c23a', .034)
    for i in range(3):
        box(p, Q, x-.02*i, .029, z-h*.45-.0*i+.014*i, .14-.03*i, .002, .004, '#5a5148', 0)


def celda_hojas(p):
    """El cuarto de la expedición: láminas de plantas en los muros y la mesa de quien las dibujaba."""
    for s in S:
        for i in range(3):
            p.mover(s*1.93, -1.35+.95*i, 0, giro=-s*90)
            hoja_(p, 0, 1.55, 1.25, ('#5f7f3c', '#48704a', '#7c8f3e')[i], (i+(s > 0)) % 2)
    p.mover(-.1, -1.45, 0)
    box(p, M, 0, 0, .76, 1.5, .7, .05, '#8a6240', .008)
    for s in S:
        for t in S:
            box(p, M, s*.68, t*.28, .37, .06, .06, .74, '#8a6240', .004)
    p.caja(Q, (-.2, .05, .792), (.5, .36, .008), giro=8, color='#f3ead2', bisel=0)
    p.caja(Q, (.38, -.05, .8), (.28, .2, .05), giro=-12, color='#7d3b2b', bisel=.008)
    p.caja(Q, (.36, -.05, .845), (.26, .19, .04), giro=6, color='#33454c', bisel=.008)
    for i, c in enumerate(('#b5443a', '#5f7f3c', '#d9a43a', '#3f6a8a', '#8a4a7a')):
        torneado(p, .12+.07*i, .24, .785, [(.022, 0), (.026, .02), (.02, .022)], c, 10)
    torneado(p, -.58, -.15, .785, [(.05, 0), (.07, .08), (.045, .16), (.055, .18)], '#4f7a86', 16)
    if not p.sencilla:
        a_ = Random('ramo')
        for i in range(9):
            g, k = i*.7, .05+.1*a_.random()
            x, f, z = -.58+k*sin(g), -.15+k*cos(g), 1.2+.1*a_.random()
            p.tubo(Q, [(-.58, -.15, .94), (-.58+k*.4*sin(g), -.15+k*.4*cos(g), 1.08), (x, f, z)], .004, 4, color='#48704a')
            p.torno(Q, (x, f, z-.01), [(.008, 0), (.032, .018), (.036, .03), (.012, .024)], 9, color=('#d9607a', '#e6a13c', '#f3ead2')[i % 3])
            p.caja(Q, (-.58+k*.5*sin(g), -.15+k*.5*cos(g), 1.06), (.012, .07, .03), giro=g*180/pi, cabeceo=30, color=('#5f7f3c', '#48704a')[i % 2], bisel=.004)
        p.mover(-.1, -1.45, 0)
        p.tubo(Q, [(-.16, .02, .8), (-.1, .1, .8)], .004, 5, color='#3b2519')
        for i in range(4):
            liso_arriba(p, elipse(-.24+.05*i, .07+.02*(i % 2), .04, .014, 10, .8+i), '#5f7f3c', .7975)
    p.mover()


def liso_arriba(p, pts, c, z):
    p.malla(Q, [(x, f, z) for x, f in pts], [tuple(range(len(pts)))], color=c)
    me = p.partes[-1][0]
    if me.polygons[0].normal.z < 0:
        me.flip_normals()


def celda_mapa(p):
    """El cuarto de los viajeros: un mapa viejo de medio muro, el globo, el catalejo y los baúles."""
    p.mover(-1.93, -.3, 0, giro=90)
    W, H, z = 2.3, 1.5, 1.55
    box(p, M, 0, .015, z, W+.1, .03, H+.1, CAOBA, .008)
    liso(p, [(-W/2, z-H/2), (W/2, z-H/2), (W/2, z+H/2), (-W/2, z+H/2)], '#e6d3a8', .032)
    tierra = [(-.55, .62), (-.38, .55), (-.2, .66), (-.02, .6), (.1, .68), (.2, .5), (.42, .4), (.5, .16), (.44, -.08), (.6, -.3), (.42, -.5), (.16, -.62), (-.08, -.52), (-.22, -.6), (-.36, -.4), (-.5, -.3), (-.46, -.05), (-.62, .12), (-.52, .36)]
    liso(p, [(x*1.35, z+y) for x, y in tierra], '#c9a867', .034)
    if not p.sencilla:
        for k, c in enumerate(('#6b8f95', '#6b8f95', '#8a5a3a')):
            q = [[(-.2, -.55), (-.14, -.2), (-.24, .1), (-.12, .4), (-.16, .62)], [(.1, -.5), (.02, -.1), (.1, .2), (-.14, .36)], [(-.5, .1), (-.2, .05), (.1, .1), (.5, .05)]][k]
            p.tubo(Q, [(x*1.35, .036, z+y) for x, y in q], .007 if k < 2 else .004, 4, color=c)
        for i in range(16):
            x, y = -.36+.035*(i % 4)+.05*sin(i*2.1), -.42+.062*i
            liso(p, [(x*1.35-.035, z+y), (x*1.35+.035, z+y), (x*1.35, z+y+.05)], '#8a6a42', .037)
        p.torno(Q, (.85, .034, z-.48), [(.15, 0), (.15, .002), (.13, .002), (.13, 0)], 24, cabeceo=90, color='#7d3b2b')
        for i in range(8):
            g, r = i*pi/4, .14 if i % 2 == 0 else .08
            liso(p, [(.85+r*sin(g), z-.48+r*cos(g)), (.85+.025*sin(g+pi/2), z-.48+.025*cos(g+pi/2)), (.85, z-.48)], ('#7d3b2b', '#c08a3c')[i % 2], .038)
        letrero(p, 'NUEVA GRANADA', -.62, .036, z+.6, .07, '#5b3524', .002)
    p.mover(1.1, -1.35, 0)
    p.torno(M, (0, 0, 0), [(.26, 0), (.24, .05), (.05, .1), (.04, .5), (.09, .6)], 18, color='#6a452b')
    p.torno(Q, (0, 0, .96), [(0, -.3), (.15, -.26), (.26, -.15), (.3, 0), (.26, .15), (.15, .26), (0, .3)], 26, ladeo=23, color='#7fa0a0', suave=70)
    p.torno(Q, (0, 0, .96), [(.34, -.02), (.37, -.02), (.37, .02), (.34, .02)], 28, color=ORO)
    if not p.sencilla:
        for i in range(7):
            g = i*.9
            q = [(.302*cos(g+a)*cos(b), .302*sin(g+a)*cos(b), .96+.302*sin(b)) for a, b in ((-.3, -.1), (-.1, .28), (.22, .36), (.34, .05), (.12, -.34))]
            p.malla(Q, q, [(0, 1, 2, 3, 4)], color=('#c9a867', '#b98d55')[i % 2])
            me = p.partes[-1][0]
            me.polygons[0].normal.x*me.polygons[0].center.x+me.polygons[0].normal.y*me.polygons[0].center.y < 0 and me.flip_normals()
    p.mover(1.35, .55, 0)
    for z_, k in ((.0, 1), (.42, .8)):
        p.caja(M, (0, 0, z_+.2*k), (.9*k, .5*k, .4*k), color='#7a4a2e', bisel=.02, giro=4 if z_ else -3)
        for s in S:
            p.caja(Q, (s*.3*k, 0, z_+.2*k), (.05, .51*k, .41*k), color='#3b2519', bisel=.004, giro=4 if z_ else -3)
    p.mover(.15, -1.75, 0)
    for g in range(3):
        a = g*2*pi/3
        p.tubo(M, [(0, 0, 1.15), (.3*cos(a), .3*sin(a), 0)], .018, 7, color='#8a6240')
    p.tubo(Q, [(-.32, -.06, 1.08), (.0, 0, 1.2), (.16, .03, 1.26)], .032, 12, color=ORO)
    p.tubo(Q, [(.1, .02, 1.238), (.34, .065, 1.328)], .024, 12, color='#7d3b2b')
    p.mover()


def celda_hilos(p):
    """El cuarto de los hilos: ruana, mochilas, sombrero vueltiao y alpargatas."""
    for x, c, d in ((-1.1, '#7b6a58', '#e5d8bd'), (.9, '#33454c', '#c9a55a')):
        torneado(p, x, -1.3, 0, [(.2, 0), (.2, .02), (.025, .04), (.022, 1.1)], '#3a3c41', 14)
        n = 10 if p.sencilla else 26
        pts = []
        for z, r, o in ((.72, .5, .05), (1.0, .42, .03), (1.28, .28, .01), (1.42, .12, 0)):
            pts += [(x+r*cos(2*pi*i/n)*(1+o*sin(6*pi*i/n)), -1.3+r*.72*sin(2*pi*i/n)*(1+o*cos(8*pi*i/n)), z-(.1*abs(cos(2*pi*i/n)) if z < .8 else 0)) for i in range(n)]
        p.malla('tela', pts, [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(3) for i in range(n)], color=[c if (i//2) % 6 else d for j in range(3) for i in range(n)] if False else c, suave=70)
        torneado(p, x, -1.3, 1.4, [(.06, 0), (.055, .08), (.09, .12), (.11, .22), (.09, .33), (0, .37)], '#e2d3b6', 16)
    # Sombrero de caña, sobre el primero.
    torneado(p, -1.1, -1.3, 1.68, [(.3, .02), (.29, 0), (.14, .015), (.125, .13), (.1, .16), (0, .165)], '#ead9ae', 30)
    if not p.sencilla:
        for r_, z_ in ((.25, .008), (.19, .012)):
            p.torno(Q, (-1.1, -1.3, 1.683+z_), [(r_, 0), (r_+.025, -.002)], 30, color='#2a211b', tapas=False)
        for i in range(14):
            g = 2*pi*i/14
            p.caja(Q, (-1.1+.131*cos(g), -1.3+.131*sin(g), 1.77), (.004, .03, .05), giro=-g*180/pi, color='#2a211b', bisel=0)
    # Mochilas colgadas en los muros.
    for s in S:
        for i in range(3):
            f = -.6+.75*i
            c, d = (('#c8322b', '#f0c23a'), ('#efe6d2', '#5b3524'), ('#2f6b7a', '#e8862e'))[(i+(s > 0)) % 3]
            z = 1.3
            p.tubo('tela', [(s*1.88, f-.1, z+.08), (s*1.9, f-.02, z+.52), (s*1.9, f+.02, z+.52), (s*1.88, f+.1, z+.08)], .014, 5, color=d)
            p.torno('tela', (s*1.82, f, z-.18), [(.03, 0), (.11, .04), (.13, .14), (.12, .27), (.115, .27)], 16, color=c)
            for z_ in (() if p.sencilla else (.06, .13, .2)):
                p.torno('tela', (s*1.82, f, z-.18+z_), [(.131, 0), (.131, .025)], 16, color=d, tapas=False)
    p.mover(0, -1.6, 0)
    box(p, M, 0, 0, .25, .9, .4, .5, '#8a6240', .012)
    for s in S:
        p.caja('tela', (s*.1-.2, .02, .53), (.1, .25, .05), color='#efe6d2', bisel=.02)
        p.tubo('tela', [(s*.1-.24, -.05, .55), (s*.1-.2, .0, .58), (s*.1-.16, -.05, .55)], .006, 4, color='#1d1e22')
    p.torno('tela', (.22, 0, .5), [(.02, 0), (.09, .03), (.1, .08), (.08, .13), (.02, .16)], 14, color='#c08a3c')
    p.mover()


def atril(p):
    """Ficha de sala sobre su pie."""
    torneado(p, 0, 0, 0, [(.16, 0), (.16, .015), (.02, .03), (.018, .92)], '#2b2d31', 16)
    p.caja(Q, (0, .02, .98), (.46, .02, .32), cabeceo=-52, color='#f4efe4', bisel=.005)
    for i in range(0 if p.sencilla else 6):
        t = .11-.042*i
        p.caja(Q, (-.03*(i % 2), .034-t*.788+.008, .98+t*.616+.012), (.34 if i else .22, .002, .012 if i else .022), cabeceo=-52, color='#4a4540', bisel=0)


def panel(p):
    """Mampara de sala para colgar por los dos lados."""
    box(p, Q, 0, 0, 1.45, 3.2, .22, 2.9, '#e9e2d4', .01)
    box(p, Q, 0, 0, .05, 3.1, .5, .1, '#2b2d31', .01)


# ---- Cuadros -------------------------------------------------------------
def marco_(p, w, h, c=ORO, a=.09):
    for s in S:
        p.caja(Q, (s*(w+a)/2, .035, 0), (a, .07, h+2*a), color=c, bisel=.02)
        p.caja(Q, (0, .035, s*(h+a)/2), (w, .07, a), color=c, bisel=.02)
        if not p.sencilla:
            box(p, Q, s*(w/2+.006), .052, 0, .014, .02, h+.02, '#3b2519', 0)
            box(p, Q, 0, .052, s*(h/2+.006), w, .02, .014, '#3b2519', 0)


class Lienzo:
    """Pinta manchas en medidas de 0 a 1, una encima de otra."""
    def __init__(self, p, w, h, fondo, marco=ORO):
        self.p, self.w, self.h, self.y = p, w, h, .02
        marco_(p, w, h, marco)
        self.m([(0, 0), (1, 0), (1, 1), (0, 1)], fondo)

    def m(self, pts, c, fino=False):
        if fino and self.p.sencilla:
            return self
        q = [((min(1, max(0, x))-.5)*self.w, (min(1, max(0, z))-.5)*self.h) for x, z in pts]
        limpio = [a for i, a in enumerate(q) if abs(a[0]-q[i-1][0])+abs(a[1]-q[i-1][1]) > 1e-5]
        if len(limpio) < 3:
            return self
        self.y += .0004
        liso(self.p, limpio, c, self.y)
        return self

    def e(self, x, z, a, b=None, c='#fff', g=0., n=16, fino=False):
        k = self.w/self.h
        return self.m([(x+u, z+v*k) for u, v in elipse(0, 0, a, b, 8 if self.p.sencilla else n, g)], c, fino)

    def cielo(self, tonos, z0, z1=1.):
        n = len(tonos)
        for i, c in enumerate(tonos):
            a, b = z0+(z1-z0)*i/n, z0+(z1-z0)*(i+1)/n
            self.m([(0, a), *[(x/6, a+.012*sin(x*2.1+i)) for x in range(7)], (1, a), (1, b+.02), (0, b+.02)], c)
        return self

    def loma(self, z, alto, c, s=0, n=22):
        r = Random(f'loma{s}')
        f = [r.uniform(1, 6) for _ in range(6)]
        n = 9 if self.p.sencilla else n
        return self.m([(0, 0), (1, 0), *[(x, z+alto*(.5*sin(f[0]+x*f[1])+.3*sin(f[2]+x*f[3]*2)+.14*sin(f[4]+x*f[5]*5))) for x in (1-i/n for i in range(n+1))]], c)


def c_sabana(p):
    """Atardecer en la Sabana, con eucaliptos, una casa y los cerros azules."""
    q = Lienzo(p, 2.1, 1.25, '#f0c98a')
    q.cielo(('#f2b56b', '#eec083', '#dcc49a', '#b7bfae', '#8fb0b4', '#6f9aac'), .45)
    q.e(.72, .56, .045, c='#fff0c4').loma(.5, .1, '#7d93a5', 1).loma(.44, .09, '#5b7a86', 2).loma(.37, .05, '#4d6a4c', 3)
    q.loma(.3, .03, '#8a9a4a', 4).loma(.2, .05, '#a9a552', 5).loma(.09, .05, '#c9b25c', 6)
    for i, x in enumerate((.08, .13, .17, .24, .29, .86, .91, .95)):
        h = .26+.06*sin(i*2.3)
        q.m([(x-.003, .28), (x+.003, .28), (x+.002, .28+h*.7), (x-.002, .28+h*.7)], '#4a3a30')
        q.e(x, .3+h*.72, .022, .038, '#2f4f45', .1*sin(i)).e(x+.006, .33+h*.78, .014, .024, '#4b7258', 0, 12, True)
    q.m([(.5, .25), (.66, .25), (.66, .31), (.5, .31)], '#f1e6cf').m([(.48, .31), (.68, .31), (.64, .37), (.52, .37)], '#a8543a')
    for x in (.53, .58, .63):
        q.m([(x-.008, .25), (x+.008, .25), (x+.008, .29), (x-.008, .29)], '#5d6b3a', True)
    for x, z, k in ((.3, .15, 1), (.38, .12, 1.2), (.76, .16, .9)):
        q.e(x, z, .018*k, .011*k, '#f0e8da').e(x+.019*k, z+.006, .006*k, None, '#3a2a22', 0, 10, True)
        for s in (-.01, .008):
            q.m([(x+s*k, z-.035*k), (x+(s+.004)*k, z-.035*k), (x+(s+.004)*k, z), (x+s*k, z)], '#3a2a22', True)


def c_tranvia(p):
    """El tranvía bajo la lluvia, con paraguas y la torre de una iglesia."""
    q = Lienzo(p, 1.5, 1.8, '#8b98a0', CAOBA)
    q.cielo(('#b9b7a8', '#a3a9a6', '#8a979c', '#76868f', '#66757f'), .42)
    q.m([(0, .2), (.28, .3), (.28, .74), (.2, .74), (.2, .8), (0, .86)], '#6b4a3f').m([(1, .16), (.72, .3), (.72, .7), (.84, .72), (.84, .8), (1, .84)], '#7d6a52')
    q.m([(.4, .32), (.52, .32), (.52, .72), (.46, .84), (.4, .72)], '#8d8474').m([(.28, .32), (.4, .32), (.4, .55), (.28, .58)], '#5e5a58').m([(.52, .32), (.72, .32), (.72, .6), (.52, .56)], '#6d6459')
    for i in range(3):
        for j in range(4):
            q.m([(.03+.08*i, .42+.1*j-.01*i), (.07+.08*i, .43+.1*j-.01*i), (.07+.08*i, .49+.1*j-.01*i), (.03+.08*i, .49+.1*j-.01*i)], '#e9bf6a' if (i+j) % 3 == 0 else '#2f2b30', True)
            q.m([(.76+.08*i, .42+.1*j), (.8+.08*i, .41+.1*j), (.8+.08*i, .48+.1*j), (.76+.08*i, .48+.1*j)], '#e9bf6a' if (i*2+j) % 4 == 0 else '#3a332f', True)
    q.m([(0, 0), (1, 0), (1, .2), (.66, .33), (.34, .33), (0, .22)], '#59616a').m([(.2, 0), (.8, 0), (.6, .33), (.44, .33)], '#6d747a')
    for s in (-1, 1):
        q.m([(.5+s*.17, 0), (.5+s*.19, 0), (.5+s*.05, .33), (.5+s*.045, .33)], '#d9d6c8')
    q.m([(.34, .14), (.66, .14), (.66, .5), (.34, .5)], '#b5352b').m([(.33, .48), (.67, .48), (.62, .55), (.38, .55)], '#e6d6ae').m([(.36, .3), (.64, .3), (.64, .46), (.36, .46)], '#f3d489')
    for x in (.45, .55):
        q.m([(x-.006, .3), (x+.006, .3), (x+.006, .46), (x-.006, .46)], '#7a2420')
    q.m([(.34, .24), (.66, .24), (.66, .27), (.34, .27)], '#e6d6ae').e(.5, .2, .03, c='#fff3c8').e(.42, .39, .02, .026, '#3a2f2c', 0, 12, True).e(.58, .38, .02, .026, '#3a2f2c', 0, 12, True)
    q.m([(.36, .0), (.64, .0), (.6, .12), (.4, .12)], '#8d5a4a')
    for x, z, k, c in ((.16, .1, 1, '#23262b'), (.26, .18, .7, '#2f4a54'), (.84, .08, 1.15, '#4a2a2a'), (.74, .18, .7, '#23262b')):
        q.m([(x-.035*k, z-.08*k), (x+.035*k, z-.08*k), (x+.025*k, z+.1*k), (x-.025*k, z+.1*k)], '#2b2a2e').e(x, z+.12*k, .016*k, c='#c99a78')
        q.m([(x-.09*k, z+.13*k), (x-.06*k, z+.18*k), (x, z+.205*k), (x+.06*k, z+.18*k), (x+.09*k, z+.13*k), (x+.03*k, z+.145*k), (x-.03*k, z+.145*k)], c)
    r = Random('lluvia')
    for _ in range(46):
        x, z = r.random(), r.uniform(.05, .95)
        q.m([(x, z), (x+.003, z), (x-.012, z-.06), (x-.014, z-.06)], '#cfd8da', True)


def c_frutas(p):
    """Bodegón de plaza: guanábana, lulos, uchuvas, curubas y un banano."""
    q = Lienzo(p, 1.6, 1.2, '#2f4a4a', CAOBA)
    q.m([(0, .36), (1, .42), (1, 1), (0, 1)], '#3b5f5a').m([(.1, .4), (.5, .42), (.62, 1), (.0, 1), (0, .7)], '#477068', True)
    q.m([(0, 0), (1, 0), (1, .4), (0, .34)], '#a8532f').m([(0, 0), (1, 0), (1, .1), (0, .06)], '#7d3b2b').m([(.08, .05), (.7, .02), (.84, .3), (.2, .34)], '#e6d6ae')
    q.e(.48, .33, .25, .07, '#1f3a5a').e(.48, .36, .25, .07, '#3f6a9a').e(.48, .37, .22, .05, '#24446a')
    q.m([(.34, .36), (.3, .52), (.36, .68), (.46, .72), (.55, .64), (.57, .48), (.52, .36)], '#5d8b45').m([(.36, .4), (.33, .52), (.38, .65), (.44, .66), (.41, .5), (.43, .38)], '#7fae55')
    r = Random('espinas')
    for _ in range(20):
        x, z = r.uniform(.35, .53), r.uniform(.42, .66)
        q.m([(x, z), (x+.012, z+.006), (x+.004, z+.024)], '#3c6b36', True)
    q.m([(.6, .4), (.7, .44), (.8, .55), (.84, .68), (.8, .66), (.72, .56), (.6, .5)], '#f0c23a').m([(.6, .46), (.7, .52), (.79, .62), (.84, .68), (.74, .6), (.62, .53)], '#d9a02a', True)
    for x, z, a in ((.24, .4, .06), (.15, .3, .066), (.3, .29, .058)):
        q.e(x, z, a, None, '#e8862e').e(x-.014, z+.02, a*.62, None, '#f2a548').e(x+.004, z+.045, a*.2, a*.1, '#5d6b3a', .3, 10)
    for x, z in ((.68, .22), (.74, .27), (.79, .2), (.72, .16), (.85, .25), (.63, .15)):
        q.e(x, z, .027, None, '#eab12f').e(x-.007, z+.01, .012, None, '#f8dd7c', 0, 10, True)
        q.m([(x-.005, z+.03), (x+.03, z+.06), (x+.008, z+.075), (x-.022, z+.055)], '#cdbb7a', True)
    for x, g in ((.44, .5), (.53, .2)):
        q.e(x, .16, .07, .024, '#c9c04a', g).e(x+.01, .17, .05, .01, '#e6df82', g, 12, True)
    q.e(.9, .36, .04, .09, '#dfe6e4').e(.9, .44, .032, .012, '#7fa0a0')


def c_tejedora(p):
    """Retrato de una tejedora de mirada firme, con trenzas y rebozo rojo."""
    q = Lienzo(p, 1.1, 1.45, '#3d5a5c')
    q.m([(0, .45), (1, .6), (1, 1), (0, 1)], '#547a76').m([(0, .7), (.6, 1), (0, 1)], '#6d9088', True)
    q.m([(.02, 0), (.98, 0), (.9, .26), (.68, .4), (.5, .36), (.32, .4), (.1, .26)], '#a12f2a').m([(.1, .0), (.3, 0), (.42, .36), (.32, .4), (.12, .26)], '#c4453a').m([(.7, 0), (.9, 0), (.88, .25), (.7, .38)], '#7d211f')
    q.m([(.38, .26), (.62, .26), (.6, .46), (.4, .46)], '#9a5f3f').m([(.36, .3), (.5, .2), (.64, .3), (.5, .34)], '#f1e6cf')
    q.e(.5, .66, .2, .27, '#241a1a').e(.5, .62, .155, .2, '#b8764c').m([(.5, .43), (.6, .47), (.655, .6), (.63, .74), (.53, .78), (.55, .6)], '#9a5f3f')
    q.m([(.345, .66), (.36, .8), (.5, .87), (.64, .8), (.655, .66), (.6, .76), (.5, .79), (.4, .76)], '#1c1416').m([(.495, .87), (.505, .87), (.505, .77), (.495, .77)], '#5b3a30')
    for s in (-1, 1):
        q.e(.5+s*.068, .625, .032, .013, '#f3ead9').e(.5+s*.066, .625, .013, None, '#1b1212', 0, 12)
        q.m([(.5+s*.025, .665), (.5+s*.07, .682), (.5+s*.115, .66), (.5+s*.07, .67)], '#1c1416')
        q.m([(.5+s*.03, .642), (.5+s*.07, .652), (.5+s*.105, .635), (.5+s*.07, .643)], '#5b3322')
        for i in range(7):
            q.e(.5+s*(.21+.018*sin(i*1.2)), .5-.055*i, .034, .026, ('#1c1416', '#33242a')[i % 2], s*.5*(-1)**i, 12)
        q.m([(.5+s*.19, .1), (.5+s*.25, .1), (.5+s*.26, .06), (.5+s*.18, .06)], '#e6b93a')
        q.e(.5+s*.165, .55, .014, .02, ORO)
    q.m([(.49, .64), (.515, .64), (.54, .545), (.5, .53), (.475, .545)], '#8a5236').m([(.44, .487), (.5, .497), (.56, .487), (.5, .465)], '#8e3a30').m([(.44, .487), (.56, .487), (.5, .481)], '#4e1d1b', True)
    q.m([(.38, .58), (.42, .6), (.43, .53), (.39, .51)], '#cf8d60', True)
    for i in range(7):
        q.e(.38+.04*i, .31-.03*sin(pi*i/6), .014, None, ('#e6b93a', '#f1e6cf', '#3f8a8a')[i % 3], 0, 10)


def c_boyero(p):
    """Retrato de un viejo de sombrero y ruana, a contraluz de la ventana."""
    q = Lienzo(p, 1.1, 1.45, '#6b4a35', CAOBA)
    q.m([(.62, .5), (1, .5), (1, 1), (.62, 1)], '#e9cf94').m([(.66, .54), (.8, .54), (.8, .96), (.66, .96)], '#b5cdd0').m([(.84, .54), (1, .54), (1, .96), (.84, .96)], '#9dbcc4').loma(0, 0, '#5b3d2c', 1)
    q.m([(.66, .54), (.8, .54), (.8, .68), (.72, .72), (.66, .66)], '#6f9367', True)
    q.m([(.0, 0), (1, 0), (.94, .2), (.7, .4), (.5, .44), (.3, .4), (.05, .22)], '#7f7260').m([(0, 0), (.34, 0), (.42, .42), (.3, .4), (.05, .22)], '#9a8b74').m([(.43, 0), (.57, 0), (.54, .42), (.46, .42)], '#5d5244')
    for s in (-1, 1):
        q.m([(.5+s*.2, 0), (.5+s*.25, 0), (.5+s*.15, .41), (.5+s*.12, .42)], '#e2d3b0')
    q.m([(.4, .36), (.6, .36), (.58, .5), (.42, .5)], '#8a5a3c').e(.5, .6, .145, .17, '#a9704a').m([(.5, .43), (.6, .5), (.643, .62), (.6, .72), (.53, .7)], '#8a5638')
    q.m([(.37, .56), (.4, .46), (.5, .415), (.6, .46), (.63, .56), (.57, .505), (.5, .5), (.43, .505)], '#d9d3c6').m([(.42, .525), (.5, .55), (.58, .525), (.5, .505)], '#ebe6da')
    q.m([(.46, .517), (.54, .517), (.5, .508)], '#6e3a2e', True)
    for s in (-1, 1):
        q.e(.5+s*.06, .622, .022, .009, '#efe6d6').e(.5+s*.06, .622, .01, None, '#20201f', 0, 10).m([(.5+s*.03, .645), (.5+s*.07, .66), (.5+s*.1, .642), (.5+s*.07, .648)], '#d9d3c6')
        for i in range(3):
            q.m([(.5+s*.09, .615-.012*i), (.5+s*.125, .625-.02*i), (.5+s*.125, .621-.02*i)], '#6e452e', True)
    q.m([(.488, .63), (.512, .63), (.535, .56), (.5, .545), (.468, .56)], '#7c4c32')
    q.m([(.2, .67), (.35, .715), (.5, .725), (.65, .715), (.8, .67), (.66, .69), (.5, .695), (.34, .69)], '#3b2a20').m([(.35, .715), (.37, .85), (.45, .875), (.5, .855), (.55, .875), (.63, .85), (.65, .715), (.5, .728)], '#5b4331').m([(.35, .715), (.65, .715), (.645, .75), (.5, .762), (.355, .75)], '#241813')


def c_paramo(p):
    """Frailejones entre la niebla y una laguna quieta."""
    q = Lienzo(p, 2.0, 1.15, '#b9c6c4')
    q.cielo(('#d6dad2', '#c6d0cb', '#afc0c0', '#97adb2', '#8199a3'), .5)
    q.loma(.6, .14, '#9cafae', 11).loma(.52, .1, '#7f9a94', 12).m([(0, .5), (1, .52), (1, .58), (0, .55)], '#dfe3dc').loma(.44, .06, '#5f7f6c', 13)
    q.m([(.24, .3), (.44, .36), (.74, .37), (.93, .31), (.74, .25), (.42, .24)], '#8fb0b6').m([(.34, .31), (.55, .335), (.8, .32), (.6, .295)], '#c5d6d4').loma(.18, .05, '#7c8a4b', 14).loma(.07, .04, '#5f6f3c', 15)
    r = Random('frailejon')
    for x, z, k in ((.1, .24, .75), (.2, .2, .55), (.86, .22, .7), (.94, .17, .95), (.5, .17, .6), (.36, .1, 1.1), (.68, .08, 1.3), (.07, .05, 1.35)):
        q.m([(x-.012*k, z-.06*k), (x+.012*k, z-.06*k), (x+.01*k, z+.14*k), (x-.01*k, z+.14*k)], '#4d3f31')
        for i in range(11):
            g = pi*(i/10)
            q.e(x+.032*k*cos(g), z+(.15+.045*sin(g))*k, .034*k, .0075*k, ('#c9cf9a', '#a9b67a', '#dfe2b6')[i % 3], g, 10)
        if k > .9:
            for s in (-1, 1):
                q.m([(x, z+.18*k), (x+s*.02*k, z+.27*k), (x+s*.024*k, z+.27*k), (x+.004, z+.18*k)], '#8a8f4a', True).e(x+s*.022*k, z+.28*k, .01*k, None, '#e6c13a', 0, 10, True)
    q.m([(0, .36), (.5, .4), (1, .36), (1, .4), (.5, .435), (0, .41)], '#d3dad3', True)


def c_condor(p):
    """Un cóndor hecho de planos: geometría, no pluma."""
    q = Lienzo(p, 2.2, 1.5, '#e9dfc8', '#23262b')
    q.m([(0, 0), (1, 0), (1, .3), (0, .18)], '#c8502f').m([(0, .18), (1, .3), (1, .36), (0, .26)], '#e8a63a').m([(.6, .36), (1, .5), (1, 1), (.72, 1)], '#b9cfcf').e(.2, .74, .11, None, '#e8a63a', 0, 28)
    N, G, A, R = '#1f2126', '#3b4048', '#2a62ae', '#c8322b'
    q.m([(.5, .52), (.04, .86), (.12, .62)], N).m([(.5, .52), (.12, .62), (.1, .5)], G).m([(.5, .52), (.1, .5), (.16, .4)], N).m([(.5, .52), (.16, .4), (.26, .34)], A).m([(.5, .52), (.26, .34), (.4, .34)], N)
    q.m([(.5, .52), (.97, .9), (.9, .66)], G).m([(.5, .52), (.9, .66), (.93, .54)], N).m([(.5, .52), (.93, .54), (.86, .43)], A).m([(.5, .52), (.86, .43), (.76, .36)], N).m([(.5, .52), (.76, .36), (.6, .34)], G)
    q.m([(.42, .6), (.58, .6), (.56, .3), (.5, .22), (.44, .3)], N).m([(.44, .3), (.5, .22), (.56, .3), (.6, .1), (.5, .14), (.4, .1)], G).m([(.43, .62), (.57, .62), (.54, .69), (.46, .69)], '#f5f1e6')
    q.m([(.46, .69), (.54, .69), (.56, .8), (.48, .82)], R).m([(.55, .8), (.62, .77), (.6, .74), (.55, .75)], '#e9dfc8').m([(.49, .82), (.53, .88), (.55, .8)], '#8e1a17').e(.525, .77, .008, None, N, 0, 10)
    for i in range(5):
        q.m([(.15+.05*i, .62-.01*i), (.17+.05*i, .62-.01*i), (.2+.045*i, .58), (.18+.045*i, .575)], '#f5f1e6', True).m([(.83-.05*i, .64-.012*i), (.85-.05*i, .64-.012*i), (.82-.045*i, .6), (.8-.045*i, .595)], '#f5f1e6', True)


def c_plaza(p):
    """Día de mercado: canastos, sombreros y toldos en rombos de color."""
    q = Lienzo(p, 2.3, 1.4, '#e3c58a', CAOBA)
    q.cielo(('#e9d3a0', '#d8cfa8', '#a9c0b4', '#86aab2'), .62)
    q.loma(.7, .1, '#4f7268', 21).m([(.04, .5), (.3, .5), (.3, .74), (.04, .74)], '#f1e6cf').m([(.02, .74), (.32, .74), (.28, .81), (.06, .81)], '#a8543a').m([(.66, .5), (.97, .5), (.97, .72), (.66, .72)], '#e0b77c').m([(.64, .72), (.99, .72), (.95, .79), (.68, .79)], '#8f4330')
    for i, c in enumerate(('#c8322b', '#f5f1e6', '#2f8f4f', '#f0c23a', '#2a62ae', '#f5f1e6')):
        x = .02+.165*i
        q.m([(x, .5), (x+.16, .5), (x+.13, .6), (x+.03, .6)], c).m([(x+.01, .3), (x+.018, .3), (x+.018, .5), (x+.01, .5)], '#5b3524').m([(x+.03, .3), (x+.15, .3), (x+.15, .38), (x+.03, .38)], ('#8a5a34', '#a47850')[i % 2])
        for j in range(4):
            q.e(x+.05+.026*j, .395, .013, None, ('#e8862e', '#5d8b45', '#c8322b', '#f0c23a')[(i+j) % 4], 0, 10, True)
    r = Random('mercado')
    for x, z, k, c, s in ((.12, .12, 1, '#a12f2a', 1), (.28, .2, .8, '#33454c', 0), (.43, .08, 1.15, '#7f7260', 1), (.58, .18, .85, '#c08a3c', 0), (.74, .1, 1.05, '#2f6b7a', 1), (.9, .16, .9, '#7d3b2b', 0)):
        q.m([(x-.07*k, z-.1*k), (x+.07*k, z-.1*k), (x+.045*k, z+.2*k), (x-.045*k, z+.2*k)], c).m([(x-.07*k, z-.1*k), (x-.02*k, z-.1*k), (x-.01*k, z+.2*k), (x-.045*k, z+.2*k)], '#00000022'[:7] if False else '#e6d6ae', True)
        q.e(x, z+.25*k, .024*k, .03*k, '#a9704a').m([(x-.06*k, z+.275*k), (x+.06*k, z+.275*k), (x+.03*k, z+.3*k), (x+.026*k, z+.35*k), (x-.026*k, z+.35*k), (x-.03*k, z+.3*k)], ('#ead9ae', '#3b2a20')[s])
        q.m([(x+.03*k, z+.02*k), (x+.12*k, z+.02*k), (x+.135*k, z+.1*k), (x+.015*k, z+.1*k)], '#b98a52')
        for j in range(4):
            q.e(x+(.04+.024*j)*k, z+.11*k, .014*k, None, ('#e8862e', '#5d8b45', '#c8322b')[(j+s) % 3], 0, 10, True)


def c_rio(p):
    """Un champán baja por el río grande, con garzas y el sol encima."""
    q = Lienzo(p, 2.0, 1.2, '#e8a65c')
    q.cielo(('#f2c06a', '#f0a95a', '#e08a55', '#c0695a', '#8c5566', '#5d4a6b'), .46)
    q.e(.3, .62, .07, None, '#fff0c0', 0, 24).loma(.52, .05, '#6b4a5e', 31).loma(.48, .035, '#3f4a4a', 32)
    q.m([(0, 0), (1, 0), (1, .46), (0, .46)], '#c9804f').m([(0, 0), (1, 0), (1, .2), (0, .26)], '#8a5560').m([(0, 0), (1, 0), (1, .08), (0, .1)], '#4f4260')
    r = Random('agua')
    for i in range(34):
        x, z, w = r.uniform(.0, .95), r.uniform(.03, .44), r.uniform(.02, .1)
        q.m([(x, z), (x+w*.5, z+.006), (x+w, z), (x+w*.5, z-.005)], '#f6cf84' if abs(x+w/2-.3) < .1 else r.choice(('#dd9a5e', '#a7656a', '#6d5068')), True)
    q.m([(.44, .24), (.88, .24), (.95, .31), (.9, .29), (.5, .29), (.4, .31)], '#2b1f22').m([(.52, .29), (.8, .29), (.8, .33), (.76, .42), (.56, .42), (.52, .33)], '#9a7440').m([(.56, .29), (.74, .29), (.72, .38), (.58, .38)], '#3b2a26')
    for x in (.86, .48):
        q.m([(x-.012, .29), (x+.012, .29), (x+.01, .41), (x-.01, .41)], '#f1e6cf').e(x, .435, .012, .016, '#5b3322', 0, 12).m([(x-.026, .445), (x+.026, .445), (x+.01, .47), (x-.01, .47)], '#ead9ae')
        q.m([(x+.02, .62), (x+.025, .62), (x+.06, .2), (x+.055, .2)], '#3b2a26')
    for x, z, k in ((.12, .8, 1), (.2, .86, .8), (.62, .78, .9), (.7, .83, .7)):
        q.m([(x-.03*k, z+.02*k), (x-.012*k, z+.018*k), (x, z), (x+.012*k, z+.018*k), (x+.03*k, z+.02*k), (x+.01*k, z+.006*k), (x, z-.008*k), (x-.01*k, z+.006*k)], '#f8efe0', True)
    q.m([(0, .1), (.02, .46), (.0, .6)], '#2c3a38')
    for i in range(9):
        g = .2+1.1*i/8
        q.e(.02+.07*cos(g), .5+.1*sin(g)-.05*(i % 2), .09, .014, ('#2c3a38', '#3f5a4a')[i % 2], g-.5, 10)


def c_salto(p):
    """El gran salto de la Sabana bajo la luna, con la casa asomada al borde."""
    q = Lienzo(p, 1.3, 1.8, '#3d5568', CAOBA)
    q.cielo(('#6f8a96', '#587588', '#466075', '#374e66', '#2b3f57'), .5).e(.74, .85, .06, None, '#f3ecd2', 0, 22).e(.765, .862, .05, None, '#2b3f57', 0, 22)
    q.m([(0, 0), (.4, 0), (.38, .3), (.43, .5), (.4, .66), (.26, .7), (0, .74)], '#4b4a44').m([(1, 0), (.58, 0), (.61, .28), (.57, .5), (.6, .64), (.8, .67), (1, .72)], '#3f403d')
    for i in range(7):
        q.m([(0, .1+.09*i), (.36-.01*i, .08+.09*i), (.38, .1+.09*i), (0, .13+.09*i)], ('#5d5b52', '#3c3c38')[i % 2], True).m([(1, .07+.09*i), (.62, .08+.09*i), (.62, .1+.09*i), (1, .1+.09*i)], ('#53524a', '#33342f')[i % 2], True)
    q.m([(.4, .66), (.6, .64), (.59, .5), (.63, .1), (.38, .1), (.42, .5)], '#b9cdd2').m([(.44, .655), (.55, .645), (.55, .4), (.58, .12), (.44, .12), (.46, .4)], '#e3ecea')
    for i in range(6):
        q.m([(.43+.025*i, .6-.03*i), (.437+.025*i, .6-.03*i), (.43+.028*i, .2), (.42+.028*i, .2)], '#9db8c2', True)
    for i, (x, z, a) in enumerate(((.36, .1, .12), (.5, .07, .16), (.66, .11, .12), (.44, .16, .09), (.58, .17, .09))):
        q.e(x, z, a, a*.5, ('#cfdcdc', '#e6eeec', '#bccdd0')[i % 3], 0, 16)
    q.m([(.72, .67), (.94, .7), (.94, .78), (.72, .76)], '#e8dcc0').m([(.7, .76), (.96, .78), (.9, .83), (.76, .82)], '#8f4330')
    for x in (.76, .82, .88):
        q.m([(x, .7), (x+.025, .703), (x+.025, .742), (x, .738)], '#f3c565', True)
    r = Random('monte')
    for i in range(26):
        s = i % 2
        q.e(r.uniform(.0, .3) if s else r.uniform(.66, 1), r.uniform(.64, .7) if s else r.uniform(.6, .66), .05, .018, ('#2c4639', '#3b5a45', '#233a32')[i % 3], r.uniform(-.4, .4), 10)


def c_gato(p):
    """Un gato amarillo en la ventana, con geranios y los tejados detrás."""
    q = Lienzo(p, 1.2, 1.2, '#d9b98a')
    q.m([(0, 0), (1, 0), (1, 1), (0, 1)], '#c56b4a').m([(.14, .16), (.86, .16), (.86, .94), (.14, .94)], '#3f6b62').m([(.19, .2), (.81, .2), (.81, .9), (.19, .9)], '#a9ccd6')
    q.m([(.19, .5), (.34, .56), (.52, .5), (.68, .58), (.81, .53), (.81, .2), (.19, .2)], '#6f93a0').m([(.19, .2), (.81, .2), (.81, .38), (.66, .44), (.5, .37), (.34, .43), (.19, .36)], '#b9654a')
    for i in range(8):
        q.m([(.2+.08*i, .2), (.208+.08*i, .2), (.218+.08*i, .38), (.21+.08*i, .38)], '#8f4330', True)
    q.m([(.485, .2), (.515, .2), (.515, .9), (.485, .9)], '#3f6b62').m([(.1, .12), (.9, .12), (.9, .19), (.1, .19)], '#e8d9b8')
    q.e(.38, .33, .12, .15, '#e0a03c').e(.38, .53, .09, .08, '#e0a03c').m([(.3, .56), (.31, .67), (.37, .6)], '#e0a03c').m([(.46, .56), (.45, .67), (.39, .6)], '#e0a03c').m([(.49, .22), (.62, .2), (.72, .24), (.7, .27), (.61, .235), (.5, .26)], '#e0a03c')
    q.e(.38, .28, .065, .09, '#f2d9a2').e(.38, .5, .04, .03, '#f2d9a2').m([(.37, .515), (.39, .515), (.38, .5)], '#a8503f')
    for s in (-1, 1):
        q.e(.38+s*.04, .545, .016, .02, '#4f7a3a').e(.38+s*.04, .545, .005, .018, '#16130f', 0, 10)
        for i in range(3):
            q.m([(.38+s*.07, .5-.01*i), (.38+s*.15, .515-.025*i), (.38+s*.15, .511-.025*i)], '#f6ecd6', True)
    for i in range(5):
        q.m([(.28, .24+.045*i), (.335, .255+.045*i), (.28, .262+.045*i)], '#b87726', True).m([(.48, .24+.045*i), (.425, .255+.045*i), (.48, .262+.045*i)], '#b87726', True)
    q.m([(.64, .17), (.8, .17), (.82, .32), (.62, .32)], '#8f4330').m([(.61, .3), (.83, .3), (.83, .34), (.61, .34)], '#a8543a')
    r = Random('geranio')
    for i in range(22):
        q.e(.72+r.uniform(-.1, .1), .4+r.uniform(-.06, .08), .035, .022, ('#3c6b3c', '#5d8b45', '#2f5636')[i % 3], r.uniform(-1, 1), 10)
    for i in range(13):
        q.e(.72+r.uniform(-.11, .11), .48+r.uniform(-.04, .1), .024, None, ('#d8405a', '#e86a7c', '#c22f45')[i % 3], 0, 9)


def c_noche(p):
    """Callejón empedrado de noche, con balcones, faroles y alguien que vuelve a casa."""
    q = Lienzo(p, 1.5, 1.9, '#1f2c44', CAOBA)
    q.cielo(('#3c5070', '#2f4161', '#253453', '#1c2945'), .5)
    r = Random('estrellas')
    for _ in range(26):
        q.e(r.uniform(.25, .75), r.uniform(.72, .98), .0035, None, '#f2e9c9', 0, 5, True)
    q.loma(.6, .1, '#16243a', 44).m([(.43, .5), (.57, .5), (.57, .72), (.5, .79), (.43, .72)], '#33405a')
    q.m([(0, 0), (.3, .32), (.42, .42), (.42, .66), (.3, .74), (0, .93)], '#2f6f78').m([(1, 0), (.7, .32), (.58, .42), (.58, .64), (.7, .72), (1, .9)], '#b9683f').m([(0, .9), (.3, .72), (.44, .645), (.44, .68), (.31, .77), (0, .97)], '#5b2f28').m([(1, .87), (.7, .7), (.56, .625), (.56, .66), (.69, .75), (1, .94)], '#4b2723')
    q.m([(0, 0), (1, 0), (.58, .42), (.42, .42)], '#4b5468').m([(.36, 0), (.64, 0), (.52, .42), (.48, .42)], '#5d6780')
    for i in range(9):
        z = .03+.045*i*(1-.02*i)
        for j in range(5):
            x0, x1 = .0+z, 1-z
            q.e(x0+(x1-x0)*(j+.5+.3*(i % 2))/5.4, z, .035*(1-z*1.6), .009, ('#6a7590', '#3f475a')[(i+j) % 2], 0, 9, True)
    for (a, b), lado in zip(((.08, .16), (.24, .3), (.92, .84), (.76, .7)), (0, 0, 1, 1)):
        h = lambda x, v: .0+(.42-.0)*0+v
        t0 = a if not lado else 1-a
        z0, z1 = .46-.1*(1-t0/.42)*.1, .68-.0*t0+.1*(1-t0/.42)*.6
        q.m([(a, z0), (b, z0+.01), (b, z1-.03), (a, z1)], '#f0c060').m([(a, z0-.035), (b, z0-.02), (b, z0+.05), (a, z0+.04)], '#2b1f22')
        for k in range(4):
            x = a+(b-a)*(k+.5)/4
            q.m([(x-.003, z0-.03), (x+.003, z0-.03), (x+.003, z0+.05), (x-.003, z0+.05)], '#e8b45a', True)
    for x, z, k in ((.3, .6, 1.1), (.68, .58, .95), (.45, .57, .5)):
        q.e(x, z, .075*k, None, '#6b6a58', 0, 18).e(x, z, .045*k, None, '#b59b56', 0, 18).m([(x-.015*k, z-.025*k), (x+.015*k, z-.025*k), (x+.022*k, z+.025*k), (x-.022*k, z+.025*k)], '#ffeaa8')
    q.m([(.47, .2), (.53, .2), (.525, .34), (.475, .34)], '#15161c').e(.5, .36, .013, None, '#a9704a').m([(.47, .37), (.53, .37), (.515, .378), (.512, .4), (.488, .4), (.485, .378)], '#15161c').m([(.47, .2), (.53, .2), (.6, .07), (.5, .05)], '#333a4a')


def c_colibri(p):
    """Un colibrí suspendido frente a una flor de páramo."""
    q = Lienzo(p, 1.1, 1.1, '#e9e0c4', '#23262b')
    q.m([(0, 0), (1, 0), (1, .24), (.5, .3), (0, .2)], '#c9cfa2').e(.25, .78, .16, None, '#f0c98a', 0, 26)
    q.m([(.78, 0), (.81, 0), (.76, .4), (.7, .62), (.68, .61), (.74, .4)], '#4f6b3a')
    for i, (x, z, g) in enumerate(((.7, .2, 2.4), (.84, .28, .6), (.68, .36, 2.6), (.82, .44, .5))):
        q.e(x, z, .1, .028, ('#5d8b45', '#3f6b3a')[i % 2], g, 14)
    for i in range(5):
        g = -2.6+.42*i
        q.e(.68+.06*cos(g), .62+.07*sin(g)*1.0, .075, .025, ('#c8322b', '#e0574a')[i % 2], g, 14)
    q.e(.68, .62, .03, None, '#f0c23a')
    q.m([(.36, .62), (.1, .93), (.06, .8), (.2, .64)], '#2f8f7a').m([(.36, .62), (.1, .93), (.2, .96), (.4, .7)], '#54b39a').m([(.38, .62), (.3, .96), (.44, .94), (.44, .66)], '#2a7f8f')
    for i in range(6):
        q.m([(.33-.03*i, .645+.01*i), (.13-.01*i+.03*i, .9-.03*i), (.14-.01*i+.03*i, .905-.03*i)], '#1d5a55', True)
    q.m([(.3, .5), (.12, .3), (.07, .16), (.16, .24), (.2, .14), (.26, .3), (.37, .47)], '#1f5f6b').m([(.3, .5), (.16, .24), (.2, .14), (.3, .38)], '#3f8a8a', True)
    q.e(.37, .56, .12, .075, '#3fa07a', .9).e(.4, .55, .07, .045, '#dfe7d2', .9).e(.45, .67, .058, .052, '#2f8f5a').e(.462, .64, .04, .03, '#c0389a', .3).m([(.495, .69), (.495, .675), (.66, .635)], '#1d1e22').e(.465, .685, .01, None, '#101012', 0, 10).e(.468, .69, .0035, None, '#ffffff', 0, 6, True)


def c_cafetal(p):
    """Montañas de café en hileras, palmas altas y una casa de corredor."""
    q = Lienzo(p, 2.1, 1.3, '#cfe0d6')
    q.cielo(('#f3e2b4', '#dfe3c4', '#bcd6cf', '#9cc2c8', '#82b0bf'), .55).loma(.66, .14, '#8fb0ae', 51).loma(.56, .13, '#5f8f7c', 52).loma(.44, .12, '#3f7552', 53)
    r = Random('surcos')
    q.loma(.3, .1, '#4f8a45', 54)
    for j in range(8):
        q.m([(0, .03+.045*j), *[(x/10, .03+.045*j+.03*sin(x*.8+j*.3)) for x in range(1, 11)], *[(x/10, .05+.045*j+.03*sin(x*.8+j*.3)) for x in range(10, -1, -1)]], ('#2f6a38', '#68a050')[j % 2])
    for i in range(44):
        x, j = r.random(), r.randrange(8)
        q.e(x, .045+.045*j+.03*sin(x*8+j*.3), .006, None, ('#c8322b', '#e0574a', '#7d1f1f')[i % 3], 0, 7, True)
    for x, h in ((.12, .5), (.19, .42), (.27, .55), (.88, .5), (.94, .44)):
        q.m([(x-.004, .3), (x+.004, .3), (x+.003, .3+h), (x-.003, .3+h)], '#d6cdb6')
        for i in range(8):
            g = pi*i/7-.15
            q.e(x+.028*cos(g), .3+h+.018*sin(g)*1.6-.006, .034, .007, ('#3c6b3c', '#5d8b45')[i % 2], g*.9, 9)
    q.m([(.5, .36), (.78, .36), (.78, .5), (.5, .5)], '#f5efe0').m([(.47, .5), (.81, .5), (.75, .6), (.53, .6)], '#b5543a').m([(.48, .36), (.8, .36), (.8, .39), (.48, .39)], '#c8322b')
    for i in range(6):
        q.m([(.5+.055*i, .36), (.508+.055*i, .36), (.508+.055*i, .5), (.5+.055*i, .5)], ('#2a62ae', '#c8322b')[i % 2])
        if i < 5:
            q.m([(.517+.055*i, .39), (.542+.055*i, .39), (.542+.055*i, .47), (.517+.055*i, .47)], ('#2f6b4a', '#7d3b2b')[i % 2], True)


def c_baile(p):
    """Una pareja que baila bajo bombillos de colores."""
    q = Lienzo(p, 1.4, 1.7, '#5a2a3a')
    q.m([(0, .2), (1, .28), (1, 1), (0, 1)], '#7a3442').m([(.1, .24), (.7, .27), (.9, 1), (.2, 1)], '#944350', True).m([(0, 0), (1, 0), (1, .28), (0, .2)], '#c08a4a').m([(.15, .02), (.9, .05), (.75, .2), (.25, .17)], '#d9a860')
    for i in range(11):
        x = .04+.092*i
        q.e(x, .9-.12*sin(pi*i/10)+.03, .018, .018, ('#f0c23a', '#e86a4a', '#5fb0a0', '#f5efe0')[i % 4], 0, 12)
    q.m([(0, .935), (.5, .815), (1, .935), (1, .94), (.5, .82), (0, .94)], '#2b1a20', True)
    # Él.
    q.m([(.56, .08), (.63, .07), (.66, .4), (.58, .42)], '#23262e').m([(.66, .1), (.74, .06), (.7, .4), (.61, .42)], '#2f333d').m([(.53, .38), (.71, .38), (.72, .66), (.56, .67)], '#f5efe0').m([(.56, .62), (.35, .71), (.33, .67), (.56, .55)], '#e6ddc8').m([(.6, .64), (.65, .64), (.648, .72), (.6, .72)], '#6b3d27').e(.625, .74, .05, .05, '#7d4a30').m([(.53, .775), (.73, .785), (.68, .8), (.67, .85), (.58, .845), (.575, .795)], '#ead9ae').m([(.575, .795), (.675, .803), (.674, .815), (.575, .808)], '#2a211b')
    q.m([(.55, .665), (.7, .66), (.66, .62), (.61, .6), (.57, .62)], '#c8322b')
    # Ella.
    q.m([(.3, .42), (.47, .42), (.62, .2), (.5, .1), (.34, .07), (.14, .13), (.08, .26)], '#e0b03a').m([(.14, .13), (.34, .07), (.5, .1), (.62, .2), (.56, .24), (.46, .15), (.34, .12), (.18, .18)], '#f5efe0').m([(.3, .42), (.36, .42), (.26, .12), (.16, .16)], '#c98f26', True).m([(.3, .42), (.47, .42), (.46, .62), (.33, .62)], '#d8405a')
    q.m([(.43, .6), (.58, .55), (.6, .59), (.45, .64)], '#8a5236').m([(.34, .6), (.3, .66), (.34, .7), (.38, .64)], '#8a5236').m([(.33, .655), (.38, .69), (.36, .72), (.31, .69)], '#8a5236').e(.4, .69, .045, .05, '#8a5236').m([(.34, .69), (.35, .75), (.42, .765), (.455, .72), (.43, .735), (.38, .73)], '#1c1416').e(.34, .74, .03, None, '#1c1416').e(.355, .755, .018, None, '#e86a4a', 0, 10)
    q.m([(.3, .09), (.35, .075), (.36, .02), (.3, .02)], '#8a5236').m([(.29, .03), (.38, .03), (.39, .01), (.29, .01)], '#c8322b').m([(.44, .1), (.48, .1), (.53, .05), (.48, .04)], '#8a5236')


PARTS = dict(meteorito=meteorito, busto_a=lambda p: busto(p, 0), busto_b=lambda p: busto(p, 1), busto_c=lambda p: busto(p, 2), guardian=guardian, felino=felino, urnas=urnas, vasijas=vasijas, telar=telar, bici=bici, chiva=chiva, radio=radio, mascaras=mascaras, musica=musica,
             celda_presa=celda_presa, celda_hojas=celda_hojas, celda_mapa=celda_mapa, celda_hilos=celda_hilos, atril=atril, panel=panel, **{f'c_{n}': globals()[f'c_{n}'] for n in CUADROS})
