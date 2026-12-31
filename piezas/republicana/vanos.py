"""Carpintería de los altos, vuelta de esquina y tramos de piedra y forja."""
from math import cos, sin, pi

from oficio import (BLACK, HONEY, IRON, LIGHT, PAINT, RECESS, SIDES, STONE, arch,
                    cornice_bands, course, handle, hexa, hinge, leaf, spring, refine)


def lights(p, h, door=False, curved=False):
    """Una UV para el cuarto entero. Encuentros, bisagras y tapajuntas por delante."""
    p.lamina('vidrio', (0, -.174, h / 2), 1.194, h - .006)
    crown = h - .6 if curved else h
    bar = crown if curved else h - (.478 if door else .405)
    foot = .153 if door else .082
    for s in SIDES:
        p.caja(PAINT, (s * .564, -.128, crown/2), (.08, .122, crown), bisel=.011)
        p.caja(PAINT, (s * .494, -.124, bar/2), (.063, .095, bar), bisel=.007)
        p.caja(PAINT, (s * .032, -.119, bar/2), (.064, .106, bar), bisel=.005)
        p.caja(PAINT, (s * .265, -.126, foot/2), (.416, .105, foot), bisel=.009)
        for z in ((.36, bar-.31) if not door else (.29, 1.09, bar-.25)):
            hinge(p, s * .526, -.065, z, .8)
        p.caja(PAINT, (s * .26, -.065, .052), (.508, .052, .048), fino=True)
        if door:
            p.caja(PAINT, (s * .265, -.107, .893), (.42, .103, .126), bisel=.009)
            p.caja(PAINT, (s * .265, -.05, .879), (.42, .028, .035), fino=True)
        for z in ((.493, 1.375, 1.783) if door else (.598, 1.123)):
            p.caja(PAINT, (s * .263, -.134, z), (.409, .056, .035), bisel=.004)
        if not curved:
            p.caja(PAINT, (s * .271, -.125, (bar + h)/2), (.042, .082, h - bar), bisel=.006)
        p.caja(PAINT, (s * .259, -.14, (foot + bar)/2), (.029, .041, bar - foot), bisel=0)
    p.caja(PAINT, (0, -.058, bar/2), (.048, .044, bar), bisel=.006, fino=True)
    p.caja(PAINT, (0, -.106, bar), (1.08, .143, .099), bisel=.012)
    p.caja(PAINT, (0, -.038, bar+.024), (1.087, .05, .033), fino=True)
    if not curved:
        p.caja(PAINT, (0, -.121, h-.033), (1.09, .116, .072))
        p.caja(PAINT, (0, -.13, (bar+h)/2), (.04, .074, h-bar), bisel=.005)
        for s in SIDES:
            for t in SIDES:
                p.tubo(PAINT, [(s*.27, -.122, (bar+h)/2), (0, -.122, (bar+h)/2 + t*(h-bar)*.38)],
                       .016, 4, fino=True)
    else:
        spring(p, 0, bar, .6, .161)
        arch(p, 0, bar, [(.52, -.166), (.52, -.081), (.595, -.081), (.595, -.166)], mat=PAINT, color='#ffffff')
        for i in range(1, 6):
            p.tubo(PAINT, [(r*cos(pi*i/6), -.114, bar + r*sin(pi*i/6)) for r in (.165, .535)], .019, 5)
        arch(p, 0, bar, [(.144, -.14), (.144, -.081), (.18, -.081), (.18, -.14)], '#ffffff', 14, mat=PAINT)
    handle(p, .052, -.063, .94 if door else .825, 1 if door else .79)


def surround(p, h, door=False, curved=False):
    profile = [(-.19, 0), (.078, 0), (.091, .014), (.091, .035), (.061, .051),
               (.061, .105), (.118, .13), (.129, .151), (.114, .174), (-.018, .174),
               (-.018, .024), (-.19, .024)]
    if p.sencilla:
        profile = [profile[i] for i in (0, 1, 5, 7, 8, 9, 10, 11)]
    for s in SIDES:
        p.moldura(STONE, (s*.59, 0, h/2), profile, h, ladeo=s*90, color=LIGHT)
        p.caja(STONE, (s*.689, .046, .113), (.224, .197, .226), color=HONEY, bisel=.012)
        p.caja(STONE, (s*.689, .065, .213), (.23, .19, .043), color=LIGHT, fino=True)
        p.caja(STONE, (s*.689, .05, h-.053), (.224, .194, .106), color=HONEY)
        p.caja(STONE, (s*.689, .069, h-.015), (.254, .223, .054), color=LIGHT, fino=True)
    if not door:
        course(p, 0, 1.678, [(-.189, -.128), (.13, -.128), (.153, -.102), (.165, -.071),
               (.206, -.068), (.224, -.053), (.224, -.024), (.203, -.012), (.083, 0), (-.189, 0)],
               HONEY, (1, 4, 6), .19)
    if curved:
        return
    p.caja(STONE, (0, .012, h+.072), (1.54, .254, .152), color=HONEY, bisel=.012)
    p.caja(STONE, (0, .13, h+.031), (1.51, .066, .053), color=LIGHT, fino=True)
    course(p, h+.127, 1.79, [(-.014, 0), (.154, 0), (.175, .019), (.176, .038), (.212, .073),
           (.272, .073), (.283, .084), (.283, .127), (.266, .14), (-.014, .14)], LIGHT, (1, 5, 7), .37)


