"""Santuario del 20 de Julio: la fachada de ladrillo listado con su porche amarillo, la torre del reloj y su aguja roja, la nave de columnas grises
y capiteles dorados, el mural del altar, el camarín de vidrio con el Niño, la casa del patio, el colegio y los puestos de la plazoleta.

`x` corre a la derecha de quien mira la fachada, `f` hacia la plazoleta y `z` hacia arriba. El origen es el umbral.
Los tramos de la nave son medios: traen el lado derecho y para el izquierdo se voltean.
"""
from math import cos, hypot, pi, sin, sqrt
from random import Random

from albanil import cornisa, faldon, lienzo, marco, tapia, ventana
from barbara import cara_reloj, urna
from barco import barro
from cantera import basamento, corintio, corintio_plano, corrida, gola, porton, rosca
from naves import cirio, en, florero
from sitio import *
import tallas
from tallas import bola, cabeza, mano, talla, tunica
from tallas import tramo as hueso

NAME, PREFIX, PITCH, PESO = 'julio', 'div_', (40, 40), 9_600_000
B, LO, U_, L_, Q_ = 'juego26', 'juego27', 'estuco', 'liso', 'pintada'
LAD, LAD_C, LAD_H, LAD_R = barro('#b9714d'), barro('#d6a47c'), barro('#9a5335'), barro('#a8563d')
GRIS, GRIS_C, GRIS_H = '#b3aa9b', '#cfc7b7', '#8d8577'
CAL_, CREMA_, AMAR, AMAR_C = '#f4f1ea', '#eadfc4', '#eebf4a', '#f8dd8d'
MARMOL, MARMOL_H, GRANITO = '#a3a8ae', '#858a92', '#8d6f60'
ORO, ROJO, NEGRO, PUERTA, CAOBA = '#dcae52', '#c8453a', '#2c2a2b', '#6b2f26', '#8d4a30'
VIDRIO = '#8fa3ad'
MURO, DENTRO, EJE, TR = 10.5, 9.85, 5., 5.6
H = TR/2
ALERO, CIELO, ALTO, CUMBRE = 7.4, 6.6, 12., 14.5


def listado(p, x0, x1, z0, z1, f=0., vanos=(), paso=.66, c=LAD_C, alto=.2, sale=.035):
    """Hileras de ladrillo más claro que resaltan un pelo y se cortan en cada vano."""
    if p.sencilla:
        paso, sale = paso*2, .03
        alto *= 2
    z = z0
    while z+alto <= z1:
        cortes = sorted((x-w/2-.16, x+w/2+.16) for x, b, w, h, *_ in vanos if b-.1 < z+alto and z < b+h+.16)
        a = x0
        for l, r in [*cortes, (x1, x1)]:
            if min(l, x1)-a > .12:
                box(p, B, (a+min(l, x1))/2, f+sale/2-.01, z+alto/2, min(l, x1)-a, sale+.02, alto, c, 0, veta='z')
            a = max(a, r)
        z += paso


def zocalo(p, h, hueco=0.):
    """Banda de concreto al pie, cortada en la puerta para que no quede un sardinel atravesado."""
    if not hueco:
        box(p, K, 0, .05, -.05, 2*h, .15, .9, GRIS_C, 0)
        return
    w = h-hueco/2
    for s in S:
        box(p, K, s*(h-w/2), .05, -.05, w, .15, .9, GRIS_C, 0)
    box(p, K, 0, .0, -.26, hueco, .3, .5, GRIS_C, 0)


def reja(p, x, z, w, h, f, n=3, m=3, c=NEGRO):
    if p.sencilla:
        return
    for i in range(1, n):
        box(p, I, x-w/2+w*i/n, f, z+h/2, .03, .03, h-.03, c, 0)
    for i in range(1, m):
        box(p, I, x, f, z+h*i/m, w-.03, .03, .03, c, 0)


