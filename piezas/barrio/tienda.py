"""Comercio del primer piso. La ventanilla es un hueco, el fondo ocupa 1,53 m."""
from math import cos, pi, sin
from obra import V, H, S, W, P, I, C, L, M, piece, box, rail, strip, disc, frame, sweep

RED, BLUE, OCHRE, SEA = '#b8342c', '#396496', '#eca640', '#478e7a'
SNACK = [RED, OCHRE, '#f6d787', SEA, '#be5635', BLUE, '#efb97b']
RUST = '#b87755'


def bag(p, x, f, z, c, sign):
    """Bolsa de papas inflada, con costuras termoselladas arriba y abajo."""
    rows = []
    for h, w, d, dx in [(0, .08, .006, 0), (.02, .085, .006, 0), (.06, .072, .041, .007),
                        (.151, .067, .05, .014), (.232, .077, .013, 0), (.255, .076, .006, 0)]:
        rows.append([(x+a*w+dx*sign, f+b*d, z+h)
                     for a, b in ((-1, 0), (-.61, 1), (.55, 1), (1, 0), (.57, -1), (-.56, -1))])
    sweep(p, rows, c, (0, 2), L, 48)
    box(p, L, x, f+.052, z+.139, .084, .006, .051, '#ffdf8e', 0, ladeo=sign*9)


