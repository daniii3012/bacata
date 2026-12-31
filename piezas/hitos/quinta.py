"""Quinta de Bolívar: portada de piedra, casa baja de corredores, alas, comedor, baño y todo lo que la amuebla.

`x` corre hacia la derecha de quien llega, `f` hacia la calle y `z` se cuenta desde el piso de la casa. Las medidas son las de `src/mundo/quinta-bolivar.ts`.
"""
from math import cos, hypot, pi, sin

import bpy

from albanil import BARROS, caballete, cornisa, faldon, lienzo, marco, tapia
from sitio import *
from tallas import P as PT, bola, cabeza, melena, mano, talla, tramo, tunica

NAME, PREFIX, PITCH = 'quinta', 'qui_', (60, 60)
LIMITES = dict(portada=(26000, 4200), casa=(92000, 9500), alas=(52000, 6500), comedor=(34000, 5000), bano=(16000, 3000), monumento=(16000, 1800), fuente=(14000, 1800))
SIN_PISO = ('casa', 'alas', 'comedor', 'barda', 'arana', 'cuadro')
ALCANCE = dict(casa=1.1, alas=1.1, comedor=1.1, portada=.9, bano=.9)
PESO = 16_000_000
CREMA, BLANCO, ROSA, ROJO, OSCURO = '#f3e4bd', '#f7f1e3', '#e6ac93', '#7e2b20', '#4e1a14'
SILLAR, SILLAR2, MUSGO = '#dfcfa8', '#d3c093', '#b7a888'
CAOBA, CAOBA2, ORO = '#6a2f1b', '#4b2013', '#c79a45'
Y, X = 'estuco', 'piedra'


def zocalo(p, x0, x1, huecos, alto=.72, c=ROJO, f=0.):
    """Franja pintada al pie del muro, cortada en cada puerta."""
    borde = x0
    for x, w in sorted(huecos)+[(x1, 0)]:
        if x-w/2 > borde+.02:
            box(p, Y, (borde+x-w/2)/2, f+.012, alto/2, x-w/2-borde, .03, alto, c, .006)
        borde = max(borde, x+w/2)


def celosia(p, x, f, z, w, h, n, c=ROJO):
    """Montante de listones cruzados en aspa."""
    frame(p, M, x, f, z, w, h, .06, .07, c)
    if p.sencilla:
        return
    a = (w-.12)/n
    for i in range(n):
        u = x-w/2+.06+a*i
        for q, s in ((0, 1), (1, -1)):
            strip(p, M, u+q*a, z+.05, u+q*a+s*a, z+h-.05, f, .032, .03, c)
    for i in range(1, n):
        box(p, M, x-w/2+.06+a*i, f, z+h/2, .035, .05, h-.08, c, .004)


def hoja(p, x, f, w, h, abre, c=ROJO, vidrio=False, lado=1):
    """Hoja de puerta con la bisagra en `x`. `abre` en grados hacia adentro."""
    marco0 = p.marco.copy()
    from mathutils import Euler, Matrix
    from math import radians
    p.marco = marco0 @ Matrix.Translation((x, -f, 0)) @ Euler((0, 0, radians(lado*abre))).to_matrix().to_4x4()
    m = lado*w/2
    if vidrio:
        frame(p, M, m, 0, .02, w, h-.03, .09, .05, c)
        panel(p, M, m, -.02, .45, w-.16, .62, .045, c)
        p.lamina(V, (m, -.004, .8+(h-.9)/2), w-.16, h-.98)
        if not p.sencilla:
            for i in range(1, 4):
                box(p, M, m, 0, .8+(h-.9)*i/4, w-.16, .035, .03, c, 0)
            box(p, M, m, 0, .8+(h-.9)/2, .03, .036, h-.98, c, 0)
    else:
        box(p, M, m, 0, h/2, w-.01, .055, h-.02, c, .006)
        if not p.sencilla:
            for s in S:
                for y, k in ((h*.17, h*.24), (h*.5, h*.32), (h*.83, h*.24)):
                    if s > 0:
                        panel(p, M, m, .026, y, w*.74, k, .03, c)
                    else:
                        box(p, M, m, -.036, y, w*.7, .018, k*.9, OSCURO, .006)
            handle(p, x*0+lado*w*.86, .04, h*.42, 1.1, '#a98544')
    p.marco = marco0


def puerta(p, x, w, h, f=0., g=.5, abre=0, vidrio=False, c=ROJO, dintel=True):
    """Marco de madera a las dos caras y dos hojas."""
    for q in (f+.02, f-g-.02):
        for s in S:
            box(p, M, x+s*(w/2+.05), q, h/2, .13, .09, h+.02, c, .01)
        box(p, M, x, q, h+.06, w+.34, .1, .14, c, .012)
    if not p.sencilla or abre == 0:
        for s in S:
            hoja(p, x+s*w/2, f-g+.1 if abre else f-.2, w/2, h, abre, c, vidrio, -s)


def reja_baja(p, x, w, f, c=ROJO, alto=.92):
    """Baranda corta en el vano de una puerta ventana."""
    box(p, M, x, f, alto, w, .07, .06, c, .01)
    box(p, M, x, f, .1, w, .05, .05, c, .006)
    n = 4 if p.sencilla else round(w/.13)
    for i in range(n):
        box(p, M, x-w/2+w*(i+.5)/n, f, alto/2+.04, .035, .035, alto-.1, c, 0)


def ventana_reja(p, x, z, w, h, f=0., hondo=.3, c=ROJO, cabeza_=True, grueso=.5):
    """Ventana con vidrio adentro, postigos y reja de palo afuera."""
    p.lamina(V, (x, f-hondo, z+h/2), w, h)
    frame(p, M, x, f-hondo+.03, z, w, h, .06, .05, c)
    frame(p, M, x, f+.02, z-.05, w+.22, h+.1, .1, .09, c, .01)
    box(p, M, x, f-hondo+.03, z+h/2, .045, .05, h, c, 0)
    # Por dentro: bastidor de cuadros, alféizar y los postigos abiertos contra el muro.
    if not p.sencilla:
        frame(p, M, x, f-hondo-.03, z, w, h, .07, .05, CAOBA2)
        box(p, M, x, f-hondo-.03, z+h/2, .06, .05, h, CAOBA2, 0)
        for i in (1, 2):
            box(p, M, x, f-hondo-.03, z+h*i/3, w, .045, .035, CAOBA2, 0)
        box(p, M, x, f-(hondo+grueso)/2-.03, z-.02, w+.1, grueso-hondo+.1, .05, CAOBA2, .01)
        box(p, M, x, f-grueso-.03, z+h+.06, w+.24, .06, .12, CAOBA2, .012)
        for s in S:
            u = x+s*(w*.75+.04)
            box(p, M, u, f-grueso-.03, z+h/2, w/2, .04, h, CAOBA2, .01)
            for i in (0, 1):
                box(p, M, u, f-grueso-.055, z+h*(.27+.46*i), w/2-.16, .02, h*.36, CAOBA, .008)
    n = 4 if p.sencilla else round(w/.13)
    for i in range(n):
        if p.sencilla:
            box(p, M, x-w/2+w*(i+.5)/n, f+.03, z+h/2, .035, .035, h, c, 0)
        else:
            p.torno(M, (x-w/2+w*(i+.5)/n, f+.03, z), [(.018, 0), (.018, h*.12), (.027, h*.2), (.015, h*.3), (.015, h*.7), (.027, h*.8), (.018, h*.88), (.018, h)], 6, color=c)
    box(p, M, x, f+.03, z+h*.5, w, .045, .045, c, .006)
    if cabeza_:
        box(p, M, x, f+.06, z+h+.1, w+.36, .2, .08, c, .012)
        box(p, X, x, f+.05, z-.1, w+.3, .22, .1, SILLAR2, .014)


# --------------------------------------------------------------------- casa
CX, CF0, CF1, MX, MF, PF, ALTO_ = 15.6, 1.46, -7.4, 13.2, -1.3, -7.4, 3.75
VANOS = [(-11.3, 1.2), (-7.5, 1.2), (-3.9, 1.3), (3.9, 1.3), (7.5, 1.2), (11.3, 1.2)]
POSTES = [-15.35+i*(15.35-2.2)/4 for i in range(5)]
POSTES += [-v for v in reversed(POSTES)]


def pie_derecho(p, x, f, z=2.45, g=.17):
    """Poste de corredor: basa de piedra, fuste ochavado y zapata labrada."""
    box(p, X, x, f, .07, g+.12, g+.12, .14, MUSGO, .02)
    box(p, M, x, f, .32, g+.02, g+.02, .38, ROJO, .012)
    if p.sencilla:
        box(p, M, x, f, z/2+.2, g, g, z-.4, ROJO, 0)
        return
    r = g*.56
    p.torno(M, (x, f, .5), [(r*1.12, 0), (r*1.12, .05), (r*.98, .09), (r*.94, z-1.02), (r*1.1, z-.98), (r*1.1, z-.93), (r, z-.9)], 8, color=ROJO, suave=20)
    box(p, M, x, f, z-.27, g+.02, g+.02, .24, ROJO, .01)


def zapata(p, x, f, z, giro=0):
    """Ménsula doble que recibe la viga."""
    if p.sencilla:
        return
    a = [(-.52, .16), (-.5, .09), (-.4, .07), (-.33, .02), (-.2, 0), (.2, 0), (.33, .02), (.4, .07), (.5, .09), (.52, .16)]
    p.placa(M, (x-.07*sin(giro*pi/180), f-.07*cos(giro*pi/180), z-.16), a, .14, giro=giro, color=ROJO)


