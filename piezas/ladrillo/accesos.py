"""Sobre el andén y en el límite del conjunto."""
from obra import H, W, L, I, P, M, C, V, S, piece, box, rail, disc, frame, strip
from frentes import SAND, BLACK, brick, leaves

OX = '#b44321'


def desk(p, x, f):
    box(p, M, x, f, .495, 1.458, .469, .99, '#b88057')
    box(p, C, x, f+.047, 1.036, 1.568, .615, .092, SAND)
    box(p, L, x, f+.236, .088, 1.451, .027, .155, '#513d35')
    if not p.sencilla:
        for j in range(10):
            box(p, M, x+.143*(j-4.5), f+.242, .579, .127, .029, .802, '#cb997e')
        box(p, L, x+.24, f, 1.102, .343, .228, .044, '#723732')
        box(p, L, x+.24, f, 1.127, .317, .227, .023, '#e7d39d')
    # Silla alta al lado del libro de entradas.
    x, f = x-.41, f-.573
    for s in S:
        for k in S:
            rail(p, I, (x+s*.22, f+.218*k, .022), (x+s*.187, f+.18*k, .65), .043)
        rail(p, I, (x+s*.195, f-.173, .61), (x+s*.195, f-.274, 1.272), .036)
    box(p, 'tela', x, f, .675, .513, .462, .102, '#315155', .035)
    box(p, 'tela', x, f-.247, 1.169, .512, .081, .398, '#476065', .03, cabeceo=-8)


def call(p, x, f):
    box(p, I, x, f, 1.431, .255, .128, .471)
    box(p, L, x, f+.067, 1.444, .232, .012, .433, '#9b9983', .002)
    if not p.sencilla:
        for i in range(6):
            box(p, L, x, f+.076, 1.532+i*.018, .166, .008, .008, BLACK, 0)
        for i in range(4):
            for s in S:
                disc(p, I, x+s*.054, f+.077, 1.276+i*.061, .018, .014, '#968477', 14)
        box(p, 'luz', x+.081, f+.081, 1.629, .012, .011, .008, '#65cc72', 0)


def lamp(p, x, f, z):
    rail(p, I, (x, f, z), (x, f, z-.34), .02)
    p.torno(P, (x,f,z-.521), [(.202,0), (.19,.039), (.087,.15), (.053,.17), (.053,.208)], 24)
    p.torno('luz', (x,f,z-.602), [(.044,0), (.104,.029), (.134,.081)], 20, color='#ffde9e')


def entrance(p):
    frame(p, L, 0, -.049, 0, 3.6, 2.6, .097, .199, BLACK)
    box(p, L, .419, -.073, 1.295, .357, .165, 2.423, '#393936')
    box(p, L, 0, -.073, 2.121, 3.466, .16, .07, BLACK)
    p.lamina(V, (1.149, -.134, 1.08), 1.154, 2.036)
    p.lamina(V, (0, -.137, 2.347), 3.46, .401)
    p.lamina(V, (-.735, -1.512, 1.104), 2.114, 2.162)
    for s in S:
        box(p, 'panete', -.73+s*.971, -.816, 1.048, .044, 1.418, 2.096, '#d6bb95')
        box(p, C, -.731, -.821, 1.087+s*1.024, 2.007, 1.423, .101)
    box(p, L, -1.346, -.121, 1.076, .048, .111, 2.026, BLACK)
    desk(p, -.633, -.368)
    call(p, .422, .045)
    lamp(p, -.537, -.536, 2.064)
    rail(p, I, (.74, .014, .88), (.74, .014, 1.376), .047, '#ae9365', 16)
    for z in (.94, 1.328):
        rail(p, I, (.74, -.134, z), (.74, .014, z), .034)
    box(p, C, 0, .447, 2.522, 3.6, 1.03, .156, SAND)


def bars(p, x, w, h, bottom=.029):
    frame(p, P, x, 0, bottom, w, h-bottom, .067, .091)
    gap = w/round(w/(.226 if p.sencilla else .127))
    for i in range(1, round(w/gap)):
        box(p, P, x-w/2+i*gap, 0, (h+bottom)/2, .025, .044, h-bottom-.129, W, .003)
    for z in (.338, h-.273):
        box(p, P, x, .033, z, w-.127, .036, .039)


