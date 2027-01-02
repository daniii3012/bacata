"""Distrito Graffiti: lo que tiene una manzana de bodegas —persianas, silos, tanques, ductos, postes— y lo que trajeron quienes la pintan.

Lo que va pegado a un muro tiene el muro en f=0 y sale hacia +f.
"""
from math import cos, pi, radians, sin
from random import Random

from justicia import letras
from naves import en
from sitio import *

NAME, PREFIX, PITCH, PESO = 'graffiti', 'gra_', (60, 60), 12_000_000
L_, E_, G_, O_, TA, C_ = 'liso', 'esmalte', 'juego30', 'luz', 'liso', 'concreto'
TARROS = ('#e8304f', '#ffb52e', '#1f8f8a', '#3f6ff0', '#f0447a', '#7bd06a', '#6a3ad0', '#ff7a3c', '#f4f0e4', '#2fb8d0', '#ffe14a', '#16122e')
GRIS, OSC, NEGRO, PINO, PINO_B = '#9aa0a3', '#4a4e54', '#26272b', '#c99f6c', '#a67a4a'


def aro(r, n, f=0., z=0., x=0., de=0., a=360.):
    """Círculo en el plano del piso."""
    return [(x+r*sin(radians(de+(a-de)*i/n)), f+r*cos(radians(de+(a-de)*i/n)), z) for i in range(n+1)]


def disco(r, n, x=0., f=0., z=0.):
    """Círculo de canto, en el plano del muro."""
    return [(x+r*sin(2*pi*i/n), f, z+r*cos(2*pi*i/n)) for i in range(n+1)]


def tarro(p, x, f, z, c, lados=10, caido=None):
    """Lata de aerosol de 19 cm."""
    op = dict(lados=lados, suave=50) | (dict(cabeceo=90, giro=caido) if caido is not None else {})
    if p.sencilla:
        return p.caja(L_, (x, f, z+(.03 if caido is not None else .09)), (.06, .18, .06) if caido is not None else (.06, .06, .18), color=c, bisel=0, giro=caido or 0)
    z0 = z+(.033 if caido is not None else 0)
    p.torno(G_, (x, f, z0), [(.03, 0), (.033, .004), (.033, .012), (.03, .016)], color='#d8dcde', **op)
    p.torno(L_, (x, f, z0), [(.032, .014), (.032, .142)], color=c, tapas=False, **op)
    p.torno(G_, (x, f, z0), [(.032, .142), (.027, .156), (.016, .162)], color='#d8dcde', **op)
    p.torno(L_, (x, f, z0), [(.019, .158), (.019, .182), (.014, .19), (.001, .19)], color=c, **op)


def acanalada(p, x0, x1, f, z0, z1, c, paso=.28, hondo=.036, sale=1, giro=0, cx=0., cf=0.):
    """Lámina de contenedor: dobleces verticales."""
    if p.sencilla:
        with en(p, cx, cf, 0, giro=giro):
            return p.caja(L_, ((x0+x1)/2, f, (z0+z1)/2), (x1-x0, .04, z1-z0), color=c, bisel=0)
    n = max(1, round((x1-x0)/paso)); d = (x1-x0)/n; xs = []
    for i in range(n):
        a = x0+i*d
        xs += [(a, 0), (a+d*.36, 0), (a+d*.5, 1), (a+d*.86, 1)]
    xs.append((x1, 0))
    with en(p, cx, cf, 0, giro=giro):
        p.malla(L_, [(x, f-hondo*q*sale, z) for z in (z0, z1) for x, q in xs], [(i, i+1, len(xs)+i+1, len(xs)+i) for i in range(len(xs)-1)], color=c, suave=20)


# ------------------------------------------------------------------ en los muros
def persiana(p):
    """Marco de una persiana de 4,4 por 4,4; las lamas van pintadas y las pone el mundo."""
    for s in S:
        p.caja(G_, (s*2.29, .09, 2.3), (.18, .18, 4.6), color='#7d8488')
        p.caja(G_, (s*2.17, .13, 2.25), (.07, .05, 4.5), color='#5f666b', fino=True)
        p.caja(L_, (s*2.29, .1, .5), (.2, .2, 1.), color='#e6b432')
        for i in range(3):
            p.caja(L_, (s*2.29, .1, .2+i*.34), (.206, .206, .12), color=NEGRO, ladeo=0, bisel=0, fino=True)
    p.caja(G_, (0, .22, 4.63), (4.86, .44, .5), color='#868d91', bisel=.03)
    p.caja(G_, (0, .25, 4.9), (4.94, .52, .05), color='#6b7276', fino=True)
    p.caja(G_, (0, .09, .07), (4.3, .07, .13), color='#5b6166')
    for s in S:
        p.caja(G_, (s*1.5, .15, .1), (.16, .07, .08), color='#3c4045', fino=True)
        p.torno(G_, (s*1.5, .19, .07), [(.001, -.03), (.035, -.02), (.035, .02), (.001, .03)], 8, cabeceo=90, color='#c9a24a', fino=True)
    p.tubo(G_, [(-.16, .13, .9), (-.16, .2, .9), (.16, .2, .9), (.16, .13, .9)], .014, 6, color='#3c4045', fino=True)


def ventana(p):
    """Ventanal de fábrica: cuadrícula de hierro con vidrios de varias edades."""
    az = Random('ventana'); W, H, n, m = 3.4, 2.1, 7, 4
    p.caja(C_, (0, .09, -.09), (W+.36, .26, .16), color='#b8b2a6')
    for s in S:
        p.caja(G_, (s*W/2, .03, H/2), (.09, .12, H+.06), color='#3f4a50')
    for z in (0, H):
        p.caja(G_, (0, .03, z), (W, .12, .09), color='#3f4a50')
    for i in range(1, n):
        p.caja(G_, (-W/2+W*i/n, .03, H/2), (.035, .06, H), color='#46525a', bisel=0)
    for j in range(1, m):
        p.caja(G_, (0, .035, H*j/m), (W, .06, .035), color='#46525a', bisel=0)
    for i in range(n if not p.sencilla else 1):
        for j in range(m if not p.sencilla else 1):
            w, h = (W/n, H/m) if not p.sencilla else (W, H)
            c = az.choice(('#5f7f8a', '#6d8f96', '#4f6c78', '#7f9c9c', '#587480', '#8aa39a', '#c9a86a' if az.random() < .4 else '#5f7f8a'))
            p.caja('vidrio' if c != '#c9a86a' else L_, (-W/2+w*(i+.5), .012, h*(j+.5)), (w-.01, .016, h-.01), color=c, bisel=0, cabeceo=az.uniform(-1, 1) if not p.sencilla else 0)
    with en(p, -W/2+W*2.5/n, .05, H*.75):
        p.caja(G_, (0, .1, -.1), (W/n*1.0, .03, H/m), color='#3f4a50', cabeceo=28, fino=True)


