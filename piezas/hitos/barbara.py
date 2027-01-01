"""Santa Bárbara de Usaquén: la torre blanca del reloj, la fachada mitad piedra, la nave de par y nudillo, el retablo dorado y las casas que la acompañan.

`x` corre a la derecha de quien mira la iglesia desde la plaza, `f` hacia esa persona y `z` hacia arriba. El origen es el umbral de la puerta.
La nave va por tramos iguales: cada uno tiene su origen en la mitad, sobre el eje y a nivel del piso.
"""
from math import cos, pi, sin

from mathutils import Vector

from albanil import caballete, cornisa, faldon, lienzo, marco, tapia, ventana
from cantera import basamento, clavos, corrida, gola, goteron, hoja, nicho, porton, rosca, silleria, voluta
from catedral import campana
from naves import ORO, ORO_V, cirio, cuadro, en, figura_virgen, florero, salomon, santo_de
from sitio import *

NAME, PREFIX, PITCH = 'barbara', 'sba_', (46, 46)
PESO = 9_000_000
U_, L_, Q_ = 'panete', 'liso', 'pintada'
CAL_, HUESO_, OCRE, CREMA_, AZUL_ = '#f7f2e6', '#efe6d2', '#dca653', '#f0d3a2', '#dfe6ea'
TOSCA = ('#d9bd88', '#c9a872', '#e4cc9c', '#bb9a67', '#d2b47e', '#a98a5c', '#dfc592', '#c2a06b')
PAR, TABLA, PUERTA = '#6e452c', '#a97a50', '#6b4128'
NEGRO = '#2b2724'
# Nave: medio ancho por fuera y por dentro, alero, cumbrera y largo de cada tramo.
FUERA, DENTRO, ALERO, CUMBRE, TRAMO = 7.5, 6.6, 6.6, 10.5, 3.9
VUELO = 8.15
# Torre: medios lados de cada cuerpo y su centro.
CF, A0, A1, A2 = -2.2, 2.7, 2.42, 2.22
Z1, Z2, Z3 = 9.3, 16.9, 23.1
cuadra = lambda a: [(-a, CF-a), (-a, CF+a), (a, CF+a), (a, CF-a)]
pendiente = (CUMBRE-ALERO)/FUERA


def techo(p, f0, f1, x0=0., semilla=0, lados=S):
    """Las dos aguas entre `f0` (atrás) y `f1`, desde `x0` del eje hasta el alero."""
    z = lambda x: CUMBRE-pendiente*abs(x)
    for s in lados:
        a, b = (VUELO, f0, z(VUELO)), (VUELO, f1, z(VUELO))
        c, d = (x0, f1, z(x0)), (x0, f0, z(x0))
        q = [(s*u, v, w) for u, v, w in (a, b, c, d)]
        if s < 0:
            q = [q[1], q[0], q[3], q[2]]
        faldon(p, *q, paso=.285, r=.088, forro=TABLA, semilla=semilla)
    if x0 == 0:
        caballete(p, (0, f0, CUMBRE+.03), (0, f1, CUMBRE+.03), .17)


def cercha(p, f):
    """Tirante, pares, nudillo y tornapuntas, como en las iglesias de pueblo."""
    zb = ALERO-.18
    box(p, M, 0, f, zb, 2*DENTRO+.5, .2, .26, PAR, .012)
    for s in S:
        strip(p, M, s*(DENTRO+.1), zb+.2, s*.1, CUMBRE-.34, f, .17, .24, PAR, .01)
        if p.sencilla:
            continue
        strip(p, M, s*3.9, zb+.1, s*2.5, CUMBRE-1.72, f, .13, .14, PAR, .008)
        box(p, M, s*(DENTRO-.3), f, zb-.24, .62, .2, .22, PAR, .03)
    box(p, M, 0, f, CUMBRE-1.75, 5.2, .15, .2, PAR, .01)
    if not p.sencilla:
        box(p, M, 0, f, (zb+CUMBRE-1.75)/2+.05, .2, .18, CUMBRE-1.9-zb, PAR, .01)
        for s in S:
            box(p, I, s*.1, f, zb+.02, .02, .22, .5, '#3a3432', 0)


def correas(p, f0, f1):
    """Largueros bajo las tablas, que se ven desde la nave."""
    if p.sencilla:
        return
    for s in S:
        for t in (1.5, 3.2, 4.9):
            box(p, M, s*t, (f0+f1)/2, CUMBRE-pendiente*t-.19, .12, f1-f0, .12, PAR, 0)


def zocalo_interior(p, s, f0, f1):
    """Guarda ocre de piedra amarilla que corre al pie de los muros."""
    x = s*(DENTRO-.015)
    n = max(1, round((f1-f0)/.98))
    for i in range(n):
        d = (f1-f0)/n
        box(p, K, x, f0+d*(i+.5), .62, .05, d-(0 if p.sencilla else .012), 1.24, ('#dcc48c', '#d3b87e', '#e3cd9a')[i % 3], 0 if p.sencilla else .006)
    box(p, K, x, (f0+f1)/2, 1.27, .09, f1-f0, .07, '#e9d8ae', 0)