# ------------------------------------------------------------------ frente y torre
def fachada(p):
    """El frente hasta la cornisa del cuerpo bajo: muro con sus aleros de concreto, alas, porche y coro."""
    lados = [(s*8.65, -.1, 1.9, 3.4, True) for s in S]
    centro = (0, -.1, 2.1, 3.4, True)
    tapia(p, B, -MURO, MURO, -.5, ALERO, .5, [*lados, centro], LAD)
    for s in S:
        a, b = sorted((s*7.3, s*MURO))
        listado(p, a, b, .5, 7., 0, [*lados, (s*8.65, 3.95, 1.2, 1.2)])
        x = s*8.65
        rosca(p, x, 0, 1.9, 3.3, 0, .3, .07, LAD_H, False, 14)
        with en(p, x, -.24):
            lienzo(p, M, 0, 0, 1.9, 3.3, True, -.05, PUERTA)
            if not p.sencilla:
                for q in S:
                    porton(p, q*.48, 0, .92, 2.3, 0, PUERTA, 6, 3, 3)
        # Óculo sobre el portón.
        p.torno(K, (x, 0, 4.55), [(.44, 0), (.44, .05), (.58, .09), (.62, 0)], 10 if p.sencilla else 24, cabeceo=90, tapas=False, color=GRIS_C)
        p.torno(V, (x, 0, 4.55), [(.44, .01), (.0, .02)], 10 if p.sencilla else 24, cabeceo=90, color=VIDRIO)
        # Piñón que baja hacia el alero, con su alfajía de concreto.
        p.placa(B, (0, -.5, 0), [(s*3.8, ALERO), (s*MURO, ALERO), (s*MURO, ALERO+.05), (s*3.8, 9.9)][::1 if s > 0 else -1], .5, bisel=0, color=LAD)
        strip(p, K, s*(MURO+.35), ALERO+.1, s*3.7, 10.12, -.18, .95, .26, GRIS, .02)
        strip(p, K, s*(MURO+.2), ALERO-.1, s*3.7, 9.88, .04, .14, .16, GRIS_C, 0)
        # Ala baja.
        q0, q1 = sorted((s*3.85, s*7.2))
        v = [(s*5.55, -.1, 1.1, 2.7, True), (s*5.55, 3.7, .85, .8, False)]
        with en(p, 0, .8):
            tapia(p, B, q0, q1, -.5, 6., .5, v, LAD)
            listado(p, q0, q1, .5, 5.8, 0, v)
            rosca(p, s*5.55, 0, 1.1, 2.6, 0, .24, .06, LAD_H, False, 12)
            lienzo(p, M, s*5.55, 0, 1.1, 2.6, True, -.2, '#8c8a5e')
            lienzo(p, V, s*5.55, 3.7, .85, .8, False, -.2, '#3c4046')
            marco(p, s*5.55, 3.7, .85, .8, False, GRIS_C, K, 0, .1, .05)
        box(p, B, s*6.95, .15, 2.75, .5, .3, 6.5, LAD, 0, veta='z')
        pl = [(3.85, .8), (7.2, .8), (7.2, 0)]
        corrida(p, pl if s > 0 else [(-x, f) for x, f in pl[::-1]], gola(5.85, .5, .36), GRIS)
        box(p, K, s*5.5, .35, 6.38, 3.4, 1., .1, GRIS, 0)
        urna(p, s*6.75, .55, 6.4, .95)
        # Placas de mármol con la memoria de la parroquia.
        if not p.sencilla:
            for z in (1.5, 2.25):
                box(p, K, s*2.9, 1.43, z, .7, .05, .55, '#e6ddca', .01)
    # Cuerpo del medio.
    v = [(0, -.1, 2.1, 3.4, True), *[(s*.5, 5.45, .8, 2.1, False) for s in S]]
    with en(p, 0, 1.4):
        tapia(p, B, -3.9, 3.9, -.5, 8.7, .55, v, LAD)
        listado(p, -3.9, 3.9, .5, 8.5, 0, [(0, -.1, 3.5, 5.2), *v[1:]])
        for s in S:
            ventana(p, s*.5, 5.45, .8, 2.1, False, 0, .24, 2, 4, '#d9d4c6', GRIS_C, .1, .05, False, VIDRIO)
        box(p, K, 0, .06, 5.36, 2.3, .3, .16, GRIS_C, .02)
        box(p, K, 0, .06, 7.68, 2.3, .26, .2, GRIS_C, .02)
    for s in S:
        with en(p, s*3.9, .45, giro=90*s):
            tapia(p, B, -.9, .9, -.5, 8.7, .5, (), LAD)
            listado(p, -.9, .9, 6.5 if p.sencilla else 6.46, 8.5, 0)
        urna(p, s*3.45, 1.0, 9.28, 1.05)
        box(p, U_, s*1.15, .4, 1.6, .2, 1.1, 3.4, CREMA_, 0)
        with en(p, s*1.04, .72, giro=-s*84):
            porton(p, s*-.52, 0, 1.0, 2.7, 0, CAOBA, 7, 3, 4)
    box(p, U_, 0, .35, 3.42, 2.5, 1.2, .14, CREMA_, 0)
    corrida(p, [(-3.9, 0), (-3.9, 1.4), (3.9, 1.4), (3.9, 0)], gola(8.6, .6, .46), GRIS)
    box(p, K, 0, .5, 9.16, 8.2, 2.4, .14, GRIS, 0)
    corrida(p, [(-MURO, 0), (-7.2, 0), (-7.2, .8), (-3.9, .8), (-3.9, 1.4), (-1.75, 1.4)], basamento(-.5, .95, .07), GRIS_C)
    corrida(p, [(1.75, 1.4), (3.9, 1.4), (3.9, .8), (7.2, .8), (7.2, 0), (MURO, 0)], basamento(-.5, .95, .07), GRIS_C)
    # Porche amarillo de dos aguas.
    with en(p, 0, 2.5):
        tapia(p, U_, -1.72, 1.72, -.06, 3.95, 1.08, [(0, -.1, 2.1, 3.3, True)], AMAR)
        rosca(p, 0, 0, 2.1, 3.2, 0, .2, .07, AMAR_C, True, 16)
        for s in S:
            box(p, U_, s*1.4, .03, .35, .66, .1, .8, AMAR_C, .016)
            box(p, U_, s*1.4, .03, 2.1, .6, .08, .14, AMAR_C, .016)
            strip(p, K, s*2.1, 3.72, 0, 5.02, -.48, 1.5, .14, '#4b4a50', .014)
            if not p.sencilla:
                strip(p, K, s*1.86, 3.74, 0, 4.86, .03, .12, .1, AMAR_C, .01)
        p.placa(U_, (0, -1.08, 0), [(-1.72, 3.95), (1.72, 3.95), (0, 4.95)], 1.08, bisel=0, color=AMAR)
        p.torno(L_, (0, 0, 4.25), [(.2, 0), (.2, .04), (.12, .07)], 8 if p.sencilla else 18, cabeceo=90, color=ORO)
    # El muro alto de la nave, detrás de la torre.
    tapia(p, B, -5.5, 5.5, 9., 12.2, .5, [(s*3.7, 10.4, .8, .8, False) for s in S], LAD, f=.04)
    listado(p, -5.5, 5.5, 9.2, 12., .04, [(s*3.7, 10.4, .8, .8, False) for s in S])
    for s in S:
        lienzo(p, V, s*3.7, 10.4, .8, .8, False, -.2, VIDRIO)
        strip(p, K, s*5.95, 12.2, 0, 14.72, -.3, .9, .24, GRIS, .02)
    p.placa(B, (0, -.46, 0), [(-5.5, 12.2), (5.5, 12.2), (0, 14.55)], .5, bisel=0, color=LAD)
    # Por dentro: muro encalado, pilares de la torre y coro con su órgano.
    with en(p, 0, -.74, giro=180):
        tapia(p, U_, -DENTRO, DENTRO, -.05, CIELO, .2, [(0, -.1, 2.1, 3.4, True)], CAL_)
        tapia(p, U_, -EJE, EJE, CIELO, ALTO, .2, (), CAL_)
    for s in S:
        box(p, U_, s*2.2, -3.2, 2.1, .7, .7, 4.3, CAL_, .03)
        box(p, L_, s*2.2, -3.2, .5, .76, .76, 1., GRANITO, .02)
    box(p, U_, 0, -3.2, 4.2, 9.5, 4.9, .34, CAL_, 0)
    with en(p, 0, -5.6, giro=180):
        box(p, U_, 0, -.08, 4.2, 9.5, .2, .5, CAL_, .02)
        box(p, U_, 0, -.06, 5.3, 9.5, .2, .12, CREMA_, .02)
        n = 12 if p.sencilla else 38
        for i in range(n):
            x = -4.6+9.2*i/(n-1)
            if p.sencilla:
                box(p, U_, x, -.06, 4.85, .1, .1, .8, CAL_, 0)
            else:
                p.torno(U_, (x, -.06, 4.44), [(.06, 0), (.045, .1), (.075, .3), (.035, .58), (.06, .74), (.06, .82)], 8, color=CAL_)
        with en(p, 0, -2.3):
            box(p, U_, 0, -.3, 7.6, 4.8, .2, 6.6, CAL_, 0)
            box(p, M, 0, .15, 5.1, 3.6, .7, 1.6, CAOBA, .03)
            for i in range(13 if p.sencilla else 25):
                u = (i-6)/6 if p.sencilla else (i-12)/12
                h = 2.1+1.1*abs(u)+.18*(i % 2)
                p.torno(L_, (u*1.66, .22, 5.9), [(.02, 0), (.065, .22), (.065, h), (.05, h)], 9, color='#d6d0c0')
            for s in S:
                box(p, M, s*1.86, .18, 6.9, .14, .5, 3.6, CAOBA, .02)


def torre(p):
    """Del cuerpo bajo para arriba: celosías, reloj bajo el frontón, pináculos y la aguja roja. Origen en el eje de la torre, a nivel del piso."""
    a, z0, z1 = 2.2, 8.8, 15.6
    for i in range(4):
        corto = i % 2
        with en(p, 0, 0, giro=90*i):
            with en(p, 0, a):
                h = a-(.45 if corto else 0)
                v = [(s*.64, 10.4, .82, 3.3, True) for s in S]
                tapia(p, B, -h, h, z0, z1, .45, v, LAD)
                listado(p, -h, h, 9.5, z1-.2, 0, [*v, (0, 13.95, 1.5, 1.6)])
                for x, z, w, k, _ in v:
                    rosca(p, x, z, w, k, 0, .17, .06, LAD_H, False, 12)
                    lienzo(p, L_, x, z, w, k, True, -.3, '#8f877a')
                    for j in range(5 if p.sencilla else 13):
                        q = k/(5 if p.sencilla else 13)
                        box(p, L_, x, -.12, z+q*(j+.5), w-(.0 if q*(j+.5) < k-.45 else .34), .05, q*.7, '#f4f0e4', 0, cabeceo=-24)
                box(p, K, 0, .05, 10.28, 2.6, .3, .16, GRIS_C, .02)
                # Frontón con el reloj.
                p.placa(B, (0, -.45, 0), [(-a, z1-.02), (a, z1-.02), (0, z1+1.9)], .45, bisel=0, color=LAD)
                cara_reloj(p, 14.85, .66)
                for s in S:
                    strip(p, K, s*(a+.42), z1-.16, 0, z1+2.1, -.12, .95, .24, GRIS, .018)
                    strip(p, K, s*(a+.24), z1-.34, 0, z1+1.84, .05, .16, .14, GRIS_C, 0)
                    box(p, K, s*(a-.14), .05, z1-.5, .6, .24, .5, GRIS_C, .03)
    corrida(p, [(-a, -a), (-a, a), (a, a), (a, -a)], basamento(z0+.3, .5, .14), GRIS_C, cerrada=True)
    for s in S:
        for t in S:
            box(p, K, s*(a+.06), t*(a+.06), z1+.24, .7, .7, .8, GRIS, .03)
            p.torno('estuco', (s*(a+.06), t*(a+.06), z1+.66), [(.2, 0), (.26, .16), (.14, .34), (.2, .5), (.07, .9), (.1, 1.0), (.001, 1.3)], 6 if p.sencilla else 12, color=GRIS_C)
    # Aguja de ocho lados: paños claros y nervios rojos.
    q = z1+.9
    perfil = [(1.95, 0), (1.5, 2.3), (.98, 5.0), (.5, 7.6), (.12, 9.6)]
    p.torno(Q_, (0, 0, q), [(r-.04, z) for r, z in perfil], 16 if p.sencilla else 8, color='#e9ddd0', suave=10, giro=22.5)
    for i in range(8):
        t, u = pi/4*i+pi/8, pi/4*(i+1)+pi/8
        for (r, z), (r1, z2) in zip(perfil, perfil[1:]):
            pts = []
            for g, k in ((r, z+.14), (r1, z2-.1)):
                a0, a1 = (g*cos(t), g*sin(t)), (g*cos(u), g*sin(u))
                w = min(.42, .19/max(.01, hypot(a1[0]-a0[0], a1[1]-a0[1])))
                pts.append([((a0[0]+(a1[0]-a0[0])*v)*1.035, (a0[1]+(a1[1]-a0[1])*v)*1.035, q+k) for v in (w, 1-w)])
            p.malla('estuco', [pts[0][0], pts[0][1], pts[1][1], pts[1][0]], [(0, 1, 2, 3)], color='#f6efe2', suave=10)
    for i in range(8):
        t = pi/4*i+pi/8
        p.tubo(Q_, [((r+.02)*cos(t), (r+.02)*sin(t), q+z) for r, z in perfil], .13, 6, color=ROJO)
    for r, z in ((1.9, .3), (1.5, 2.3), (.98, 5.0), (.5, 7.6)):
        p.torno(Q_, (0, 0, q+z), [(r+.05, -.07), (r+.1, 0), (r+.03, .1)], 16 if p.sencilla else 8, color=ROJO, suave=10, giro=22.5, tapas=False)
    for i in range(4):
        with en(p, 0, 0, giro=90*i):
            with en(p, 0, 1.52, q+1.1):
                box(p, Q_, 0, -.1, .5, .74, .6, 1., '#f0e6da', .02)
                lienzo(p, M, 0, .15, .42, .72, True, .205, '#4a4038')
                for s in S:
                    strip(p, Q_, s*.5, .92, 0, 1.42, 0, .7, .09, ROJO, .01)
                p.placa(Q_, (0, -.3, 0), [(-.37, .98), (.37, .98), (0, 1.34)], .5, bisel=0, color='#f0e6da')
    p.torno(L_, (0, 0, q+9.55), [(.16, 0), (.24, .14), (.2, .3), (.06, .42)], 12, color=ORO)
    box(p, I, 0, 0, q+10.9, .1, .1, 2.1, '#d8d2c4', 0)
    box(p, I, 0, 0, q+11.3, 1.1, .1, .1, '#d8d2c4', 0)


