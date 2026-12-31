"""Taller de vehículos en Blender 5.3: superficies de clase A, paneles con ranuras parejas, empaques, luces y rines.

Todas las coordenadas de diseño van en metros del juego:
  x: derecha del conductor (+x pasajero, -x conductor)
  y: arriba desde el piso (0 en la huella de la llanta)
  z: hacia atrás desde la punta del bómper delantero (0 en la trompa, L en la cola)

En Blender se transforman con una rotación pura (det = +1): (x, y, z) -> (x, -z, y).
"""
import math
import struct
import bpy
import bmesh
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

MATE = 0
PINTURA = 1
VIDRIO = 2
FAROLA = 3
STOP = 4
METAL = 5
LED = 6
PLASTICO = 7
DIRECCIONAL = 8
SALON = 9
PROPIA = 10
CAUCHO = 11
FUELLE = 12
LENTE = 13


def V(x, y, z):
    """Car (x right, y up, z back) -> Blender (x, -z, y), right-handed."""
    return Vector((float(x), float(-z), float(y)))


def de_V(v):
    """Blender (bx, by, bz) -> Car (x, y, z)."""
    return (float(v.x), float(v.z), float(-v.y))


def hexa(c):
    if isinstance(c, (tuple, list)):
        return (float(c[0]), float(c[1]), float(c[2]))
    n = int(c.lstrip('#'), 16)
    return (((n >> 16) & 255) / 255.0, ((n >> 8) & 255) / 255.0, (n & 255) / 255.0)


def clamp(v, a=0.0, b=1.0):
    return a if v < a else (b if v > b else v)