def muro_lado(p, s, f0, f1, vanos=()):
    """Muro de la nave entre `f0` y `f1`, con sus ventanas altas abocinadas."""
    m = (f0+f1)/2
    with en(p, s*FUERA, m, giro=90*s):
        h = (f1-f0)/2
        tapia(p, U_, -h, h, -.4, ALERO+.12, FUERA-DENTRO, vanos, CAL_)
        for x, z, w, a, *_ in vanos:
            marco(p, x, z, w, a, True, HUESO_, K, 0, .13, .05)
            lienzo(p, V, x, z, w, a, True, -.34, AZUL_)
            if not p.sencilla:
                box(p, I, x, -.31, z+a/2, .03, .03, a-.02, NEGRO, 0)
                for k in (.28, .56, .8):
                    box(p, I, x, -.31, z+a*k, w*.97, .03, .03, NEGRO, 0)
                box(p, K, x, .03, z-.05, w+.3, .26, .09, HUESO_, .012)
        if not p.sencilla:
            n = max(1, round(2*h/.9))
            for i in range(n):
                box(p, K, -h+2*h*(i+.5)/n, .03, .12, 2*h/n-.012, .12, .95, TOSCA[i*3 % 6], .012)


# ------------------------------------------------------------------ torre
def cara_reloj(p, z, r):
    p.torno(L_, (0, .02, z), [(r, 0), (r, .05)], 12 if p.sencilla else 30, cabeceo=90, color='#f6f0e0')
    if p.sencilla:
        return
    p.torno(K, (0, .0, z), [(r-.02, .02), (r-.02, .1), (r+.1, .13), (r+.17, .07), (r+.17, .0)], 30, cabeceo=90, tapas=False, color=HUESO_)
    for h in range(12):
        g = pi*h/6
        box(p, I, r*.79*sin(g), .078, z+r*.79*cos(g), .05, .014, r*(.26 if h % 3 == 0 else .17), NEGRO, 0, ladeo=30*h)
    for g, l, e in ((305, .5, .075), (60, .78, .05)):
        t = g*pi/180
        box(p, I, r*l*.42*sin(t), .09, z+r*l*.42*cos(t), e, .014, r*l, NEGRO, 0, ladeo=g)
    p.torno(I, (0, .085, z), [(.06, 0), (.04, .03)], 10, cabeceo=90, color=NEGRO)


def urna(p, x, f, z, k=1.):
    p.torno(K, (x, f, z), [(r*k, h*k) for r, h in ((.2, 0), (.2, .1), (.1, .16), (.09, .24), (.24, .46), (.25, .58), (.14, .7), (.16, .76), (.07, .88), (.001, 1.02))], 6 if p.sencilla else 14, color=HUESO_)


def cuerpo_bajo(p):
    """El pie de la torre: la puerta entre machones de piedra, la ventana gemela y su frontón."""
    a, g = A0, .85
    puerta, fondo = (0, -.1, 2.3, 3.95, True), (0, -.1, 3.1, 3.3, True)
    gemelas = [(s*.47, 5.75, .62, 1.85, True) for s in S]
    with en(p, 0, CF+a):
        tapia(p, U_, -a, a, -.1, Z1, g, [puerta, *gemelas], CAL_)
        rosca(p, 0, 0, 2.3, 3.85, .0, .3, .1, '#f8f4ea', True, 20)
        # Puntas de encaje blanco alrededor del arco, como las que le pintó el pueblo.
        if not p.sencilla:
            for i in range(17):
                t = pi*(i+.5)/17
                p.torno(K, (1.53*cos(t), .1, 2.7+1.53*sin(t)), [(.085, 0), (.07, .05), (.001, .07)], 8, cabeceo=90, color='#fbf8f0')
        for s in S:
            n = 8
            for i in range(n):
                box(p, K, s*1.98, .1, .24+.48*i, .62-(.06 if i % 2 else 0), .5, .47 if not p.sencilla else .48, TOSCA[(i*5+(s > 0)) % 6], 0 if p.sencilla else .016)
            box(p, K, s*1.98, .12, 4.0, .86, .62, .18, '#e9dcbc', .02)
        box(p, K, 0, .1, 4.33, 4.9, .5, .5, '#ece2c8', .02)
        corrida(p, [(-2.5, -.1), (-2.5, .34), (2.5, .34), (2.5, -.1)], gola(4.55, .36, .26), HUESO_)
        # Ventana gemela con su parteluz, repisa y frontón.
        box(p, K, 0, .1, 5.55, 2.5, .4, .2, HUESO_, .016)
        for x, z, w, h, _ in gemelas:
            marco(p, x, z, w, h, True, HUESO_, K, 0, .1, .07)
            lienzo(p, V, x, z, w, h, True, -.4, '#8fa3ad')
        if not p.sencilla:
            for x in (-.95, 0, .95):
                p.torno(K, (x, .13, 5.65), [(.1, 0), (.1, .06), (.06, .12), (.055, 1.05), (.1, 1.14), (.1, 1.24)], 12, color=CAL_)
            for s in S:
                voluta(p, s*1.5, .05, 5.75, (s, 0), .26, HUESO_, K, .2)
        box(p, K, 0, .1, 7.82, 2.7, .32, .2, HUESO_, .016)
        for s in S:
            strip(p, K, s*1.42, 7.98, 0, 8.62, .1, .36, .17, HUESO_, .012)
        p.placa(U_, (0, -.02, 0), [(-1.3, 7.9), (1.3, 7.9), (0, 8.5)], .2, bisel=0, color=CAL_)
    with en(p, 0, CF-a, giro=180):
        tapia(p, U_, -a, a, -.1, Z1, .5, [fondo], CAL_)
        marco(p, 0, 0, 3.1, 3.2, True, HUESO_, K, 0, .16, .05)
    for s in S:
        with en(p, s*a, CF+(.5-g)/2, giro=90*s):
            tapia(p, U_, -a+.675, a-.675, -.1, Z1, .6, (), CAL_)
        # Hojas abiertas contra el zaguán.
        with en(p, s*1.16, CF+a-g, giro=-s*97):
            porton(p, s*-.55, 0, 1.08, 2.75, 0, PUERTA, 9, 4, 4)
    # Cielo raso del zaguán, con su farol.
    box(p, M, 0, CF-.15, 4.5, 2*a-1.1, 2*a-1.2, .12, TABLA, 0)
    if not p.sencilla:
        for i in range(6):
            box(p, M, 0, CF-1.9+.72*i, 4.38, 2*a-1.1, .14, .16, PAR, .01)
        p.tubo(I, [(0, CF, 4.4), (0, CF, 3.65)], .012, 5, color=NEGRO)
        p.torno('luz', (0, CF, 3.25), [(.09, 0), (.13, .32), (.02, .4)], 6, color='#ffdf9c')
        for i in range(6):
            t = pi*i/3
            p.tubo(I, [(.1*cos(t), CF+.1*sin(t), 3.22), (.15*cos(t), CF+.15*sin(t), 3.58), (0, CF, 3.72)], .009, 4, color=NEGRO)


