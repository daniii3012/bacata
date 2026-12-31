"""Veinticinco ojos abiertos hacia la Plaza de Bolívar."""
from math import cos, pi, sin

from oficio import (BLACK, HONEY, IRON, LIGHT, PAINT, RECESS, SIDES, STONE, arch, course,
                    handle, hinge, leaf, panel, spring, sweep)
from lugares import rosette, voussoirs, wall
from remates import RIB, ZINC

PITCH = 5.36
OCHRE = '#f2ce9f'


def arcade(p):
    # Cada extremo aporta media pila. El intradós tiene 92 cm de profundidad.
    r, h, w = 2.08, 3.58, PITCH
    wall(p, w, 6.051, r*2, 0, h+r, STONE, HONEY, .92)
    spring(p, 0, h, r, .92, STONE, HONEY, -.92, steps=30)
    for s in SIDES:
        # Fustes fajados, junta exacta en el eje del machón.
        x = s*2.38
        p.caja(STONE, (x, -.429, .344), (.596, 1.218, .688), color=RECESS, bisel=.032)
        for i in range(6):
            p.caja(STONE, (x, .031, .898+.421*i), (.598, .181, .411), color=OCHRE if i%3 else HONEY, bisel=.022)
        p.caja(STONE, (x, -.414, 3.353), (.596, 1.102, .29), bisel=.025, color=HONEY)
        p.caja(STONE, (s*2.341, -.39, 3.524), (.674, 1.219, .134), bisel=.023, color=LIGHT)
        for i in range(3):
            start = (2.025, 1.873, 1.508)[i]
            p.caja(STONE, (s*(2.68+start)/2, .021, 4.465+.443*i),
                   (2.68-start, .119, .423), bisel=.014, color=HONEY, fino=True)
        p.caja(STONE, (s*2.395, .038, 4.041), (.57, .139, .402), color=HONEY, fino=True)
        if not p.sencilla:
            rosette(p, s*2.108, .077, 5.516, .265)
    voussoirs(p, r, h, .391, .267, 15)
    course(p, 6.051, PITCH, [(-.92, 0), (.131, 0), (.181, .041), (.209, .118), (.209, .179),
           (.306, .239), (.347, .294), (.347, .409), (.318, .429), (-.92, .429)], LIGHT, (1, 4, 7))


def passage(p):
    """Pavimento, techo, puerta interior y farol colgante. Origen igual al del arco."""
    p.caja('laja', (0, -1.981, -.126), (PITCH, 4.006, .252), color='#dabf9f', bisel=0)
    p.caja(STONE, (0, -2.517, 6.108), (PITCH, 3.227, .744), color=HONEY, bisel=0)
    p.mover(0, -3.75)
    wall(p, PITCH, 5.793, 2.36, 0, 4.57)
    p.caja(STONE, (0, .018, 4.72), (3.161, .41, .294), color=HONEY, bisel=.032)
    p.lamina('vidrio', (0, -.231, 3.873), 2.363, 1.397)
    for s in SIDES:
        p.caja(STONE, (s*1.289, .021, 2.275), (.279, .371, 4.55), color=LIGHT, bisel=.033)
        p.caja(STONE, (s*2.02, -.047, .347), (1.319, .31, .694), color=RECESS, bisel=.019)
        x = s*.585
        p.caja('madera', (x, -.209, 1.651), (1.166, .179, 3.302), color='#ce9573', bisel=.015)
        for z, h in ((.621, .821), (1.97, 1.668)):
            panel(p, 'madera', x, -.135, z, .882, h, .09, '#f6c58e')
        for z in (.382, 2.97):
            hinge(p, s*1.126, -.109, z, 1.67)
        handle(p, s*.096, -.11, 1.227, 1.566)
    for i in range(-3, 4):
        p.caja(IRON, (.297*i, -.12, 3.949), (.045, .066, 1.225), color=BLACK, bisel=0)
    p.caja('madera', (0, -.131, 3.304), (2.344, .257, .213), color='#e0a881')
    p.mover()
    p.torno(IRON, (0, -2.352, 4.036), [(.049, 0), (.223, .132), (.223, .199)], 8, color=BLACK)
    p.torno('luz', (0, -2.352, 4.233), [(.198, 0), (.272, .528)], 8, color='#ffc77a')
    p.torno(IRON, (0, -2.352, 4.754), [(.318, 0), (.318, .077), (.071, .209),
            (.034, .251), (.034, .989)], 8, color=BLACK)
    for i in range(8):
        a = i*pi/4
        p.tubo(IRON, [(r*cos(a), -2.352+r*sin(a), z) for r, z in ((.207, 4.221), (.283, 4.78))],
               .024, 4, color=BLACK, fino=True)