def baranda(p, a, b, c=ROJO, alto=.95):
    """Tramo de baranda entre dos postes, con balaustres torneados."""
    largo = hypot(b[0]-a[0], b[1]-a[1])
    q = lambda t, z: (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, z)
    recto = abs(b[0]-a[0]) > abs(b[1]-a[1])
    for z, w, h in ((alto, .11, .07), (.16, .08, .07)):
        x, f, _ = q(.5, z)
        box(p, M, x, f, z, largo if recto else w, w if recto else largo, h, c, .012)
    n = round(largo/(.6 if p.sencilla else .155))
    for i in range(n):
        x, f, _ = q((i+.5)/n, 0)
        if p.sencilla:
            box(p, M, x, f, alto/2+.08, .05, .05, alto-.2, c, 0)
        else:
            p.torno(M, (x, f, .19), [(.018, 0), (.018, .08), (.03, .16), (.034, .24), (.02, .36), (.016, .5), (.026, .62), (.018, .7)], 6, color=c)


def casa(p):
    # Sardinel de piedra del corredor.
    z0 = -1.55
    for a, b in ((-CX, -2.72), (2.72, CX)):
        tapia(p, 'laja', a, b, z0, 0, .4, c=MUSGO, f=CF0)
        box(p, X, (a+b)/2, CF0-.13, -.045, b-a+.06, .42, .11, SILLAR2, .018)
    for s in S:
        box(p, X, s*(CX-.2), (CF0+CF1)/2, z0/2, .4, CF0-CF1, -z0, MUSGO, 0)
        box(p, X, s*(CX-.13), (CF0+CF1)/2, -.045, .42, CF0-CF1+.06, .11, SILLAR2, .018)
        box(p, X, s*(CX+MX)/2, CF1+.2, z0/2, CX-MX+.02, .4, -z0, MUSGO, 0)
    # Corredor: postes, vigas y barandas; el paso del medio queda libre.
    lados = [1.2, -1.75, -4.5, -7.15]
    for x in POSTES:
        pie_derecho(p, x, 1.2)
        zapata(p, x, 1.2, 2.45)
    for s in S:
        for f in lados[1:]:
            pie_derecho(p, s*15.35, f)
            zapata(p, s*15.35, f, 2.45, 90)
        box(p, M, s*15.35, -3.0, 2.56, .17, 8.6, .22, ROJO, .014)
        for a, b in zip(lados, lados[1:]):
            baranda(p, (s*15.35, a-.09), (s*15.35, b+.09))
        baranda(p, (s*15.26, -7.15), (s*13.24, -7.15))
    box(p, M, 0, 1.2, 2.56, 30.9, .17, .22, ROJO, .014)
    for i, (a, b) in enumerate(zip(POSTES, POSTES[1:])):
        if i != 4:
            baranda(p, (a+.09, 1.2), (b-.09, 1.2))
    # Muros de la crujía. Adentro van encalados y afuera crema.
    pue = [(0, 0, 2.3, 2.95)]+[(x, 0, w, 2.6) for x, w in VANOS]
    p.mover(0, MF, 0)
    tapia(p, Y, -MX, MX, z0, 4.02, .5, pue, CREMA)
    zocalo(p, -MX, MX, [(x, w+.3) for x, _, w, _ in pue])
    for x, _, w, h in pue[1:]:
        puerta(p, x, w, h, abre=82 if abs(x) == 3.9 else 0, vidrio=True)
        if abs(x) != 3.9:
            reja_baja(p, x, w, -.1)
        cornisa(p, x-w/2-.2, x+w/2+.2, h+.14, .12, .12, ROJO, M)
    puerta(p, 0, 2.3, 2.3, abre=86)
    celosia(p, 0, -.2, 2.36, 2.3, .58, 5)
    box(p, M, 0, -.02, 3.02, 2.9, .16, .16, ROJO, .014)
    if not p.sencilla:
        for s in S:
            p.tubo(I, [(s*1.62, .02, 2.05), (s*1.62, .3, 2.12), (s*1.62, .3, 1.98)], .013, 6, color=SOOT)
            frame(p, I, s*1.62, .3, 1.55, .2, .4, .02, .2, SOOT, 0)
            p.torno('luz', (s*1.62, .3, 1.62), [(.03, 0), (.05, .1), (.02, .24)], 8, color='#ffd79a')
    p.mover(0, PF, 0, giro=180)
    atras = [(0, 0, 2.3, 2.95), (-10.7, 0, 1.35, 2.5), (10.7, 0, 1.2, 2.5), (-5, .95, 1.25, 1.5), (5, .95, 1.25, 1.5)]
    tapia(p, Y, -MX, MX, z0, ALTO_, .5, atras, CREMA)
    zocalo(p, -8.2, 8.2, [(0, 2.6)])
    for x, _, w, h in atras[:3]:
        puerta(p, x, w, h if x else 2.3, abre=84 if x else 88)
    celosia(p, 0, -.2, 2.36, 2.3, .58, 5)
    for x, z, w, h in atras[3:]:
        ventana_reja(p, x, z, w, h)
    for s in S:
        g = 90 if s > 0 else 270
        p.mover(s*MX, MF if s > 0 else PF, 0, giro=g)
        v = [(1.9, .95, 1.2, 1.45), (4.3, .95, 1.2, 1.45)]
        tapia(p, Y, .5, 5.6, z0, 3.86, .5, v, CREMA)
        zocalo(p, 0, 6.1, [])
        for x, z, w, h in v:
            ventana_reja(p, x, z, w, h)
    # Tabiques: zaguán, salón, despacho, alcoba y cuarto.
    for x, g in ((-2.05, .3), (2.05, .3), (-9.5, .3), (9.5, .3)):
        p.mover(x-.15, -6.9, 0, giro=270)
        w = 1.25 if abs(x) < 3 else 1.05
        tapia(p, Y, 0, 5.1, 0, ALTO_, g, [(2.55, 0, w, 2.4)], BLANCO)
        puerta(p, 2.55, w, 2.4, g=g, abre=85)
    p.mover()
    # Cielo raso de tabla con vigas a la vista, y guardaescoba.
    for a, b, m in ((-13.2, -9.65, 3), (-9.35, -2.2, 6), (-1.9, 1.9, 3), (2.2, 9.35, 6), (9.65, 13.2, 3)):
        box(p, Y, (a+b)/2, -4.35, 3.68, b-a, 5.1, .06, BLANCO, 0)
        if not p.sencilla:
            for i in range(m):
                box(p, M, a+(b-a)*(i+.5)/m, -4.35, 3.57, .15, 5.1, .17, '#5a2c1c', .012)
            for f in (-1.83, -6.87):
                box(p, M, (a+b)/2, f, 3.6, b-a, .07, .14, '#5a2c1c', .008)
    # Tejado: faldón largo hacia la calle, dos lados y la caída corta al patio.
    A, B, R = 16.1, 1.96, 9.84
    zc, za = 5.45, 2.6
    faldon(p, (-A, B, za), (A, B, za), (R, -4.3, zc), (-R, -4.3, zc))
    faldon(p, (13.85, -7.95, 3.56), (-13.85, -7.95, 3.56), (-R, -4.3, zc), (R, -4.3, zc), semilla=3)
    for s, q in ((1, 5), (-1, 8)):
        a, b, c, d = (s*A, B, za), (s*A, -7.95, za), (s*13.85, -7.95, 3.56), (s*R, -4.3, zc)
        faldon_lado(p, a, b, c, d, q)
        caballete(p, (s*A, B, za+.08), (s*R, -4.3, zc+.04))
        caballete(p, (s*13.85, -7.95, 3.62), (s*R, -4.3, zc+.04))
        # El corredor de lado termina en un hastial de tabla.
        p.malla(M, [(s*A, -7.9, za-.1), (s*13.2, -7.9, za-.1), (s*13.2, -7.9, 3.75), (s*13.85, -7.9, 3.5)], [(0, 1, 2, 3)], color=ROJO)
    caballete(p, (-R, -4.3, zc+.05), (R, -4.3, zc+.05))
    # Canes del alero.
    if not p.sencilla:
        for i in range(47):
            x = -15.2+30.4*i/46
            largo = min(3.2, 15.9-abs(x))
            if largo > .3:
                rail_caja(p, (x, 1.86, 2.47), (x, 1.86-largo, 2.47+.455*largo), .09, .11)
        for s in S:
            for i in range(15):
                f = 1.5-9.2*i/14
                largo = min(2.8, 1.76-f)
                if largo > .3:
                    rail_caja(p, (s*16.0, f, 2.47), (s*(16.0-largo), f, 2.47+.455*largo), .09, .11)
    # Chimenea blanca.
    box(p, Y, 10.6, -5.7, 5.35, .8, .62, 1.7, BLANCO, .02)
    box(p, Y, 10.6, -5.7, 6.24, .98, .8, .12, BLANCO, .02)
    for s in S:
        faldon(p, (10.6-s*.5, -5.7+s*.5, 6.42), (10.6+s*.5, -5.7+s*.5, 6.42), (10.6+s*.5, -5.7, 6.68), (10.6-s*.5, -5.7, 6.68), .25, .06, .05)
        box(p, Y, 10.6+s*.32, -5.7, 6.36, .12, .5, .16, BLANCO, 0)


def rail_caja(p, a, b, w, h, c='#6a2a1c', m=M):
    """Pieza de madera de sección recta entre dos puntos de un mismo plano vertical."""
    from math import degrees, atan2
    largo = hypot(hypot(b[0]-a[0], b[1]-a[1]), b[2]-a[2])
    m_ = tuple((i+j)/2 for i, j in zip(a, b))
    sube = degrees(atan2(b[2]-a[2], hypot(b[0]-a[0], b[1]-a[1])))
    if abs(b[1]-a[1]) > abs(b[0]-a[0]):
        p.caja(m, (m_[0], m_[1], m_[2]), (w, largo, h), cabeceo=sube if b[1] < a[1] else -sube, color=c, bisel=0, veta='y')
    else:
        p.caja(m, (m_[0], m_[1], m_[2]), (largo, w, h), ladeo=-sube if b[0] > a[0] else sube, color=c, bisel=0, veta='x')


def faldon_lado(p, a, b, c, d, semilla):
    """Faldón de lado: alero de `a` a `b`; arriba es una punta y atrás baja por la limahoya."""
    faldon(p, a, b, c, d, semilla=semilla)


