"""Carrocería de una sola piel: una malla de control, los huecos recortados y las juntas encima.

La malla de control es una cuadrícula. Las columnas dan la vuelta al carro desde el centro de la trompa hasta el
centro de la cola; las filas suben desde el estribo hasta el medio del techo pasando por capó y parabrisas. Al ser
una sola superficie no hay costuras que cerrar: las ventanas, las farolas y los pasos de rueda se recortan, y las
juntas de puertas y capó son una cinta con sus dos cantos.
"""
import math

import bmesh
import bpy
from mathutils import Vector

from taller_blender import (
    MATE, PROPIA, Guia, V, catmull_rom_2d, cordon, de_V, malla_cuadricula, punto_en_poligono, subdividir_borde,
)


class Piel:
    """Media carrocería (x >= 0). `guia` es la superficie entera, para proyectar y copiar normales."""

    tramo = 0.03  # largo de cada paso al recortar; un bus de lados rectos aguanta más

    def __init__(self, filas, pliegue_fila=None, pliegue_columna=None, nivel=3, relieve=None):
        """`filas[i][j]` en metros. Los pliegues reciben (fila, columna) y devuelven el filo de la arista que sale de ahí."""
        bm = bmesh.new()
        ni, nj = len(filas), len(filas[0])
        g = [[bm.verts.new(V(*filas[i][j])) for j in range(nj)] for i in range(ni)]
        for i in range(ni - 1):
            for j in range(nj - 1):
                bm.faces.new((g[i][j], g[i][j + 1], g[i + 1][j + 1], g[i + 1][j]))
        capa = bm.edges.layers.float.new('crease_edge')
        for i in range(ni):
            for j in range(nj):
                if pliegue_fila and j < nj - 1:
                    bm.edges.get((g[i][j], g[i][j + 1]))[capa] = pliegue_fila(i, j)
                if pliegue_columna and i < ni - 1:
                    bm.edges.get((g[i][j], g[i + 1][j]))[capa] = pliegue_columna(i, j)
        me = bpy.data.meshes.new('_piel')
        bm.to_mesh(me)
        bm.free()
        obj = bpy.data.objects.new('_piel', me)
        bpy.context.collection.objects.link(obj)
        esp = obj.modifiers.new('Mirror', 'MIRROR')
        esp.use_axis = (True, False, False)
        esp.use_clip = True
        esp.merge_threshold = 0.0008
        sub = obj.modifiers.new('Subsurf', 'SUBSURF')
        sub.levels = sub.render_levels = nivel
        sub.use_creases = True
        # Sin esto el filo del estribo se encoge hacia adentro.
        sub.boundary_smooth = 'PRESERVE_CORNERS'
        fino = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.meshes.remove(me)
        bm = bmesh.new()
        bm.from_mesh(fino)
        bpy.data.meshes.remove(fino)
        bm.normal_update()
        # La trompa mira hacia -z: si la normal de adelante apunta hacia adentro, se voltea todo.
        frente = min(bm.faces, key=lambda f: (f.calc_center_median() - V(0, 0.45, 0)).length)
        if de_V(frente.normal)[2] > 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
            bm.normal_update()
        if relieve:
            mover = [(v, V(*relieve(de_V(v.co), de_V(v.normal)))) for v in bm.verts]
            for v, d in mover:
                v.co = v.co + d
            bm.normal_update()
        entera = bpy.data.meshes.new('_guia')
        tri = bm.copy()
        bmesh.ops.triangulate(tri, faces=tri.faces)
        for f in tri.faces:
            f.smooth = True
        tri.to_mesh(entera)
        tri.free()
        self.guia = Guia(entera)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().x < 0], context='FACES')
        self.bm = bm

    # -- Recortes ------------------------------------------------------------------------------------------------

    def recortar(self, carta, contorno, zona=0):
        """Corta la piel por `contorno` y quita lo de adentro, o lo marca con el número de `zona`. Devuelve el borde como [(punto, normal)]."""
        bm = self.bm
        fino = subdividir_borde(list(contorno), self.tramo)
        us, vs = [p[0] for p in fino], [p[1] for p in fino]
        caja = (min(us) - 0.06, max(us) + 0.06, min(vs) - 0.06, max(vs) + 0.06)

        def cae(f):
            p = de_V(f.calc_center_median())
            if not carta.vale(p, de_V(f.normal)):
                return None
            u, v = carta.plano(p)
            return (u, v) if caja[0] < u < caja[1] and caja[2] < v < caja[3] else None

        caras = {f for f in bm.faces if cae(f)}
        borde = [carta.punto(u, v) for u, v in fino]
        for i in range(len(borde)):
            (pa, na), (pb, nb) = borde[i], borde[(i + 1) % len(borde)]
            if min(pa[0], pb[0]) < -0.03 and max(pa[0], pb[0]) < 0.0:
                continue
            a, b = V(*pa), V(*pb)
            eje = b - a
            if eje.length < 1e-6:
                continue
            medio, alcance = (a + b) * 0.5, eje.length * 0.5
            cerca = [f for f in caras if (f.calc_center_median() - medio).length < alcance + math.sqrt(f.calc_area()) * 1.6 + 0.004]
            if not cerca:
                continue
            geom = set(cerca)
            for f in cerca:
                geom.update(f.edges)
                geom.update(f.verts)
            corte = eje.cross((V(*na) + V(*nb)).normalized())
            r = bmesh.ops.bisect_plane(bm, geom=list(geom), dist=2e-5, plane_co=a, plane_no=corte.normalized())
            caras.update(e for e in r['geom'] if isinstance(e, bmesh.types.BMFace))
            caras = {f for f in caras if f.is_valid}
        dentro = []
        for f in caras:
            q = cae(f)
            if q and punto_en_poligono(q[0], q[1], fino):
                dentro.append(f)
        if zona:
            for f in dentro:
                f.material_index = zona
        else:
            bmesh.ops.delete(bm, geom=dentro, context='FACES')
        return borde

    def exportar(self, malla, color, fin=PROPIA, zonas=()):
        """Pasa la piel recortada a la malla del juego, con las normales de la superficie entera. `zonas`: (acabado, color) de cada zona marcada."""
        bmesh.ops.triangulate(self.bm, faces=self.bm.faces)
        self.bm.verts.ensure_lookup_table()
        orden = {v: k for k, v in enumerate(self.bm.verts)}
        verts = [de_V(v.co) for v in self.bm.verts]
        nors = [self.guia.cerca(p)[1] for p in verts]
        for k, (acabado, tono) in enumerate([(fin, color), *zonas]):
            tris = [tuple(orden[v] for v in f.verts) for f in self.bm.faces if f.material_index == k]
            usados = sorted({v for tri in tris for v in tri})
            nuevo = {v: q for q, v in enumerate(usados)}
            malla.agregar_tris([verts[v] for v in usados], [nors[v] for v in usados], [tuple(nuevo[v] for v in tri) for tri in tris], acabado, tono, espejo=True)


