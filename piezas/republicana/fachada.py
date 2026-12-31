"""Primera muestra del Centro. Ejecútese con blender -b -P piezas/republicana/fachada.py.

Añadir -- fuente para guardar también el .blend de trabajo.
Metros. X corre por el muro, f sale a la calle (−Y) y Z sube. Las secciones
de piedra ya traen los chaflanes en el perfil para dejar los empalmes a plomo.
"""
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


def sweep(p, sections, color, wear=()):
    """Une secciones homólogas, con tapas a escuadra. Marca solo los filos expuestos."""
    n = len(sections[0])
    points = [pt for row in sections for pt in row]
    faces = []
    for offset in range(0, len(points) - n, n):
        for i in range(n):
            a, b = offset + i, offset + (i + 1) % n
            faces.append((a, b, b + n, a + n))
    faces += [tuple(reversed(range(n))), tuple(range(len(points) - n, len(points)))]
    p.malla(STONE, points, faces, color=color, suave=28, veta='x')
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


def casements(p):
    """El cristal entero conserva el mismo cuarto al pasar de una hoja a la otra."""
    p.lamina('vidrio', (0, -.155, 1.10), 1.18, 2.18)
    for s in SIDES:
        p.caja(PAINT, (s * .566, -.115, 1.10), (.076, .112, 2.20), bisel=.011)
        p.caja(PAINT, (s * .499, -.127, .907), (.064, .063, 1.678))
        p.caja(PAINT, (s * .032, -.123, .907), (.063, .07, 1.678))
        for z in (.115, 1.707):
            p.caja(PAINT, (s * .265, -.127, z), (.408, .06, .081))
        for z in (.66, 1.166):
            p.caja(PAINT, (s * .265, -.133, z), (.41, .051, .034), bisel=.005)
        p.caja(PAINT, (s * .265, -.14, .91), (.026, .039, 1.52), bisel=.004)
        # Dos junquillos en el encuentro con la piedra y una gota bajo cada hoja.
        for x in (.071, .46):
            p.caja(PAINT, (s * x, -.125, .91), (.018, .047, 1.52), bisel=.005, fino=True)
        p.caja(PAINT, (s * .267, -.088, .097), (.526, .056, .042), bisel=.009, fino=True)
        for z in (.26, 1.54):
            p.torno(IRON, (s * .531, -.072, z), [(.012, -.052), (.015, -.041), (.012, .041),
                    (.015, .047), (.009, .056)], lados=8, color=BLACK, fino=True)
    for z, h in ((.033, .071), (1.79, .09), (2.166, .076)):
        p.caja(PAINT, (0, -.106, z), (1.064, .115, h), bisel=.012)
    p.caja(PAINT, (0, -.077, .912), (.039, .039, 1.67), bisel=.007, fino=True)
    p.caja(PAINT, (0, -.061, 1.812), (1.092, .055, .035), fino=True)
    # Montante de tres luces y rombo central.
    for s in SIDES:
        p.caja(PAINT, (s * .216, -.118, 1.983), (.037, .082, .308), bisel=.007)
        for t in SIDES:
            p.tubo(PAINT, [(0, -.118, 1.983 + t * .154), (s * .216, -.118, 1.983)],
                   .016, 5)
    p.caja(IRON, (.043, -.082, .946), (.039, .024, .153), color=BLACK, fino=True)
    p.torno('liso', (.043, -.077, .982), [(.015, 0), (.018, .035), (.025, .047), (.019, .058)],
            8, cabeceo=90, color=BRONZE, fino=True)
    p.tubo('liso', [(.043, -.027, .982), (.05, -.016, .958), (.044, -.017, .893),
                    (.056, -.023, .873)], [.01, .012, .009, .014], 6, color=BRONZE, fino=True)