# --------------------------------------------------------------------- alas
def tejado_ala(p, x0, x1, f0, f1, za, zc, corte=1.0, semilla=1):
    """Dos aguas a lo largo de `f`. La cumbrera se mete `corte` metros en el tejado del frente."""
    m = (x0+x1)/2
    faldon(p, (x1, f0, za), (x1, f1, za), (m, f1, zc), (m, f0+corte, zc), semilla=semilla)
    faldon(p, (x0, f1, za), (x0, f0, za), (m, f0+corte, zc), (m, f1, zc), semilla=semilla+4)
    caballete(p, (m, f0+corte, zc+.05), (m, f1, zc+.05))


def alas(p):
    z0, h, fin = -1.55, 3.05, -23.4
    for s in S:
        # Muro de afuera, rosado, con su zócalo.
        largo = 16
        p.mover(s*MX, PF if s > 0 else fin, 0, giro=90 if s > 0 else 270)
        v = [(x, 1.0, 1.1, 1.25) for x in (2.2, 5.8, 14.9)] if s < 0 else [(x, 1.9, .8, .7) for x in (3, 8, 13)]
        tapia(p, Y, 0, largo, z0, h+.1, .5, v, ROSA)
        zocalo(p, 0, largo, [], .8)
        for x, z, w, k in v:
            ventana_reja(p, x, z, w, k)
        # Testero de atrás.
        p.mover(s*10.7, fin, 0, giro=180)
        w = 1.3
        tapia(p, Y, -2.5, 2.5, z0, h+.1, .5, [(0, 0, w, 2.35)], ROSA)
        p.placa(Y, (0, -.5, h+.1), [(-2.5, 0), (2.5, 0), (0, 1.2)], .5, bisel=0, color=ROSA)
        zocalo(p, -2.5, 2.5, [(0, w+.3)], .8)
        puerta(p, 0, w, 2.35, abre=80)
        if not p.sencilla:
            p.torno(M, (0, .02, h+.45), [(.24, 0), (.24, .06), (.16, .08)], 20, cabeceo=90, color=ROJO)
        p.mover()
        # Cielo de cañabrava y vigas.
        a, b = (8.7, 12.7) if s > 0 else (-12.7, -8.7)
        if s > 0:
            a = 8.2
        box(p, 'tablon', (a+b)/2, (PF+fin)/2, h-.02, b-a, 15.6, .05, '#b98f5c', 0)
        if not p.sencilla:
            for i in range(17):
                box(p, M, (a+b)/2, PF-.5-.93*i, h-.13, b-a, .14, .17, '#4b2a1c', .012)
        tejado_ala(p, s*10.7-3.05, s*10.7+3.05, -7.7, fin-.5, 2.92, 4.44, 1.5, 2+s)
    # Cocina y despensa: muro encalado hacia el patio.
    p.mover(-8.2, PF, 0, giro=90)
    v = [(3.1, 0, 1.15, 2.35), (11.6, 0, 1.15, 2.35), (6.3, .95, 1.1, 1.25), (9, .95, 1.1, 1.25), (14.3, .95, 1.1, 1.25)]
    tapia(p, Y, 0, 16, -.4, h+.1, .5, v, BLANCO)
    zocalo(p, 0, 16, [(3.1, 1.45), (11.6, 1.45)])
    for x, z, w, k in v[:2]:
        puerta(p, x, w, k, abre=82)
    for x, z, w, k in v[2:]:
        ventana_reja(p, x, z, w, k)
    p.mover(-12.7, -15.05, 0)
    tapia(p, Y, 0, 4, 0, h, .3, [(2.9, 0, 1.05, 2.2)], BLANCO)
    # Galería de los cañones, abierta al patio.
    p.mover()
    box(p, X, 8.35, (PF+fin)/2, -.2, .34, 16, .42, SILLAR2, .02)
    fs = [PF-.1-2.63*i for i in range(7)]
    for f in fs:
        pie_derecho(p, 8.42, f, 2.62)
        zapata(p, 8.42, f, 2.62, 90)
    box(p, M, 8.42, (PF+fin)/2, 2.74, .18, 16, .24, ROJO, .014)
    for i, (a, b) in enumerate(zip(fs, fs[1:])):
        if i not in (0, 5):
            baranda(p, (8.42, a-.1), (8.42, b+.1))


# ------------------------------------------------------------------ comedor
def comedor(p):
    """Pabellón del fondo: pilastras blancas, tres puertas vidriera y ojos de buey."""
    a, f0, f1, h = 6.2, -17.4, -23.4, 3.95
    p.mover(0, f0, 0)
    v = [(-3.7, 0, 1.5, 2.75), (0, 0, 1.6, 2.75), (3.7, 0, 1.5, 2.75)]
    ojos = [(-1.86, 2.5), (1.86, 2.5)]
    tapia(p, Y, -a, a, -.6, h, .5, v, CREMA)
    zocalo(p, -a, a, [(x, w+.3) for x, _, w, _ in v], .6)
    for x, _, w, k in v:
        puerta(p, x, w, k, abre=84 if x == 0 else 0, vidrio=True, c='#f4eee0')
        cornisa(p, x-w/2-.22, x+w/2+.22, k+.16, .14, .14, BLANCO, Y)
    for x in (-a+.28, -2.62, 2.62, a-.28, -1.1, 1.1):
        w = .5 if abs(x) > 5 else .34
        box(p, Y, x, .07, .3, w+.14, .2, .6, BLANCO, .016)
        box(p, Y, x, .05, 1.95, w, .13, 2.75, BLANCO, .012)
        for q, z, e in ((.06, 3.32, .07), (.12, 3.4, .1), (.18, 3.5, .1)):
            box(p, Y, x, .06, z, w+q, .15+q, e, BLANCO, .014)
    for x, z in ojos:
        ovalo(p, x, .02, z, .27, .38)
    cornisa(p, -a, a, 3.56, .39, .36, BLANCO, Y, 0, (1, 1))
    for s in S:
        p.mover(s*a, f0 if s > 0 else f1, 0, giro=90 if s > 0 else 270)
        tapia(p, Y, .5, 5.5, -.6, h, .5, [], CREMA)
        zocalo(p, 0, 6, [], .6)
        for x in (1.6, 4.4):
            ovalo(p, x, .02, 2.45, .3, .42)
        cornisa(p, 0, 6, 3.56, .39, .36, BLANCO, Y, 0, (1, 1))
    p.mover(0, f1, 0, giro=180)
    v = [(0, 0, 1.5, 2.6), (-3.6, .9, 1.3, 1.6), (3.6, .9, 1.3, 1.6)]
    tapia(p, Y, -a, a, -.6, h, .5, v, ROSA)
    zocalo(p, -a, a, [(0, 1.8)], .8)
    puerta(p, 0, 1.5, 2.6, abre=84, vidrio=True)
    for x, z, w, k in v[1:]:
        ventana_reja(p, x, z, w, k)
    cornisa(p, -a, a, 3.56, .39, .36, BLANCO, Y, 0, (1, 1))
    p.mover()
    # Cielo raso con su moldura y su florón.
    box(p, Y, 0, (f0+f1)/2, 3.6, 11.4, 5, .06, BLANCO, 0)
    if not p.sencilla:
        for z, e in ((3.5, .09), (3.42, .05)):
            frame_suelo(p, 0, (f0+f1)/2, z, 11.4, 5, e, .12, ORO if e < .06 else BLANCO)
        p.torno(Y, (0, (f0+f1)/2, 3.5), [(.1, 0), (.5, .02), (.62, .05), (.62, .08)], 28, color=BLANCO)
        for y in (.9, 2.95):
            for w, d, x, f in ((11.4, .03, 0, f1+.51), (.03, 5, -5.69, -20.4), (.03, 5, 5.69, -20.4)):
                box(p, M, x, f, y, w, d, .07, ORO if y > 1 else '#8b6a45', 0)
    A, m = a+.52, (f0+f1)/2
    z0, z1, k = h+.02, 5.68, 3.52
    esq = [(-A, f0+.52), (A, f0+.52), (A, f1-.52), (-A, f1-.52)]
    faldon(p, (*esq[0], z0), (*esq[1], z0), (A-k, m, z1), (-A+k, m, z1))
    faldon(p, (*esq[2], z0), (*esq[3], z0), (-A+k, m, z1), (A-k, m, z1), semilla=2)
    faldon(p, (*esq[1], z0), (*esq[2], z0), (A-k, m, z1), (A-k, m, z1), semilla=4)
    faldon(p, (*esq[3], z0), (*esq[0], z0), (-A+k, m, z1), (-A+k, m, z1), semilla=6)
    caballete(p, (-A+k, m, z1+.05), (A-k, m, z1+.05))
    for (x, f) in esq:
        caballete(p, (x, f, z0+.08), ((A-k)*(1 if x > 0 else -1), m, z1+.05))


def frame_suelo(p, x, f, z, w, d, h, e, c):
    """Marco acostado: moldura que da la vuelta a un cuarto."""
    for s in S:
        box(p, Y, x, f+s*(d-e)/2, z, w, e, h, c, .01)
        box(p, Y, x+s*(w-e)/2, f, z, e, d-2*e, h, c, .01)


def ovalo(p, x, f, z, a, b, c=BLANCO):
    """Ojo de buey con su moldura."""
    n = 10 if p.sencilla else 28
    e = lambda t, k: (x+(a+k)*cos(t), z+(b+k)*sin(t))
    borde = [e(2*pi*i/n, 0) for i in range(n)]
    p.malla(V, [(u, f+.004, v) for u, v in borde], [tuple(range(n))], color='#ffffff', corrido=False)
    me = p.partes[-1][0]
    if me.polygons[0].normal.dot(p.marco.to_3x3() @ PT((0, 1, 0))) < 0:
        me.flip_normals()
    secc = [(0, 0), (0, .05), (.035, .08), (.09, .08), (.11, .03), (.11, 0)]
    for i in range(n):
        t0, t1 = 2*pi*i/n, 2*pi*(i+1)/n
        pts = [(*e(t, k), d) for t in (t0, t1) for k, d in secc]
        m = len(secc)
        p.malla(Y, [(u, f+d, v) for u, v, d in pts], [(j, j+1, m+j+1, m+j) for j in range(m-1)], color=c, suave=60)
    if not p.sencilla:
        box(p, M, x, f+.02, z, .03, .03, 2*b, c, 0)
        box(p, M, x, f+.02, z, 2*a, .03, .03, c, 0)