class Carta:
    """Coordenadas planas sobre una zona de la piel: `punto(u, v)` sube a la superficie y `plano(p)` devuelve (u, v)."""

    def __init__(self, punto, plano, vale):
        self.punto, self.plano, self.vale = punto, plano, vale


def cartas(guia, *, eje_frente=0.62, eje_atras=2.98, radio=0.72, cintura=1.02):
    """Costado (z, y); esquina de adelante y de atrás (arco, y); parabrisas y luneta (x, y); por encima (x, z)."""

    def cilindro(cz, lado):
        def punto(s, y):
            a = s / radio
            dx, dz = math.sin(a), lado * math.cos(a)
            r = guia.rayo((dx * 2.4, y, cz + dz * 2.4), (-dx, 0.0, -dz), 3.2)
            return r if r else guia.cerca((dx * 0.7, y, cz + dz * 0.7))

        def plano(p):
            return (math.atan2(p[0], lado * (p[2] - cz)) * radio, p[1])

        return Carta(punto, plano, lambda p, n: lado * (p[2] - cz) > -0.02 and p[1] < cintura and n[1] < 0.93)

    def recto(lado, limite):
        def punto(x, y):
            r = guia.rayo((x, y, -0.6 if lado < 0 else eje_atras + 1.6), (0.0, 0.0, float(-lado)), 3.2)
            return r if r else guia.cerca((x, y, limite))
        return punto

    return {
        'lado': Carta(lambda z, y: guia.lado(z, y, 1.0), lambda p: (p[2], p[1]), lambda p, n: p[0] > 0.4 and n[0] > 0.2),
        'frente': cilindro(eje_frente, -1),
        'atras': cilindro(eje_atras, 1),
        'parabrisas': Carta(recto(-1, eje_frente + 0.58), lambda p: (p[0], p[1]), lambda p, n: p[2] < eje_frente + 1.25 and p[1] > cintura - 0.08 and n[2] < -0.12),
        'luneta': Carta(recto(1, eje_atras + 0.32), lambda p: (p[0], p[1]), lambda p, n: p[2] > eje_atras - 0.5 and n[2] > 0.25),
        'encima': Carta(guia.arriba, lambda p: (p[0], p[2]), lambda p, n: n[1] > 0.3),
    }


