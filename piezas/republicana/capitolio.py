"""Pórtico jónico y patio del Capitolio. El ancho del intercolumnio es de 8 m a ejes."""
from math import cos, pi, sin

from oficio import (HONEY, LIGHT, RECESS, SIDES, STONE, arch, course,
                    leaf, panel, spring, sweep)
from lugares import fan, rosette, voussoirs, wall

QUARRY, ASH = '#e5d5c3', '#c3afb0'


def ionic(p):
    p.caja(STONE, (0, 0, .233), (3.61, 3.61, .466), bisel=.074, color=QUARRY)
    p.torno(STONE, (0, 0, 0), [(1.631, .446), (1.674, .501), (1.674, .619),
            (1.548, .712), (1.428, .773), (1.396, .861), (1.411, .942), (1.572, 1.017),
            (1.58, 1.134), (1.468, 1.233), (1.329, 1.285), (1.317, 1.383)], 32, color=LIGHT)
    if p.sencilla:
        p.torno(STONE, (0, 0, 0), [(1.299, 1.331), (1.268, 5.644), (1.091, 14.72)],
                32, color=QUARRY)
    else:
        # Cada canal se resuelve con un filete plano y el hueco curvo. Éntasis muy leve.
        v = [(2*pi*(i+t)/24, k) for i in range(24) for t, k in
             ((0, 1), (.13, 1), (.27, .961), (.566, .937), (.86, .961))]
        sweep(p, [[(r*k*cos(a), r*k*sin(a), z) for a, k in v] for r, z in
              ((1.296, 1.339), (1.273, 5.291), (1.227, 9.728), (1.076, 14.706))], QUARRY,
              range(0, len(v), 5), smooth=42)
    p.torno(STONE, (0, 0, 0), [(1.093, 14.657), (1.165, 14.724), (1.19, 14.865),
            (1.162, 14.961), (1.263, 15.008), (1.356, 15.122), (1.409, 15.284),
            (1.455, 15.359), (1.455, 15.541)], 32, color=LIGHT)
    for i in range(20):
        a = i*pi/10
        p.torno(STONE, (1.276*cos(a), 1.276*sin(a), 14.976),
                [(.064, 0), (.151, .134), (.159, .232), (.113, .327)], 6, color=HONEY, fino=True)
    p.caja(STONE, (0, 0, 15.999), (3.014, 2.614, 1.038), bisel=.082, color=HONEY)
    for s in SIDES:
        x = 1.258*s
        p.torno(STONE, (x, 0, 15.893), [(.616, -1.412), (.649, -1.251), (.53, -.815),
                (.481, 0), (.529, .814), (.647, 1.243), (.615, 1.412)], 20, cabeceo=90, color=QUARRY)
        for side in SIDES:
            p.torno(STONE, (x, side*1.311, 15.893), [(.667, 0), (.684, .193), (.616, .263),
                    (.391, .195), (.112, .29)], 24, cabeceo=90*side, color=LIGHT)
            if p.sencilla:
                continue
            coil = []
            for i in range(47):
                a = i*pi/12
                r = .62-.0115*i
                coil.append((x+s*r*sin(a), side*(1.571-.047*sin(pi*i/46)), 15.893+r*cos(a)))
            p.tubo(STONE, coil, .063, 6, color=HONEY)
            p.torno(STONE, (x, side*1.563, 15.893), [(.126, 0), (.126, .079), (.072, .115)],
                    10, cabeceo=90*side, color=LIGHT)
    for i in (-1, 0, 1):
        p.caja(STONE, (0, 0, 16.692+i*.182),
               (3.862+i*.118, 3.224+i*.167, .172 if i == 1 else .214),
               bisel=.046, color=HONEY if not i else LIGHT)


def beam(p, coffers=True):
    # El frente se mide a partir del paramento. El casetonado cubre las tres filas.
    p.caja(STONE, (0, -8.871, 2), (8, 16.258, 4), bisel=0, color=QUARRY)
    for f in (-5, -11):
        if p.sencilla or not coffers:
            break
        for x in SIDES:
            for d in SIDES:
                p.mover(x*2, f+d*1.467, 0, cabeceo=90)
                panel(p, STONE, 0, -.015, 0, 3.72, 2.697, .152, LIGHT)
                panel(p, STONE, 0, .121, 0, 3.086, 2.102, .094, RECESS, False)
                p.mover()
    course(p, 0, 8, [(-.742, 0), (.124, 0), (.153, .054), (.153, .326),
           (.209, .378), (.209, .69), (.297, .727), (.297, .988), (.358, 1.047),
           (.358, 1.178), (.289, 1.248), (-.742, 1.248)], LIGHT, (1, 3, 5, 7, 9))
    p.caja(STONE, (0, -.354, 1.78), (8, .776, 1.064), bisel=0, color=QUARRY)
    course(p, 2.312, 8, [(-.742, 0), (.187, 0), (.242, .071), (.242, .142), (.389, .191),
           (.389, .256), (.215, .322), (.215, .744), (.714, .744), (.802, .833), (.814, .989),
           (.921, 1.093), (1.038, 1.116), (1.038, 1.271), (.862, 1.356), (.981, 1.456),
           (.981, 1.584), (.909, 1.688), (-.742, 1.688)], LIGHT, (1, 3, 5, 8, 10, 12, 15))
    for j in range(12):
        p.caja(STONE, ((j-5.5)*2/3, .396, 2.865), (.32, .46, .439), bisel=.038, color=HONEY)
    for j in (-1, 0, 1):
        x = j*8/3
        if not p.sencilla:
            rosette(p, x, .039, 1.831, .423)
    p.caja(STONE, (0, -.302, 4.4185), (8, .862, .837), bisel=0, color=HONEY)
    course(p, 4.837, 8, [(-.849, 0), (.222, 0), (.26, .031), (.26, .198),
           (.194, .263), (-.849, .263)], LIGHT, (1, 3))
    p.caja(STONE, (0, -.31, 4.462), (.968, 1.197, 1.015), color=QUARRY, bisel=.032)


