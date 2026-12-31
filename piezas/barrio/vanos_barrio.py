"""Cerrajería de lámina doblada y rejas soldadas. La reja comparte el apoyo del vano."""
from math import cos, hypot, pi, sin
from obra import P, I, L, V, W, S, piece, box, frame, rail, strip, disc

OX, DARK, INOX = '#945236', '#343036', '#9d9890'
SHORT, LONG, DOOR = (1.5, 1.2), (2.4, 1.2), (.95, 2.35)


def window(p):
    # Un único plano de vidrio mantiene la continuidad de las dos hojas en el motor.
    p.lamina(V, (0, -.137, .60), 1.45, 1.152)
    frame(p, P, 0, -.079, 0, 1.50, 1.20, .058, .164)
    box(p, P, 0, -.076, .887, 1.395, .121, .056)
    box(p, P, 0, -.08, .457, .061, .111, .802)
    for s in S:
        frame(p, P, s*.361, -.115, .058, .659, .80, .032, .073)
    # El borde inferior del basculante se adelanta, con brazos a cada lado.
    box(p, P, 0, -.047, .943, 1.372, .069, .041)
    box(p, P, 0, -.115, 1.118, 1.372, .039, .036)
    for s in S:
        box(p, P, s*.669, -.081, 1.03, .037, .049, .159, cabeceo=21)
    if p.sencilla:
        return
    frame(p, P, 0, .005, -.017, 1.538, 1.231, .031, .022, '#d8dee2')
    for s in S:
        box(p, P, .36*s, -.091, .456, .65, .045, .028)
        for z in (.174, .741):
            p.torno(I, (s*.675, -.042, z), [(.013, -.04), (.016, -.038), (.014, .039),
                    (.017, .046), (.011, .05)], 10, color=INOX)
        rail(p, I, (s*.618, -.125, .951), (s*.618, -.052, .971), .013, INOX)
    p.moldura(P, (0, 0, .009), [(-.117, 0), (.021, -.017), (.027, -.021),
              (.027, -.032), (.019, -.032), (.016, -.024), (-.117, -.009)], 1.514)
    box(p, I, .014, -.017, .477, .038, .021, .086, INOX)
    p.tubo(L, [(.016, -.009, .486), (.016, .015, .486), (-.068, .016, .484)], .009, 9, color=INOX)
    for s in S:
        disc(p, I, .014, -.005, .475+s*.028, .005, .004, DARK, 8)


def edge(p, w=1.5, h=1.2, f=.087):
    frame(p, P, 0, f, 0, w, h, .036, .038)
    if not p.sencilla:
        for s in S:
            for z in (.14, h-.14):
                box(p, P, s*(w/2-.02), .034, z, .037, .094, .055)
                box(p, P, s*(w/2-.016), -.005, z, .025, .026, .112, '#baa697')
                weld(p, s*(w/2-.019), z)


def weld(p, x, z, f=.104):
    if p.sencilla:
        return
    # El cordón se ensancha al final y deja ver el óxido de la platina.
    p.tubo(I, [(x-.018, f, z-.007), (x-.004, f+.001, z-.005), (x+.013, f, z+.003)],
           [.005, .008, .005], 6, color='#cc8d65')


def diamonds(p, w=1.5, n=5):
    edge(p, w)
    step = (w-.058)/n
    for i in range(n):
        x = (i-(n-1)/2)*step
        for s in S:
            for t in S:
                strip(p, P, x, .6+s*.574, x+t*step/2, .6, .091, .023, .024, W, .003)
        weld(p, x, .026)
        weld(p, x, 1.174)
        if not p.sencilla:
            for z in (.312, .888):
                box(p, P, x, .1, z, step*.51, .02, .025)
            box(p, P, x-step/2, .108, .6, .055, .016, .055, '#efcfa3', ladeo=45)
    box(p, P, 0, .073, .6, w-.062, .017, .034)


def curls(p):
    edge(p)
    for i in range(5):
        x = (i-2)*.281
        box(p, P, x, .085, .6, .019, .023, 1.143, b=0)
        for s in S:
            # Una ese continua nace en el larguero, con el segundo ojo a media altura.
            line = [(x, .087, .6+s*.028), (x+s*.083, .087, .6+s*.14),
                    (x+s*.128, .087, .6+s*.235)]
            for j in range(21):
                a = j*pi/12
                r = .124-j*.0044
                line.append((x+s*.01+s*r*cos(a), .09, .6+s*(.345+r*sin(a))))
            if p.sencilla:
                # Cinta vista de frente. Conserva los dos ojos de cada ese.
                path = line[::3]+line[-1:]
                points, faces = [], []
                for j, (u, f, z) in enumerate(path):
                    a, _, b = path[max(j-1, 0)]
                    c, _, d = path[min(j+1, len(path)-1)]
                    l = .014/hypot(d-b, c-a)
                    points.extend([(u+t*l*(d-b), f, z-t*l*(c-a)) for t in S])
                    k = 2*j
                    if j:
                        faces.append((k-2, k-1, k+1, k))
                p.malla(P, points, faces)
            else:
                p.tubo(P, line, .012, 5)
            weld(p, x, .6+s*.05)
    for z in (.114, 1.086):
        box(p, P, 0, .072, z, 1.43, .021, .028)
        if not p.sencilla:
            for i in range(-2, 3):
                box(p, P, .281*i, .103, z, .045, .017, .045, '#f1d4ac', ladeo=45)