def paso(a, b, v):
    if abs(b - a) < 1e-9:
        return 1.0 if v >= b else 0.0
    t = clamp((v - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def mezcla(a, b, t):
    return a + (b - a) * t


def catmull_rom_2d(pts, n_seg=8, cerrada=False):
    """Curva suave Catmull-Rom 2D pasando por los puntos de control."""
    m = len(pts)
    if m < 2:
        return list(pts)
    at = lambda i: pts[i % m] if cerrada else pts[max(0, min(m - 1, i))]
    out = []
    cuenta = m if cerrada else m - 1
    for i in range(cuenta):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        for k in range(n_seg):
            t = k / n_seg
            t2, t3 = t * t, t * t * t
            u = 0.5 * (2 * b[0] + (c[0] - a[0]) * t + (2 * a[0] - 5 * b[0] + 4 * c[0] - d[0]) * t2 + (3 * b[0] - a[0] - 3 * c[0] + d[0]) * t3)
            v = 0.5 * (2 * b[1] + (c[1] - a[1]) * t + (2 * a[1] - 5 * b[1] + 4 * c[1] - d[1]) * t2 + (3 * b[1] - a[1] - 3 * c[1] + d[1]) * t3)
            out.append((u, v))
    if not cerrada:
        out.append(tuple(pts[-1]))
    return out


def contorno_2d(pts, segs_esq=5):
    """Polígono cerrado con esquinas redondeadas: [(u, v, radio?), ...]."""
    m = len(pts)
    out = []
    for i, item in enumerate(pts):
        u, v = item[0], item[1]
        r = item[2] if len(item) > 2 else 0.0
        if r <= 1e-6:
            out.append((u, v))
            continue
        pa, pb = pts[(i - 1) % m], pts[(i + 1) % m]
        da = math.hypot(pa[0] - u, pa[1] - v)
        db = math.hypot(pb[0] - u, pb[1] - v)
        k = min(r, da * 0.48, db * 0.48)
        if k <= 1e-6:
            out.append((u, v))
            continue
        ax, ay = u + (pa[0] - u) / da * k, v + (pa[1] - v) / da * k
        bx, by = u + (pb[0] - u) / db * k, v + (pb[1] - v) / db * k
        for q in range(segs_esq + 1):
            t = q / segs_esq
            s = 1.0 - t
            out.append((s * s * ax + 2 * s * t * u + t * t * bx, s * s * ay + 2 * s * t * v + t * t * by))
    return out


def remuestrear_curva(pts, n, cerrada=False):
    """Remuestrea una polilínea 2D o 3D a `n` puntos uniformes por longitud de arco."""
    if len(pts) < 2:
        return list(pts)
    seq = list(pts) + ([pts[0]] if cerrada else [])
    acum = [0.0]
    for a, b in zip(seq, seq[1:]):
        acum.append(acum[-1] + math.sqrt(sum((bi - ai) ** 2 for ai, bi in zip(a, b))))
    total = acum[-1]
    if total < 1e-9:
        return [pts[0]] * n
    out = []
    pasos = n if cerrada else n - 1
    j = 0
    for i in range(n):
        d = (i / max(1, pasos)) * total
        while j + 1 < len(acum) - 1 and acum[j + 1] < d:
            j += 1
        span = acum[j + 1] - acum[j]
        t = (d - acum[j]) / span if span > 1e-12 else 0.0
        out.append(tuple(seq[j][k] + (seq[j + 1][k] - seq[j][k]) * t for k in range(len(pts[0]))))
    return out


def punto_en_poligono(u, v, poly):
    dentro = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        ui, vi = poly[i]
        uj, vj = poly[j]
        if ((vi > v) != (vj > v)) and (u < (uj - ui) * (v - vi) / (vj - vi + 1e-15) + ui):
            dentro = not dentro
        j = i
    return dentro


def distancia_a_poligono(u, v, poly):
    """Distancia con signo al polígono cerrado: negativa adentro, positiva afuera."""
    mejor = 1e18
    n = len(poly)
    for i in range(n):
        ax, ay = poly[i]
        bx, by = poly[(i + 1) % n]
        ex, ey = bx - ax, by - ay
        l2 = ex * ex + ey * ey
        t = clamp(((u - ax) * ex + (v - ay) * ey) / (l2 if l2 > 1e-15 else 1.0))
        dx, dy = u - (ax + ex * t), v - (ay + ey * t)
        d2 = dx * dx + dy * dy
        if d2 < mejor:
            mejor = d2
    d = math.sqrt(mejor)
    return -d if punto_en_poligono(u, v, poly) else d


def suavizar_borde_2d(pts, iters=1, cerrada=True):
    """Suaviza suavemente puntos 2D sin encoger el contorno (Taubin)."""
    p = list(pts)
    n = len(p)
    if n < 4:
        return p
    for _ in range(iters):
        for lam in (0.33, -0.34):
            q = list(p)
            for i in range(n):
                if not cerrada and (i == 0 or i == n - 1):
                    continue
                a, b, c = p[(i - 1) % n], p[i], p[(i + 1) % n]
                q[i] = (b[0] + lam * (0.5 * (a[0] + c[0]) - b[0]), b[1] + lam * (0.5 * (a[1] + c[1]) - b[1]))
            p = q
    return p


class Malla:
    """Acumulador de geometría en coordenadas del juego (x, y, z) con normales y acabado por vértice."""

    def __init__(self):
        self.pos = []
        self.nor = []
        self.col = []
        self.fin = []
        self.idx = []

    def _color(self, color, x, y, z, nx, ny, nz):
        if callable(color):
            return color(x, y, z, nx, ny, nz)
        return color

    def agregar_tris(self, verts, normals, tris, fin, color='#ffffff', espejo=False):
        """Agrega vértices y triángulos en coordenadas del juego (x, y, z)."""
        c_val = color if callable(color) else hexa(color)
        for s in (1.0, -1.0) if espejo else (1.0,):
            base = len(self.pos) // 3
            for (x, y, z), (nx, ny, nz) in zip(verts, normals):
                px, py, pz = x * s, y, z
                qx, qy, qz = nx * s, ny, nz
                l = math.sqrt(qx * qx + qy * qy + qz * qz) or 1.0
                qx, qy, qz = qx / l, qy / l, qz / l
                cr, cg, cb = self._color(c_val, px, py, pz, qx, qy, qz)
                self.pos.extend((px, py, pz))
                self.nor.extend((qx, qy, qz))
                self.col.extend((clamp(cr), clamp(cg), clamp(cb)))
                self.fin.append(fin)
            if s > 0:
                for a, b, c in tris:
                    self.idx.extend((base + a, base + b, base + c))
            else:
                for a, b, c in tris:
                    self.idx.extend((base + a, base + c, base + b))

    def agregar_bmesh(self, bm, fin, color='#ffffff', espejo=False, angulo_suave=36.0, libre=True):
        """Convierte un bmesh (en coordenadas Blender) y lo suma con normales divididas por aristas vivas."""
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        rad = math.radians(angulo_suave)
        for f in bm.faces:
            f.smooth = angulo_suave > 0
        for e in bm.edges:
            if len(e.link_faces) == 2:
                e.smooth = e.calc_face_angle(0.0) < rad
            else:
                e.smooth = False
        me = bpy.data.meshes.new('_tmp_m')
        bm.to_mesh(me)
        if libre:
            bm.free()
        cn = me.corner_normals
        verts_me = me.vertices
        c_val = color if callable(color) else hexa(color)
        for s in (1.0, -1.0) if espejo else (1.0,):
            vmap = {}
            for poly in me.polygons:
                if len(poly.loop_indices) != 3:
                    continue
                tri = []
                for li in poly.loop_indices:
                    vi = me.loops[li].vertex_index
                    co = verts_me[vi].co
                    n_bl = cn[li].vector
                    px, py, pz = co.x * s, co.z, -co.y
                    nx, ny, nz = n_bl.x * s, n_bl.z, -n_bl.y
                    l = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
                    nx, ny, nz = nx / l, ny / l, nz / l
                    key = (vi, round(nx * 50), round(ny * 50), round(nz * 50))
                    idx_out = vmap.get(key)
                    if idx_out is None:
                        idx_out = len(self.pos) // 3
                        vmap[key] = idx_out
                        cr, cg, cb = self._color(c_val, px, py, pz, nx, ny, nz)
                        self.pos.extend((px, py, pz))
                        self.nor.extend((nx, ny, nz))
                        self.col.extend((clamp(cr), clamp(cg), clamp(cb)))
                        self.fin.append(fin)
                    tri.append(idx_out)
                if s > 0:
                    self.idx.extend((tri[0], tri[1], tri[2]))
                else:
                    self.idx.extend((tri[0], tri[2], tri[1]))
        bpy.data.meshes.remove(me)


class Guia:
    """Superficie maestra de clase A (Catmull-Clark Subsurf) para proyectar paneles y copiar normales continuas."""

    def __init__(self, me):
        self.me = me
        self.verts = [v.co.copy() for v in me.vertices]
        self.v_normals = [v.normal.copy() for v in me.vertices]
        self.polys = [tuple(p.vertices) for p in me.polygons]
        self.bvh = BVHTree.FromPolygons(self.verts, self.polys)

    def _interp_normal(self, loc, poly_idx, fallback):
        ids = self.polys[poly_idx]
        v0, v1, v2 = self.verts[ids[0]], self.verts[ids[1]], self.verts[ids[2]]
        e0, e1, e2 = v1 - v0, v2 - v0, loc - v0
        d00 = e0.dot(e0)
        d01 = e0.dot(e1)
        d11 = e1.dot(e1)
        d20 = e2.dot(e0)
        d21 = e2.dot(e1)
        denom = d00 * d11 - d01 * d01
        if abs(denom) < 1e-12:
            return fallback.normalized()
        v = (d11 * d20 - d01 * d21) / denom
        w = (d00 * d21 - d01 * d20) / denom
        u = 1.0 - v - w
        n = self.v_normals[ids[0]] * u + self.v_normals[ids[1]] * v + self.v_normals[ids[2]] * w
        return n.normalized() if n.length > 1e-6 else fallback.normalized()

    def cerca(self, p_car):
        """Punto más cercano y normal suave interpolada en coordenadas del juego."""
        loc, fn, idx, _ = self.bvh.find_nearest(V(*p_car))
        if loc is None:
            return (p_car, (0.0, 1.0, 0.0))
        n = self._interp_normal(loc, idx, fn)
        return (de_V(loc), de_V(n))

    def rayo(self, origen_car, dir_car, max_dist=5.0):
        """Lanza un rayo contra la guía; devuelve (punto, normal_suave) en coordenadas del juego o None."""
        o = V(*origen_car)
        d = V(*dir_car).normalized()
        loc, fn, idx, _ = self.bvh.ray_cast(o, d, max_dist)
        if loc is None:
            return None
        n = self._interp_normal(loc, idx, fn)
        return (de_V(loc), de_V(n))

    def lado(self, z, y, signo=1.0):
        """Proyecta desde fuera hacia adentro en ±X sobre el costado."""
        r = self.rayo((signo * 2.0, y, z), (-signo, 0.0, 0.0), 3.0)
        if r is not None:
            return r
        return self.cerca((signo * 0.72, y, z))

    def arriba(self, x, z):
        r = self.rayo((x, 4.0, z), (0.0, -1.0, 0.0), 5.0)
        if r is not None:
            return r
        return self.cerca((x, 1.2, z))

    def frente(self, x, y, z_desde=-1.0):
        r = self.rayo((x, y, z_desde), (0.0, 0.0, 1.0), 3.0)
        if r is not None:
            return r
        return self.cerca((x, y, 0.1))

    def atras(self, x, y, z_desde=4.8):
        r = self.rayo((x, y, z_desde), (0.0, 0.0, -1.0), 3.0)
        if r is not None:
            return r
        return self.cerca((x, y, 3.45))

    def liberar(self):
        bpy.data.meshes.remove(self.me)


def construir_guia_loft(estaciones, creases_u=(), creases_v=(), subsurf=3, espejo=True, desplazamiento=None):
    """Construye una Guia a partir de una malla estructurada de estaciones [fila_i][col_j] en coords del juego.

    `creases_u`: dict {col_index: peso} para aristas longitudinales (a lo largo de las estaciones).
    `creases_v`: dict {row_index: peso} para aristas transversales (a lo largo de una estación).
    `desplazamiento`: función opcional fn(x, y, z, nx, ny, nz) -> (dx, dy, dz) aplicada tras Subsurf.
    """
    bm = bmesh.new()
    ni = len(estaciones)
    nj = len(estaciones[0])
    grid = [[bm.verts.new(V(*estaciones[i][j])) for j in range(nj)] for i in range(ni)]
    for i in range(ni - 1):
        for j in range(nj - 1):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    cl = bm.edges.layers.float.new('crease_edge')
    for i in range(ni):
        for j in range(nj):
            if j in creases_u and i < ni - 1:
                e = bm.edges.get((grid[i][j], grid[i + 1][j]))
                if e:
                    e[cl] = creases_u[j]
            if i in creases_v and j < nj - 1:
                e = bm.edges.get((grid[i][j], grid[i][j + 1]))
                if e:
                    e[cl] = creases_v[i]
    me = bpy.data.meshes.new('_guia_raw')
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new('_guia_obj', me)
    bpy.context.collection.objects.link(obj)
    if espejo:
        m_mir = obj.modifiers.new('Mirror', 'MIRROR')
        m_mir.use_axis = (True, False, False)
        m_mir.use_clip = True
        m_mir.merge_threshold = 0.0008
    if subsurf > 0:
        m_sub = obj.modifiers.new('Subsurf', 'SUBSURF')
        m_sub.levels = subsurf
        m_sub.render_levels = subsurf
        m_sub.use_creases = True
    deps = bpy.context.evaluated_depsgraph_get()
    obj_eval = obj.evaluated_get(deps)
    me_eval = bpy.data.meshes.new_from_object(obj_eval)
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.meshes.remove(me)
    # Triangula y opcionalmente aplica relieves exactos (p. ej. pasos de rueda)
    bm2 = bmesh.new()
    bm2.from_mesh(me_eval)
    bmesh.ops.recalc_face_normals(bm2, faces=bm2.faces)
    if desplazamiento is not None:
        bm2.normal_update()
        desp = []
        for v in bm2.verts:
            cx, cy, cz = de_V(v.co)
            nx, ny, nz = de_V(v.normal)
            dx, dy, dz = desplazamiento(cx, cy, cz, nx, ny, nz)
            desp.append((v, V(cx + dx, cy + dy, cz + dz)))
        for v, co_n in desp:
            v.co = co_n
        bm2.normal_update()
    bmesh.ops.triangulate(bm2, faces=bm2.faces)
    for f in bm2.faces:
        f.smooth = True
    me_fin = bpy.data.meshes.new('_guia_fin')
    bm2.to_mesh(me_fin)
    bm2.free()
    bpy.data.meshes.remove(me_eval)
    return Guia(me_fin)


def offset_poligono(poly, dist):
    """Desplaza un polígono 2D cerrado hacia adentro (`dist > 0`) o hacia afuera (`dist < 0`)."""
    n = len(poly)
    area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    s_ccw = 1.0 if area >= 0 else -1.0
    out = []
    for i in range(n):
        a, b, c = poly[(i - 1) % n], poly[i], poly[(i + 1) % n]
        e1 = (b[0] - a[0], b[1] - a[1])
        e2 = (c[0] - b[0], c[1] - b[1])
        l1 = math.hypot(*e1) or 1.0
        l2 = math.hypot(*e2) or 1.0
        n1 = (-e1[1] / l1 * s_ccw, e1[0] / l1 * s_ccw)
        n2 = (-e2[1] / l2 * s_ccw, e2[0] / l2 * s_ccw)
        nx, ny = n1[0] + n2[0], n1[1] + n2[1]
        nl = math.hypot(nx, ny)
        if nl < 1e-6:
            nx, ny = n1
        else:
            nx, ny = nx / nl, ny / nl
            cos_h = max(0.5, nx * n1[0] + ny * n1[1])
            nx, ny = nx / cos_h, ny / cos_h
        out.append((b[0] + nx * dist, b[1] + ny * dist))
    return out


def subdividir_borde(poly, max_len=0.028):
    """Subdivide las aristas largas de un polígono cerrado para que sigan la curvatura 3D sin pliegues."""
    out = []
    n = len(poly)
    for i in range(n):
        a = poly[i]
        b = poly[(i + 1) % n]
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        pasos = max(1, int(math.ceil(d / max_len)))
        for k in range(pasos):
            t = k / pasos
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def recortar_poligono_y(poly, y0, y1):
    """Recorta un polígono 2D cerrado a la banda horizontal y0 <= y <= y1 (Sutherland-Hodgman)."""
    def clip_half(pts, keep_fn, y_cut):
        if not pts:
            return []
        out = []
        n = len(pts)
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]
            ka, kb = keep_fn(a[1]), keep_fn(b[1])
            if ka:
                out.append(a)
            if ka != kb:
                dy = b[1] - a[1]
                t = (y_cut - a[1]) / dy if abs(dy) > 1e-12 else 0.0
                out.append((a[0] + (b[0] - a[0]) * t, y_cut))
        return out

    p = clip_half(list(poly), lambda y: y >= y0, y0)
    p = clip_half(p, lambda y: y <= y1, y1)
    # Limpia vértices repetidos muy cercanos
    limpio = []
    for pt in p:
        if not limpio or math.hypot(pt[0] - limpio[-1][0], pt[1] - limpio[-1][1]) > 1e-4:
            limpio.append(pt)
    if len(limpio) > 2 and math.hypot(limpio[0][0] - limpio[-1][0], limpio[0][1] - limpio[-1][1]) <= 1e-4:
        limpio.pop()
    return limpio


def panel_2d_sobre_guia(malla, eval_uv, borde_ext, huecos=(), paso_uv=0.04, fin=PROPIA, color='#ffffff', espejo=True,
                        hem_inset=0.0022, hem_rad=0.0022, flange_hondo=0.009, flange_color='#09090b', flange_fin=MATE,
                        flip_winding=False, offset_n=0.0, volver_borde=True):
    """Genera un panel limpio desde un polígono 2D (con huecos opcionales) proyectado sobre `eval_uv(u, v) -> (pos, nor)`.

    Subdivide bordes largos, usa triangulación con restricciones (`delaunay_2d_cdt`) para bordes 100% nítidos sin dientes,
    copia las normales continuas de la guía y agrega un bisel de canto real + pestaña oscura interior para juntas parejas de 4–5 mm.
    """
    max_edge = min(paso_uv * 0.85, 0.028)
    ext = offset_poligono(borde_ext, hem_inset) if hem_inset > 0 else list(borde_ext)
    ext = subdividir_borde(ext, max_edge)
    hol = [subdividir_borde(list(h), max_edge) for h in huecos]

    # 2. Muestrea puntos interiores regulares en (u, v) alejados del borde al menos 0.55 * paso_uv
    us = [p[0] for p in ext]
    vs = [p[1] for p in ext]
    u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)
    nu = max(2, int((u1 - u0) / paso_uv))
    nv = max(2, int((v1 - v0) / paso_uv))
    interiores = []
    margen = paso_uv * 0.42
    for iu in range(1, nu):
        u = u0 + (u1 - u0) * (iu / nu)
        for iv in range(1, nv):
            v = v0 + (v1 - v0) * (iv / nv)
            if distancia_a_poligono(u, v, ext) < -margen:
                if all(distancia_a_poligono(u, v, h) > margen for h in hol):
                    interiores.append((u, v))

    # 3. Triangulación 2D exacta con restricciones mediante mathutils.geometry.delaunay_2d_cdt
    from mathutils.geometry import delaunay_2d_cdt
    pts_2d = []
    edges_2d = []
    loop_ext_ids = []
    for p in ext:
        loop_ext_ids.append(len(pts_2d))
        pts_2d.append(Vector((p[0], p[1])))
    for i in range(len(loop_ext_ids)):
        edges_2d.append((loop_ext_ids[i], loop_ext_ids[(i + 1) % len(loop_ext_ids)]))
    hole_loops_ids = []
    for h in hol:
        ids = []
        for p in h:
            ids.append(len(pts_2d))
            pts_2d.append(Vector((p[0], p[1])))
        for i in range(len(ids)):
            edges_2d.append((ids[i], ids[(i + 1) % len(ids)]))
        hole_loops_ids.append(ids)
    for p in interiores:
        pts_2d.append(Vector((p[0], p[1])))

    res_v, res_e, res_f, _, _, _ = delaunay_2d_cdt(pts_2d, edges_2d, [], 0, 1e-5)
    # Filtra solo triángulos cuyo centroide está dentro del borde exterior y fuera de todos los huecos
    tris_2d = []
    for f in res_f:
        if len(f) != 3:
            continue
        cu = (res_v[f[0]].x + res_v[f[1]].x + res_v[f[2]].x) / 3.0
        cv = (res_v[f[0]].y + res_v[f[1]].y + res_v[f[2]].y) / 3.0
        if punto_en_poligono(cu, cv, ext) and not any(punto_en_poligono(cu, cv, h) for h in hol):
            tris_2d.append(tuple(f))

    # 4. Proyecta todos los vértices 2D a 3D y obtiene las normales continuas de la guía
    verts_3d = []
    nors_3d = []
    for p2 in res_v:
        pos, nor = eval_uv(p2.x, p2.y)
        if offset_n != 0.0:
            pos = (pos[0] + nor[0] * offset_n, pos[1] + nor[1] * offset_n, pos[2] + nor[2] * offset_n)
        verts_3d.append(pos)
        nors_3d.append(nor)

    # Verifica sentido de los triángulos contra la normal proyectada
    tris_ok = []
    for a, b, c in tris_2d:
        pa, pb, pc = Vector(verts_3d[a]), Vector(verts_3d[b]), Vector(verts_3d[c])
        fn = (pb - pa).cross(pc - pa)
        na = Vector(nors_3d[a]) + Vector(nors_3d[b]) + Vector(nors_3d[c])
        inv = (fn.dot(na) < 0) ^ flip_winding
        tris_ok.append((a, c, b) if inv else (a, b, c))

    malla.agregar_tris(verts_3d, nors_3d, tris_ok, fin, color, espejo=espejo)

    # 5. Pestaña de canto redondeada + fondo de ranura oscuro en bordes libres (exterior y huecos)
    if volver_borde and (hem_rad > 0 or flange_hondo > 0):
        # Detecta aristas de borde a partir de los triángulos filtrados (garantiza consistencia)
        conteo = {}
        for a, b, c in tris_ok:
            for u, v in ((a, b), (b, c), (c, a)):
                if (v, u) in conteo:
                    del conteo[(v, u)]
                else:
                    conteo[(u, v)] = True
        borde_edges = list(conteo.keys())
        # Para cada arista de borde (a -> b), genera un bisel corto redondeado en pintura + bajada oscura
        h_v, h_n, h_t = [], [], []
        f_v, f_n, f_t = [], [], []
        for a, b in borde_edges:
            pa, pb = Vector(verts_3d[a]), Vector(verts_3d[b])
            na, nb = Vector(nors_3d[a]), Vector(nors_3d[b])
            e = pb - pa
            if e.length < 1e-6:
                continue
            # En un triángulo (a, b, c) con normal afuera N, la dirección hacia AFUERA del borde (a -> b) es e × N
            out_a = e.cross(na)
            out_b = e.cross(nb)
            if out_a.length < 1e-6 or out_b.length < 1e-6:
                continue
            out_a.normalize()
            out_b.normalize()
            # Punta del bisel redondeado (sale 0.4*hem_rad hacia el borde y baja hem_rad hacia adentro)
            p1a = pa + out_a * (hem_rad * 0.45) - na * hem_rad
            p1b = pb + out_b * (hem_rad * 0.45) - nb * hem_rad
            n1a = (na * 0.45 + out_a * 0.89).normalized()
            n1b = (nb * 0.45 + out_b * 0.89).normalized()
            if hem_rad > 0:
                k = len(h_v)
                h_v.extend((tuple(pa), tuple(pb), tuple(p1b), tuple(p1a)))
                h_n.extend((tuple(na), tuple(nb), tuple(n1b), tuple(n1a)))
                h_t.extend(((k, k + 2, k + 1), (k, k + 3, k + 2)))
            if flange_hondo > 0:
                p2a = p1a - na * flange_hondo
                p2b = p1b - nb * flange_hondo
                k = len(f_v)
                f_v.extend((tuple(p1a), tuple(p1b), tuple(p2b), tuple(p2a)))
                f_n.extend((tuple(out_a), tuple(out_b), tuple(out_b), tuple(out_a)))
                f_t.extend(((k, k + 2, k + 1), (k, k + 3, k + 2)))
        if h_t:
            malla.agregar_tris(h_v, h_n, h_t, fin, color, espejo=espejo)
        if f_t:
            malla.agregar_tris(f_v, f_n, f_t, flange_fin, flange_color, espejo=espejo)
    return ext