# ------------------------------------------------------------------ portada
def letrero(p, texto, x, f, z, alto, c, hondo=.02):
    """Letras de molde en relieve."""
    if p.sencilla:
        return
    cu = bpy.data.curves.new('l', 'FONT')
    cu.body, cu.size, cu.align_x, cu.resolution_u, cu.extrude, cu.space_character = texto, alto*1.38, 'CENTER', 2, hondo, 1.12
    o = bpy.data.objects.new('l', cu)
    me = o.to_mesh()
    pts = [(x+v.co.x, f+hondo+v.co.z, z+v.co.y) for v in me.vertices]
    caras = [tuple(q.vertices) for q in me.polygons if len(set(q.vertices)) == len(q.vertices)]
    p.malla('liso', pts, caras, color=c, suave=20)
    o.to_mesh_clear()
    bpy.data.objects.remove(o)


def portada(p):
    """Arco de piedra entre pilastras almohadilladas. El origen es el umbral, en el centro del muro."""
    r, ar, m = 1.45, 2.15, 2.7
    for q in S:
        p.mover(giro=0 if q > 0 else 180)
        f = .46
        # Cuerpo con el vano calado; las dos caras van iguales.
        if q > 0:
            tapia(p, K, -m, m, -.1, 5.0, .92, [(0, -.1, 2*r, ar+r+.1, True)], SILLAR, .46)
        for s in S:
            x = s*2.14
            box(p, K, x, f+.06, .2, .98, .34, .4, SILLAR2, .02)
            box(p, K, x, f+.05, .47, .9, .28, .14, SILLAR, .03)
            n = 9
            for i in range(n):
                z = .56+i*.36
                box(p, K, x, f+.06, z+.18, .78 if i % 2 else .7, .24, .345, SILLAR if (i*3+s) % 4 else SILLAR2, .03)
            for k, z, e in ((.84, 3.84, .07), (.94, 3.92, .08), (1.02, 4.0, .07)):
                box(p, K, x, f+.07, z, k, .22+(k-.7)*.5, e, SILLAR, .012)
            # Impostas del arco.
            box(p, K, s*(r+.17), f+.03, ar-.02, .36, .16, .2, SILLAR2, .02)
            box(p, K, s*(r+.15), f+.012, ar/2-.06, .3, .1, ar-.12, SILLAR, .012)
        # Rosca de dovelas con su clave.
        n = 5 if p.sencilla else 13
        for i in range(n):
            a, b = pi*i/n+.008, pi*(i+1)/n-.008
            clave = i == n//2
            R, d = r+(.46 if clave else .34), .13 if clave else .075
            c = [(u*cos(t), ar+u*sin(t)) for u, g in ((r, (a, (a+b)/2, b)), (R, (b, (a+b)/2, a))) for t in g]
            p.placa(K, (0, f-.02, 0), c, d+.02, bisel=.012, color=SILLAR if i % 2 else SILLAR2)
        # Entablamento: arquitrabe, friso con gotas y rombo, cornisa.
        cornisa(p, -m-.08, m+.08, 4.04, .18, .12, SILLAR2, K, f+.1, (1, 1))
        box(p, K, 0, f, 4.44, 2*m+.12, .26, .46, SILLAR, .01)
        if not p.sencilla:
            for x in (-2.35, -1.95, -1.1, 1.1, 1.95, 2.35):
                for j in (-1, 0, 1):
                    box(p, K, x+j*.075, f+.145, 4.46, .045, .03, .36, SILLAR2, .008)
                    p.torno(K, (x+j*.075, f+.15, 4.2), [(.028, 0), (.012, .06)], 6, color=SILLAR2)
            box(p, K, 0, f+.14, 4.45, .32, .05, .32, SILLAR2, .02, ladeo=45)
            box(p, K, 0, f+.17, 4.45, .16, .05, .16, SILLAR, .02, ladeo=45)
        cornisa(p, -m-.08, m+.08, 4.66, .34, .42, SILLAR, K, f+.1, (1, 1))
        # Ático con el nombre.
        box(p, K, 0, f-.12, 5.4, 4.3, .3, .8, SILLAR, .016)
        box(p, K, 0, f-.1, 5.42, 3.7, .3, .46, '#efe3c4', .016)
        letrero(p, 'QUINTA DE BOLIVAR', 0, f+.05, 5.33, .2, '#5b2018')
        cornisa(p, -2.2, 2.2, 5.78, .17, .16, SILLAR2, K, f+.02, (1, 1))
        # Tejadillo de piedra y albardas.
        for s in S:
            c = [(2.15, 0), (2.62, 0), (2.62, .12), (2.42, .2), (2.3, .42), (2.2, .7), (2.15, .74)]
            p.placa(K, (0, f-.42, 5.0), [(s*u, v) for u, v in c], .3, color=SILLAR2)
    p.mover()
    box(p, K, 0, 0, 5.98, 4.5, .84, .1, SILLAR2, .02)
    box(p, K, 0, 0, 6.12, 1.0, .7, .24, SILLAR, .03)
    p.torno(K, (0, 0, 6.24), [(.3, 0), (.32, .05), (.16, .12), (.13, .2), (.24, .27), (.32, .4), (.34, .52), (.3, .66), (.18, .78), (.05, .83), (.03, .9), (.0, .95)], 22, color=SILLAR)
    for s in S:
        p.torno(K, (s*2.42, 0, 5.2), [(.2, 0), (.2, .05), (.1, .1), (.16, .2), (.2, .32), (.13, .46), (.03, .54), (0, .58)], 14, color=SILLAR)
        # Quicios.
        box(p, X, s*(r-.02), -.3, .2, .16, .24, .4, MUSGO, .02)
        # Hojas de hierro, abiertas hacia el jardín.
        ancho = r-.06
        for i in range(4 if p.sencilla else 11):
            t = (i+.5)/(4 if p.sencilla else 11)
            f = -.42-ancho*t
            alto = 2.3+.42*sin(pi/2*(1-t))
            rail(p, I, (s*(r-.1), f, .12), (s*(r-.1), f, alto), .028, SOOT, 6)
            if not p.sencilla:
                p.torno(I, (s*(r-.1), f, alto), [(.014, 0), (.03, .04), (.022, .08), (0, .19)], 6, color='#b18a3e')
                p.torno(I, (s*(r-.1), f, 1.2), [(.014, 0), (.032, .04), (.014, .08)], 6, color=SOOT)
        for z in (.14, .95, 1.5, 2.2):
            box(p, I, s*(r-.1), -.42-ancho/2, z, .035, ancho, .05, SOOT, .006)
        for f in (-.42, -.42-ancho):
            box(p, I, s*(r-.1), f, 1.25, .05, .05, 2.4, SOOT, .006)
        if not p.sencilla:
            for j in range(5):
                f = -.42-ancho*(j+.5)/5
                p.tubo(I, [(s*(r-.1), f+.11*cos(t*pi/6), 1.225+.24*sin(t*pi/6)) for t in range(12)], .009, 5, color=SOOT, cerrado=True)


def barda(p):
    """Un metro veinte de albardilla: teja a dos aguas sobre la tapia. El origen es el centro del muro, donde termina la cal."""
    w = 1.2
    box(p, X, 0, 0, .03, w, .62, .07, SILLAR2, .01)
    for s in S:
        faldon(p, (-s*w/2, s*.43, .05), (s*w/2, s*.43, .05), (s*w/2, 0, .27), (-s*w/2, 0, .27), .24, .075, .05, semilla=s+2)
    caballete(p, (-w/2, 0, .31), (w/2, 0, .31), .1, .4)


