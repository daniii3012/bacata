"""El Campín: costillas y patas de concreto, escaleras amarillas, tribuna occidental techada, torres de luz, sillas, hinchas, cancha y puestos de camisetas.

En las piezas del óvalo `f` es la distancia a la baranda de la cancha y `x` corre por la cuerda del gajo. Los hinchas miran hacia +f.
Las que llenan un gajo miden lo que dice ANCHO y se estiran al ponerlas.
"""
from math import cos, pi, radians, sin
from random import Random

import banderas
from justicia import letras
from naves import en
from sitio import *
from tallas import bola, talla, tramo as hueso

NAME, PREFIX, PITCH, PESO = 'campin', 'cam_', (60, 60), 7_000_000
B, LO, L_, E_, G_ = 'juego26', 'juego27', 'liso', 'esmalte', 'juego30'
CON, CON_C, CON_H = '#b9b1a1', '#cdc6b7', '#98907f'
AMAR, AMAR_H, PARDO, GRIS, BLANCO, NEGRO = '#e2b236', '#c4932a', '#5a4438', '#8f979b', '#eeece4', '#2b2b2e'
AZUL, ROJO = '#2f55a0', '#bb3430'
ANCHO = 7.2


def viga(p, pts, w, c=CON, x=0., m=K, b=.03):
    """Perfil (f, z) de concreto con su grueso a lo largo de x."""
    p.moldura(m, (x, 0, 0), pts, w, bisel=b, color=c)


# ------------------------------------------------------------------ el óvalo
def costilla(p):
    """Columna, ménsula de la galería, costilla inclinada bajo las gradas altas y el brazo del techo."""
    viga(p, [(18.9, -.2), (18.9, 8.1), (19.75, 8.1), (19.75, -.2)], .6)
    viga(p, [(18.9, 7.05), (18.9, 8.1), (27.75, 8.1), (27.75, 7.72), (24.2, 7.2)], .46, CON_C)
    viga(p, [(18.95, 7.9), (18.95, 8.72), (30.6, 15.28), (30.75, 15.28), (30.75, 14.8), (19.9, 7.9)], .5, CON_C)
    viga(p, [(30.3, 15.1), (30.78, 15.1), (31.32, 18.75), (30.98, 18.75)], .34)
    viga(p, [(31.45, 18.2), (31.45, 18.74), (22.6, 19.9), (22.6, 19.72), (30.9, 18.1)], .26, CON_C)
    if not p.sencilla:
        for z in (2.6, 5.2):
            viga(p, [(18.88, z), (18.88, z+.05), (19.77, z+.05), (19.77, z)], .62, CON_H, b=0)
        box(p, K, 0, 27.6, 8.02, .7, .5, .3, CON_C, .03)


def costilla_alta(p):
    """La de occidente: sigue de largo bajo los palcos y sostiene la cercha del techo."""
    viga(p, [(18.9, -.2), (18.9, 8.1), (19.75, 8.1), (19.75, -.2)], .7)
    viga(p, [(18.9, 7.05), (18.9, 8.1), (27.75, 8.1), (27.75, 7.72), (24.2, 7.2)], .46, CON_C)
    viga(p, [(18.95, 7.7), (18.95, 8.72), (30.5, 15.1), (36.5, 16.5), (36.5, 16.0), (30.9, 14.1), (20.2, 7.7)], .6, CON_C)
    viga(p, [(36.1, 16.2), (36.6, 16.2), (36.6, 24.4), (36.2, 24.4)], .42)
    # Cercha blanca: cordones, diagonales y el filo de adelante.
    n = 5 if p.sencilla else 9
    arriba, abajo = lambda t: (36.5-21.6*t, 24.3+1.5*t), lambda t: (36.5-21.6*t, 22.3+3.3*t)
    for g in (arriba, abajo):
        p.tubo(E_, [(0, *g(i/4)) for i in range(5)], .11, 8, color=BLANCO)
    for i in range(n):
        a, b = i/n, (i+1)/n
        p.tubo(E_, [(0, *abajo(a)), (0, *arriba((a+b)/2)), (0, *abajo(b))], .055, 6, color=BLANCO)


def pata(p):
    """Dos brazos en V que salen del piso y reciben la galería en los filos del gajo."""
    p.caja(K, (0, 27.3, .2), (1.5, .95, .7), color=CON_H, bisel=.04, afina=(.8, .8))
    for s in S:
        a, b = (s*.22, .3), (s*3.42, 7.7)
        p.placa(K, (0, 27.02, 0), [(a[0]-.28, a[1]), (a[0]+.34, a[1]), (b[0]+.3, b[1]), (b[0]-.34, b[1])], .56, bisel=.03, color=CON_C)


def corona(p):
    """Remate: antepecho de concreto y la banda de varillas negras que se ve desde la calle."""
    w = 7.7
    box(p, K, 0, 30.42, 15.55, w, .22, 1.5, CON_C, .02)
    box(p, K, 0, 30.5, 16.34, w, .46, .14, CON, .02)
    box(p, K, 0, 30.62, 14.95, w, .3, .34, CON, .02)
    for z in (16.9, 18.3):
        box(p, E_, 0, 30.72+(z-16.3)*.14, z, w, .07, .09, NEGRO, 0)
    n = 13 if p.sencilla else 32
    for i in range(n):
        x = -w/2+w*(i+.5)/n
        k = .1 if p.sencilla else .035
        p.caja(E_, (x, 30.83, 17.5), (k, .035, 2.2), color=NEGRO, bisel=0, cabeceo=8)


def reja(p):
    """Zócalo de lámina parda y varillas: cierra el bajo de las gradas entre pata y pata."""
    box(p, E_, 0, 27.3, .55, ANCHO, .06, 1.1, PARDO, 0)
    for z in (1.12, 2.5):
        box(p, E_, 0, 27.3, z, ANCHO, .09, .07, PARDO, 0)
    n = 12 if p.sencilla else 46
    for i in range(n):
        box(p, E_, -ANCHO/2+ANCHO*(i+.5)/n, 27.3, 1.85, .09 if p.sencilla else .03, .03, 1.5, PARDO, 0)


