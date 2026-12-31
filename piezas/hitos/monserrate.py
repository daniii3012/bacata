"""Santuario de Monserrate: iglesia blanca de una nave ancha con pasillos, pórtico bajo, torre escalonada y casa cural.

El origen es el centro del borde del pórtico, a nivel del piso de la iglesia. La plaza queda 3,06 m más abajo.
"""
from math import acos, cos, hypot, pi, sin, sqrt

from albanil import (ARENISCA, BARROS, CAL, HUESO, SOMBRA, VINO, ZOCALO, caballete, cono, contorno, cornisa, corona, faldon, lienzo, marco,
                     sillares, tapia, ventana)
from sitio import *
from tallas import angel, arrodillado, caido, cargando, doliente, soldado, talla

NAME, PREFIX, PITCH = 'monserrate', 'mon_', (60, 60)
LIMITES = dict(templo=(86000, 13500), torre=(35000, 7000), casa=(42000, 7000), nave=(111000, 18000), paso_a=(26000, 2500), paso_b=(26000, 2500), alta=(52000, 8000), tele=(52000, 8000), vagon=(5000, 2500))
SIN_PISO = ('templo', 'torre', 'casa', 'arana', 'alta', 'tele')
ALCANCE = dict(templo=1.3, torre=1.2, casa=1.1, nave=1.3)
PESO = 18_500_000
PLAZA = -3.06
# Cuerpo alto, pasillos, largo hasta el ábside y vanos.
ALTO, BAJO, FRENTE, FONDO, VANO = 6.3, 9.9, -6.5, -45.3, 4.6
EJES = [FRENTE-.5-VANO*(i+.5) for i in range(8)]
TORRE = (-9.45, -10.15)
U_ = 'panete'


def templo(p):
    # Portal: dos pilares de arenisca bajo una losa de casetones y un tejado que baja hacia la plaza.
    for s in S:
        box(p, K, s*3.5, -.95, .16, 1.62, 1.62, .32, ZOCALO, .03)
        sillares(p, s*3.5, -.95, .32, 1.28, 1.28, 5.8)
        box(p, K, s*3.5, -.95, 6.26, 1.5, 1.5, .28, HUESO, .03)
    box(p, U_, 0, -.42, 6.78, 19.4, .56, .76, CAL, .02)
    box(p, U_, 0, -3.5, 6.72, 19.4, 5.9, .12, HUESO, 0)
    if not p.sencilla:
        for i in range(17):
            box(p, U_, -9.6+1.2*i, -3.55, 6.54, .15, 5.7, .26, HUESO, .008)
        for j in range(5):
            box(p, U_, 0, -1.25-1.2*j, 6.55, 19.2, .15, .24, HUESO, .008)
    # Alas del portal: la izquierda es una galería que mira a la ciudad por tres arcos.
    tapia(p, U_, -14.2, -9.6, 0, 6.9, .45, [(-11.9, .92, 2.3, 3.0)], CAL, 0)
    marco(p, -11.9, .92, 2.3, 3.0, False, ARENISCA, K, 0, .24, .08)
    box(p, K, -11.9, -.2, .86, 2.9, .72, .14, ARENISCA, .02)
    if not p.sencilla:
        for s in S:
            shaft(p, -11.9+s*.42, -.22, .93, .085, 2.16, HUESO, n=14)
        for i in range(3):
            q = [(-11.9+(i-1)*.84+.31*cos(pi*k/10), 3.1+.31*sin(pi*k/10)) for k in range(11)]
            p.placa(K, (0, -.3, 0), [(u, v) for u, v in q]+[(-11.9+(i-1)*.84-.42, 3.1), (-11.9+(i-1)*.84-.42, 3.93), (-11.9+(i-1)*.84+.42, 3.93), (-11.9+(i-1)*.84+.42, 3.1)], .16, bisel=0, color=HUESO)
    p.mover(-14.2, 0, 0, giro=-90)
    arcos = [(-1.35-2.05*i, .95, 1.5, 3.3, True) for i in range(3)]
    tapia(p, U_, -6.5, 0, -3.06, 6.9, .45, arcos)
    for x, z, w, h, _ in arcos:
        marco(p, x, z, w, h, True, HUESO, K, 0, .16, .06)
        box(p, K, x, -.2, z-.06, w+.3, .62, .12, HUESO, .015)
    cornisa(p, -6.5, 0, 6.5, .42, .28, CAL, U_)
    p.mover()
    p.mover(-9.6, 0, 0, giro=90)
    tapia(p, U_, .5, 6.5, 0, 6.7, .3, [(4.6, 0, 1.3, 2.7)])
    p.mover()
    tapia(p, U_, 9.6, 11.7, 0, 6.9, .45)
    p.mover(9.6, 0, 0, giro=-90)
    tapia(p, U_, -6.5, 0, 0, 6.7, .3)
    p.mover()
    p.mover(11.7, 0, 0, giro=90)
    tapia(p, U_, 0, 6.5, -3.06, 6.9, .45)
    cornisa(p, 0, 6.5, 6.5, .42, .28, CAL, U_)
    p.mover()
    for a, b in ((-14.2, -9.6), (9.6, 11.7)):
        box(p, K, (a+b)/2, .02, .42, b-a+.04, .1, .84, ZOCALO, .02)
    cornisa(p, -14.2, 11.7, 6.74, .34, .34, CAL, U_, 0, (1, 1))
    faldon(p, (-14.75, .62, 7.02), (12.25, .62, 7.02), (12.25, FRENTE, 8.5), (-14.75, FRENTE, 8.5))
    box(p, M, -1.25, .5, 6.98, 26.8, .1, .12, VINO, 0)

    # Muro de la entrada.
    p.mover(0, FRENTE)
    puertas = [(0, 0, 2.9, 4.0), (-3.4, 0, .84, 2.75), (3.4, 0, .84, 2.75), (-6.7, 2.0, 1.35, 1.6), (6.7, 2.0, 1.35, 1.6)]
    tapia(p, U_, -ALTO, ALTO, 0, 8.6, .5, puertas[:3])
    for s in S:
        tapia(p, U_, *sorted((s*ALTO, s*9.6)), 0, 7.0, .5, [q for q in puertas[3:] if q[0]*s > 0])
        ventana(p, s*6.7, 2.0, 1.35, 1.6, hojas=2, filas=2)
        if not p.sencilla:
            for i in range(6):
                rail(p, I, (s*6.7-.56+.224*i, .06, 2.02), (s*6.7-.56+.224*i, .06, 3.58), .026, SOMBRA)
            for z in (2.35, 3.25):
                rail(p, I, (s*6.7-.66, .06, z), (s*6.7+.66, .06, z), .026, SOMBRA)
        lienzo(p, M, s*3.4, 0, .84, 2.75, False, -.28, '#5f2f1c')
        for z in (.5, 1.38, 2.26):
            panel(p, M, s*3.4, -.28, z, .62, .74, .05, '#74402a') if not p.sencilla else None
        marco(p, s*3.4, 0, .84, 2.75, False, ARENISCA, K, 0, .2, .07)
        for a, b in ((1.72, 2.76), (4.04, 9.55)):
            box(p, K, s*(a+b)/2, .03, .55, b-a, .1, 1.1, ZOCALO, .018)
            box(p, K, s*(a+b)/2, .045, 1.13, b-a+.02, .13, .09, HUESO, .015)
    marco(p, 0, 0, 2.9, 4.0, False, ARENISCA, K, 0, .32, .12)
    box(p, K, 0, .1, 4.44, 3.9, .3, .16, ARENISCA, .025)
    for s in S:
        # Hojas abiertas hacia adentro.
        p.mover(s*1.42, FRENTE-.5, 0, giro=-s*82)
        box(p, M, -s*.7, 0, 1.98, 1.4, .08, 3.92, '#6a3520', .008)
        if not p.sencilla:
            for z in (.55, 1.65, 2.75, 3.55):
                for x in (.38, 1.02):
                    for g, y in ((1, .04), (-1, -.09)):
                        panel(p, M, -s*x, y, z, .52, .9 if z < 3 else .6, .05, '#7d4529')
            for z in (.2, 2.2, 3.8):
                strip(p, I, -s*.08, z, -s*1.3, z, .055, .07, .012, SOMBRA)
    p.mover(0, FRENTE)
    # Frente alto: remate en ángulo, óculo, cinco luces y su alero.
    luces = [((i-2)*1.62, 9.15, 1.3, 1.95) for i in range(5)]
    tapia(p, U_, -ALTO, ALTO, 8.6, 12.3, .5, luces)
    r, zo = .6, 13.35
    n = 6 if p.sencilla else 18
    for s in S:
        arco = [(s*r*sin(pi*i/n), zo-r*cos(pi*i/n)) for i in range(n+1)]
        p.placa(U_, (0, -.5, 0), [(0, 12.3), *arco, (0, 15.35), (s*ALTO, 12.3)], .5, bisel=0, color=CAL)
    disc(p, V, 0, -.3, zo, r, .02, '#ffffff', 24)
    p.torno(K, (0, .0, zo), [(.58, -.05), (.58, .07), (.63, .1), (.74, .1), (.8, .05), (.8, -.05), (.58, -.05)], 28, cabeceo=90, tapas=False, color=ARENISCA)
    if not p.sencilla:
        for a in (0, 90):
            box(p, I, 0, -.22, zo, 1.2, .04, .05, SOMBRA, 0, ladeo=a)
    for x, z, w, h in luces:
        ventana(p, x, z, w, h, hondo=.4, hojas=3, filas=4, ancho=0, repisa=False, c='#3a2c22')
    for i in range(6):
        sillares(p, (i-2.5)*1.62, -.16, 9.15, .32, .4, 1.95, .5)
    box(p, K, 0, .04, 9.05, 8.5, .5, .2, ARENISCA, .02)
    box(p, K, 0, -.02, 11.2, 8.5, .4, .2, ARENISCA, .02)
    faldon(p, (-4.6, .72, 11.42), (4.6, .72, 11.42), (4.6, -.02, 11.82), (-4.6, -.02, 11.82))
    for i in range(0 if p.sencilla else 9):
        p.moldura(M, ((i-4)*1.05, 0, 11.3), [(0, -.18), (0, .32), (.1, .32), (.66, .1), (.66, 0), (.12, -.02)], .12, color=VINO)
    for s in S:
        faldon(p, (s*(ALTO+.25), .16, 12.24), (0, .16, 15.46), (0, -.62, 15.46), (s*(ALTO+.25), -.62, 12.24), alero=False, canto=.12) if p.sencilla else albardilla(p, (s*(ALTO+.22), 12.26), (0, 15.44), .16, -.62)
    cross(p, 0, -.25, 15.45, 1.5)
    # Hombro que amarra la torre con el frente.
    p.placa(U_, (0, -.6, 0), [(-12.6, 8.2), (-ALTO, 8.2), (-ALTO, 12.1), (-12.6, 10.3)], .6, bisel=0, color=CAL)
    if not p.sencilla:
        albardilla(p, (-12.75, 10.32), (-ALTO, 12.16), .1, -.7)
    p.mover()

    # Cuerpo alto, con una ventana y una bajante en cada vano.
    for s in S:
        p.mover(s*ALTO, 0, 0, giro=90*s)
        a, b = sorted((-s*FRENTE*-1 if s < 0 else -FRENTE, FONDO if s < 0 else -FONDO))
        ejes = [s*-e for e in EJES if s > 0 or e < -13.4]
        lado = [(x, 9.25, .8, 1.5, True) for x in ejes]
        a0 = 13.3 if s < 0 else -FRENTE
        a, b = sorted((s*a0, s*-FONDO))
        tapia(p, U_, a, b, 8.0, 12.3, .5, lado)
        for x, z, w, h, _ in lado:
            ventana(p, x, z, w, h, True, hojas=2, filas=2)
        cornisa(p, a, b, 11.86, .44, .4, CAL, U_)
        for i, x in enumerate(ejes):
            if i % 2 == 0 and not p.sencilla:
                q = x+VANO/2
                if a < q < b:
                    rail(p, I, (q, .1, 8.3), (q, .1, 11.9), .11, VINO, 8)
                    box(p, I, q, .12, 11.95, .26, .2, .2, VINO, .01)
        p.mover()
        # Pasillo: ventanas de arco, contrafuertes delgados y basamento de piedra hacia la ladera.
        p.mover(s*BAJO, 0, 0, giro=90*s)
        vent = [(x, 2.1, 1.05, 2.4, True) for x in ejes]
        cripta = [(x, -2.35, 1.5, 1.7, True) for x in ejes]
        tapia(p, U_, a, b, 0, 6.0, .5, vent)
        tapia(p, U_, a, b, PLAZA, 0, .6, cripta if s < 0 else [], f=.1)
        tapia(p, K, a, b, -9, PLAZA, .7, f=.22, c='#b7a27e')
        cornisa(p, a, b, -.2, .3, .16, HUESO, K, .1)
        for x, z, w, h, _ in vent:
            ventana(p, x, z, w, h, True, hojas=2, filas=3)
        if s < 0:
            for x, z, w, h, _ in cripta:
                ventana(p, x, z, w, h, True, .1, .34, 2, 2, repisa=False)
        for i in range(len(ejes)+1):
            q = ejes[0]+s*(i-.5)*VANO
            if a-.1 <= q <= b+.1:
                q = min(b-.2, max(a+.2, q))
                box(p, U_, q, .07, 2.95, .5, .18, 5.5, CAL, .02)
                box(p, K, q, .13, .42, .62, .3, .84, ZOCALO, .03)
                box(p, U_, q, .18, -1.6, .62, .3, 2.9, CAL, .02)
        for i in range(len(ejes)):
            q = ejes[0]+s*i*VANO
            box(p, K, q, .03, .4, VANO-.66, .1, .8, ZOCALO, .015)
        cornisa(p, a, b, 5.62, .4, .36, CAL, U_)
        p.mover()
        f0 = -13.3 if s < 0 else FRENTE
        e, c = [(s*(BAJO+.5), f0, 6.08), (s*(BAJO+.5), FONDO, 6.08)], [(s*ALTO, FONDO, 8.35), (s*ALTO, f0, 8.35)]
        faldon(p, e[0], e[1], c[0], c[1], semilla=s+1)
        e, c = [(s*(ALTO+.55), FRENTE-.4 if s > 0 else -13.2, 12.24), (s*(ALTO+.55), FONDO-.5, 12.24)], [(0, FONDO+5.6, 15.1), (0, FRENTE-.4, 15.1)]
        if s < 0:
            # La torre se come la esquina del tejado.
            faldon(p, (-ALTO+.02, FRENTE-.4, 12.55), (-ALTO+.02, -13.3, 12.55), (0, -13.3, 15.1), (0, FRENTE-.4, 15.1), alero=False)
            c = [(0, FONDO+5.6, 15.1), (0, -13.2, 15.1)]
        faldon(p, e[0], e[1], c[0], c[1], semilla=s+2)
        # Costado derecho del portal hacia el pasillo.
    p.mover(0, FONDO, 0, giro=180)
    # El muro de atrás se abre a la concha del altar.
    tapia(p, U_, -ALTO, ALTO, 6, 12.3, .5, [(0, 6, 9.0, 5.45, True)])
    cornisa(p, -ALTO, ALTO, 11.86, .44, .4, CAL, U_, 0, (1, 1))
    p.mover()
    faldon(p, (ALTO+.55, FONDO-.5, 12.24), (-ALTO-.55, FONDO-.5, 12.24), (0, FONDO+5.6, 15.1), (0, FONDO+5.6, 15.1))
    caballete(p, (0, FRENTE-.4, 15.16), (0, FONDO+5.6, 15.16))
    for s in S:
        caballete(p, (0, FONDO+5.6, 15.16), (s*(ALTO+.5), FONDO-.45, 12.34))
    # Cabecera: un medio círculo bajo y, encima, un tambor con su ronda de arcos.
    media(p, 0, FONDO, BAJO, -9, PLAZA, 28, K, '#b7a27e', .22)
    media(p, 0, FONDO, BAJO, PLAZA, 6.0, 28, U_, CAL, 0)
    media(p, 0, FONDO, BAJO, -.2, .1, 28, K, HUESO, .2)
    media(p, 0, FONDO, BAJO, 0, .8, 28, K, ZOCALO, .08)
    media(p, 0, FONDO, BAJO, 5.62, 6.02, 28, U_, CAL, .34)
    for i in range(7):
        g = 90+180*(i+.5)/7
        a = g*pi/180
        p.mover(BAJO*sin(a), FONDO+BAJO*cos(a), 0, giro=g)
        ventana(p, 0, 2.1, 1.05, 2.4, True, .06, .1, 2, 3)
    p.mover()
    cono(p, 0, FONDO, BAJO+.6, 5.0, 6.08, 8.75, pi/2, 3*pi/2, cada=36)
    media(p, 0, FONDO-1.2, 5.1, 8.2, 11.3, 24, U_, CAL, 0)
    media(p, 0, FONDO-1.2, 5.1, 10.95, 11.3, 24, U_, CAL, .3)
    for i in range(9):
        g = 90+180*(i+.5)/9
        a = g*pi/180
        p.mover(5.1*sin(a), FONDO-1.2+5.1*cos(a), 0, giro=g)
        ventana(p, 0, 9.0, .95, 1.7, True, .05, .09, 2, 2, repisa=False)
    p.mover()
    cono(p, 0, FONDO-1.2, 5.65, .2, 11.36, 13.0, pi/2, 3*pi/2, cada=28)


