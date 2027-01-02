"""Tallas: figuras hechas de volúmenes que se funden en una sola piel, con pliegues en la tela.

Coordenadas propias: `x` a la derecha, `f` hacia quien mira y `z` hacia arriba, en metros.
"""
from math import cos, pi, sin

import bmesh
import bpy
from mathutils import Matrix, Vector


def P(q):
    return Vector((q[0], -q[1], q[2]))


def tramo(bm, a, b, ra, rb, lados=14):
    """Cápsula entre dos puntos, con un radio en cada punta."""
    a, b = P(a), P(b)
    d = b-a
    giro = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4() if d.length > 1e-6 else Matrix.Identity(4)
    aros = []
    for k in range(5):
        t = pi/2*(k/4)
        aros.append((ra*sin(t), -ra*cos(t)))
    for k in range(5):
        t = pi/2*(k/4)
        aros.append((rb*cos(t), d.length+rb*sin(t)))
    filas = [[bm.verts.new((Matrix.Translation(a) @ giro) @ Vector((max(r, .001)*cos(2*pi*i/lados), max(r, .001)*sin(2*pi*i/lados), z))) for i in range(lados)] for r, z in aros]
    for u, v in zip(filas, filas[1:]):
        for i in range(lados):
            bm.faces.new((u[i], u[(i+1) % lados], v[(i+1) % lados], v[i]))
    bm.faces.new(filas[0][::-1])
    bm.faces.new(filas[-1])


def bola(bm, c, r):
    """Elipsoide; `r` es un radio o tres."""
    r = (r, r, r) if isinstance(r, (int, float)) else r
    bmesh.ops.create_uvsphere(bm, u_segments=18, v_segments=12, radius=1, matrix=Matrix.Translation(P(c)) @ Matrix.Diagonal((r[0], r[1], r[2], 1)))