def escalera(p):
    """Dos tramos pegados, cada uno de veinte escalones, colgados por fuera de la galería."""
    n, m, d = 20, 3., 1.2
    paso, sube = 2*m/n, 4.2/n
    for (f0, f1), z0, s in (((29.4, 30.7), 0, -1), ((28., 29.3), 4.2, 1)):
        fm, w = (f0+f1)/2, f1-f0
        for i in range(n):
            x = -s*(m-paso*(i+.5))
            z = z0+sube*(i+1)
            box(p, K, x, fm, z-.035, paso+.03, w-.1, .07, CON_C, 0 if p.sencilla else .006)
            if not p.sencilla:
                box(p, E_, x-s*(paso/2-.02), fm, z+.001, .05, w-.14, .008, AMAR, 0)
        for f in (f0+.06, f1-.06):
            # Gualdera amarilla que sigue la pendiente.
            a, b = -s*m, s*m
            pts = [(a, z0-.12), (a, z0+.2), (b, z0+4.34), (b, z0+3.9)]
            p.placa(E_, (0, f-.035, 0), pts if s > 0 else pts[::-1], .07, bisel=0, color=AMAR_H)
            for h in ((1.0,) if p.sencilla else (.38, .7, 1.0)):
                p.tubo(E_, [(a, f, z0+h), (b, f, z0+4.2+h)], .03 if h == 1. else .018, 6, color=AMAR)
            for i in range(0, n+1, 5 if p.sencilla else 2):
                x = -s*(m-paso*i)
                p.tubo(E_, [(x, f, z0+sube*i), (x, f, z0+sube*i+1.0)], .022, 6, color=AMAR)
    # Descansos y sus barandas.
    box(p, K, -m-d/2, 29.35, 4.13, d, 2.7, .14, CON_C, .02)
    box(p, K, m+d/2, 28.5, 8.33, d, 1.7, .14, CON_C, .02)
    for h in ((1.,) if p.sencilla else (.38, .7, 1.)):
        r = .03 if h == 1. else .018
        p.tubo(E_, [(-m, 30.65, 4.2+h), (-m-d, 30.65, 4.2+h), (-m-d, 28.04, 4.2+h), (-m, 28.04, 4.2+h)], r, 6, color=AMAR)
        p.tubo(E_, [(m, 29.26, 8.4+h), (m+d, 29.26, 8.4+h), (m+d, 27.9, 8.4+h)], r, 6, color=AMAR)
    for x, f, z in ((-m-d, 30.65, 4.2), (-m-d, 29.35, 4.2), (-m-d, 28.04, 4.2), (m+d, 29.26, 8.4), (m+d, 28., 8.4)):
        p.tubo(E_, [(x, f, z), (x, f, z+1)], .022, 6, color=AMAR)
    for f in (30.55, 28.15):
        box(p, E_, -m-d+.1, f, 2.05, .16, .16, 4.1, AMAR_H, .01)
    box(p, E_, m+d-.1, 29.2, 4.15, .16, .16, 8.3, AMAR_H, .01)


def palcos(p):
    """Gajo de occidente, detrás de las últimas gradas: dos pisos de vidrio hacia la cancha y el lomo blanco hacia la calle."""
    w = 7.5
    viga(p, [(30.3, 15.0), (30.3, 15.5), (36.3, 16.9), (36.6, 16.9), (36.6, 16.45)], w, '#dcdcd6', b=0)
    box(p, K, 0, 33., 16.95, w, 7.2, .26, CON_C, .02)
    box(p, K, 0, 32.8, 20.1, w, 6.8, .3, CON_C, .02)
    for z0, h in ((17.1, 2.84), (20.25, 2.5)):
        n = 3 if p.sencilla else 5
        p.caja('juego29', (0, 29.75, z0+h/2), (w, .05, h), bisel=0, cabeceo=6, color='#ffffff')
        for i in range(n+1):
            p.caja(E_, (-w/2+w*i/n, 29.7, z0+h/2), (.08, .12, h), color='#d6dadb', bisel=0, cabeceo=6)
        box(p, E_, 0, 29.62, z0+.06, w, .16, .14, '#d6dadb', .01)
    # Lomo: paneles claros, una cinta de ventanas y su alero.
    for z, h in ((18., 2.5), (22.9, 2.5)):
        for i in range(1 if p.sencilla else 4):
            k = 1 if p.sencilla else 4
            box(p, L_, -w/2+w*(i+.5)/k, 36.5, z, w/k-.02, .18, h, '#e7e5dd', 0 if p.sencilla else .012)
    p.caja('juego29', (0, 36.46, 20.45), (w, .06, 2.4), bisel=0, color='#ffffff')
    for i in range(3 if p.sencilla else 6):
        k = 2 if p.sencilla else 5
        box(p, E_, -w/2+w*i/k, 36.52, 20.45, .07, .12, 2.4, '#c9cdce', 0)
    box(p, E_, 0, 36.75, 24.3, w, .5, .34, '#c9ced0', .02)
    box(p, 'juego29', 0, 33, 23.5, w, .02, .02, '#ffffff', 0)


def ascensor(p):
    """Torre de vidrio azul que sube a los palcos."""
    h = 24.6
    for x in S:
        for f in (32.8, 35.2):
            box(p, E_, x*1.2, f, h/2, .16, .16, h, '#5f7d93', .01)
    n = 6 if p.sencilla else 12
    for i in range(n+1):
        z = .1+(h-.2)*i/n
        for f in (32.8, 35.2):
            box(p, E_, 0, f, z, 2.3, .09, .12, '#5f7d93', 0)
        for x in S:
            box(p, E_, x*1.2, 34, z, .09, 2.3, .12, '#5f7d93', 0)
    for i in range(n):
        z, a = .1+(h-.2)*(i+.5)/n, (h-.2)/n-.14
        for f in (32.82, 35.18):
            box(p, V, 0, f, z, 2.2, .03, a, '#9fc4d6', 0)
        for x in S:
            box(p, V, x*1.18, 34, z, .03, 2.2, a, '#9fc4d6', 0)
    box(p, K, 0, 34, h+.1, 2.9, 2.9, .26, CON_C, .03)
    box(p, K, 0, 32.2, 8.25, 2.4, 1.4, .2, CON_C, .02)