def puerta(p):
    p.caja(C_, (0, .1, -.04), (1.3, .4, .12), color='#a8a296')
    for s in S:
        p.caja(G_, (s*.55, .05, 1.1), (.1, .14, 2.24), color='#4a5257')
    p.caja(G_, (0, .05, 2.22), (1.2, .14, .1), color='#4a5257')
    p.caja(L_, (0, .03, 1.09), (1., .06, 2.14), color='#c2472f')
    for z in (.45, 1.05):
        p.caja(L_, (0, .065, z), (.78, .02, .42), color='#a83a26', fino=True)
    p.caja('vidrio', (0, .065, 1.7), (.5, .02, .46), color='#6d8f96')
    for i in range(3):
        p.tubo(G_, [(-.25+i*.25, .085, 1.46), (-.25+i*.25, .085, 1.94)], .009, 5, color='#3c4045', fino=True)
    p.tubo(G_, [(.4, .06, .95), (.4, .12, .95), (.4, .12, 1.2), (.4, .06, 1.2)], .014, 6, color='#c9ced0', fino=True)
    p.caja(G_, (0, .34, 2.5), (1.5, .68, .04), color='#7d8488', cabeceo=-8)
    for s in S:
        p.tubo(G_, [(s*.62, .02, 2.26), (s*.62, .6, 2.44)], .016, 5, color='#5b6166', fino=True)


def lampara(p):
    """Cuello de cisne con campana esmaltada. El origen es donde se fija al muro."""
    p.torno(G_, (0, .02, 0), [(.09, -.02), (.09, .02), (.05, .035)], 12, cabeceo=-90, color='#3f4a50')
    p.tubo(G_, [(0, .02, 0), (0, .2, .16), (0, .48, .3), (0, .78, .28), (0, .92, .12), (0, .94, 0)], .022, 7, color='#3f4a50')
    p.torno(L_, (0, .94, -.2), [(.3, -.02), (.3, 0), (.26, .05), (.14, .13), (.06, .2), (.05, .24)], 18, color='#2f6f62', tapas=False)
    p.torno(L_, (0, .94, -.205), [(.292, -.01), (.25, .045), (.13, .12)], 18, color='#f4ecd8', tapas=False, fino=True)
    p.torno(O_, (0, .94, -.2), [(.001, -.06), (.05, -.03), (.06, .02), (.03, .08), (.001, .1)], 9, color='#ffe2a8')


def ducto(p):
    """Ducto de extracción que sube por el muro."""
    c, d = '#a9b0b3', '#8a9296'
    p.caja(G_, (0, .22, .35), (.7, .44, .7), color=c)
    for i in range(6):
        p.caja(G_, (0, .455, .1+i*.1), (.58, .03, .05), color=d, cabeceo=-30, fino=True)
    p.caja(G_, (0, .3, 3.1), (.5, .5, 4.9), color=c)
    for i in range(6):
        p.caja(G_, (0, .3, .8+i*.92), (.56, .56, .05), color=d, fino=True)
    for z in (1.6, 4.3):
        p.caja(G_, (0, .05, z), (.9, .06, .08), color='#5b6166', fino=True)
    p.caja(G_, (0, .5, 5.75), (.5, .9, .5), color=c, cabeceo=18)
    p.caja(L_, (0, .96, 5.63), (.42, .03, .42), color=NEGRO, cabeceo=18)


def aire(p):
    """Ventilador de pared con rejilla."""
    p.caja(G_, (0, .1, 0), (1.1, .2, 1.1), color='#8a9296', bisel=.02)
    p.torno(L_, (0, .2, 0), [(.001, 0), (.45, 0)], 20, cabeceo=-90, color='#1c1e22', tapas=False)
    for i in range(5):
        g = i*72
        with en(p, 0, .21, 0):
            p.placa(G_, (0, 0, 0), [(.05*cos(radians(g+a))+r*cos(radians(g+a*q)), .05*sin(radians(g+a))+r*sin(radians(g+a*q))) for r, a, q in ((.0, -20, 1), (.36, -14, 1), (.36, 26, 1), (.0, 30, 1))], .012, color='#5b6166', bisel=0, fino=True)
    for r in (.14, .25, .36, .46):
        p.tubo(G_, disco(r, 20, 0, .24, 0), .008, 4, color='#c9ced0', fino=True)
    for i in range(4):
        g = i*pi/4
        p.tubo(G_, [(-.46*sin(g), .245, -.46*cos(g)), (.46*sin(g), .245, .46*cos(g))], .008, 4, color='#c9ced0', fino=True)


def bajante(p):
    for z in range(4):
        p.tubo(L_, [(0, .1, z*2.2), (0, .1, z*2.2+2.2)], .055, 8, color='#7f5a46')
        p.torno(L_, (0, .1, z*2.2+2.12), [(.055, 0), (.07, .01), (.07, .09), (.055, .1)], 8, color='#6b4a3a', fino=True)
        p.caja(G_, (0, .05, z*2.2+1.1), (.2, .1, .03), color='#5b6166', fino=True)
    p.tubo(L_, [(0, .1, .12), (0, .16, .05), (0, .3, .03)], .055, 8, color='#7f5a46')