# ------------------------------------------------------------------ nave
def vitral(p, x, z, w, k, otro=False):
    q = (k-.49)/6
    for j, c in enumerate(('#b8433a', '#5f86c4', '#e6c35a', '#2f5fa8', '#3f8f6a', '#d9a441') if otro else ('#2f5fa8', '#d9a441', '#3f8f6a', '#b8433a', '#5f86c4', '#e6c35a')):
        box(p, 'vitral', x, -.17, z+q*(j+.5), w, .01, q-.02, c, 0)
    lienzo(p, 'vitral', x, z, w, k, True, -.18, '#7fa8d8')
    reja(p, x, z, w, k, -.15, 3, 6)
    if not p.sencilla:
        p.torno('vitral', (x, -.16, z+1.5), [(.3, 0), (.3, .015), (.0, .02)], 16, cabeceo=90, color='#f2d98a')
        marco(p, x, z, w, k, True, CREMA_, U_, 0, .09, .03)


def medio(p, puerta=False):
    """Medio tramo del lado derecho: muro de ladrillo y cal, cielo raso de la nave baja, muro alto con sus tres ventanas y los dos tejados."""
    v = [(0, -.1, 2.24, 3.3, False)] if puerta else [(x, 2.05, .98, 2.95, True) for x in (-1.42, 0, 1.42)]
    with en(p, MURO, 0, giro=90):
        tapia(p, B, -H, H, -.5, ALERO, .42, v, LAD)
        listado(p, -H+.3, H-.3, .7, 6.9, 0, [*v, *([(0, 3.6, 1.7, 1.8)] if puerta else [])], .88)
        box(p, B, H, .1, 3.2, .62, .24, 7.4, LAD, 0, veta='z')
        zocalo(p, H, 2.24 if puerta else 0)
        cornisa(p, -H, H, ALERO-.3, .42, .42, GRIS)
        if puerta:
            marco(p, 0, 0, 2.24, 3.2, False, GRIS_C, K, 0, .22, .07)
            p.torno(K, (0, 0, 4.5), [(.5, 0), (.5, .05), (.68, .09), (.72, 0)], 10 if p.sencilla else 24, cabeceo=90, tapas=False, color=GRIS_C)
            p.torno(V, (0, 0, 4.5), [(.5, .01), (.0, .02)], 10 if p.sencilla else 24, cabeceo=90, color=VIDRIO)
        else:
            for x, z, w, k, _ in v:
                rosca(p, x, z, w, k, 0, .19, .05, LAD_H, False, 12)
                lienzo(p, V, x, z, w, k, True, -.26, VIDRIO)
                reja(p, x, z, w, k, -.22, 3, 6)
            box(p, K, 0, .06, 1.97, 4.1, .3, .15, GRIS_C, .02)
    with en(p, DENTRO, 0, giro=-90):
        tapia(p, U_, -H, H, -.05, CIELO, .2, v, CAL_)
        box(p, L_, 0, .02, .62, TR, .04, 1.24, '#dcd6c8', 0) if not puerta else None
        box(p, L_, 0, .03, 1.27, TR, .07, .07, MARMOL_H, 0) if not puerta else None
        if puerta:
            for s in S:
                box(p, L_, s*(H+1.12)/2, .02, .62, H-1.12, .04, 1.24, '#dcd6c8', 0)
            marco(p, 0, 0, 2.24, 3.2, False, CAOBA, M, 0, .16, .05)
            p.torno('vitral', (0, .0, 4.5), [(.52, 0), (.52, .02), (.0, .03)], 10 if p.sencilla else 24, cabeceo=90, color='#d9a441')
            p.torno(U_, (0, 0, 4.5), [(.5, 0), (.5, .05), (.64, .07), (.68, 0)], 10 if p.sencilla else 24, cabeceo=90, tapas=False, color=ORO)
        else:
            for i, (x, z, w, k, _) in enumerate(v):
                # Vitral por franjas de color, con su medallón.
                vitral(p, x, z, w, k, i == 1)
    # Cielo raso de la nave baja, con su recuadro.
    box(p, U_, (EJE+DENTRO)/2, 0, CIELO+.07, DENTRO-EJE+.3, TR, .14, CAL_, 0)
    for x, f, w, d in ((7.45, 2.1, 3.6, .1), (7.45, -2.1, 3.6, .1), (5.7, 0, .1, 4.3), (9.2, 0, .1, 4.3)):
        box(p, U_, x, f, CIELO-.02, w, d, .06, '#dfc98f', 0)
    # Viga de esquinas redondas y muro alto.
    r, n = 1., 3 if p.sencilla else 8
    curva = [(H-.32-r+r*cos(pi/2*i/n), 5.3+r*sin(pi/2*i/n)) for i in range(n+1)]
    with en(p, EJE, 0, giro=90):
        p.placa(U_, (0, -.25, 0), [(-H, 5.0), (-H+.32, 5.0), *[(-x, z) for x, z in curva], *curva[::-1], (H-.32, 5.0), (H, 5.0), (H, CIELO+.2), (-H, CIELO+.2)], .5, bisel=0, color=CAL_)
    altas = [(x, 10.45, .8, .86, False) for x in (-1.5, 0, 1.5)]
    with en(p, EJE-.25, 0, giro=-90):
        tapia(p, U_, -H, H, CIELO+.1, ALTO+.1, .5, altas, CAL_)
        for z, c in ((CIELO+.5, '#dfc98f'), (ALTO-.25, CREMA_)):
            box(p, U_, 0, .03, z, TR, .1, .1, c, 0)
        for x, z, w, k, _ in altas:
            lienzo(p, 'vitral', x, z, w, k, False, -.3, '#e6eef2')
            reja(p, x, z, w, k, -.27, 2, 2, '#cfc9b8')
    with en(p, EJE+.32, 0, giro=90):
        tapia(p, B, -H, H, 9.2, 12.2, .07, altas, LAD)
        listado(p, -H, H, 9.5, 12., 0, altas)
        for x, z, w, k, _ in altas:
            lienzo(p, V, x, z, w, k, False, -.05, VIDRIO)
        cornisa(p, -H, H, 12., .36, .36, GRIS)
    box(p, U_, (EJE-.25)/2, 0, ALTO+.07, EJE-.25, TR, .14, CAL_, 0)
    for x, f, w, d, c in ((3.9, 0, .12, 5., '#dfc98f'), (2., 2.5, 3.8, .12, '#dfc98f'), (2., -2.5, 3.8, .12, '#dfc98f'), (4.45, 0, .2, TR, CREMA_)):
        box(p, U_, x, f, ALTO-.02, w, d, .08, c, 0)
    faldon(p, (5.95, -H, 12.3), (5.95, H, 12.3), (0, H, CUMBRE), (0, -H, CUMBRE), .33, .1, forro=GRIS_H)
    faldon(p, (11., -H, ALERO+.12), (11., H, ALERO+.12), (EJE+.3, H, 9.75), (EJE+.3, -H, 9.75), .33, .1, forro=GRIS_H)


