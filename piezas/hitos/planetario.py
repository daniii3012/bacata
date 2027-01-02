"""Planetario: nombre del alero, proyector de estrellas, silletería, telescopio, planetas colgantes y lo que guarda el museo del espacio.

Las sillas y el telescopio miran a +f. Los planetas cuelgan del techo: su origen es el punto de amarre.
"""
from math import cos, pi, sin
from random import Random

from justicia import letras
from naves import en
from sitio import *

NAME, PREFIX, PITCH, PESO = 'planetario', 'pla_', (90, 90), 7_000_000
L_, E_, G_, O_, LO, PI = 'liso', 'esmalte', 'juego30', 'luz', 'juego27', 'piedra'
BLANCO, NEGRO, GRIS, AZUL, DORADO, ROJO, NARANJA = '#eceae4', '#23262b', '#8b9298', '#2c4a78', '#d6a640', '#b8402f', '#e0792e'


def bola(p, mat, en_, r, c, n=24, **k):
    m = max(6, n//2)
    p.torno(mat, en_, [(max(.001, r*sin(pi*i/m)), r-r*cos(pi*i/m)-r) for i in range(m+1)], n, color=c, tapas=False, **k)


def aviso(p):
    """El nombre, en letras de bronce oscuro, para pegar al alero."""
    letras(p, 'PLANETARIO DE BOGOTÁ', 0, .03, .3, .56, '#3d3527', .05, lejos=True)


def proyector(p):
    """La hormiga: dos cabezas de lentes unidas por una jaula, sobre patas largas."""
    n = 8 if p.sencilla else 28
    p.torno(L_, (0, 0, 0), [(1.9, 0), (1.9, .5), (1.84, .56), (.01, .57)], 12 if p.sencilla else 40, color='#2b2d33')
    p.torno(L_, (0, 0, .2), [(1.93, 0), (1.93, .05), (1.9, .06)], 12 if p.sencilla else 40, color=DORADO)
    for s in S:
        for g in S:
            p.tubo(E_, [(s*.75, g*.72, .55), (s*.5, g*.16, 2.5)], .045, 6 if p.sencilla else 10, color='#3d444d')
        p.tubo(E_, [(s*.5, -.16, 2.5), (s*.5, .16, 2.5)], .07, 8, color='#3d444d')
        p.torno(E_, (s*.5, 0, 2.5), [(.17, -.1), (.17, .1), (.01, .1)], n, ladeo=90, color='#59626d')
    with en(p, 0, 0, 2.5, giro=0, cabeceo=-14):
        for i in range(6 if p.sencilla else 12):
            a = 2*pi*i/(6 if p.sencilla else 12)
            p.tubo(E_, [(-.95, .24*cos(a), .24*sin(a)), (.95, .24*cos(a), .24*sin(a))], .022, 5, color='#39414b')
        for x in (-.7, -.3, .3, .7):
            p.torno(E_, (x, 0, 0), [(.3, -.03), (.3, .03), (.2, .03), (.2, -.03), (.3, -.03)], n, ladeo=90, color='#4b545f')
        azar = Random(5)
        for s in S:
            bola(p, E_, (s*1.5, 0, 0), .56, '#2f3742', n)
            p.torno(E_, (s*.98, 0, 0), [(.34, -.08), (.34, .08), (.01, .08)], n, ladeo=90, color='#59626d')
            for i in range(10 if p.sencilla else 34):
                v = 1-2*(i+.5)/(10 if p.sencilla else 34)
                h, a = (1-v*v)**.5, i*2.399
                d = (v, h*cos(a), h*sin(a))
                if d[0]*s < -.72:
                    continue
                P = lambda r: (s*1.5+d[0]*r, d[1]*r, d[2]*r)
                r = .07+.03*azar.random()
                p.tubo(E_, [P(.5), P(.66)], r, 6 if p.sencilla else 12, color='#4b545f')
                p.tubo(G_ if i % 3 else O_, [P(.655), P(.67)], r*.72, 6 if p.sencilla else 12, color='#a9c4e8' if i % 3 else '#dfe9ff')


def silla(p):
    """Butaca muy reclinada, para mirar al techo."""
    p.caja(L_, (0, .02, .17), (.1, .34, .34), color=NEGRO, bisel=.01)
    p.caja('tela', (0, .05, .4), (.5, .5, .13), color='#35537f', bisel=.045, cabeceo=8)
    p.caja('tela', (0, -.33, .72), (.5, .13, .74), color='#35537f', bisel=.045, cabeceo=-34)
    p.caja('tela', (0, -.56, 1.03), (.36, .12, .2), color='#2b4569', bisel=.04, cabeceo=-34)
    for s in S:
        p.caja(L_, (s*.285, -.02, .56), (.055, .42, .05), color=NEGRO, bisel=.015)
        if not p.sencilla:
            p.caja(L_, (s*.285, -.1, .36), (.03, .1, .36), color='#3b3f46', bisel=.006)


def telescopio(p):
    n = 8 if p.sencilla else 22
    for i in range(3):
        a = 2*pi*i/3+.5
        p.tubo(E_, [(.5*cos(a), .5*sin(a), .02), (.09*cos(a), .09*sin(a), .92)], .028, 6, color='#39414b')
        if not p.sencilla:
            p.tubo(E_, [(.27*cos(a), .27*sin(a), .47), (0, 0, .47)], .012, 5, color='#59626d')
    p.torno(E_, (0, 0, .88), [(.12, 0), (.12, .08), (.07, .1), (.07, .24), (.01, .25)], n, color='#59626d')
    with en(p, 0, 0, 1.22, cabeceo=38):
        p.tubo(L_, [(0, -.62, 0), (0, .8, 0)], .125, n, color=BLANCO)
        p.tubo(E_, [(0, .78, 0), (0, .98, 0)], .15, n, color='#2c3138')
        p.tubo('juego29', [(0, .97, 0), (0, .985, 0)], .135, n, color='#ffffff')
        p.tubo(E_, [(0, -.74, 0), (0, -.6, 0)], .09, n, color='#2c3138')
        p.tubo(E_, [(0, -.72, 0), (0, -.82, .0), (0, -.86, .07)], .03, 10, color='#2c3138')
        p.tubo(E_, [(.09, -.55, .15), (.09, -.1, .15)], .026, 10, color='#2c3138')
        for f in (-.25, .25):
            p.tubo(E_, [(0, f-.03, 0), (0, f+.03, 0)], .137, n, color=DORADO)
    p.tubo(E_, [(.1, 0, 1.18), (.42, 0, 1.0)], .018, 8, color=GRIS)
    p.tubo(E_, [(.36, 0, 1.034), (.44, 0, .99)], .07, 12, color='#39414b')


PLANETAS = [(1.5, 20, .1, '#9b8f84'), (2., 130, .16, '#e0b878'), (2.55, 245, .17, '#3f78b8'), (3.05, 330, .13, '#c1562f'), (4., 75, .46, '#d9a876'), (4.9, 190, .38, '#e3c68c'), (5.6, 290, .26, '#9fd0d8'), (6.2, 10, .25, '#3a5fc0')]


def planetas(p):
    """El Sol y sus planetas, colgados de cables."""
    n = 10 if p.sencilla else 30
    p.tubo(L_, [(0, 0, 0), (0, 0, -.5)], .012, 5, color=GRIS)
    bola(p, O_, (0, 0, -1.1), .6, '#ffc46a', n)
    for i, (r, g, t, c) in enumerate(PLANETAS):
        a = g*pi/180
        x, f, z = r*sin(a), r*cos(a)*.55, -.95-.11*(i % 3)
        m = 24 if p.sencilla else 64
        p.tubo(G_, [(r*sin(2*pi*j/m), r*.55*cos(2*pi*j/m), z) for j in range(m)], .008, 4, color='#c9a860', cerrado=True)
        p.tubo(L_, [(x, f, 0), (x, f, z+t)], .005, 4, color=GRIS)
        bola(p, L_, (x, f, z), t, c, n)
        if t > .3:
            for k, d in ((.3, '#b57f52'), (-.2, '#f0dcb4'), (-.5, '#a9744b')):
                q = (1-k*k)**.5
                p.torno(L_, (x, f, z+t*k), [(t*q*1.004, -t*.06), (t*q*1.012, 0), (t*q*.985, t*.07)], n, color=d, tapas=False)
        if i == 5:
            for a0, a1, d in ((1.35, 1.7, '#d9c08c'), (1.76, 2.15, '#b89a66')):
                p.torno(L_, (x, f, z), [(t*a0, -.006), (t*a1, -.006), (t*a1, .006), (t*a0, .006), (t*a0, -.006)], n, ladeo=18, color=d, tapas=False)
        if i == 2:
            bola(p, L_, (x+.3, f, z+.06), .045, '#cfcac0', 10)


def luna(p):
    """Globo lunar de dos metros, con sus cráteres, sobre un aro."""
    R, azar = 1., Random(8)
    nu, nv = (18, 10) if p.sencilla else (108, 54)
    hoyos = []
    for i in range(16 if p.sencilla else 60):
        v, a = azar.uniform(-.92, .92), azar.uniform(0, 2*pi)
        h = (1-v*v)**.5
        hoyos.append(((h*cos(a), h*sin(a), v), azar.choice((.1, .13, .17, .24, .34))))

    def alto(d):
        z = 0
        for c, r in hoyos:
            q = ((d[0]-c[0])**2+(d[1]-c[1])**2+(d[2]-c[2])**2)**.5/r
            if q < 1.3:
                z += r*(.16*(q*q-1) if q < 1 else .1*(1.3-q)*(q-1)*8)
        return z
    v, c = [], []
    for j in range(nv+1):
        t = pi*j/nv
        for i in range(nu):
            a = 2*pi*i/nu
            d = (sin(t)*cos(a), sin(t)*sin(a), -cos(t))
            r = R+alto(d)*1.7
            v.append((d[0]*r, d[1]*r, 1.75+d[2]*r))
    for j in range(nv):
        for i in range(nu):
            k = (i+1) % nu
            c.append((j*nu+i, j*nu+k, (j+1)*nu+k, (j+1)*nu+i))
    p.malla(L_, v, c, color='#d2cec4')
    p.torno(E_, (0, 0, 0), [(.7, 0), (.7, .1), (.12, .16), (.1, .7), (.01, .72)], 12 if p.sencilla else 32, color='#2c3138')
    p.torno(G_, (0, 0, .78), [(.5, 0), (.54, .03), (.5, .06), (.46, .03), (.5, 0)], 12 if p.sencilla else 32, color='#c9ccd0', tapas=False)


def cohete(p):
    """Maqueta de un cohete de tres etapas, a escala de sala."""
    n = 10 if p.sencilla else 30
    p.torno(L_, (0, 0, 0), [(.95, 0), (.95, .22), (.9, .26), (.01, .27)], 10 if p.sencilla else 36, color='#2b2d33')
    p.torno(E_, (0, 0, .62), [(.34, 0), (.34, 1.35), (.27, 1.5), (.27, 2.35), (.2, 2.48), (.2, 2.9), (.13, 3.05), (.11, 3.2), (.02, 3.5), (.015, 3.8), (.001, 3.82)], n, color=BLANCO)
    for z, r, h, c in ((.62, .343, .12, NEGRO), (1.25, .343, .2, NEGRO), (1.9, .343, .06, ROJO), (2.3, .273, .18, NEGRO), (2.9, .273, .05, ROJO), (3.3, .203, .1, NEGRO)):
        p.torno(E_, (0, 0, z), [(r, 0), (r, h)], n, color=c, tapas=False)
    for i in range(4):
        a = pi/2*i+pi/4
        p.torno(G_, (.19*cos(a), .19*sin(a), .36), [(.11, 0), (.06, .2), (.05, .28)], 8 if p.sencilla else 16, color='#9aa1a8')
        with en(p, 0, 0, giro=90*i):
            p.placa(E_, (0, .0, .0), [(.33, .6), (.62, .5), (.62, .72), (.33, 1.1)], .03, bisel=0, color=ROJO)
    if not p.sencilla:
        for i in range(3):
            a = 2*pi*i/3
            p.tubo(E_, [(.8*cos(a), .8*sin(a), .25), (.34*cos(a), .34*sin(a), .95)], .016, 6, color=GRIS)


def traje(p):
    """Traje espacial en su soporte."""
    n = 10 if p.sencilla else 22
    p.torno(L_, (0, 0, 0), [(.6, 0), (.6, .16), (.56, .2), (.01, .21)], 10 if p.sencilla else 32, color='#2b2d33')
    for s in S:
        p.caja(L_, (s*.14, .05, .28), (.17, .34, .16), color='#9fa4a8', bisel=.05)
        p.tubo(L_, [(s*.14, 0, .32), (s*.145, .02, .62), (s*.13, .01, .8), (s*.12, 0, 1.1)], .125, n, color=BLANCO)
        p.tubo(L_, [(s*.27, 0, 1.58), (s*.4, .03, 1.36), (s*.42, .12, 1.16), (s*.36, .28, 1.02)], .095, n, color=BLANCO)
        p.tubo(L_, [(s*.38, .24, 1.06), (s*.36, .285, 1.015)], .104, n, color=ROJO)
        bola(p, L_, (s*.345, .33, .98), .085, '#5d646c', n)
        p.tubo(L_, [(s*.145, .02, .58), (s*.14, .02, .64)], .133, n, color='#b9bcc0')
    p.torno(L_, (0, 0, 1.02), [(.25, 0), (.27, .12), (.25, .3), (.29, .5), (.24, .64), (.16, .7)], n, color=BLANCO, escala=(1, .8, 1))
    p.caja(L_, (0, -.27, 1.4), (.46, .2, .66), color='#dcdad2', bisel=.05)
    p.caja(L_, (0, .22, 1.36), (.28, .09, .2), color='#b9bcc0', bisel=.02)
    for i in range(0 if p.sencilla else 4):
        p.caja(O_ if i == 0 else L_, (-.09+.06*i, .27, 1.38), (.035, .02, .035), color=('#8fe0a0', ROJO, AZUL, DORADO)[i], bisel=.004)
    p.torno(E_, (0, 0, 1.7), [(.2, 0), (.2, .05), (.17, .06)], n, color='#b9bcc0')
    bola(p, L_, (0, 0, 1.9), .2, BLANCO, n)
    p.malla(G_, *visor(.215, 1.9, 5 if p.sencilla else 12), color='#e0a94a')


def visor(r, z, n):
    v, c = [], []
    for j in range(n+1):
        for i in range(n+1):
            a, b = (i/n-.5)*2.1, (j/n-.5)*1.3+.02
            v.append((r*sin(a)*cos(b), r*cos(a)*cos(b), z+r*sin(b)))
    for j in range(n):
        for i in range(n):
            k = j*(n+1)+i
            c.append((k, k+n+1, k+n+2, k+1))
    return v, c


def rover(p):
    """Explorador de seis ruedas sobre un pedazo de suelo rojo."""
    azar, n = Random(3), 8 if p.sencilla else 20
    nx, nf = (8, 6) if p.sencilla else (26, 18)
    v = [(-1.7+3.4*i/nx, -1.2+2.4*j/nf, .24 if i in (0, nx) or j in (0, nf) else .27+.07*azar.random()+.06*sin(i*.7)*cos(j*.9)) for j in range(nf+1) for i in range(nx+1)]
    p.malla('tierra', v, [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(nf) for i in range(nx)], color='#c4663c')
    p.caja(L_, (0, 0, .12), (3.5, 2.5, .24), color='#2b2d33', bisel=.01)
    for i in range(3 if p.sencilla else 11):
        x, f = azar.choice(S)*azar.uniform(.9, 1.5), azar.uniform(-1, 1)
        bola(p, PI, (x, f, .32), azar.uniform(.05, .14), '#8f4a2e', 7)
    for s in S:
        for x in (-.62, 0, .62):
            p.torno(E_, (x, s*.56, .5), [(.17, -.08), (.19, 0), (.17, .08), (.05, .08), (.05, -.08), (.17, -.08)], n, cabeceo=90, color='#3b4048', tapas=False)
        p.tubo(G_, [(-.62, s*.47, .5), (-.3, s*.44, .86), (.25, s*.42, .9), (.62, s*.47, .5)], .025, 7, color='#c9ccd0')
        p.tubo(G_, [(-.3, s*.44, .86), (0, s*.47, .5)], .022, 7, color='#c9ccd0')
    p.caja(G_, (0, 0, .96), (1.2, .7, .26), color='#d8b04e', bisel=.02)
    p.caja(L_, (-.1, 0, 1.13), (1.5, 1.05, .04), color='#26365c', bisel=.006)
    for i in range(0 if p.sencilla else 6):
        p.caja(G_, (-.85+.25*i+.12, 0, 1.152), (.012, 1.04, .004), color='#8d98ad', bisel=0)
    p.tubo(G_, [(.52, .1, 1.08), (.52, .1, 1.78)], .03, 8, color='#c9ccd0')
    p.caja(L_, (.54, .1, 1.84), (.16, .36, .14), color=BLANCO, bisel=.02)
    for s in S:
        p.tubo(G_, [(.61, .1+s*.1, 1.84), (.64, .1+s*.1, 1.84)], .045, n, color=NEGRO)
    p.torno(G_, (-.5, -.24, 1.3), [(.02, 0), (.14, .05), (.2, .12)], n, cabeceo=-25, color=BLANCO, tapas=False)


def meteorito(p):
    azar, n = Random(12), 10 if p.sencilla else 30
    m = n//2
    p.caja(L_, (0, 0, .45), (.8, .8, .9), color='#2b2d33', bisel=.01)
    p.caja(G_, (0, 0, .91), (.84, .84, .03), color='#c9a860', bisel=.006)
    f = [(azar.uniform(-1, 1), azar.uniform(-1, 1), azar.uniform(-1, 1), azar.uniform(0, 6)) for _ in range(9)]
    v, c = [], []
    for j in range(m+1):
        for i in range(n):
            t, a = pi*j/m, 2*pi*i/n
            d = (sin(t)*cos(a), sin(t)*sin(a), -cos(t))
            r = 1+sum(.055*sin(3.2*(d[0]*q[0]+d[1]*q[1]+d[2]*q[2])*(1+k*.35)+q[3]) for k, q in enumerate(f))
            v.append((.37*d[0]*r, .29*d[1]*r, 1.19+.26*d[2]*r))
    for j in range(m):
        for i in range(n):
            k = (i+1) % n
            c.append((j*n+i, j*n+k, (j+1)*n+k, (j+1)*n+i))
    p.malla(G_, v, c, color='#5c534b')


def consola(p):
    """Desde donde se maneja el cielo. Quien opera se sienta del lado de -f."""
    p.caja(L_, (0, 0, .4), (2.2, .7, .8), color='#2b2d33', bisel=.015)
    p.caja(L_, (0, -.04, .84), (2.3, .78, .06), color='#4a3a2c', bisel=.01)
    for x, c in ((-.62, '#7fb4ff'), (.1, '#9fd8c0')):
        p.caja(L_, (x, .16, 1.1), (.6, .04, .38), color=NEGRO, bisel=.01, cabeceo=8)
        p.caja(O_, (x, .135, 1.1), (.54, .012, .32), color=c, bisel=0, cabeceo=8)
    for i in range(0 if p.sencilla else 18):
        p.caja(O_ if i % 5 == 0 else L_, (.55+.07*(i % 6), -.2+.09*(i//6), .885), (.035, .035, .03), color=('#ff9a5a', '#d8d5cb', '#8b9298')[i % 3], bisel=.004)


def sabio(p):
    """Estatua de piedra de un astrónomo con la esfera en las manos, sobre pedestal ahusado."""
    n, C = 9 if p.sencilla else 24, '#cfc6b2'
    p.caja(L_, (0, 0, .14), (1.9, 1.9, .28), color='#b9b09b', bisel=.02)
    p.caja(L_, (0, 0, .4), (1.35, 1.35, .26), color='#bfb6a1', bisel=.02)
    for i in range(5):
        w = 1.02-.07*i
        p.caja(L_, (0, 0, .79+.52*i), (w, w, .515), color=('#cfc6b2', '#beb59f', '#ccc3ae')[i % 3], bisel=.012)
    with en(p, 0, 0, 3.12):
        p.torno(L_, (0, 0, 0), [(.42, 0), (.4, .1), (.34, .7), (.3, 1.05), (.34, 1.3), (.3, 1.48), (.13, 1.56), (.1, 1.64)], n, color=C, escala=(1, .78, 1))
        for i in range(0 if p.sencilla else 11):
            a = 2*pi*i/11
            p.tubo(L_, [(.4*cos(a), .32*sin(a), .02), (.34*cos(a), .27*sin(a), .6), (.29*cos(a), .23*sin(a), 1.)], .035, 6, color=C)
        for s in S:
            p.tubo(L_, [(s*.3, 0, 1.4), (s*.4, .08, 1.1), (s*.2, .32, .98)], .095, 8 if p.sencilla else 14, color=C)
            bola(p, L_, (s*.16, .36, .98), .07, C, 10)
        bola(p, L_, (0, .4, 1.03), .17, '#b9b09b', n)
        p.torno(L_, (0, .4, 1.03), [(.2, -.015), (.215, 0), (.2, .015), (.17, 0), (.2, -.015)], n, ladeo=24, color='#a59c86', tapas=False)
        p.torno(L_, (0, .01, 1.62), [(.07, 0), (.12, .06), (.135, .17), (.12, .27), (.05, .33), (.001, .34)], n, color=C)
        p.torno(L_, (0, -.03, 1.6), [(.15, 0), (.175, .1), (.17, .24), (.11, .34), (.001, .37)], n, color='#b9b09b', escala=(1, .85, 1))
        p.caja(L_, (0, .14, 1.77), (.035, .05, .07), color=C, bisel=.012)


def casco(p):
    """La media naranja que se ve desde afuera: arranca a ras de la terraza, con su anillo de color."""
    n, r, c = 40 if p.sencilla else 96, 13., -4.55
    m = 12 if p.sencilla else 26
    a0 = .357
    perfil = [(r*cos(a0+(pi/2-a0)*i/m), c+r*sin(a0+(pi/2-a0)*i/m)) for i in range(m)]+[(.01, c+r)]
    p.torno(L_, (0, 0, 0), perfil, n*2 if p.sencilla else n, color='#f3f0e6', tapas=False)
    p.torno(E_, (0, 0, 0), [(13.02, -.05), (13.02, .22), (12.7, .3), (12.1, .3)], n, color='#3f9c94', tapas=False)
    p.torno(L_, (0, 0, .29), [(12.5, 0), (12.5, .16), (12.1, .2)], n, color='#b5573f', tapas=False)
    p.torno(E_, (0, 0, c+r-.02), [(.5, 0), (.45, .1), (.1, .16), (.05, .7), (.01, .72)], 14, color='#59626d')


PARTS = dict(casco=casco, aviso=aviso, proyector=proyector, silla=silla, telescopio=telescopio, planetas=planetas, luna=luna, cohete=cohete, traje=traje, rover=rover, meteorito=meteorito, consola=consola, sabio=sabio)
SIN_PISO = ('aviso', 'casco', 'planetas')
LIMITES = {n: (30000, 4200) for n in PARTS} | dict(aviso=(30000, 9000), casco=(40000, 9000), proyector=(40000, 6000), planetas=(60000, 9000), silla=(3000, 700))
ALCANCE = {n: .6 for n in PARTS} | dict(aviso=.8, casco=1.5, planetas=1.2)