# ------------------------------------------------------------------ en los techos y en la calle
def silo(p):
    R, H = 3.1, 18.
    n = 40
    p.torno(C_, (0, 0, 0), [(R+.22, 0), (R+.22, .42), (R+.1, .5), (R-.2, .5)], n, color='#b3ada2')
    for z in (4.7, 9.1, 13.5):
        p.torno(G_, (0, 0, z), [(R+.004, -.07), (R+.05, -.05), (R+.05, .05), (R+.004, .07)], n, color='#8d9598', tapas=False, fino=True)
    p.torno(G_, (0, 0, H), [(R+.01, -.14), (R+.1, -.1), (R+.1, .04), (R-.05, .1), (.55, 1.75), (.55, 2.05), (.001, 2.2)], n, color='#b8bfc1')
    for i in range(16):
        g = 2*pi*i/16
        p.tubo(G_, [((R-.08)*sin(g), (R-.08)*cos(g), H+.13), (.6*sin(g), .6*cos(g), H+1.78)], .025, 4, color='#9aa2a6', fino=True)
    for i in range(20):
        g = 2*pi*i/20
        p.tubo(G_, [((R+.05)*sin(g), (R+.05)*cos(g), H), ((R+.05)*sin(g), (R+.05)*cos(g), H+1.05)], .02, 5, color='#e6b432', fino=True)
    for z in (.55, 1.05):
        p.tubo(G_, aro(R+.05, 40, z=H+z), .022, 5, color='#e6b432')
    # Escalera con jaula por el lado de +f.
    for s in S:
        p.tubo(G_, [(s*.22, R+.24, .9), (s*.22, R+.24, H+1.05)], .024, 6, color='#e6b432')
    for i in range(56):
        p.tubo(G_, [(-.22, R+.24, 1.1+i*.31), (.22, R+.24, 1.1+i*.31)], .013, 5, color='#e6b432', fino=True)
    for i in range(13):
        z = 2.9+i*1.2
        p.tubo(G_, aro(.38, 12, R+.3, z, 0, -115, 115), .014, 5, color='#e6b432', fino=True)
    for a in (-90, -45, 0, 45, 90):
        p.tubo(G_, [(.38*sin(radians(a)), R+.3+.38*cos(radians(a)), 2.9), (.38*sin(radians(a)), R+.3+.38*cos(radians(a)), 17.3)], .011, 4, color='#e6b432', fino=True)
    # Tolva con su tubo de descarga.
    p.caja(G_, (0, -R-.1, 1.5), (.9, .5, .9), color='#8d9598')
    p.tubo(G_, [(0, -R-.3, 1.3), (0, -R-.42, .9), (0, -R-.42, .55)], .14, 9, color='#7d8488')


def tanque(p):
    for x in S:
        for f in S:
            p.caja(G_, (x*.5, f*.5, .5), (.1, .1, 1.), color='#6b5a4e')
    for f in S:
        p.tubo(G_, [(-.5, f*.5, .1), (.5, f*.5, .9)], .02, 4, color='#6b5a4e', fino=True)
    p.caja(C_, (0, 0, 1.05), (1.5, 1.5, .12), color='#a8a296')
    pr = [(.7, 1.11)]
    for i in range(6):
        pr += [(.74, 1.16+i*.22), (.74, 1.28+i*.22), (.705, 1.32+i*.22)]
    p.torno(L_, (0, 0, 0), pr+[(.6, 2.6), (.3, 2.72), (.28, 2.8), (.001, 2.82)], 22, color='#2f4f7a')
    p.tubo(L_, [(.74, 0, 1.3), (.95, 0, 1.3), (.95, 0, 0)], .03, 6, color='#e6e2d6', fino=True)


def extractor(p):
    p.torno(G_, (0, 0, 0), [(.5, 0), (.5, .06), (.32, .1), (.32, .42)], 14, color='#9aa2a6')
    p.torno(G_, (0, 0, .42), [(.3, 0), (.42, .12), (.46, .28), (.4, .46), (.2, .58), (.001, .6)], 14, color='#5f666b')
    for i in range(16):
        g = 2*pi*i/16
        p.tubo(G_, [(r*sin(g+t), r*cos(g+t), .42+z) for r, z, t in ((.33, .0, 0), (.45, .12, .1), (.49, .28, .2), (.43, .46, .3), (.22, .59, .4))], .026, 4, color='#d3d8da', fino=True)


def chimenea(p):
    p.caja(C_, (0, 0, .2), (1.3, 1.3, .4), color='#a8a296')
    p.torno(G_, (0, 0, .4), [(.42, 0), (.42, 7.6)], 18, color='#8a7668')
    for i in range(5):
        p.torno(G_, (0, 0, .5+i*1.75), [(.43, 0), (.47, .02), (.47, .08), (.43, .1)], 18, color='#6b5a4e', tapas=False, fino=True)
    p.torno(G_, (0, 0, 8.25), [(.6, 0), (.05, .32), (.001, .33)], 16, color='#6b5a4e')
    for i in range(4):
        g = pi/4+i*pi/2
        p.tubo(G_, [(.42*sin(g), .42*cos(g), 7.9), (.42*sin(g), .42*cos(g), 8.3)], .018, 4, color='#6b5a4e', fino=True)
        p.tubo(G_, [(.42*sin(g), .42*cos(g), 6.4), (2.5*sin(g), 2.5*cos(g), .1)], .01, 4, color='#4a4e54', fino=True)


def poste(p):
    """Poste de concreto con crucetas, transformador y farola hacia +f."""
    p.torno(C_, (0, 0, 0), [(.17, 0), (.1, 9.2), (.001, 9.22)], 12, color='#b0aaa0')
    for i in range(3):
        p.torno(G_, (0, 0, 1.9+i*3), [(.165, 0), (.165, .05)], 12, color='#5b6166', tapas=False, fino=True)
    for z in (8.5, 7.7):
        p.caja(G_, (0, .12, z), (1.9, .09, .1), color='#6d7478')
        for x in (-.85, -.35, .35, .85):
            p.torno(L_, (x, .12, z+.05), [(.02, 0), (.055, .03), (.035, .06), (.055, .09), (.03, .14), (.001, .15)], 8, color='#8a4a3a', fino=True)
    p.torno(G_, (.42, 0, 6.1), [(.24, 0), (.27, .04), (.27, .86), (.24, .9), (.1, .98)], 14, color='#8f989c')
    for i in range(8):
        g = 2*pi*i/8
        p.caja(G_, (.42+.29*sin(g), .29*cos(g), 6.55), (.03, .03, .62), color='#7d8488', bisel=0, fino=True)
    for x in (.3, .54):
        p.torno(L_, (x, 0, 7.02), [(.05, 0), (.03, .05), (.05, .1), (.03, .15), (.001, .2)], 7, color='#8a4a3a', fino=True)
    p.tubo(G_, [(0, .1, 6.9), (0, .7, 7.25), (0, 1.5, 7.35)], .03, 6, color='#7d8488')
    p.caja(L_, (0, 1.72, 7.34), (.24, .62, .12), color='#7d8488', bisel=.03)
    p.caja(O_, (0, 1.76, 7.27), (.17, .44, .03), color='#ffdca0')