def garage(p):
    for s in S:
        bars(p, 1.25*s, 2.492, 2.3)
        strip(p, P, 1.25*s, .34, 2.417*s, 2.023, -.042, .046, .05)
        box(p, H, 1.25*s, -.062, .232, 2.395, .036, .318, '#47484a')
        for z in (.422, 1.88):
            rail(p, I, (2.439*s,.05,z), (2.439*s,.05,z+.161), .063, sides=12)
    box(p, C, 0, .724, -.134, 5, 1.657, .167, '#ae9c85', .019, cabeceo=5)
    for s in S:
        box(p, L, 1.561*s, .68, -.045, .16, 1.461, .02, '#ddb043', cabeceo=5)
    if not p.sencilla:
        for i in range(13):
            box(p, C, 0, .097+i*.107, .004-i*.00936, 4.81, .027, .017, '#827770', .005)
    p.tubo(I, [(2.43,0,2.205),(2.43,.524,2.209),(2.285,.562,2.27)], .031, 12)
    p.mover(2.274,.543,2.25,giro=-24,cabeceo=13)
    disc(p, L, 0, 0, 0, .315, .095, OX, 42)
    p.torno(L, (0,.091,0), [(.261,0),(.249,.021),(.199,.067),(.108,.096),(.036,.104)],
            40, cabeceo=90, color='#94b2ba', suave=60)
    p.mover()


def low(p):
    brick(p, 0, 0, .37, 3, .271, .74)
    box(p, C, 0, 0, .77, 3, .331, .06, SAND)
    brick(p, 0, -.621, .238, 3, .127, .476)
    box(p, 'tierra', 0, -.344, .228, 3, .45, .449)
    for j in range(6):
        leaves(p, -.93+j*.34, -.36, .818-.061*j, j, 59)


def gate(p):
    bars(p, -1.287, 1.007, 2.2)
    bars(p, .522, 2.543, 2.2)
    for x, w in [(-1.287,1),(.522,2.52)]:
        box(p, H, x, -.073, .217, w-.11, .047, .262, '#464346')
    strip(p, P, -.66, 1.909, 1.694, .37, -.068, .059, .047)
    box(p, P, -.918, .038, 1.088, .248, .089, .293)
    rail(p, I, (-.934,.122,.962), (-.934,.122,1.209), .037, sides=12)
    for x in (-1.756, 1.749):
        for z in (.368,1.747):
            rail(p, I, (x,.06,z), (x,.06,z+.153), .071, sides=12)


def booth(p):
    box(p, C, 0, -1.2, .066, 2.4, 2.4, .132, SAND)
    box(p, C, 0, -1.2, 2.572, 2.716, 2.733, .179, SAND)
    for k in range(4):
        p.mover(0, -1.2, giro=90*k)
        brick(p, 0, 1.077, .556, 2.16, .246, .848)
        frame(p, L, 0, 1.087, .971, 2.162, 1.543, .059, .134, BLACK)
        box(p, L, 0, 1.096, 2.181, 2.113, .118, .072, BLACK)
        if k:
            p.lamina(V, (0,1.023,1.743), 2.093, 1.488)
        if k != 2:
            box(p, L, -.33, 1.101, 1.758, .057, .126, 1.397, BLACK)
        box(p, C, 0, 1.132, .99, 2.19, .336, .073, SAND)
        brick(p, 1.078, 1.078, 1.31, .245, .245, 2.39)
    p.mover()
    lamp(p, .269, -.766, 2.5)
    desk(p, 0, -.382)
    call(p, -.681, .028)
    box(p, I, 1.413, 0, .508, .323, .377, 1.016)
    box(p, L, 1.413, .063, .786, .339, .398, .445, '#d78c2d')
    box(p, L, 2.909, .341, .898, 3.28, .091, .124, '#fff5da')
    for i in range(7):
        box(p, L, 1.639+i*.437, .341, .898, .221, .097, .129, OX, .003)
    disc(p, I, 1.413, .224, .898, .104, .196, '#5b5c59', 26)


BAJOS = [piece('lad_porteria', entrance, (3.6,2.6)), piece('lad_garaje', garage, (5,2.3)),
         piece('lad_muro_bajo', low), piece('lad_reja', lambda p: bars(p,0,3,2.2)),
         piece('lad_reja_portal', gate), piece('lad_caseta', booth, pared=False, piso=True)]
