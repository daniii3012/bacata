"""Piezas de la placa, el frente alto y la terraza que espera otro piso."""
from math import pi, sin, cos
from obra import C, H, I, L, M, P, S, W, box, rail, strip, piece, sweep

RUST, TUBE = '#bd7650', '#cec2b4'


def slab(p):
    section = [(-.16, 0), (.498, 0), (.514, .022), (.544, .022), (.55, .003),
               (.626, .003), (.642, .018), (.642, .14), (.624, .152), (-.16, .152)]
    sweep(p, [[(x, f, z) for f, z in section] for x in (-.75, .75)], '#e6ded1', (3, 6, 7), C)


def balcony(p):
    box(p, C, 0, .342, -.082, 2.4, .909, .164)
    box(p, P, 0, .747, .392, 2.35, .07, .715)
    for s in S:
        box(p, P, s*1.157, .37, .391, .067, .75, .703)
        box(p, P, 1.156*s, .37, .769, .079, .75, .062)
    box(p, P, 0, .747, .769, 2.386, .096, .062)
    for i in range(-3, 4):
        x = .319*i
        for s in S:
            strip(p, P, x-.158, .524, x, .524+s*.159, .798, .035, .048, '#e3cca4', 0)
            strip(p, P, x+.158, .524, x, .524+s*.159, .798, .035, .048, '#e3cca4', 0)
        box(p, P, x, .796, .2, .265, .027, .203, '#fce5bc', .01)


def parapet(p):
    box(p, 'bloque', 0, -.085, .415, 1.5, .17, .83, W, 0)
    box(p, C, 0, -.073, .865, 1.5, .241, .07, '#d2c5a8', 0)
    if not p.sencilla:
        p.placa('panete', (-.75, -.005, 0), [(0, 0), (1.5, 0), (1.5, .106), (1.3, .093),
                (1.17, .167), (.96, .112), (.587, .118), (.512, .224), (.421, .196), (0, .171)],
                .021, color='#dfd9c6', bisel=.002)


def lattice(p):
    for j in range(4):
        box(p, C, 0, -.079, .032+j*.278, 1.5, .199, .064, W, 0)
    for i in range(5):
        x = (i-2)*.30
        box(p, C, x-.135, -.081, .45, .03, .165, .876, W, 0)
        for j in range(3):
            for s in S:
                strip(p, C, x+.012-.131*s, .068+j*.278, x+.012+.131*s, .275+j*.278,
                      -.087+.022*s, .041, .107, W, 0)


def rods(p):
    box(p, C, 0, 0, .167, .287, .289, .334, '#bcaa9e', .018)
    for s in S:
        for t in S:
            top = 1.076+.069*t+.104*s
            p.tubo(I, [(s*.099, t*.091, .299), (s*.099, t*.091, .782),
                   (s*.11, t*.099, top), (s*.14, t*.082, top+.09)], .011, 7, color=RUST)
    for z in (.442, .711):
        p.tubo(I, [(x*.12, y*.106, z) for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1))],
               .006, 6, cerrado=True, color=RUST)
    p.torno(L, (.112, .089, 1.127), [(.017, 0), (.019, .061), (.043, .094), (.049, .184),
            (.047, .229), (.038, .243)], 14, color='#4d885f')
    p.torno(L, (.112, .089, 1.251), [(.05, 0), (.05, .059)], 14, color='#dfb86e')


def tank(p):
    for s in S:
        box(p, 'bloque', s*.293, 0, .138, .204, .729, .276)
    box(p, C, 0, 0, .302, .893, .88, .07)
    rim = [(.371, .335), (.416, .37), (.424, .414)]
    if not p.sencilla:
        for z in (.467, .674, .881):
            rim += [(.423, z), (.45, z+.018), (.45, z+.053), (.424, z+.071)]
    rim += [(.421, 1.054), (.404, 1.115), (.269, 1.17), (.241, 1.228)]
    if p.sencilla:
        rim = [(.399, .335), (.428, .405), (.428, 1.079), (.276, 1.17), (.243, 1.226)]
    p.torno(L, (0, 0, 0), rim, 32, color='#223548')
    p.torno(L, (0, 0, 1.201), [(.257, 0), (.257, .055), (.236, .07)], 28, color='#2d3e4a')
    p.tubo(L, [(.381, 0, .413), (.602, 0, .413), (.637, 0, .385), (.637, 0, 0)], .022, 9, color=TUBE)


def laundry(p):
    def line(x):
        return 1.903+.117*x*x/2.25
    for s in S:
        rail(p, I, (s*1.485, 0, 0), (s*1.485, 0, 2.057), .032, RUST)
    p.tubo(L, [(.1485*i, 0, line(.1485*i)) for i in range(-10, 11)], .007, 5, color='#998671')
    for i, (x, w, h, c) in enumerate([(-1.12, .48, .734, '#e1d4a7'), (-.489, .396, .929, '#354d72'),
             (.135, .562, .639, '#b74038'), (.729, .321, .427, '#dac05a'), (1.163, .28, .653, '#78a6a1')]):
        # Pliegues con pinzas arriba y un dobladillo que se aleja de la vertical con la brisa.
        n = 6 if p.sencilla else 12
        rows = []
        for t in (0, .21, .69, 1):
            row = []
            for j in range(n+1):
                u = j/n-.5
                a = x+w*u+.082*t*t
                y = .028*sin(16*u+i)*(.2+t)+.119*t*t+.038*t*sin(7*u)
                z = line(x+w*u)-h*t+.038*t*sin(5*u+i)
                if i in (1, 4) and j==n//2 and t==1:
                    z += .36*h
                row.append((a, y, z))
            rows.append(row)
        verts = [v for r in rows for v in r]
        faces = [(u, u+1, u+n+2, u+n+1) for u in range(len(verts)-n-2) if u%(n+1)!=n]
        p.malla('tela', verts, faces, color=c, suave=61)
        for s in S:
            box(p, 'madera', x+w*s*.386, 0, line(x+w*s*.386), .018, .024, .071, '#edbc71', 0, ladeo=10*s)