def tunica(bm, aros, pliegues=9, hondo=.02, lados=54, fase=0.):
    """Tela por aros (x, f, z, medio ancho, medio fondo). Los pliegues crecen hacia el ruedo."""
    filas = []
    n = len(aros)-1
    fino = []
    for i in range(n*4+1):
        k, t = min(i//4, n-1), i/4-min(i//4, n-1)
        fino.append(tuple(a+(b-a)*t for a, b in zip(aros[k], aros[k+1])))
    for i, (x, f, z, a, b) in enumerate(fino):
        u = i/(len(fino)-1)
        fila = []
        for j in range(lados):
            g = 2*pi*j/lados
            d = hondo*(.2+u)*(sin(pliegues*g+fase+1.7*sin(2*g)+u*.8)+.5*sin(pliegues*2.3*g+1.3))
            fila.append(bm.verts.new(P((x+(a+d)*cos(g), f+(b+d)*sin(g), z))))
        filas.append(fila)
    for u, v in zip(filas, filas[1:]):
        for i in range(lados):
            bm.faces.new((u[i], u[(i+1) % lados], v[(i+1) % lados], v[i]))
    bm.faces.new(filas[0])
    bm.faces.new(filas[-1][::-1])


def fundir(partes, grano=.02, caras=2600, suave=4):
    """Une las partes en una piel. Devuelve puntos, caras y, por cara, cuál parte le queda más cerca."""
    from mathutils.bvhtree import BVHTree
    todo, arboles = bmesh.new(), []
    for hacer in partes:
        b = bmesh.new()
        hacer(b)
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
        arboles.append(BVHTree.FromBMesh(b))
        me = bpy.data.meshes.new('t')
        b.to_mesh(me)
        b.free()
        todo.from_mesh(me)
        bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new('talla')
    todo.to_mesh(me)
    todo.free()
    o = bpy.data.objects.new('talla', me)
    bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new('r', 'REMESH')
    m.mode, m.voxel_size = 'VOXEL', grano
    s = o.modifiers.new('s', 'SMOOTH')
    s.iterations, s.factor = suave, .5
    d = o.modifiers.new('d', 'DECIMATE')
    fino = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    total = len(fino.polygons)*2
    bpy.data.meshes.remove(fino)
    d.ratio = min(1, caras/max(1, total))
    fino = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    pts = [(v.co.x, -v.co.y, v.co.z) for v in fino.vertices]
    cs, de, vistas = [], [], set()
    for q in fino.polygons:
        if frozenset(q.vertices) in vistas:
            continue
        vistas.add(frozenset(q.vertices))
        cs.append(tuple(q.vertices))
        lejos = [(a.find_nearest(q.center)[3] or 9) for a in arboles]
        de.append(lejos.index(min(lejos)))
    bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.meshes.remove(me)
    bpy.data.meshes.remove(fino)
    return pts, cs, de


_hechas = {}


def talla(p, nombre, partes, colores, mat='liso', grano=.02, caras=2600, lejos=260, suave=4):
    """Pone la figura en la pieza. `colores` va por parte, solo o con su material; con uno solo queda de una pieza de piedra."""
    clave = (nombre, p.nivel)
    if clave not in _hechas:
        _hechas[clave] = fundir(partes, grano*(1.6 if p.sencilla else 1), lejos if p.sencilla else caras, suave)
    pts, cs, de = _hechas[clave]
    if isinstance(colores, str):
        colores = [colores]*len(partes)
    grupos = {}
    for c, k in zip(cs, de):
        grupos.setdefault(colores[k], []).append(c)
    # Una sola malla por color; los bordes comparten puntos, así la luz no se corta.
    for color, lista in grupos.items():
        usados = sorted({i for c in lista for i in c})
        n = {v: i for i, v in enumerate(usados)}
        m, tono = color if isinstance(color, tuple) else (mat, color)
        p.malla(m, [pts[i] for i in usados], [tuple(n[i] for i in c) for c in lista], color=tono, suave=70)


# ------------------------------------------------------------------ figuras
def cabeza(b, c, r=.105, mira=(0, 1), barba=False):
    """Rostro con frente, pómulos, nariz, labios y mentón. `mira` es hacia dónde voltea, en planta."""
    x, f, z = c
    u, v = mira
    q = lambda d, l, h: (x+u*d*r-v*l*r, f+v*d*r+u*l*r, z+h*r)
    bola(b, (x, f, z+.12*r), (r*.86, r*.9, r*1.02))
    bola(b, q(.2, 0, -.5), (r*.6, r*.6, r*.62))
    tramo(b, q(.78, -.42, .3), q(.78, .42, .3), r*.17, r*.17, 8)
    tramo(b, q(.92, 0, .3), q(1.16, 0, -.18), r*.11, r*.17, 8)
    for s in (-1, 1):
        bola(b, q(.62, s*.42, -.16), r*.26)
        bola(b, q(.02, s*.88, -.02), (r*.14, r*.14, r*.24))
    bola(b, q(.86, 0, -.52), (r*.2, r*.2, r*.1))
    bola(b, q(.72, 0, -.86), (r*.26, r*.26, r*.22))
    if barba:
        bola(b, q(.6, 0, -.98), (r*.42, r*.42, r*.56))
        for s in (-1, 1):
            tramo(b, q(.3, s*.66, -.3), q(.62, s*.2, -1.25), r*.2, r*.14, 8)


def melena(b, c, r=.105, mira=(0, 1)):
    """Pelo largo: casquete, dos guedejas por lado y la caída sobre la espalda."""
    x, f, z = c
    u, v = mira
    q = lambda d, l, h: (x+u*d*r-v*l*r, f+v*d*r+u*l*r, z+h*r)
    bola(b, q(-.2, 0, .3), (r*1.02, r*1.02, r*1.0))
    for s in (-1, 1):
        tramo(b, q(.2, s*.72, .7), q(.05, s*.98, -.4), r*.26, r*.3, 10)
        tramo(b, q(.05, s*.98, -.4), q(.12, s*.98, -1.7), r*.3, r*.16, 10)
        tramo(b, q(-.4, s*.8, .1), q(-.35, s*.86, -1.9), r*.4, r*.22, 10)
    for l in (-.45, 0, .45):
        tramo(b, q(-.8, l, .2), q(-.95, l*1.2, -2.1), r*.42, r*.24, 10)


def mano(b, c, hacia, abre=(0, 0, 1), k=1.):
    """Palma con cuatro dedos y pulgar. `hacia` es la dirección de los dedos."""
    h, a = Vector(hacia).normalized(), Vector(abre)
    a = (a-h*a.dot(h)).normalized()
    c = Vector(c)
    tramo(b, tuple(c), tuple(c+h*.05*k), .036*k, .04*k, 10)
    for i in range(4):
        o = c+h*.06*k+a*(i-1.5)*.021*k
        tramo(b, tuple(o), tuple(o+(h+a*(i-1.5)*.08)*.075*k), .0125*k, .01*k, 7)
    o = c+h*.02*k-a*.04*k
    tramo(b, tuple(o), tuple(o+(h*.6-a*.7)*.055*k), .014*k, .011*k, 7)


def caido(p, x, f, z, k=1.):
    """El Señor Caído: de costado, apoyado en una mano, con la mirada en alto."""
    p.mover(x, f, z, escala=k)
    cab = (.62, .1, .74)
    mira = (.34, .94)

    def cuerpo(b):
        tramo(b, (-.12, .0, .2), (.3, .0, .38), .17, .185)
        tramo(b, (.3, .0, .38), (.5, .02, .52), .185, .16)
        tramo(b, (-.12, .0, .2), (-.52, .16, .24), .17, .125)
        tramo(b, (-.52, .16, .24), (-.96, .02, .1), .115, .085)
        tramo(b, (-.12, -.04, .16), (-.62, -.1, .13), .15, .11)
        tramo(b, (-.62, -.1, .13), (-1.06, -.14, .09), .1, .08)
        # Mangas anchas.
        tramo(b, (.5, .14, .55), (.6, .3, .3), .1, .11)
        tramo(b, (.6, .3, .3), (.72, .38, .14), .1, .1)
        tramo(b, (.48, -.12, .54), (.72, -.2, .32), .1, .1)
        tramo(b, (.72, -.2, .32), (.96, -.12, .14), .095, .1)
        # La tela que se riega por el piso.
        for i in range(26):
            g = i/25
            x0, y0 = -1.0+1.25*g, .1+.08*sin(5*g+1)
            r = .2+.07*sin(i*2.4)
            tramo(b, (x0, y0, .17+.05*sin(3*g)), (x0+.05*sin(i*1.3), y0+r*.6, .07), .05, .036, 8)
            tramo(b, (x0+.05*sin(i*1.3), y0+r*.6, .07), (x0+.07*sin(i*1.9), y0+r, .02), .036, .024, 8)
        for i in range(6):
            tramo(b, (.42-.07*i, .16, .52-.05*i), (.2-.13*i, .2, .28-.02*i), .022, .026, 8)

    def piel(b):
        cabeza(b, cab, .115, mira=mira)
        tramo(b, (.54, .05, .58), (.6, .09, .68), .066, .062)
        for q in ((.78, .42, .08), (1.02, -.1, .07)):
            bola(b, q, (.075, .06, .035))
            for i in range(4):
                tramo(b, (q[0]+.03, q[1]-.03+.02*i, q[2]), (q[0]+.12, q[1]-.045+.03*i, q[2]-.03), .014, .011, 6)
        for q in ((-1.0, .06, .07), (-1.12, -.14, .07)):
            tramo(b, q, (q[0]-.12, q[1]+.03, q[2]-.02), .042, .034)

    def q(d, l, h, r=.115):
        return cab[0]+mira[0]*d*r-mira[1]*l*r, cab[1]+mira[1]*d*r+mira[0]*l*r, cab[2]+h*r

    def pelo(b):
        melena(b, cab, .115, mira)
        bola(b, q(.62, 0, -1.0), (.047, .047, .06))
        for s in (-1, 1):
            tramo(b, q(.3, s*.68, -.25), q(.66, s*.24, -1.12), .024, .024, 8)
            tramo(b, q(.94, s*.06, -.36), q(.76, s*.36, -.56), .012, .012, 6)
            tramo(b, q(.9, s*.16, .42), q(.74, s*.52, .36), .01, .008, 6)

    def ojos(b):
        for s in (-1, 1):
            tramo(b, q(.86, s*.2, .14), q(.76, s*.46, .13), .0125, .0105, 6)

    def corona_(b):
        for i in range(14):
            a, c = 2*pi*i/14, 2*pi*(i+1)/14
            tramo(b, (cab[0]+.115*cos(a), cab[1]+.12*sin(a), cab[2]+.07+.015*(i % 2)), (cab[0]+.115*cos(c), cab[1]+.12*sin(c), cab[2]+.07+.015*((i+1) % 2)), .014, .014, 6)

    def cordon(b):
        tramo(b, (.06, .19, .3), (.02, .3, .1), .018, .018, 6)
        for i in range(8):
            a, c = pi*i/8, pi*(i+1)/8
            tramo(b, (.08-.06*cos(a)*.4, .2*sin(a), .28+.2*cos(a)), (.08-.06*cos(c)*.4, .2*sin(c), .28+.2*cos(c)), .016, .016, 6)
    talla(p, 'caido', [cuerpo, piel, pelo, corona_, cordon, ojos], ['#5b1f3a', '#d9a988', '#33211a', '#6a5030', '#d6a94e', '#1c1410'], grano=.0095, caras=9500, lejos=300, suave=2)
    p.mover()


def angel(p, x, f, z, s=1, k=1., color='#cf9f45'):
    """Ángel dorado de rodillas alzando una luz."""
    p.mover(x, f, z, escala=k)

    def todo(b):
        tunica(b, [(0, 0, 1.02, .1, .08), (0, 0, .86, .15, .11), (0, .01, .66, .12, .1), (0, .02, .4, .18, .16), (-s*.03, .04, .12, .26, .24), (-s*.05, .05, 0, .3, .27)], 8, .018)
        cabeza(b, (s*.02, .03, 1.2), .085)
        melena(b, (s*.02, .03, 1.2), .085)
        tramo(b, (0, 0, 1.0), (.01*s, .02, 1.12), .045, .04)
        for q in (-1, 1):
            tramo(b, (q*.13, 0, .94), (q*.18+s*.08, .16, .84), .05, .042)
            tramo(b, (q*.18+s*.08, .16, .84), (s*.2, .27, .98), .04, .03)
            for i in range(13):
                g = i/12
                tramo(b, (q*.07, -.11, .92-.12*g), (q*(.17+.2*sin(pi*g*.62)), -.2-.03*g, 1.36-.98*g), .05, .032, 8)
        tramo(b, (s*.2, .27, .92), (s*.2, .27, 1.16), .022, .045)
    talla(p, f'angel{s}', [todo], color, grano=.013, caras=2600, lejos=160, suave=2)
    p.torno('luz', (s*.2, .27, 1.2), [(.02, 0), (.04, .05), (.004, .16)], 8, color='#ffd27a')
    p.mover()


def banda(b, puntos, ancho, r=.024):
    """Doblez grueso de tela que cruza el cuerpo."""
    for p0, p1 in zip(puntos, puntos[1:]):
        for k in range(3):
            d = (k-1)*ancho/2
            tramo(b, (p0[0], p0[1], p0[2]+d), (p1[0], p1[1], p1[2]+d), r, r, 8)


def cargando(b):
    """Cristo con la cruz al hombro, inclinado hacia adelante."""
    tunica(b, [(.16, 0, 1.46, .13, .1), (.13, 0, 1.36, .22, .14), (.07, 0, 1.06, .18, .15), (0, 0, .74, .22, .2), (-.03, 0, .34, .28, .26), (-.05, 0, .03, .34, .31)], 10, .03)
    cabeza(b, (.31, .02, 1.6), .118, (.95, .3), True)
    melena(b, (.31, .02, 1.6), .118, (.95, .3))
    tramo(b, (.17, 0, 1.44), (.28, .01, 1.54), .062, .058)
    tramo(b, (.16, .2, 1.36), (.34, .3, 1.16), .085, .08)
    tramo(b, (.34, .3, 1.16), (.42, .18, 1.36), .075, .06)
    tramo(b, (.34, .3, 1.14), (.3, .3, .92), .07, .03)
    mano(b, (.43, .17, 1.38), (.3, -.5, .75), (1, 0, 0), 1.05)
    tramo(b, (.16, -.2, 1.36), (.42, -.24, 1.2), .085, .075)
    tramo(b, (.42, -.24, 1.2), (.5, -.14, 1.42), .07, .056)
    mano(b, (.51, -.13, 1.44), (.3, .5, .75), (1, 0, 0), 1.05)
    banda(b, [(-.08, .12, 1.36), (.06, .2, 1.14), (.2, .16, .9), (.26, .0, .82)], .1)
    banda(b, [(-.08, -.12, 1.36), (.04, -.2, 1.12), (.18, -.16, .92), (.26, .0, .82)], .1)
    tramo(b, (.16, .2, .86), (.1, .27, .2), .045, .06)
    tramo(b, (.12, .2, .84), (.0, .3, .12), .04, .055)
    tramo(b, (.2, .1, .05), (.36, .12, .035), .05, .04)


def soldado(b, x=0., f=0.):
    tunica(b, [(x, f, 1.5, .14, .1), (x, f, 1.4, .23, .14), (x, f, 1.05, .19, .14), (x, f, .98, .2, .15), (x, f, .68, .26, .21)], 16, .02)
    bola(b, (x, f+.03, 1.28), (.21, .135, .17))
    for z in (1.0, 1.04):
        for i in range(12):
            a, c = 2*pi*i/12, 2*pi*(i+1)/12
            tramo(b, (x+.2*cos(a), f+.15*sin(a), z), (x+.2*cos(c), f+.15*sin(c), z), .02, .02, 6)
    for s in (-1, 1):
        tramo(b, (x+s*.1, f, .74), (x+s*.12, f+.04, .44), .092, .074)
        tramo(b, (x+s*.12, f+.04, .46), (x+s*.13, f, .09), .082, .055)
        tramo(b, (x+s*.13, f-.02, .05), (x+s*.15, f+.17, .04), .052, .042)
        for i in range(3):
            tramo(b, (x+s*(.2+.02*i), f-.1, 1.42-.05*i), (x+s*(.2+.02*i), f+.11, 1.42-.05*i), .05, .05, 8)
    cabeza(b, (x, f+.01, 1.66), .112)
    bola(b, (x, f-.012, 1.735), (.128, .138, .112))
    for i in range(16):
        a, c = 2*pi*i/16, 2*pi*(i+1)/16
        tramo(b, (x+.137*cos(a), f+.147*sin(a), 1.715-.02*sin(a)), (x+.137*cos(c), f+.147*sin(c), 1.715-.02*sin(c)), .017, .017, 6)
    for s in (-1, 1):
        tramo(b, (x+s*.112, f+.03, 1.7), (x+s*.085, f+.075, 1.575), .034, .026, 8)
    for i in range(11):
        a = pi*.12+pi*.8*i/10
        tramo(b, (x, f+.12*cos(a), 1.76+.09*sin(a)), (x, f+.205*cos(a), 1.78+.185*sin(a)), .026, .024, 8)
    tramo(b, (x, f, 1.48), (x, f, 1.58), .062, .06)
    tramo(b, (x-.22, f, 1.4), (x-.34, f+.12, 1.14), .078, .062)
    tramo(b, (x-.34, f+.12, 1.14), (x-.4, f+.24, 1.3), .06, .045)
    mano(b, (x-.405, f+.25, 1.31), (-.1, .1, 1), (0, 1, 0), 1.05)
    tramo(b, (x-.43, f+.27, .02), (x-.43, f+.27, 2.24), .02, .02, 8)
    bola(b, (x-.43, f+.27, 2.32), (.035, .016, .12))
    tramo(b, (x+.22, f, 1.4), (x+.33, f-.02, 1.12), .078, .062)
    tramo(b, (x+.33, f-.02, 1.12), (x+.24, f+.15, 1.0), .06, .045)
    mano(b, (x+.235, f+.155, 1.0), (-.8, .3, -.1), (0, 0, 1), 1.05)
    # Capa por la espalda.
    tunica(b, [(x, f-.13, 1.44, .2, .05), (x, f-.17, 1.0, .24, .06), (x, f-.22, .3, .31, .08)], 9, .026)


def doliente(b, x=0., f=0., s=1):
    """Mujer cubierta con un manto, con las manos juntas."""
    tunica(b, [(x, f, 1.36, .13, .1), (x, f+.02, 1.0, .19, .17), (x, f+.03, .5, .24, .23), (x, f+.03, .03, .31, .29)], 11, .026, fase=s)
    cabeza(b, (x, f+.05, 1.5), .098)
    tramo(b, (x, f+.01, 1.32), (x, f+.03, 1.42), .055, .05)
    # El manto enmarca la cara y cae abierto a los lados.
    for i in range(4):
        tramo(b, (x-.05, f+.06-.05*i, 1.65-.012*i), (x+.05, f+.06-.05*i, 1.65-.012*i), .034, .034, 8)
    bola(b, (x, f-.03, 1.555), (.122, .115, .115))
    for q in (-1, 1):
        for i in range(4):
            tramo(b, (x+q*.045, f+.06-.05*i, 1.655-.012*i), (x+q*(.105+.008*i), f+.07-.05*i, 1.54), .03, .036, 8)
            tramo(b, (x+q*(.105+.008*i), f+.07-.05*i, 1.54), (x+q*(.135+.02*i), f+.08-.05*i, 1.34), .036, .046, 8)
            tramo(b, (x+q*(.135+.02*i), f+.08-.05*i, 1.34), (x+q*(.24+.012*i), f+.12-.08*i, .95-.1*i), .05, .042, 8)
            tramo(b, (x+q*(.24+.012*i), f+.12-.08*i, .95-.1*i), (x+q*(.3+.01*i), f+.1-.1*i, .16+.04*i), .042, .05, 8)
        tramo(b, (x+q*.2, f+.05, 1.28), (x+q*.18, f+.2, 1.06), .07, .066)
        tramo(b, (x+q*.18, f+.2, 1.06), (x+q*.035, f+.25, 1.2), .058, .036)
        mano(b, (x+q*.022, f+.255, 1.21), (-q*.12, .05, 1), (0, 1, 0), .95)
    tunica(b, [(x, f-.1, 1.5, .11, .05), (x, f-.12, 1.3, .21, .07), (x, f-.14, .8, .25, .1), (x, f-.2, .03, .34, .14)], 8, .028, fase=2*s)


def arrodillado(b, x=0., f=0.):
    """Cristo en tierra bajo la cruz."""
    tunica(b, [(x+.34, f, .92, .12, .1), (x+.28, f, .84, .2, .14), (x+.08, f, .62, .19, .17), (x-.12, f, .36, .25, .22), (x-.2, f+.02, .12, .38, .3), (x-.2, f+.02, .02, .44, .33)], 10, .03)
    cabeza(b, (x+.52, f+.06, .97), .114, (.86, .5), True)
    melena(b, (x+.52, f+.06, .97), .114, (.86, .5))
    tramo(b, (x+.35, f, .9), (x+.46, f+.03, .92), .062, .058)
    tramo(b, (x+.32, f+.17, .82), (x+.52, f+.27, .5), .085, .085)
    tramo(b, (x+.52, f+.27, .5), (x+.6, f+.25, .16), .08, .06)
    tramo(b, (x+.5, f+.27, .46), (x+.46, f+.3, .2), .07, .03)
    mano(b, (x+.61, f+.25, .08), (.9, .1, -.25), (0, 1, 0), 1.1)
    tramo(b, (x+.32, f-.18, .82), (x+.56, f-.22, .92), .08, .066)
    tramo(b, (x+.56, f-.22, .92), (x+.65, f-.12, 1.08), .06, .046)
    mano(b, (x+.655, f-.11, 1.1), (.2, .7, .6), (1, 0, 0), 1.05)
    banda(b, [(x+.3, f+.13, .9), (x+.16, f+.2, .66), (x-.04, f+.22, .48), (x-.2, f+.2, .42)], .09)
    tramo(b, (x+.1, f+.18, .5), (x+.18, f+.32, .04), .05, .06)
    tramo(b, (x-.04, f+.22, .42), (x-.06, f+.35, .04), .05, .06)
    tramo(b, (x-.55, f+.1, .06), (x-.76, f+.12, .05), .06, .045)