def porton(p):
    """Puerta principal: dos machones de concreto y el muro del nombre."""
    for s in S:
        box(p, K, s*4.3, 31.1, 4.4, 1.75, 3.7, 9, CON_C, .05)
        for z in (1.6, 3.2, 4.8, 6.4):
            box(p, K, s*4.3, 32.96, z, 1.77, .05, .06, CON_H, 0, fino=True)
    box(p, K, 0, 31.35, 7.45, 12.4, 3.34, 2.9, CON_C, .05)
    box(p, K, 0, 31.35, 9.02, 13., 3.8, .3, CON, .04)
    box(p, K, 0, 31.3, 5.95, 7., 3.1, .24, CON, .03)
    letras(p, 'EL CAMPÍN', 0, 33.03, 6.5, 1.25, NEGRO, .07)
    letras(p, 'ESTADIO NEMESIO CAMACHO', 0, 33.03, 8.12, .42, ROJO, .05)
    # Tres astas encima.
    for x in (-4.6, 0, 4.6):
        p.torno(E_, (x, 31.3, 9.1), [(.07, 0), (.045, 8), (.08, 8.02), (.01, 8.16)], 10, color=BLANCO)
    for s in S:
        box(p, 'luz', s*1.9, 31.6, 5.8, 1.5, .5, .05, '#ffe9c0', 0)


def boca(nombre):
    def hacer(p):
        for s in S:
            box(p, K, s*2.9, 28.1, 3.2, .9, 1.8, 6.6, CON_C, .04)
        box(p, K, 0, 28.1, 5.5, 6.7, 1.9, 1.9, CON_C, .04)
        box(p, K, 0, 28.1, 6.52, 7., 2.2, .22, CON, .03)
        box(p, E_, 0, 29.1, 5.5, 5.9, .05, 1.35, AMAR, .01)
        letras(p, nombre, 0, 29.12, 5.06, .84, NEGRO, .05)
        box(p, 'luz', 0, 28.3, 4.52, 2.6, .5, .05, '#ffe9c0', 0)
    return hacer


def torre(p):
    """Torre de luz: cuatro parales arriostrados, dos balcones y el tablero de reflectores vuelto hacia la cancha (-f)."""
    h, a = 45., .85
    for x in S:
        for f in S:
            box(p, K, x*a, f*a, .5, .9, .9, 1.4, CON_H, .04)
            p.tubo(E_, [(x*a, f*a, .8), (x*a, f*a, h)], .14, 8, color='#dedfd9')
    n = 9 if p.sencilla else 18
    for i in range(n):
        z0, z1 = 1.4+(h-1.6)*i/n, 1.4+(h-1.6)*(i+1)/n
        for s in S:
            p.tubo(E_, [(-a, s*a, z0), (a, s*a, z1)] if i % 2 else [(a, s*a, z0), (-a, s*a, z1)], .05, 5, color='#cfd1cb')
            p.tubo(E_, [(s*a, -a, z0), (s*a, a, z1)] if i % 2 else [(s*a, a, z0), (s*a, -a, z1)], .05, 5, color='#cfd1cb')
            if not p.sencilla:
                p.tubo(E_, [(-a, s*a, z1), (a, s*a, z1)], .045, 5, color='#cfd1cb')
                p.tubo(E_, [(s*a, -a, z1), (s*a, a, z1)], .045, 5, color='#cfd1cb')
    for z in (30.5, 38.):
        box(p, H, 0, 0, z, 3.2, 3.2, .1, GRIS, .01)
        for s in S:
            for k in (.55, 1.05):
                box(p, E_, 0, s*1.58, z+k, 3.2, .05, .05, GRIS, 0)
                box(p, E_, s*1.58, 0, z+k, .05, 3.2, .05, GRIS, 0)
    # Escalera de gato.
    for s in S:
        p.tubo(E_, [(s*.22, 1.02, 1.5), (s*.22, 1.02, h)], .03, 5, color=AMAR_H)
    for i in range(0 if p.sencilla else 90):
        box(p, E_, 0, 1.02, 1.8+i*.48, .44, .03, .03, AMAR_H, 0)
    filas, cols = 5, 7
    for j in range(filas):
        z = 40.6+j*1.15
        f = -1.5-j*.26
        box(p, E_, 0, f+.3, z-.5, 8.6, .1, .12, GRIS, 0)
        for i in range(cols):
            x = (i-(cols-1)/2)*1.2
            with en(p, x, f, z):
                p.caja(E_, (0, .12, 0), (.95, .34, .78), color='#3f4447', bisel=.03, cabeceo=-16)
                p.caja('luz', (0, -.07, .05), (.82, .03, .66), color='#fff3d8', bisel=0, cabeceo=-16)
    for s in S:
        p.tubo(E_, [(s*4.2, -1.1, 39.9), (s*4.2, -2.3, 45.4)], .08, 6, color=GRIS)
        p.tubo(E_, [(s*4.2, -1.6, 42), (s*a, -a, 42)], .07, 6, color=GRIS)
        p.tubo(E_, [(s*4.2, -2.2, 45), (s*a, -a, 44.8)], .07, 6, color=GRIS)


def reflector(p):
    """Par de reflectores del filo del techo. Alumbran hacia +f."""
    for s in S:
        p.caja(E_, (s*.55, 0, 0), (.8, .3, .5), color='#3f4447', bisel=.03, cabeceo=-28)
        p.caja('luz', (s*.55, .16, -.06), (.68, .03, .4), color='#fff3d8', bisel=0, cabeceo=-28)
        p.tubo(E_, [(s*.55, 0, .2), (s*.55, -.1, .5)], .03, 5, color=GRIS, fino=True)


