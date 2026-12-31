"""Perfiles y tallas comunes al Centro."""
from math import cos, pi, sin
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from taller import Pieza, escribir, hexa

ART = HERE.parents[1] / 'public' / 'arte' / 'piezas'
STONE, PAINT, IRON = 'piedra', 'pintada', 'hierro'
LIGHT, HONEY, RECESS = '#fffaf1', '#f7e4c7', '#cfbaa5'
BLACK, BRONZE = '#a2b2bf', '#bc884c'
SIDES = (-1, 1)


def sweep(p, sections, color, wear=(), mat=STONE, smooth=28):
    """Une secciones homólogas, con tapas a escuadra. Marca solo los filos expuestos."""
    n = len(sections[0])
    points = [pt for row in sections for pt in row]
    faces = []
    for offset in range(0, len(points) - n, n):
        for i in range(n):
            a, b = offset + i, offset + (i + 1) % n
            faces.append((a, b, b + n, a + n))
    faces += [tuple(reversed(range(n))), tuple(range(len(points) - n, len(points)))]
    p.malla(mat, points, faces, color=color, suave=smooth, veta='x')
    marks = p.partes[-1][4]
    for i in wear:
        marks[i:-2:n] = 1


def course(p, z, width, profile, color=LIGHT, wear=(), inset=0):
    """Hilada corrida. El retranqueo lateral de cada capa vale cero en los tramos."""
    max_f = max(f for f, _ in profile)
    sweep(p, [[(s * (width / 2 - inset * (max_f - f)), f, z + h)
               for f, h in profile] for s in SIDES], color, wear)


def leaf(p, x, f, z, dx, dz, width, relief, color=LIGHT, mat=STONE):
    """Hoja lanceolada tallada en dos planos a cada lado de una nervadura."""
    length = (dx * dx + dz * dz) ** .5
    a, b = -dz * width / length, dx * width / length
    points = [(x, f, z), (x + dx, f + relief * .25, z + dz)]
    faces = []
    for u, k in ((.30, .72), (.68, 1)):
        for side, h in ((-1, 0), (0, k), (1, 0), (0, -.24)):
            points.append((x + u * dx + a * side * k, f + h * relief, z + u * dz + b * side * k))
    for i in range(4):
        a, b = 2 + i, 2 + (i + 1) % 4
        faces.extend([(0, a, b), (b, a, a + 4, b + 4), (a + 4, 1, b + 4)])
    p.malla(mat, points, faces, color=color, suave=25)


def scroll_bracket(p, x, f, z, width, depth, height):
    """Ménsula con voluta alta y dos nervios bajo el vientre. Se ancla por arriba."""
    outline = [(0, 0), (.94, 0), (.99, -.06), (1, -.16), (.95, -.25),
               (.82, -.31), (.66, -.35), (.53, -.43), (.41, -.58),
               (.36, -.76), (.37, -.90), (.30, -1), (0, -1)]
    if p.sencilla:
        outline = [outline[i] for i in (0, 1, 3, 5, 8, 11, 12)]
    profile = [(a * depth, b * height) for a, b in outline]
    p.moldura(STONE, (x, f, z), profile, width, bisel=.011, color=HONEY)
    if p.sencilla:
        return
    # El filete sigue la curva, sin aumentar el fondo de la zapata.
    w = width * .075
    section = [(-w, -.012), (-w, .007), (.005 - w, .012), (w - .005, .012), (w, .007), (w, -.012)]
    for s in SIDES:
        # Dividir en tramos evita la triangulación ambigua de un lateral cóncavo.
        rows = []
        for i in range(3, len(profile) - 1):
            a, b = profile[i]
            da = profile[i + 1][0] - profile[i - 1][0]
            db = profile[i + 1][1] - profile[i - 1][1]
            length = (da * da + db * db) ** .5
            rows.append([(x + s * width * .29 + u, f + a - db * v / length, z + b + da * v / length)
                         for u, v in section])
        sweep(p, rows, LIGHT, (1, 3))
        r = min(height * .14, depth * .13)
        p.torno(STONE, (x + s * (width / 2 - .004), f + depth * .84, z - height * .16),
                [(r, 0), (r, .009), (r * .82, .014), (r * .60, .01), (r * .32, .019)],
                10, ladeo=s * 90, color=LIGHT)