# --------------------------------------------------------- patio y plazoleta
def fuente(p):
    """Pila ochavada de piedra y surtidor de hierro verde con dos platos."""
    n = 8
    v = '#3f6b58'
    for i in range(n):
        a = pi/8+2*pi*i/n
        r = 2.05
        largo = 2*r*sin(pi/8)
        g = (a+pi/8)
        cx, cf = r*cos(pi/8)*cos(g), r*cos(pi/8)*sin(g)
        grados = 90-g*180/pi
        p.caja(X, (cx, cf, .26), (largo+.14, .26, .52), giro=grados, color=MUSGO, bisel=.012)
        p.caja(X, (cx, cf, .56), (largo+.26, .44, .1), giro=grados, color=SILLAR2, bisel=.03)
        if not p.sencilla:
            q = (cx*1.075, cf*1.075)
            p.caja(X, (q[0], q[1], .28), (largo*.62, .05, .26), giro=grados, color=SILLAR2, bisel=.012)
    p.torno('agua', (0, 0, .4), [(1.92, 0), (.001, .004)], 24, color='#ffffff', tapas=False)
    p.torno(X, (0, 0, 0), [(1.95, 0), (1.95, .06), (.5, .08), (.5, .42), (.42, .46)], 24, color=MUSGO)
    k = 'esmalte'
    p.torno(k, (0, 0, .42), [(.4, 0), (.42, .06), (.3, .12), (.26, .24), (.32, .32), (.3, .4), (.17, .52), (.14, .68), (.2, .74), (.24, .78)], 20, color=v)
    for z, r, m in ((1.2, .98, 24), (2.0, .56, 16)):
        p.torno(k, (0, 0, z), [(.1, 0), (r*.4, .05), (r*.8, .14), (r, .22), (r*1.04, .25), (r*.98, .27), (r*.8, .19), (r*.3, .12), (.06, .1)], 32, color=v)
        p.torno('agua', (0, 0, z+.215), [(r*.88, 0), (.001, .004)], 24, color='#ffffff', tapas=False)
        if not p.sencilla:
            for i in range(m):
                a = 2*pi*i/m
                p.torno(k, (r*1.03*cos(a), r*1.03*sin(a), z+.2), [(.0, 0), (.035, .03), (.04, .06), (.0, .1)], 6, color='#4d7d66')
    p.torno(k, (0, 0, 1.3), [(.12, 0), (.16, .08), (.09, .16), (.08, .36), (.14, .48), (.1, .6), (.09, .72)], 16, color=v)
    p.torno(k, (0, 0, 2.1), [(.07, 0), (.1, .06), (.05, .14), (.09, .26), (.11, .36), (.06, .46), (.02, .56), (.0, .6)], 14, color=v)
    if p.sencilla:
        return
    # Garzas entre los juncos sostienen el primer plato.
    def garza(b):
        tramo(b, (0, .0, .0), (0, .02, .3), .018, .02, 7)
        bola(b, (0, .03, .4), (.07, .12, .09))
        tramo(b, (0, .1, .44), (0, .17, .56), .035, .022, 8)
        tramo(b, (0, .17, .56), (0, .12, .66), .022, .024, 8)
        bola(b, (0, .14, .69), (.028, .04, .03))
        tramo(b, (0, .16, .69), (0, .28, .66), .012, .004, 6)
        tramo(b, (0, -.05, .4), (0, -.17, .3), .05, .02, 8)
    for i in range(4):
        a = i*90+45
        p.mover(.42*sin(a*pi/180), .42*cos(a*pi/180), .5, giro=-a)
        talla(p, 'garza', [garza], '#4d7d66', 'esmalte', grano=.011, caras=700, lejos=80, suave=2)
    p.mover()
    for z, r, r1, z1, m in ((1.42, 1.0, 1.34, .42, 12), (2.22, .57, .8, 1.44, 8)):
        for i in range(m):
            a = 2*pi*(i+.5)/m
            p.tubo('agua', [((r+(r1-r)*t**.6)*cos(a), (r+(r1-r)*t**.6)*sin(a), z-(z-z1)*t*t) for t in (0, .25, .5, .75, 1)], [.016, .013, .011, .01, .012], 5, color='#ffffff')
    for i in range(6):
        a = 2*pi*i/6
        p.tubo('agua', [(.36*t*cos(a), .36*t*sin(a), 2.66+.5*t-1.0*t*t+.02) for t in (.05, .3, .55, .8, 1)], .009, 5, color='#ffffff')


def monumento(p):
    """Pedestal de piedra con una figura alada que escribe en una tabla y el busto arriba."""
    for w, z, h in ((2.6, .1, .2), (2.1, .3, .2), (1.7, .5, .2)):
        box(p, X, 0, 0, z, w, w, h, MUSGO, .03)
    box(p, K, 0, 0, 1.25, 1.25, 1.25, 1.3, SILLAR, .02)
    for s in range(4):
        p.mover(giro=90*s)
        cornisa(p, -.625, .625, 1.86, .2, .16, SILLAR2, K, .625, (1, 1))
        panel(p, K, 0, .625, 1.24, .9, .84, .05, SILLAR2)
    p.mover()
    box(p, K, 0, -.1, 2.95, .74, .74, 1.8, SILLAR, .02, afina=(.82, .82))
    box(p, K, 0, -.1, 3.9, .86, .86, .12, SILLAR2, .02)
    box(p, K, 0, -.1, 4.0, .6, .6, .1, SILLAR, .02)
    letrero(p, '1830', 0, .64, 1.16, .22, '#6a5a3c')
    bronce = '#6f6a4a'

    def busto(b):
        bola(b, (0, -.1, 4.32), (.3, .19, .24))
        tramo(b, (0, -.1, 4.06), (0, -.1, 4.2), .17, .22)
        tramo(b, (0, -.1, 4.5), (0, -.08, 4.68), .085, .08)
        cabeza(b, (0, -.05, 4.83), .15)
        bola(b, (0, -.1, 4.93), (.145, .15, .12))
        for s in S:
            tramo(b, (s*.13, -.04, 4.88), (s*.13, -.01, 4.72), .03, .02, 8)
            bola(b, (s*.29, -.1, 4.42), (.1, .11, .05))
            for i in range(5):
                tramo(b, (s*(.3+.025*i), -.14+.03*i, 4.42), (s*(.33+.025*i), -.14+.035*i, 4.32), .018, .014, 6)
            tramo(b, (s*.03, .07, 4.52), (s*.13, .09, 4.4), .03, .03, 8)

    def musa(b):
        tunica(b, [(0, .66, 2.02, .11, .09), (0, .66, 1.9, .17, .12), (0, .67, 1.68, .13, .11), (0, .69, 1.46, .18, .15), (0, .72, 1.1, .21, .19), (0, .76, .72, .27, .24)], 10, .022)
        cabeza(b, (.03, .7, 2.22), .098, (.5, .85))
        melena(b, (.03, .7, 2.22), .098, (.5, .85))
        tramo(b, (0, .66, 2.0), (.02, .68, 2.13), .05, .045)
        tramo(b, (-.15, .67, 1.94), (-.27, .8, 1.74), .055, .046)
        tramo(b, (-.27, .8, 1.74), (-.1, .95, 1.76), .044, .034)
        tramo(b, (.15, .67, 1.94), (.29, .78, 1.72), .055, .046)
        tramo(b, (.29, .78, 1.72), (.12, .98, 1.86), .044, .03)
        for s in S:
            for i in range(12):
                g = i/11
                tramo(b, (s*.07, .55, 1.94-.12*g), (s*(.16+.3*sin(pi*g*.6)), .5-.03*g, 2.5-1.3*g), .055, .034, 8)
    talla(p, 'busto', [busto], bronce, grano=.016, caras=2600, lejos=180, suave=2)
    talla(p, 'musa', [musa], bronce, grano=.016, caras=4200, lejos=260, suave=2)
    box(p, 'liso', -.02, 1.02, 1.84, .34, .035, .46, '#c9b98f', .01, cabeceo=-24)


def bano(p):
    """Pabellón del baño: tres vanos entre pilares y la tina de piedra adentro. El origen es el piso de la terraza, al pie de sus gradas."""
    w, d, z, h = 6.2, 3.2, .48, 3.1
    box(p, X, 0, -d/2, z/2-.35, w+.2, d+.2, z+.7, MUSGO, .02)
    for i in range(2):
        box(p, X, 0, .16+.32*(1-i)-.02, z*(i+1)/3-.12, 1.7, .36, .24+.0, SILLAR2, .02)
    for f, g in ((-d+.36, .36),):
        tapia(p, Y, -w/2, w/2, z, z+h, .36, [(0, z+1.25, 1.1, 1.1)], BLANCO, f)
    ventana_reja(p, 0, z+1.25, 1.1, 1.1, -d+.36, .2, grueso=.36)
    for s in S:
        box(p, Y, s*(w/2-.18), -d/2, z+h/2, .36, d, h, BLANCO, 0)
        box(p, Y, s*(w/2+.012), -d/2, z+.3, .03, d, .6, ROJO, .006)
        box(p, Y, s*(w/2-.18), -.2, z+h/2, .5, .44, h, BLANCO, .014)
        # Pilares del frente.
        x = s*.98
        box(p, X, x, -.22, z+.12, .52, .52, .24, SILLAR2, .02)
        p.torno(Y, (x, -.22, z+.24), [(.2, 0), (.22, .05), (.18, .1), (.185, .7), (.155, 2.0), (.19, 2.04), (.17, 2.1), (.22, 2.18)], 20, color=BLANCO)
        box(p, Y, x, -.22, z+2.47, .5, .5, .1, BLANCO, .014)
        box(p, M, s*2, -.22, z+.86, 1.65, .08, .07, ROJO, .01)
        for i in range(4 if p.sencilla else 12):
            box(p, M, s*(1.25+1.5*(i+.5)/(4 if p.sencilla else 12)), -.22, z+.44, .04, .04, .8, ROJO, 0)
        # Materas en los costados de la grada.
        p.torno(X, (s*1.18, .42, 0), [(.2, 0), (.22, .05), (.15, .12), (.24, .34), (.33, .5), (.34, .56), (.27, .55), (.25, .48)], 16, color=SILLAR2, tapas=False)
    box(p, Y, 0, -.22, z+2.81, w, .44, .58, BLANCO, .014)
    cornisa(p, -w/2, w/2, z+h-.22, .22, .2, BLANCO, Y, 0, (1, 1))
    box(p, 'tablon', 0, -d/2, z+h-.06, w-.7, d-.3, .06, '#b98f5c', 0)
    a, b, c = w/2+.5, .5, -d-.45
    zt = z+h+.02
    m, k = (b+c)/2, (b-c)/2
    faldon(p, (-a, b, zt), (a, b, zt), (a-k, m, zt+.95), (-a+k, m, zt+.95))
    faldon(p, (a, c, zt), (-a, c, zt), (-a+k, m, zt+.95), (a-k, m, zt+.95), semilla=2)
    faldon(p, (a, b, zt), (a, c, zt), (a-k, m, zt+.95), (a-k, m, zt+.95), semilla=3)
    faldon(p, (-a, c, zt), (-a, b, zt), (-a+k, m, zt+.95), (-a+k, m, zt+.95), semilla=4)
    caballete(p, (-a+k, m, zt+1.0), (a-k, m, zt+1.0))
    for s in S:
        for f in (b, c):
            caballete(p, (s*a, f, zt+.08), (s*(a-k), m, zt+1.0))
    # Tina: pretil de piedra con el agua adentro.
    for s in S:
        box(p, X, 0, -1.72+s*.72, z+.24, 3.6, .2, .48, SILLAR2, .03)
        box(p, X, s*1.72, -1.72, z+.24, .2, 1.3, .48, SILLAR2, .03)
    p.malla('agua', [(-1.64, -2.36, z+.36), (1.64, -2.36, z+.36), (1.64, -1.08, z+.36), (-1.64, -1.08, z+.36)], [(0, 1, 2, 3)], color='#ffffff')
    if p.partes[-1][0].polygons[0].normal.z < 0:
        p.partes[-1][0].flip_normals()
    if not p.sencilla:
        # Mascarón de donde cae el chorro.
        p.torno(X, (0, -d+.36, z+.98), [(.2, 0), (.2, .05), (.1, .1)], 16, cabeceo=-90, color=SILLAR2)
        p.tubo('agua', [(0, -d+.46, z+.98), (0, -d+.62, z+.9), (0, -d+.72, z+.64), (0, -d+.76, z+.37)], .022, 6, color='#ffffff')