def sillas(p):
    """Cuatro sillas plásticas. El frente da hacia +f y la huella queda en z = 0; nacen en el borde de atrás de la huella."""
    if p.sencilla:
        p.malla(G_, [(-1.02, .36, .42), (1.02, .36, .42), (1.02, .03, .4), (-1.02, .03, .4), (1.02, .0, .78), (-1.02, .0, .78), (-1.02, .36, .3), (1.02, .36, .3)], [(0, 1, 2, 3), (3, 2, 4, 5), (6, 7, 1, 0)])
        return
    for i in range(4):
        x = -.78+.52*i
        w = .22
        # Asiento y espaldar de una sola concha, con labio redondeado.
        perfil = [(.4, .36), (.385, .405), (.34, .42), (.16, .4), (.09, .42), (.05, .5), (.015, .7), (.02, .775), (.0, .78), (-.01, .7), (.02, .49), (.07, .385), (.16, .37), (.33, .385), (.37, .36)]
        p.moldura(G_, (x, 0, 0), perfil, w*2, bisel=.012, color='#ffffff', suave=50)
        for s in S:
            p.moldura(G_, (x+s*(w-.008), 0, 0), [(.36, .42), (.14, .41), (.07, .46), (.03, .62), (.05, .62), (.1, .48), (.16, .445), (.36, .445)], .016, color='#ffffff')
        box(p, E_, x, .17, .19, .05, .09, .38, '#4a4c50', .006)


# ------------------------------------------------------------------ la hinchada
PIELES = ('#8c614a', '#ab7e62', '#c9a085', '#6b4938', '#d3ab8d')
CAMISA = (LO, '#ffffff')


def figura(az, hace):
    """Partes y colores de un hincha. La camiseta toma el tinte de la copia."""
    piel, pelo, pant = az.choice(PIELES), az.choice(('#1e1815', '#2b211b', '#3a2c22')), az.choice(('#2b3648', '#3a3a3e', '#4a5a72', '#22262c'))
    o, k = [], az.uniform(-.03, .03)
    sienta = hace in ('sienta', 'vuela', 'maneja')
    hip = .5 if sienta else .92+k
    hom = hip+.48
    for s in S:
        if sienta:
            o += [(lambda b, s=s: (hueso(b, (s*.09, .02, hip), (s*.11, .4, hip), .085, .065, 8), hueso(b, (s*.11, .4, hip), (s*.1, .37, .07), .062, .045, 8)), pant), (lambda b, s=s: hueso(b, (s*.1, .36, .04), (s*.1, .5, .035), .045, .035, 8), '#2b2b2e')]
        else:
            ab = .1 if hace != 'salta' else .13
            o += [(lambda b, s=s: (hueso(b, (s*.09, 0, hip), (s*ab, .05, .5), .092, .066, 8), hueso(b, (s*ab, .05, .5), (s*(ab+.01), -.02, .09), .064, .045, 8)), pant), (lambda b, s=s: hueso(b, (s*(ab+.01), -.04, .045), (s*(ab+.03), .13, .035), .045, .035, 8), '#2b2b2e')]
    o += [(lambda b: (hueso(b, (0, 0, hip+.02), (0, .01, hom-.12), .135, .15, 12), hueso(b, (-.15, 0, hom-.03), (.15, 0, hom-.03), .075, .075, 10)), CAMISA)]
    for s in S:
        h = (s*.19, 0, hom-.03)
        if hace in ('salta', 'vuela'):
            c, m = (s*az.uniform(.27, .36), .06, hom+.2), (s*az.uniform(.12, .34), .1, hom+.5)
        elif hace == 'aplaude':
            c, m = (s*.27, .1, hom-.27), (s*.045, .33, hom-.13+k)
        elif hace == 'bufanda':
            c, m = (s*.3, .08, hom+.16), (s*.27, .1, hom+.43)
        elif hace == 'maneja':
            c, m = (s*.27, .12, hom-.26), (s*.12, .42, hom-.2)
        elif hace == 'sienta':
            c, m = (s*.25, .05, hom-.3), (s*.11, .36, hip+.1)
        else:
            c, m = (s*.25, -.02, hom-.31), (s*.2, .2, hom-.42)
        mitad = tuple((a*.45+b*.55) for a, b in zip(h, c))
        o += [(lambda b, h=h, q=mitad: hueso(b, h, q, .068, .058, 8), CAMISA), (lambda b, q=mitad, c=c, m=m: (hueso(b, q, c, .05, .044, 8), hueso(b, c, m, .042, .033, 8), bola(b, m, .047)), piel)]
    z = hom+.2
    o += [(lambda b: (hueso(b, (0, .0, hom), (0, .015, z-.05), .052, .05, 8), bola(b, (0, .02, z+.03), (.08, .095, .115)), bola(b, (0, .11, z+.02), (.014, .022, .026))), piel), (lambda b: (bola(b, (0, -.012, z+.075), (.09, .1, .1)), bola(b, (0, -.04, z+.02), (.084, .08, .09))), pelo)]
    if az.random() < .3:
        o += [(lambda b: (bola(b, (0, .0, z+.095), (.098, .11, .08)), hueso(b, (-.05, .1, z+.075), (.05, .1, z+.075), .024, .024, 8), hueso(b, (-.03, .15, z+.068), (.03, .15, z+.068), .02, .02, 8)), CAMISA)]
    return o


def manga(p, m, aros, n, c, tapa=True):
    """Tubo de pocas caras por aros (x, f, z, ancho, fondo): de lejos redondea sin pesar."""
    pts = [(x+a*sin(2*pi*(k+.5)/n), f+b*cos(2*pi*(k+.5)/n), z) for x, f, z, a, b in aros for k in range(n)]
    caras = [(i*n+(k+1) % n, i*n+k, i*n+n+k, i*n+n+(k+1) % n) for i in range(len(aros)-1) for k in range(n)]
    p.malla(m, pts, caras+([tuple(range(len(pts)-1, len(pts)-n-1, -1))] if tapa else []), color=c, suave=70)