def cordon(malla, puntos_3d, normales_3d, perfil, fin, color, cerrado=True, espejo=True, tapas=True):
    """Barre un perfil 2D [(transversal, salida_normal), ...] a lo largo de una curva 3D con normales de superficie."""
    n = len(puntos_3d)
    m = len(perfil)
    if n < 2 or m < 2:
        return
    # Normales del perfil 2D
    pnor = []
    for j in range(m):
        pa = perfil[(j - 1) % m]
        pb = perfil[(j + 1) % m]
        t = (pb[0] - pa[0], pb[1] - pa[1])
        l = math.hypot(*t) or 1.0
        # Normal exterior asumiendo perfil CCW
        pnor.append((t[1] / l, -t[0] / l))

    verts, nors, tris = [], [], []
    for i in range(n):
        p = Vector(puntos_3d[i])
        nor = Vector(normales_3d[i]).normalized()
        pa = Vector(puntos_3d[(i - 1) % n]) if cerrado or i > 0 else p
        pb = Vector(puntos_3d[(i + 1) % n]) if cerrado or i < n - 1 else p
        tang = pb - pa
        if tang.length < 1e-7:
            tang = Vector((0, 0, 1))
        else:
            tang.normalize()
        # Vector transversal sobre la superficie
        lado = tang.cross(nor)
        if lado.length < 1e-6:
            lado = Vector((1, 0, 0))
        else:
            lado.normalize()
        for j, (u, v) in enumerate(perfil):
            q = p + lado * u + nor * v
            nu, nv = pnor[j]
            qn = (lado * nu + nor * nv).normalized()
            verts.append(tuple(q))
            nors.append(tuple(qn))

    tramos = n if cerrado else n - 1
    for i in range(tramos):
        i2 = (i + 1) % n
        for j in range(m):
            j2 = (j + 1) % m
            a, b = i * m + j, i * m + j2
            c, d = i2 * m + j2, i2 * m + j
            # Orientación verificada en el primer segmento
            pa, pb, pc = Vector(verts[a]), Vector(verts[b]), Vector(verts[c])
            fn = (pb - pa).cross(pc - pa)
            nv = Vector(nors[a]) + Vector(nors[b]) + Vector(nors[c])
            if fn.dot(nv) >= 0:
                tris.extend(((a, b, c), (a, c, d)))
            else:
                tris.extend(((a, c, b), (a, d, c)))

    if tapas and not cerrado and m >= 3:
        for extremo, inv in ((0, True), (n - 1, False)):
            p0 = Vector(puntos_3d[extremo])
            pa = Vector(puntos_3d[1]) if extremo == 0 else Vector(puntos_3d[-2])
            tcap = (p0 - pa).normalized()
            base = len(verts)
            cx = sum(verts[extremo * m + j][0] for j in range(m)) / m
            cy = sum(verts[extremo * m + j][1] for j in range(m)) / m
            cz = sum(verts[extremo * m + j][2] for j in range(m)) / m
            verts.append((cx, cy, cz))
            nors.append(tuple(tcap))
            for j in range(m):
                verts.append(verts[extremo * m + j])
                nors.append(tuple(tcap))
            for j in range(m):
                j2 = (j + 1) % m
                v0, v1, v2 = base, base + 1 + j, base + 1 + j2
                pa_, pb_, pc_ = Vector(verts[v0]), Vector(verts[v1]), Vector(verts[v2])
                if (pb_ - pa_).cross(pc_ - pa_).dot(tcap) >= 0:
                    tris.append((v0, v1, v2))
                else:
                    tris.append((v0, v2, v1))

    malla.agregar_tris(verts, nors, tris, fin, color, espejo=espejo)