def columna(p):
    """Columna cuadrada de mármol gris con capitel dorado, su compañera del muro alto y la pilastra de la pared. Va en el eje derecho."""
    box(p, L_, 0, 0, .45, .84, .84, .9, GRANITO, .03)
    box(p, L_, 0, 0, .96, .74, .74, .14, '#c9bfae', .03)
    box(p, L_, 0, 0, 2.9, .6, .6, 3.9, MARMOL, .045)
    box(p, L_, 0, 0, 4.62, .68, .68, .1, NEGRO, .02)
    corintio(p, 0, 0, 4.66, .34, .72, ORO)
    box(p, L_, -.42, 0, 8.3, .42, .42, 3.3, MARMOL, .035)
    box(p, L_, -.42, 0, 9.98, .48, .48, .08, NEGRO, .015)
    corintio(p, -.42, 0, 10., .23, .52, ORO, fino=False)
    box(p, U_, -.42, 0, 11.25, .5, .5, 1.5, CAL_, .02)
    # Viga de la nave baja y pilastra contra el muro.
    w = DENTRO-EJE
    box(p, U_, w/2, 0, 6.1, w, .5, 1., CAL_, .03)
    with en(p, w, 0, giro=-90):
        box(p, L_, 0, .1, .45, .76, .3, .9, GRANITO, .02)
        box(p, L_, 0, .1, 2.8, .56, .2, 3.8, MARMOL, .02)
        box(p, L_, 0, .1, 4.7, .62, .24, .08, NEGRO, .01)
        corintio_plano(p, 0, 4.72, .56, .2, .66, ORO, fino=False)


def hojas(p):
    """Portón cerrado de dos hojas para las puertas del costado. Mira a +f."""
    for s in S:
        porton(p, s*.56, 0, 1.1, 3.2, 0, PUERTA, 9, 4, 4)
    with en(p, 0, -.08, giro=180):
        for s in S:
            porton(p, s*.56, 0, 1.1, 3.2, 0, CAOBA, 9, 4, 4)


# ------------------------------------------------------------------ altar
def resucitado(b):
    """Cristo de brazos abiertos, en relieve sobre el mural."""
    tunica(b, [(0, 0, 2.2, .2, .1), (0, 0, 2.0, .32, .15), (0, 0, 1.5, .26, .15), (.02, 0, .9, .32, .17), (.05, 0, .1, .4, .2)], 13, .03)
    cabeza(b, (0, .06, 2.5), .16, barba=True)
    tallas.melena(b, (0, .04, 2.5), .16)
    hueso(b, (0, 0, 2.1), (0, .02, 2.36), .08, .08)
    for s in S:
        hueso(b, (s*.26, 0, 2.02), (s*.62, .06, 2.16), .13, .12)
        hueso(b, (s*.62, .06, 2.16), (s*.98, .14, 2.5), .11, .07)
        mano(b, (s*1.0, .15, 2.53), (s*.5, .2, 1), (0, 1, 0), 1.5)


def testero(p):
    """De la última columna al muro de atrás: gradas, mural de planos grises, cimborrio y los dos pasos al camarín. Nace donde acaban los tramos."""
    f0, fm = -6.8, -5.4
    m = f0/2
    for s in S:
        v = [(x, 2.05, .98, 2.95, True) for x in (-1.5, .1, 1.7)]
        with en(p, s*MURO, m, giro=90*s):
            tapia(p, B, m, -m, -.5, ALERO, .42, v, LAD)
            listado(p, m, -m, .7, 6.9, 0, v, .88)
            cornisa(p, m, -m, ALERO-.3, .42, .42, GRIS)
            box(p, K, 0, .05, -.05, -f0, .14, .9, GRIS_C, 0)
            for x, z, w, k, _ in v:
                rosca(p, x, z, w, k, 0, .19, .05, LAD_H, False, 12)
                lienzo(p, V, x, z, w, k, True, -.26, VIDRIO)
        with en(p, s*DENTRO, m, giro=-90*s):
            u = [(-x, *q) for x, *q in v]
            tapia(p, U_, m, -m, -.05, CIELO, .2, u, CAL_)
            for i, (x, z, w, k, _) in enumerate(u):
                vitral(p, x, z, w, k, i == 1)
        box(p, U_, s*(EJE+DENTRO)/2, m, CIELO+.07, DENTRO-EJE+.3, -f0, .14, CAL_, 0)
        q = [(11., f0-.3, ALERO+.12), (11., 0, ALERO+.12), (EJE+.3, 0, 9.75), (EJE+.3, f0-.3, 9.75)]
        q = q if s > 0 else [(-x, f, z) for x, f, z in (q[1], q[0], q[3], q[2])]
        faldon(p, *q, .33, .1, forro=GRIS_H)
        # Muro entre el presbiterio y el paso.
        box(p, U_, s*5.1, m-.1, 9.3, .5, -f0-.2, 5.8, CAL_, 0)
        box(p, U_, s*5.33, -6.15, 3.3, .24, 1.3, 6.7, CAL_, 0)
        box(p, B, s*5.36, m, 10.7, .1, -f0, 3.1, LAD, 0, veta='z')
        box(p, L_, s*4.98, -2.5, .62, .84, 5.8, 1.34, '#d9d4ca', .03)
        box(p, L_, s*4.98, -2.5, 1.32, .94, 5.8, .1, MARMOL_H, .02)
    pasos = [(s*6.375, -.1, 1.85, 3.1, False) for s in S]
    with en(p, 0, f0, giro=180):
        tapia(p, B, -MURO, MURO, -.5, ALERO, .42, pasos, LAD)
        listado(p, -MURO, MURO, 5.6, 7.2, 0, ())
        p.placa(B, (0, -.42, 0), [(-MURO, ALERO), (MURO, ALERO), (5.3, 9.7), (-5.3, 9.7)], .42, bisel=0, color=LAD)
        tapia(p, B, -5.4, 5.4, 9.6, 12.3, .42, (), LAD)
    with en(p, 0, f0+.64):
        tapia(p, U_, -DENTRO, DENTRO, -.05, CIELO, .2, pasos, CAL_)
    # Muro del mural y lo que lo sigue hacia arriba.
    box(p, U_, 0, fm-.25, 6.2, 10.2, .4, 12.4, CAL_, 0)
    az = Random(20)
    cx, cz = 0., 3.9
    fondo = ('#8b9097', '#7b8088', '#9ba0a6', '#6d727b', '#a9adb2')
    box(p, L_, 0, fm, 3.45, 9.6, .12, 6.1, '#828790', 0)
    n = 9 if p.sencilla else 22
    for i in range(n):
        t, u = 2*pi*i/n+az.uniform(-.04, .04), 2*pi*(i+.82)/n
        tope = lambda g: min(4.75/max(1e-6, abs(cos(g))), (2.55 if sin(g) > 0 else 3.3)/max(1e-6, abs(sin(g))))
        q = [(cx+.95*cos(t), cz+.95*sin(t)), (cx+.95*cos(u), cz+.95*sin(u)), (cx+tope(u)*cos(u), cz+tope(u)*sin(u)), (cx+tope(t)*cos(t), cz+tope(t)*sin(t))]
        p.placa(L_, (0, fm+.05, 0), q, az.choice((.05, .08, .11)), bisel=0, color=fondo[(i*3) % 5])
    for x0, x1, h, c in ((-4.75, -2.2, 1.9, '#5f646d'), (-3.1, -.9, 1.35, '#747a83'), (.8, 3.2, 1.5, '#6a6f78'), (2.3, 4.75, 2.1, '#5b6069')):
        p.placa(L_, (0, fm+.06, 0), [(x0, .46), (x1, .46), ((x0+x1)/2+.3, .46+h)], .16, bisel=0, color=c)
    p.torno(L_, (cx, fm+.06, cz), [(1.02, 0), (1.02, .06), (.9, .09), (.0, .09)], 14 if p.sencilla else 36, cabeceo=90, color='#c9b888')
    with en(p, 0, fm+.3, 1.75, escala=1.12):
        talla(p, 'resucitado', [resucitado], ['#b9b4a6'], L_, .03, 4200, 420)
    # Sagrario a un lado.
    box(p, L_, 2.5, fm+.2, 2.3, .8, .3, .95, '#8a7440', .02)
    box(p, L_, 2.5, fm+.36, 2.3, .56, .05, .7, ORO, .02)
    # Tres gradas a todo el ancho.
    for i in range(3):
        d = .36*(2-i)
        k = 1 if p.sencilla else 7
        for j in range(k):
            w = 9.2/k
            box(p, K, -4.6+w*(j+.5), (fm+d)/2, .075+.15*i, w-(0 if k == 1 else .008), d-fm, .15, ('#dcd6ca', '#d0c9bb', '#e4dfd4')[(i+j) % 3], 0 if p.sencilla else .012)
    # Cimborrio: cuatro muros con ventanas, cornisa quebrada y pirámide.
    z0, z1, a, b = 12.1, 17., 4.9, 3.1
    for i, (d, h) in enumerate(((b, a), (a, b), (b, a), (a, b))):
        v = [(x, 13.7, .78, 2.1, True) for x in ((-2.7, -.9, .9, 2.7) if i % 2 == 0 else (-1.3, 0, 1.3))]
        with en(p, 0, -2.9, giro=90*i):
            with en(p, 0, d):
                w = h-(.4 if i % 2 else 0)
                tapia(p, B, -w, w, z0, z1, .2, v, LAD)
                tapia(p, U_, -w, w, z0-.2, z1, .2, v, CAL_, f=-.2)
                listado(p, -w, w, z0+.3, z1-.2, 0, v)
                for x, z, c, k, _ in v:
                    rosca(p, x, z, c, k, 0, .16, .05, LAD_H, False, 10)
                    lienzo(p, 'vitral', x, z, c, k, True, -.22, '#f0dfae')
                    with en(p, 0, -.3, giro=180):
                        lienzo(p, 'vitral', -x, z, c, k, True, -.02, '#f6e6b4')
                p.placa(B, (0, -.4, 0), [(-1.9, z1), (1.9, z1), (0, z1+1.25)], .4, bisel=0, color=LAD)
                for s in S:
                    strip(p, K, s*2.1, z1-.02, 0, z1+1.42, -.1, .9, .2, GRIS, .016)
    corrida(p, [(-a, -2.9-b), (-a, -2.9+b), (a, -2.9+b), (a, -2.9-b)], gola(z1-.3, .45, .4), GRIS, cerrada=True)
    box(p, U_, 0, -2.9, z1+.06, 2*a, 2*b, .14, GRIS, 0)
    base = [(-2.7, -5.6), (2.7, -5.6), (2.7, -.2), (-2.7, -.2)]
    p.malla(Q_, [(x, f, z1+.1) for x, f in base]+[(0, -2.9, z1+5.2)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], color='#e9ddd0')
    for x, f in base:
        p.tubo(Q_, [(x, f, z1+.1), (0, -2.9, z1+5.25)], .14, 6, color=ROJO)
    box(p, I, 0, -2.9, z1+5.8, .07, .07, 1.3, '#d8d2c4', 0)
    box(p, I, 0, -2.9, z1+6.05, .6, .07, .07, '#d8d2c4', 0)