def steps(p):
    profile = [(-17, 0), (3.6, 0)]
    for i in range(8):
        f, h = 3.6-.45*i, .18*(i+1)
        profile.extend([(f, h-.029), (f-.027, h)])
        if i < 7:
            profile.append((f-.45, h))
    profile.append((-17, 1.44))
    course(p, 0, 8, profile, QUARRY, range(2, 24, 3))


def wing(p):
    # Dos ventanas entre machones, con derrames profundos y ménsulas en el alféizar.
    for j, (level, h, sill, height) in enumerate(((0, 9.856, 2.562, 5.655), (9.856, 8.544, 1.243, 4.988))):
        p.mover(0, 0, level)
        wall(p, 8.1, h, 2.973, sill, height, STONE, QUARRY, .952)
        p.lamina('vidrio', (0, -.533, sill+height/2), 3.006, height+.017)
        for s in SIDES:
            p.caja(STONE, (s*1.629, -.082, sill+height/2), (.388, .747, height+.12), color=LIGHT)
            p.caja(STONE, (s*1.876, .085, sill+height/2), (.171, .511, height+.153), color=HONEY)
            p.caja(STONE, (s*3.733, .016, h/2), (.631, .49, h), bisel=.021, color=HONEY)
            p.caja('madera', (s*1.386, -.427, sill+height/2), (.188, .263, height), color='#af8965')
            p.caja('madera', (s*.453, -.427, sill+height/2), (.104, .263, height), color='#af8965')
            p.caja(STONE, (s*1.573, .259, sill-.43), (.338, .521, .545),
                   afina=(1.29, 1.41), color=HONEY)
        for i in range(6):
            p.caja('madera', (0, -.418, sill+height*i/5), (2.826, .217, .126), bisel=0, color='#ae8e72')
        p.caja(STONE, (0, .041, sill-.131), (4.197, 1.211, .283), color=LIGHT, bisel=.029)
        top = sill+height
        p.caja(STONE, (0, .06, top+.281), (3.965, .66, .573), color=HONEY, bisel=.027)
        p.caja(STONE, (0, .35, top+.344), (.587, .416, .758), afina=(1.39, 1), color=LIGHT)
        course(p, top+.556, 4.668, [(-.05, 0), (.327, 0), (.398, .048), (.485, .197),
               (.624, .222), (.68, .295), (.68, .434), (-.05, .434)], LIGHT, (1, 4), .433)
        for s in SIDES:
            for i in range(9):
                p.caja(STONE, (s*2.678, .019, (i+.5)*h/9), (1.386, .142, h/9-.032),
                       color=QUARRY if i%2 else '#f0e1cd', bisel=.033, fino=True)
    p.mover()
    for z in (1.088, 9.636):
        course(p, z, 8.1, [(-.066, 0), (.352, 0), (.412, .076), (.412, .257),
               (.292, .365), (-.066, .365)], LIGHT, (1, 3))
    p.mover(0, 0, 18.4)
    # La misma cornisa del pórtico cierra las alas.
    from mathutils import Matrix
    p.marco @= Matrix.Diagonal((8.1/8, 1, 1, 1))
    beam(p, coffers=False)
    p.mover()