def upper(p):
    for j, (level, height) in enumerate(((0, 4.88), (4.88, 5.14))):
        p.mover(0, 0, level)
        sill, h = (.201, 3.673) if not j else (.521, 3.129)
        top = sill+h
        wall(p, PITCH, height, 1.92, sill, h)
        p.lamina('vidrio', (0, -.243, sill+h/2), 1.924, h)
        # Guarnición de ladrillo rosado y franja de piedra que la recorta.
        for s in SIDES:
            p.caja(PAINT, (s*.913, -.169, sill+h/2), (.106, .19, h), bisel=.014)
            p.caja(STONE, (s*1.135, .023, sill+h/2), (.403, .246, h), color='#e5b393', bisel=.027)
            p.caja(STONE, (s*1.326, .093, sill+h/2), (.109, .202, h+.086), color=LIGHT, bisel=.018)
            p.caja(STONE, (s*1.112, .085, top-.024), (.552, .267, .203), color=LIGHT)
            p.caja(PAINT, (s*.449, -.169, sill+h/2), (.044, .101, h), bisel=0, fino=True)
            p.caja(STONE, (s*2.556, .025, height/2), (.248, .15, height), bisel=0, color=HONEY)
        p.caja(PAINT, (0, -.144, sill+h/2), (.103, .185, h), bisel=.013)
        for t in (0, .28, .54, .819, 1):
            p.caja(PAINT, (0, -.166, sill+h*t), (1.864, .175, .138 if t==.819 else .067), bisel=0)
        p.caja(STONE, (0, .053, top+.162), (2.74, .285, .332), color=HONEY, bisel=.023)
        p.caja(STONE, (0, .143, top+.146), (.271, .297, .464), afina=(1.38, 1), color=LIGHT)
        p.caja(STONE, (0, .092, top+.341), (3.073, .437, .122), bisel=.021, color=LIGHT)
        if not p.sencilla:
            for i in (-1, 0, 1):
                leaf(p, .018*i, .284, top+.023, i*.112, .257-.065*abs(i), .04, .062)
        if not j:
            course(p, 4.618, PITCH, [(-.061, 0), (.09, 0), (.151, .038), (.184, .127),
                   (.243, .149), (.243, .228), (.192, .262), (-.061, .262)], LIGHT, (1, 5))
        else:
            p.caja(STONE, (0, .057, sill-.112), (2.803, .408, .218), color=LIGHT)
            course(p, 4.345, PITCH, [(-.06, 0), (.163, 0), (.186, .034), (.186, .107),
                   (.318, .163), (.318, .233), (.198, .287), (.198, .458), (.574, .458),
                   (.654, .528), (.654, .631), (.742, .695), (.742, .795), (-.061, .795)],
                   LIGHT, (1, 3, 5, 8, 10))
            for i in range(12):
                p.caja(STONE, ((i-5.5)*PITCH/12, .317, 4.704), (.167, .287, .225),
                       color=HONEY, bisel=.011, fino=True)
    p.mover()
    # Pasamanos corrido por delante de la fila de puertas.
    course(p, 0, PITCH, [(-.075, 0), (.532, 0), (.76, .083), (.76, .184),
           (.734, .207), (-.075, .207)], HONEY, (1, 3))
    for z in (.321, .432, 1.149, 1.239):
        p.caja(IRON, (0, .646, z), (PITCH, .073, .047), color=BLACK, bisel=0)
    for i in range(12):
        x = (i-5.5)*PITCH/12
        p.caja(IRON, (x, .646, .719), (.041, .051, 1.047), color=BLACK, bisel=0)
        for s in SIDES:
            p.tubo(IRON, [(x+s*dx, .646, z) for dx, z in
                   ((0, .441), (.143, .565), (.164, .723), (.077, .86), (.049, .976), (.12, 1.099),
                    (.18, 1.078), (.178, 1.016), (.145, 1.003))], .023, 4, color=BLACK, fino=True)


def lucarne(p, x, z, f=0):
    """Lucarna de frente redondo. Las mejillas entran en la pendiente de zinc."""
    p.mover(x, f, z)
    p.lamina('vidrio', (0, .012, .953), 1.155, 1.875)
    p.caja(STONE, (0, -.083, .051), (1.753, .555, .147), color=LIGHT, bisel=.024)
    for s in SIDES:
        p.moldura(IRON, (s*.656, 0, .09), [(-.172, 0), (.043, 0), (.043, 1.656),
                  (-1.053, 1.656)], .203, color=RIB)
        p.caja(STONE, (s*.634, .071, .783), (.193, .198, 1.462), color=HONEY, bisel=.022)
        p.caja(STONE, (s*.632, .105, 1.366), (.268, .249, .133), color=LIGHT)
    spring(p, 0, 1.366, .573, .19, IRON, ZINC, -.154, steps=16)
    arch(p, 0, 1.366, [(.526, -.098), (.526, .176), (.587, .209), (.756, .209),
         (.787, .171), (.787, -.865), (.708, -.893), (.685, -.098)], LIGHT, 16, wear=(1, 3))
    p.caja(PAINT, (0, .063, .977), (.081, .137, 1.841), bisel=.012)
    for h in (.718, 1.364):
        p.caja(PAINT, (0, .069, h), (1.112, .147, .095), bisel=.012)
    p.caja(STONE, (0, .127, 2.034), (.221, .326, .314), afina=(1.552, 1), color=HONEY)
    p.mover()