def bulto(p, hace, hip, hom, pant, piel, brazo):
    """Hincha para verlo de lejos: cuerpo, cabeza y brazos redondos en unas sesenta caras."""
    if hace in ('sienta', 'vuela', 'maneja'):
        for s in S:
            manga(p, L_, [(s*.1, .47, .04, .05, .06), (s*.1, .44, .5, .07, .08)], 3, pant)
            p.malla(L_, [(s*.1-.08, -.02, .58), (s*.1+.08, -.02, .58), (s*.1+.07, .48, .56), (s*.1-.07, .48, .56)], [(0, 1, 2, 3)], color=pant)
    else:
        for s in S:
            manga(p, L_, [(s*.12, 0, .02, .05, .07), (s*.09, 0, hip+.02, .09, .1)], 3, pant, False)
    manga(p, LO, [(0, 0, hip-.04, .16, .12), (0, .01, hom-.1, .195, .125), (0, 0, hom+.05, .09, .06)], 5, '#ffffff', False)
    manga(p, L_, [(0, .02, hom+.02, .06, .06), (0, .03, hom+.22, .082, .1)], 5, piel, False)
    manga(p, L_, [(0, -.032, hom+.12, .095, .095), (0, .0, hom+.24, .106, .122), (0, -.01, hom+.335, .06, .075)], 5, '#231c18')
    for s in S:
        codo, punta = {'salta': ((.3, .06, .2), (.24, .1, .5)), 'vuela': ((.3, .06, .2), (.24, .1, .5)), 'maneja': ((.27, .12, -.26), (.12, .42, -.2)), 'bufanda': ((.3, .08, .16), (.27, .1, .43)), 'aplaude': ((.27, .1, -.27), (.05, .33, -.13))}.get(hace, ((.25, .05, -.3), (.12, .34, -.36)))
        manga(p, LO, [(s*.17, 0, hom-.05, .06, .06), (s*(.17*.5+codo[0]*.5), codo[1]*.5, hom+codo[2]*.5, .055, .055)], 3, '#ffffff', False)
        manga(p, L_, [(s*(.17*.5+codo[0]*.5), codo[1]*.5, hom+codo[2]*.5, .045, .045), (s*(codo[0]*.3+punta[0]*.7), codo[1]*.3+punta[1]*.7, hom+codo[2]*.3+punta[2]*.7, .042, .042)], 3, brazo, False)


def rotulo(texto, c):
    """Nombre de la tribuna pintado en el muro de abajo. Va en f = 17.04 y mira hacia +f."""
    def hacer(p):
        letras(p, texto, 0, 17.02, 4.1, 1.7, c, .012)
        box(p, L_, 0, 17.02, 3.62, 5.6, .014, .16, c, 0)
    return hacer


def grupo(nombre, haceres, semilla):
    """Cuatro hinchas, cada uno delante de su silla."""
    def hacer(p):
        for i, hace in enumerate(haceres):
            az = Random(f'{semilla}{i}')
            x, f, s = -.78+.52*i+az.uniform(-.03, .03), (.17 if hace == 'sienta' else .57+az.uniform(-.05, .05)), az.uniform(.94, 1.05)
            with en(p, x, f, 0, giro=az.uniform(-12, 12), escala=s):
                if not p.sencilla:
                    partes = figura(az, hace)
                    talla(p, f'hin{semilla}{i}', [a for a, _ in partes], [c for _, c in partes], grano=.014, caras=1000, suave=2)
                else:
                    az.random()
                    hip = .5 if hace == 'sienta' else .9
                    hom = hip+.48
                    pant = az.choice(('#2b3648', '#3a3a3e', '#4a5a72'))
                    bulto(p, haceres[i], hip, hom, pant, az.choice(PIELES), PIELES[i])
                if hace == 'bufanda':
                    z = (.5 if hace == 'sienta' else .92)+.93
                    k = 1 if p.sencilla else 6
                    for j in range(k*2):
                        w = .78/(k*2)
                        u = -.39+w*(j+.5)
                        p.caja(LO if j % 2 == 0 or p.sencilla else 'tela', (u, .12, z-.05*(1-(u/.39)**2)), (w+.004, .012, .17), color='#ffffff' if j % 2 == 0 or p.sencilla else '#f1ecdf', bisel=0)
    hacer.__doc__ = nombre
    return hacer


def trapo(texto, c0, c1):
    """Tela pintada a mano que cuelga del antepecho. Cara hacia +f, colgada de z = 0."""
    def hacer(p):
        w, h, n = 9.4, 1.5, 4 if p.sencilla else 22
        z = lambda u, v: (-h*v-.07*sin(pi*((u*4) % 1)))
        f = lambda u, v: .03+.05*v*sin(u*21)
        for v0, v1, c in ((0, .16, c1), (.16, .86, c0), (.86, 1, c1)):
            pts = [(-w/2+w*i/n, f(i/n, v), z(i/n, v)) for v in (v0, v1) for i in range(n+1)]
            p.malla('tela', pts, [(i, i+1, n+2+i, n+1+i) for i in range(n)], color=c, suave=70)
        letras(p, texto, 0, .085, -1.16, .74, c1, .006)
        for i in range(5):
            x = -w/2+w*i/4
            p.tubo(L_, [(x, .03, 0), (x, -.06, .35)], .012, 4, color='#e9e2d0', fino=True)
    return hacer


def bombo(p):
    """El bombo de la barra en su atril."""
    p.torno(E_, (0, -.24, .95), [(.44, 0), (.44, .48)], 24, cabeceo=-90, color=BLANCO)
    for f in (-.27, .25):
        p.torno(E_, (0, f-.02, .95), [(.46, 0), (.46, .05)], 24, cabeceo=-90, color=AZUL)
    for s in S:
        p.tubo(I, [(s*.5, .2, 0), (-s*.1, 0, .55), (-s*.42, -.1, .9)], .025, 6, color=NEGRO)


# ------------------------------------------------------------------ la cancha
def arco(p):
    """Portería reglamentaria con su malla. Mira hacia +f."""
    w, h, d = 3.66, 2.44, 2.
    p.tubo(E_, [(-w, 0, 0), (-w, 0, h), (w, 0, h), (w, 0, 0)], .06, 12, color='#f6f6f2')
    for s in S:
        p.tubo(E_, [(s*w, 0, h), (s*w, -.8, h-.02), (s*w, -d, .03), (s*w, 0, .03)], .03, 6, color='#cfd3d4')
    p.tubo(E_, [(-w, -d, .03), (w, -d, .03)], .03, 6, color='#cfd3d4')
    m = (7, 4) if p.sencilla else (36, 13)
    e = .012 if p.sencilla else .006
    hilo = lambda a, b: p.tubo('tela', [a, b], e, 3, color='#f4f4ef')
    for i in range(1, m[0]):
        x = -w+2*w*i/m[0]
        hilo((x, -.0, h), (x, -.8, h-.02))
        hilo((x, -.8, h-.02), (x, -d, .03))
    for j in range(1, m[1]):
        t = j/m[1]
        q = (-.8*t*2, h) if t < .5 else (-.8-(d-.8)*(t-.5)*2, h-(h-.03)*(t-.5)*2)
        hilo((-w, q[0], q[1]), (w, q[0], q[1]))
        for s in S:
            hilo((s*w, 0, h*t), (s*w, -.8-(d-.8)*(1-t), h*t))
            if not p.sencilla:
                hilo((s*w, -d*t, .03), (s*w, -d*t if d*t < .8 else -d*t, h if d*t < .8 else h*(d-d*t)/(d-.8)))