def altar(p):
    """Mesa de mármol con mantel, flores y cirios."""
    for s in S:
        box(p, K, s*.85, 0, .42, .42, .6, .84, '#d9d4ca', .03)
        florero(p, s*1.75, .1, 0, 1.5, '#f6efe6', 3+s)
        cirio(p, s*1.05, .05, .98, .34, .2)
    box(p, K, 0, 0, .9, 2.6, .84, .14, '#e6e1d8', .025)
    box(p, 'tela', 0, .0, .985, 2.3, .9, .03, '#fbf8f0', .008)
    box(p, 'tela', 0, .44, .74, 2.3, .02, .5, '#fbf8f0', 0)
    box(p, L_, 0, .455, .74, .5, .012, .34, ORO, 0)
    box(p, L_, 0, .05, 1.06, .5, .34, .05, '#b8433a', .01)


def candelabro(p):
    """Araña de cristal de tres ruedos. Origen en el gancho."""
    p.tubo(I, [(0, 0, 0), (0, 0, -1.5)], .018, 5, color=ORO)
    p.torno(L_, (0, 0, -1.6), [(.05, 0), (.13, .08), (.05, .2)], 10, color=ORO)
    for r, z, k in ((.34, -1.72, 8), (.62, -2.05, 12), (.42, -2.42, 9)):
        p.torno(L_, (0, 0, z), [(r, -.03), (r+.03, 0), (r, .03), (r-.03, 0)], 8 if p.sencilla else 24, color=ORO, tapas=False)
        p.torno('luz', (0, 0, z), [(r-.05, -.16), (r-.02, -.02), (r-.2, -.02)], 8 if p.sencilla else 20, color='#fff2d2', tapas=False)
        if p.sencilla:
            continue
        for i in range(k*2):
            t = pi*i/k
            p.torno(V, (r*cos(t), r*sin(t), z-.2), [(.001, 0), (.022, .05), (.008, .16)], 5, color='#f2f6f8')
            if i % 2 == 0:
                p.torno('luz', (r*cos(t), r*sin(t), z+.05), [(.016, 0), (.026, .05), (.001, .13)], 6, color='#ffe6b0')
    p.torno(V, (0, 0, -2.95), [(.001, 0), (.11, .1), (.2, .28), (.3, .46)], 8 if p.sencilla else 18, color='#f2f6f8')


# ------------------------------------------------------------------ camarín
RC = 7.3


def camarin(p):
    """Media rueda de columnas, antepecho de ladrillo y vidrio, con un cuarto de naranja de gajos transparentes encima. Mira hacia atrás del templo."""
    n = 16
    P_ = lambda r, t: (r*cos(t), -r*sin(t))
    for i in range(n):
        t, u = pi*i/n, pi*(i+1)/n
        for r0, r1, z0, z1, m, c in ((RC, RC+.42, -.5, 1.15, B, LAD), (RC-.04, RC+.5, 1.15, 1.27, K, GRIS_C), (RC-.05, RC+.5, 4.2, 4.75, K, GRIS)):
            q = [P_(r1, t), P_(r1, u), P_(r0, u), P_(r0, t)]
            p.malla(m, [(*a, z) for z in (z0, z1) for a in q], [(0, 1, 2, 3)[::-1], (4, 5, 6, 7), *[(j, (j+1) % 4, 4+(j+1) % 4, 4+j) for j in range(4)]], color=c, suave=30)
        x, f = P_(RC+.2, t)
        if i:
            p.torno(K, (x, f, 1.27), [(.2, 0), (.2, .1), (.14, .2), (.13, 2.5), (.2, 2.66), (.24, 2.93)], 8 if p.sencilla else 14, color=GRIS_C)
    # Gajos del domo.
    k, alto = 3 if p.sencilla else 9, 4.1
    for i in range(n):
        t, u = pi*i/n, pi*(i+1)/n
        if i:
            p.tubo(Q_, [(*P_((RC+.24)*cos(pi/2*j/k), t), 4.75+(alto+.04)*sin(pi/2*j/k)) for j in range(k+1)], .06, 6, color='#f0ece2')
    if not p.sencilla:
        for g in (.42, .82):
            p.tubo(Q_, [(*P_((RC+.24)*cos(g), pi*i/32), 4.75+(alto+.04)*sin(g)) for i in range(33)], .035, 5, color='#f0ece2')


def nino_(b):
    tunica(b, [(0, 0, .87, .09, .07), (0, 0, .79, .155, .1), (0, 0, .62, .13, .1), (0, 0, .52, .135, .105), (0, .01, .3, .175, .14), (0, .02, .1, .215, .175)], 11, .016)
    for s in S:
        hueso(b, (s*.12, 0, .8), (s*.245, .03, .945), .056, .068)


def nino_piel(b):
    cabeza(b, (0, .015, 1.01), .098)
    hueso(b, (0, 0, .85), (0, .005, .94), .04, .04)
    for s in S:
        hueso(b, (s*.235, .028, .93), (s*.3, .06, 1.14), .036, .028)
        mano(b, (s*.303, .062, 1.15), (s*.16, .1, 1), (0, 1, 0), .78)
        hueso(b, (s*.062, .02, .14), (s*.066, .03, .03), .036, .032)
        hueso(b, (s*.066, .02, .025), (s*.075, .1, .02), .03, .024)


def nino_pelo(b):
    bola(b, (0, -.014, 1.06), (.104, .104, .082))
    for i in range(15):
        t = pi*(.02+1.96*i/14)+pi/2
        x, f = .096*cos(t), .1*sin(t)-.006
        if f > .07:
            bola(b, (x*.9, f*.86, 1.095), .03)
            continue
        for z in (1.07, 1.01, .955):
            bola(b, (x*(1.04 if z < 1.05 else 1), f*1.02, z), .03)