def pediment(p):
    # El tímpano se retrasa 15 cm respecto de la arista de la cima.
    p.placa('panete', (0, -.014, 2.426), [(-.894, 0), (0, .326), (.894, 0)],
            .157, bisel=.012, color='#fff6e4')
    profile = [(-.008, 0), (.192, 0), (.211, .014), (.214, .03), (.239, .044),
               (.268, .047), (.268, .069), (.307, .081), (.307, .104), (.294, .116), (-.008, .116)]
    if p.sencilla:
        profile = [profile[i] for i in (0, 1, 5, 7, 8, 10)]
    # Las dos vertientes comparten la misma sección en la cumbrera.
    sweep(p, [[(k * (.873 + h * .76), f, 2.429 + h + .319 * (1 - abs(k)))
               for f, h in profile] for k in (-1, 0, 1)], LIGHT, () if p.sencilla else (1, 6, 8))
    for i in range(-3, 4, 2 if p.sencilla else 1):
        a = .36 * i
        leaf(p, .029 * i, .142, 2.449, .193 * sin(a), .212 * cos(a), .033, .039)
    if p.sencilla:
        return
    for s in SIDES:
        leaf(p, s * .118, .141, 2.453, s * .338, .052, .023, .026, HONEY)
        p.tubo(STONE, [(s * x, .15, z) for x, z in
               ((.15, 2.457), (.25, 2.545), (.36, 2.567), (.405, 2.548), (.408, 2.523), (.38, 2.518))],
               [.018, .014, .012, .012, .013, .016], 6, color=LIGHT)
    p.torno(STONE, (0, .15, 2.466), [(.054, 0), (.057, .026), (.035, .04), (.013, .048)],
            12, cabeceo=90, color=HONEY)


def window(p):
    casements(p)
    # Alféizar con goterón y talud hacia la calle.
    course(p, 0, 1.612, [(-.18, -.15), (.112, -.15), (.13, -.134), (.137, -.108),
           (.181, -.081), (.213, -.081), (.23, -.066), (.23, -.026), (.218, -.014),
           (.063, 0), (-.18, 0)], HONEY, (1, 5, 7), .22)
    profile = [(-.169, 0), (.055, 0), (.082, .014), (.082, .037), (.064, .052),
               (.060, .087), (.079, .106), (.114, .116), (.13, .135), (.13, .16),
               (.116, .174), (-.012, .174), (-.012, .025), (-.169, .025)]
    if p.sencilla:
        profile = [profile[i] for i in (0, 1, 6, 8, 10, 11, 12, 13)]
    for s in SIDES:
        x = s * .687
        p.moldura(STONE, (s * .593, 0, 1.126), profile, 2.034,
                  ladeo=90 * s, color=LIGHT, bisel=.005)
        p.caja(STONE, (x, .048, .073), (.209, .187, .154), color=HONEY, bisel=.013)
        p.caja(STONE, (x, .064, .145), (.224, .186, .048), color=LIGHT, bisel=.009, fino=True)
        p.caja(STONE, (x, .056, 2.207), (.222, .191, .207), color=HONEY, bisel=.013)
        p.caja(STONE, (x, .089, 2.1), (.226, .196, .047), color=LIGHT, bisel=.009, fino=True)
        scroll_bracket(p, x, .118, 2.334, .157, .152, .208)
    p.caja(STONE, (0, .039, 2.266), (1.192, .187, .138), bisel=.014, color=HONEY)
    p.caja(STONE, (0, .119, 2.216), (1.18, .077, .049), color=LIGHT, fino=True)
    p.caja(STONE, (0, .116, 2.268), (.133, .104, .163), afina=(1.34, 1), color=LIGHT, bisel=.013)
    for i in range(-1, 2):
        p.caja(STONE, (i * .035, .166, 2.268), (.018, .023, .113), color=HONEY, fino=True)
    course(p, 2.312, 1.87, [(-.014, 0), (.228, 0), (.266, .022), (.271, .045),
           (.298, .062), (.316, .067), (.325, .081), (.325, .118), (.309, .13), (-.014, .13)],
           LIGHT, (1, 5, 7), .30)
    pediment(p)


RAIL = .489
MID = .52


