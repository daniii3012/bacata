"""Calle 10. Portada de tres arcos, balcón corrido y coronación del Teatro Colón."""

from oficio import (BLACK, HONEY, IRON, LIGHT, PAINT, RECESS, SIDES, STONE, arch, course, handle,
                    hinge, leaf, panel, refine, scroll_bracket, spring)
from lugares import fan, voussoirs, wall
from comercio import cartouche, lock

SAND, PALE, BRASS, WALNUT = '#f8d5a0', '#fff3d6', '#b78042', '#efb487'


def entry(p):
    r, h = 1.90, 4.20
    course(p, 0, 6.4, [(-.865, 0), (.92, 0), (.92, .142), (.885, .18), (.489, .18),
           (.489, .312), (.454, .36), (-.865, .36)], RECESS, (2, 5))
    wall(p, 6.4, 6.781, 2*r, .36, 5.74, STONE, SAND, .954)
    spring(p, 0, h, r, .954, STONE, SAND, -.954, steps=30)
    voussoirs(p, r, h, .52, .336, 15)
    p.lamina('vidrio', (0, -.64, 5.068), 3.809, 2.101)
    fan(p, h, r, -.498, 8, IRON, '#d3b581')
    arch(p, 0, h, [(1.758, -.625), (1.758, -.391), (1.872, -.391), (1.915, -.625)],
         WALNUT, 20, mat='madera')
    for s in SIDES:
        for i in range(7):
            p.caja(STONE, (s*2.561, .048, .672+i*.507), (1.278, .247, .485), bisel=.037,
                   color=SAND if i%2 else '#f4dbb3')
        p.caja(STONE, (s*2.543, .081, .566), (1.314, .398, .512), color=RECESS, bisel=.042)
        p.caja(STONE, (s*2.499, .134, 4.038), (1.402, .432, .318), color=LIGHT, bisel=.028)
        for i, start in enumerate((1.929, 1.86, 1.678, 1.323, .748)):
            p.caja(STONE, (s*(3.2+start)/2, .018, 4.441+.481*i), (3.2-start, .196, .463),
                   bisel=.028, color=SAND, fino=True)
        # Portón a medio metro de la acera, con tablero y una ventanilla enrejada.
        x = s*.946
        p.caja('madera', (x, -.719, 2.234), (1.889, .218, 3.843), color='#c58f66', bisel=.028)
        for u in (.105, 1.776):
            p.caja('madera', (s*u, -.572, 2.243), (.193, .127, 3.781), color=WALNUT, bisel=.026)
        for z, high in ((.497, .259), (1.551, .179), (3.856, .251)):
            p.caja('madera', (x, -.574, z), (1.498, .163, high), color=WALNUT, bisel=.017)
        panel(p, 'madera', x, -.625, 1.027, 1.361, .666, .12, WALNUT)
        panel(p, 'madera', x, -.619, 2.689, 1.347, 1.937, .121, WALNUT)
        p.lamina('vidrio', (x, -.486, 2.688), 1.051, 1.589)
        for i in range(-2, 3):
            p.caja(IRON, (x+i*.21, -.446, 2.698), (.036, .058, 1.719), color=BLACK, bisel=0)
            p.caja(IRON, (x+i*.21, -.402, 2.698), (.12, .051, .12), color='#ddbd92',
                   ladeo=45, bisel=.006, fino=True)
        for z in (1.884, 2.698, 3.491):
            p.caja(IRON, (x, -.421, z), (1.094, .037, .059), color=BLACK, bisel=0)
        for z in (.815, 2.241, 3.682):
            hinge(p, s*1.853, -.514, z, 1.698)
        handle(p, s*.132, -.508, 1.659, 2.267)
        p.caja(IRON, (x, -.482, .48), (1.859, .035, .173), color='#d8ab7d')
    p.caja('madera', (0, -.514, 4.068), (3.803, .357, .266), color=WALNUT, bisel=.026)
    p.caja('madera', (0, -.493, 2.203), (.088, .112, 3.72), color=WALNUT)
    lock(p, .132, -.513, 1.371)


