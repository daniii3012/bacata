"""Primer piso a la altura del peatón. La cortina usa el mismo cajón abierta y cerrada."""
from math import cos, pi, sin

from oficio import (BLACK, HONEY, IRON, LIGHT, PAINT, RECESS, SIDES, STONE,
                    arch, course, handle, hexa, hinge, leaf, panel, refine, sweep)

OAK, DARK, BRASS = '#ffcda2', '#caa686', '#a67642'
WOOD = 'madera'


def lock(p, x, f, z):
    """Bocallave torneado y ranura con cuerpo troncocónico."""
    if p.sencilla:
        return
    p.torno('liso', (x, f, z), [(.031, 0), (.031, .009), (.025, .014), (.021, .014),
            (.019, .018)], 10, color=BRASS, cabeceo=90)
    p.placa('liso', (x, f+.017, z), [(-.006, -.012), (.006, -.012), (.003, .001), (.007, .006),
            (.004, .011), (-.004, .011), (-.007, .006), (-.003, .001)], .003, color='#241918', bisel=0)


def storefront(p):
    # Las jambas se meten en el vano. Quedan 10 cm por lado para el encuentro con el muro.
    for s in SIDES:
        p.caja(STONE, (s*1.223, -.041, 1.397), (.118, .248, 2.794), bisel=.014, color=HONEY)
        p.caja(STONE, (s*1.223, -.017, .19), (.153, .312, .38), bisel=.026, color=RECESS)
        p.caja(IRON, (s*1.131, -.004, 1.39), (.079, .154, 2.73), bisel=.011, color=BLACK)
        p.caja(IRON, (s*1.125, .074, 1.396), (.033, .024, 2.717), bisel=.005, color='#c7b59f', fino=True)
        for z in (.265, 1.317, 2.518):
            p.torno(IRON, (s*1.127, .076, z), [(.013, 0), (.013, .013), (.009, .018)],
                    6, color='#d0b698', cabeceo=90, fino=True)
    course(p, 0, 2.368, [(-.28, 0), (.168, 0), (.176, .019), (.153, .046), (.06, .056),
           (-.28, .056)], '#e3cbbb', (1, 2))
    p.moldura(IRON, (0, 0, 2.612), [(-.256, 0), (.101, 0), (.124, .018), (.124, .105),
              (.104, .15), (.056, .188), (-.256, .188)], 2.375, color='#bbcad1')
    p.caja(IRON, (0, .118, 2.653), (2.35, .031, .036), color=BLACK)
    course(p, 2.792, 2.607, [(-.026, 0), (.121, 0), (.165, .031), (.181, .069),
           (.181, .106), (.161, .118), (-.026, .118)], LIGHT, (1, 4), .16)