def banca(p):
    """Banca de suplentes bajo su cubierta azul. Mira hacia +f."""
    w = 9.
    arcos = [(-.75+1.45*(1-cos(t)), 1.1+1.15*sin(t)) for t in (pi/2*i/8 for i in range(9))]
    perfil = [(-.75, 0), (-.75, 1.1)]+[(-.75+1.5*(1-cos(pi/2*i/8)), 1.1+1.1*sin(pi/2*i/8)) for i in range(9)]
    fuera = [(f-.03, z+.02) for f, z in perfil]
    p.moldura(E_, (0, 0, 0), perfil+fuera[::-1], w, color='#2f6fb2', suave=50)
    for x in (-w/2, -w/4, 0, w/4, w/2):
        p.tubo(E_, [(x, f, z) for f, z in perfil], .035, 6, color='#e9eaea')
    for i in range(3 if p.sencilla else 11):
        k = 3 if p.sencilla else 11
        with en(p, -w/2+w*(i+.5)/k, -.5, 0):
            p.moldura(E_, (0, 0, 0), [(.5, .42), (.46, .47), (.12, .45), (.04, .62), (.0, 1.05), (-.05, 1.05), (-.02, .6), (.08, .4)], (w/k-.16), bisel=.015, color='#26282c', suave=50)
            box(p, E_, 0, .2, .2, .08, .2, .4, GRIS, 0)
    box(p, K, 0, .1, .03, w+.3, 2., .1, CON_H, .01)


def valla(texto, c0, c1, alto=.42):
    """Valla de luces al borde de la cancha: 4 m. Mira hacia +f."""
    def hacer(p):
        box(p, E_, 0, -.05, .46, 3.98, .12, .92, NEGRO, .01)
        box(p, L_, 0, .02, .47, 3.9, .02, .8, c0, 0)
        letras(p, texto, 0, .03, .47-alto/2, alto, c1, .004)
        for s in S:
            p.tubo(E_, [(s*1.6, -.1, .8), (s*1.6, -.5, .02)], .025, 5, color=GRIS, fino=True)
    return hacer


def tablero(p):
    """Marco del tablero electrónico sobre la corona norte. La pantalla la pinta el juego."""
    w, h = 13., 6.6
    for s in S:
        p.tubo(E_, [(s*4.6, .8, -3.4), (s*4.6, .5, h)], .16, 8, color=GRIS)
        p.tubo(E_, [(s*4.6, 2.6, -3.), (s*4.6, .6, h*.7)], .1, 6, color=GRIS)
    box(p, E_, 0, .25, h/2, w, .5, h, '#26292c', .05)
    for z in (.12, h-.12):
        box(p, E_, 0, -.04, z, w, .1, .24, '#3a3e42', 0)
    for s in S:
        box(p, E_, s*(w/2-.12), -.04, h/2, .24, .1, h, '#3a3e42', 0)
    for i in range(0 if p.sencilla else 5):
        box(p, E_, 0, .54, 1+i*1.15, w-.6, .05, .1, '#3a3e42', 0)


def balon(p):
    n = 1 if p.sencilla else 2
    bm_pts, caras = [], []
    f = (1+5**.5)/2
    vs = [(-1, f, 0), (1, f, 0), (-1, -f, 0), (1, -f, 0), (0, -1, f), (0, 1, f), (0, -1, -f), (0, 1, -f), (f, 0, -1), (f, 0, 1), (-f, 0, -1), (-f, 0, 1)]
    tr = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    u = lambda q: tuple(c*.11/sum(k*k for k in q)**.5 for c in q)
    negro, blanco = [], []
    for a, b, c in tr:
        A, B_, C_ = vs[a], vs[b], vs[c]
        if n == 1:
            blanco.append((A, B_, C_))
            continue
        m = lambda p_, q_, t: tuple(x+(y-x)*t for x, y in zip(p_, q_))
        for P_, Q_, R_ in ((A, B_, C_), (B_, C_, A), (C_, A, B_)):
            negro.append((P_, m(P_, Q_, .33), m(P_, R_, .33)))
        g = tuple((x+y+z)/3 for x, y, z in zip(A, B_, C_))
        h = [m(A, B_, .33), m(A, B_, .67), m(B_, C_, .33), m(B_, C_, .67), m(C_, A, .33), m(C_, A, .67)]
        blanco += [(g, h[i], h[(i+1) % 6]) for i in range(6)]
    for lista, c in ((blanco, '#f4f4f0'), (negro, '#1d1d20')):
        if lista:
            p.malla(L_, [u(q) for t in lista for q in t], [(3*i, 3*i+1, 3*i+2) for i in range(len(lista))], color=c, suave=80)


# ------------------------------------------------------------------ la previa
CAMISETA = [(-.17, 0), (-.17, .36), (-.3, .27), (-.36, .39), (-.14, .56), (-.06, .54), (0, .5), (.06, .54), (.14, .56), (.36, .39), (.3, .27), (.17, .36), (.17, 0)]
EQUIPOS = (('#2b55a8', '#f1efe8'), ('#c0332e', '#f1efe8'), ('#e9bd34', '#2b55a8'), ('#f1efe8', '#c0332e'), ('#2f7a4c', '#f1efe8'))