# ------------------------------------------------------------------ muebles
def pata(p, x, f, h, r=.03, c=CAOBA, m=M):
    p.torno(m, (x, f, 0), [(r*.7, 0), (r, h*.06), (r*.6, h*.14), (r*.8, h*.5), (r*1.3, h*.72), (r*.8, h*.8), (r*1.35, h*.86), (r*1.35, h)], 8, color=c)


def fleco(p, x, f, z, w, h, ondas, c, giro=0):
    """Cenefa de tela recogida en ondas."""
    n = 6 if p.sencilla else ondas*6
    pts, caras = [], []
    for i in range(n+1):
        u = -w/2+w*i/n
        a = abs(sin(pi*ondas*i/n))
        d = .025*sin(2*pi*ondas*3*i/n)
        pts += [(u, d*.3, z), (u, d, z-h*(.55+.45*a))]
    caras = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(n)]
    p.mover(x, f, 0, giro=giro)
    p.malla('tela', pts, caras, color=c, suave=60)
    p.mover()


def cortina(p, x, f, z0, z1, w, d, c, giro=0):
    """Paño colgado, con pliegues y recogido a media altura."""
    n, m = (6, 3) if p.sencilla else (30, 10)
    pts = []
    for j in range(m+1):
        t = j/m
        k = 1-.45*sin(pi*min(1, t*1.25))**2
        for i in range(n+1):
            u = i/n-.5
            pts.append((u*w*k, d*sin(u*2*pi*5)*(.5+.5*t), z1+(z0-z1)*t))
    p.mover(x, f, 0, giro=giro)
    p.malla('tela', pts, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)], color=c, suave=70)
    p.mover()


def cama(p):
    """Cama de dosel. La cabecera queda en f = 0 y los pies en f = 2,1."""
    w, l, g = 1.62, 2.1, '#a02a26'
    for s in S:
        for f in (.06, l-.06):
            p.torno(M, (s*w/2, f, 0), [(.05, 0), (.06, .1), (.045, .16), (.06, .4), (.06, .62), (.035, .7), (.055, .86), (.04, 1.1), (.03, 1.9), (.045, 2.0), (.03, 2.06), (.03, 2.2)], 10, color=CAOBA2)
        box(p, M, s*w/2, l/2, .4, .06, l-.1, .18, CAOBA, .012)
        cortina(p, s*(w/2+.02), .3, .35, 2.12, .5, .05, g, 90)
        fleco(p, s*(w/2+.03), l/2, 2.2, l, .3, 5, g, 90)
    box(p, M, 0, .04, .72, w-.1, .05, .62, CAOBA, .012)
    if not p.sencilla:
        panel(p, M, 0, .07, .74, w-.3, .42, .03, CAOBA2)
    box(p, M, 0, l-.04, .44, w-.1, .05, .26, CAOBA, .012)
    fleco(p, 0, l+.02, 2.2, w+.06, .3, 4, g)
    cortina(p, 0, .1, .8, 2.12, w-.1, .03, g)
    box(p, 'tela', 0, l/2, 2.18, w+.04, l, .03, '#7f1f1e', 0)
    for f in (.06, l-.06):
        box(p, M, 0, f, 2.17, w, .05, .05, CAOBA2, .006)
    p.caja('tela', (0, l/2+.05, .55), (w-.08, l-.2, .2), bisel=.06, segmentos=3, color='#efe6d2')
    p.caja('tela', (0, l/2+.3, .59), (w+.02, l-.75, .2), bisel=.06, segmentos=3, color='#b98a3a')
    p.caja('tela', (0, l/2+.3, .6), (w+.03, .24, .205), bisel=.05, segmentos=2, color='#8d2a26')
    for s in S:
        p.caja('tela', (s*.38, .32, .72), (.62, .36, .16), bisel=.07, segmentos=3, color='#fbf5e8', cabeceo=12)
    p.torno('tela', (0, .52, .72), [(.0, -.6), (.07, -.55), (.09, 0), (.07, .55), (.0, .6)], 12, ladeo=90, color='#a02a26')


def sofa(p):
    """Canapé de caoba con brazos de voluta. Mira hacia f positivo."""
    w, r = 2.0, '#9c3330'
    n = 5 if p.sencilla else 24
    lomo = [(-w/2+w*i/n, .92+.12*sin(pi*i/n)+(.05*cos(6*pi*i/n) if 0 < i < n else 0)) for i in range(n+1)]
    p.placa(M, (0, -.34, 0), [(-w/2, .3), *lomo, (w/2, .3)], .06, color=CAOBA, bisel=.012)
    p.placa('tela', (0, -.29, 0), [(-w/2+.1, .42), *[(x*.88, z-.09) for x, z in lomo], (w/2-.1, .42)], .06, color=r, bisel=.02)
    box(p, M, 0, .02, .33, w, .7, .1, CAOBA, .014)
    p.caja('tela', (0, .03, .43), (w-.1, .64, .13), bisel=.05, segmentos=3, color=r)
    for s in S:
        x = s*(w/2-.03)
        p.placa(M, (x-.035, .36, 0), [(0, .3), (.07, .3), (.07, .7), (0, .7)], .03, color=CAOBA2)
        if p.sencilla:
            box(p, M, x, .02, .62, .1, .7, .1, CAOBA, 0)
        else:
            p.tubo(M, [(x+s*.0, -.3, .78), (x+s*.03, -.1, .74), (x+s*.07, .15, .7), (x+s*.1, .32, .71), (x+s*.11, .37, .66), (x+s*.08, .37, .61), (x+s*.05, .35, .64)], [.03, .034, .036, .038, .034, .026, .02], 9, color=CAOBA)
        for f in (-.28, .32):
            pata(p, s*(w/2-.1), f, .3, .036, CAOBA2)
        if not p.sencilla:
            p.torno('tela', (s*(w/2-.17), .02, .58), [(0, -.3), (.07, -.27), (.085, 0), (.07, .27), (0, .3)], 12, cabeceo=90, color='#c29a46')


def silla(p):
    """Silla de comedor, de espaldar calado. Mira hacia f positivo."""
    c, w = CAOBA, .46
    for s in S:
        pata(p, s*.19, .2, .43, .024, c)
        p.tubo(M, [(s*.19, -.27, 0), (s*.19, -.2, .24), (s*.19, -.19, .45), (s*.18, -.23, .72), (s*.17, -.3, .98)], [.018, .02, .022, .02, .017], 6, color=c)
    box(p, M, 0, .0, .42, w, .44, .06, c, .01)
    p.caja('tela', (0, .01, .47), (w-.04, .4, .07), bisel=.03, segmentos=2, color='#b08a3c')
    for z, f, h in ((.95, -.29, .13), (.68, -.225, .06)):
        box(p, M, 0, f, z, .4, .028, h, c, .01, cabeceo=8)
    if not p.sencilla:
        for i in range(3):
            strip(p, M, (i-1)*.09, .7, (i-1)*.12, .9, -.255, .022, .02, c)
        for f in (.2, -.2):
            rail(p, M, (-.19, f, .2), (.19, f, .2), .02, c, 6)


def velador(p):
    """Mesa redonda de una pata, con mantel corto y florero."""
    p.torno(M, (0, 0, 0), [(.12, .1), (.13, .16), (.05, .24), (.05, .42), (.09, .5), (.05, .58), (.07, .68), (.3, .7), (.5, .72), (.52, .74), (.52, .76), (.5, .77)], 26, color=CAOBA)
    for i in range(3):
        a = 2*pi*i/3
        p.tubo(M, [(.05*cos(a), .05*sin(a), .2), (.2*cos(a), .2*sin(a), .16), (.32*cos(a), .32*sin(a), .05), (.37*cos(a), .37*sin(a), .03)], [.04, .034, .028, .03], 7, color=CAOBA2)
    p.torno('esmalte', (0, 0, .77), [(.05, 0), (.09, .07), (.08, .15), (.04, .21), (.06, .26)], 16, color='#e9eef0')
    p.mata((0, 0, 1.18), (.2, .2, .16), 60 if not p.sencilla else 14, .11, ('#4d6b34', '#5f7f3e'), '#d9476a', 14 if not p.sencilla else 4)
    if not p.sencilla:
        for a, k in ((.8, '#6d2320'), (3.4, '#27405e')):
            box(p, 'impreso' if False else 'tela', .3*cos(a), .3*sin(a), .785, .2, .15, .035, k, .004, giro=a*40)