def albardilla(p, a, b, f0, f1):
    """Tejas atravesadas sobre el filo inclinado de un muro."""
    largo = hypot(b[0]-a[0], b[1]-a[1])
    n = max(2, round(largo/.25))
    dx, dz = (b[0]-a[0])/largo, (b[1]-a[1])/largo
    if dx < 0:
        a, b, dx, dz = b, a, -dx, -dz
    box(p, T, (a[0]+b[0])/2, (f0+f1)/2, (a[1]+b[1])/2-.02, largo, abs(f0-f1), .1, BARROS[1], 0, ladeo=degrees(atan2(dz, dx))*-1)
    for i in range(n):
        q = (i+.5)*largo/n
        x, z = a[0]+dx*q, a[1]+dz*q
        p.tubo(T, [(x, f0+.05, z+.04), (x, f1-.05, z+.04)], .1, 8, color=BARROS[i*3 % 5])


def media(p, x, f, r, z0, z1, n, m, c, sale):
    """Muro en medio círculo hacia atrás, por fuera."""
    n = n//(2 if p.sencilla else 1)
    q = r+sale
    ang = [pi/2+pi*i/n for i in range(n+1)]
    pts = [(x+q*sin(a), f+q*cos(a), z) for z in (z0, z1) for a in ang]+[(x+(r-.4)*sin(a), f+(r-.4)*cos(a), z) for z in (z0, z1) for a in ang]
    k = n+1
    p.malla(m, pts, [(i, i+1, k+i+1, k+i) for i in range(n)]+[(k+i, k+i+1, 3*k+i+1, 3*k+i) for i in range(n)]+[(i+1, i, 2*k+i, 2*k+i+1) for i in range(n)], color=c, suave=30, corrido=False)