def perfil_redondo(w, h, n=8, base_v=0.0):
    """Perfil ovalado/empaque en 2D [(transversal, salida)], CCW."""
    out = []
    for i in range(n):
        a = (i / n) * math.tau
        out.append((math.cos(a) * w * 0.5, base_v + math.sin(a) * h * 0.5))
    return out


def perfil_cinta(w, h_out, h_in=0.002):
    """Perfil rectangular con cantos suaves para boceles y empaques, CCW."""
    hw = w * 0.5
    c = min(w * 0.18, (h_out + h_in) * 0.25)
    return [
        (-hw, -h_in), (hw, -h_in), (hw, h_out - c), (hw - c, h_out),
        (-hw + c, h_out), (-hw, h_out - c),
    ]


def tubo(malla, puntos_car, radio, lados=8, fin=PLASTICO, color='#17181a', espejo=False, cerrado=False, tapas=True):
    """Tubo suave por puntos 3D en coordenadas del juego."""
    n = len(puntos_car)
    if n < 2:
        return
    pts = [Vector(p) for p in puntos_car]
    radios = radio if isinstance(radio, (list, tuple)) else [radio] * n
    ref = None
    aros = []
    nors_aros = []
    for i, p in enumerate(pts):
        pa = pts[(i - 1) % n] if cerrado or i > 0 else p
        pb = pts[(i + 1) % n] if cerrado or i < n - 1 else p
        t = pb - pa
        if t.length < 1e-7:
            t = Vector((0, 0, 1))
        else:
            t.normalize()
        if ref is None:
            ref = t.orthogonal().normalized()
        ref = (ref - t * ref.dot(t))
        ref = ref.normalized() if ref.length > 1e-6 else t.orthogonal().normalized()
        o = t.cross(ref)
        r = radios[i]
        aro, naro = [], []
        for j in range(lados):
            ang = (j / lados) * math.tau
            d = ref * math.cos(ang) + o * math.sin(ang)
            aro.append(tuple(p + d * r))
            naro.append(tuple(d))
        aros.append(aro)
        nors_aros.append(naro)

    verts, nors, tris = [], [], []
    for aro, naro in zip(aros, nors_aros):
        verts.extend(aro)
        nors.extend(naro)
    tramos = n if cerrado else n - 1
    for i in range(tramos):
        i2 = (i + 1) % n
        for j in range(lados):
            j2 = (j + 1) % lados
            a, b = i * lados + j, i * lados + j2
            c, d = i2 * lados + j2, i2 * lados + j
            pa, pb, pc = Vector(verts[a]), Vector(verts[b]), Vector(verts[c])
            if (pb - pa).cross(pc - pa).dot(Vector(nors[a])) >= 0:
                tris.extend(((a, b, c), (a, c, d)))
            else:
                tris.extend(((a, c, b), (a, d, c)))

    if tapas and not cerrado:
        for extremo in (0, n - 1):
            p0 = pts[extremo]
            p1 = pts[1] if extremo == 0 else pts[-2]
            tcap = (p0 - p1).normalized()
            base = len(verts)
            verts.append(tuple(p0))
            nors.append(tuple(tcap))
            for j in range(lados):
                verts.append(aros[extremo][j])
                nors.append(tuple(tcap))
            for j in range(lados):
                j2 = (j + 1) % lados
                v0, v1, v2 = base, base + 1 + j, base + 1 + j2
                if (Vector(verts[v1]) - p0).cross(Vector(verts[v2]) - p0).dot(tcap) >= 0:
                    tris.append((v0, v1, v2))
                else:
                    tris.append((v0, v2, v1))
    malla.agregar_tris(verts, nors, tris, fin, color, espejo=espejo)