def mesa(p):
    """Mesa de comedor de 5 metros, servida. Corre a lo largo de `x`."""
    w, d = 5.0, 1.15
    box(p, M, 0, 0, .74, w, d, .05, CAOBA, .016)
    box(p, M, 0, 0, .67, w-.24, d-.24, .1, CAOBA2, .01)
    for i in range(3):
        for s in S:
            pata(p, (i-1)*2.2, s*.42, .64, .055, CAOBA)
    box(p, 'tela', 0, 0, .772, w-.6, .42, .012, '#f4ecd9', .004)
    for i in (-1, 0, 1):
        x = i*1.55
        p.torno('liso', (x, 0, .775), [(.09, 0), (.1, .012), (.03, .03), (.022, .2), (.035, .24), (.02, .28)], 12, color=ORO)
        for s in (-1, 0, 1):
            if s and not p.sencilla:
                p.tubo('liso', [(x, 0, 1.0), (x+s*.07, 0, .96), (x+s*.13, 0, .99), (x+s*.14, 0, 1.06)], .009, 6, color=ORO)
            p.torno('liso', (x+s*.14, 0, 1.06), [(.016, 0), (.014, .13)], 8, color='#f6edd3')
            p.torno('luz', (x+s*.14, 0, 1.19), [(.003, 0), (.009, .02), (.001, .05)], 6, color='#ffd58a')
    if p.sencilla:
        return
    for i in range(5):
        for s in S:
            x, f = -2.0+i, s*.37
            p.torno('esmalte', (x, f, .766), [(.0, .004), (.08, .004), (.125, .02), (.128, .024), (.08, .012), (0, .012)], 20, color='#eef0ee')
            p.torno('liso', (x+.2, f-s*.13, .766), [(.03, 0), (.006, .01), (.006, .08), (.03, .11), (.034, .17)], 10, color='#cfd8da', tapas=False)
            for q in S:
                box(p, 'liso', x+q*.165, f, .772, .012, .17, .006, '#c9c4b6', 0)
    for x in (-.78, .78):
        p.torno('esmalte', (x, 0, .775), [(.07, 0), (.05, .03), (.14, .09), (.19, .13)], 18, color='#e7ecee')
        for j in range(9):
            a = j*2.4
            p.torno('liso', (x+.045*(j**.5)*cos(a), .045*(j**.5)*sin(a), .87+.03*(j < 4)), [(0, 0), (.035, .02), (.042, .045), (.03, .075), (0, .085)], 9, color=('#c8452e', '#e2a93b', '#7d9b3c')[j % 3])


def piano(p):
    """Piano de mesa, con su banqueta. El teclado mira hacia f positivo."""
    w, d = 1.75, .66
    box(p, M, 0, 0, .8, w, d, .24, CAOBA, .014)
    box(p, M, 0, -.02, .935, w+.04, d-.0, .03, CAOBA2, .01)
    box(p, 'liso', -.1, .29, .815, 1.16, .16, .02, '#f3ead2', .002)
    box(p, M, -.1, .2, .87, 1.2, .03, .12, OSCURO, 0)
    if not p.sencilla:
        for i in range(29):
            box(p, 'liso', -.1-.58+1.16*i/29, .29, .8265, .0025, .16, .004, '#5b4a3a', 0)
            if i % 7 not in (0, 3):
                box(p, 'liso', -.1-.58+1.16*i/29, .255, .835, .018, .09, .018, '#1c1716', .002)
        box(p, M, -.1, .05, 1.1, .6, .02, .28, CAOBA, .008, cabeceo=-14)
        box(p, 'tela', -.1, .068, 1.1, .4, .008, .26, '#efe6cc', 0, cabeceo=-14)
        for s in S:
            box(p, 'liso', s*.72, .335, .8, .2, .012, .14, ORO, .004)
            box(p, M, s*.72, .338, .8, .16, .012, .1, CAOBA2, .004)
    for s in S:
        for f in (-.24, .24):
            pata(p, s*(w/2-.12), f, .68, .05, CAOBA2)
    p.torno('tela', (-.1, .78, .44), [(0, 0), (.18, .0), (.2, .04), (.17, .09), (0, .1)], 18, color='#9c3330')
    p.torno(M, (-.1, .78, 0), [(.17, 0), (.18, .03), (.05, .08), (.04, .3), (.08, .38), (.18, .42), (.18, .45)], 14, color=CAOBA2)


def armario(p):
    """Armario de dos hojas con copete."""
    w, d, h = 1.5, .56, 2.15
    box(p, M, 0, -d/2, .1, w+.06, d+.04, .2, CAOBA2, .014)
    box(p, M, 0, -d/2, 1.15, w, d, 1.9, CAOBA, .01)
    cornisa(p, -w/2, w/2, h-.06, .16, .1, CAOBA2, M, 0, (1, 1))
    n = 5 if p.sencilla else 20
    p.placa(M, (0, -.08, h+.1), [(-w/2, 0), *[(-w/2+w*i/n, .04+.2*sin(pi*i/n)**2) for i in range(n+1)], (w/2, 0)], .05, color=CAOBA2)
    for s in S:
        for z, k in ((.62, .7), (1.5, .92)):
            panel(p, M, s*w/4, .0, z, w/2-.08, k, .04, CAOBA)
        handle(p, s*.05, .02, 1.1, .8)


def consola(p):
    """Consola con espejo dorado y candelabros."""
    w, d = 1.25, .4
    box(p, 'canteria', 0, -d/2, .84, w+.06, d+.03, .04, '#ece4d6', .01)
    box(p, M, 0, -d/2, .77, w, d, .11, CAOBA, .01)
    for s in S:
        pata(p, s*(w/2-.07), -.06, .72, .04, CAOBA)
        box(p, M, s*(w/2-.07), -d+.04, .37, .08, .05, .7, CAOBA, .008)
        p.torno('liso', (s*.45, -.2, .86), [(.06, 0), (.065, .012), (.016, .03), (.014, .22), (.03, .25)], 12, color=ORO)
        p.torno('liso', (s*.45, -.2, 1.1), [(.014, 0), (.013, .14)], 8, color='#f6edd3')
        p.torno('luz', (s*.45, -.2, 1.24), [(.003, 0), (.009, .02), (.001, .05)], 6, color='#ffd58a')
    box(p, M, 0, -d/2, .14, w-.1, d-.06, .04, CAOBA2, .01)
    frame(p, 'liso', 0, -d+.05, .98, .95, 1.25, .1, .06, ORO, .014)
    p.lamina(V, (0, -d+.05, 1.605), .8, 1.1, color='#cfe0e6')
    if not p.sencilla:
        for i in range(9):
            a = pi*i/8
            p.torno('liso', (.3*cos(a), -d+.06, 2.2+.12*sin(a)), [(0, 0), (.045, .02), (.05, .05), (.02, .08), (0, .09)], 8, cabeceo=70, color=ORO)
        p.torno('liso', (0, -d+.06, 2.3), [(.0, 0), (.09, .02), (.1, .06), (.05, .1), (0, .11)], 12, cabeceo=90, color=ORO)


def baul(p):
    """Baúl de cuero con herrajes."""
    w, d, h = 1.05, .52, .34
    box(p, M, 0, 0, h/2+.04, w, d, h, '#5b3420', .012)
    n = 4 if p.sencilla else 12
    c = [(-d/2*cos(pi*i/n), .2*sin(pi*i/n)) for i in range(n+1)]
    p.placa(M, (-w/2, 0, h+.05), c, w, giro=90, color='#6a3e26')
    for x in (-w/2+.1, 0, w/2-.1):
        box(p, I, x, d/2+.006, h/2+.04, .05, .012, h, SOOT, 0)
        p.tubo(I, [(x, d/2*cos(pi*i/n)*1.02, h+.05+.205*sin(pi*i/n)) for i in range(n+1)], .012, 4, color=SOOT)
    box(p, I, 0, d/2+.02, h+.02, .12, .02, .14, '#a98544', .006)
    if not p.sencilla:
        for s in S:
            p.tubo(I, [(s*(w/2+.01), -.09, .3), (s*(w/2+.05), -.07, .24), (s*(w/2+.05), .07, .24), (s*(w/2+.01), .09, .3)], .012, 6, color=SOOT)


def cuadro(p):
    """Retrato ovalado de un militar, con marco dorado. El origen es el centro, contra el muro."""
    a, b = .3, .39
    n = 12 if p.sencilla else 36
    e = lambda t, k: ((a+k)*cos(t), (b+k)*sin(t))
    p.malla('liso', [(u, .012, v) for u, v in (e(2*pi*i/n, .01) for i in range(n))], [tuple(range(n))], color='#4a3a2a')
    if p.partes[-1][0].polygons[0].normal.y > 0:
        p.partes[-1][0].flip_normals()
    secc = [(0, .0), (0, .025), (.015, .04), (.045, .045), (.07, .03), (.085, .02), (.09, 0)]
    m = len(secc)
    for i in range(n):
        t0, t1 = 2*pi*i/n, 2*pi*(i+1)/n
        p.malla('liso', [(*e(t, k)[:1], d, e(t, k)[1]) for t in (t0, t1) for k, d in secc], [(j, j+1, m+j+1, m+j) for j in range(m-1)], color=ORO, suave=60)
    if p.sencilla:
        return
    k = 'liso'
    f = .013
    pl = lambda pts, c, y: p.placa(k, (0, y, 0), pts, .004, bisel=0, color=c)
    pl([(-.25, -.2), (-.21, -.09), (-.09, -.03), (.09, -.03), (.21, -.09), (.25, -.2), (.16, -.31), (0, -.37), (-.16, -.31)], '#1f2a4c', f)
    pl([(-.055, -.03), (.055, -.03), (.035, -.33), (-.035, -.33)], '#a3312a', f+.004)
    for s in S:
        pl([(s*.2, -.1), (s*.1, -.045), (s*.13, -.03), (s*.23, -.09)], ORO, f+.005)
        pl([(s*.02, -.02), (s*.075, .03), (s*.07, -.04), (s*.035, -.08)], '#2a3560', f+.006)
        for i in range(4):
            pl([(s*.065-.008, -.1-.055*i), (s*.065+.008, -.1-.055*i), (s*.065+.008, -.115-.055*i), (s*.065-.008, -.115-.055*i)], ORO, f+.007)
    ov = lambda x, z, u, v, m=16: [(x+u*cos(2*pi*i/m), z+v*sin(2*pi*i/m)) for i in range(m)]
    pl(ov(0, .17, .098, .1), '#241a18', f+.002)
    pl([(-.035, .04), (.035, .04), (.03, -.03), (-.03, -.03)], '#c79468', f+.006)
    pl(ov(0, .105, .07, .098), '#d9a679', f+.008)
    pl([(-.075, .17), (-.05, .205), (0, .215), (.06, .2), (.08, .16), (.05, .175), (0, .185), (-.045, .175)], '#241a18', f+.012)
    for s in S:
        pl([(s*.08, .16), (s*.062, .16), (s*.056, .07), (s*.07, .08)], '#241a18', f+.012)
        pl(ov(s*.028, .115, .011, .006, 8), '#201818', f+.012)
        pl([(s*.012, .132), (s*.044, .136), (s*.044, .13), (s*.012, .126)], '#241a18', f+.012)
    pl([(-.004, .112), (.004, .112), (.012, .078), (-.01, .078)], '#c08a60', f+.012)
    pl([(-.02, .055), (.02, .055), (.012, .049), (-.012, .049)], '#a4553f', f+.012)