def torre(p):
    """Va metida entre el portal y el pasillo izquierdo. Cinco cuerpos que se encogen, cada uno con su alero de teja."""
    x, f = TORRE

    def cuerpo(lado, z0, z1, vanos, g=.5, bajo=None):
        for i in range(4):
            a = pi*i/2
            p.mover(x+lado/2*sin(a), f+lado/2*cos(a), 0, giro=90*i)
            tapia(p, U_, -lado/2, lado/2-(0 if g >= lado/2 else g), z0, z1, g, vanos, n=20)
            if bajo:
                bajo()
        p.mover()

    m = 3.15
    cuerpo(2*m, PLAZA, 17.2, [])
    for i in (2, 3):
        a = pi*i/2
        p.mover(x+m*sin(a), f+m*cos(a), 0, giro=90*i)
        tapia(p, K, -m-.2, m+.2, -9, PLAZA, .6, f=.22, c='#b7a27e')
        if i == 3:
            for z in (3.2, 9.4):
                ventana(p, 0, z, .8, 1.7, True, .05, .1, 2, 2)
            box(p, K, 0, .03, .4, 2*m, .1, .8, ZOCALO, .015)
        p.mover()

    def campanario():
        for s in S:
            marco(p, s*1.12, 18.2, 1.15, 3.1, True, ARENISCA, K, 0, .15, .07, n=20)
            box(p, K, s*1.12, -.1, 18.12, 1.6, .62, .16, ARENISCA, .02)
            if not p.sencilla:
                for k in range(4):
                    p.torno(K, (s*1.12+(k-1.5)*.27, -.16, 18.2), [(.09, 0), (.055, .08), (.09, .3), (.05, .56), (.085, .66)], 10, color=HUESO)
            box(p, K, s*1.12, -.16, 18.91, 1.14, .2, .1, HUESO, .01)
        cornisa(p, -m, m, 22.35, .6, .42, CAL, U_, 0, (1, 1))
        cornisa(p, -m, m, 17.2, .3, .16, CAL, U_, 0, (1, 1))
    cuerpo(2*m, 17.2, 22.95, [(-1.12, 18.2, 1.15, 3.1, True), (1.12, 18.2, 1.15, 3.1, True)], .5, campanario)
    box(p, U_, x, f, 18.05, 5.4, 5.4, .16, HUESO, 0)
    box(p, U_, x, f, 21.9, 5.6, 5.6, .2, '#8f8676', 0)
    if not p.sencilla:
        for i in range(4):
            a = pi*i/2+pi/4
            u, v = x+1.5*sin(a), f+1.5*cos(a)
            p.torno('liso', (u, v, 19.6), [(.62, 0), (.6, .06), (.5, .2), (.42, .5), (.38, .86), (.26, 1.02), (.0, 1.06)], 20, color='#8c6f3c')
            p.torno('liso', (u, v, 19.62), [(.55, 0), (.46, .2), (.3, .8)], 16, color='#3b2f1c', tapas=False)
            box(p, M, u, v, 20.85, .22, 1.6, .22, '#4a2a1a', .01, giro=45+90*i)
    corona(p, x, f, 22.95, 2.6, m+.72, .75)
    h = 2.65

    def arquitos():
        for i in range(3):
            marco(p, (i-1)*1.3, 24.4, .74, 1.7, True, HUESO, K, 0, .11, .05)
            lienzo(p, 'liso', (i-1)*1.3, 24.4, .74, 1.7, True, -.32, '#1d1a18')
        cornisa(p, -h, h, 26.55, .5, .36, CAL, U_, 0, (1, 1))
    cuerpo(2*h, 23.6, 27.05, [((i-1)*1.3, 24.4, .74, 1.7, True) for i in range(3)], .35, arquitos)
    corona(p, x, f, 27.05, 2.2, h+.6, .6)
    h2 = 2.25

    def cuadritos():
        for s in S:
            marco(p, s*.95, 29.2, .62, .75, False, HUESO, K, 0, .1, .05)
            lienzo(p, 'liso', s*.95, 29.2, .62, .75, False, -.26, '#1d1a18')
        cornisa(p, -h2, h2, 30.7, .46, .34, CAL, U_, 0, (1, 1))
    cuerpo(2*h2, 27.55, 31.16, [(s*.95, 29.2, .62, .75) for s in S], .3, cuadritos)
    corona(p, x, f, 31.16, 1.75, h2+.54, .52)
    h3 = 1.8

    def uno():
        marco(p, 0, 32.1, .74, 1.6, True, HUESO, K, 0, .1, .05)
        lienzo(p, 'liso', 0, 32.1, .74, 1.6, True, -.26, '#1d1a18')
        cornisa(p, -h3, h3, 34.1, .42, .32, CAL, U_, 0, (1, 1))
    cuerpo(2*h3, 31.6, 34.52, [(0, 32.1, .74, 1.6, True)], .3, uno)
    corona(p, x, f, 34.52, 1.3, h3+.46, .4)
    # Aguja de ocho lados, forrada en teja plana.
    p.torno(U_, (x, f, 34.86), [(1.35, 0), (1.35, .5)], 8, giro=22.5, color=CAL, suave=20)
    p.torno(T, (x, f, 35.3), [(1.66, 0), (1.62, .1), (1.02, 1.5), (.52, 2.95), (.14, 4.2)], 8, giro=22.5, color='#8f3d2b', suave=20)
    if not p.sencilla:
        for i in range(8):
            a = pi*i/4+pi/8
            p.tubo(T, [(x+r*cos(a), f+r*sin(a), z) for r, z in ((1.68, 35.32), (1.03, 36.8), (.53, 38.25), (.14, 39.5))], .06, 6, color='#7c3324')
    p.torno('liso', (x, f, 39.45), [(.1, 0), (.24, .12), (.3, .3), (.24, .48), (.08, .6)], 14, color='#a8823f')
    cross(p, x, f, 39.95, 2.9)
    if not p.sencilla:
        for s in S:
            p.torno('liso', (x+s*.86, f, 39.95+2.9*.68), [(.001, -.12), (.11, 0), (.001, .12)], 8, color=SOMBRA)
        rail(p, I, (x+.3, f, 39.6), (x+.3, f, 41.2), .02, SOMBRA)