def nino_cinto(b):
    for i in range(18):
        t, u = 2*pi*i/18, 2*pi*(i+1)/18
        hueso(b, (.138*cos(t), .106*sin(t), .565), (.138*cos(u), .106*sin(u), .565), .012, .012, 6)
    hueso(b, (.03, .11, .56), (.05, .135, .36), .011, .009, 6)


def nino(p):
    """El Niño de túnica rosada y brazos en alto, sobre su nube, con la ráfaga dorada detrás. Un metro con ochenta desde el pedestal hasta las manos."""
    z = 1.5
    for r, a, b, c in ((1.3, 0, .18, '#d9d4ca'), (1.06, .18, .36, '#e6e1d8')):
        p.torno(K, (0, 0, a), [(r, 0), (r, b-a-.03), (r-.03, b-a)], 12 if p.sencilla else 40, color=c)
    box(p, K, 0, 0, .86, .92, .92, 1., '#dcd6ca', .03)
    for i in range(4):
        with en(p, 0, 0, giro=90*i):
            box(p, L_, 0, .465, .86, .6, .02, .7, ORO, .01)
            box(p, K, 0, .475, .86, .5, .02, .6, '#efe9dc', .008)
    box(p, K, 0, 0, 1.42, 1.14, 1.14, .14, '#e6e1d8', .03)
    # Nube y globo.
    p.torno(L_, (0, 0, z-.02), [(.42, 0), (.46, .1), (.34, .3), (.12, .4)], 10 if p.sencilla else 26, color='#6fa6d6')
    az = Random(7)
    for i in range(9 if p.sencilla else 20):
        t = 2*pi*i/(9 if p.sencilla else 20)
        r = az.uniform(.09, .16)
        p.torno(L_, (.4*cos(t), .4*sin(t), z+az.uniform(.0, .12)), [(.001, -r*.8), (r*.8, -r*.5), (r, 0), (r*.75, r*.6), (.001, r*.85)], 12, color=az.choice(('#f4f6f8', '#dfeaf2', '#cfe0ee')), suave=70)
    with en(p, 0, 0, z+.34, escala=1.3):
        talla(p, 'nino', [nino_, nino_piel, nino_pelo, nino_cinto], ['#ea9db6', '#f2c9ab', '#8a5b34', ORO], L_, .011, 9000, 900, 3)
    # Ráfaga.
    k = 12 if p.sencilla else 32
    for i in range(k):
        t = 2*pi*i/k
        r = 1.18 if i % 2 else .92
        c, s = cos(t), sin(t)
        strip(p, L_, .5*c, z+1.25+.5*s, r*c, z+1.25+r*s, -.3, .05, .03, ORO, 0)
    p.torno(L_, (0, -.3, z+1.25), [(.5, -.02), (.54, 0), (.5, .03), (.46, 0)], 12 if p.sencilla else 40, cabeceo=90, tapas=False, color=ORO)
    for s in S:
        for f, q in ((.35, 1), (-.5, .9)):
            florero(p, s*.92, f, .2, 1.3*q, ('#f2b8c8', '#fbf4ea')[f < 0], 5+s)


def velero(p):
    """Gradas de hierro con las veladoras prendidas."""
    for s in S:
        for f in (-.3, .34):
            box(p, I, s*.66, f, .45, .04, .04, .9, NEGRO, 0)
    az = Random(4)
    for j in range(4):
        f, z = .3-.2*j, .6+.13*j
        box(p, I, 0, f, z, 1.4, .18, .03, '#4a4440', 0)
        for i in range(6 if p.sencilla else 12):
            x = -.63+1.26*i/(5 if p.sencilla else 11)
            c = az.choice(('#c8382f', '#c8382f', '#e8e2d2', '#3f6fb0', '#e0a63a'))
            p.torno(L_, (x, f, z+.015), [(.034, 0), (.042, .09)], 7, color=c)
            if az.random() < .8:
                p.torno('luz', (x, f, z+.09), [(.014, 0), (.018, .025), (.001, .075)], 5, color='#ffc46a')


# ------------------------------------------------------------------ casa y colegio
AN = 3.8


def pano(p, v, c=LAD_R):
    """Paño de tres pisos entre dos pilastras, con sus impostas y cornisa."""
    h = AN/2
    tapia(p, B, -h, h, -.5, 11.2, .4, v, c)
    box(p, B, h, .09, 5.4, .55, .2, 11.6, c, 0, veta='z')
    for z in (4.15, 7.7):
        box(p, K, 0, .05, z, AN, .2, .16, LADR_K, 0)
        box(p, B, 0, .03, z+.24, AN, .12, .22, LAD_C, 0, veta='z')
    cornisa(p, -h, h, 10.95, .5, .42, GRIS)
    zocalo(p, h, 1.8 if v[0][1] < 0 else 0)
    box(p, B, 0, -.2, 11.6, AN, .3, .5, c, 0, veta='z')


LADR_K = '#cdb394'
ALTAS = [(0, 4.95, 1.5, 2.2, True), (0, 8.45, 1.4, 1.9, True)]


def vidriera(p, x, z, w, k):
    rosca(p, x, z, w, k, 0, .2, .06, LAD_H, False, 12)
    lienzo(p, V, x, z, w, k, True, -.24, VIDRIO)
    reja(p, x, z, w, k, -.2, 4, 5, '#e2dccb')
    box(p, K, x, .07, z-.07, w+.4, .28, .13, GRIS_C, .014)


def casa(p, cual='ventana'):
    bajo = (0, .85, 1.7, 2.75, True) if cual == 'ventana' else (0, -.1, 1.8, 3.4, True)
    pano(p, [bajo, *ALTAS])
    for x, z, w, k, _ in ALTAS:
        vidriera(p, x, z, w, k)
    x, z, w, k, _ = bajo
    if cual == 'ventana':
        vidriera(p, x, z, w, k)
        return
    rosca(p, 0, 0, w, 3.3, 0, .24, .07, LAD_H, False, 14)
    if cual == 'puerta':
        lienzo(p, M, 0, 0, w, 3.3, True, -.25, '#cdb77a')
        if not p.sencilla:
            for s in S:
                porton(p, s*.45, 0, .86, 2.3, -.24, '#cdb77a', 5, 2, 3)
    else:
        for s in S:
            with en(p, s*.9, -.42, giro=-s*96):
                porton(p, s*-.44, 0, .84, 2.5, 0, '#cdb77a', 5, 2, 3)


def galeria(p, abierta=False):
    """El mismo paño visto desde el patio: arco rebajado, baranda y capiteles de cemento."""
    h = AN/2
    w = 1.9
    v = [(0, -.1, w, 3.3, True)] if abierta else []
    with en(p, 0, -.9):
        tapia(p, B, -h, h, -.1, 11.2, .3, [*v, *([] if abierta else [(0, .9, 1.3, 2.3, True)]), (0, 4.55, 1.3, 2.5, True), ALTAS[1]], LAD_R)
        for x, z, a, k in (*(() if abierta else ((0, .9, 1.3, 2.3),)), (0, 4.55, 1.3, 2.5), (0, 8.45, 1.4, 1.9)):
            lienzo(p, V, x, z, a, k, True, -.2, VIDRIO)
            reja(p, x, z, a, k, -.16, 3, 4, '#e2dccb')
    arco = [(0, -.1, AN-.56, 3.5, True)]
    n = 5 if p.sencilla else 12
    for z0, z1, alto in ((0, 4.1, 2.35), (4.1, 7.7, 2.2)):
        a = h-.28
        curva = [(a*cos(pi*i/n), z0+alto+.95*sin(pi*i/n)) for i in range(n+1)]
        p.placa(B, (0, -.4, 0), [(h, z0+alto), *curva, (-h, z0+alto), (-h, z1), (h, z1)], .4, bisel=0, color=LAD)
        if not p.sencilla:
            q = [((a+.02)*cos(pi*i/n), z0+alto+.97*sin(pi*i/n)) for i in range(n+1)]
            for (x0, c0), (x1, c1) in zip(q, q[1:]):
                strip(p, B, x0, c0+.08, x1, c1+.08, .02, .1, .2, LAD_H, 0)
        box(p, B, h, -.2, z0+(alto-.5)/2, .5, .44, alto-.5, LAD, 0, veta='z')
        box(p, K, h, -.2, z0+.16, .64, .58, .32, '#e2ddd0', .02)
        with en(p, h, -.2, z0+alto-.52):
            p.torno(K, (0, 0, 0), [(.26, 0), (.3, .1), (.27, .22), (.42, .44), (.42, .54)], 8 if p.sencilla else 4, giro=45 if not p.sencilla else 0, color='#e9e4d8', suave=20)
            if not p.sencilla:
                for i in range(4):
                    with en(p, 0, 0, giro=90*i):
                        for s in S:
                            p.torno(K, (s*.2, .26, .36), [(.075, -.03), (.075, .05), (.03, .08)], 10, cabeceo=90, color='#f0ece2')
    box(p, K, 0, -.2, 4.16, AN, .56, .16, '#e2ddd0', 0)
    box(p, K, 0, -.14, 5.12, AN-.5, .16, .1, '#e9e4d8', .01)
    for i in range(5 if p.sencilla else 11):
        x = (-.5+(i+.5)/(5 if p.sencilla else 11))*(AN-.6)
        box(p, K, x, -.14, 4.66, .09, .09, .84, '#e9e4d8', 0)
    box(p, 'tablon', 0, -.65, 4.02, AN, .7, .08, CREMA_, 0)
    box(p, 'tablon', 0, -.65, 7.62, AN, .7, .08, CREMA_, 0)
    tapia(p, B, -h, h, 7.7, 11.2, .4, [ALTAS[1]], LAD_R)
    rosca(p, 0, 8.45, 1.4, 1.9, 0, .2, .06, LAD_H, False, 12)
    box(p, K, 0, .04, 7.74, AN, .2, .14, LADR_K, 0)
    cornisa(p, -h, h, 10.95, .5, .42, GRIS)
    box(p, B, 0, -.2, 11.6, AN, .3, .5, LAD_R, 0, veta='z')


