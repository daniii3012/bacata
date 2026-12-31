"""Ladrillo santafereño. Junta incluida, un tolete ocupa 25,5 por 6,8 cm."""
from math import cos, sin, pi
from obra import P, C, V, I, L, W, S, box, rail, piece, frame, sweep

BR, BLACK, SAND = 'ladrillo', '#322f30', '#dec4a0'


def align(p, vertical=False):
    """Textura en metros. En las hiladas paradas el ancho de la pieza sube por el muro."""
    me = p.partes[-1][0]
    uv = me.uv_layers[0].data
    for face in me.polygons:
        for i in face.loop_indices:
            x, y, z = me.vertices[me.loops[i].vertex_index].co
            if vertical:
                uv[i].uv = (.1275+(z-face.center.z)*.782, .034+(x-face.center.x)*.68)
            else:
                uv[i].uv = (y if abs(face.normal.x)>.6 else x, y if abs(face.normal.z)>.6 else z)


def brick(p, x, f, z, w, d, h, color=W, b=.008):
    box(p, BR, x, f, z, w, d, h, color, b)
    align(p)


def soldiers(p, x, f, z, count):
    w = count*.068
    if p.sencilla:
        box(p, BR, x, f-.048, z+.1275, w, .184, .255)
        return
    box(p, C, x, f-.086, z+.1275, w, .155, .255, '#c8b199', 0)
    for i in range(count):
        center = x+.068*(i+.5-count/2)
        box(p, BR, center, f-.021, z+.128, .061, .132, .245,
            ('#efd6b7', '#fff5de', '#e7c8af', '#ffede1')[i%4], .004)
        align(p, True)


def sill(p, w, f=.008):
    coords = [(-.175, .004), (.036, -.022), (.126, -.033), (.116, -.065),
              (.081, -.062), (.071, -.049), (.064, -.067), (-.175, -.074)]
    sweep(p, [[(s*w/2, a+f, b) for a,b in coords] for s in S], SAND, (1, 2, 4), C)


def glass(p, w, h, count, vent=True):
    p.lamina(V, (0, -.146, h/2), w-.043, h-.043)
    frame(p, L, 0, -.099, 0, w, h, .053, .129, BLACK)
    step = (w-.106)/count
    for i in range(1, count):
        box(p, L, -.5*w+.053+i*step, -.086, h/2, .051, .133, h-.1, BLACK)
    if vent:
        box(p, L, 0, -.092, h-.369, w-.102, .116, .044, BLACK)
    if p.sencilla:
        return
    for j in range(count):
        x = (j-(count-1)/2)*step
        frame(p, L, x, -.105, .046, step-.043, h-(.429 if vent else .09), .018, .071, '#595251', .004)
        if vent:
            box(p, L, x, -.072, h-.317, step-.043, .074, .033, BLACK)
            for s in S:
                box(p, L, x+s*(step-.071)/2, -.094, h-.189, .026, .033, .266, BLACK,
                    cabeceo=10)
        box(p, I, x+step*.5-.078, -.029, min(h*.48, .973), .029, .042, .128, '#b89464')
    for z in (.056, h-.056):
        box(p, L, 0, -.022, z, w-.103, .032, .022, '#706967', .005)


def window(p):
    glass(p, 1.8, 1.5, 2)
    soldiers(p, 0, .028, 1.5, 28)
    sill(p, 1.937)


def full(p):
    glass(p, 3, 2.2, 3, False)
    box(p, L, 0, -.064, .114, 2.914, .117, .085, BLACK, .008)
    box(p, C, 0, -.034, .023, 3, .265, .049)
    if not p.sencilla:
        for x in (-.966, .966):
            box(p, L, x, -.087, .74, .934, .101, .039, BLACK)
            for s in S:
                box(p, I, x+s*.379, -.011, .089, .077, .041, .052, '#b1a493')
        p.tubo(L, [(.478, -.034, .841), (.458, .041, .86), (.458, .041, 1.13),
               (.478, -.034, 1.148)], .014, 10, color='#5d5050')


def leaves(p, x, f, z, j, n=42):
    # Geranio redondeado y helecho de frondas más largas que caen sobre el borde.
    flower = j%2 == 0
    p.mata((x, f, z), (.19, .149, .137 if flower else .08), n, .214 if flower else .327,
           ['#204c2c', '#456432', '#60873d', '#729a4e'] if flower else ['#335729', '#94a74b', '#467640'],
           '#ec5738' if flower else None, 8 if flower else 0, .27 if flower else .88, j+8)
    if p.sencilla:
        return
    for k in range(4):
        u = x+.049*(k-1.5)
        if flower:
            rail(p, 'hoja', (u, f, z-.089), (u+.04, f, z+.149), .009, '#42582e', 4)
            p.mata((u+.04, f, z+.155), (.06, .06, .04), 9, .068, ['#e75237','#f78e65'], semilla=j+k)
        else:
            path = [(u, f, z), (u+.033*k, f+.174, z+.114), (u+.072*k, f+.347, z+.01),
                    (u+.1*k, f+.408, z-.196)]
            p.tubo('hoja', path, .008, 4, color='#47702f')
            for i in range(5):
                t = i/4
                a, b = path[1:3] if t<=.5 else path[2:]
                t = 2*t if t<=.5 else 2*t-1
                v, d, h = [m+t*(n-m) for m,n in zip(a,b)]
                for s in S:
                    p.malla('hoja', [(v,d,h),(v+s*.057,d+.057,h+.015),(v+s*.104,d+.076,h-.055),
                            (v+s*.047,d+.015,h-.028)], [(0,1,2,3)],color='#769748')


def balcony(p):
    box(p, C, 0, .644, -.082, 3, 1.512, .164, '#eed8c0', .014)
    brick(p, 0, 1.147, .374, 3, .158, .748)
    for s in S:
        brick(p, 1.406*s, .536, .441, .188, 1.072, .884)
        box(p, C, 1.406*s, .533, .917, .188, 1.09, .062, SAND)
    brick(p, 0, 1.332, .72, 3, .136, .408)
    box(p, C, 0, 1.221, .532, 3, .357, .088, SAND)
    box(p, 'tierra', 0, 1.191, .845, 2.925, .17, .113)
    box(p, C, 0, 1.318, .951, 3, .16, .062, SAND)
    for i in range(7):
        leaves(p, (i-3)*.411, 1.195, 1.004+.047*sin(i), i)


FRENTE = [piece('lad_ventana', window, (1.8, 1.5)), piece('lad_ventanal', full, (3, 2.2)),
          piece('lad_balcon', balcony, alcance=.9)]