def mansard(p):
    p.moldura(IRON, (0, 0, 0), [(-.008, 0), (-1.077, 3.01), (-3.326, 3.467),
              (-3.467, 3.392), (-3.467, 0)], PITCH, color=ZINC)
    for j in (-2, -1, 1, 2):
        p.tubo(IRON, [(.984*j, 0, 0), (.984*j, -1.046, 3.02), (.984*j, -3.315, 3.471)],
               .044, 5, color=RIB)
    p.caja(IRON, (0, -1.071, 3.003), (PITCH, .215, .146), bisel=.021, color=RIB)
    p.caja(IRON, (0, -3.334, 3.428), (PITCH, .261, .144), bisel=0, color=RIB)
    lucarne(p, 0, .299)


def pavilion(p):
    # Tres ejes. Limatesas torneadas en las esquinas y arista horizontal a 22,15.
    slopes = [(8.04, .26, 0), (7.92, .121, .31), (7.622, -.177, 1.972),
              (7.175, -.73, 3.643), (6.731, -1.313, 4.711),
              (5.866, -2.373, 5.333), (4.99, -3.477, 5.594)]
    rows = [[(-u, f, z), (u, f, z), (u, -10.15-f, z), (-u, -10.15-f, z)] for u, f, z in slopes]
    sweep(p, rows, ZINC, (0, 1, 2, 3), IRON, 29)
    for s in SIDES:
        p.tubo(IRON, [(u*s, f, z) for u, f, z in slopes], .097, 6, color=RIB)
        for i in range(1, 8):
            p.tubo(IRON, [(u*s*i/8, f, z) for u, f, z in slopes], .036, 4, color=RIB, fino=True)
        p.torno(IRON, (s*4.901, -3.576, 5.522), [(.155, 0), (.18, .242),
                (.076, .311), (.134, .496), (.055, .653), (.014, .978)], 10, color=RIB)
        p.caja(STONE, (s*5.316, -.366, 1.167), (1.97, .516, 2.334), color=HONEY, bisel=.041)
        lucarne(p, s*5.316, .528, .38)
    p.caja(IRON, (0, -3.628, 5.597), (10.067, .27, .144), bisel=.02, color=RIB)
    # Ojo de buey del eje central, con dovelas radiales y frontón sobre el plano del techo.
    p.caja(STONE, (0, -.483, .327), (4.812, 1.735, .654), bisel=.037, color=HONEY)
    p.caja(STONE, (0, -.607, 1.991), (3.903, 1.725, 2.701), bisel=.031, color=HONEY)
    for s in SIDES:
        p.caja(STONE, (s*1.703, -.027, 1.963), (.537, .988, 2.68), bisel=.036, color=LIGHT)
        p.caja(STONE, (s*1.703, -.027, 3.171), (.688, 1.095, .291), bisel=.032, color=LIGHT)
    p.torno('liso', (0, .234, 1.955), [(1.062, 0), (1.062, .109)], 32,
            cabeceo=90, color='#253443')
    p.torno(STONE, (0, .275, 1.955), [(.991, .061), (.991, .172), (1.112, .231),
            (1.231, .231), (1.314, .163), (1.314, -.078)], 36, cabeceo=90, color=LIGHT, tapas=False)
    for i in range(8):
        a = i*pi/4
        p.tubo(IRON, [(r*cos(a), .385, 1.955+r*sin(a)) for r in (.085, 1.01)], .042, 5, color=RIB)
    p.torno('liso', (0, .384, 1.955), [(.144, 0), (.127, .092)], 12, cabeceo=90, color='#bc8d56')
    p.placa(STONE, (0, -1.386, 3.29), [(-2.267, 0), (0, 1.291), (2.267, 0)], 1.742, color=HONEY)
    sweep(p, [[(s*(2.28+.47*h), f, 3.306+h+1.226*(1-abs(s))) for f, h in
            [(-1.356, 0), (.533, 0), (.652, .112), (.652, .224), (.596, .277), (-1.356, .277)]]
            for s in (-1, 0, 1)], LIGHT, (1, 3))
    if not p.sencilla:
        rosette(p, 0, .358, 3.836, .446)


PALACE = [
    ('cen_lievano_galeria', arcade, {'pared': False, 'piso': True}),
    ('cen_lievano_fondo', passage, {'pared': False}),
    ('cen_lievano_cuerpo', upper, {'pared': False}),
    ('cen_lievano_mansarda', mansard, {'pared': False}),
    ('cen_lievano_pabellon', pavilion, {'pared': False}),
]