def arana(p):
    """Lámpara de brazos. El origen es el gancho; cuelga metro y medio."""
    p.tubo(I, [(0, 0, 0), (0, 0, -.8)], .009, 5, color='#7d6537')
    p.torno('liso', (0, 0, -1.42), [(.01, 0), (.05, .04), (.075, .12), (.03, .22), (.03, .34), (.07, .42), (.03, .52), (.02, .62)], 16, color=ORO)
    n = 4 if p.sencilla else 8
    for i in range(n):
        a = 2*pi*i/n
        c, s = cos(a), sin(a)
        if not p.sencilla:
            p.tubo('liso', [(c*r, s*r, -1.2+z) for r, z in ((.03, 0), (.14, -.09), (.28, -.1), (.42, -.02), (.46, .06))], .01, 6, color=ORO)
            p.torno('liso', (c*.46, s*.46, -1.14), [(.014, 0), (.05, .02), (.046, .03), (.014, .03), (.013, .12)], 10, color='#f3efe2')
        p.torno('luz', (c*.46, s*.46, -1.02), [(.006, 0), (.015, .025), (.01, .05), (.001, .08)], 7, color='#ffe2a4')


def canon(p):
    """Cañón de bronce en su cureña. Apunta hacia f positivo."""
    b, c = '#7c7350', '#6b3f26'
    p.torno('metal' if False else 'liso', (0, -.62, .78), [(0, -.13), (.035, -.1), (.05, -.06), (.03, -.02), (.13, 0), (.15, .04), (.135, .1), (.13, .5), (.145, .52), (.125, .56), (.115, .95), (.13, .97), (.11, 1.0), (.09, 1.5), (.125, 1.56), (.13, 1.62), (.075, 1.62), (.07, 1.3)], 24, cabeceo=-86, color=b)
    for s in S:
        p.placa(M, (s*.19-.045, 0, 0), [(-1.5, .08), (-1.32, .1), (-.5, .5), (.12, .56), (.16, .74), (.0, .8), (-.2, .74), (-.62, .7), (-1.5, .24)], .09, giro=90, color=c, bisel=.012)
        if not p.sencilla:
            p.torno('liso', (s*.13, -.02, .77), [(.045, 0), (.045, .12)], 12, ladeo=s*90, color=b)
        # Rueda de rayos.
        r, x = .52, s*.44
        n = 10 if p.sencilla else 24
        p.torno(M, (x-.04, 0, r), [(r-.09, 0), (r, 0), (r, .08), (r-.09, .08), (r-.09, 0)], n, ladeo=90, color=c, tapas=False)
        p.torno(I, (x-.045, 0, r), [(r, 0), (r+.012, 0), (r+.012, .09), (r, .09)], n, ladeo=90, color=SOOT, tapas=False)
        p.torno(M, (x-.1, 0, r), [(.05, 0), (.075, .03), (.09, .1), (.075, .17), (.05, .2)], 14, ladeo=90, color=CAOBA2)
        for i in range(6 if p.sencilla else 12):
            a = 2*pi*i/(6 if p.sencilla else 12)
            p.tubo(M, [(x, .07*cos(a), r+.07*sin(a)), (x, (r-.06)*cos(a), r+(r-.06)*sin(a))], .021, 6, color=c)
    rail(p, I, (-.52, 0, .52), (.52, 0, .52), .06, SOOT, 8)
    for f, z in ((-.5, .58), (-1.38, .16)):
        box(p, M, 0, f, z, .3, .12, .12, c, .01)


def fogon(p):
    """Fogón de adobe con su campana de humo, ollas de barro y leña. La espalda queda en f = 0."""
    w, d = 3.0, .95
    box(p, 'adobe', 0, d/2, .4, w, d, .8, '#c9a07c', .03)
    box(p, 'ladrillo', 0, d/2, .83, w+.08, d+.06, .07, '#a65b3c', .012)
    for i in range(3):
        x = (i-1)*.95
        box(p, 'liso', x, d+.002, .36, .5, .02, .42, '#17120f', 0)
        p.torno('luz', (x, d-.04, .2), [(.0, 0), (.13, .02), (.05, .1), (0, .14)], 8, color='#ff8a3a')
        p.torno('liso', (x, .5, .865), [(.17, 0), (.19, .01), (.17, .02), (.0, .021)], 14, color='#1d1613')
        p.torno('tierra' if False else 'liso', (x, .5, .87), [(.1, 0), (.2, .08), (.23, .2), (.18, .31), (.15, .34), (.19, .38), (.17, .385), (.13, .34)], 18, color=('#8f4a2d', '#2a2320', '#a4583a')[i])
        for s in S:
            p.tubo('liso', [(x+s*.2, .5, 1.13), (x+s*.27, .5, 1.17), (x+s*.24, .5, 1.05)], .016, 6, color=('#8f4a2d', '#2a2320', '#a4583a')[i], fino=True)
    # Campana encalada, ahumada por debajo.
    p.malla(Y, [(-1.6, 0, 1.95), (1.6, 0, 1.95), (1.6, 1.1, 1.95), (-1.6, 1.1, 1.95), (-.5, 0, 3.0), (.5, 0, 3.0), (.5, .5, 3.0), (-.5, .5, 3.0)], [(3, 2, 6, 7), (0, 3, 7, 4), (2, 1, 5, 6)], color='#d8c7ae')
    box(p, M, 0, 1.08, 1.93, 3.3, .1, .14, OSCURO, .01)
    for s in S:
        box(p, M, s*1.6, .54, 1.93, .1, 1.1, .14, OSCURO, .01)
    if p.sencilla:
        return
    for i in range(7):
        x = -1.35+i*.45
        p.tubo(I, [(x, 1.15, 1.92), (x, 1.17, 1.84), (x, 1.15, 1.8)], .006, 5, color=SOOT)
        if i % 2:
            p.torno('liso', (x, 1.15, 1.42), [(.02, .0), (.1, .03), (.11, .12), (.1, .13)], 14, cabeceo=80, color='#7d4a2c')
        else:
            p.tubo(M, [(x, 1.15, 1.8), (x, 1.15, 1.45)], .009, 5, color='#8a5a35')
            p.torno(M, (x, 1.15, 1.38), [(0, 0), (.035, .03), (.03, .08), (0, .09)], 8, color='#8a5a35')
    for i in range(11):
        a = i*.7
        p.tubo(M, [(1.75+.12*(i % 3), .15+.07*(i//3)*0+.05, .07+.12*(i//3)), (1.75+.12*(i % 3)+.03*sin(a), .95, .07+.12*(i//3))], .055, 7, color=('#7b5437', '#8f6644', '#694429')[i % 3])


def escritorio(p):
    """Escritorio de campaña con papeles, tintero y globo."""
    w, d = 1.5, .72
    box(p, M, 0, 0, .75, w, d, .05, CAOBA, .012)
    box(p, 'tela', 0, .02, .778, w-.24, d-.2, .006, '#2f5a45', 0)
    for s in S:
        box(p, M, s*(w/2-.24), 0, .42, .42, d-.08, .6, CAOBA2, .01)
        for i in range(3):
            for q in S:
                panel(p, M, s*(w/2-.24), q*(d/2-.045) if q > 0 else -(d/2-.045)-.02, .23+.19*i, .36, .16, .022, CAOBA)
    if p.sencilla:
        return
    for x, f, g, k in ((-.2, .05, 8, '#f2e8cc'), (.12, .0, -14, '#efe3c0'), (.05, .12, 4, '#f6eed8')):
        box(p, 'tela', x, f, .785, .22, .31, .004, k, 0, giro=g)
        for i in range(6):
            box(p, 'liso', x, f+.1-.035*i, .7885, .15, .005, .001, '#4a3c30', 0, giro=g)
    p.torno('liso', (.42, -.12, .782), [(.05, 0), (.05, .03), (.02, .05), (.022, .07)], 12, color='#2a2f3a')
    p.tubo('liso', [(.42, -.12, .83), (.46, -.14, .97), (.52, -.17, 1.08)], [.002, .012, .003], 5, color='#f6f1e4')
    p.torno(M, (-.52, -.08, .78), [(.1, 0), (.1, .02), (.02, .05), (.02, .14)], 14, color=CAOBA2)
    p.torno('liso', (-.52, -.08, .92), [(.0, 0), (.09, .035), (.14, .1), (.15, .15), (.14, .2), (.09, .265), (0, .3)], 22, color='#5f8794')
    p.tubo('liso', [(-.52+.17*cos(t*pi/9), -.08, 1.07+.17*sin(t*pi/9)) for t in range(-8, 9)], .008, 5, color=ORO)


PARTS = dict(portada=portada, casa=casa, alas=alas, comedor=comedor, barda=barda, fuente=fuente, monumento=monumento, bano=bano, cama=cama, sofa=sofa, silla=silla, velador=velador, mesa=mesa, piano=piano, armario=armario,
             consola=consola, baul=baul, cuadro=cuadro, arana=arana, canon=canon, fogon=fogon, escritorio=escritorio)