def prenda(p, x, f, z, c, k=1., giro=0., numero=None):
    """Camiseta colgada de su gancho."""
    with en(p, x, f, z, giro=giro, escala=k):
        p.placa('tela', (0, 0, -.56), CAMISETA, .02, bisel=0, color=c[0])
        if not p.sencilla:
            p.placa('tela', (0, .02, -.56), [(-.17, .0), (-.17, .03), (.17, .03), (.17, .0)], .004, bisel=0, color=c[1])
            for s in S:
                p.placa('tela', (0, .02, -.56), [(s*.3, .27), (s*.36, .39), (s*.342, .4), (s*.283, .285)], .004, bisel=0, color=c[1])
            p.placa('tela', (0, .021, -.56), [(-.06, .54), (0, .47), (.06, .54), (.045, .555), (0, .5), (-.045, .555)], .004, bisel=0, color=c[1])
            letras(p, numero or '10', 0, .022, -.37, .15, c[1], .002)
            p.tubo(I, [(-.14, .01, .0), (0, .01, .05), (.14, .01, .0)], .006, 4, color=GRIS)


def toldo(p, c0, c1, w=3., d=1.9, z=2.5):
    for s in S:
        for f in (-.8, .75):
            p.tubo(I, [(s*1.35, f, 0), (s*1.35, f, z-.05 if f > 0 else z+.28)], .024, 6, color='#9aa0a3')
    k = 8
    for i in range(k):
        x = -w/2+w*(i+.5)/k
        p.caja(LO if i % 2 == 0 else 'tela', (x, -.02, z+.12), (w/k, d, .02), bisel=0, cabeceo=-11, color=c0 if i % 2 == 0 else c1)