def sun(p):
    edge(p)
    for i in range(1, 10):
        a = pi*i/10
        r = min(.722/max(abs(cos(a)), .01), 1.144/sin(a))
        rail(p, P, (.157*cos(a), .082, .029+.157*sin(a)), (r*cos(a), .082, .029+r*sin(a)), .024)
        weld(p, r*cos(a), .029+r*sin(a))
    for r in ((.161, .646) if p.sencilla else (.16, .21, .593, .65)):
        n = 17 if p.sencilla else 35
        p.tubo(P, [(r*cos(pi*i/(n-1)), .098, .03+r*sin(pi*i/(n-1))) for i in range(n)], .013, 7)
    if not p.sencilla:
        for i in range(1, 10):
            a = pi*i/10
            disc(p, I, .622*cos(a), .102, .03+.622*sin(a), .03, .022, '#edc28a', 10)
        for x in (-.088, 0, .088):
            box(p, P, x, .084, .091, .024, .021, .127)


def door(p):
    p.lamina(V, (0, -.131, 2.184), .884, .258)
    frame(p, P, 0, -.076, 0, .95, 2.35, .052, .158)
    box(p, P, 0, -.077, 2.045, .856, .123, .06)
    box(p, P, 0, -.125, 1.029, .849, .058, 1.965, '#dae1e5')
    for z in (.513, 1.562):
        frame(p, P, 0, -.084, z-.378, .716, .756, .031, .04)
        for s in S:
            for t in S:
                strip(p, P, 0, z+t*.327, s*.318, z, -.062, .043, .052)
        if not p.sencilla:
            box(p, P, 0, -.079, z, .296, .047, .296, '#fbf3dc', .013, ladeo=45)
            frame(p, P, 0, -.049, z-.099, .19, .198, .022, .023)
            disc(p, I, 0, -.04, z, .046, .023, '#d1ac81', 16)
            for t in S:
                box(p, P, t*.389, -.081, z, .021, .025, .782)
    for i in (-2, -1, 0, 1, 2):
        box(p, P, i*.149, -.078, 2.186, .019, .026, .227, b=.003)
    if p.sencilla:
        return
    box(p, I, 0, -.077, .081, .833, .036, .067, '#ba8f76', .005)
    box(p, I, -.316, -.062, 1.018, .102, .061, .191, INOX)
    disc(p, L, -.316, -.038, 1.018, .034, .037, '#9d865e')
    box(p, L, -.316, 0, 1.014, .006, .004, .026, DARK, .001)
    p.tubo(I, [(-.31, -.052, 1.158), (-.302, .004, 1.158), (-.231, .017, 1.158),
               (-.179, .014, 1.155)], .014, 9, color='#ecc595')
    frame(p, I, .06, -.061, .949, .337, .123, .018, .054, '#deb783')
    box(p, L, .06, -.071, 1.014, .312, .027, .094, DARK)
    box(p, I, .06, -.036, 1.037, .313, .016, .063, INOX, .004, cabeceo=17)
    for z in (.219, 1.074, 1.869):
        p.torno(I, (.423, -.031, z), [(.017, -.072), (.022, -.069), (.019, .021),
                (.022, .057), (.017, .073)], 10, color=INOX)
    for i in range(6):
        box(p, L, -.362+i*.123, -.057, .068, .037, .004, .009, OX, .002, ladeo=i*13)


VANOS = [piece('bar_'+name, fn, SHORT) for name, fn in
         [('ventana', window), ('reja_rombos', diamonds), ('reja_volutas', curls), ('reja_sol', sun)]]
VANOS.append(piece('bar_puerta', door, DOOR))


def sliding(p, count=2):
    w = 1.5 if count == 2 else 2.4
    c = '#d8dfdf'
    frame(p, L, 0, -.064, 0, w, 1.2, .049, .123, c)
    p.lamina(V, (0, -.146, .604), w-.064, 1.14)
    span = (w-.104)/count
    for i in range(count):
        x = (i-(count-1)/2)*span
        offset = .126 if count == 2 and i == 0 else 0
        f = -.103 if i%2 else -.047
        frame(p, L, x+offset, f, .045, span+.022, 1.112, .038, .038, c)
        if count == 3:
            box(p, L, x+offset, f, .294, span, .036, .04, c)
        if p.sencilla:
            continue
        frame(p, L, x+offset, f-.013, .079, span-.047, 1.036, .012, .03, DARK, .002)
        for u in (-1, 1):
            box(p, I, x+offset+u*.273, f+.021, .068, .081, .005, .013, DARK, .002)
    if not p.sencilla:
        for i in range(3):
            box(p, L, 0, -.104+i*.046, .063, w-.1, .009, .043, '#88847c')
        for i in range(1, count):
            box(p, L, -span*count/2+i*span, -.042, .46, .023, .05, .156, DARK)
        p.moldura('concreto', (0, 0, .003), [(-.18, 0), (.062, -.012), (.069, -.018),
                  (.065, -.046), (.047, -.046), (.043, -.037), (-.18, -.04)], w+.065)