def cornice_bands():
    # Un solo perfil, sin caras superpuestas en los testeros. La tinta cambia
    # en los entrantes. Cada fila empieza en el punto final de la anterior.
    return [
        (HONEY, [(.064, 0), (.088, .017), (.094, .045), (.136, .076),
                 (.16, .076), (.172, .089), (.172, .116), (.16, .127)]),
        (RECESS, [(.119, .127), (.119, .232)]),
        (LIGHT, [(.234, .232), (.249, .246), (.249, .264), (.23, .277), (.17, .277), (.13, .334)]),
        (RECESS, [(.119, .347), (.119, .486)]),
        (LIGHT, [(.546, .486), (.557, .473), (.581, .473), (.595, .487), (.595, .537),
                 (.606, .55), (.606, .575), (.593, .585)]),
        (RECESS, [(.56, .585), (.56, .613), (.579, .629)]),
        (HONEY, [(.601, .638), (.627, .669), (.639, .701), (.662, .719),
                 (.687, .724), (.70, .737), (.70, .772), (.685, .787), (0, .799)]),
    ]


def arch(p, x, z, profile, color=LIGHT, steps=24, start=0, end=pi, mat=STONE, wear=()):
    """Rosca con sección (radio, salida). Los ángulos se miden desde el arranque derecho."""
    if p.sencilla:
        steps = max(2, steps // 2)
    angles = [start + (end - start) * i / steps for i in range(steps + 1)]
    sweep(p, [[(x + r * cos(a), f, z + r * sin(a)) for r, f in profile]
              for a in angles], color, wear, mat, 32)


def spring(p, x, z, r, depth, mat='panete', color='#ffffff', f=-.15, outer=None, steps=24):
    """Enjutas de un hueco rectangular. Se cierra hasta el muro por encima del arco."""
    n = steps // (4 if p.sencilla else 2)
    for s in SIDES:
        edge = [(s * r * cos(i * pi / (2*n)), r * sin(i * pi / (2*n))) for i in range(n + 1)]
        p.placa(mat, (x, f, z), edge + [(s * (outer or r), r)], depth, color=color, bisel=0)


def hinge(p, x, f, z, size=1):
    profile = [(.015, -.081), (.021, -.07), (.016, -.059), (.016, .057),
               (.022, .066), (.019, .078), (.008, .084)]
    p.torno(IRON, (x, f, z), [(a * size, b * size) for a, b in profile], 8, color=BLACK, fino=True)


def handle(p, x, f, z, size=1, color='#90653b'):
    if p.sencilla:
        return
    p.caja(IRON, (x, f, z), (.053*size, .018, .21*size), bisel=.006, color=BLACK)
    for side in SIDES:
        p.torno('liso', (x, f, z + side * .074*size),
                [(.023, 0), (.025, .015), (.014, .022), (.011, .043)], 8, cabeceo=90, color=color)
    p.tubo('liso', [(x, f + d, z + h * size) for d, h in
           ((.04, -.074), (.053, -.066), (.064, -.042), (.064, .042), (.053, .066), (.04, .074))],
           [.01, .012, .014, .014, .012, .01], 6, color=color)


def refine(points):
    # Punto medio cúbico por intervalo. Se conservan las tangencias de la forja.
    path = [points[0], *points, points[-1]]
    return [q for a, b, c, d in zip(path, path[1:], path[2:], path[3:])
              for q in (b, tuple((-i + 9*j + 9*k - l) / 16 for i, j, k, l in zip(a, b, c, d)))] + [points[-1]]


def panel(p, mat, x, f, z, w, h, thickness, color='#ffffff', carved=True):
    """Tablero a inglete con filete y campo realzado. La cara trasera queda en f."""
    t = min(min(w, h) * .43, thickness*1.34)
    profile = [(0, 0), (0, .62), (.16, .86), (.32, .86), (.45, .61),
               (.62, .58), (.76, .81), (1, 1)]
    if not carved or p.sencilla:
        profile = [(0, 0), (0, .63), (.74, 1)]
    points = [(x + a*(w/2-u*t), f+v*thickness, z+b*(h/2-u*t))
              for u, v in profile for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    n = len(points)-4
    faces = [(i+j, i+(j+1)%4, i+4+(j+1)%4, i+4+j) for i in range(0, n, 4) for j in range(4)]
    faces.extend([(3, 2, 1, 0), (n, n+1, n+2, n+3)])
    p.malla(mat, points, faces, color=color, suave=19)
    wear = p.partes[-1][4]
    wear[4:8] = 1
    if len(profile) > 3:
        wear[20:24] = 1