def camisetas(p):
    """Puesto de camisetas: dos varas llenas, bufandas y gorras en la mesa."""
    toldo(p, '#2b55a8', '#f1efe8')
    az = Random(4)
    for z, f in ((2.28, .72), (1.52, .78)):
        p.tubo(I, [(-1.35, f, z+.05), (1.35, f, z+.05)], .016, 5, color=GRIS)
        m = 4 if p.sencilla else 5
        for i in range(m):
            prenda(p, -1.08+2.16*i/(m-1), f+.01, z, EQUIPOS[(i+(1 if z < 2 else 0)) % 3 if az.random() < .8 else 3+i % 2], .74, az.uniform(-7, 7), str(az.choice((7, 9, 10, 11, 5, 1))))
    for s in S:
        for i in range(2 if p.sencilla else 5):
            c = EQUIPOS[i % 3]
            f = -.6+1.15*i/(1 if p.sencilla else 4)
            with en(p, s*1.38, f, 0, giro=s*90):
                box(p, 'tela', 0, .0, 1.55, .17, .02, 1.25, c[0], 0)
                for j in range(0 if p.sencilla else 4):
                    box(p, 'tela', 0, .0, 1.06+j*.3, .172, .024, .1, c[1], 0)
    box(p, M, 0, -.1, .8, 2.5, .8, .05, '#a9794c', .008)
    box(p, 'tela', 0, .31, .42, 2.5, .02, .76, '#c0332e', 0)
    for i in range(5 if p.sencilla else 12):
        x, f = -1.05+2.1*(i % 6)/5, -.3+.34*(i//6)
        c = EQUIPOS[i % 4][0]
        p.torno('tela', (x, f, .82), [(.1, 0), (.1, .05), (.075, .1), (.001, .125)], 12, color=c, suave=70)
        box(p, 'tela', x, f+.12, .835, .13, .1, .012, c, 0, fino=True)


def banderolas(p):
    """Carrito de banderas, cornetas y gorros."""
    az = Random(8)
    box(p, M, 0, 0, .55, 1.7, .8, .6, '#3f6fb0', .02)
    box(p, M, 0, 0, .88, 1.8, .9, .05, '#a9794c', .01)
    for s in S:
        p.torno(I, (s*.9, .1, .3), [(.3, -.02), (.3, .02)], 18, ladeo=90, color=NEGRO)
        p.torno(I, (s*.92, .1, .3), [(.24, -.022), (.24, .022)], 18, ladeo=90, color='#b9bdbf')
    for i in range(6 if p.sencilla else 15):
        x, f = -.75+1.5*(i % 5)/4, .3-.28*(i//5)
        c, h = EQUIPOS[(i*2+i//5) % 3], az.uniform(1.1, 1.6)
        g = az.uniform(-9, 9)
        p.tubo(M, [(x, f, .9), (x+h*sin(radians(g)), f, .9+h)], .009, 4, color='#d9c4a0')
        x1, z1 = x+h*sin(radians(g)), .9+h
        for j in range(3):
            z = z1-.02-.14*j
            p.malla('tela', [(x1, f, z), (x1+.3, f+.05, z-.03), (x1+.56, f-.02, z-.06), (x1+.56, f-.02, z-.2), (x1+.3, f+.05, z-.17), (x1, f, z-.14)], [(0, 1, 4, 5), (1, 2, 3, 4)], color=c[0] if j != 1 else c[1])
    for i in range(0 if p.sencilla else 9):
        x = -.7+1.4*i/8
        p.torno(E_, (x, -.28, .92), [(.05, 0), (.02, .1), (.008, .42)], 8, color=EQUIPOS[i % 4][0])
    for i in range(3 if p.sencilla else 7):
        x = -.7+1.4*i/(2 if p.sencilla else 6)
        p.torno('tela', (x, .47, .66), [(.085, 0), (.088, .07), (.05, .13), (.001, .15)], 10, color=EQUIPOS[i % 3][0], suave=70)
        bola_ = (x, .47, .82)
        p.torno('tela', bola_, [(.001, -.03), (.03, 0), (.001, .03)], 8, color=EQUIPOS[i % 3][1], suave=80)


def tienda(p):
    """Caseta bajo las gradas: mostrador, vitrina de empanadas, neveras y el letrero. El muro queda en f = 17.25 y mira hacia +f."""
    w = 4.4
    with en(p, 0, 17.27, 0):
        for x in (-w/2, w/2):
            box(p, E_, x, .5, 1.4, .1, 1.1, 2.8, AMAR, .01)
        box(p, E_, 0, .5, 2.84, w+.2, 1.3, .12, AMAR_H, .01)
        box(p, E_, 0, 1.12, 2.98, w+.2, .08, .56, ROJO, .01)
        letras(p, 'EMPANADAS  ·  TINTO', 0, 1.16, 2.84, .27, '#f6e6b8', .012)
        box(p, M, 0, 1.0, .52, w, .55, 1.04, '#8a3b2c', .01)
        box(p, H, 0, 1.0, 1.06, w+.1, .66, .05, '#c9cdce', .01)
        # Vitrina con empanadas y arepas.
        for z in (1.1, 1.34, 1.58):
            box(p, H, -1.3, 1.0, z, 1.3, .46, .02, '#c9cdce', 0)
            for i in range(0 if p.sencilla or z > 1.5 else 8):
                p.torno(L_, (-1.84+.155*i, 1.02+.05*(i % 2), z+.03), [(.001, -.02), (.065, 0), (.001, .03)], 10, color='#d79a3c', suave=80)
        for x in (-1.95, -.65):
            for f in (.77, 1.23):
                box(p, H, x, f, 1.34, .03, .03, .52, '#c9cdce', 0)
        az = Random(3)
        for x in (.55, 1.55):
            box(p, E_, x, .3, 1.15, .86, .56, 2.1, AZUL if x < 1 else ROJO, .02)
            box(p, L_, x, .585, 1.2, .74, .02, 1.7, '#dfe9ea', 0)
            for j in range(4):
                for i in range(3 if p.sencilla else 7):
                    k = 3 if p.sencilla else 7
                    p.torno(L_, (x-.3+.6*i/(k-1), .62, .5+j*.42), [(.034, 0), (.036, .17), (.014, .23), (.014, .27)], 6, color=az.choice(('#c0392b', '#e08a2c', '#2f7a4c', '#3a2a22', '#e9c53c')))
        box(p, 'luz', 0, .7, 2.76, 2.2, .14, .03, '#ffe9c0', 0)


def taquilla(p):
    """Caseta de boletas con cuatro ventanillas. Mira hacia +f."""
    w, d = 6., 2.8
    box(p, B, 0, -.05, 1.5, w, d, 3., '#a9634a', .02)
    box(p, K, 0, .1, 3.12, w+.6, d+.9, .24, CON_C, .03)
    box(p, K, 0, 0, .12, w+.1, d+.1, .3, CON_H, .02)
    for i in range(4):
        x = -2.25+1.5*i
        box(p, E_, x, 1.36, 1.72, 1.0, .06, 1.1, NEGRO, .01)
        p.caja('juego29', (x, 1.395, 1.72), (.86, .02, .96), color='#ffffff', bisel=0)
        box(p, K, x, 1.5, 1.1, 1.1, .34, .07, CON_C, .012)
        for j in range(0 if p.sencilla else 7):
            box(p, I, x-.36+.12*j, 1.43, 1.72, .018, .018, 1., GRIS, 0)
    box(p, E_, 0, 1.37, 2.68, 4.6, .05, .42, AMAR, .01)
    letras(p, 'TAQUILLA', 0, 1.395, 2.53, .3, NEGRO, .015)


def malla_hincha(nombre, franjas):
    banderas.PAISES[nombre] = (('h', franjas), [])
    return banderas.bandera(nombre)


PARTS = dict(costilla=costilla, costilla_alta=costilla_alta, pata=pata, corona=corona, reja=reja, escalera=escalera, palcos=palcos, ascensor=ascensor, porton=porton, boca_sur=boca('SUR'), boca_norte=boca('NORTE'), boca_oriental=boca('ORIENTAL'),
             torre=torre, reflector=reflector, sillas=sillas, salta=grupo('Cuatro que brincan.', ('salta', 'salta', 'bufanda', 'salta'), 'a'), canta=grupo('Cuatro que cantan.', ('aplaude', 'salta', 'aplaude', 'bufanda'), 'b'), mira=grupo('Cuatro sentados.', ('sienta', 'sienta', 'sienta', 'aplaude'), 'c'),
             trapo_a=trapo('AGUANTE NORTE', AZUL, '#f4f1e6'), trapo_b=trapo('AZUL DE TODA LA VIDA', AZUL, '#f4f1e6'), trapo_c=trapo('EL SUR NUNCA CALLA', ROJO, '#f4f1e6'), trapo_d=trapo('SANGRE ROJA', ROJO, '#f4f1e6'), trapo_e=trapo('BOGOTÁ ES UNA SOLA', '#e9bd34', '#2b2b2e'),
             rotulo_norte=rotulo('NORTE', AZUL), rotulo_sur=rotulo('SUR', ROJO), rotulo_oriente=rotulo('ORIENTAL', '#b98a24'), rotulo_occidente=rotulo('OCCIDENTAL', '#7a4a30'),
             bombo=bombo, arco=arco, banca=banca, valla_a=valla('BACATÁ', '#c0332e', '#f7efdc'), valla_b=valla('TINTO SABANERO', '#2f4f3c', '#f2d27a', .33), valla_c=valla('ESMERALDA', '#1f7a5c', '#eafff2'), valla_d=valla('PAN DE YUCA', '#e9bd34', '#5a2e1c', .38), tablero=tablero, balon=balon,
             camisetas=camisetas, banderas=banderolas, tienda=tienda, taquilla=taquilla, bandera_azul=malla_hincha('club_azul', [(1/3, '#2b55a8'), (1/3, '#f4f1e6'), (1/3, '#2b55a8')]), bandera_roja=malla_hincha('club_rojo', [(1/3, '#c0332e'), (1/3, '#f4f1e6'), (1/3, '#c0332e')]))
SIN_PISO = tuple(n for n in PARTS if n not in ('camisetas', 'banderas', 'taquilla', 'banca', 'bombo'))
LIMITES = {n: (26000, 3600) for n in PARTS} | dict(torre=(16000, 3600), camisetas=(36000, 5200), sillas=(1400, 8), salta=(6000, 420), canta=(6000, 420), mira=(6000, 420))
ALCANCE = {n: .9 for n in PARTS} | dict(costilla=1.2, costilla_alta=1.2, palcos=1.2, corona=.8, salta=.4, canta=.4, mira=.4, sillas=.35, arco=.3)