def french_door(p):
    lights(p, 2.7, door=True)
    surround(p, 2.7, door=True)
    course(p, -.009, 1.264, [(-.21, 0), (.1, 0), (.083, .03), (-.21, .038)], RECESS, (1,))
    for s in SIDES:
        p.caja(STONE, (s*.68, .138, 2.78), (.143, .115, .166), color=LIGHT, afina=(1.3, 1))
        for i in range(-1, 2):
            leaf(p, s*.68, .194, 2.719, .056*i, .109-abs(i)*.026, .017, .017, HONEY)


def corner(p):
    """Dos caras del mismo inglete. El vértice del muro es el origen."""
    bands = cornice_bands()
    vertices, faces, colors, rows = [(0, 0, 0)], [], [], [[0, 0, 0]]
    for color, band in bands:
        for r, z in band:
            n = len(vertices)
            if r:
                vertices.extend([(0, r, z), (r, r, z), (r, 0, z)])
                row = [n, n+1, n+2]
            else:
                vertices.append((0, 0, z))
                row = [n] * 3
            for i in (0, 1):
                faces.append(tuple(dict.fromkeys((rows[-1][i], rows[-1][i+1], row[i+1], row[i]))))
                colors.append(hexa(color))
            rows.append(row)
    faces.extend(tuple(row[i] for row in rows) for i in (0, 2))
    p.malla(STONE, vertices, faces, color=colors + [hexa(HONEY)]*2, suave=28)
    for j in (1, 5, 7, 11, 13, 19, 21, 23, 25, 29, 34, 36):
        p.partes[-1][4][2*j:2*j+2] = 1
    for x, f in ((.071, .164), (.164, .071), (.174, .174)):
        p.caja(STONE, (x, f, .18), (.094, .094, .119), bisel=.01, color=LIGHT)
    p.caja(STONE, (.322, .322, .477), (.31, .31, .034), giro=45, color=HONEY)
    p.torno(STONE, (.322, .322, .466), [(.14, 0), (.14, .023), (.11, .033), (.073, .026),
            (.046, .062)], 12, cabeceo=180, color=LIGHT)
    for i in range(8):
        a = pi*i/4
        p.tubo(STONE, [(.322 + r*cos(a), .322 + r*sin(a), z) for r, z in
               ((.027, .418), (.066, .412), (.105, .438))], [.009, .023, .008], 5, color=HONEY, fino=True)


def belt(p):
    course(p, 0, 3, [(0, 0), (.052, 0), (.076, .017), (.076, .043), (.115, .063),
           (.115, .089), (.105, .099), (.087, .099), (.087, .175), (.143, .175), (.173, .201),
           (.181, .224), (.214, .23), (.23, .245), (.23, .293), (.219, .305), (0, .32)],
           LIGHT, (1, 5, 9, 12, 14))
    for i in range(12):
        p.caja(STONE, ((i-5.5)*.25, .105, .138), (.203, .065, .054), color=HONEY,
               bisel=.007, afina=(.91, 1))