def fretwork(p):
    """Paños de forja. El óvalo y la flor se adelantan al plano de las eses."""
    def scroll(points, radius):
        p.tubo(IRON, [(x, RAIL, z) for x, z in points], radius, 4, color=BLACK)

    for s in SIDES:
        for i in range(2):
            x = s * (.441 + .27 * i)
            p.caja(IRON, (x, RAIL, MID), (.019, .024, .68), bisel=.003, color=BLACK)
            p.torno(IRON, (x, RAIL, MID), [(.014, -.06), (.03, -.016), (.03, .016), (.014, .06)],
                    6, color='#e8cab2', fino=True)
            for t in SIDES:
                # Dos tallos arrancan del pie y se cierran en volutas enfrentadas.
                curve = [(0, -.31), (.06, -.252), (.103, -.178), (.108, -.108),
                         (.08, -.036), (.029, .036), (.014, .097), (.022, .164),
                         (.086, .226), (.099, .257), (.085, .282), (.055, .294),
                         (.026, .278), (.024, .25), (.046, .238), (.06, .248)]
                if p.sencilla:
                    curve = [curve[j] for j in (0, 2, 4, 6, 8, 11)]
                scroll([(x + t * dx, MID + h) for dx, h in curve], .0125)
        p.caja(IRON, (s * .575, RAIL, MID), (.021, .024, .68), bisel=.003, color=BLACK)
        for t in SIDES:
            # Cuatro roleos de la cartela. El arranque toca el aro a media altura.
            curve = [(.165, 0), (.192, .08), (.27, .174), (.282, .231), (.261, .288),
                     (.218, .319), (.159, .309), (.132, .274), (.134, .23), (.169, .205),
                     (.207, .219), (.213, .256), (.191, .267)]
            if p.sencilla:
                curve = [curve[j] for j in (0, 2, 4, 6, 8, 10)]
            scroll([(s * x, MID + t * h) for x, h in curve], .015)
            if not p.sencilla:
                leaf(p, s * .01, RAIL, MID + t * .229, s * .08, t * .104, .019, .019, BLACK, IRON)
    oval = [(.165 * cos(i * pi / 14), RAIL + .005, MID + .236 * sin(i * pi / 14)) for i in range(28)]
    p.tubo(IRON, oval, .018, 4, cerrado=True, color=BLACK)
    p.caja(IRON, (0, RAIL, MID), (.021, .022, .69), color=BLACK, bisel=.003)
    p.caja(IRON, (0, RAIL, MID), (.336, .024, .022), color=BLACK, bisel=.003)
    for i in range(1 if p.sencilla else 0, 8, 2 if p.sencilla else 1):
        a = i * pi / 4
        leaf(p, 0, RAIL + .012, MID, .137 * cos(a), .19 * sin(a), .024, .024,
             '#d7c1a5' if i % 2 else '#aebfc4', IRON)
    p.torno('liso', (0, RAIL + .012, MID), [(.044, 0), (.048, .018), (.037, .031),
            (.026, .031), (.014, .045)], lados=12, cabeceo=90, color=BRONZE)


def slab(p):
    """La moldura de la losa dobla a inglete por ambos costados, hasta el muro."""
    profile = [(.426, -.164), (.457, -.147), (.467, -.117), (.48, -.099), (.513, -.095),
               (.513, -.075), (.536, -.072), (.55, -.058), (.55, -.014), (.536, 0)]
    points, faces = [], []
    for f, h in profile:
        x = .9 - (.55 - f)
        n = len(points)
        points.extend([(-x, 0, h), (-x, f, h), (x, f, h), (x, 0, h)])
        if n:
            for i in range(4):
                a, b = n + i, n + (i + 1) % 4
                faces.append((a - 4, b - 4, b, a))
    faces.extend([(3, 2, 1, 0), (n, n + 1, n + 2, n + 3)])
    p.malla(STONE, points, faces, color=LIGHT, suave=27, veta='x')
    for edge in (0, 3, 6, 8):
        p.partes[-1][4][edge * 4:edge * 4 + 3] = 1