def portal(p):
    """Cercha de lado a lado del pasaje con el nombre en letras de lámina."""
    for f in (-.25, .25):
        for z in (0, 1.25):
            p.tubo(G_, [(-6.5, f, z), (6.5, f, z)], .05, 7, color='#2b2c31')
        for i in range(13):
            a, b = -6.5+i, -5.5+i
            p.tubo(G_, [(a, f, 0 if i % 2 else 1.25), (b, f, 1.25 if i % 2 else 0)], .026, 5, color='#3a3c42')
    for i in range(14):
        for z in (0, 1.25):
            p.tubo(G_, [(-6.5+i, -.25, z), (-6.5+i, .25, z)], .02, 4, color='#3a3c42', fino=True)
    for s in S:
        p.caja(G_, (s*6.44, 0, .62), (.12, .8, 1.7), color='#3a3c42')
    for giro in (0, 180):
        with en(p, 0, 0, 0, giro=giro):
            for palabra, x, c in (('DISTRITO', -3.05, '#ffe14a'), ('GRAFFITI', 3.05, '#fff2d8')):
                letras(p, palabra, x, .31, .24, .84, c, .1, lejos=True)
            for i in range(26):
                p.torno(O_, (-6.25+i*.5, .33, 1.43), [(.001, -.04), (.035, -.01), (.03, .04), (.001, .06)], 6, color='#ffe2a8', fino=True)