def loggia(p):
    # El anclaje de la pieza coincide con el piso pisable, a 7,35 m.
    course(p, 0, 6.4, [(-.865, -.587), (.476, -.587), (.584, -.481), (.62, -.396),
           (1.089, -.396), (1.156, -.303), (1.156, -.217), (1.262, -.15),
           (1.262, -.047), (1.207, 0), (-.865, 0)], PALE, (1, 4, 6, 8))
    for s in SIDES:
        x = s*2.565
        scroll_bracket(p, x, .108, -.389, .631, .921, .975)
        p.caja(STONE, (x, .334, -1.356), (.673, .477, .158), color=PALE, bisel=.025)
        p.caja(STONE, (x, .561, -.36), (.812, 1.138, .119), color=HONEY, bisel=.021)
    for z, h in ((.101, .071), (.26, .057), (1.152, .052), (1.274, .089)):
        p.caja(IRON, (0, 1.126, z), (6.4, .101, h), color=BLACK, bisel=0)
    for i in range(8):
        x = (i-3.5)*.8
        for s in SIDES:
            u = x+s*.335
            p.caja(IRON, (u, 1.126, .63), (.044, .06, 1.26), color=BLACK, bisel=0)
            p.caja(IRON, (u, 1.126, .088), (.089, .108, .169), color=BLACK, fino=True)
            curve = [(0, .266), (.183, .322), (.267, .469), (.213, .623),
                     (.103, .701), (.071, .808), (.145, .935), (.262, .976),
                     (.269, 1.07), (.192, 1.108), (.135, 1.071), (.153, 1.009)]
            p.tubo(IRON, [(x+s*a, 1.126, z) for a, z in (curve if p.sencilla else refine(curve))],
                   .023, 4, color=BLACK)
        p.caja(IRON, (x, 1.126, .711), (.04, .059, .913), color=BLACK, bisel=0)
        p.caja('liso', (x, 1.151, .689), (.115, .071, .115), ladeo=45, color=BRASS, fino=True)


def salon(p):
    # Tres puertas blancas se abren al balcón. Cada una lleva una corona de siete luces.
    r, h = 1.90, 4.9
    wall(p, 6.4, 7.65, r*2, .2, h+r-.2, STONE, SAND, .697)
    spring(p, 0, h, r, .697, STONE, SAND, -.697, steps=30)
    voussoirs(p, r, h, .447, .278, 15)
    p.lamina('vidrio', (0, -.303, 3.478), 3.801, 6.651)
    arch(p, 0, h, [(1.738, -.31), (1.738, -.108), (1.925, -.108), (1.925, -.31)],
         '#ffffff', 24, mat=PAINT)
    fan(p, h, 1.763, -.182, 7)
    for i in range(-2, 3):
        p.caja(PAINT, (i*.909, -.159, 2.555), (.148 if not i%2 else .091, .249, 4.711), bisel=.013)
    for z in (.301, 1.473, 2.657, 3.819, 4.872):
        p.caja(PAINT, (0, -.175, z), (3.663, .22, .184 if z in (.301, 4.872) else .081), bisel=.011)
    for s in SIDES:
        p.caja(STONE, (s*2.555, .018, 4.799), (1.29, .414, .217), color=LIGHT)
        x = s*2.682
        p.caja(STONE, (x, .033, .493), (.878, .878, .986), color=PALE, bisel=.042)
        p.torno(STONE, (x, .172, .935), [(.42, 0), (.416, .172), (.341, .284), (.298, .358),
                (.252, 5.595), (.293, 5.678), (.371, 5.751), (.393, 5.947)], 16, color=PALE)
        p.caja(STONE, (x, .184, 6.917), (.863, .858, .208), color=HONEY, bisel=.032)
        for i in range(-2, 3):
            leaf(p, x+i*.076, .447, 6.498, .098*i, .311-abs(i)*.065, .074, .127, LIGHT)
        p.caja(STONE, (x, .176, 7.138), (.987, .982, .359), color=LIGHT, bisel=.03)
    course(p, 7.384, 6.4, [(-.735, 0), (.343, 0), (.388, .084), (.388, .299), (.612, .299),
           (.649, .394), (.649, .528), (.395, .563), (.395, .924), (.927, .924), (.967, 1.027),
           (.967, 1.149), (1.071, 1.233), (1.071, 1.399), (.983, 1.466), (-.735, 1.466)],
           LIGHT, (1, 4, 9, 11, 13))
    for i in range(10):
        p.caja(STONE, ((i-4.5)*.64, .525, 8.159), (.355, .435, .317), bisel=.032, color=HONEY)