def wash(p):
    box(p, C, 0, -.275, .424, 1.395, .553, .806)
    for s in S:
        box(p, C, .666*s, -.276, .888, .068, .554, .166)
        box(p, C, 0, -.276+s*.246, .887, 1.32, .067, .163)
    box(p, 'agua', -.315, -.277, .85, .621, .425, .023, '#56968e')
    box(p, C, .319, -.281, .893, .638, .43, .087, cabeceo=8)
    for i in range(10):
        box(p, C, .316, -.087-i*.041, .909+i*.0057, .578, .017, .016, b=.005)
    p.tubo(I, [(-.246, -.511, .963), (-.246, -.511, 1.214), (-.246, -.361, 1.21),
               (-.246, -.334, 1.158)], .018, 8)
    box(p, L, -.246, -.478, 1.254, .124, .034, .026, '#426291')


def roof(p):
    for x in (-1.409, 1.409):
        for f in (-1.086, 1.086):
            h = 2.289-.095*f
            box(p, I, x, f, h/2, .061, .063, h, '#cb9271')
        box(p, I, x, 0, 2.261, .066, 2.389, .082, cabeceo=5.43)
    n = 12 if p.sencilla else 48
    verts = []
    for f in (-1.2, 1.2):
        for i in range(n+1):
            verts.append((-1.5+i*3/n, f, 2.321-.095*f+.02*(-1)**i))
    p.malla(H, verts, [(i, i+1, n+i+2, n+i+1) for i in range(n)], color='#c3bdb0')
    for f in (-1.09, 0, 1.09):
        box(p, M, 0, f, 2.295-.095*f, 2.94, .073, .063, '#bd926f', .006)


def antenna(p):
    rail(p, I, (0, 0, 0), (.049, 0, 2.31), .032)
    rail(p, I, (-.758, 0, 2.293), (.79, 0, 2.351), .023)
    for i in range(9):
        x, r = i*.18-.71, .478-i*.036
        rail(p, L, (x, -r, 2.321+x*.037), (x, r, 2.321+x*.037), .013, '#a19a8b')
    p.tubo(L, [(0, 0, 2.3), (-.11, 0, 2.03), (-.019, 0, .137), (-.19, .061, 0)],
           .008, 5, color='#302d31')


def service(p):
    p.tubo(I, [(0, 0, 0), (0, 0, 1.62), (.021, .016, 1.69), (.058, .044, 1.72),
               (.121, .052, 1.724), (.171, .065, 1.661)], .033, 9)
    for i in range(3):
        z = 1.16+i*.141
        rail(p, I, (0, 0, z), (-.169, 0, z), .022)
        p.torno(L, (-.139, 0, z-.059), [(.045, 0), (.045, .031), (.031, .047),
                (.031, .07), (.046, .087), (.046, .106)], 10, color='#caad89')
    p.tubo(L, [(.164, .066, 1.676), (.151, .146, 1.317), (.035, .111, 1.199),
               (-.141, .015, 1.321)], .011, 6, color='#2c2a30')


def drain(p):
    p.torno(L, (0, .071, 0), [(.05, 0), (.05, 2.8)], 16, color=TUBE)
    for z in (.372, 2.183):
        p.torno(I, (0, .071, z), [(.054, 0), (.061, .012), (.061, .044), (.054, .051)], 14, color=RUST)
        box(p, I, 0, .015, z+.022, .159, .036, .036, RUST)


def spiral(p):
    n = 16
    def pt(i, r, z):
        a = 2*pi*i/n
        return r*cos(a), r*sin(a), z
    p.torno(I, (0, 0, 0), [(.079, 0), (.079, 2.807)], 20, color='#a6a4a0')
    for i in range(n):
        z = 2.8*(i+1)/n
        rows = [[pt(u, r, h) for r, h in ((.059, z-.041), (.829, z-.041), (.829, z), (.059, z))]
                for u in (i, i+.5, i+1)]
        sweep(p, rows, '#dfb595' if i%3 else '#c89774', (1,), P)
        rail(p, P, pt(i, .804, z-.039), pt(i, .804, z+.911), .027, W, 6)
    for h in (.485, .91):
        p.tubo(P, [pt(i*.25, .804, h+2.8*(1+i*.25)/n) for i in range(65)], .023, 7)


TERRAZA = [piece('bar_'+k, fn, pared=k in ('balcon', 'bajante'), piso=k not in ('losa', 'balcon', 'bajante'))
           for k, fn in [('losa', slab), ('balcon', balcony), ('antepecho', parapet), ('calado', lattice),
                         ('varillas', rods), ('tanque', tank), ('ropa', laundry), ('lavadero', wash),
                         ('cubierta', roof), ('antena', antenna), ('acometida', service),
                         ('bajante', drain), ('caracol', spiral)]]