def balcony(p):
    # Cota cero en la cara pisable. Las ménsulas se descuelgan bajo la losa.
    slab(p)
    for s in SIDES:
        x = s * .625
        p.caja(STONE, (x, .218, -.168), (.254, .436, .052), color=HONEY, bisel=.012)
        scroll_bracket(p, x, .001, -.185, .198, .405, .341)
        p.caja(STONE, (x, .068, -.526), (.214, .134, .053), color=LIGHT, bisel=.011)
        # Postes, casquillos y remates de los ángulos.
        for at in (.306, .846):
            p.caja(IRON, (s * at, RAIL, .485), (.036, .038, .97), color=BLACK, bisel=.006)
            p.caja(IRON, (s * at, RAIL, .041), (.074, .076, .082), color=BLACK, bisel=.011)
            for z in (.195, .844):
                p.caja(IRON, (s * at, RAIL, z), (.052, .05, .05), color='#efdbc2', bisel=.007, fino=True)
        p.torno(IRON, (s * .846, RAIL, .961), [(.036, 0), (.035, .03), (.022, .044),
                (.036, .067), (.033, .086), (.011, .112)], 8, color='#cee1ed')
        for i in range(3):
            y = .092 + .151 * i
            p.caja(IRON, (s * .846, y, .505), (.024, .023, .854), color=BLACK, bisel=.003)
            if i % 2 == 1:
                p.torno(IRON, (s * .846, y, MID), [(.016, -.057), (.032, 0), (.016, .057)],
                        6, color=BLACK, fino=True)
        for t in SIDES:
            p.tubo(IRON, [(s * .846, .243 + .174 * cos(i * pi / 7), MID + t * .323 * sin(i * pi / 7))
                          for i in range(8)], .013, 4, color=BLACK)
        p.caja(IRON, (s * .846, .246, .956), (.068, .492, .053), color=BLACK, bisel=.012)
    p.caja(IRON, (0, RAIL, .96), (1.769, .071, .055), color=BLACK, bisel=.014)
    for z in (.084, .19, .85, .924):
        p.caja(IRON, (0, RAIL, z), (1.703, .029, .025), color=BLACK, bisel=.004)
        for s in SIDES:
            p.caja(IRON, (s * .846, .237, z), (.029, .474, .025), color=BLACK, bisel=.004)
    for i in range(-6, 7):
        x = i * .128
        p.tubo(IRON, [(x + .051 * cos(j * pi / 5), RAIL, .137 + .049 * sin(j * pi / 5))
                      for j in range(10)], .011, 4, color=BLACK, cerrado=True, fino=True)
        p.caja(IRON, (x, RAIL, .889), (.021, .025, .075), color=BLACK, bisel=0, fino=True)
    fretwork(p)