def shop(p):
    storefront(p)
    p.lamina('vidrio', (0, -.269, 1.36), 2.322, 2.62)
    for x, w in ((-1.088, .108), (.221, .12), (1.086, .113)):
        p.caja(PAINT, (x, -.175, 1.345), (w, .214, 2.596), bisel=.013)
        p.caja(PAINT, (x, -.072, 1.344), (.042, .037, 2.59), fino=True)
    # Montante de cinco luces y florón de vidrio en rombo.
    for z, h in ((2.174, .13), (2.589, .083)):
        p.caja(PAINT, (0, -.156, z), (2.178, .216, h), bisel=.011)
        p.caja(PAINT, (0, -.053, z+.023), (2.193, .057, .034), fino=True)
    for x in (-.815, -.433, -.045, .664):
        p.caja(PAINT, (x, -.207, 2.396), (.045, .127, .339), bisel=.005)
    for i in range(4):
        p.tubo(PAINT, [(-.433+.31*cos(i*pi/2), -.115, 2.395+.176*sin(i*pi/2)),
                       (-.433+.31*cos((i+1)*pi/2), -.115, 2.395+.176*sin((i+1)*pi/2))], .018, 5)
    # Mostrador. El proyecto dibuja el interior en el propio vidrio, detrás de los libros.
    p.caja(STONE, (-.434, -.041, .139), (1.299, .373, .183), color=RECESS, bisel=.023)
    p.caja(PAINT, (-.434, -.119, .362), (1.287, .292, .286), bisel=.015)
    p.caja(PAINT, (-.434, -.081, .513), (1.309, .32, .071), bisel=.014)
    for x in (-.738, -.132):
        panel(p, PAINT, x, .019, .362, .551, .194, .038)
    p.caja(WOOD, (-.434, -.142, .542), (1.233, .262, .028), color=OAK, bisel=.005)
    p.caja(PAINT, (-.434, -.215, 1.339), (.043, .121, 1.58), bisel=.006)
    if not p.sencilla:
        for i, (x, w, h, c) in enumerate(((-.901, .14, .233, '#aa5942'), (-.72, .187, .266, '#dd9e4a'),
                                          (-.53, .148, .207, '#456c6c'), (.026, .185, .285, '#893d35'))):
            p.caja('liso', (x, -.17, .556+h/2), (w, .052, h), color=c, cabeceo=-11, bisel=.004)
            p.caja('liso', (x, -.146, .56+h*.63), (w*.64, .013, .039), color='#e7cea4', cabeceo=-11, bisel=0)
        for j, c in enumerate(('#76523e', '#973e31', '#344d4d', '#a27547')):
            p.caja('liso', (-.208+.008*j, -.138, .576+.041*j), (.206, .136, .039), color=c, bisel=.003)
            p.caja('liso', (-.208+.008*j, -.07, .576+.041*j), (.197, .008, .021), color='#e8cfa7', bisel=0)
    # Hoja derecha independiente con chapa, tres pernios y una patada de latón gastada.
    for x in (.326, .994):
        p.caja(PAINT, (x, -.171, 1.084), (.097, .164, 2.067), bisel=.011)
    for z, h in ((.239, .368), (1.002, .1), (2.06, .1)):
        p.caja(PAINT, (.66, -.171, z), (.577, .164, h), bisel=.014)
    for z in (.28, 1.027, 1.921):
        hinge(p, 1.038, -.077, z)
    panel(p, PAINT, .66, -.096, .278, .51, .202, .04)
    p.caja(IRON, (.66, -.083, .106), (.727, .023, .095), color='#d6ad79', bisel=.006)
    handle(p, .329, -.085, 1.065, 1.29)
    lock(p, .329, -.085, .859)
    for i in range(3):
        p.caja(IRON, (0, .005, 2.502+i*.041), (2.22, .045, .041), color='#adb8c1', bisel=.009)


def shutter(p):
    storefront(p)
    # Una sección plegada en vez de decenas de cajas superpuestas.
    profile = [(-.104, .137), (-.029, .137)]
    repeat = 13 if p.sencilla else 32
    for j in range(repeat):
        for k, f in ((.11, -.006), (.43, .008), (.72, .008), (.9, -.009), (1, -.029)):
            profile.append((f, .137+2.48*(j+k)/repeat))
    profile.append((-.104, 2.617))
    course_colors = ['#bbc6ca', '#b5bdbf', '#ccd3d5', '#909ba4', '#727981']
    colors = [course_colors[-1]] + course_colors*repeat + ['#657386']*4
    sweep(p, [[(s*1.122, f, z) for f, z in profile] for s in SIDES],
          [hexa(c) for c in colors], tuple(range(1, 5*repeat, 5)), IRON, 18)
    p.caja(IRON, (0, .018, .111), (2.235, .126, .143), bisel=.012, color=BLACK)
    p.caja(IRON, (0, .079, .069), (2.207, .046, .031), color='#d7b8a4', fino=True)
    for s in SIDES:
        x = s*.703
        p.caja(IRON, (x, .006, .273), (.182, .036, .172), bisel=.009, color='#8699a8')
        p.tubo(IRON, [(x+s*a, f, z) for a, f, z in ((-.07, .022, .308), (-.07, .081, .308),
               (-.05, .102, .308), (.05, .102, .308), (.07, .081, .308), (.07, .022, .308))],
               .016, 6, color='#d2c0af')
        for j in range(3):
            p.torno(IRON, (s*1.044, .001, .202+.077*j), [(.012, 0), (.012, .019), (.007, .023)],
                    6, cabeceo=90, color=BLACK, fino=True)
        for a in SIDES:
            p.torno(IRON, (x+a*.064, .021, .226), [(.012, 0), (.012, .01)],
                    6, cabeceo=90, color='#dbbb94', fino=True)
    p.caja(IRON, (0, .075, .186), (.136, .077, .191), bisel=.011, color=BLACK)
    p.tubo(IRON, [(.041*cos(i*pi/8), .098, .269+.056*sin(i*pi/8)) for i in range(9)],
           .01, 6, color='#dad2bc', fino=True)
    p.caja('liso', (0, .118, .218), (.103, .06, .091), bisel=.012, color=BRASS)
    lock(p, 0, .147, .218)