def plinth(p):
    # La garganta de la reja es más honda que las juntas de los sillares.
    p.caja(STONE, (0, .009, .431), (1.5, .061, .838), bisel=0, color='#826f65')
    for i, (z, a, b) in enumerate(((.149, -.75, .015), (.149, .015, .75), (.44, -.75, -.265),
                                    (.44, .265, .75), (.707, -.75, -.412), (.707, -.412, .412),
                                    (.707, .412, .75))):
        p.caja(STONE, ((a+b)/2, .072, z), (b-a-.014, .126, [.292, .274, .241][min(i//2, 2)]),
               color=['#b8a595', '#bcaea4', '#d5beb1', '#d2beb1', RECESS, '#e4cdb3', RECESS][i],
               bisel=.023)
    course(p, .813, 1.5, [(0, 0), (.153, 0), (.165, .012), (.165, .049), (.144, .074), (0, .087)],
           '#e2cbb8', (1, 3))
    p.caja('liso', (0, .047, .442), (.532, .013, .29), bisel=0, color='#211d1e')
    for s in SIDES:
        p.caja(IRON, (s*.241, .094, .441), (.042, .073, .28), color=BLACK)
        p.caja(IRON, (0, .094, .441+s*.12), (.452, .076, .037), color=BLACK)
    for i in range(-3, 4):
        p.caja(IRON, (i*.061, .088, .442), (.014, .026, .215), bisel=0, color=BLACK)
        p.caja(IRON, (i*.061, .106, .443), (.037, .026, .037), ladeo=45, color='#d8b393',
               bisel=.004, fino=True)
    p.caja(IRON, (0, .088, .442), (.45, .028, .015), bisel=0, color=BLACK)


def distant_window(p):
    """A distancia se leen cuatro planos de sombra y la cruz del bastidor."""
    p.lamina('vidrio', (0, -.174, 1.05), 1.194, 2.094)
    for s in SIDES:
        p.caja(STONE, (s*.677, -.03, 1.05), (.174, .32, 2.10), color=LIGHT)
        p.caja(PAINT, (s*.549, -.124, 1.05), (.107, .131, 2.10))
    p.caja(PAINT, (0, -.111, 1.05), (.107, .131, 2.1))
    for z, h in ((.041, .082), (1.123, .043), (1.695, .107), (2.067, .071)):
        p.caja(PAINT, (0, -.122, z), (1.036, .134, h))
    p.caja(STONE, (0, .053, -.266), (1.481, .163, .364), color=RECESS)
    p.caja(STONE, (0, .017, -.064), (1.678, .414, .128), color=HONEY)
    p.caja(STONE, (0, .012, 2.172), (1.54, .254, .152), color=HONEY)
    course(p, 2.227, 1.79, [(-.014, 0), (.154, 0), (.213, .073), (.283, .078),
           (.283, .14), (-.014, .14)], LIGHT)


def straight(p):
    if p.sencilla:
        distant_window(p)
        return
    lights(p, 2.1)
    surround(p, 2.1)
    p.caja(STONE, (0, .036, -.264), (1.464, .117, .286), bisel=.018, color=RECESS)
    p.caja(STONE, (0, .094, -.266), (1.028, .062, .172), bisel=.022, color=LIGHT, afina=(1.073, 1))
    for s in SIDES:
        p.caja(STONE, (s*.651, .073, -.268), (.178, .136, .309), bisel=.016, color=HONEY)
        p.caja(STONE, (s*.651, .144, -.251), (.087, .031, .086), ladeo=45, color=LIGHT, fino=True)
    course(p, -.448, 1.562, [(0, 0), (.136, 0), (.153, .017), (.153, .049), (.099, .072), (0, .072)],
           HONEY, (1, 3), .15)


def arched(p):
    lights(p, 2.3, curved=True)
    surround(p, 1.7, curved=True)
    arch(p, 0, 1.7, [(.584, -.169), (.584, .077), (.602, .092), (.63, .092),
         (.643, .061), (.728, .061), (.75, .112), (.771, .112), (.771, -.016), (.608, -.016),
         (.608, -.169)], LIGHT, wear=(1, 3, 5))
    if not p.sencilla:
        for i in range(9):
            arch(p, 0, 1.7, [(.644, .047), (.652, .083), (.718, .086), (.727, .048)],
                 HONEY if i % 2 else LIGHT, 3, pi*i/9+.007, pi*(i+1)/9-.007, wear=(0,))
    p.caja(STONE, (0, .094, 2.409), (.153, .218, .282), afina=(1.8, 1.35), bisel=.015, color=HONEY)
    p.caja(STONE, (0, .124, 2.552), (.308, .245, .047), bisel=.012, color=LIGHT)
    for k in (-1, 0, 1):
        leaf(p, k*.014, .218, 2.317, k*.076, .186-.038*abs(k), .029, .039)


def gallery(p):
    """Borde a medio paso de los barrotes. Cada eje se puede repetir sin poste doble."""
    course(p, 0, 3, [(0, -.164), (.426, -.164), (.463, -.134), (.481, -.097),
           (.515, -.097), (.515, -.075), (.55, -.056), (.55, -.015), (.534, 0), (0, 0)],
           LIGHT, (1, 3, 5, 7))
    for s in SIDES:
        p.moldura(STONE, (s*1.08, 0, -.161), [(0, 0), (.436, 0), (.436, -.055), (.378, -.102),
                  (.271, -.145), (.162, -.25), (.148, -.354), (0, -.354)], .22, bisel=.012, color=HONEY)
        p.caja(STONE, (s*1.08, .081, -.529), (.26, .165, .053), color=LIGHT)
    for z in (.082, .19, .85, .925):
        p.caja(IRON, (0, .489, z), (3, .034, .026), bisel=0, color=BLACK)
    p.moldura(IRON, (0, .489, .939), [(-.039, 0), (.039, 0), (.039, .034), (.026, .049),
              (-.026, .049), (-.039, .034)], 3, color=BLACK)
    for j in range(5):
        x = (j-2)*.6
        for s in SIDES:
            u = x+s*.246
            p.caja(IRON, (u, .489, .484), (.025, .036, .97), bisel=0, color=BLACK)
            p.caja(IRON, (u, .489, .045), (.054, .068, .09), color=BLACK, fino=True)
            for t in SIDES:
                # Roleos en lira entre dos postes. La hoja de punta llega al travesaño.
                curve = [(.02, .066), (.11, .105), (.187, .192), (.188, .257), (.145, .307),
                         (.085, .309), (.053, .27), (.063, .226), (.103, .215), (.122, .242)]
                if p.sencilla:
                    curve = [curve[i] for i in (0, 2, 4, 6, 8)]
                else:
                    curve = refine(curve)
                p.tubo(IRON, [(x+s*a, .489, .52+t*b) for a, b in curve], .015, 4, color=BLACK)
        p.caja(IRON, (x, .49, .521), (.023, .027, .827), bisel=0, color=BLACK)
        p.caja(IRON, (x, .494, .52), (.101, .032, .101), ladeo=45, color='#d3b196')
        p.caja(IRON, (x, .513, .52), (.061, .025, .061), ladeo=45, color=BLACK, fino=True)
        for i in range(4):
            p.tubo(IRON, [(x+(i-1.5)*.142 + .055*cos(j*pi/4), .489, .136+.046*sin(j*pi/4))
                          for j in range(8)], .011, 4, color=BLACK, cerrado=True, fino=True)


def end_rail(p):
    """Cabo reversible. El pasamanos termina en el eje de la cara frontal."""
    for z in (.082, .19, .85, .925):
        p.caja(IRON, (0, .245, z), (.034, .49, .026), bisel=0, color=BLACK)
    p.moldura(IRON, (0, .245, .939), [(-.03, 0), (.03, 0), (.03, .034), (.021, .049),
              (-.021, .049), (-.03, .034)], .49, giro=90, color=BLACK)
    for f in (.028, .462):
        p.caja(IRON, (0, f, .484), (.044, .044, .968), bisel=.005, color=BLACK)
        p.caja(IRON, (0, f, .04), (.058, .056, .08), bisel=.008, color=BLACK)
        for z in (.19, .85):
            p.caja(IRON, (0, f, z), (.06, .055, .047), color='#d1b598', fino=True)
    p.caja(IRON, (0, .245, .51), (.025, .025, .859), color=BLACK, bisel=0)
    p.caja(IRON, (0, .245, .52), (.059, .086, .086), cabeceo=45, color='#d3b196')
    for s in SIDES:
        for t in SIDES:
            curve = [(.011, .062), (.08, .106), (.148, .187), (.152, .249), (.119, .302),
                     (.073, .307), (.04, .269), (.049, .226), (.081, .219), (.098, .24)]
            if p.sencilla:
                curve = [curve[i] for i in (0, 2, 4, 6, 8)]
            else:
                curve = refine(curve)
            p.tubo(IRON, [(0, .245+s*a, .52+t*b) for a, b in curve], .014, 4, color=BLACK)
    for i in range(3):
        p.tubo(IRON, [(0, .245+(i-1)*.136 + .053*cos(j*pi/5), .136+.046*sin(j*pi/5))
                      for j in range(10)], .011, 4, color=BLACK, cerrado=True, fino=True)


OPENINGS = [
    ('rep_balcon_cabo', end_rail, {'alcance': .32}),
    ('rep_puerta_balcon', french_door, {'datos': {'vano': [1.2, 2.7]}}),
    ('rep_cornisa_esquina', corner, {'pared': False}),
    ('rep_imposta', belt, {}),
    ('rep_zocalo', plinth, {}),
    ('rep_ventana_recta', straight, {'datos': {'vano': [1.2, 2.1]}}),
    ('rep_ventana_arco', arched, {'datos': {'vano': [1.2, 2.3]}}),
    ('rep_balcon_tramo', gallery, {'alcance': .32}),
]