def shop(p):
    # La boca y los dos retornos encajan en el vano hasta el borde de la calle.
    for s in S:
        box(p, 'enchape', 1.179*s, -.768, 1.25, .047, 1.529, 2.5, '#c8dfd2')
        box(p, P, s*1.173, .009, 1.25, .081, .105, 2.5)
    box(p, 'panete', 0, -1.49, 1.25, 2.36, .078, 2.5, '#b9a073')
    box(p, 'enchape', 0, -.76, 2.465, 2.364, 1.48, .07, '#ead8b6')
    box(p, I, 0, -.011, 2.423, 2.34, .193, .156)
    # La nevera tiene parrilla, tirador, cámara interior y remate esmaltado.
    box(p, L, -.785, -1.096, 1.019, .683, .67, 2.038, '#efe3c8', .023)
    box(p, L, -.785, -.746, 1.88, .681, .141, .312, RED, .026)
    box(p, L, -.785, -.743, .978, .592, .08, 1.463, '#35404b')
    frame(p, L, -.785, -.702, .248, .664, 1.497, .054, .068, '#bac7bf')
    for i in range(4):
        z = .455+.311*i
        box(p, I, -.785, -.668, z, .534, .112, .026, '#e9f2e8', 0)
        for j in range(2 if p.sencilla else 5):
            x = -.971+j*(.27 if p.sencilla else .093)
            c = SNACK[(i+j)%7]
            if p.sencilla:
                box(p, L, x+.034, -.66, z+.115, .182, .072, .18, c)
            else:
                p.torno(L, (x, -.661, z+.013), [(.035, 0), (.037, .116), (.029, .136),
                        (.019, .154), (.019, .187)], 8, color=c)
                box(p, L, x, -.624, z+.091, .058, .007, .056, '#dfceb2', 0)
    if not p.sencilla:
        for i in range(4):
            box(p, I, -.785, -.751, .076+i*.041, .477, .036, .014, '#64757d', .002)
        rail(p, I, (-.497, -.598, 1.021), (-.497, -.598, 1.427), .028, '#d1dadc')
    for x in (-.361, .378, 1.1):
        box(p, M, x, -1.246, 1.24, .036, .386, 2.305)
    for j in range(5):
        z = .474+.373*j
        box(p, M, .37, -1.234, z, 1.514, .42, .05)
        for i in range(4 if p.sencilla else 9):
            w = .32 if p.sencilla else .15
            x = -.247+i*(w+.011)
            h = .182+.103*(.5+.5*sin(23*i+4*j))
            box(p, L, x, -1.134, z+h/2+.027, w, .169, h, SNACK[(i*2+4*j)%7], 0)
            if not p.sencilla:
                box(p, L, x, -1.046, z+.15, w*.81, .013, .057, '#f3d698', 0)
    if not p.sencilla:
        # Teteros de aceite con tapa, paquetes apilados y pequeñas latas con reborde.
        for j in range(3):
            z = .502+j*.373
            for i in range(7):
                x = -.201+i*.195
                if j == 1 and i in (0, 1, 4, 6):
                    p.torno(L, (x, -.921, z), [(.065, 0), (.066, .173), (.032, .211), (.026, .236)],
                            12, color='#d78c28')
                    p.torno(L, (x, -.921, z+.232), [(.032, 0), (.032, .033)], 10, color=RED)
                    box(p, L, x, -.858, z+.119, .083, .012, .078, '#ffeb9c', 0)
                elif (i+j)%2:
                    for h in range(3):
                        box(p, L, x, -.921, z+.043+.084*h, .158, .157, .077,
                            SNACK[(i+j+h)%7], .012, giro=6*sin(i*h+j))
                else:
                    p.torno(L, (x, -.924, z), [(.069, 0), (.072, .021), (.07, .151),
                            (.072, .16), (.071, .178)], 10, color=SNACK[(i+j+1)%7])
                    p.torno(I, (x, -.924, z+.164), [(.073, 0), (.073, .017)], 10, color='#d6d3b9')
        for z in (.474, .847, 1.22):
            box(p, M, .363, -.934, z, 1.523, .246, .049)
    box(p, 'enchape', 0, -.281, .423, 2.334, .487, .846, '#bddfdc')
    box(p, 'tablon', 0, -.065, .067, 2.334, .138, .132)
    box(p, M, 0, -.246, .895, 2.352, .664, .103, '#f4c095', .017)
    box(p, I, 0, .075, .876, 2.35, .038, .027, '#b9a77c')
    # Ventanilla de 57 cm con bandeja de paso y barrotes interrumpidos.
    for i in range(-7, 8):
        bottom = 1.577 if abs(i)<2 else .938
        box(p, P, .146*i, -.027, (bottom+2.375)/2, .021, .025, 2.375-bottom, b=.003)
    for z in (1.567, 2.146):
        box(p, P, 0, -.021, z, 2.316, .048, .038)
    box(p, I, 0, .077, .965, .616, .31, .046, '#d3cebb')
    if not p.sencilla:
        for s in S:
            for x in (.449, .742, 1.034):
                strip(p, P, s*x, 1.568, s*(x-.143), 1.827, .002, .019, .019)
                strip(p, P, s*x, 1.568, s*(x+.143), 1.827, .002, .019, .019)
        for j in range(3):
            for i in range(3):
                x = .522+j*.219
                h = 2.016-i*.229+.024*cos(3*j+i)
                bag(p, x, -.184-.016*i, h, SNACK[(i*3+j)%7], (-1)**i)
                if i==0:
                    rail(p, I, (x, -.183, h+.241), (x, -.162, 2.418), .008)
        for i in range(3):
            x = -.907+i*.211
            p.torno(L, (x, -.209, .95), [(.087, 0), (.092, .191), (.062, .225)], 14, color=SNACK[1+i])
            p.torno(L, (x, -.209, 1.17), [(.076, 0), (.076, .032)], 14, color=RED)
            disc(p, L, x, -.122, 1.049, .048, .009, '#eed8ae', 10)
    rail(p, I, (0, -.579, 2.19), (0, -.579, 2.451), .014)
    p.torno(L, (0, -.579, 2.131), [(.037, 0), (.044, .049), (.023, .087)], 12, color='#52392a')
    p.torno('luz', (0, -.579, 2.008), [(.017, 0), (.048, .015), (.067, .052), (.063, .086),
            (.035, .129)], 16, color='#ffca7c')


def shutter(p):
    box(p, I, 0, -.126, 1.25, 2.37, .068, 2.5, '#c8c1bb')
    for s in S:
        box(p, P, s*1.153, -.039, 1.25, .094, .148, 2.50)
    for i in range(23):
        h = .128+i*.102
        if p.sencilla:
            box(p, P, 0, -.083, h, 2.24, .04, .073)
        else:
            # Una abolladura compartida por tres fajas.
            rows = []
            for x in (-1.112, -.91, -.62, -.55, -.39, .12, 1.112):
                k = .057*max(0, 1-abs(i-5)/2.4)*max(0, 1-abs(x+.558)/.174)
                rows.append([(x, f-k, h+z) for f, z in [(-.122, 0), (-.069, 0), (-.054, .013),
                            (-.058, .034), (-.076, .041), (-.083, .097), (-.122, .1)]])
            sweep(p, rows, '#e5dacf', (1, 2), P)
    box(p, I, 0, -.05, .063, 2.28, .12, .125, RUST)
    for x in (-.876, .876):
        box(p, I, x, .032, .177, .079, .112, .293, RUST)
        box(p, L, x, .144, .135, .131, .076, .111, '#b88a43', .013)
        p.tubo(I, [(x+.046*cos(i*pi/18), .128, .187+.063*sin(i*pi/18)) for i in range(19)],
               .013, 8, color='#c6ceba')
        disc(p, L, x, .181, .123, .012, .008, '#423836')