def campanario(p, a, z0, z1, vanos, g=.5):
    """Cuerpo de campanas: cuatro muros calados, sin encimar esquinas."""
    for i in range(4):
        corto = i % 2
        with en(p, 0, CF, giro=90*i):
            with en(p, 0, a):
                h = a-(g if corto else 0)
                tapia(p, U_, -h, h, z0, z1, g, vanos, CAL_)
                for x, z, w, k, _ in vanos:
                    marco(p, x, z, w, k, True, HUESO_, K, 0, .11, .06)


def torre(p):
    """La torre entera con el frente de la iglesia. Treinta metros hasta la cruz."""
    cuerpo_bajo(p)
    corrida(p, cuadra(A0), gola(Z1-.1, .5, .34), HUESO_, cerrada=True)
    box(p, U_, 0, CF, Z1+.36, 2*A0+.4, 2*A0+.4, .12, HUESO_, 0)
    # Primer cuerpo: dos arcos altos por cara y, arriba, la faja ocre.
    altos = [(s*.92, Z1+1.5, 1.05, 4.0, True) for s in S]
    campanario(p, A1, Z1+.3, Z2-.9, altos)
    corrida(p, cuadra(A1), basamento(Z1+.42, .5, .16), HUESO_, cerrada=True)
    corrida(p, cuadra(A1), gola(Z2-1.5, .22, .14), HUESO_, cerrada=True)
    box(p, U_, 0, CF, Z2-.93, 2*A1+.1, 2*A1+.1, .76, OCRE, 0)
    corrida(p, cuadra(A1+.04), gola(Z2-.56, .5, .38), HUESO_, cerrada=True)
    box(p, U_, 0, CF, Z2-.1, 2*A1+.5, 2*A1+.5, .1, HUESO_, 0)
    # Segundo cuerpo: tres arcos angostos entre columnitas; encima, el reloj bajo un piñón.
    finos = [(x, Z2+1.15, .66, 3.25, True) for x in (-.98, 0, .98)]
    campanario(p, A2, Z2-.05, Z3, finos, .42)
    corrida(p, cuadra(A2), basamento(Z2, .42, .14), HUESO_, cerrada=True)
    for i in range(4):
        with en(p, 0, CF, giro=90*i):
            with en(p, 0, A2):
                n = 8 if p.sencilla else 14
                if not p.sencilla:
                    for x in (-1.47, -.49, .49, 1.47):
                        p.torno(K, (x, .05, Z2+1.1), [(.15, 0), (.15, .08), (.1, .16), (.085, 2.4), (.15, 2.55), (.16, 2.72)], n, color=HUESO_)
                    for s in S:
                        for k in range(3):
                            box(p, K, s*(A2-.24), .03, Z2+4.75+.3*k, .34, .08, .22, HUESO_, .03)
                # Piñón del reloj.
                p.placa(U_, (0, -.16, 0), [(-A2, Z3-.02), (A2, Z3-.02), (0, Z3+1.02)], .34, bisel=0, color=CAL_)
                for s in S:
                    strip(p, K, s*(A2+.16), Z3-.06, 0, Z3+1.14, -.05, .5, .16, HUESO_, .012)
                    if not p.sencilla:
                        strip(p, K, s*(A2+.02), Z3-.18, 0, Z3+.94, .1, .16, .08, OCRE, .01)
                cara_reloj(p, Z3-.62, .62)
                box(p, K, 0, .03, Z3-1.62, 2*A2-.9, .1, .1, HUESO_, .02)
    for s in S:
        for k in S:
            box(p, K, s*(A2+.02), CF+k*(A2+.02), Z3+.12, .46, .46, .3, HUESO_, .02)
            urna(p, s*(A2+.02), CF+k*(A2+.02), Z3+.27, .95)
    # Cúpula ocre de ocho gajos, linterna y cruz.
    n = 8 if p.sencilla else 32
    p.torno(U_, (0, CF, Z3+.25), [(2.12, -.35), (2.12, .22), (2.0, .3)], n, color=CAL_, tapas=False)
    perfil = [(2.0*cos(pi/2*i/9), .3+2.15*sin(pi/2*i/9)) for i in range(9)]+[(.44, 2.48)]
    p.torno(U_, (0, CF, Z3+.25), perfil, n, color=OCRE, suave=50, tapas=False)
    if not p.sencilla:
        for i in range(8):
            t = 2*pi*(i+.5)/8
            p.tubo(K, [(r*1.01*cos(t), CF+r*1.01*sin(t), Z3+.25+z) for r, z in perfil], .055, 6, color='#ecc27a')
    zl = Z3+2.68
    p.torno(K, (0, CF, zl), [(.62, 0), (.62, .16), (.46, .24), (.46, .5), (.58, .56), (.58, .66), (0, .66)], max(8, n//2), color=CAL_)
    for i in range(8):
        t = 2*pi*i/8
        p.tubo(K, [(.4*cos(t), CF+.4*sin(t), zl+.6), (.4*cos(t), CF+.4*sin(t), zl+1.75)], .075, 4 if p.sencilla else 8, color=CAL_)
    p.torno(K, (0, CF, zl+1.72), [(.5, 0), (.5, .12), (.62, .2), (.66, .32), (.72, .38), (.72, .48), (.4, .62), (.14, .74), (.1, .9), (.15, 1.0), (.1, 1.12), (.001, 1.14)], max(8, n//2), color=HUESO_)
    box(p, I, 0, CF, zl+3.55, .07, .07, 1.5, NEGRO, 0)
    box(p, I, 0, CF, zl+3.8, .8, .07, .07, NEGRO, 0)
    if not p.sencilla:
        for x, z in ((-.4, 0), (.4, 0), (0, .55)):
            p.torno(I, (x, CF-.0, zl+3.8+z-.05), [(.001, 0), (.07, .05), (.001, .1)], 8, color=NEGRO)
        for s in S:
            p.tubo(I, [(s*.05, CF, zl+3.5), (s*.2, CF, zl+3.62), (s*.28, CF, zl+3.76)], .016, 5, color=NEGRO)
    # Campanas.
    for x, z, k in ((-.9, Z1+4.7, .78), (.9, Z1+4.7, .78)):
        with en(p, x, CF+A1-.75, z, escala=k):
            campana(p)
    with en(p, 0, CF, Z2+4.1, escala=.9):
        campana(p)
    box(p, M, 0, CF+A1-.75, Z1+4.85, 2*A1-.9, .2, .22, PAR, 0)
    box(p, U_, 0, CF, Z2+.05, 2*A1-.9, 2*A1-.9, .1, '#cfc5b2', 0)
    frente(p)


def frente(p):
    """El muro a cada lado de la torre: piedra vista abajo y cal arriba, bajo el piñón del tejado."""
    z = lambda x: CUMBRE-pendiente*abs(x)
    g = FUERA-DENTRO
    for s in S:
        x0, x1 = sorted((s*(A0-.02), s*FUERA))
        m = s*5.15
        puerta = (m, -.1, 1.75, 3.2, True) if s > 0 else (m, 1.1, 1.0, 2.0, True)
        tapia(p, U_, x0, x1, -.1, ALERO, g, [puerta], CAL_)
        # Lo de arriba sigue la caída del techo.
        p.placa(U_, (0, -g/2, 0), [(s*(A0-.02), ALERO), (s*FUERA, ALERO), (s*FUERA, ALERO+.02), (s*(A0-.02), z(A0-.02))][::1 if s > 0 else -1], g, bisel=0, color=CAL_)
        # La piedra que dejaron a la vista: sube más por la derecha.
        silleria(p, x0, x1, -.08, 3.75, .035, [(puerta[0], puerta[1], puerta[2]+.5, puerta[3]+.26)], .8, .36, 3+s, TOSCA)
        if s > 0:
            silleria(p, 4.1, x1, 3.75, 6.1, .035, (), .8, .36, 9, TOSCA)
            silleria(p, 5.2, x1, 6.1, 6.62, .035, (), .8, .3, 12, TOSCA)
            rosca(p, *puerta[:1], 0, 1.75, 3.1, .03, .25, .09, '#f8f4ea', True, 16)
            with en(p, m, -.5):
                for q in S:
                    porton(p, q*.44, 0, .86, 2.9, 0, PUERTA, 7, 3, 4)
                lienzo(p, 'madera', 0, 0, 1.75, 3.1, True, -.06, PUERTA)
        else:
            rosca(p, m, 1.1, 1.0, 2.0, .03, .2, .08, '#f8f4ea', True, 14)
            lienzo(p, V, m, 1.1, 1.0, 2.0, True, -.36, '#8fa3ad')
            if not p.sencilla:
                for k in (-.25, 0, .25):
                    rail(p, I, (m+k, -.12, 1.1), (m+k, -.12, 3.05), .025, NEGRO)
                for q in (1.5, 2.0, 2.5):
                    rail(p, I, (m-.5, -.12, q), (m+.5, -.12, q), .025, NEGRO)
        # Alfajía del piñón con su faja ocre debajo.
        strip(p, K, s*(FUERA+.12), ALERO+.06, s*A0, z(A0)+.16, -g/2+.06, g+.34, .17, HUESO_, .014)
        if not p.sencilla:
            strip(p, K, s*FUERA, ALERO-.16, s*A0, z(A0)-.06, .05, .12, .12, OCRE, .01)
        box(p, K, s*(FUERA-.1), .04, 3.4, .36, .2, 7.0, '#ece2c8' if s < 0 else TOSCA[1], .02)


def pies(p):
    """Del frente al primer tramo: los muros de los lados, el techo que abraza la torre y el coro alto sobre tres arcos."""
    f0, f1 = -7., -.9
    for s in S:
        muro_lado(p, s, f0, f1+.05, ())
        zocalo_interior(p, s, f0, -6.5)
    atras = CF-A0
    techo(p, f0, atras, 0, 1)
    techo(p, atras, f1+.3, A0, 2)
    correas(p, f0, atras)
    # Coro: muro calado, entrepiso de vigas y baranda torneada.
    with en(p, 0, -6.5):
        arcos = [(0, -.1, 3.3, 3.2, True), (-4.55, -.1, 1.9, 2.8, True), (4.55, -.1, 1.9, 2.8, True)]
        tapia(p, U_, -DENTRO-.02, DENTRO+.02, -.1, 3.95, .5, arcos, CAL_)
        with en(p, 0, -.5, giro=180):
            for x, _, w, h, _ in arcos:
                rosca(p, x, 0, w, h-.1, 0, .2, .07, HUESO_, x == 0, 16)
            corrida(p, [(-DENTRO, 0), (DENTRO, 0)], gola(3.66, .34, .2), HUESO_)
            # Baranda del coro, mirando al altar.
            box(p, M, 0, .0, 4.98, 2*DENTRO, .16, .1, PAR, .014)
            box(p, M, 0, .0, 4.08, 2*DENTRO, .14, .08, PAR, .01)
            n = 14 if p.sencilla else 44
            for i in range(n):
                x = -DENTRO+.15+(2*DENTRO-.3)*i/(n-1)
                if p.sencilla:
                    box(p, M, x, 0, 4.5, .07, .07, .86, TABLA, 0)
                else:
                    p.torno(M, (x, 0, 4.12), [(.035, 0), (.035, .1), (.05, .2), (.03, .34), (.045, .5), (.028, .66), (.035, .72), (.035, .82)], 7, color=TABLA)
    for s in S:
        box(p, M, s*(A0+DENTRO)/2, -3.7, 3.9, DENTRO-A0+.02, 5.6, .1, TABLA, 0)
    box(p, M, 0, -5.7, 3.9, 2*A0+.02, 1.62, .1, TABLA, 0)
    if not p.sencilla:
        for i in range(8):
            f = -6.2+i*.68
            for s in S:
                box(p, M, s*(A0+DENTRO)/2, f, 3.76, DENTRO-A0, .15, .18, PAR, .01)
        # Órgano de tubos, contra la torre.
        box(p, M, 0, atras-.32, 4.75, 3.0, .6, 1.6, PUERTA, .03)
        for i in range(17):
            u = (i-8)/8
            h = 1.5+.9*(1-abs(u))+.25*(i % 2)
            p.torno(L_, (u*1.35, atras-.42, 5.55), [(.02, 0), (.062, .2), (.062, h), (.05, h)], 9, color='#cfc9b8')
        for s in S:
            box(p, M, s*1.52, atras-.35, 6.5, .12, .5, 2.0, PAR, .02)


def tramo(p):
    """Un tramo de la nave: muros con ventana alta, zócalo de piedra, cercha y tejado. Por dentro y por fuera."""
    h = TRAMO/2
    for s in S:
        muro_lado(p, s, -h, h, [(0, 3.55, 1.05, 2.1, True)])
        zocalo_interior(p, s, -h, h)
        # El vano por dentro va abocinado y encalado.
        with en(p, s*DENTRO, 0, giro=-90*s):
            marco(p, 0, 3.55, 1.05, 2.1, True, '#fdfaf2', U_, 0, .2, .03)
    techo(p, -h, h)
    cercha(p, h)
    correas(p, -h, h)


def testero(p):
    """Cierre de la cabecera: el muro del fondo con su piñón, las gradas del altar y el arco pintado. Nace en el fin del último tramo."""
    hondo, g = 5., .9
    f0 = -hondo
    for s in S:
        muro_lado(p, s, f0-g, 0, [(0, 3.55, 1.05, 2.1, True)])
        zocalo_interior(p, s, f0, 0)
        with en(p, s*DENTRO, (f0-g)/2, giro=-90*s):
            marco(p, 0, 3.55, 1.05, 2.1, True, '#fdfaf2', U_, 0, .2, .03)
    with en(p, 0, f0-g, giro=180):
        tapia(p, U_, -DENTRO, DENTRO, -.4, ALERO, g, (), CAL_)
        p.placa(U_, (0, -g/2, 0), [(-FUERA, ALERO), (FUERA, ALERO), (0, CUMBRE-.02)], g, bisel=0, color=CAL_)
        if not p.sencilla:
            p.torno(K, (0, 0, 8.3), [(.5, 0), (.5, .1), (.72, .12), (.72, 0)], 24, cabeceo=90, tapas=False, color=HUESO_)
    techo(p, f0-g-.25, 0, 0, 3)
    for s in S:
        strip(p, M, s*(DENTRO+.1), ALERO+.28, 0, CUMBRE-.2, f0+.16, .36, .4, PAR, .01)
    cercha(p, 0)
    correas(p, f0, 0)
    # Tres gradas a todo lo ancho.
    for i in range(3):
        n = 1 if p.sencilla else 9
        for j in range(n):
            w = 2*DENTRO/n
            box(p, K, -DENTRO+w*(j+.5), (f0+.36*(3-i)-.36)/2+.0, .075+.15*i, w-(0 if n == 1 else .008), -f0+.36*(3-i)-.36, .15, ('#d9c08a', '#cfb47c', '#e2cb98')[(i+j) % 3], 0 if p.sencilla else .012)
    if not p.sencilla:
        p.torno(L_, (5.2, -1.2, .45), [(.17, 0), (.1, .08), (.08, .5), (.3, .74), (.34, .9), (.28, .9), (.1, .76)], 16, color='#eee6d4')


def calle(p, x, w, z0, z1, f, tema, quien, manto):
    """Una calle lateral del retablo: columnas pareadas, hornacina con concha y óleo arriba."""
    box(p, L_, x, f-.14, (z0+z1)/2, w, .3, z1-z0, ORO_V, .01)
    nicho(p, x, z0+.25, 1.25, 2.5, f+.03, .02, '#7a4d1f', True, L_)
    rosca(p, x, z0+.25, 1.25, 2.5, f+.02, .15, .07, ORO, True, 14)
    with en(p, x, f+.3, z0+.1, escala=.92):
        quien(p, manto)
    for s in S:
        for k in (0, 1):
            if p.sencilla and k:
                continue
            salomon(p, x+s*(.98+.34*k), f+.2, z0+.05, .1, z1-z0-.35, ORO)
    corrida(p, [(x-w/2, f-.2), (x-w/2, f+.34), (x+w/2, f+.34), (x+w/2, f-.2)], gola(z1-.1, .42, .2), ORO, L_)
    box(p, L_, x, f, z1+.9, w-.5, .3, 1.5, ORO_V, .01)
    cuadro(p, x, z1+.42, 1.15, 1.0, f+.14, tema, .13)
    if not p.sencilla:
        for s in S:
            voluta(p, x+s*1.2, f+.14, z1+.55, (s, 0), .24, ORO, L_, .2)
            hoja(p, x+s*.62, f+.1, z0+3.05, (0, 1), .26, .34, .12, ORO)


def retablo(p):
    """Retablo mayor: banco, tres calles de columnas torcidas, hornacinas y remate de medio punto. Todo en pan de oro sobre rojo."""
    rojo = '#7c2c22'
    box(p, M, 0, .05, 3.3, 11.2, .1, 6.6, rojo, 0)
    box(p, L_, 0, .3, .55, 11.2, .6, 1.1, ORO_V, .02)
    for i in range(5):
        x = (i-2)*2.24
        box(p, L_, x, .62, .55, 1.85, .05, .74, ORO, .02)
        if not p.sencilla:
            for s in S:
                hoja(p, x+s*.45, .66, .55, (0, 1), .4, .5, .08, '#f0cc7e')
            p.torno(L_, (x, .64, .55), [(.16, 0), (.12, .05), (.05, .07), (.001, .1)], 12, cabeceo=90, color='#f0cc7e')
    corrida(p, [(-5.6, 0), (-5.6, .62), (5.6, .62), (5.6, 0)], gola(1.04, .2, .12), ORO, L_)
    for s, tema, quien, manto in ((-1, 3, figura_virgen, '#2f5fa8'), (1, 1, santo_de(1), '#e9dfc8')):
        calle(p, s*3.75, 3.5, 1.24, 4.7, .3, tema, quien, manto)
    # Calle central, más alta y salida: el óleo del Señor entre cuatro columnas.
    f = .5
    box(p, L_, 0, f-.2, 3.45, 3.5, .5, 4.5, ORO_V, .01)
    cuadro(p, 0, 2.0, 1.75, 2.75, f+.06, 0, .2)
    for s in S:
        for k in (0, 1):
            salomon(p, s*(1.28+.4*k), f+.26-.1*k, 1.24, .13, 4.1, ORO)
    corrida(p, [(-1.95, f-.3), (-1.95, f+.5), (1.95, f+.5), (1.95, f-.3)], gola(5.3, .5, .28), ORO, L_)
    n = 7 if p.sencilla else 22
    arco = [(1.75*cos(pi*i/n), 5.8+1.05*sin(pi*i/n)) for i in range(n+1)]
    p.placa(L_, (0, f-.05, 0), arco, .3, bisel=0, color=ORO_V)
    sweep(p, [[(x*(1+d), f+e, 5.8+(z-5.8)*(1+d)) for d, e in ((0, .05), (0, .22), (.1, .3), (.16, .2), (.16, .05))] for x, z in arco], ORO, (), L_, 40)
    if not p.sencilla:
        for i in range(13):
            t = pi*(i+.5)/13
            a, b = (.34*cos(t), 5.95+.3*sin(t)), (1.4*cos(t), 5.95+.78*sin(t))
            p.tubo(L_, [(a[0], f+.14, a[1]), (b[0], f+.16, b[1])], [.05, .012], 5, color='#f4d48c')
        p.torno(L_, (0, f+.1, 6.0), [(.24, 0), (.2, .08), (.001, .14)], 16, cabeceo=90, color='#f4ead0')
        for s in S:
            voluta(p, s*2.3, f, 5.75, (s, 0), .34, ORO, L_, .24)
            for z in (1.9, 2.9, 3.9):
                voluta(p, s*1.02, f+.08, z, (s, 0), .14, ORO, L_, .2, n=9)
    # Sagrario y cirios sobre el banco.
    box(p, L_, 0, .95, 1.55, .8, .5, .7, ORO, .03)
    box(p, L_, 0, 1.21, 1.52, .5, .03, .5, '#f4d48c', .02)
    p.torno(L_, (0, .95, 1.9), [(.34, 0), (.26, .1), (.1, .24), (.001, .34)], 14, color=ORO)
    for s in S:
        for k in range(3):
            cirio(p, s*(.62+.26*k), .78, 1.24, .42-.06*k, .3)
        florero(p, s*2.45, .82, 1.24, .95, '#f6efe6', 5+s)


def altar(p):
    """Mesa de celebrar, con mantel y ramo."""
    for s in S:
        box(p, K, s*.85, 0, .46, .36, .62, .92, '#d9c08a', .02)
    box(p, K, 0, -.1, .46, 1.4, .12, .8, '#cfb47c', .01)
    box(p, K, 0, 0, .95, 2.6, .95, .1, '#e6d2a4', .016)
    box(p, 'tela', 0, 0, 1.01, 2.64, .98, .02, '#fbf8ef', .005)
    for s in S:
        box(p, 'tela', 0, s*.495, .78, 2.5, .012, .46, '#fbf8ef', 0)
    if not p.sencilla:
        for i in range(21):
            box(p, 'tela', -1.2+.12*i, .503, .565, .06, .006, .05, '#f1e6c8', 0)
        for s in S:
            cirio(p, s*1.05, .12, 1.02, .3, .22)
        box(p, M, 0, -.1, 1.1, .5, .34, .05, '#7c2c22', .01, cabeceo=-24)
        florero(p, .62, -.2, 1.02, .7, '#e6b7b0', 3)


# ------------------------------------------------------------------ las casas de los lados
def convento(p):
    """Casa de dos pisos del lado izquierdo: arcos abajo y ventanas de medio punto arriba. Origen en su esquina con la iglesia, hacia -x."""
    w, d, h = 12.4, 10., 7.7
    bajos = [(-1.9-2.85*i, 0 if i == 1 else .95, 1.3, 2.75 if i == 1 else 1.85, True) for i in range(4)]
    altos = [(-1.9-2.85*i, 4.75, 1.1, 1.75, True) for i in range(4)]
    tapia(p, U_, -w, 0, -.6, h, .5, bajos+altos, CREMA_)
    for x, z, a, b, _ in bajos+altos:
        rosca(p, x, z, a, b, 0, .17, .06, HUESO_, False, 14)
        if z:
            lienzo(p, V, x, z, a, b, True, -.3, '#9fb2ba')
        if z == 0:
            porton(p, x, 0, a, b, -.2, PUERTA, 9, 5, 5)
        elif not p.sencilla:
            box(p, M, x, -.27, z+b/2, .06, .05, b-.02, '#f2ead8', 0)
            for k in (.33, .64):
                box(p, M, x, -.27, z+b*k, a-.02, .05, .045, '#f2ead8', 0)
            box(p, K, x, .06, z-.07, a+.5, .26, .12, HUESO_, .014)
    corrida(p, [(-w, 0), (0, 0)], gola(3.86, .34, .16), HUESO_)
    corrida(p, [(-w, -d), (-w, 0), (0, 0)], gola(h-.5, .5, .34), HUESO_)
    corrida(p, [(-w, -d), (-w, 0), (0, 0)], basamento(-.6, 1.3, .07), '#d9c39a')
    box(p, U_, -w/2, -.25, h+.3, w, .4, .7, CREMA_, .02)
    box(p, K, -w/2, -.25, h+.7, w+.08, .54, .12, HUESO_, .014)
    with en(p, -w, -d/2, giro=-90):
        laterales = [(x, z, 1.1, 1.75, True) for x in (-2.6, .4, 3.2) for z in (1.0, 4.75)]
        tapia(p, U_, -d/2, d/2-.5, -.6, h, .5, laterales, CREMA_)
        for x, z, a, b, _ in laterales:
            ventana(p, x, z, a, b, True, 0, .3, 2, 2, '#f2ead8', HUESO_, .15, .06, True, '#9fb2ba')
    with en(p, -w/2, -d, giro=180):
        tras = [(x, z, 1.1, 1.75, False) for x in (-4, 0, 4) for z in (1.0, 4.75)]
        tapia(p, U_, -w/2, w/2, -.6, h, .5, tras, CREMA_)
        for x, z, a, b, _ in tras:
            ventana(p, x, z, a, b, False, 0, .3, 2, 2, '#f2ead8', HUESO_, .12, .05, True, '#9fb2ba')
    # Tejado a dos aguas detrás del antepecho.
    a, zc = .4, h+2.0
    faldon(p, (-w-.4, -a, h+.05), (0, -a, h+.05), (0, -d/2, zc), (-w-.4, -d/2, zc), .285, .088, forro=TABLA)
    faldon(p, (0, -d-.45, h-.05), (-w-.4, -d-.45, h-.05), (-w-.4, -d/2, zc), (0, -d/2, zc), .285, .088, forro=TABLA)
    caballete(p, (-w-.4, -d/2, zc+.03), (0, -d/2, zc+.03), .17)
    p.malla(U_, [(-w+k, f, z) for k in (0, .4) for f, z in ((-.05, h-.05), (-d+.05, h-.05), (-d/2, zc-.1))], [(0, 1, 2), (5, 4, 3), (0, 2, 5, 3), (2, 1, 4, 5)], color=CREMA_)


def casa_cural(p):
    """Casa de un piso del lado derecho: cinco ventanas de arco, molduras blancas y antepecho. Origen en su esquina con la iglesia, hacia +x."""
    w, d, h = 12.4, 10., 5.1
    vanos = [(1.5+2.35*i, 0 if i == 0 else .95, 1.15, 2.95 if i == 0 else 2.15, True) for i in range(5)]
    tapia(p, U_, 0, w, -.6, h, .5, vanos, '#f2c795')
    for x, z, a, b, _ in vanos:
        rosca(p, x, z, a, b, 0, .2, .07, '#f8f4ea', False, 14)
        if z == 0:
            porton(p, x, 0, a, b, -.2, PUERTA, 9, 5, 5)
            continue
        lienzo(p, V, x, z, a, b, True, -.3, '#8fa3ad')
        if not p.sencilla:
            box(p, M, x, -.27, z+b/2, .07, .05, b-.02, PUERTA, 0)
            for k in (.3, .58):
                box(p, M, x, -.27, z+b*k, a-.02, .05, .05, PUERTA, 0)
            box(p, K, x, .07, z-.08, a+.56, .3, .13, '#f8f4ea', .014)
    corrida(p, [(0, 0), (w, 0), (w, -d)], gola(h-.42, .42, .3), '#f8f4ea')
    corrida(p, [(0, 0), (w, 0), (w, -d)], basamento(-.6, 1.25, .07), '#d9b98a')
    box(p, U_, w/2, -.25, h+.28, w, .4, .62, '#f2c795', .02)
    box(p, K, w/2, -.25, h+.64, w+.08, .54, .12, '#f8f4ea', .014)
    with en(p, w, -d/2, giro=90):
        lados_ = [(x, .95, 1.15, 2.15, True) for x in (-3.0, 0, 3.0)]
        tapia(p, U_, -d/2+.5, d/2, -.6, h, .5, lados_, '#f2c795')
        for x, z, a, b, _ in lados_:
            ventana(p, x, z, a, b, True, 0, .3, 2, 2, PUERTA, '#f8f4ea', .17, .06, True, '#8fa3ad')
    with en(p, w/2, -d, giro=180):
        tras = [(x, .95, 1.1, 1.9, False) for x in (-4, 0, 4)]
        tapia(p, U_, -w/2, w/2, -.6, h, .5, tras, '#f2c795')
        for x, z, a, b, _ in tras:
            ventana(p, x, z, a, b, False, 0, .3, 2, 2, PUERTA, '#f8f4ea', .12, .05, True, '#8fa3ad')
    a, zc = .4, h+1.95
    faldon(p, (0, -a, h+.05), (w+.4, -a, h+.05), (w+.4, -d/2, zc), (0, -d/2, zc), .285, .088, forro=TABLA)
    faldon(p, (w+.4, -d-.45, h-.05), (0, -d-.45, h-.05), (0, -d/2, zc), (w+.4, -d/2, zc), .285, .088, forro=TABLA)
    caballete(p, (0, -d/2, zc+.03), (w+.4, -d/2, zc+.03), .17)
    p.malla(U_, [(w-k, f, z) for k in (0, .4) for f, z in ((-.05, h-.05), (-d+.05, h-.05), (-d/2, zc-.1))], [(2, 1, 0), (3, 4, 5), (3, 5, 2, 0), (5, 4, 1, 2)], color='#f2c795')


def oleo(tema, w, h):
    def hacer(p):
        cuadro(p, 0, -h/2, w, h, 0, tema, .15)
    return hacer


def estacion(p):
    """Hornacina de una estación del viacrucis, con su farolito."""
    box(p, M, 0, .05, 0, .42, .1, .5, PUERTA, .012)
    p.placa(M, (0, .05, 0), [(-.27, .25), (.27, .25), (0, .5)], .12, bisel=0, color=PAR)
    box(p, L_, 0, .1, -.01, .32, .02, .4, '#e9dcc0', 0)
    if p.sencilla:
        return
    for x, h, c in ((-.08, .24, '#7a2f2a'), (.03, .28, '#e6dcc8'), (.1, .2, '#3c5577')):
        p.torno(L_, (x, .12, -.19), [(.045, 0), (.035, h*.6), (.02, h*.8)], 8, color=c)
        p.torno(L_, (x, .12, -.19+h*.8), [(.001, 0), (.024, .025), (.001, .05)], 8, color='#c98f64')
    box(p, M, .06, .125, .03, .02, .015, .32, PAR, 0)
    box(p, M, .06, .125, .11, .16, .015, .02, PAR, 0)


PARTS = dict(torre=torre, pies=pies, tramo=tramo, testero=testero, retablo=retablo, altar=altar, convento=convento, casa=casa_cural, oleo_a=oleo(2, 1.6, 1.9), oleo_b=oleo(5, 1.9, 1.5), estacion=estacion)
SIN_PISO = tuple(k for k in PARTS if k not in ('retablo', 'altar'))
LIMITES = dict(torre=(48000, 6500), pies=(26000, 2400), tramo=(12000, 900), testero=(15000, 1500), retablo=(60000, 7500), altar=(6000, 900), convento=(26000, 3600), casa=(22000, 2400), oleo_a=(5000, 500), oleo_b=(5000, 500), estacion=(1200, 120))
ALCANCE = dict(torre=1.2, pies=1.1, tramo=1.1, testero=1.1, retablo=.9, convento=1., casa=1.)