def cartouche(p, z, f, scale=1):
    """Cartela vacía. Borde con lóbulo arriba y dos caídas de hojas a cada lado."""
    edge = [(0, -.216), (.097, -.166), (.158, -.082), (.158, .045), (.195, .121),
            (.13, .158), (.055, .132), (0, .187)]
    outline = edge + [(-x, h) for x, h in edge[1:-1][::-1]]
    for i, (r, col) in enumerate(((1, LIGHT), (.82, RECESS), (.705, HONEY))):
        p.placa(STONE, (0, f+i*.046*scale, z), [(x*r*scale, h*r*scale) for x, h in outline],
                .062*scale, bisel=.009*scale, color=col)
    for s in SIDES:
        for i in range(3):
            leaf(p, s*.124*scale, f+.014, z-.116*scale, s*(.29-.05*i)*scale,
                 (.044+.088*i)*scale, .042*scale, .06*scale)


def portal(p):
    course(p, 0, 2.316, [(-.314, 0), (.188, 0), (.184, .031), (.134, .071), (-.314, .076)],
           RECESS, (1, 2))
    for s in SIDES:
        x = s * 1.236
        p.caja(STONE, (s*1.104, -.076, 1.618), (.121, .426, 3.192), bisel=.013, color=HONEY)
        p.caja(STONE, (x, .067, .254), (.432, .354, .508), bisel=.024, color=RECESS)
        p.caja(STONE, (x, .082, .496), (.452, .377, .081), bisel=.015, color=LIGHT)
        p.caja(STONE, (x, .066, 1.726), (.317, .273, 2.418), bisel=.012, color=HONEY)
        panel(p, STONE, x, .199, 1.72, .222, 2.224, .033, LIGHT)
        for i in (-1, 0, 1):
            p.caja(STONE, (x+i*.048, .23, 1.73), (.024, .024, 2.055), bisel=.007, color=RECESS, fino=True)
        p.caja(STONE, (x, .101, 2.94), (.363, .306, .1), color=LIGHT)
        p.caja(STONE, (x, .105, 3.071), (.327, .272, .209), afina=(1.28, 1.33), bisel=.014, color=HONEY)
        for i in range(-2, 3):
            leaf(p, x+i*.038, .244, 2.968, i*.048, .183-.024*abs(i), .029, .062)
        p.caja(STONE, (x, .11, 3.172), (.456, .388, .073), color=LIGHT)
        # Bastidor de nogal. Las hojas se cierran sobre una astrágala central.
        p.caja(WOOD, (s*.525, -.235, 1.37), (1.049, .128, 2.618), color=DARK, bisel=.009)
        for xx in (.066, .977):
            p.caja(WOOD, (s*xx, -.148, 1.37), (.135, .094, 2.614), color=OAK, bisel=.009)
        for zz, h in ((.172, .188), (.893, .144), (2.512, .221)):
            p.caja(WOOD, (s*.524, -.145, zz), (.785, .083, h), bisel=.008, color=OAK)
        for zz, h in ((.546, .499), (1.691, 1.373)):
            panel(p, WOOD, s*.524, -.178, zz, .714, h, .086, '#f6c898')
            panel(p, WOOD, s*.524, -.099, zz, .513, h-.195, .036, OAK)
        for i in range(5):
            p.caja(IRON, (s*(.21+i*.156), -.096, .895), (.039, .024, .039), ladeo=45, bisel=.005,
                   color='#e7bc83', fino=True)
        for zz in (.293, 1.204, 2.378):
            hinge(p, s*1.026, -.095, zz, 1.23)
        p.caja(IRON, (s*.524, -.094, .163), (.961, .034, .127), color='#d2a773', bisel=.009)
        handle(p, s*.077, -.104, 1.187, 1.48)
        # Aldaba sobre rosetón, con argolla separada del tablero.
        xx = s*.524
        p.torno(IRON, (xx, -.073, 1.876), [(.13, 0), (.13, .023), (.091, .042),
                (.071, .04), (.042, .082)], 12, cabeceo=90, color='#b79b79')
        n = 24 if p.sencilla else 48
        p.tubo('liso', [(xx+.091*cos(i*2*pi/n), .007, 1.78+.113*sin(i*2*pi/n)) for i in range(n)],
               .017, 5 if p.sencilla else 8, cerrado=True, color=BRASS)
        p.torno('liso', (xx, -.067, 1.648), [(.043, 0), (.038, .045), (.023, .059)], 8,
                cabeceo=90, color=BRASS, fino=True)
        if not p.sencilla:
            for i in range(7):
                a = (i-3)*.385
                leaf(p, xx, -.065, 1.931, .243*sin(a), .265*cos(a), .033, .035, '#ffdeae', WOOD)
    p.caja(WOOD, (0, -.093, 1.374), (.049, .058, 2.601), color=OAK)
    lock(p, .081, -.099, 1.004)
    p.lamina('vidrio', (0, -.243, 2.895), 2.177, .643)
    for z, h in ((2.672, .129), (3.154, .102)):
        p.caja(WOOD, (0, -.156, z), (2.156, .243, h), color=OAK)
    for j in range(-3, 4):
        x = .303*j
        p.caja(IRON, (x, -.134, 2.922), (.036, .051, .401), color=BLACK, bisel=0)
        for s in SIDES:
            p.tubo(IRON, [(x, -.124, 2.731), (x+s*.141, -.124, 2.92), (x, -.124, 3.116)],
                   .016, 4, color=BLACK, fino=True)
    p.caja(STONE, (0, .019, 3.281), (2.837, .339, .173), bisel=.012, color=HONEY)
    course(p, 3.338, 2.957, [(-.03, 0), (.194, 0), (.217, .022), (.217, .053), (.282, .105),
           (.339, .105), (.356, .118), (.356, .159), (.344, .173), (-.03, .173)], LIGHT, (1, 5, 7), .3)
    p.placa(STONE, (0, 0, 3.493), [(-.91, 0), (-.47, .069), (-.232, .175), (0, .228),
            (.232, .175), (.47, .069), (.91, 0)], .223, color=HONEY, bisel=.011)
    cartouche(p, 3.484, .329)