# ------------------------------------------------------------------ el patio
def cajon(p, c, c2, venta):
    """Contenedor de seis metros. El de la venta tiene ventanilla hacia +f."""
    W, D, H = 6.06, 2.44, 2.59
    for x in S:
        for f in S:
            p.caja(L_, (x*(W/2-.08), f*(D/2-.08), H/2), (.16, .16, H), color=c2)
            for z in (.06, H-.06):
                p.caja(L_, (x*(W/2-.085), f*(D/2-.085), z), (.19, .19, .13), color=c2, fino=True)
    for f in S:
        for z in (.08, H-.07):
            p.caja(L_, (0, f*(D/2-.06), z), (W-.3, .12, .14), color=c2)
    for x in S:
        for z in (.08, H-.07):
            p.caja(L_, (x*(W/2-.06), 0, z), (.12, D-.3, .14), color=c2)
    p.caja(L_, (0, 0, H-.03), (W-.1, D-.1, .05), color=c)
    p.caja(TA, (0, 0, .13), (W-.2, D-.2, .05), color='#8a6a48')
    acanalada(p, -W/2+.16, W/2-.16, D/2-.04, .15, H-.14, c, giro=180)
    acanalada(p, -D/2+.16, D/2-.16, 0, .15, H-.14, c, giro=90, cx=W/2-.04)
    for s in S:
        p.caja(L_, (-W/2+.04, s*.53, H/2), (.05, 1.04, H-.3), color=c)
        for q in (.2, .42):
            p.tubo(G_, [(-W/2-.01, s*(q+.12), .2), (-W/2-.01, s*(q+.12), H-.2)], .018, 5, color='#c9ced0', fino=True)
    if not venta:
        return acanalada(p, -W/2+.16, W/2-.16, D/2-.04, .15, H-.14, c)
    x0, x1, z0, z1 = -1.9, 1.9, 1.06, 2.2
    acanalada(p, -W/2+.16, x0, D/2-.04, .15, H-.14, c)
    acanalada(p, x1, W/2-.16, D/2-.04, .15, H-.14, c)
    acanalada(p, x0, x1, D/2-.04, .15, z0, c)
    acanalada(p, x0, x1, D/2-.04, z1, H-.14, c)
    for x in (x0, x1):
        p.caja(L_, (x, D/2-.05, (z0+z1)/2), (.07, .12, z1-z0), color=c2)
    p.caja(L_, (0, D/2-.05, z1), (x1-x0+.07, .12, .07), color=c2)
    p.caja(TA, (0, D/2+.14, z0), (x1-x0+.3, .56, .05), color=PINO)
    with en(p, 0, D/2+.01, z1+.04):
        p.caja(L_, (0, .56, .17), (x1-x0, 1.14, .05), color=c2, cabeceo=-17)
        for s in S:
            p.tubo(G_, [(s*1.8, .02, -.5), (s*1.8, .95, .26)], .016, 5, color='#3c4045', fino=True)
    # Adentro: pared clara, repisas, greca y vitrina.
    p.caja(L_, (0, -D/2+.12, 1.35), (W-.4, .04, 2.3), color='#f0e6cc')
    for z in (1.35, 1.8):
        p.caja(TA, (-.2, -D/2+.3, z), (3.4, .3, .035), color=PINO_B)
    az = Random('venta')
    for z in (1.37, 1.82):
        for i in range(12):
            x = -1.7+i*.28
            p.torno(L_, (x, -D/2+.3, z), [(.045, 0), (.05, .1), (.04, .16), (.042, .18)], 9, color=az.choice(TARROS), fino=True)
    p.torno(G_, (1.15, D/2-.3, z0+.03), [(.14, 0), (.15, .05), (.13, .08), (.13, .44), (.15, .48), (.1, .58), (.03, .64), (.001, .66)], 16, color='#d6b25a')
    p.tubo(G_, [(1.15, D/2-.16, z0+.16), (1.15, D/2-.04, z0+.15), (1.15, D/2-.03, z0+.1)], .014, 6, color='#3c4045', fino=True)
    for i in range(5):
        p.torno(L_, (.55+.1*(i % 3), D/2+.18+.1*(i//3), z0+.025), [(.026, 0), (.034, .075), (.03, .075), (.024, .01)], 9, color='#f6f0e0', fino=True)
    p.caja('vidrio', (-.9, D/2+.06, z0+.2), (.95, .36, .34), color='#a8c4c8')
    for i in range(8):
        p.torno(L_, (-1.24+.1*i, D/2+.06+.06*(i % 2), z0+.06), [(.001, -.02), (.05, -.01), (.055, .015), (.001, .035)], 8, color='#d99a3c', escala=(1.5, .8, 1), giro=i*31, fino=True)
    p.caja(L_, (-2.42, D/2+.03, 1.62), (.82, .04, 1.1), color='#1f2a26')
    letras(p, 'TINTO', -2.42, D/2+.05, 1.9, .15, '#ffe14a', .01)
    for i in range(4):
        p.caja(L_, (-2.42, D/2+.055, 1.7-i*.15), (.5-.08*(i % 2), .008, .03), color='#f4f0e4', bisel=0, fino=True)
    letras(p, 'LA LATA', 0, D/2+.02, H+.06, .5, '#ffe14a', .09, lejos=True)
    p.tubo(G_, [(-1.5, D/2+.05, H+.03), (1.5, D/2+.05, H+.03)], .02, 5, color='#3c4045', fino=True)
    p.torno(O_, (0, .3, 2.44), [(.001, -.07), (.07, -.03), (.07, .03), (.001, .07)], 9, color='#ffe2a8')


def elevador(p):
    """Plataforma de tijera arriba del todo."""
    N, T = '#e8782a', '#33353a'
    p.caja(L_, (0, 0, .42), (2.3, 1.05, .34), color=N, bisel=.03)
    for x in S:
        for f in S:
            p.torno(L_, (x*.82, f*.55, .27), [(.001, -.09), (.2, -.09), (.27, -.06), (.27, .06), (.2, .09), (.001, .09)], 16, cabeceo=90, color=T)
            p.torno(G_, (x*.82, f*.63, .27), [(.13, -.02), (.13, .02), (.001, .03)], 10, cabeceo=-90, color='#d8dcde', fino=True)
    p.caja(L_, (0, .53, .44), (1.1, .02, .18), color=NEGRO, fino=True)
    for i in range(3):
        z0, z1 = .66+i*1.07, .66+(i+1)*1.07
        for f in (-.34, .34):
            for s in S:
                p.tubo(G_, [(-s*.98, f+s*.04, z0), (s*.98, f+s*.04, z1)], .05, 4, color='#b8bfc1')
            p.torno(G_, (0, f, (z0+z1)/2), [(.07, -.1), (.07, .1)], 9, cabeceo=90, color=T, fino=True)
        p.tubo(G_, [(-.98, -.42, z1), (-.98, .42, z1)], .035, 6, color=T, fino=True)
        p.tubo(G_, [(.98, -.42, z1), (.98, .42, z1)], .035, 6, color=T, fino=True)
    p.tubo(G_, [(-.4, 0, .7), (.35, 0, 1.5)], .06, 8, color='#d8dcde', fino=True)
    Z = 3.95
    p.caja(L_, (0, 0, Z), (2.45, 1.1, .1), color=T)
    for x in (-1.2, -.4, .4, 1.2):
        for f in S:
            p.tubo(G_, [(x, f*.52, Z), (x, f*.52, Z+1.1)], .02, 5, color=N)
    for z in (.55, 1.1):
        p.tubo(G_, [(-1.2, -.52, Z+z), (1.2, -.52, Z+z), (1.2, .52, Z+z), (-1.2, .52, Z+z)], .021, 5, color=N, cerrado=True)
    p.caja(L_, (0, 0, Z+.12), (2.44, 1.1, .12), color=N, fino=True) if False else None
    p.caja(L_, (1.05, .4, Z+1.0), (.24, .2, .2), color='#e6b432', fino=True)
    for i in range(5):
        tarro(p, -1.05+i*.1, -.3, Z+.05, TARROS[i])
    p.torno(L_, (.6, -.3, Z+.05), [(.12, 0), (.15, .26), (.14, .26), (.12, .2), (.001, .2)], 14, color='#f4f0e4', fino=True)


def andamio(p):
    """Tres marcos, dos niveles de tablones y su escalera. Los pisos quedan a 2,05 y 4,1."""
    c, L, D = '#d9a23a', 2.6, .62
    for x in (-L, 0, L):
        for f in S:
            p.tubo(G_, [(x, f*D, .06), (x, f*D, 5.2)], .026, 6, color=c)
            p.torno(G_, (x, f*D, 0), [(.08, 0), (.08, .02), (.03, .05), (.03, .1)], 8, color='#7d8488', fino=True)
        for z in (.4, 1.2, 1.98, 3.1, 4.03, 5.1):
            p.tubo(G_, [(x, -D, z), (x, D, z)], .02, 5, color=c)
    for a, b in ((-L, 0), (0, L)):
        for f in S:
            p.tubo(G_, [(a, f*D, .3), (b, f*D, 1.9)], .014, 4, color='#8d9598', fino=True)
            p.tubo(G_, [(b, f*D, 2.2), (a, f*D, 3.95)], .014, 4, color='#8d9598', fino=True)
        for z in (2.6, 3.05, 4.65, 5.15):
            p.tubo(G_, [(a, -D, z), (b, -D, z)], .018, 5, color=c)
    for z in (2.03, 4.08):
        for i in range(5):
            p.caja(TA, (0, -.5+i*.25, z), (5.5-.1*(i % 2), .235, .045), color=(PINO, PINO_B, '#b88f60')[i % 3])
    for s in S:
        p.tubo(G_, [(L-.5+s*.17, -D-.24, .05), (L-.5+s*.17, -D+.02, 4.9)], .018, 5, color='#8d9598')
    for i in range(15):
        p.tubo(G_, [(L-.67, -D-.24+.26*(i+1)/16.3, .3*(i+1)), (L-.33, -D-.24+.26*(i+1)/16.3, .3*(i+1))], .013, 4, color='#8d9598', fino=True)
    for i, (x, f, z) in enumerate(((-2.2, -.4, 4.1), (-2.08, -.36, 4.1), (-1.9, -.44, 4.1), (.6, -.4, 2.05), (.74, -.34, 2.05), (.9, -.42, 2.05), (1.7, -.4, 4.1))):
        tarro(p, x, f, z, TARROS[i*5 % 12])
    for x, z, k in ((-.5, 4.1, '#1f8f8a'), (-1.6, 2.05, '#f0447a')):
        p.torno(L_, (x, -.36, z), [(.12, 0), (.15, .26), (.14, .26), (.13, .2), (.001, .2)], 14, color='#f4f0e4')
        p.torno(L_, (x, -.36, z+.2), [(.13, 0), (.001, .004)], 14, color=k, tapas=False, fino=True)
    for i in range(3):
        p.caja(TA, (-.9+i*.9, .2, 2.052), (.5, .3, .002), color=TARROS[i*3], bisel=0, giro=i*23, fino=True)


def mesa(p):
    """Carrete de cable por mesa y canecas de pintura por butacas."""
    for z in (.06, .71):
        p.torno(TA, (0, 0, z), [(.68, -.035), (.68, .035)], 28, color=PINO)
        for i in range(5):
            p.caja(TA, (-.48+i*.24, 0, z+.037), (.225, 2*(.68**2-(-.48+i*.24)**2)**.5-.06, .008), color=(PINO, '#b88f60', PINO_B)[i % 3], bisel=0, fino=True)
    for i in range(14):
        g = 2*pi*i/14
        p.caja(TA, (.27*sin(g), .27*cos(g), .385), (.115, .03, .6), giro=-360*i/14, color=(PINO_B, '#b88f60')[i % 2])
    for i in range(6):
        g = 2*pi*i/6
        p.torno(G_, (.42*sin(g), .42*cos(g), .75), [(.03, 0), (.03, .014), (.001, .016)], 6, color='#6b5a4e', fino=True)
    for i, c in enumerate(('#e8304f', '#ffb52e', '#1f8f8a', '#3f6ff0')):
        g = pi/4+i*pi/2
        x, f = .98*sin(g), .98*cos(g)
        p.torno(L_, (x, f, 0), [(.165, 0), (.17, .02), (.17, .36), (.18, .38), (.18, .4), (.16, .4)], 18, color='#f0ece0')
        p.torno(L_, (x, f, .1), [(.172, 0), (.172, .2)], 18, color=c, tapas=False, fino=True)
        p.torno('tela', (x, f, .4), [(.17, 0), (.185, .025), (.17, .055), (.001, .065)], 18, color=c)
        for k in range(3):
            p.caja(L_, (x+.17*sin(g+k*.5), f+.17*cos(g+k*.5), .33-.05*k), (.014, .014, .09+.04*k), color=c, bisel=0, fino=True)
    p.torno(L_, (.1, .2, .755), [(.035, 0), (.045, .1), (.04, .1), (.032, .01)], 10, color='#f6f0e0', fino=True)
    tarro(p, -.2, -.12, .755, '#f0447a')


def banca(p):
    """Banca de estibas con espaldar."""
    for z in (.08, .3):
        for f in (-.24, 0, .24):
            p.caja(TA, (0, f, z), (1.9, .1, .1), color=PINO_B)
        for i in range(7):
            p.caja(TA, (-.86+i*.287, 0, z+.072), (.2, .6, .024), color=(PINO, '#b88f60', PINO_B)[i % 3])
        for x in (-.86, 0, .86):
            p.caja(TA, (x, 0, z-.06), (.1, .58, .024), color=PINO, fino=True)
    for i in range(4):
        p.caja('tela', (-.71+i*.473, .04, .435), (.46, .5, .09), color=('#1f8f8a', '#f0447a', '#ffb52e', '#3f6ff0')[i], bisel=.03, segmentos=2)
    for i in range(3):
        p.caja(TA, (0, -.29-.02*i, .6+i*.14), (1.9, .03, .11), color=('#e8304f', '#ffe14a', '#2fb8d0')[i], cabeceo=-9)
    for x in (-.8, .8):
        p.caja(TA, (x, -.33, .62), (.09, .05, .62), color=PINO_B, cabeceo=-9)


def latas(p):
    az = Random('latas')
    for x in S:
        p.caja(L_, (x*.22, 0, .13), (.02, .34, .26), color='#2f5f9f')
    for f in S:
        for z in (.05, .14, .23):
            p.caja(L_, (0, f*.165, z), (.44, .016, .06), color='#2f5f9f')
    p.caja(L_, (0, 0, .015), (.44, .33, .02), color='#244a7c')
    for i in range(5):
        for j in range(4):
            if az.random() < .86:
                tarro(p, -.17+i*.085, -.12+j*.08, .03, az.choice(TARROS), 8)
    for i, (x, f, g) in enumerate(((.38, .1, None), (.47, .05, None), (.42, -.12, None), (-.36, .22, 40), (-.44, -.06, None), (.1, .34, 115), (-.1, .31, None))):
        tarro(p, x, f, 0, TARROS[(i*5+1) % 12], 10, g)


def baldes(p):
    for x, f, r, c in ((-.3, 0, .16, '#f0447a'), (.05, .12, .16, '#ffb52e'), (.36, -.06, .14, '#2fb8d0')):
        p.torno(L_, (x, f, 0), [(r*.86, 0), (r, .32), (r*1.05, .32), (r*1.05, .35), (r*.95, .35), (r*.92, .27), (.001, .27)], 18, color='#f0ece0')
        p.torno(L_, (x, f, .272), [(r*.92, 0), (.001, .003)], 18, color=c, tapas=False)
        p.tubo(G_, [(x-r*1.03, f, .3), (x-r*.9, f+r*.7, .22), (x, f+r*1.15, .17), (x+r*.9, f+r*.7, .22), (x+r*1.03, f, .3)], .005, 4, color='#7d8488', fino=True)
        for k in range(4):
            p.caja(L_, (x+r*.98*sin(k*.5-.3), f+r*.98*cos(k*.5-.3), .27-.03*k), (.016, .012, .1+.05*(k % 2)), color=c, bisel=0, fino=True)
    p.caja(L_, (-.05, .46, .03), (.36, .26, .05), color='#33353a')
    p.caja(L_, (-.05, .46, .056), (.32, .22, .006), color='#f0447a', fino=True)
    p.torno('tela', (-.05, .46, .1), [(.035, -.11), (.04, -.1), (.04, .1), (.035, .11)], 12, ladeo=90, color='#f58fb0')
    p.tubo(G_, [(.06, .46, .1), (.14, .46, .1), (.14, .56, .12), (.04, .6, .13), (.04, .74, .16)], .007, 5, color='#c9ced0', fino=True)
    p.tubo(L_, [(.04, .72, .155), (.04, .9, .2)], .016, 7, color='#e8304f', fino=True)


def parlante(p):
    for z, h in ((0, .62), (.64, .62)):
        p.caja(L_, (0, 0, z+h/2), (.7, .56, h), color='#222328', bisel=.015)
        for x, r in ((0, .25),) if z == 0 else ((-.17, .13), (.17, .13)):
            q = z+.31 if z == 0 else z+.22
            p.torno(L_, (x, .285, q), [(r+.03, -.01), (r+.03, .012), (r, .016), (r*.86, -.01), (r*.3, -.05), (r*.28, -.03), (.001, -.01)], 22, cabeceo=-90, color='#3a3b42', tapas=False)
            p.tubo(G_, disco(r+.03, 24, x, .297, q), .007, 5, color='#c9ced0', fino=True)
    p.caja(L_, (0, .285, 1.14), (.44, .02, .12), color='#3a3b42')
    p.caja(O_, (.26, .285, 1.14), (.02, .012, .02), color='#ff5a3c', bisel=0)
    for s in S:
        p.caja(L_, (s*.352, 0, .86), (.01, .2, .07), color='#0f1014', fino=True)
    for i, (x, z, c) in enumerate(((-.22, .5, '#f0447a'), (.23, .08, '#ffe14a'), (.24, .5, '#2fb8d0'), (-.24, .1, '#7bd06a'))):
        p.torno(L_, (x, .283, z), [(.045, 0), (.045, .003), (.001, .004)], 12, cabeceo=-90, color=c, fino=True)


# ------------------------------------------------------------------ el taller
def estante(p):
    az = Random('estante')
    for x in S:
        for f in S:
            p.caja(G_, (x*1.22, f*.22, 1.1), (.05, .05, 2.2), color='#3f4a50')
    for k in range(5):
        z = .12+k*.5
        p.caja(G_, (0, 0, z), (2.46, .5, .03), color='#56626a')
        if k == 4:
            continue
        if p.sencilla:
            for i in range(6):
                p.caja(L_, (-1.02+i*.41, .04, z+.1), (.38, .34, .17), color=TARROS[(i*5+k*3) % 12], bisel=0)
            continue
        for i in range(25):
            c = TARROS[(i//3*5+k*3) % 12]
            for j in range(2):
                if az.random() < .9:
                    tarro(p, -1.12+i*.092, .13-j*.11, z+.015, c, 7)
    for x, c in ((-.8, '#c8a070'), (-.1, '#b88f60'), (.7, '#c8a070')):
        p.caja(L_, (x, 0, 2.3), (.56, .42, .3), color=c, giro=az.uniform(-6, 6), fino=True)


def mesa_taller(p):
    az = Random('mesa taller')
    for x in (-1.1, 1.1):
        for s in S:
            for f in S:
                p.caja(TA, (x+s*.09, f*.42, .4), (.05, .07, .84), color=PINO_B, ladeo=s*7, cabeceo=-f*6)
        p.caja(TA, (x, 0, .8), (.1, 1.05, .09), color=PINO_B)
    for i in range(6):
        p.caja(TA, (0, -.5+i*.2, .87), (3., .193, .04), color=(PINO, '#b88f60', PINO_B)[i % 3])
    for i in range(12):
        p.caja(L_, (az.uniform(-1.3, 1.3), az.uniform(-.45, .45), .8915), (az.uniform(.1, .4), az.uniform(.02, .1), .002), color=TARROS[i], bisel=0, giro=az.uniform(0, 180), fino=True)
    for x, f, g in ((-.9, .1, 8), (-.2, -.12, -6), (.6, .18, 14)):
        p.caja(L_, (x, f, .896), (.6, .42, .005), color='#f6f2e6', giro=g, bisel=0)
        for i in range(7):
            p.tubo(L_, [(x+.2*cos(a*1.4+i)*(1-.1*i), f+.13*sin(a+i*.7)*(1-.1*i), .9) for a in [k*.5 for k in range(9)]], .004, 3, color=TARROS[(i*3+int(g)) % 12], fino=True)
    for i in range(9):
        tarro(p, 1.2-.09*(i % 3), .3-.1*(i//3), .89, TARROS[i])
    tarro(p, -.4, .4, .89, TARROS[10], caido=70)
    p.torno(L_, (-1.3, -.34, .89), [(.045, 0), (.05, .12), (.045, .12), (.04, .01)], 10, color='#2fb8d0', fino=True)
    for i in range(6):
        p.tubo(TA, [(-1.3+.02*cos(i), -.34+.02*sin(i), .92), (-1.3+.06*cos(i), -.34+.06*sin(i), 1.1)], .005, 4, color='#d8a050', fino=True)
    p.torno(L_, (1.3, -.38, .89), [(.1, 0), (.1, .02), (.02, .03)], 12, color='#e8304f')
    p.tubo(L_, [(1.3, -.38, .9), (1.42, -.38, 1.25), (1.08, -.3, 1.48)], .012, 5, color='#e8304f')
    p.torno(L_, (1.03, -.28, 1.4), [(.11, -.02), (.06, .07), (.03, .1)], 12, color='#e8304f', tapas=False)
    p.torno(O_, (1.03, -.28, 1.4), [(.001, -.02), (.045, .01), (.001, .05)], 8, color='#ffe2a8')


def caballete(p):
    """El lienzo va en blanco, de 0,9 por 1,15, recostado diez grados: el cuadro lo pone el mundo."""
    for s in S:
        p.caja(TA, (s*.3, .06, .95), (.045, .035, 1.95), color=PINO_B, ladeo=-s*7, cabeceo=10)
    p.caja(TA, (0, -.45, .85), (.045, .035, 1.85), color=PINO_B, cabeceo=-17)
    p.caja(TA, (0, .2, .66), (.95, .14, .035), color=PINO)
    with en(p, 0, .17, .7):
        p.caja('tela', (0, -.1, .566), (.9, .035, 1.15), color='#f6f2e6', cabeceo=10)
    for i in range(4):
        p.tubo(TA, [(-.3+i*.05, .24, .69), (-.14+i*.05, .25, .69)], .005, 4, color=TARROS[i], fino=True)


def sofa(p):
    c, d = '#b8452f', '#9c3826'
    p.caja('tela', (0, 0, .22), (2., .86, .24), color=d, bisel=.04)
    for x in (-.47, .47):
        p.caja('tela', (x, .05, .4), (.92, .72, .17), color=c, bisel=.06, segmentos=3)
        p.caja('tela', (x, -.33, .68), (.92, .2, .5), color=c, bisel=.07, segmentos=3, cabeceo=12)
    for s in S:
        p.caja('tela', (s*1., 0, .42), (.2, .88, .44), color=d, bisel=.07, segmentos=3)
        for f in S:
            p.caja(TA, (s*.86, f*.34, .05), (.07, .07, .1), color=PINO_B)
    p.caja('tela', (-.62, -.1, .62), (.4, .14, .38), color='#ffb52e', bisel=.05, segmentos=3, cabeceo=20, ladeo=8)
    p.caja('tela', (.66, -.1, .61), (.38, .14, .36), color='#1f8f8a', bisel=.05, segmentos=3, cabeceo=20, ladeo=-10)


def bicis(p):
    for x in S:
        p.tubo(G_, [(x*.75, .3, 0), (x*.75, .3, .7), (x*.75, -.3, .7), (x*.75, -.3, 0)], .024, 6, color='#6d7478')
    p.tubo(G_, [(-.75, 0, .7), (.75, 0, .7)], .02, 6, color='#6d7478')
    for f, c, x0 in ((-.18, '#2fb8d0', .04), (.18, '#f0447a', -.06)):
        R = .33
        for x in (-.52, .52):
            p.tubo(L_, disco(R, 28, x0+x, f, R), .019, 6, color='#202226')
            p.tubo(G_, disco(R-.03, 28, x0+x, f, R), .007, 4, color='#c9ced0', fino=True)
            for i in range(12):
                g = 2*pi*i/12
                p.tubo(G_, [(x0+x, f+.02, R), (x0+x+(R-.03)*sin(g), f, R+(R-.03)*cos(g))], .0022, 3, color='#c9ced0', fino=True)
            p.torno(G_, (x0+x, f, R), [(.025, -.05), (.025, .05)], 8, cabeceo=90, color='#8d9598', fino=True)
        P = lambda x, z: (x0+x, f, z)
        for a, b in (((-.52, R), (-.1, .3)), ((-.1, .3), (-.22, .78)), ((-.52, R), (-.2, .7)), ((-.2, .7), (.33, .74)), ((-.1, .3), (.35, .64)), ((.32, .8), (.36, .62)), ((.36, .62), (.52, R))):
            p.tubo(L_, [P(*a), P(*b)], .016, 6, color=c)
        p.caja(L_, P(-.24, .81), (.24, .11, .045), color=NEGRO, bisel=.015)
        p.tubo(G_, [(x0+.3, f-.24, .92), (x0+.34, f-.12, .9), (x0+.31, f, .88), (x0+.34, f+.12, .9), (x0+.3, f+.24, .92)], .012, 6, color='#33353a')
        p.tubo(G_, [P(.32, .78), P(.31, .88)], .013, 5, color='#33353a', fino=True)
        p.tubo(G_, disco(.09, 14, x0-.1, f+.03, .3), .008, 4, color='#8d9598', fino=True)


# ------------------------------------------------------------------ menudencias
def caneca(p):
    """Tambor de aceite pintado, ahora matera."""
    p.torno(L_, (0, 0, 0), [(.28, 0), (.29, .02), (.29, .27), (.305, .29), (.29, .31), (.29, .56), (.305, .58), (.29, .6), (.29, .85), (.3, .87), (.27, .87), (.27, .8), (.001, .8)], 22, color='#1f8f8a')
    p.torno('tierra', (0, 0, .8), [(.27, 0), (.001, .03)], 16, color='#4a3628', tapas=False)
    for i in range(7):
        g = 2*pi*i/7
        p.placa(L_, (.292*sin(g), .292*cos(g), .44), [(-.07, -.09), (.07, -.09), (0, .1)], .004, giro=-360*i/7, color=('#ffe14a', '#f0447a')[i % 2], bisel=0, fino=True)
    p.mata((0, 0, 1.1), (.34, .34, .34), 130, .2, ('#2f7a4a', '#4f9a55', '#3a8a5a'), flor='#f0447a', flores=14, semilla=5)


def cono(p):
    p.caja(L_, (0, 0, .02), (.36, .36, .04), color='#22242a')
    p.torno(L_, (0, 0, .04), [(.14, 0), (.03, .62), (.001, .625)], 16, color='#f06a2a')
    for z, r0, r1 in ((.24, .107, .087), (.42, .073, .054)):
        p.torno(L_, (0, 0, z), [(r0, 0), (r1, .11)], 16, color='#f4f2ea', tapas=False)


def estibas(p):
    for k in range(5):
        with en(p, .03*(k % 2), .02*(k % 3), k*.15, giro=(k*37 % 7)-3):
            for f in (-.45, 0, .45):
                p.caja(TA, (0, f, .06), (1.2, .1, .09), color=PINO_B)
            for i in range(7):
                p.caja(TA, (-.53+i*.177, 0, .117), (.11, 1., .022), color=(PINO, '#b88f60', PINO_B)[(i+k) % 3])


PARTS = dict(persiana=persiana, ventana=ventana, puerta=puerta, lampara=lampara, ducto=ducto, aire=aire, bajante=bajante, silo=silo, tanque=tanque, extractor=extractor, chimenea=chimenea, poste=poste, portal=portal,
             contenedor=lambda p: cajon(p, '#1f8f8a', '#14605f', True), contenedor_b=lambda p: cajon(p, '#d8452f', '#8f2b1f', False), elevador=elevador, andamio=andamio, mesa=mesa, banca=banca, latas=latas, baldes=baldes, parlante=parlante,
             estante=estante, mesa_taller=mesa_taller, caballete=caballete, sofa=sofa, bicis=bicis, caneca=caneca, cono=cono, estibas=estibas)
SIN_PISO = ('ventana', 'lampara', 'aire', 'portal')
LIMITES = {n: (26000, 3600) for n in PARTS} | dict(estante=(40000, 1600), portal=(40000, 9000))
ALCANCE = {n: .6 for n in PARTS} | dict(silo=1.2, contenedor=.9, contenedor_b=.9, andamio=.7, elevador=.7, estante=.4, caballete=.4, poste=.7, latas=.3, baldes=.3, lampara=.4)