def cornice(p):
    # Un solo perfil, sin caras superpuestas en los testeros. La tinta cambia
    # en los entrantes. Cada fila empieza en el punto final de la anterior.
    bands = [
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
    profile = [(0, 0)] + [pt for _, band in bands for pt in band]
    colors = [hexa(c) for c, band in bands for _ in band] + [hexa(HONEY)] * 3
    course(p, 0, 3, profile, colors, (1, 5, 7, 11, 13, 19, 21, 23, 25, 29, 34, 36))
    # La arenisca repite cada 2 m. Se ajustan dos repeticiones entre las juntas.
    mesh = p.partes[-1][0]
    for face in mesh.polygons:
        if abs(face.normal.x) < .5:
            for i in face.loop_indices:
                co = mesh.vertices[mesh.loops[i].vertex_index].co
                mesh.uv_layers[0].data[i].uv.y = co.x * 4 / 3
    # Cuatro ejes de ménsulas y cinco dientes por eje, con medio paso hasta la junta.
    for i in range(20):
        p.caja(STONE, ((i - 9.5) * .15, .164, .18), (.092, .124, .119),
               bisel=.011, color=LIGHT if i % 4 else HONEY)
    for i in range(4):
        x = (i - 1.5) * .75
        scroll_bracket(p, x, .107, .488, .185, .41, .247)
        p.caja(STONE, (x, .309, .478), (.254, .474, .055), color=LIGHT, bisel=.012)
        if p.sencilla:
            continue
        for s in SIDES:
            # Rosetas del sofito, visibles al pasar justo debajo del vuelo.
            u = x + s * .189
            p.caja(STONE, (u, .348, .48), (.237, .24, .029), bisel=.009, color=HONEY, giro=45)
            p.torno(STONE, (u, .348, .47), [(.103, 0), (.103, .012), (.088, .022),
                    (.07, .018), (.045, .036), (.022, .04)], 8, cabeceo=180, color=LIGHT, suave=28)
        for k in (-1, 0, 1):
            leaf(p, x + k * .009, .508, .459, .059 * k, -.036 if k else -.058,
                 .018, .024, LIGHT if k else HONEY)


FACADE = [
    ('rep_ventana_fronton', window, {'datos': {'vano': [1.2, 2.2]}}),
    ('rep_balcon', balcony, {'alcance': .32}),
    ('rep_cornisa', cornice, {}),
]


def save_source():
    """Guarda las partes antes de triangular. Cada conjunto gira sobre su anclaje."""
    import bpy
    from mathutils import Vector

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.render.filepath = '//'
    # El explorador del espacio de sombreado guarda la carpeta local incluso sin enlaces.
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type == 'FILE_BROWSER' and space.params:
                    # Blender conserva los bytes que siguen al final de una ruta más corta.
                    space.params.directory = b' ' * 768
                    space.params.directory = b'//'
    tones = {STONE: '#d6bb91', PAINT: '#306568', 'panete': '#d99765', IRON: '#505358', 'vidrio': '#293748'}
    palette = {}

    def material(kind, rgb):
        if (kind, rgb) not in palette:
            mat = bpy.data.materials.new(kind)
            base = hexa(tones.get(kind, '#ffffff'))
            mat.diffuse_color = (*(pow(a * b, 2.2) for a, b in zip(rgb, base)), 1)
            mat.metallic = .55 if kind == IRON else 0
            mat.roughness = .2 if kind == 'vidrio' else .68
            palette[kind, rgb] = mat
        return palette[kind, rgb]

    for level, label, dz in [('a', 'Completas', 0), ('b', 'Sencillas', -3.43)]:
        group = bpy.data.collections.new(label)
        scene.collection.children.link(group)
        for (name, build, options), (x, z) in zip(FACADE, [(-2.65, 0), (-.18, .86), (2.7, .95)]):
            piece = Pieza(name, level)
            build(piece)
            coll = bpy.data.collections.new(f'{name}_{level}')
            group.children.link(coll)
            root = bpy.data.objects.new(coll.name, None)
            coll.objects.link(root)
            root.empty_display_size = .12
            root.location = (x, 0, z + dz)
            if 'datos' in options:
                root['vano'] = options['datos']['vano']
            for i, (mesh, kind, _, colors, wear, _) in enumerate(piece.partes):
                mesh.name = f'{coll.name}.{i:03}.{kind}'
                mesh.attributes['canto'].data.foreach_set('value', wear)
                if isinstance(colors, list):
                    keys = list(dict.fromkeys(colors))
                    for color in keys:
                        mesh.materials.append(material(kind, color))
                    for face in mesh.polygons:
                        face.material_index = keys.index(colors[face.index])
                else:
                    mesh.materials.append(material(kind, colors))
                obj = bpy.data.objects.new(mesh.name, mesh)
                coll.objects.link(obj)
                obj.parent = root
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            view = area.spaces.active
            view.overlay.show_overlays = False
            view.shading.color_type = 'MATERIAL'
            view.shading.show_cavity = True
            view.region_3d.view_rotation = Vector((-.14, 1, .08)).to_track_quat('-Z', 'Y')
            view.region_3d.view_location = (.25, 0, -.33)
            view.region_3d.view_distance = 9
            view.region_3d.view_perspective = 'ORTHO'
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'republicana.blend'), compress=True)


if __name__ == '__main__':
    path = ART / 'republicana.glb'
    counts = escribir(path, FACADE)
    for name, (a, b) in counts.items():
        print(f'{name:24s} {a:5d} / {b:4d}')
        assert a <= 7500 and b <= 1500, f'{name} supera el presupuesto'
    print(f'{path.name}: {path.stat().st_size / 1e6:.3f} MB')
    if '--' in sys.argv and 'fuente' in sys.argv[sys.argv.index('--') + 1:]:
        save_source()