def masonry(p):
    p.caja(STONE, (0, .009, .875), (1.50, .061, 1.75), bisel=0, color='#9e8878')
    for j in range(4):
        edges = [-.75, -.375, .375, .75] if j%2 else [-.75, 0, .75]
        for i, (a, b) in enumerate(zip(edges, edges[1:])):
            tint = (LIGHT, '#f5ebd5', HONEY, '#f2deca')[(i+j)%4]
            panel(p, STONE, (a+b)/2, .035, .4375*(j+.5), b-a-.017, .421, .105, tint)


def iron_arm(p, x, z, reach, drop):
    """Tornapunta con espiral y zapata. El canto de la pletina mira a la calle."""
    p.caja(IRON, (x, .04, z-drop/2), (.118, .081, drop+.128), bisel=.01, color=BLACK)
    p.caja(IRON, (x, reach/2, z), (.058, reach, .065), color=BLACK)
    curve = [(.022, -1), (.128, -.78), (.284, -.49), (.466, -.28), (.612, -.21),
             (.778, -.20), (.889, -.16), (.937, -.08), (.938, 0)]
    p.tubo(IRON, [(x, f*reach, z+h*drop) for f, h in curve], .033, 5, color=BLACK)
    if p.sencilla:
        return
    coil = [(.519, -.238), (.389, -.126), (.296, -.094), (.206, -.134), (.163, -.238),
            (.176, -.36), (.229, -.426), (.296, -.417), (.331, -.336), (.312, -.265), (.27, -.274)]
    p.tubo(IRON, [(x, f*reach, z+h*drop) for f, h in refine(coil)], .02, 5, color=BLACK)
    for h in (-drop, 0):
        p.torno(IRON, (x, .075, z+h), [(.024, 0), (.024, .018), (.018, .024)], 6,
                cabeceo=90, color='#ded0b2')


def canopy(p):
    # Cuatro calles con tapajuntas de hierro y canal de goteo al frente.
    for s in SIDES:
        iron_arm(p, s*1.19, .668, 1.037, .583)
        p.caja(IRON, (s*1.19, .063, .774), (.128, .118, .228), color=BLACK)
    p.caja(IRON, (0, 1.004, .699), (2.972, .083, .075), bisel=.009, color=BLACK)
    for i in range(5):
        x = (i-2)*.729
        p.caja(IRON, (x, .605, .799), (.057, 1.236, .074), cabeceo=8, bisel=.009, color=BLACK)
        if i<4:
            p.lamina('vidrio', (x+.3645, .601, .803), .726, 1.207, cabeceo=98)
        p.caja(IRON, (x, 1.195, .673), (.077, .069, .14), bisel=.009, color=BLACK, fino=True)
    p.caja(IRON, (0, .056, .884), (3, .126, .156), bisel=.012, color=BLACK)
    p.moldura(IRON, (0, 1.198, .678), [(-.061, -.044), (.019, -.044), (.072, -.009), (.08, .046),
              (.064, .067), (.044, .067), (.041, .024), (-.061, .024)], 3, color='#bcc6c4')
    for j in range(12):
        x = (j-5.5)*.243
        p.tubo(IRON, [(x+.117*cos(i*pi/8), 1.185, .637-.102*sin(i*pi/8))
                      for i in range(9)], .016, 4, color=BLACK)
        p.caja('liso', (x, 1.211, .637), (.047, .025, .051), ladeo=45, bisel=.005, color=BRASS, fino=True)