CO = 4.7


def colegio(p):
    """Un módulo del colegio: cuatro pisos de ventanales corridos entre columnas de concreto."""
    h = CO/2
    gris = '#b9b0a0'
    for i in range(4):
        z = 3.15*i
        bajo = i == 0
        y = z+(.35 if bajo else .98)
        box(p, B, 0, -.15, (z+y)/2+.05, CO, .24, y-z, LAD_R if i % 2 else LAD, 0, veta='z')
        box(p, V, 0, -.2, (y+z+2.82)/2, CO-.3, .04, z+2.82-y, '#7f919b', 0)
        for k in range(1, 3 if p.sencilla else 6):
            box(p, I, -h+CO*k/(3 if p.sencilla else 6), -.14, (y+z+2.82)/2, .06, .08, z+2.82-y, '#d8d4c8', 0)
        box(p, I, 0, -.14, z+2.2, CO-.3, .07, .05, '#d8d4c8', 0)
        box(p, I, 0, -.14, y+.03, CO-.3, .12, .06, '#d8d4c8', 0)
        box(p, 'concreto', 0, .0, z+2.98, CO, .46, .34, gris, .012)
    box(p, 'concreto', h, .05, 6.2, .42, .56, 13.2, gris, .016)
    box(p, 'concreto', 0, .1, 12.75, CO, .8, .26, '#a79e8e', .012)


def domo(p):
    """Panal traslúcido que cubre la mitad del patio: hexágonos de acrílico en una malla de metal, sobre su aro."""
    R, z0, alto, l = 9.4, 11.7, 3.4, 1.06 if not p.sencilla else 2.2
    Z = lambda x, f: z0+alto*max(0, 1-(x*x+f*f)/(R*R))
    vistos = set()
    dx, df = l*sqrt(3), l*1.5
    for j in range(-9, 10):
        for i in range(-7, 8):
            cx, cf = dx*(i+(j % 2)/2), df*j
            if hypot(cx, cf) > R-.1:
                continue
            q = []
            for k in range(6):
                t = pi/6+pi/3*k
                x, f = cx+l*cos(t), cf+l*sin(t)
                r = hypot(x, f)
                if r > R:
                    x, f = x*R/r, f*R/r
                q.append((x, f, Z(x, f)))
            for a, b in zip(q, q[1:]+q[:1]):
                clave = tuple(sorted((tuple(round(v, 1) for v in a[:2]), tuple(round(v, 1) for v in b[:2]))))
                if clave in vistos or hypot(a[0]-b[0], a[1]-b[1]) < .05:
                    continue
                vistos.add(clave)
                p.tubo('esmalte', [a, b], .045, 4, color='#e4e6e4')
    p.torno('esmalte', (0, 0, z0-.1), [(R-.05, -.2), (R+.14, -.2), (R+.14, .2), (R-.05, .2)], 18 if p.sencilla else 48, color='#a9b1b6', tapas=False)
    for s in S:
        for t in S:
            box(p, 'esmalte', s*6.6, t*6.6, 5.7, .46, .46, 12.0, '#a9b1b6', .03)
            box(p, 'esmalte', s*6.6, t*6.6, .12, .8, .8, .24, '#6d757b', .02)
        box(p, 'esmalte', 0, s*6.6, 11.45, 13.4, .24, .42, '#a9b1b6', .02)
        box(p, 'esmalte', s*6.6, 0, 11.45, .24, 13.4, .42, '#a9b1b6', .02)


# ------------------------------------------------------------------ plazoleta
def carpa(p):
    """Bóveda de lona blanca sobre parales: ahí se oficia cuando no cabe la gente."""
    w, d, n = 4.5, 4.2, 6 if p.sencilla else 18
    q = [(w*cos(pi*i/n), 3.1+2.1*sin(pi*i/n)) for i in range(n+1)]
    k = 1 if p.sencilla else 8
    pts = [(x, -d+2*d*j/k, z-(.07*sin(pi*((j % 2)))+(.05 if j % 2 else 0))) for j in range(k+1) for x, z in q]
    p.malla(LO, pts, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(k) for i in range(n)], color='#f4f2ec', suave=60)
    p.malla(LO, [(x, f, z-.03) for x, f, z in pts], [tuple(reversed((j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i))) for j in range(k) for i in range(n)], color='#e6e3da', suave=60)
    for f in ((-d, d) if p.sencilla else (-d, 0, d)):
        p.tubo(I, [(x*.99, f, z-.07) for x, z in q], .04, 6, color='#c9ccce')
        for s in S:
            if f or not p.sencilla:
                box(p, I, s*w*.985, f, 1.55, .08, .08, 3.1, '#c9ccce', 0) if f else None
    for s in S:
        p.tubo(I, [(s*w*.985, -d, 3.06), (s*w*.985, d, 3.06)], .035, 5, color='#c9ccce')


def figurita(p, x, f, z, k, c='#ea9db6'):
    """El Niño en yeso pintado, como lo venden."""
    n = 4 if p.sencilla else 9
    p.torno(L_, (x, f, z), [(.05*k, 0), (.05*k, .02*k), (.06*k, .03*k), (.045*k, .14*k), (.026*k, .22*k), (.034*k, .25*k), (.014*k, .285*k)], n, color=c)
    p.torno(L_, (x, f, z+.275*k), [(.001, 0), (.027*k, .016*k), (.031*k, .04*k), (.02*k, .066*k), (.001, .072*k)], n, color='#f2c9ab')
    if p.sencilla:
        return
    p.torno(L_, (x, f-.006*k, z+.31*k), [(.032*k, 0), (.03*k, .024*k), (.001, .043*k)], 8, color='#8a5b34')
    for s in S:
        p.tubo(L_, [(x+s*.026*k, f, z+.24*k), (x+s*.058*k, f+.006*k, z+.285*k), (x+s*.07*k, f+.012*k, z+.36*k)], [.017*k, .013*k, .008*k], 6, color=c if s else c)
        p.torno(L_, (x+s*.072*k, f+.013*k, z+.355*k), [(.001, 0), (.011*k, .012*k), (.001, .03*k)], 6, color='#f2c9ab')
    p.torno(L_, (x, f, z-.001), [(.064*k, 0), (.064*k, .024*k), (.05*k, .034*k)], 9, color='#6fa6d6')


def puesto(p, c0, c1, falda):
    """Mesa con falda, parales y toldo de dos colores."""
    box(p, M, 0, .05, .78, 2.5, .95, .05, '#b98a58', .008)
    for i in range(3 if p.sencilla else 14):
        k = 3 if p.sencilla else 14
        w = 2.5/k
        box(p, 'tela', -1.25+w*(i+.5), .53+(.012 if i % 2 else 0), .42, w+.01, .02, .74, falda, 0)
    for s in S:
        box(p, 'tela', s*1.25, .05, .42, .02, .95, .74, falda, 0)
        box(p, I, s*1.3, .58, 1.1, .035, .035, 2.2, '#9aa0a3', 0)
        box(p, I, s*1.3, -.72, 1.25, .035, .035, 2.5, '#9aa0a3', 0)
    k = 10
    for i in range(k):
        w = 2.9/k
        x = -1.45+w*(i+.5)
        c = c0 if i % 2 else c1
        p.caja(LO, (x, -.05, 2.35), (w, 1.62, .025), color=c, bisel=0, cabeceo=-11)
        p.placa(LO, (0, .74, 0), [(x-w/2, 2.2), (x-w/2, 2.02), (x, 1.95), (x+w/2, 2.02), (x+w/2, 2.2)], .012, bisel=0, color=c)