def patio(p):
    # El borde del patio devuelve la luz por encima de la galería abovedada.
    wall(p, 8, 9.036, 5.286, 0, 7.86, STONE, QUARRY, .955)
    spring(p, 0, 5.217, 2.643, .955, STONE, QUARRY, -.955, steps=22)
    voussoirs(p, 2.643, 5.217, .639, .39, 11)
    for s in SIDES:
        p.caja(STONE, (s*3.329, .023, 2.481), (1.239, .695, 4.972), bisel=.049, color=HONEY)
        p.caja(STONE, (s*3.286, .03, 5.073), (1.428, .953, .302), bisel=.038, color=LIGHT)
        p.caja(STONE, (s*3.325, .014, .411), (1.307, .94, .822), color=ASH)
        p.caja(STONE, (s*3.846, -2.232, 4.38), (.307, 3.074, 8.76), color=HONEY, bisel=0)
        p.caja('madera', (s*1.408, -3.536, 2.626), (.187, .233, 5.252), color='#d1a67f')
    p.lamina('vidrio', (0, -3.679, 3.937), 7.991, 7.874)
    p.caja(STONE, (0, -2.124, 8.832), (8, 3.193, 1.488), color=QUARRY, bisel=0)
    # Carpintería del patio. Desde la plaza se debe leer el fondo a través del pórtico.
    for x in (-2.715, 0, 2.715):
        p.caja('madera', (x, -3.531, 2.584), (.17, .225, 5.168), color='#d1a67f')
    for z in (.719, 2.756, 4.218):
        p.caja('madera', (0, -3.517, z), (7.582, .198, .153), color='#d1a67f')
    p.caja('madera', (0, -3.534, .327), (7.577, .196, .654), color='#b8926e')
    for side in SIDES:
        panel(p, 'madera', side*.69, -3.45, .344, 1.142, .469, .097, '#ecc994')
    fan(p, 5.253, 2.642, -3.44, 8, 'madera', '#d1a67f')
    arch(p, 0, 5.253, [(2.577, -3.59), (2.577, -3.327), (2.734, -3.327), (2.734, -3.59)],
         '#d1a67f', 24, mat='madera')
    p.caja('laja', (0, -2.08, -.092), (8, 4.16, .184), color=QUARRY, bisel=0)
    p.caja('madera', (0, -3.521, 5.253), (7.794, .338, .25), color='#c49d72')
    course(p, 9.036, 8, [(-.955, 0), (.246, 0), (.381, .148), (.578, .239),
           (.578, .434), (.519, .517), (-.955, .517)], LIGHT, (1, 4))
    p.mover(0, 0, 9.553)
    wall(p, 8, 9.831, 3.361, 1.067, 6.556, STONE, QUARRY, .87)
    p.lamina('vidrio', (0, -.417, 4.352), 3.392, 6.627)
    for s in SIDES:
        p.caja(STONE, (s*1.87, -.015, 4.312), (.467, .604, 6.669), color=LIGHT, bisel=.034)
        p.caja(STONE, (s*3.54, .119, 4.953), (.802, .695, 9.929), color=HONEY, bisel=.035)
        p.caja(STONE, (s*3.54, .155, 9.467), (.901, .953, .814), afina=(1, 1.21), color=LIGHT)
        p.caja('madera', (s*.555, -.269, 4.337), (.121, .35, 6.636), color='#b28c65', bisel=0)
    for i in range(5):
        p.caja('madera', (0, -.29, 1.067+i*1.639), (3.341, .312, .112), color='#b28c65', bisel=0)
    for z in (.923, 7.793):
        p.caja(STONE, (0, .116, z), (4.665, .901, .343), color=LIGHT, bisel=.046)
    p.mover()
    p.caja(STONE, (0, -.48, 20.722), (8, 1.251, 1.302), color=QUARRY, bisel=0)
    for z in (19.384, 21.373):
        course(p, z, 8, [(-.76, 0), (.327, 0), (.357, .055), (.357, .248), (.694, .337),
               (.794, .442), (.794, .613), (.675, .687), (-.76, .687)], LIGHT, (1, 4, 6))


def pavement(p):
    p.caja('laja', (0, 0, -.741), (8, 8, 1.402), color='#b19b88', bisel=0)
    if p.sencilla:
        p.caja('laja', (0, 0, -.029), (8, 8, .058), color=QUARRY, bisel=0)
        return
    for i in range(4):
        for j in range(4):
            p.caja('laja', (2*i-3, 2*j-3, -.031), (1.989, 1.989, .062),
                   color=QUARRY if (i+j)%2 else HONEY, bisel=.014)


def hall(p):
    # Coronación del salón tras el patio. Cima a 27 m.
    p.placa(STONE, (0, -3.581, 0), [(-12, 0), (0, 3.019), (12, 0)], 3.613, color=HONEY, bisel=.039)
    sweep(p, [[(s*(11.67+h*.677), f, h+3.019*(1-abs(s))) for f, h in
              [(-3.683, 0), (.251, 0), (.354, .117), (.461, .162),
               (.55, .394), (.49, .481), (-3.683, .481)]] for s in (-1, 0, 1)],
          LIGHT, (1, 3))
    rosette(p, 0, .031, 1.355, .998, 12)
    for s in SIDES:
        for j in range(6):
            leaf(p, s*(.839+j*.945), .059, .42, s*1.954, (6-j)*.167, .23, .22)


CAPITOL = [
    ('cen_capitolio_columna', ionic, {'pared': False, 'piso': True}),
    ('cen_capitolio_entablamento', beam, {'pared': False}),
    ('cen_capitolio_gradas', steps, {'pared': False}),
    ('cen_capitolio_ala', wing, {'pared': False}),
    ('cen_capitolio_patio', patio, {'pared': False}),
    ('cen_capitolio_piso', pavement, {'pared': False}),
    ('cen_capitolio_salon', hall, {'pared': False}),
]