def lantern(p):
    iron_arm(p, 0, .984, .674, .427)
    f = .544
    p.torno(IRON, (0, f, 0), [(.017, 0), (.047, .055), (.026, .093), (.053, .128), (.128, .159),
            (.128, .192), (.112, .198)], 8, color=BLACK)
    p.caja('luz', (0, f, .396), (.173, .173, .407), afina=(1.48, 1.48), bisel=0, color='#ffd38e')
    for s in SIDES:
        for t in SIDES:
            p.tubo(IRON, [(s*.087, f+t*.087, .176), (s*.132, f+t*.132, .613)], .023, 5, color=BLACK)
            p.tubo(IRON, [(s*.101, f+t*.101, .197), (s*.123, f+t*.123, .391),
                          (s*.136, f+t*.136, .414), (s*.133, f+t*.133, .58)], .009, 4,
                   color='#b99972', fino=True)
    p.caja(IRON, (0, f, .609), (.345, .345, .049), bisel=.011, color='#c2c8bd')
    p.caja(IRON, (0, f, .691), (.346, .346, .139), afina=(.324, .324), bisel=.009, color=BLACK)
    for s in SIDES:
        for t in SIDES:
            p.tubo(IRON, [(s*.17, f+t*.17, .62), (s*.055, f+t*.055, .762)], .015, 5,
                   color='#e1bd87', fino=True)
    p.torno(IRON, (0, f, .758), [(.075, 0), (.075, .022), (.037, .042), (.049, .082),
            (.024, .126), (.024, .234)], 10, color=BLACK)
    p.torno('liso', (0, f, .595), [(.193, 0), (.193, .022)], 4, giro=45, color=BRASS, fino=True)


def clock(p):
    iron_arm(p, 0, 1.078, 1.099, .449)
    p.torno(IRON, (0, .669, .897), [(.089, 0), (.09, .035), (.049, .056), (.041, .197)],
            12, color=BLACK)
    p.torno(IRON, (0, .669, 0), [(.019, 0), (.048, .044), (.034, .079), (.055, .097)],
            10, color=BLACK)
    p.torno(IRON, (0, .669, .496), [(.422, -.079), (.436, -.066), (.411, -.033),
            (.411, .035), (.436, .067), (.422, .079)], 40, ladeo=90, color=BLACK)
    for s in SIDES:
        # Las dos caras marcan las diez y diez. Cada escala se lee desde su acera.
        p.mover(s*.074, .669, .496, giro=90*s)
        p.torno(IRON, (0, 0, 0), [(.421, 0), (.421, .029), (.395, .047), (.366, .047),
                (.356, .031)], 40, cabeceo=90, color='#c6ad89')
        p.torno('liso', (0, .028, 0), [(.364, 0), (.364, .01)], 36, cabeceo=90, color='#f3e3bd')
        for j in range(12):
            a = j*pi/6
            p.caja('liso', (.299*sin(a), .045, .299*cos(a)), (.028 if j%3 else .045, .014, .071),
                   ladeo=j*30, bisel=0, color='#302822')
            if j%3 == 0:
                p.caja('liso', (.224*sin(a), .044, .224*cos(a)), (.035, .016, .035),
                       ladeo=45, bisel=0, color=BRASS, fino=True)
        for a, length, f, w in ((-55, .204, .052, .024), (60, .264, .067, .016)):
            p.placa('liso', (0, f, 0), [(-w, -.043), (w, -.043), (w*.55, length*.64),
                    (w*1.31, length*.78), (0, length), (-w*1.31, length*.78), (-w*.55, length*.64)],
                    .012, ladeo=a, bisel=0, color='#251d1a')
        p.torno('liso', (0, .079, 0), [(.031, 0), (.031, .013), (.018, .022)], 10,
                cabeceo=90, color=BRASS)
        p.mover()


SHOPS = [
    ('rep_vitrina', shop, {'datos': {'vano': [2.4, 2.8]}}),
    ('rep_persiana', shutter, {'datos': {'vano': [2.4, 2.8]}}),
    ('rep_portada', portal, {'datos': {'vano': [2.2, 3.2]}}),
    ('rep_almohadillado', masonry, {}),
    ('rep_marquesina', canopy, {}),
    ('rep_farol', lantern, {'alcance': .28}),
    ('rep_reloj', clock, {}),
]
