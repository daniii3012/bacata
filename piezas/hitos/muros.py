"""Volúmenes aplacados en piedra: las cuatro caras de un cuerpo, sus ventanas metidas y su cornisa corrida."""
from math import pi

from albanil import lienzo, tapia
from cantera import corrida, silleria
from sitio import I, K, S, V, box

ARENAS = ('#ecdcb6', '#e6d3a6', '#dfc086', '#efe3c6', '#dccda9', '#e4c995', '#d3ad70', '#f3ead2')
MEZCLA = (8, 7, 3, 7, 5, 4, 1, 5)
JUNTA, ACERO, HUMO = '#b9a57c', '#2b2d2f', '#b4c2cd'


def lado(p, cual, x0, x1, f0, f1):
    """Pone el marco en una cara del cuerpo y devuelve de dónde a dónde va, de izquierda a derecha."""
    x, f, giro, a, b = {'frente': (0, f1, 0, x0, x1), 'atras': (0, f0, 180, -x1, -x0), 'der': (x1, 0, 90, -f1, -f0), 'izq': (x0, 0, -90, f0, f1)}[cual]
    p.mover(x, f, 0, giro=giro)
    return a, b


def aplacado(p, a, b, z0, z1, vanos=(), g=.5, semilla=0, largo=.8, alto=.95, alza=6., f=0., fondo=JUNTA, tonos=ARENAS, pesos=MEZCLA):
    """Muro forrado en losas. Hasta `alza` la junta va hundida; más arriba basta con la raya."""
    # El muro de atrás va retirado, y de lejos mucho más: así nunca pelea con las losas.
    r = .3 if p.sencilla else .05
    tapia(p, K, a+r, b-r, z0, z1, max(.1, g-r), vanos, fondo, f-r)
    corte = min(z1, z0+max(0, round((alza-z0)/alto))*alto)
    if z1-corte < alto*.6:
        corte = z1
    if corte > z0:
        silleria(p, a, b, z0, corte, f, vanos, largo, alto, semilla, tonos, pesos, junta=.009, plana=False)
    if corte < z1:
        silleria(p, a, b, corte, z1, f, vanos, largo, alto, semilla+1, tonos, pesos, junta=.009, plana=True)


def vidriera(p, x, z, w, h, f=0., hondo=.32, cols=3, filas=2, c=ACERO, vidrio=HUMO, e=.07):
    """Ventana de acero metida en el muro."""
    y = f-hondo
    lienzo(p, V, x, z, w, h, False, y, vidrio)
    if p.sencilla:
        for i in range(1, cols):
            box(p, I, x-w/2+w*i/cols, y+.03, z+h/2, e*1.4, .04, h, c, 0)
        return
    for s in S:
        box(p, I, x+s*(w-e)/2, y+.05, z+h/2, e, .1, h, c, 0)
        box(p, I, x, y+.05, z+h/2+s*(h-e)/2, w-2*e, .1, e, c, 0)
    for i in range(1, cols):
        box(p, I, x-w/2+w*i/cols, y+.045, z+h/2, e*.8, .09, h-2*e, c, 0)
    for j in range(1, filas):
        box(p, I, x, y+.035, z+h*j/filas, w-2*e, .07, e*.7, c, 0)


def alfajia(p, x, z, w, f=0., hondo=.32, c='#d9c79c'):
    """Repisa de piedra al pie de la ventana."""
    box(p, K, x, f-hondo/2+.05, z-.04, w+.16, hondo+.14, .08, c, 0 if p.sencilla else .012)


def coronamiento(p, x0, x1, f0, f1, z, vuelo=.5, alto=1.5, c='#c9b68b', semilla=0, sucio='#8f8467'):
    """Cornisa que se abre y antepecho aplacado encima, por las cuatro caras."""
    planta = [(x0, f1), (x1, f1), (x1, f0), (x0, f0)]
    v, zf = vuelo, z+vuelo*.95+.16
    corrida(p, planta, [(-.06, z-.02), (.0, z-.02), (.0, z+.12), (.05, z+.12), (v*.9, z+v*.85), (v, z+v*.85), (v, zf), (v-.14, zf), (v-.14, zf+alto), (-.06, zf+alto)], c, K, cerrada=True,
            basta=[(-.06, z), (0, z+.1), (v, z+v*.85), (v, zf), (v-.14, zf+alto), (-.06, zf+alto)])
    # Tapa negra de lluvia y la espalda del antepecho hacia la azotea.
    corrida(p, planta, [(v-.14, zf+alto), (v-.06, zf+alto), (v-.06, zf+alto+.14), (-.5, zf+alto+.18), (-.5, z+.35)], sucio, K, cerrada=True,
            basta=[(v-.14, zf+alto), (v-.06, zf+alto+.14), (-.5, zf+alto+.18), (-.5, z+.35)])
    o = v-.14
    for i, q in enumerate(('frente', 'der', 'izq', 'atras')):
        a, b = lado(p, q, x0-o, x1+o, f0-o, f1+o)
        silleria(p, a, b, zf+.02, zf+alto-.01, .012, (), 1.25, alto, semilla+i, ('#d6c69c', '#c9b689', '#bda878', '#ddd0ab', '#b39f74'), (5, 5, 3, 4, 2), plana=True)
    p.mover()
    return zf+alto+.18


def azotea(p, x0, x1, f0, f1, z, c='#8d877b'):
    box(p, 'concreto', (x0+x1)/2, (f0+f1)/2, z, x1-x0-.6, f1-f0-.6, .12, c, 0)