def long_grille(p):
    edge(p, 2.4)
    for i in range(-7, 8):
        x = .15*i
        strip(p, P, x, .03, x, 1.171, .087, .021, .026)
        if not p.sencilla:
            for s in S:
                strip(p, P, x, .6+s*.165, x+s*.15, .6, .102, .022, .018)
            weld(p, x, .6)
    for z in (.186, 1.014):
        box(p, P, 0, .073, z, 2.34, .02, .03)


def basket(p):
    edge(p)
    curve = [(.082, .019), (.27, .022), (.36, .055), (.412, .13), (.416, .234),
             (.392, .322), (.302, .405), (.165, .457), (.119, .54), (.092, .692), (.091, 1.179)]
    for i in range(-5, 6):
        if p.sencilla and i%2:
            continue
        p.tubo(P, [(i*.142, f, z) for f, z in curve], .013, 6)
    for f, z in ((.403, .26), (.089, 1.036)):
        box(p, P, 0, f, z, 1.46, .029, .039)
    box(p, P, 0, .23, .045, 1.45, .289, .027)
    for j, c in enumerate(('#b15337', '#467e95', '#b78846')):
        x = (j-1)*.41
        h = (.224, .18, .261)[j]
        if p.sencilla:
            box(p, L, x, .233, .157, .207, .18, .195, c)
            continue
        p.torno(L, (x, .233, .058), [(.092, 0), (.101, .017), (.097, h-.026),
                (.109, h-.021), (.109, h), (.092, h+.003)], 12, color=c)
        p.torno(I, (x, .233, h+.047), [(.108, 0), (.108, .016)], 12, color=INOX)
        p.mata((x, .223, h+.09), (.104, .081, .081), 16, .198,
               ['#678742', '#315e35', '#839247'], '#fc6741', 3, semilla=j)


def grille_door(p):
    if not p.sencilla:
        door(p)
    else:
        p.lamina(V, (0, -.131, 2.184), .884, .258)
        box(p, P, 0, -.139, 1.01, .88, .061, 2.02, '#bed4d6')
        frame(p, P, 0, -.076, 0, .95, 2.35, .052, .158)
    frame(p, P, 0, .085, .043, .943, 2.031, .039, .033)
    for i in range(-2, 3):
        box(p, P, i*.148, .084, 1.049, .018, .022, 1.963, b=0)
    for z in (.188, 1.902):
        box(p, P, 0, .088, z, .867, .026, .022, b=0)
    box(p, I, -.353, .091, 1.09, .12, .044, .19, INOX)
    if not p.sencilla:
        disc(p, L, -.354, .112, 1.111, .025, .018, DARK, 10)
        for z in (.27, 1.796):
            rail(p, I, (.433, -.014, z), (.433, .093, z), .032, OX)
            weld(p, .431, z)


def garage(p):
    frame(p, P, 0, -.108, 0, 2.7, 2.35, .047, .224)
    p.lamina(V, (0, -.17, 2.165), 2.64, .279)
    for i in range(4):
        x = (i-1.5)*.649
        box(p, P, x, -.094, 1.031, .639, .073, 1.976, '#d2d7db')
        if p.sencilla:
            for side in S:
                box(p, P, x+.303*side, -.047, 1.171, .037, .069, 2.266)
        else:
            frame(p, P, x, -.047, .041, .642, 2.266, .037, .069)
        box(p, P, x, -.047, 2, .589, .066, .05)
        if p.sencilla:
            continue
        for s in S:
            strip(p, P, x, 2.039, x+s*.271, 2.278, -.073, .028, .032)
            strip(p, P, x+s*.256, 1.833, x, 1.044, -.044, .036, .045)
            strip(p, P, x+s*.256, .229, x, 1.044, -.044, .036, .045)
            box(p, P, x+s*.259, -.041, 1.014, .023, .047, 1.769)
        for z in (.171, .989, 1.879):
            p.torno(I, (x-.32, -.005, z), [(.019, -.073), (.023, -.066), (.023, .045),
                    (.026, .056)], 8, color=INOX)
        box(p, I, x, -.012, .11, .59, .018, .049, '#b08260', .003)
    frame(p, P, .973, -.013, .036, .627, 1.98, .03, .042)
    box(p, I, .729, .012, 1.051, .064, .042, .173, '#ddbc8b')
    if not p.sencilla:
        rail(p, L, (.731, .051, 1.099), (.87, .055, 1.099), .028, INOX)
        disc(p, L, .731, .032, 1.012, .022, .017, DARK)


VANOS += [piece('bar_'+name, fn, size) for name, fn, size in [
    ('ventana_corrediza', sliding, SHORT), ('ventana_larga', lambda p: sliding(p, 3), LONG),
    ('reja_volada', basket, SHORT), ('reja_larga', long_grille, LONG),
    ('puerta_reja', grille_door, DOOR), ('garaje', garage, (2.7, 2.35))]]