def ninos(p):
    """Puesto de imágenes: el Niño en todos los tamaños."""
    puesto(p, '#e8e4da', '#c8453a', '#3f6fb0')
    az = Random(11)
    for j, (f, z, k, n) in enumerate(((.36, .81, .72, 11), (.12, .95, .95, 9), (-.14, 1.12, 1.25, 7), (-.38, 1.3, 1.6, 5))):
        if j:
            box(p, M, 0, f, (z+.8)/2, 2.36, .24, z-.8, '#d9c9a8', .006)
        for i in range(n if not p.sencilla else (n+1)//2):
            m = n if not p.sencilla else (n+1)//2
            figurita(p, -1.08+2.16*i/(m-1), f, z, k*az.uniform(.94, 1.05), az.choice(('#ea9db6', '#ea9db6', '#ea9db6', '#f0b6c6', '#e88aa8')))
    for i in range(4 if p.sencilla else 12):
        x = -1.15+2.3*i/(3 if p.sencilla else 11)
        box(p, L_, x, .7, 1.8, .02, .006, .3, az.choice(('#c8453a', '#3f6fb0', '#dcae52', '#7a4a2c')), 0)
        box(p, L_, x, .7, 1.63, .07, .01, .09, az.choice(('#f4f1ea', '#dcae52', '#ea9db6')), 0)


def velas(p):
    """Puesto de velas: veladoras de colores, cirios y velones."""
    puesto(p, '#f0c648', '#3f6fb0', '#b8433a')
    az = Random(5)
    tonos = ('#c8382f', '#f4f1ea', '#e0a63a', '#3f8f6a', '#3f6fb0', '#ea9db6', '#7a4a8c')
    for j, (f, z) in enumerate(((.38, .81), (.2, .88), (.02, .95))):
        if j:
            box(p, M, 0, f, (z+.8)/2, 2.36, .17, z-.8, '#d9c9a8', 0)
        m = 7 if p.sencilla else 19
        for i in range(m):
            p.torno(L_, (-1.1+2.2*i/(m-1), f, z), [(.038, 0), (.046, .1)], 8, color=tonos[(i//2+j) % 7])
            if not p.sencilla:
                p.torno(L_, (-1.1+2.2*i/(m-1), f, z+.08), [(.038, 0), (.001, .03)], 7, color='#f6efdc')
    box(p, M, 0, -.24, .93, 2.36, .28, .26, '#d9c9a8', 0)
    for i in range(6 if p.sencilla else 20):
        x = -1.08+2.16*i/(5 if p.sencilla else 19)
        h = az.uniform(.3, .62)
        p.torno(L_, (x, -.24+az.uniform(-.05, .05), 1.06), [(.028, 0), (.028, h), (.004, h+.01), (.004, h+.04)], 7, color=tonos[i*3 % 7] if i % 3 else '#f4ecd8')
    for i in range(0 if p.sencilla else 9):
        p.tubo(L_, [(-1.0+.25*i, .7, 1.98), (-1.0+.25*i, .71, 1.62)], .014, 6, color=tonos[i % 7])


def estampas(p):
    """Puesto de estampas, camándulas y globos."""
    puesto(p, '#3f8f6a', '#f4f1ea', '#dcae52')
    az = Random(9)
    for i in range(8 if p.sencilla else 24):
        k = 4 if p.sencilla else 8
        x, f = -1.05+2.1*(i % k)/(k-1), .36-.26*(i//k)
        with en(p, x, f, .82):
            p.caja(L_, (0, 0, .1), (.19, .012, .25), color='#dcae52', bisel=0, cabeceo=24)
            p.caja(L_, (0, .008, .1), (.15, .012, .21), color=az.choice(('#9cc4e6', '#f2d9a0', '#cfe0c0')), bisel=0, cabeceo=24)
            if not p.sencilla:
                p.caja(L_, (0, .016, .085), (.06, .012, .12), color='#ea9db6', bisel=0, cabeceo=24)
                p.caja(L_, (0, .0, .165), (.035, .012, .035), color='#f2c9ab', bisel=0, cabeceo=24)
    for i in range(6 if p.sencilla else 18):
        x = -1.15+2.3*i/(5 if p.sencilla else 17)
        c = az.choice(('#7a4a2c', '#f4f1ea', '#3f6fb0', '#c8453a', '#2c2a2b'))
        h = az.uniform(.3, .46)
        p.tubo(L_, [(x-.02, .69, 1.97), (x-.03, .7, 1.97-h*.8), (x, .7, 1.97-h), (x+.03, .7, 1.97-h*.8), (x+.02, .69, 1.97)], .008, 4, color=c)
        box(p, L_, x, .7, 1.97-h-.05, .012, .01, .09, c, 0)
    # Globos amarrados al paral.
    for i in range(5 if p.sencilla else 9):
        t, r = 2*pi*i/9*1.7, .12+.05*(i % 4)
        x, f, z = 1.3+r*1.6*cos(t), -.72+r*1.6*sin(t), 3.1+.17*(i % 5)
        p.torno(L_, (x, f, z), [(.01, -.17), (.09, -.1), (.13, 0), (.1, .1), (.001, .15)], 12, color=('#c8382f', '#f0c648', '#3f6fb0', '#ea9db6', '#3f8f6a')[i % 5], suave=70)
        p.tubo(I, [(x, f, z-.17), (1.3, -.72, 2.48)], .004, 3, color='#f4f1ea', fino=True)


def poste(p):
    """Poste alto de concreto con dos lámparas, como los de la plazoleta."""
    p.torno('concreto', (0, 0, 0), [(.19, 0), (.17, .3), (.09, 8.4)], 6 if p.sencilla else 12, color='#b9b3a6')
    for s in S:
        p.tubo(I, [(0, 0, 8.1), (s*.5, 0, 8.45), (s*1.3, 0, 8.6)], .035, 6, color='#8b949a')
        box(p, I, s*1.5, 0, 8.58, .62, .24, .12, '#8b949a', .03)
        box(p, 'luz', s*1.5, 0, 8.51, .46, .17, .02, '#ffe6b8', 0)


PARTS = dict(fachada=fachada, torre=torre, vano=medio, puerta=lambda p: medio(p, True), columna=columna, hojas=hojas, testero=testero, altar=altar, candelabro=candelabro, camarin=camarin, nino=nino, velero=velero,
             casa=casa, casa_puerta=lambda p: casa(p, 'puerta'), casa_zaguan=lambda p: casa(p, 'zaguan'), galeria=galeria, galeria_zaguan=lambda p: galeria(p, True), colegio=colegio, domo=domo,
             carpa=carpa, ninos=ninos, velas=velas, estampas=estampas, poste=poste)
SIN_PISO = ('fachada', 'torre', 'vano', 'puerta', 'testero', 'camarin', 'candelabro', 'domo', 'casa', 'casa_puerta', 'casa_zaguan', 'galeria', 'galeria_zaguan', 'colegio', 'carpa')
LIMITES = dict(fachada=(46000, 5200), torre=(36000, 4200), vano=(9000, 1900), puerta=(15000, 1500), columna=(9000, 500), hojas=(6000, 700), testero=(46000, 8700), altar=(9000, 1600), candelabro=(9000, 700), camarin=(16000, 2400),
               nino=(42000, 4200), velero=(6000, 1400), casa=(7000, 950), casa_puerta=(7000, 950), casa_zaguan=(7000, 950), galeria=(7000, 1000), galeria_zaguan=(7000, 1000), colegio=(2600, 500), domo=(16000, 1600), carpa=(6000, 400),
               ninos=(26000, 2600), velas=(16000, 2000), estampas=(16000, 2000), poste=(2000, 400))
ALCANCE = dict(fachada=1.1, torre=1., vano=1.1, puerta=1.1, testero=1.1, camarin=.9, casa=.9, casa_puerta=.9, casa_zaguan=.9, galeria=1.1, galeria_zaguan=1.1, colegio=.8)