def base(p):
    box(p, C, 0, .006, .448, 1.5, .016, .881, '#a7937e', 0)
    box(p, 'tablon', 0, .034, .05, 1.5, .07, .10, '#ceb09a', .006)
    # Alinea la junta con los cortes del soporte. La baldosa de un extremo queda partida.
    for j in range(4):
        for i in range(8):
            x, w = -.75+i*.2, .2 if i<7 else .1
            if (i, j) in [(2, 0), (3, 0), (3, 1)]:
                if i!=3 or not j:
                    continue
                p.placa('enchape', (x, .01, .302), [(0, .124), (.197, .014), (.197, .196), (0, .196)],
                        .032, bisel=.003)
            else:
                box(p, 'enchape', x+w/2, .026, .2+j*.2, w-.003, .036, .197, W, .003)
                me = p.partes[-1][0]
                for loop in me.loops:
                    v = me.vertices[loop.vertex_index].co
                    me.uv_layers[0].data[loop.index].uv = (v.x+.75, v.z-.1)


def steps(p):
    p.moldura(C, (0, 0, 0), [(-.07, 0), (.669, 0), (.669, .129), (.65, .152), (.32, .152),
              (.32, .287), (.301, .307), (-.07, .307)], 1.2, bisel=.009)
    p.moldura(C, (.347, 0, .001), [(0, 0), (1.127, 0), (1.127, .03), (.35, .314), (0, .314)],
              .384, color='#ccbaa5', bisel=.011)


def meters(p):
    for i, (x, h) in enumerate([(-.226, .926), (.217, .74), (-.226, .398)]):
        w = .387
        box(p, I, x, .067, h, w, .153, .44, '#b19876' if i==1 else '#b6beb8', .016)
        frame(p, H, x, .158, h-.196, .349, .389, .026, .046)
        box(p, L, x, .157, h+.036, .283, .018, .182, '#27393e')
        disc(p, L, x, .167, h+.04, .075, .019, '#dddec9')
        strip(p, I, x, h+.04, x+.048, h+.08, .19, .013, .012)
        for a in range(3):
            box(p, I, x, .17, h-.134+.024*a, .187, .022, .013, '#473934', .003)
        for s in S:
            disc(p, I, x+s*.141, .176, h+.146, .012, .008, RUST, 8)
    for i in (-1, 1):
        p.tubo(I, [(.217+i*.068, .084, .554), (.217+i*.068, .085, .365),
               (.217+i*.068, .126, .279), (.13+i*.066, .123, .206), (.13+i*.066, .122, 0)],
               .024, 10, color=RUST)
    for z in (.224, .331):
        box(p, I, .061, .106, z, .086, .082, .039, '#dfb540')
    rail(p, I, (-.226, .069, .264), (-.226, .069, 0), .044)


def awning(p):
    for s in S:
        rail(p, I, (s*1.144, .017, .013), (s*1.144, 1.261, -.359), .04)
        rail(p, I, (s*1.144, .003, -.569), (s*1.144, 1.241, -.356), .031)
        box(p, I, 1.144*s, .006, -.275, .072, .058, .632)
    for i in range(10):
        x = (i-4.5)*.24
        c = '#f1c36b' if i%2 else '#b63924'
        p.moldura('tela', (x, 0, 0), [(-.021, .044), (.63, -.168), (1.222, -.317),
                  (1.301, -.336), (1.298, -.363), (.627, -.195), (-.021, .018)], .24, color=c)
        p.placa('tela', (x, 1.27, -.336), [(-.12, 0), (.12, 0)] +
                [(.119*cos(pi*j/12), -.088-.068*sin(pi*j/12)) for j in range(13)], .019, color=c, bisel=.002)


CALLE = [piece('bar_tienda', shop, (2.4, 2.5), pared=False, piso=True),
         piece('bar_persiana', shutter, (2.4, 2.5)), piece('bar_zocalo', base),
         piece('bar_umbral', steps, piso=True), piece('bar_contadores', meters), piece('bar_toldo', awning)]