def curva_en_piel(guia, puntos, tramo=0.016):
    """Curva suave por puntos 3D aproximados, pegada a la superficie. Devuelve [(punto, normal)]."""
    m = len(puntos)
    at = lambda i: puntos[max(0, min(m - 1, i))]
    salida = []
    for i in range(m - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        n = max(1, int(math.ceil(math.dist(b, c) / tramo)))
        for k in range(n + (1 if i == m - 2 else 0)):
            t = k / n
            p = tuple(0.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in range(3))
            salida.append(guia.cerca(p))
    return salida


def curva_en_carta(carta, puntos, suave=True, tramo=0.016):
    """Igual, pero con los puntos dados en una carta."""
    pts = catmull_rom_2d(puntos, 10) if suave else list(puntos)
    salida = []
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(math.ceil(math.dist(a, b) / tramo)))
        for k in range(n):
            salida.append(carta.punto(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n))
    salida.append(carta.punto(*pts[-1]))
    return salida


def junta(malla, curva, color, ancho=0.0046, canto=0.0032, cerrada=False, espejo=True, fin=PROPIA):
    """Ranura entre dos latas: fondo oscuro y, a cada lado, un canto que se voltea hacia adentro y coge la luz."""
    pts = [Vector(p) for p, _ in curva]
    nor = [Vector(n).normalized() for _, n in curva]
    n = len(pts)
    izq, der = [], []
    for i in range(n):
        a = pts[(i - 1) % n] if cerrada or i else pts[i]
        b = pts[(i + 1) % n] if cerrada or i < n - 1 else pts[i]
        lado = (b - a).cross(nor[i])
        lado = lado.normalized() if lado.length > 1e-7 else Vector((1, 0, 0))
        izq.append(-lado)
        der.append(lado)
    sigue = list(range(n)) + ([0] if cerrada else [])

    def tira(u0, h0, u1, h1, gira0, gira1, que, tono, para):
        gp, gn = [], []
        for i in sigue:
            gp.append([tuple(pts[i] + para[i] * u0 + nor[i] * h0), tuple(pts[i] + para[i] * u1 + nor[i] * h1)])
            gn.append([tuple((nor[i] - para[i] * gira0).normalized()), tuple((nor[i] - para[i] * gira1).normalized())])
        malla_cuadricula(malla, gp, gn, que, tono, espejo=espejo)

    m = ancho * 0.5
    tira(-m, 0.0010, m, 0.0010, 0.0, 0.0, MATE, '#070708', der)
    for para in (izq, der):
        tira(m, 0.0014, m + canto, 0.0002, 0.85, 0.05, fin, color, para)


def pestana(malla, borde, hondo, fin, color, espejo=True, cerrado=True):
    """Pared que entra desde el borde de un recorte y mira hacia el hueco: le da espesor a la lata y fondo a la farola."""
    gp, gn = [], []
    n = len(borde)
    centro = sum((Vector(p) for p, _ in borde), Vector((0, 0, 0))) / n
    for i in list(range(n)) + ([0] if cerrado else []):
        p, nr = Vector(borde[i][0]), Vector(borde[i][1]).normalized()
        a = Vector(borde[(i - 1) % n][0]) if cerrado or i else p
        b = Vector(borde[(i + 1) % n][0]) if cerrado or i < n - 1 else p
        hueco = (b - a).cross(nr)
        hueco = hueco.normalized() if hueco.length > 1e-7 else nr
        if hueco.dot(centro - p) < 0:
            hueco = -hueco
        gp.append([tuple(p), tuple(p - nr * hondo)])
        gn.append([tuple(hueco), tuple(hueco)])
    malla_cuadricula(malla, gp, gn, fin, color, espejo=espejo)


def marco(malla, borde, perfil, fin, color, hundir=0.0, espejo=True, cerrado=True, clavar=0.0):
    """Empaque o bocel que sigue una curva de la piel. `clavar` mete las dos puntas en la lata para que no queden cortadas a serrucho."""
    if clavar and not cerrado:
        (a, na), (b, nb) = borde[0], borde[-1]
        borde = [(tuple(a[k] - na[k] * clavar for k in range(3)), na)] + [(tuple(Vector(a).lerp(Vector(borde[1][0]), 0.45)), na)] + list(borde[1:-1]) + [(tuple(Vector(b).lerp(Vector(borde[-2][0]), 0.45)), nb), (tuple(b[k] - nb[k] * clavar for k in range(3)), nb)]
    cordon(malla, [tuple(p[k] - n[k] * hundir for k in range(3)) for p, n in borde], [n for _, n in borde], perfil, fin, color,
           cerrado=cerrado, espejo=espejo)