def casa(p):
    """Casa cural de dos pisos. Origen en la esquina izquierda del frente, a nivel de la plaza."""
    w, d, h = 21, 9.2, 6.7
    frente = [(1.7+2.52*i, z, 1.05, 1.35) for i in range(8) for z in (1.35, 4.35) if not (z < 2 and i in (2, 5))]
    puertas = [(1.7+2.52*i, 0, 1.3, 2.5) for i in (2, 5)]
    caras = [(0, 0, 0, w, frente, puertas), (w, 0, 90, d, [(2.3+2.3*i, z, 1.05, 1.35) for i in range(3) for z in (1.35, 4.35)], []),
             (w, -d, 180, w, [(1.7+2.52*i, z, 1.05, 1.35) for i in range(8) for z in (1.35, 4.35)], []), (0, -d, 270, d, [(2.3+2.3*i, 4.35, 1.05, 1.35) for i in range(3)], [])]
    for x, f, g, largo, vent, pue in caras:
        p.mover(x, f, 0, giro=g)
        tapia(p, U_, 0, largo-.4, 0, h, .4, vent+pue)
        tapia(p, 'piedra', 0, largo, -6, 0, .6, f=.12, c='#b3a184')
        bordes = sorted([0, largo]+[q for x_, _, a, _ in pue for q in (x_-a/2, x_+a/2)])
        for a, b in zip(bordes[::2], bordes[1::2]):
            box(p, 'piedra', (a+b)/2, .06, .5, b-a+(.24 if b == largo else 0), .16, 1.0, '#c2b192', .025)
        for x_, z, a, b in vent:
            ventana(p, x_, z, a, b, False, 0, .2, 2, 3, ancho=0, cm=VINO)
            for s in S:
                box(p, M, x_+s*(a/2+.05), .02, z+b/2, .1, .1, b+.2, VINO, .008)
            box(p, M, x_, .03, z+b+.05, a+.2, .12, .1, VINO, .008)
        for x_, z, a, b in pue:
            marco(p, x_, z, a, b, False, ARENISCA, K, 0, .18, .06)
            lienzo(p, M, x_, 0, a, b, False, -.26, '#5a2a1a')
            if not p.sencilla:
                for s in S:
                    for y in (.55, 1.5, 2.2):
                        panel(p, M, x_+s*.32, -.26, y, .5, .8 if y < 2 else .4, .05, '#74402a')
                faldon(p, (x_-1.1, .9, 2.85), (x_+1.1, .9, 2.85), (x_+1.1, .0, 3.35), (x_-1.1, .0, 3.35))
                for s in S:
                    strip(p, M, x_+s*.92, 2.5, x_+s*.92, 2.9, .42, .1, .8, VINO)
        cornisa(p, 0, largo, h-.34, .34, .3, CAL, U_, 0, (1, 1))
        for i in range(1, int(largo//6)+1):
            if not p.sencilla:
                rail(p, I, (i*6.3-1.0, .1, .1), (i*6.3-1.0, .1, h-.2), .1, VINO, 8)
        p.mover()
    a, b, e, z0, z1 = -.65, w+.65, .65, h+.02, h+2.3
    m = -d/2
    k = d/2+e
    faldon(p, (a, e, z0), (b, e, z0), (b-k, m, z1), (a+k, m, z1))
    faldon(p, (b, -d-e, z0), (a, -d-e, z0), (a+k, m, z1), (b-k, m, z1), semilla=2)
    faldon(p, (b, e, z0), (b, -d-e, z0), (b-k, m, z1), (b-k, m, z1), semilla=3)
    faldon(p, (a, -d-e, z0), (a, e, z0), (a+k, m, z1), (a+k, m, z1), semilla=4)
    caballete(p, (a+k, m, z1+.05), (b-k, m, z1+.05))
    for q, s in ((a, 1), (b, -1)):
        for f in (e, -d-e):
            caballete(p, (q, f, z0+.08), (q+s*k, m, z1+.05))
    box(p, U_, 15, m-1.6, z1+.2, .9, .7, 1.7, CAL, .02)
    box(p, 'ladrillo', 15, m-1.6, z1+1.1, 1.05, .85, .16, '#b5684a', .02)


# ---------------------------------------------------------------- por dentro
ANCHO, ARRANQUE, CLAVE, DENTRO, RASO = 4.5, 6.6, 11.4, 9.32, 5.98
CREMA, NERVIO, CAOBA = '#f0e2b4', '#c79a86', '#6d2c1a'


def ojival(t, luz, alto):
    """Altura de un arco apuntado a la distancia `t` del eje, con media luz `luz` y flecha `alto`."""
    e = max(0., (alto*alto-luz*luz)/(2*luz))
    r = luz+e
    return sqrt(max(0., r*r-(abs(t)+e)**2))


def nave(p):
    flecha = CLAVE-ARRANQUE
    n0, n1 = FRENTE-.5, FRENTE-.5-8*VANO
    # Bóveda de crucería: en cada vano se cruzan un cañón a lo largo y otro a lo ancho.
    filas, cols = (6, 3) if p.sencilla else (16, 7)
    for i in range(8):
        c, pts, caras = EJES[i], [], []
        crucero = []
        for j in range(filas+1):
            t = -1+2*j/filas
            z = ojival(t*VANO/2, VANO/2, flecha)
            lo, hi = 0., ANCHO
            for _ in range(40):
                q = (lo+hi)/2
                if ojival(q, ANCHO, flecha) > z:
                    lo = q
                else:
                    hi = q
            g = (lo+hi)/2
            crucero.append((g, c+t*VANO/2, ARRANQUE+z))
            xs = [-ANCHO]+[g*(-1+2*k/(2*cols)) for k in range(2*cols+1)]+[ANCHO]
            pts += [(x, c+t*VANO/2, ARRANQUE+(z if abs(x) >= g-1e-6 else ojival(x, ANCHO, flecha))) for x in xs]
        m = 2*cols+3
        caras = [(j*m+k, j*m+k+1, (j+1)*m+k+1, (j+1)*m+k) for j in range(filas) for k in range(m-1)]
        p.malla(U_, pts, caras, color=CREMA, suave=34, corrido=False)
        me = p.partes[-1][0]
        if sum(q.normal.z*q.area for q in me.polygons) > 0:
            me.flip_normals()
        if not p.sencilla:
            for s in S:
                sweep(p, [[(s*g+du*.0+s*0, f+du, z-dz) for du, dz in ((-.09, -.02), (-.09, .07), (-.04, .14), (.04, .14), (.09, .07), (.09, -.02))] for g, f, z in crucero], NERVIO, (), U_)
            p.torno(K, (0, c, CLAVE-.3), [(.05, 0), (.2, .03), (.26, .12), (.26, .3)], 14, color=NERVIO)
    perfil = [(-.16, -.05), (-.16, .1), (-.08, .2), (.08, .2), (.16, .1), (.16, -.05)]
    if p.sencilla:
        perfil = [(-.16, -.05), (-.16, .2), (.16, .2), (.16, -.05)]
    k = 6 if p.sencilla else 18
    for i in range(9):
        f = n0-VANO*i
        for s in S:
            arco = [(s*ANCHO*(1-q/k), ARRANQUE+ojival(ANCHO*(1-q/k), ANCHO, flecha)) for q in range(k+1)]
            filas_ = []
            for q, (x, z) in enumerate(arco):
                a, b = arco[max(0, q-1)], arco[min(k, q+1)]
                l = hypot(b[0]-a[0], b[1]-a[1])
                nx, nz = (b[1]-a[1])/l, -(b[0]-a[0])/l
                if nz > 0:
                    nx, nz = -nx, -nz
                if q == k:
                    nx, nz = 0, -1
                filas_.append([(x+nx*h, f+u, z+nz*h) for u, h in perfil])
            sweep(p, filas_, NERVIO, (), U_)
            # Pilastra que baja del nervio hasta el pilar.
            box(p, U_, s*(ANCHO-.08), f, 5.05, .24, .44, 3.1, CREMA, .02)
            box(p, U_, s*(ANCHO-.14), f, 6.52, .4, .6, .16, NERVIO, .03)
            box(p, U_, s*(ANCHO-.14), f, 3.42, .4, .6, .16, NERVIO, .03)
    # Pilares y arcos apuntados hacia los pasillos.
    for s in S:
        p.mover(s*ANCHO, 0, 0, giro=-90*s)
        dentro = lambda f: s*f  # posición a lo largo del muro visto desde la nave
        for i in range(9):
            q = dentro(n0-VANO*i)
            box(p, U_, q, -.42, 1.75, .96, .84, 3.5, CREMA, .03)
            box(p, M, q, -.42, 1.02, 1.08, .96, 2.04, CAOBA, .02)
            if not p.sencilla:
                for z, h in ((.62, .78), (1.5, .72)):
                    panel(p, M, q, .06, z, .78, h, .05, '#80381f')
                box(p, M, q, -.42, 2.08, 1.18, 1.06, .1, '#5a2214', .02)
                box(p, M, q, -.42, .08, 1.18, 1.06, .16, '#4a1c11', .02)
        for i in range(8):
            c = dentro(EJES[i])
            r, zz = (VANO-.96)/2, 3.5
            m = 5 if p.sencilla else 14
            arco = [(c+r*(-1+q/m), zz+ojival(r*(-1+q/m), r, 2.35)) for q in range(2*m+1)]
            a, b = c-VANO/2, c+VANO/2
            # Enjutas: del arco hasta donde arranca la bóveda, y la luneta con su ventana.
            for lado, tr in (((a, arco[:m+1])), ((b, arco[m:]))):
                cont = [(lado, zz)]+tr+[(c, ARRANQUE), (lado, ARRANQUE)] if lado == a else tr+[(lado, zz), (lado, ARRANQUE), (c, ARRANQUE)]
                p.placa(U_, (0, -.84, 0), cont, .84, bisel=0, color=CREMA, suave=20)
            seccion = [(0, -.86), (0, .05), (.06, .09), (.16, .09), (.2, .03), (.2, -.86)] if not p.sencilla else [(0, -.86), (0, .06), (.2, .06), (.2, -.86)]
            filas_ = []
            for q, (x, z) in enumerate(arco):
                u, v = arco[max(0, q-1)], arco[min(2*m, q+1)]
                l = hypot(v[0]-u[0], v[1]-u[1])
                nx, nz = -(v[1]-u[1])/l, (v[0]-u[0])/l
                if q == m:
                    nx, nz = 0, 1
                filas_.append([(x+nx*(t-.01), d, z+nz*(t-.01)) for t, d in seccion])
            sweep(p, filas_, NERVIO, (), U_)
            lz = [(c+VANO/2*(-1+2*q/16), ARRANQUE+ojival(VANO/2*(-1+2*q/16), VANO/2, flecha)) for q in range(17)]
            v = [(c, 8.0, 1.0, 1.9, True)]
            for lado in S:
                mitad = [q for q in lz if (q[0]-c)*lado >= -1e-6]
                hueco = [w for w in contorno(c, 8.0, 1.0, 1.9, True, 0, 12) if (w[0]-c)*lado >= -1e-6]
                if lado < 0:
                    cont = mitad+hueco[::-1]+[(c, 8.0), (c, ARRANQUE)]
                else:
                    cont = mitad[::-1]+hueco+[(c, 8.0), (c, ARRANQUE)]
                p.placa(U_, (0, -.3, 0), cont, .3, bisel=0, color=CREMA, suave=20)
            ventana(p, c, 8.0, 1.0, 1.9, True, 0, .22, 2, 3, c='#3d241a', cm=NERVIO, ancho=.12, sale=.05, vidrio='#ffe9b8')
            if not p.sencilla:
                # Cuadro del viacrucis y lámpara de brazo sobre cada pilar.
                q = dentro(n0-VANO*(i+1))
                box(p, M, q, .23, 5.0, .78, .07, 1.08, '#5c3318', .012)
                box(p, 'liso', q, .27, 5.0, .6, .02, .9, ('#4d4a35', '#5b3c2a', '#3f4a4c', '#574b2c')[i % 4], 0)
                rail(p, I, (q, .1, 4.05), (q, .5, 4.2), .035, '#8b6a33')
                p.torno('luz', (q, .5, 3.92), [(.05, 0), (.13, .1), (.12, .24), (.05, .3)], 10, color='#ffe2ad')
        p.mover()
        # Pasillo: cielo raso, muro de afuera con sus vidrieras y zócalo de madera.
        ini = -13.3 if s < 0 else n0
        box(p, U_, s*(ANCHO+.84+DENTRO)/2, (ini+n1)/2, RASO+.05, DENTRO-ANCHO-.8, ini-n1, .1, CREMA, 0)
        p.mover(s*DENTRO, 0, 0, giro=-90*s)
        ejes = [dentro(e) for e in EJES if s > 0 or e < -13.4]
        a, b = sorted((dentro(ini), dentro(n1)))
        tapia(p, U_, a, b, 0, RASO+.02, .2, [(x, 2.1, 1.05, 2.4, True) for x in ejes], CREMA)
        for x in ejes:
            ventana(p, x, 2.1, 1.05, 2.4, True, 0, .16, 2, 3, c='#3d241a', cm=NERVIO, vidrio='#ffd9a0')
            if not p.sencilla:
                for q in range(6):
                    t = x+(q-2.5)*.7
                    panel(p, M, t, .02, .55, .62, .8, .05, CAOBA)
        box(p, M, (a+b)/2, .02, .52, b-a, .05, 1.04, '#5a2214', 0)
        box(p, M, (a+b)/2, .05, 1.06, b-a, .12, .09, '#4a1c11', .015)
        box(p, U_, (a+b)/2, .05, RASO-.1, b-a, .14, .18, NERVIO, .02)
        p.mover()
    # Contrafrente: la puerta y las cinco luces vistas desde adentro, y el coro.
    # Cuatro centímetros por delante del muro de la fachada, para que no compartan plano.
    p.mover(0, n0-.04, 0, giro=180)
    tapia(p, U_, -DENTRO, DENTRO, 0, RASO+.02, .2, [(0, 0, 2.9, 4.0)], CREMA)
    tapia(p, U_, -ANCHO, ANCHO, RASO+.02, 11.6, .2, [((i-2)*1.62, 9.15, 1.3, 1.95) for i in range(5)], CREMA)
    for i in range(5):
        ventana(p, (i-2)*1.62, 9.15, 1.3, 1.95, False, 0, .16, 3, 4, c='#3a2c22', ancho=.0, repisa=False, vidrio=('#f2c879', '#d98a5c', '#8fb3b8', '#d98a5c', '#f2c879')[i])
    marco(p, 0, 0, 2.9, 4.0, False, NERVIO, K, 0, .22, .06)
    p.mover()
    # La torre cierra el primer tramo del pasillo izquierdo.
    p.mover(-ANCHO-.84, 0, 0, giro=90)
    p.mover()
    p.mover(0, -13.3, 0)
    tapia(p, U_, -DENTRO, -ANCHO-.8, 0, RASO+.02, .2, (), CREMA)
    p.mover()
    p.mover(-ANCHO-.84, 0, 0, giro=90)
    tapia(p, U_, -n0, 13.3, 0, RASO+.02, .15, (), CREMA)
    p.mover()
    p.mover(0, n1, 0)
    for s in S:
        tapia(p, U_, *sorted((s*DENTRO, s*(ANCHO+.4))), 0, RASO+.02, .2, (), CREMA)
    p.mover()
    abside(p, n1)
    altar(p, n1)


def abside(p, f0):
    """Cabecera curva con su concha apuntada."""
    n, k = (10, 3) if p.sencilla else (28, 9)
    r, flecha = ANCHO, CLAVE-ARRANQUE
    ang = [pi/2+pi*i/n for i in range(n+1)]
    aros = [(r, 0), (r, 3.4), (r, ARRANQUE)]+[(r*(1-j/k), ARRANQUE+ojival(r*(1-j/k), r, flecha)) for j in range(1, k+1)]
    pts = [(max(.001, q)*sin(a), f0+max(.001, q)*cos(a), z) for q, z in aros for a in ang]
    m = n+1
    p.malla(U_, pts, [(j*m+i, j*m+i+1, (j+1)*m+i+1, (j+1)*m+i) for j in range(len(aros)-1) for i in range(n)], color=CREMA, suave=40, corrido=False)
    me = p.partes[-1][0]
    if me.polygons[n//2].normal.y > 0:
        me.flip_normals()
    for z, h, e in ((ARRANQUE-.1, .2, .12), (0, 1.1, .05)):
        madera = z == 0
        q = r-e
        pts = [(q*sin(a), f0+q*cos(a), y) for y in (z, z+h) for a in ang]+[(r*sin(a), f0+r*cos(a), z+h) for a in ang]
        p.malla(M if madera else U_, pts, [(i, i+1, m+i+1, m+i) for i in range(n)]+[(m+i, m+i+1, 2*m+i+1, 2*m+i) for i in range(n)], color=CAOBA if madera else NERVIO, suave=30)
        me = p.partes[-1][0]
        if me.polygons[n//2].normal.y > 0:
            me.flip_normals()


def altar(p, f0):
    """Presbiterio: gradas, mesa, retablo de piedra gris con nicho dorado y la cruz de Jerusalén detrás del Señor."""
    gris, claro, oro = '#a9a59d', '#c2beb4', '#c9973e'
    for i in range(3):
        box(p, K, 0, f0+1.55-.38*i-1.6, .085+.17*i, 8.9-.02*i, 4.6-.4*i, .17, '#d8cfbd', .015)
    box(p, 'tela', 0, f0+.2, .52, 2.2, 3.2, .02, '#8e2a24', 0)
    q = f0-3.35
    box(p, K, 0, q, 1.3, 4.3, 1.1, 1.6, gris, .02)
    box(p, K, 0, q+.08, 2.14, 4.7, 1.3, .14, claro, .02)
    for s in S:
        box(p, K, s*1.75, q+.2, 4.0, .62, .6, 3.6, gris, .02)
        box(p, K, s*1.75, q+.25, 2.36, .78, .72, .3, claro, .03)
        box(p, K, s*1.75, q+.25, 5.74, .78, .72, .22, claro, .03)
        if not p.sencilla:
            for k in range(3):
                box(p, K, s*1.75+(k-1)*.17, q+.51, 4.0, .07, .03, 2.9, claro, .008)
    p.mover(0, q)
    cornisa(p, -2.1, 2.1, 5.85, .55, .3, gris, K, .5, (1, 1))
    p.placa(K, (0, -.1, 6.4), [(-2.35, 0), (2.35, 0), (0, .72)], .72, bisel=.01, color=claro)
    box(p, U_, 0, -.38, 4.0, 3.1, .1, 3.8, '#e3b95d', 0)
    for s in S:
        box(p, U_, s*1.42, -.1, 4.0, .08, .6, 3.8, '#c99a42', 0)
    # Cruz potenzada con cuatro crucetas.
    azul = '#27303f'
    for a, b in ((1.5, .24), (.24, 1.5)):
        box(p, 'liso', 0, -.29, 4.45, a, .07, b, azul, .01)
    for s in S:
        box(p, 'liso', s*.72, -.28, 4.45, .16, .08, .6, azul, .01)
        box(p, 'liso', 0, -.28, 4.45+s*.72, .6, .08, .16, azul, .01)
        for t in S:
            box(p, 'liso', s*.44, -.29, 4.45+t*.44, .3, .06, .09, azul, .006)
            box(p, 'liso', s*.44, -.29, 4.45+t*.44, .09, .06, .3, azul, .006)
    # Peana de plata.
    box(p, 'liso', 0, .1, 2.42, 2.0, .7, .42, '#b9b2a2', .03)
    box(p, 'liso', 0, .1, 2.24, 2.2, .84, .08, oro, .02)
    box(p, 'liso', 0, .1, 2.64, 2.14, .8, .06, oro, .02)
    p.mover()
    # Mesa del altar con su mantel, sagrario, cirios, sede y ambón.
    g = f0+.05
    box(p, K, 0, g, .94, 2.5, .9, .86, '#cbbd9f', .02)
    box(p, 'tela', 0, g, 1.4, 2.9, 1.06, .05, '#fbf7ec', .012)
    box(p, 'tela', 0, g+.52, 1.22, 2.7, .015, .34, '#fbf7ec', 0)
    if p.sencilla:
        return
    for i in range(14):
        p.torno('liso', (-1.3+.2*i, g+.53, 1.02), [(.03, 0), (.012, .05), (.02, .08)], 6, color=oro)
    box(p, K, 0, q+.86, .96, 1.1, .56, .94, claro, .02)
    p.torno('liso', (0, q+.86, 1.43), [(.24, 0), (.24, .06), (.21, .08), (.21, .4), (.15, .52), (.03, .58)], 18, color=oro)
    caido(p, .05, q+.14, 2.66, .94)
    for s in S:
        angel(p, s*2.02, q+.78, 2.21, -s, .92)
    for s in S:
        for k in range(3):
            x = s*(.98+.24*k)
            p.torno('liso', (x, q+.62, 2.2), [(.09, 0), (.03, .06), (.025, .34), (.07, .4)], 10, color=oro)
            p.torno('liso', (x, q+.62, 2.6), [(.03, 0), (.028, .5)], 8, color='#f7f0dc')
            p.torno('luz', (x, q+.62, 3.1), [(.012, 0), (.026, .04), (.002, .12)], 6, color='#ffcf7a')
        p.torno('liso', (s*1.9, g+.1, .51), [(.2, 0), (.07, .06), (.05, .5), (.09, .56), (.04, .62), (.04, 1.0), (.12, 1.06)], 14, color=oro)
        p.torno('liso', (s*1.9, g+.1, 1.57), [(.055, 0), (.05, .9)], 10, color='#f7f0dc')
        p.torno('luz', (s*1.9, g+.1, 2.47), [(.015, 0), (.03, .05), (.002, .14)], 6, color='#ffcf7a')
        p.mata((s*2.75, f0-1.7, 1.05), (.42, .36, .45), 130, .17, ['#2f5a2c', '#47743a', '#5f8a45'], '#f6efe6', 34, semilla=s+3)
        p.torno(K, (s*2.75, f0-1.7, .5), [(.2, 0), (.26, .2), (.2, .4), (.24, .5)], 14, color='#d6c8a6')
    box(p, M, 3.1, f0+.35, 1.1, .62, .5, 1.2, CAOBA, .02)
    box(p, M, 3.1, f0+.4, 1.78, .72, .56, .08, '#4a1c11', .01, cabeceo=-22)
    box(p, M, -3.1, f0-.4, 1.0, .8, .7, .9, CAOBA, .03)
    box(p, 'tela', -3.1, f0-.4, 1.48, .7, .6, .1, '#8e2a24', .03)
    box(p, M, -3.1, f0-.74, 1.9, .8, .1, 1.5, CAOBA, .03)
    # Comulgatorio de madera y hierro, abierto en el medio.
    for s in S:
        y = f0+2.45
        box(p, M, s*2.75, y, .94, 3.3, .2, .1, CAOBA, .02)
        box(p, M, s*2.75, y, .08, 3.3, .24, .16, CAOBA, .02)
        for x in (1.12, 2.75, 4.35):
            box(p, M, s*x, y, .5, .14, .2, .84, CAOBA, .015)
        for i in range(22):
            x = s*(1.26+.14*i)
            rail(p, I, (x, y, .15), (x, y, .9), .022, SOMBRA)
            if i % 2 == 0:
                p.torno(I, (x+s*.07, y, .55), [(.045, -.008), (.045, .008)], 10, cabeceo=90, color=oro)


# ---------------------------------------------------------------- lo que va suelto
def banca(p):
    """Banca de 3,3 m con reclinatorio. Mira hacia el altar, que queda en f negativo."""
    w, c, d = 3.3, '#7a3d20', '#5e2b16'
    for s in S:
        x = s*(w/2-.03)
        box(p, M, x, .0, .24, .06, .46, .48, d, .01)
        box(p, M, x, .2, .62, .06, .09, .62, d, .012, cabeceo=8)
        box(p, M, x, .03, .66, .07, .5, .05, c, .012)
        if not p.sencilla:
            box(p, M, x, -.19, .57, .06, .07, .18, d, .012)
    box(p, M, 0, -.02, .46, w-.08, .42, .04, c, .012)
    box(p, M, 0, .215, .72, w-.08, .03, .36, c, .01, cabeceo=8)
    box(p, M, 0, .25, .93, w, .1, .045, d, .014)
    box(p, M, 0, .42, .2, w-.3, .16, .05, d, .012)
    if not p.sencilla:
        box(p, 'tela', 0, .42, .245, w-.34, .15, .04, '#7d2a24', .014)
        for s in S:
            box(p, M, s*(w/2-.3), .34, .12, .05, .2, .05, d, .008)
        for i in range(3):
            box(p, M, (i-1)*1.05, .232, .72, .92, .012, .22, d, .006, cabeceo=8)


def arana(p):
    """Araña de cristal. El origen es el gancho; cuelga 3,4 m."""
    oro, cristal = '#c79a45', '#f3efe2'
    p.tubo(I, [(0, 0, 0), (0, 0, -2.1)], .014, 5, color='#7d6537')
    p.torno('liso', (0, 0, -3.42), [(.01, 0), (.07, .05), (.11, .16), (.05, .3), (.04, .55), (.12, .7), (.05, .86), (.035, 1.1), (.09, 1.2), (.03, 1.32)], 16, color=oro)
    for n, r, z, k in ((10, .82, -2.98, 1.), (6, .46, -2.45, .8)):
        n = n//2 if p.sencilla else n
        for i in range(n):
            a = 2*pi*i/n
            c, s = cos(a), sin(a)
            if not p.sencilla:
                p.tubo('liso', [(c*r*q, s*r*q, z+h*k) for q, h in ((.05, .02), (.16, -.06), (.3, -.125), (.46, -.155), (.62, -.15), (.77, -.11), (.9, -.04), (.97, .02), (1, .08))], .011, 5, color=oro)
                p.torno('liso', (c*r, s*r, z+.07*k), [(.02, 0), (.075, .025), (.07, .035), (.02, .03), (.016, .13)], 10, color=cristal)
            p.torno('luz', (c*r, s*r, z+.2*k), [(.01, 0), (.021, .03), (.014, .065), (.002, .1)], 7, color='#ffe2a4')
        if not p.sencilla:
            for i in range(n*3):
                a = 2*pi*(i+.5)/(n*3)
                q = r*(.94+.05*cos(3*a*n))
                for j in range(3):
                    p.torno('liso', (q*cos(a), q*sin(a), z-.12*k-.075*j), [(.002, 0), (.017, .022), (.002, .06)], 5, color=cristal)
            for i in range(n):
                a, b = 2*pi*i/n, 2*pi*(i+1)/n
                pts = [(r*cos(a+(b-a)*t/6)*(1-.05*sin(pi*t/6)), r*sin(a+(b-a)*t/6)*(1-.05*sin(pi*t/6)), z+.06*k-.16*k*sin(pi*t/6)) for t in range(7)]
                p.tubo('liso', pts, .01, 4, color=cristal)


def farola(p):
    """Poste de hierro del camino, con cuatro faroles en cruz y uno en la punta."""
    n = '#23262a'
    p.torno(I, (0, 0, 0), [(.26, 0), (.26, .06), (.2, .1), (.19, .42), (.13, .5), (.1, .62), (.075, .7), (.066, 2.6), (.09, 2.66), (.055, 2.74), (.045, 3.7), (.075, 3.76), (.03, 3.84)], 14, color=n)
    lugares_ = [(0, 0, 3.84)]
    for i in range(4):
        a = pi*i/2
        c, s = cos(a), sin(a)
        p.tubo(I, [(c*.04, s*.04, 2.86), (c*.2, s*.2, 2.78), (c*.4, s*.4, 2.84), (c*.5, s*.5, 3.02)], .021, 7, color=n)
        if not p.sencilla:
            p.tubo(I, [(c*.06, s*.06, 3.12), (c*.2, s*.2, 3.1), (c*.26, s*.26, 2.98), (c*.18, s*.18, 2.9), (c*.12, s*.12, 2.97)], .013, 6, color=n)
        lugares_.append((c*.5, s*.5, 3.02))
    for x, f, z in lugares_:
        p.torno(I, (x, f, z), [(.03, 0), (.1, .03), (.1, .055)], 6, color=n)
        p.torno('luz', (x, f, z+.055), [(.085, 0), (.13, .27)], 6, tapas=False, color='#ffe7b0')
        p.torno(I, (x, f, z+.32), [(.165, 0), (.15, .03), (.06, .13), (.035, .16), (.045, .19), (.0, .24)], 6, color=n)
        if not p.sencilla:
            for k in range(6):
                a = pi*k/3
                p.tubo(I, [(x+.09*cos(a), f+.09*sin(a), z+.05), (x+.135*cos(a), f+.135*sin(a), z+.33)], .008, 4, color=n)


def baranda(p):
    """Tramo de dos metros de la baranda roja del camino. Va de -1 a 1."""
    r = '#8e2f22'
    for x in (-1,):
        box(p, I, x, 0, .56, .07, .07, 1.12, r, .008)
        p.torno(I, (x, 0, 1.12), [(.03, 0), (.055, .05), (.03, .1), (.0, .12)], 8, color=r)
    for z, a in ((1.02, .05), (.16, .04)):
        box(p, I, 0, 0, z, 2, .045, a, r, .006)
    for i in range(1, 6 if p.sencilla else 14):
        x = -1+2*i/(6 if p.sencilla else 14)
        box(p, I, x, 0, .58, .022, .022, .84, r, 0)
    if not p.sencilla:
        for i in range(7):
            x = -1+2*(i+.5)/7
            p.tubo(I, [(x+.07*cos(2*pi*k/10), 0, .82+.07*sin(2*pi*k/10)) for k in range(10)], .009, 4, color=r, cerrado=True)


def bandera(franjas, nombre):
    def hacer(p):
        """Asta de nueve metros con la tela al viento. Las franjas van de arriba abajo."""
        p.torno(I, (0, 0, 0), [(.12, 0), (.12, .3), (.055, .36), (.045, 5), (.03, 9)], 10, color='#d8d8d2')
        p.torno('liso', (0, 0, 9), [(.02, 0), (.08, .07), (.02, .15)], 10, color='#c79a45')
        w, h, n, m = 2.7, 1.8, 8 if p.sencilla else 22, 2 if p.sencilla else 4
        y = lambda u: .2*u*sin(2*pi*u*1.35+.6)+.05*sin(9*u)
        cae = lambda u: -.16*u*u+.05*sin(2*pi*u)*u
        z0 = 8.75
        total = sum(q for _, q in franjas)
        arriba = 0.
        for c, q in franjas:
            for lado in S:
                pts, caras = [], []
                for i in range(n+1):
                    u = i/n
                    for j in range(m+1):
                        v = (arriba+q*j/m)/total
                        pts.append((.05+w*u*.94, y(u)*(1+.3*v)+lado*.004, z0-h*v+cae(u)))
                k = m+1
                caras = [(i*k+j, i*k+j+1, (i+1)*k+j+1, (i+1)*k+j) for i in range(n) for j in range(m)]
                p.malla('tela', pts, caras, color=c, suave=80)
                me = p.partes[-1][0]
                if (sum(t.normal.y*t.area for t in me.polygons) < 0) != (lado > 0):
                    me.flip_normals()
            arriba += q
    hacer.__name__ = nombre
    return hacer


def peana(p, n):
    """Pedestal de piedra de una estación del viacrucis."""
    box(p, 'piedra', 0, 0, .12, 2.3, 1.5, .24, '#b8ab92', .03)
    box(p, K, 0, 0, .66, 1.95, 1.18, .86, '#cfc4ac', .025)
    box(p, K, 0, 0, 1.14, 2.12, 1.34, .12, '#ddd3bd', .03)
    box(p, 'liso', 0, .6, .7, .62, .03, .4, '#6b5a35', .008)
    if not p.sencilla:
        for i in range(n):
            box(p, 'liso', (i-(n-1)/2)*.1, .62, .7, .034, .012, .24, '#d9b765', .003)


def cruz_talla(p, a, b, brazo, c):
    """Cruz de tabla de `a` a `b`, con el travesaño a un cuarto de la punta alta."""
    p.tubo(K, [a, b], .085, 4, color=c)
    q = tuple(i+(j-i)*.74 for i, j in zip(a, b))
    p.tubo(K, [tuple(u-v for u, v in zip(q, brazo)), tuple(u+v for u, v in zip(q, brazo))], .08, 4, color=c)


def paso_a(p):
    peana(p, 2)
    p.mover(0, 0, 1.2)
    c = '#ece7dc'
    talla(p, 'carga', [lambda b: cargando(b), lambda b: soldado(b, -.72, -.2)], c, K, grano=.0125, caras=13500, lejos=800, suave=1)
    cruz_talla(p, (-.92, .12, .12), (.72, -.04, 1.72), (.0, .5, .0), '#ddd5c4')
    p.mover()


def paso_b(p):
    peana(p, 3)
    p.mover(0, 0, 1.2)
    c = '#ece7dc'
    talla(p, 'tierra', [lambda b: arrodillado(b, -.1, .1), lambda b: doliente(b, .72, -.24, 1)], c, K, grano=.0125, caras=13500, lejos=800, suave=1)
    cruz_talla(p, (-.98, .1, .16), (.58, -.08, 1.36), (.0, .46, .0), '#ddd5c4')
    p.mover()


COLOMBIA = [('#f3c61d', 2), ('#1c3f94', 1), ('#c1272d', 1)]
BOGOTA = [('#f3c61d', 1), ('#c1272d', 1)]
# ---------------------------------------------------------------- estaciones de la cima
ANDEN = dict(n=37, alza=.15, huella=.338, x=-3.5)


def baranda_recta(p, a, b, c='#8e2f22', alto=1.0):
    """Baranda de hierro entre dos puntos del piso, también cuesta abajo."""
    (x0, f0, z0), (x1, f1, z1) = a, b
    largo = hypot(x1-x0, f1-f0)
    n = max(1, round(largo/(1.6 if p.sencilla else .16)))
    for h, r in ((alto, .032), (.12, .02)):
        rail(p, I, (x0, f0, z0+h), (x1, f1, z1+h), r, c)
    for i in range(n+1):
        k = i/n
        poste = i % 10 == 0 or i == n
        q = (x0+(x1-x0)*k, f0+(f1-f0)*k, z0+(z1-z0)*k)
        rail(p, I, (q[0], q[1], q[2]+(-.05 if poste else .12)), (q[0], q[1], q[2]+alto+(.06 if poste else 0)), .03 if poste else .011, c)


def tejado(p, x0, x1, f0, f1, z, sube, vuelo=.55, semilla=1):
    """Dos aguas con la cumbrera a lo largo de x."""
    m, k = (f0+f1)/2, vuelo*sube/((f1-f0)/2)
    faldon(p, (x0, f1+vuelo, z-k), (x1, f1+vuelo, z-k), (x1, m, z+sube), (x0, m, z+sube), semilla=semilla)
    faldon(p, (x1, f0-vuelo, z-k), (x0, f0-vuelo, z-k), (x0, m, z+sube), (x1, m, z+sube), semilla=semilla+1)
    caballete(p, (x0, m, z+sube+.05), (x1, m, z+sube+.05))


def alta(p):
    """Estación alta del funicular. El origen es la esquina de arriba, a nivel del descanso; la vía baja hacia -x y el andén la sigue en escalera."""
    L, A, corte = 16.5, 11, 8.4
    cuerpos = [(0, corte, 5.2), (corte, L, 2.7)]
    ven = [(5.6, .9), (9.9, -1.3), (12.4, -2.4), (14.8, -3.4)]
    for lado in (0, 1):
        # `u` corre por el muro visto desde afuera.
        if lado:
            p.mover(-L, A, 0)
            u = lambda q: L-q
        else:
            p.mover(0, 0, 0, giro=180)
            u = lambda q: q
        for a, b, alto in cuerpos:
            v = [(u(q), z, 1.25, 2.5, True) for q, z in ven if a < q < b]
            if not lado and a == 0:
                v.append((u(2.2), 0, 1.9, 2.7))
            if lado and a == 0:
                v.append((u(2.2), .9, 1.25, 2.5, True))
            x0, x1 = sorted((u(a), u(b)))
            tapia(p, U_, x0, x1, -7.4, alto, .4, v)
            cornisa(p, x0, x1, alto-.36, .36, .3, CAL, U_)
            for x, z, w, h, *arco in v:
                if arco:
                    ventana(p, x, z, w, h, True, 0, .2, 2, 3, c=VINO)
                else:
                    marco(p, x, z, w, h, False, ARENISCA, K, 0, .2, .08)
        tapia(p, K, 0, L, -12, -7.4, .5, f=.12, c='#b7a27e')
        for q in (.25, corte, L-.25):
            alto = 4.86 if q <= corte else 2.36
            box(p, U_, u(q), .07, (alto-7.4)/2, .5, .18, alto+7.4, CAL, .02)
        if not lado:
            # Alero de teja sobre la puerta.
            faldon(p, (u(2.2)-1.5, 1.2, 2.95), (u(2.2)+1.5, 1.2, 2.95), (u(2.2)+1.5, 0, 3.6), (u(2.2)-1.5, 0, 3.6))
            for s in S:
                strip(p, M, u(2.2)+s*1.25, 2.4, u(2.2)+s*1.25, 3.0, .5, .1, 1.0, VINO)
        p.mover()
    p.mover(0, A, 0, giro=90)
    tapia(p, U_, 0, A, -3, 5.2, .4, [])
    p.placa(U_, (0, -.4, 0), [(0, 5.2), (A, 5.2), (A/2, 7.75)], .4, bisel=0, color=CAL)
    p.mover()
    # Boca de la vía, hacia la ciudad.
    p.mover(-L, 0, 0, giro=-90)
    boca = [(7, -7.3, 4.3, 6.3, True), (2.7, -4.4, 1.5, 3.2, True)]
    tapia(p, U_, 0, A, -7.4, 2.7, .5, boca)
    tapia(p, K, 0, A, -12, -7.4, .6, f=.12, c='#b7a27e')
    p.placa(U_, (0, -.5, 0), [(0, 2.7), (A, 2.7), (A/2, 5.25)], .5, bisel=0, color=CAL)
    marco(p, *boca[0], ARENISCA, K, 0, .36, .12)
    marco(p, *boca[1], ARENISCA, K, 0, .2, .08)
    cornisa(p, 0, A, 2.34, .36, .3, CAL, U_, 0, (1, 1))
    p.torno(K, (A/2, .0, 3.75), [(.42, -.05), (.42, .07), (.46, .1), (.56, .1), (.6, .05), (.6, -.05), (.42, -.05)], 24, cabeceo=90, tapas=False, color=ARENISCA)
    disc(p, V, A/2, .02, 3.75, .42, .02, '#ffffff', 20)
    p.mover()
    baranda_recta(p, (-L+.1, 1.95, -4.4), (-L+.1, 3.45, -4.4))
    # Remate del cuerpo alto sobre el techo del bajo.
    p.mover(-corte, 0, 0, giro=-90)
    tapia(p, U_, 0, A, 2.7, 5.2, .4, [])
    p.placa(U_, (0, -.4, 0), [(0, 5.2), (A, 5.2), (A/2, 7.75)], .4, bisel=0, color=CAL)
    p.mover()
    tejado(p, -corte-.4, .4, 0, A, 5.2, 2.6)
    tejado(p, -L-.45, -corte+.02, 0, A, 2.7, 2.6, semilla=5)
    # Cerchas de madera a la vista.
    for x, z in ((-2.6, 5.15), (-5.6, 5.15), (-10.6, 2.65), (-13.6, 2.65)):
        box(p, M, x, A/2, z-.12, .2, A-.6, .26, '#5a3420', .015)
        box(p, M, x, A/2, z+1.2, .18, .18, 2.4, '#5a3420', .015)
        for s in S:
            rail(p, M, (x, A/2, z+2.35), (x, A/2+s*(A/2-.35), z+.05), .1, '#5a3420', 4)
    # Descanso, andén en escalera, foso de la vía y pasillo del otro lado.
    q = ANDEN
    gris, laja = '#b9b0a0', '#cbbda2'
    box(p, 'piedra', q['x']/2-.2, A/2, -.6, -q['x']-.4, A-.8, 1.2, laja, .01)
    for i in range(q['n']):
        z = -q['alza']*(i+1)
        x = q['x']-q['huella']*(i+.5)
        box(p, 'piedra', x, 2.65, z-.5, q['huella'], 4.5, 1.0, laja, .012)
        box(p, 'piedra', x, 9.8, z-.5, q['huella'], 1.6, 1.0, gris, 0)
        if not p.sencilla:
            box(p, 'liso', x+q['huella']/2-.03, 2.65, z+.003, .05, 4.5, .01, '#d9a62b', 0)
    x1 = q['x']-q['huella']*q['n']
    z1 = -q['alza']*q['n']
    baranda_recta(p, (q['x'], 4.82, 0), (-9.0, 4.82, -(9.0+q['x'])*q['alza']/q['huella']))
    baranda_recta(p, (q['x']-.05, 4.9, 0), (q['x']-.05, 9.0, 0))
    # Polea de la vía y tablero de mando.
    p.torno(I, (-1.9, 7, .9), [(.95, -.09), (1.1, -.12), (1.02, 0), (1.1, .12), (.95, .09)], 30, cabeceo=90, giro=0, color='#a23a26', tapas=False)
    if not p.sencilla:
        for i in range(6):
            a = pi*i/3
            rail(p, I, (-1.9, 7, .9), (-1.9+1.0*cos(a), 7, .9+1.0*sin(a)), .05, '#a23a26')
    for s in S:
        box(p, I, -1.9, 7+s*.4, .45, .3, .1, .95, '#3b3f42', .01)
    rail(p, I, (-1.9, 6.4, .9), (-1.9, 7.6, .9), .09, '#3b3f42')
    box(p, M, -.75, 9.3, .55, .55, 1.6, 1.1, '#6a3b22', .02)
    box(p, 'liso', -.8, 9.3, 1.13, .5, 1.5, .06, '#39424a', .01)
    for i, f in enumerate((1.1, 5.6)):
        box(p, M, -.62, f+.7, .44, .5, 1.9, .06, '#7a4526', .012)
        box(p, M, -.42, f+.7, .72, .05, 1.9, .3, '#7a4526', .012)
        for s in S:
            box(p, I, -.62, f+.7+s*.75, .21, .42, .06, .42, '#2e3236', .008)


def tele(p, hondo=16, baja=False):
    """Estación del teleférico, asomada sobre la ladera. Origen en la esquina de adentro, a nivel del andén. La de abajo se entra por el fondo."""
    L, A, alto = 13, 10, 6.6
    base, cal, tono, suelo = '#b7a27e', 'estuco' if baja else U_, '#35654a' if baja else VINO, K if baja else 'piedra'
    for lado in (0, 1):
        if lado:
            p.mover(-L, A, 0)
            u = lambda q: L-q
        else:
            p.mover(0, 0, 0, giro=180)
            u = lambda q: q
        abre = lado and not baja
        v = [(u(q), .9, 1.5, 3.4, True) for q in ((5.0, 7.6, 10.2) if abre else (2.4, 5.0, 7.6, 10.2))]
        puerta = [(u(1.75), 0, 1.9, 2.7)] if abre else []
        tapia(p, cal, 0, L, -.5, alto, .4, v+puerta)
        tapia(p, K, 0, L, -hondo, -.5, .5, f=.14, c=base)
        cornisa(p, 0, L, -.6, .3, .24, HUESO, K, .1)
        cornisa(p, 0, L, alto-.4, .4, .34, CAL, cal, 0, (1, 1))
        for x, z, w, h, _ in v:
            ventana(p, x, z, w, h, True, 0, .2, 2, 4, c=tono)
        for q in (.25, 3.7, 6.3, 8.9, 11.6, L-.25):
            if not (abre and q == 3.7):
                box(p, cal, u(q), .07, 3.0, .42, .18, 7, CAL, .02)
            box(p, K, u(q), .25, -hondo/2, .7, .5, hondo-.6, base, .03)
        if abre:
            marco(p, *puerta[0], False, ARENISCA, K, 0, .2, .08)
            faldon(p, (u(1.75)-1.5, 1.2, 2.95), (u(1.75)+1.5, 1.2, 2.95), (u(1.75)+1.5, 0, 3.6), (u(1.75)-1.5, 0, 3.6))
            for s in S:
                strip(p, M, u(1.75)+s*1.25, 2.4, u(1.75)+s*1.25, 3.0, .5, .1, 1.0, VINO)
        p.mover()
    p.mover(0, A, 0, giro=90)
    tapia(p, cal, 0, A, -2, alto, .4, [(q, 3.6, 1.0, 1.8, True) for q in (2, 5, 8)]+([(5, 0, 2.6, 2.7)] if baja else []))
    if baja:
        marco(p, 5, 0, 2.6, 2.7, False, ARENISCA, K, 0, .2, .08)
    for q in (2, 5, 8):
        ventana(p, q, 3.6, 1.0, 1.8, True, 0, .2, 2, 2, c=tono)
    p.mover()
    # Boca de las cabinas: dos claros altos entre pilares.
    p.mover(-L, 0, 0, giro=-90)
    boca = [(2.75, -.5, 3.7, 6.1, True), (7.25, -.5, 3.7, 6.1, True)]
    tapia(p, cal, 0, A, -.5, alto, .5, boca)
    tapia(p, K, 0, A, -hondo-2, -.5, .6, f=.14, c=base)
    cornisa(p, 0, A, alto-.4, .4, .34, CAL, cal, 0, (1, 1))
    cornisa(p, 0, A, -.95, .4, .3, HUESO, K, .1, (1, 1))
    for q in boca:
        marco(p, *q, ARENISCA, K, 0, .26, .1)
    p.mover()
    a, b, e, z0, z1 = -L-.6, .6, .6, alto+.02, alto+2.5
    k = A/2+e
    m = A/2
    faldon(p, (a, A+e, z0), (b, A+e, z0), (b-k, m, z1), (a+k, m, z1))
    faldon(p, (b, -e, z0), (a, -e, z0), (a+k, m, z1), (b-k, m, z1), semilla=2)
    faldon(p, (b, A+e, z0), (b, -e, z0), (b-k, m, z1), (b-k, m, z1), semilla=3)
    faldon(p, (a, -e, z0), (a, A+e, z0), (a+k, m, z1), (a+k, m, z1), semilla=4)
    caballete(p, (a+k, m, z1+.05), (b-k, m, z1+.05))
    for q, s in ((a, 1), (b, -1)):
        for f in (-e, A+e):
            caballete(p, (q, f, z0+.08), (q+s*k, m, z1+.05))
    # Andén con las dos entradas de las cabinas.
    laja = '#cbbda2'
    box(p, suelo, -2.6, A/2, -.25, 4.4, A-.8, .5, laja, .01)
    for f, w in ((.85, .9), (5, 1.6), (9.15, .9)):
        box(p, suelo, -8.8, f, -.25, 8.0, w, .5, laja, .01)
    for f in (1.3, 4.2, 5.8, 8.7):
        baranda_recta(p, (-12.4, f, 0), (-6.8, f, 0), *([tono] if baja else []))
        if not p.sencilla:
            box(p, 'liso', -8.6, f, .004, 7.4, .08, .01, '#d9a62b', 0)
    # Rueda de la que se devuelve el cable.
    z = 4.25
    p.torno(I, (-4.4, 5, z), [(2.02, -.12), (2.24, -.16), (2.16, 0), (2.24, .16), (2.02, .12)], 36, color='#c9a227', tapas=False)
    for i in range(3 if p.sencilla else 8):
        g = pi*i/(1.5 if p.sencilla else 4)
        rail(p, I, (-4.4, 5, z), (-4.4+2.05*cos(g), 5+2.05*sin(g), z), .07, '#c9a227')
    p.torno(I, (-4.4, 5, z-.5), [(.3, 0), (.3, 1.5)], 14, color='#3b3f42')
    for f in (3.6, 6.4):
        box(p, I, -6.4, f, z+.85, 12.2, .26, .4, '#3b3f42', .01)
    box(p, I, -4.4, 5, z+.85, .5, 3.0, .4, '#3b3f42', .01)
    box(p, M, -.8, 2.0, .5, .6, 1.8, 1.0, '#6a3b22', .02)
    box(p, M, -.66, 7.9, .44, .5, 1.9, .06, '#7a4526', .012)
    box(p, M, -.46, 7.9, .72, .05, 1.9, .3, '#7a4526', .012)


def vagon(p):
    """Vagón escalonado del funicular. El chasis va paralelo a la vía (sube hacia -f, su frente) y cada cabina queda a nivel en la pendiente de 33 grados."""
    rojo, crema, negro = '#8f2a1f', '#efe3c6', '#26292d'
    g = 33*pi/180
    w = 2.35
    box(p, I, 0, 0, .42, 1.5, 9.0, .26, negro, .02)
    for f in (-3.1, 3.1):
        for s in S:
            p.torno(I, (s*.74, f, .3), [(.3, -.06), (.36, -.06), (.36, -.03), (.3, 0), (.3, .06)], 20, cabeceo=0, ladeo=90, color='#4a4d50')
        box(p, I, 0, f, .3, 1.4, .16, .16, negro, .01)
    n, paso = 4, 2.05
    for i in range(n):
        f = (i-(n-1)/2)*paso
        # Cada cabina se endereza contra la pendiente.
        c, s_ = cos(g), sin(g)
        # Punto de la cabina (x, atrás-adelante, alto) llevado al marco de la vía.
        def P(x, a, z, f=f):
            return (x, f+a*c+z*s_, 1.12-a*s_+z*c)

        largo, alto = paso/c*.94, 2.3
        z0 = -.12

        def bloque(m, x0, x1, a0, a1, h0, h1, color):
            pts = [P(x, a, h) for h in (h0, h1) for x, a in ((x0, a0), (x1, a0), (x1, a1), (x0, a1))]
            p.malla(m, pts, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], color=color, corrido=True)
        a = largo/2
        bloque('liso', -w/2, w/2, -a, a, z0, z0+.14, negro)
        for s in S:
            x0, x1 = sorted((s*w/2, s*(w/2-.07)))
            bloque('liso', x0, x1, -a, a, z0, .86, rojo)
            bloque('liso', x0, x1, -a, a, .86, .94, crema)
            bloque(V, *sorted((s*(w/2-.02), s*(w/2-.05))), -a, a, .94, 1.98, '#ffffff')
            bloque('liso', x0, x1, -a, a, 1.98, 2.2, crema)
            for q in (-a+.04, -.42, .42, a-.04):
                bloque('liso', *sorted((s*(w/2+.012), s*(w/2-.08))), q-.045, q+.045, z0, 2.05, rojo)
            if not p.sencilla:
                bloque(I, *sorted((s*(w/2+.03), s*(w/2+.055))), .3, .34, .95, 1.35, '#c9b26a')
        for q, tapa in ((-a, i == 0), (a, i == n-1)):
            b0, b1 = sorted((q, q-.07*(1 if q > 0 else -1)))
            bloque('liso', -w/2, w/2, b0, b1, z0, .86 if tapa else .5, rojo)
            if tapa:
                bloque('liso', -w/2, w/2, b0, b1, .86, .94, crema)
                bloque(V, -w/2+.06, w/2-.06, (b0+b1)/2-.012, (b0+b1)/2+.012, .94, 1.98, '#ffffff')
                for x in (-w/2+.05, 0, w/2-.05):
                    bloque('liso', x-.05, x+.05, b0, b1, .9, 2.0, rojo)
                for s in S:
                    r = P(s*.8, q+(.03 if q > 0 else -.03), .5)
                    p.torno('luz' if q < 0 else 'liso', r, [(.0, -.03), (.12, -.03), (.12, .03), (.0, .04)], 14, cabeceo=90, color='#fff2cf' if q < 0 else '#c0281c')
            bloque('liso', -w/2, w/2, b0, b1, 1.98, 2.2, crema)
        # Techo curvo con claraboya.
        m = 4 if p.sencilla else 10
        pts = [P(-(w/2+.06)*cos(pi*k/m), q, 2.18+.3*sin(pi*k/m)) for q in (-a-.05, a+.05) for k in range(m+1)]
        p.malla('liso', pts, [(k, k+1, m+2+k, m+1+k) for k in range(m)]+[tuple(range(m, -1, -1)), tuple(range(m+1, 2*m+2)), (0, m+1, 2*m+1, m)], color=crema, suave=40)
        if not p.sencilla:
            bloque(M, -.85, .85, a-.5, a-.12, z0+.12, .42, '#8a5a34')
            for x in (-.9, .9):
                pa, pb = P(x, -.35, z0+.1), P(x, -.35, 2.2)
                rail(p, I, pa, pb, .02, '#d8d2c0')


PARTS = dict(templo=templo, torre=torre, casa=casa, nave=nave, banca=banca, alta=alta, tele=tele, vagon=vagon, arana=arana, farola=farola, baranda=baranda, paso_a=paso_a, paso_b=paso_b,
             bandera_col=bandera(COLOMBIA, 'colombia'), bandera_bog=bandera(BOGOTA, 'bogota'), bandera_blanca=bandera([('#f4efe2', 1), ('#f0c93a', 1)], 'fiesta'))