def caja_bisel(malla, centro, tam, giro=(0, 0, 0), bisel=0.005, segs=2, fin=PLASTICO, color='#1b1c1f', espejo=False, angulo_suave=40.0):
    """Caja con cantos biselados en coordenadas del juego: centro=(x,y,z), tam=(sx,sy,sz), giro=(rx,ry,rz) en radianes."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    sx, sy, sz = tam
    for v in bm.verts:
        # En Blender: X=x, Y=-z, Z=y
        v.co = Vector((v.co.x * sx, v.co.y * sz, v.co.z * sy))
    b = min(bisel, min(sx, sy, sz) * 0.42)
    if b > 1e-5:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=b, segments=segs, profile=0.55, affect='EDGES', clamp_overlap=True)
    # Rotación en espacio del juego convertida a espacio Blender
    M_car = Euler(giro, 'YXZ').to_matrix().to_4x4()
    # Pasa M_car a Blender mediante S * M_car * S^-1 donde S(x,y,z)=(x,-z,y)
    S = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    M_bl = Matrix.Translation(V(*centro)) @ (S @ M_car @ S.inverted())
    bm.transform(M_bl)
    malla.agregar_bmesh(bm, fin, color, espejo=espejo, angulo_suave=angulo_suave)


def torno(malla, perfil_ra, centro, eje='z', giro=(0, 0, 0), lados=24, fin=METAL, color='#c8cdd0', espejo=False, tapas=True, angulo_suave=45.0):
    """Superficie de revolución: perfil [(radio, avance_eje), ...] alrededor de `eje` ('x','y','z') en coords del juego."""
    bm = bmesh.new()
    aros = []
    for r, a in perfil_ra:
        r_ok = max(float(r), 1e-5)
        aro = []
        for i in range(lados):
            ang = (i / lados) * math.tau
            c, s = math.cos(ang) * r_ok, math.sin(ang) * r_ok
            if eje == 'x':
                p = V(a, c, s)
            elif eje == 'y':
                p = V(c, a, s)
            else:
                p = V(c, s, a)
            aro.append(bm.verts.new(p))
        aros.append(aro)
    for p, q in zip(aros, aros[1:]):
        for i in range(lados):
            j = (i + 1) % lados
            bm.faces.new((p[i], p[j], q[j], q[i]))
    if tapas:
        if perfil_ra[0][0] > 0.001:
            bm.faces.new(aros[0][::-1])
        if perfil_ra[-1][0] > 0.001:
            bm.faces.new(aros[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    M_car = Euler(giro, 'YXZ').to_matrix().to_4x4()
    S = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    M_bl = Matrix.Translation(V(*centro)) @ (S @ M_car @ S.inverted())
    bm.transform(M_bl)
    malla.agregar_bmesh(bm, fin, color, espejo=espejo, angulo_suave=angulo_suave)


def malla_cuadricula(malla, grid_pos, grid_nor, fin, color='#ffffff', espejo=False, flip=False):
    """Agrega una superficie estructurada (ni x nj) de posiciones y normales en coords del juego."""
    ni, nj = len(grid_pos), len(grid_pos[0])
    verts, nors, tris = [], [], []
    for i in range(ni):
        for j in range(nj):
            verts.append(grid_pos[i][j])
            nors.append(grid_nor[i][j])
    for i in range(ni - 1):
        for j in range(nj - 1):
            a = i * nj + j
            b = (i + 1) * nj + j
            c = (i + 1) * nj + (j + 1)
            d = i * nj + (j + 1)
            pa, pb, pc = Vector(verts[a]), Vector(verts[b]), Vector(verts[c])
            na = Vector(nors[a]) + Vector(nors[b]) + Vector(nors[c])
            inv = ((pb - pa).cross(pc - pa).dot(na) < 0) ^ flip
            if inv:
                tris.extend(((a, c, b), (a, d, c)))
            else:
                tris.extend(((a, b, c), (a, c, d)))
    malla.agregar_tris(verts, nors, tris, fin, color, espejo=espejo)


def letrero_cuadricula(letreros, que, grid_pos, grid_nor, flip_u=False, flip_v=False):
    """Agrega un letrero curvo (cuadrícula de quads) para placa de puerta, techo o chapa."""
    ni, nj = len(grid_pos), len(grid_pos[0])
    v = []
    idx = []
    for i in range(ni):
        u_val = i / max(1, ni - 1)
        if flip_u:
            u_val = 1.0 - u_val
        for j in range(nj):
            v_val = j / max(1, nj - 1)
            if flip_v:
                v_val = 1.0 - v_val
            px, py, pz = grid_pos[i][j]
            nx, ny, nz = grid_nor[i][j]
            v.extend((px, py, pz, nx, ny, nz, u_val, v_val))
    for i in range(ni - 1):
        for j in range(nj - 1):
            a = i * nj + j
            b = (i + 1) * nj + j
            c = (i + 1) * nj + (j + 1)
            d = i * nj + (j + 1)
            pa = Vector(grid_pos[i][j])
            pb = Vector(grid_pos[i + 1][j])
            pc = Vector(grid_pos[i + 1][j + 1])
            na = Vector(grid_nor[i][j])
            if (pb - pa).cross(pc - pa).dot(na) >= 0:
                idx.extend((a, b, c, a, c, d))
            else:
                idx.extend((a, c, b, a, d, c))
    letreros.append({'que': que, 'v': v, 'i': idx})


def exportar_binario(ruta, opaca, salon, vidrio, adorno, rueda, letreros, sobre=None):
    """Empaca las mallas y los letreros en un binario compacto para que Node lo pase directo a hornear()."""
    mallas = [opaca, salon, vidrio, adorno, rueda, sobre or Malla()]
    buf = bytearray()
    buf.extend(b'BMV1')
    buf.extend(struct.pack('<II', len(mallas), len(letreros)))
    for m in mallas:
        nv = len(m.pos) // 3
        ni = len(m.idx)
        buf.extend(struct.pack('<II', nv, ni))
        if nv:
            buf.extend(struct.pack(f'<{nv * 3}f', *m.pos))
            buf.extend(struct.pack(f'<{nv * 3}f', *m.nor))
            buf.extend(struct.pack(f'<{nv * 3}f', *m.col))
            buf.extend(bytes(m.fin))
        if ni:
            buf.extend(struct.pack(f'<{ni}I', *m.idx))
    for l in letreros:
        qb = l['que'].encode('utf-8')
        nv = len(l['v'])
        ni = len(l['i'])
        buf.extend(struct.pack('<HII', len(qb), nv, ni))
        buf.extend(qb)
        if nv:
            buf.extend(struct.pack(f'<{nv}f', *l['v']))
        if ni:
            buf.extend(struct.pack(f'<{ni}H', *l['i']))
    with open(ruta, 'wb') as f:
        f.write(buf)