def lateral(p):
    for j, (z, base, h) in enumerate(((0, 1.466, 4.455), (7.35, 1.492, 4.819))):
        p.mover(0, 0, z)
        total = 8.85 if j else 7.35
        wall(p, 9.40, total-.625, 2.583, base, h, STONE, SAND, .716)
        p.lamina('vidrio', (0, -.436, base+h/2), 2.611, h+.011)
        for s in SIDES:
            p.caja(STONE, (s*1.463, .053, base+h/2), (.411, .432, h+.171), color=LIGHT, bisel=.029)
            for i in range(10):
                p.caja(STONE, (s*3.152, -.005, (i+.5)*total/10), (3.057, .281, total/10-.027),
                       color=SAND if i%2 else '#f8dcb4', bisel=.04, fino=True)
            p.caja(STONE, (s*4.169, .104, total/2), (.79, .515, total), bisel=.035, color=HONEY)
        for i in range(-1, 2):
            p.caja(PAINT, (1.223*i, -.304, base+h/2), (.146, .281, h), bisel=.015)
        for i in range(5):
            p.caja(PAINT, (0, -.294, base+h*i/4), (2.407, .261, .107), bisel=0)
        if not j:
            for i in range(-4, 5):
                p.caja(IRON, (.261*i, .031, 3.66), (.061, .061, 4.415), color=BLACK, bisel=0)
            for a in range(4):
                p.caja(IRON, (0, .054, 1.951+a*1.108), (2.633, .064, .061), color=BLACK, bisel=0)
            course(p, 0, 9.396, [(-.137, 0), (.497, 0), (.497, .592), (.393, .733),
                   (.37, .949), (-.137, .949)], RECESS, (2,))
        for a in (base-.117, base+h+.135):
            p.caja(STONE, (0, .081, a), (3.775, .751, .269), bisel=.045, color=LIGHT)
        panel(p, STONE, 0, .039, base+h+.525, 3.66, .465, .203, HONEY)
        course(p, total-.625, 9.4, [(-.716, 0), (.417, 0), (.461, .076), (.461, .19),
               (.736, .318), (.823, .376), (.823, .566), (.751, .625), (-.716, .625)],
               LIGHT, (1, 4, 6))
    p.mover()
    p.caja(STONE, (0, -.217, 16.789), (9.4, .71, 1.178), color=HONEY, bisel=0)
    p.caja(STONE, (0, -.207, 17.418), (9.4, 1.099, .264), color=LIGHT, bisel=.029)
    for s in SIDES:
        p.caja(STONE, (s*4.091, -.156, 16.828), (1.141, 1.102, 1.25), color=PALE, bisel=.035)


def crest(p):
    # El calado permite ver el cielo a los lados de la cartela.
    course(p, 0, 19.2, [(-.746, 0), (.453, 0), (.453, .174), (.344, .263), (-.747, .263)],
           HONEY, (2,))
    for s in SIDES:
        for x in (4.207, 8.972):
            p.caja(STONE, (s*x, -.136, .755), (1.19, 1.102, 1.505), color=SAND, bisel=.037)
            p.caja(STONE, (s*x, -.148, 1.52), (1.247, 1.247, .234), color=LIGHT, bisel=.031)
            p.torno(STONE, (s*x, -.148, 1.62), [(.491, 0), (.402, .169), (.244, .219),
                    (.326, .406), (.27, .574), (.075, .683)], 14, color=HONEY)
        p.caja(STONE, (s*6.553, -.106, 1.259), (4.373, .801, .26), color=LIGHT, bisel=.031)
        for i in range(7):
            p.torno(STONE, (s*(5.08+i*.497), -.103, .233),
                    [(.166, 0), (.166, .112), (.099, .198), (.179, .356), (.179, .446),
                     (.079, .688), (.132, .771), (.132, .903)], 10, color=LIGHT)
    p.placa(STONE, (0, -.713, .245), [(-3.721, 0), (-3.721, 1.044), (-2.172, 1.38),
            (-1.329, 2.384), (-.586, 2.819), (.586, 2.819), (1.329, 2.384), (2.172, 1.38),
            (3.721, 1.044), (3.721, 0)], 1.055, color=HONEY, bisel=.044)
    for s in SIDES:
        for i in range(4):
            leaf(p, s*(1.451+.399*i), .334, .429, s*.778, 1.032-i*.146, .181, .23)
        curve = [(3.74, 1.236), (2.879, 1.415), (2.421, 1.625), (1.951, 2.051),
                 (1.529, 2.708), (.831, 3.175), (.332, 3.331), (0, 3.331)]
        p.tubo(STONE, [(s*x, .215, z) for x, z in refine(curve)], .179, 8, color=LIGHT)
    cartouche(p, 1.746, .294, 6.326)
    p.torno(STONE, (0, .093, 3.232), [(.387, 0), (.384, .163), (.253, .249),
            (.208, .466), (.058, .568)], 16, color=LIGHT)


def apron(p):
    """Diez peldaños bajo los tres umbrales. La calle corta el tramo en diagonal."""
    profile = [(-.205, 0), (3.82, 0)]
    for j in range(10):
        f, h = 3.82-.29*j, .18*(j+1)
        profile.extend([(f, h-.027), (f-.029, h)])
        if j < 9:
            profile.append((f-.29, h))
    profile.append((-.205, 1.8))
    course(p, 0, 19.2, profile, RECESS, range(2, 30, 3))


THEATRE = [
    ('cen_colon_escalinata', apron, {'pared': False}),
    ('cen_colon_portada', entry, {'pared': False}),
    ('cen_colon_balcon', loggia, {'alcance': .5}),
    ('cen_colon_salon', salon, {'pared': False}),
    ('cen_colon_lateral', lateral, {'pared': False}),
    ('cen_colon_remate', crest, {'pared': False}),
]
