"""Personas esculpidas por volumen: cada prenda es un campo de distancia que se funde y se vuelve malla.
Uso: blender -b -P piezas/gente/personas.py [-- nombre …]

Medidas en metros: x a la izquierda de quien mira, y hacia el frente de la persona, z arriba.
Cada vértice guarda qué hueso lo mueve: hueso = (clase, lado, giro de arriba, giro de abajo).
  clase 0 tronco · 1 pierna · 2 brazo · 3 cabeza
Y a qué prenda pertenece, para que cada copia escoja sus colores: 0 piel · 1 arriba · 2 abajo · 3 pelo y oscuro · 4 extra · 5 color propio
"""
import json, math, os, struct, sys, time
import bmesh, bpy, openvdb
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

PIEL, ARRIBA, ABAJO, PELO, EXTRA, FIJO = range(6)
LISO, TELA, HIERRO = 15, 10, 9
A = np.array
paso = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


# Volúmenes -------------------------------------------------------------------
def elipse(P, c, r, giro=0):
    """Elipsoide; `giro` lo cabecea hacia el frente, en grados."""
    q = P - A(c, np.float32)
    if giro: k, s = math.cos(math.radians(giro)), math.sin(math.radians(giro)); q = np.stack([q[..., 0], q[..., 1] * k + q[..., 2] * s, -q[..., 1] * s + q[..., 2] * k], -1)
    r = A(r, np.float32); k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / (r * r), axis=-1); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)


def cono(P, a, b, ra, rb):
    """Cápsula con dos radios."""
    a, b = A(a, np.float32), A(b, np.float32); ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(P - a - t[..., None] * ab, axis=-1) - (ra + (rb - ra) * t)


def hilo(P, puntos, radios):
    d = None
    for (a, b), (ra, rb) in zip(zip(puntos, puntos[1:]), zip(radios, radios[1:])): e = cono(P, a, b, ra, rb); d = e if d is None else np.minimum(d, e)
    return d


def caja(P, c, m, r=.01): q = np.abs(P - A(c, np.float32)) - (A(m, np.float32) - r); return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r


def junta(a, b, k=.02): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def quita(a, b, k=.01): return -junta(-a, b, k)
def corte(a, b, k=.004): return -junta(-a, -b, k)


def torre(P, niveles, k=0):
    """Tronco o falda por elipses apiladas: (z, ancho, fondo, avance)."""
    zs, a, b, c = (A([n[i] for n in niveles], np.float32) for i in range(4)); o = np.argsort(zs); z = np.clip(P[..., 2], zs.min(), zs.max()); w, f, y = (np.interp(z, zs[o], v[o]) for v in (a, b, c))
    r = np.sqrt((P[..., 0] / w) ** 2 + ((P[..., 1] - y) / f) ** 2); d = (r - 1) * np.minimum(w, f); tapa = np.maximum(P[..., 2] - zs.max(), zs.min() - P[..., 2]); return np.where(tapa > 0, np.sqrt(np.maximum(d, 0) ** 2 + tapa ** 2), d)


def tela(P, cuanto, semilla=0, fino=22):
    """Arrugas: ondas torcidas entre sí."""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; w = np.sin(x * 11 + semilla) + np.sin(z * 9 + y * 13 + semilla * 2); return cuanto * (np.sin(z * fino + x * 14 * (1 + .3 * math.sin(semilla)) + w * 1.6) * .6 + np.sin(z * fino * 1.7 - x * 23 + y * 19 + w) * .4)


# Malla -------------------------------------------------------------------------
class Persona:
    def __init__(self, nombre): self.nombre, self.partes = nombre, []

    def malla(self, campo, lo, hi, voxel, prenda, hueso, color='#ffffff', meta=900, material=LISO, ojal=None, pinta=None, suave=2):
        """Convierte un campo en malla con `meta` triángulos. `hueso(P)` y `pinta(P)` se evalúan en cada vértice."""
        lo, hi = A(lo, np.float32), A(hi, np.float32); n = np.ceil((hi - lo) / voxel).astype(int) + 1; ejes = [lo[i] + np.arange(n[i], dtype=np.float32) * voxel for i in range(3)]; P = np.stack(np.meshgrid(*ejes, indexing='ij'), -1).astype(np.float32); D = campo(P).astype(np.float32)
        # Los bordes de la rejilla quedan por fuera para que la malla cierre.
        for e in range(3): D[(slice(None),) * e + (0,)] = np.maximum(D[(slice(None),) * e + (0,)], voxel * .5); D[(slice(None),) * e + (-1,)] = np.maximum(D[(slice(None),) * e + (-1,)], voxel * .5)
        g = openvdb.FloatGrid(background=1.0); g.copyFromArray(D); v, t, q = g.convertToPolygons(isovalue=0.0, adaptivity=0.0); v = v * voxel + lo
        me = bpy.data.meshes.new('p'); me.from_pydata(v.tolist(), [], [list(map(int, f[::-1])) for f in np.concatenate([q])] + [list(map(int, f[::-1])) for f in t]); ob = bpy.data.objects.new('p', me); bpy.context.collection.objects.link(ob)
        bm = bmesh.new(); bm.from_mesh(me)
        for _ in range(suave): bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); self.partes.append((ob, prenda, hueso, color, meta, material, pinta)); return self

    def cocer(self, k):
        """Reduce cada parte a su meta × k, calcula la sombra propia y junta todo."""
        listas = []; todos_v, todos_f, base = [], [], 0
        for ob, prenda, hueso, color, meta, material, pinta in self.partes:
            me = ob.data; me.calc_loop_triangles(); hay = len(me.loop_triangles); r = min(1, max(meta * k, 24) / max(hay, 1)); mod = ob.modifiers.new('d', 'DECIMATE'); mod.ratio = r; mod.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); chico = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); ob.modifiers.clear()
            for p in chico.polygons: p.use_smooth = True
            chico.calc_loop_triangles(); co = np.empty(len(chico.vertices) * 3, np.float32); chico.vertices.foreach_get('co', co); co = co.reshape(-1, 3); no = np.empty(len(co) * 3, np.float32); chico.vertices.foreach_get('normal', no); no = no.reshape(-1, 3); tri = np.empty(len(chico.loop_triangles) * 3, np.int32); chico.loop_triangles.foreach_get('vertices', tri); tri = tri.reshape(-1, 3)
            listas.append((co, no, tri, prenda, hueso, color, material, pinta)); todos_v += [Vector(p) for p in co]; todos_f += (tri + base).tolist(); base += len(co); bpy.data.meshes.remove(chico)
        arbol = BVHTree.FromPolygons(todos_v, todos_f); dirs = [Vector((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z)) for z, a in ((1 - 2 * (i + .5) / 48, i * 2.39996) for i in range(48))]; filas = []
        for co, no, tri, prenda, hueso, color, material, pinta in listas:
            luz = np.ones(len(co), np.float32)
            for i in range(len(co)):
                n = Vector(no[i]); o = Vector(co[i]) + n * .006; tapado = total = 0
                for d in dirs:
                    c = d.dot(n)
                    if c < .15: continue
                    total += c; g = arbol.ray_cast(o, d, .3)
                    if g[0] is not None: tapado += c * (1 - g[3] / .3) ** .8
                luz[i] = 1 - tapado / max(total, 1e-6)
            c = np.broadcast_to(A([int(color[j:j + 2], 16) / 255 for j in (1, 3, 5)], np.float32), co.shape).copy()
            if pinta: c = np.clip(pinta(co, c), 0, 1)
            h = np.stack([np.broadcast_to(x, (len(co),)) for x in hueso(co)], 1).astype(np.float32); az = np.full(len(co), .5)
            # Textura de tela alrededor del cuerpo: ángulo y altura.
            uv = np.stack([np.arctan2(co[:, 0], co[:, 1]) * .16, co[:, 2]], 1)
            # Ningún triángulo cose la manga con el borde de la chaqueta: al alzar el brazo se estiraría.
            if len(tri) and round(float(h[0, 0]) * 3) == 2: w = h[:, 2][tri]; tri = tri[~((w.max(1) - w.min(1) > .5) & (co[:, 2][tri].max(1) < 1.22))]
            filas.append((co, no, uv, np.stack([luz * 255, np.zeros(len(co)), az * 255, np.full(len(co), material)], 1).round().astype(np.uint8), np.concatenate([c * 255, np.full((len(co), 1), prenda)], 1).round().astype(np.uint8), h, tri))
        co, no, uv, c0, c1, h = (np.concatenate([f[i] for f in filas]) for i in range(6)); ind, n = [], 0
        for f in filas: ind.append(f[6].ravel() + n); n += len(f[0])
        # En three: x igual, y arriba, el frente mira a −z.
        return np.stack([co[:, 0], co[:, 2], -co[:, 1]], 1).astype(np.float32), np.concatenate([(np.stack([no[:, 0], no[:, 2], -no[:, 1]], 1) * 127).round().astype(np.int8), np.zeros((len(no), 1), np.int8)], 1), uv.astype(np.float32), c0, c1, (h * 127).round().clip(-127, 127).astype(np.int8), np.concatenate(ind).astype(np.uint32)


# Huesos --------------------------------------------------------------------------
HOMBRO, CODO, CADERA, RODILLA = 1.405, 1.14, .92, .5
clase = lambda n: n / 3
tronco = lambda P: (0, 0, 0, 0)
cabeza = lambda P: (clase(3), 0, paso(1.44, 1.53, P[:, 2]), 0)
def pierna(P): z = P[:, 2]; return clase(1), np.sign(P[:, 0]), paso(CADERA + .07, CADERA - .09, z), paso(RODILLA + .06, RODILLA - .06, z)
def falda(P): return clase(1), np.clip(P[:, 0] / .13, -1, 1), paso(CADERA + .05, .3, P[:, 2]) * .78, 0
def brazo(P): z = P[:, 2]; return clase(2), np.sign(P[:, 0]), paso(.1, .185, np.abs(P[:, 0]) + (HOMBRO - z) * .22), paso(CODO + .05, CODO - .05, z)
def saco(niveles, ancho, hombro, hasta):
    """Tronco y mangas en una sola tela: cada punto sigue a lo que tiene más cerca, con hombro blando y sisa firme."""
    N = [(z, a * ancho, b * ancho, c) for z, a, b, c in niveles]
    def f(P):
        m = np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], -1); w = .005 + .032 * paso(1.12, 1.32, P[:, 2]); b = manga(m, 1, hombro, hasta); suyo = paso(w, -w, b - np.where(P[:, 2] < 1.24, np.maximum(torre(P, N), .024 - b), torre(P, N))); return clase(2), np.sign(P[:, 0]), suyo, paso(CODO + .05, CODO - .05, P[:, 2]) * suyo
    return f


# Cuerpo --------------------------------------------------------------------------
def manos(p, k=1):
    for s in (-1, 1):
        x, y, z = s * .268, .035, .845
        def campo(P):
            d = junta(cono(P, (s * .26, .022, .92), (x, y - .006, z + .03), .021, .025), elipse(P, (x + s * .001, y, z + .008), (.0165, .034, .044)), .02)
            for i, (dy, l) in enumerate(((.026, .062), (.009, .072), (-.009, .068), (-.025, .054))): a = (x, y + dy, z - .022); b = (x - s * .008, y + dy * 1.02 + .006, z - .022 - l * .55); c = (x - s * .024, y + dy * .95 + .006, z - .022 - l * .92); d = junta(d, hilo(P, [a, b, c], [.0098, .0088, .0072]), .006)
            return junta(d, hilo(P, [(x - s * .004, y + .026, z + .026), (x - s * .018, y + .05, z - .004), (x - s * .024, y + .054, z - .03)], [.0125, .0105, .0085]), .01)
        p.malla(campo, (min(s * .2, s * .31), -.03, .74), (max(s * .2, s * .31), .115, .95), .0052, PIEL, brazo, meta=420 * k, pinta=lambda P, c: c * (1 - .1 * paso(.82, .77, P[:, 2]))[:, None] * A([1, .96, .94]))
    return p


def rostro(p, mujer=False, edad=0, barba=0, nariz=1.0, meta=2600):
    """Cabeza con pómulos marcados, cuencas, párpados, nariz y labios."""
    O = A([0, 0, 1.615], np.float32); ancho = .93 if mujer else 1.0
    def campo(P):
        q = (P - O) / A([ancho, 1, 1], np.float32); m = np.stack([np.abs(q[..., 0]), q[..., 1], q[..., 2]], -1)
        d = junta(elipse(q, (0, -.014, .045), (.073, .094, .08)), elipse(q, (0, .02, -.022), (.057 if mujer else .061, .066, .082)), .03); d = junta(d, elipse(m, (.031 if mujer else .034, .012, -.055), (.026 if mujer else .034, .044, .028 if mujer else .03)), .03); d = junta(d, elipse(q, (0, .06, -.088), (.02 if mujer else .027, .022, .02)), .024)
        d = junta(d, elipse(m, (.041, .052, -.008), (.022, .022, .017)), .022); d = junta(d, cono(m, (.012, .08, .034), (.045, .066, .036), .0115 if mujer else .014, .009), .016)
        d = quita(d, elipse(m, (.0315, .098, .013), (.021, .021, .0125)), .012); d = quita(d, elipse(m, (.053, .073, -.045), (.012, .021, .024)) if mujer else elipse(m, (.05, .07, -.043), (.016, .026, .028)), .026 if mujer else .024)
        # Párpados alrededor del ojo.
        ojo = np.linalg.norm(m - A((.031, .0655, .0125), np.float32), axis=-1); parpado = np.maximum(ojo - .0172, -(np.abs(m[..., 2] - .0118 + (m[..., 0] - .031) * .12) - .0050)); d = junta(d, parpado, .004)
        n = junta(cono(q, (0, .084, .026), (0, .104 + .004 * nariz, -.014), .0075, .0115 * nariz), elipse(m, (.0115 * nariz, .0885, -.0195), (.0095, .012, .0085)), .008); d = junta(d, n, .009); d = quita(d, elipse(m, (.0062, .1, -.0285), (.0036, .005, .004)), .003)
        boca = junta(elipse(m, (.007, .079, -.0465), (.0215, .0105, .0052)), elipse(q, (0, .0785, -.0565), (.021, .0112, .0068 if mujer else .0056)), .003); d = junta(d, boca, .008); d = quita(d, junta(cono(m, (0, .0895, -.0515), (.014, .0868, -.0512), .0014, .0014), cono(m, (.014, .0868, -.0512), (.0265, .078, -.0498), .0014, .0016), .002), .003); d = quita(d, elipse(q, (0, .1, -.069), (.018, .012, .006)), .01)
        o = quita(elipse(m, (.0765, -.004, .004), (.011, .021, .031), 8), elipse(m, (.085, .003, .006), (.007, .0125, .02), 8), .005); d = junta(d, o, .006)
        d = junta(d, cono(q, (0, -.024, -.19), (0, -.012, -.05), .056 if not mujer else .049, .048 if not mujer else .042), .025)
        if edad: d = d + edad * .0016 * np.sin(q[..., 2] * 330 + np.abs(q[..., 0]) * 90) * paso(.03, .075, q[..., 2]) + edad * .004 * np.exp(-((m[..., 0] - .026 - (.0 - q[..., 2]) * .35) / .004) ** 2) * paso(-.075, -.02, q[..., 2]) * (q[..., 2] < 0) * (q[..., 1] > .05)
        return d
    def pinta(P, c):
        q = (P - O) / A([ancho, 1, 1]); m = np.abs(q[:, 0]); pon = lambda k, t: np.where(k[:, None] > 0, c * (1 - k[:, None]) + c * A(t) * k[:, None], c)
        g = lambda cx, cy, cz, r: np.exp(-(((m - cx) ** 2 + (q[:, 1] - cy) ** 2 + (q[:, 2] - cz) ** 2) / r ** 2)); c = pon(.3 * g(.042, .062, -.012, .026) + .5 * g(0, .11, -.014, .016) + .5 * g(.08, 0, 0, .02), (1.12, .72, .66)); c = pon(.45 * g(.032, .075, .013, .015), (.72, .58, .6)); c = pon(np.clip(1.1 * g(.006, .088, -.0512, .0088) + .9 * g(.0165, .084, -.0508, .0078), 0, 1), (.98, .56, .54) if mujer else (.93, .68, .65)); c = pon(.5 * paso(-.06, -.12, q[:, 2]), (.86, .74, .74))
        if barba: k = barba * paso(-.012, -.05, q[:, 2] + .25 * (q[:, 1] - .05)) * paso(-.145, -.1, q[:, 2]) * (1 - np.clip(1.6 * g(.008, .093, -.051, .014), 0, 1)); c = pon(k, (.5, .46, .5))
        return c
    p.malla(campo, (-.1, -.12, 1.42), (.1, .135, 1.755), .0046, PIEL, cabeza, meta=meta, pinta=pinta, suave=1)
    ex = .031 * ancho
    for s in (-1, 1):
        def globo(P, c, s=s): d = np.hypot(P[:, 0] - s * ex * 1.0, P[:, 2] - (O[2] + .0125)); frente = P[:, 1] > .0655; iris = (d < .0078) & frente; pupila = (d < .0036) & frente; brillo = (np.hypot(P[:, 0] - s * ex - .0026, P[:, 2] - O[2] - .0155) < .0017) & frente; c[:] = (.84, .79, .74); c[iris] = (.27, .15, .08); c[pupila] = (.03, .025, .03); c[brillo] = (1, 1, 1); return c
        p.malla(lambda P, s=s: np.linalg.norm(P - A((s * ex, .0655, O[2] + .0125), np.float32), axis=-1) - .0148, (s * ex - .018, .046, O[2] - .006), (s * ex + .018, .084, O[2] + .031), .0016, FIJO, cabeza, meta=360, pinta=globo, suave=0)
        cj = [(s * .012, .0935, O[2] + .0355), (s * .03, .0905, O[2] + .0425), (s * .049, .073, O[2] + .036)] if not mujer else [(s * .014, .0915, O[2] + .037), (s * .031, .0885, O[2] + .0445), (s * .048, .0725, O[2] + .0385)]
        p.malla(lambda P, cj=cj: hilo(P, cj, [.0046, .0044, .002] if not mujer else [.003, .0032, .0014]), (min(s * .004, s * .058), .06, O[2] + .025), (max(s * .004, s * .058), .102, O[2] + .054), .0022, PELO, cabeza, meta=70, suave=0)
    return p


def pelo(p, estilo, meta=1500):
    O = A([0, 0, 1.615], np.float32)
    def mechon(P, n=17, hondo=.0045, a=0): t = np.arctan2(P[..., 0], P[..., 1] + .02); return hondo * np.sin(t * n + np.sin(P[..., 2] * 60 + a) * 1.2) + hondo * .5 * np.sin(t * n * 2.3 + P[..., 2] * 90)
    def campo(P):
        q = P - O; casco = elipse(q, (0, -.018, .052), (.084, .104, .088)); m = np.abs(q[..., 0])
        if estilo == 'corto': frente = q[..., 1] - (.058 + .05 * np.clip(q[..., 2] - .07, -.05, .06)) + np.maximum(0, .062 - q[..., 2]) * 1.5; d = corte(casco - .003, frente - .012, .01); d = corte(d, -(q[..., 2] + .035 + (q[..., 1] + .06) * .0), .012); return junta(d, elipse(q, (.016, .035, .125), (.062, .055, .024), -12), .03) + mechon(P)
        if estilo == 'rizado': return junta(corte(elipse(q, (0, -.02, .066), (.104, .114, .098)), q[..., 1] - .062 + np.maximum(0, .07 - q[..., 2]) * 1.3, .02), casco + .01, .02) + .0075 * (np.sin(P[..., 0] * 170) + np.sin(P[..., 1] * 165 + 1) + np.sin(P[..., 2] * 175 + 2)) * .55
        if estilo == 'calvo': return corte(corte(casco + .004, q[..., 2] - .062, .01), q[..., 1] - .018, .01) + mechon(P, 23, .002)
        if estilo == 'mono': d = corte(casco, q[..., 1] - .052 - .35 * np.maximum(0, q[..., 2] - .05) + np.maximum(0, .06 - q[..., 2]) * 1.15, .01); d = corte(d, -(q[..., 2] + .05), .01); return junta(d, elipse(q, (0, -.108, .108), (.046, .044, .042)), .014) + mechon(P, 21, .003)
        d = corte(casco - .004, q[..., 1] - .056 - .4 * np.maximum(0, q[..., 2] - .06) + np.maximum(0, .07 - q[..., 2]) * 1.05, .012); caida = torre(P - A((0, 0, 0), np.float32), [(1.36, .118, .05, -.062), (1.44, .112, .06, -.05), (1.55, .1, .072, -.035), (1.64, .092, .085, -.024)]); caida = corte(caida, q[..., 1] - .034 + .3 * np.maximum(0, .03 - q[..., 2]), .014); caida = quita(caida, elipse(q, (0, .035, -.1), (.074, .075, .15)), .012); return junta(d, caida, .03) + mechon(P, 19, .0055)
    p.malla(campo, (-.135, -.17, 1.33), (.135, .125, 1.8), .0062, PELO, cabeza, meta=meta, pinta=lambda P, c: c * (.78 + .5 * paso(1.6, 1.75, P[:, 2]))[:, None], suave=1); return p


def barbado(p, meta=500):
    O = A([0, 0, 1.615], np.float32); return p.malla(lambda P: corte(quita(junta(elipse(P - O, (0, .032, -.072), (.062, .066, .058)), cono(np.stack([np.abs(P[..., 0]), P[..., 1], P[..., 2] - O[2]], -1), (.0, .098, -.034), (.024, .086, -.052), .0068, .005), .006), elipse(P - O, (0, .1, -.053), (.021, .03, .0085)), .004), (P[..., 2] - O[2]) + .032 - .5 * np.maximum(0, np.abs(P[..., 0]) - .035), .008) + .0028 * np.sin(P[..., 0] * 260 + np.sin(P[..., 2] * 120)), (-.08, -.04, 1.47), (.08, .125, 1.6), .0048, PELO, cabeza, meta=meta, suave=1)
def bigote(p): return p.malla(lambda P: hilo(np.stack([np.abs(P[..., 0]), P[..., 1], P[..., 2] - 1.615], -1), [(0, .104, -.034), (.014, .1, -.037), (.029, .085, -.047)], [.0065, .0068, .0025]), (-.04, .07, 1.555), (.04, .118, 1.595), .0028, PELO, cabeza, meta=160, suave=0)


def pantalon(p, ancho=1.0, prenda=ABAJO, meta=1500, largo=.055):
    def campo(P):
        m = np.stack([np.abs(P[..., 0]), P[..., 1], P[..., 2]], -1); piernas = hilo(m, [(.088, -.004, .9), (.094, .006, .7), (.096, .008, .5), (.098, -.008, .28), (.1, -.012, largo + .03)], [.092 * ancho, .083 * ancho, .066 * ancho, .061 * ancho, .058 * ancho]); d = junta(piernas, torre(P, [(.84, .158, .11, -.008), (.92, .166, .115, -.008), (1.03, .15, .105, 0)]), .035)
        doblez = tela(P, .0045, 1.3, 38) * (paso(.62, .5, P[..., 2]) * paso(.36, .5, P[..., 2]) + 1.3 * paso(.24, .1, P[..., 2]) + .8 * paso(.78, .9, P[..., 2])); d = d + doblez; d = quita(d, cono(m, (0, .11, 1.0), (.0, .1, .84), .0025, .0025), .004); return corte(d + .015 * paso(.84, .9, P[..., 2]), largo - P[..., 2], .006)
    return p.malla(campo, (-.21, -.16, largo - .02), (.21, .16, 1.05), .0088, prenda, pierna, meta=meta, material=TELA)


def zapatos(p, bota=False, color='#ffffff', prenda=PELO):
    for s in (-1, 1):
        x = s * .104
        def campo(P): d = junta(elipse(P, (x + s * .004, .075, .034), (.043, .085, .036)), elipse(P, (x, -.022, .045), (.036, .052, .05)), .035); d = junta(d, cono(P, (x, -.012, .06), (x, -.014, .19 if bota else .1), .043, .046), .03); d = corte(d, .012 - P[..., 2], .004); return d + .002 * np.sin(P[..., 1] * 210) * paso(.04, .075, P[..., 2]) * paso(.11, .04, P[..., 1]) * (P[..., 1] > 0)
        p.malla(campo, (x - .065, -.09, .002), (x + .065, .175, .22), .006, prenda, pierna, color, meta=330)
        p.malla(lambda P: corte(corte(junta(elipse(P, (x + s * .004, .075, .02), (.047, .091, .05)), elipse(P, (x, -.024, .02), (.041, .058, .05)), .05), P[..., 2] - .022, .003), -P[..., 2] + .001, .003), (x - .065, -.095, -.004), (x + .065, .18, .034), .0055, FIJO, pierna, '#d9d0c0' if not bota else '#2a1f1a', meta=120, suave=0)
    return p


def manga(P, s, ancho, hasta): return hilo(P, [(s * .1, -.008, 1.42), (s * .163, -.006, 1.392), (s * .196, -.004, 1.31), (s * .234, .002, 1.14), (s * .26, .022, hasta)], [.042 * ancho, .055 * ancho, .055 * ancho, .048 * ancho, .04 * ancho])
def mangas(p, ancho=1.0, prenda=ARRIBA, hasta=.9, puno=True, meta=560, arruga=1.0, color='#ffffff', desde=1.27):
    """Del codo para abajo; el hombro lo teje `torso` para que no haya costura."""
    for s in (-1, 1):
        def campo(P): d = corte(manga(P, s, ancho, hasta), P[..., 2] - desde, .004); d = d + tela(P, .005 * arruga, 2.1 + s, 46) * (paso(1.3, 1.16, P[..., 2]) * paso(1.0, 1.14, P[..., 2]) + .8 * paso(1.02, .92, P[..., 2]) + .5); d = junta(d, np.abs(P[..., 2] - hasta - .018) * .0 + cono(P, (s * .253, .021, hasta + .012), (s * .251, .019, hasta + .035), .043 * ancho, .043 * ancho), .006) if puno else d; return corte(d, hasta - P[..., 2], .004)
        p.malla(campo, (min(s * .07, s * .32), -.095, hasta - .02), (max(s * .07, s * .32), .1, 1.49), .0078, prenda, brazo, color, meta=meta, material=TELA)
    return p


TORSO = [(.86, .186, .134, 0), (.96, .172, .122, .002), (1.06, .156, .115, .006), (1.18, .163, .122, .008), (1.3, .172, .126, .004), (1.385, .155, .1, -.004), (1.44, .108, .076, -.012), (1.475, .072, .066, -.014)]
DAMA = [(.86, .186, .134, 0), (.96, .165, .12, .002), (1.06, .138, .104, .004), (1.17, .145, .116, .012), (1.27, .152, .13, .016), (1.37, .14, .096, 0), (1.43, .098, .07, -.012), (1.47, .064, .06, -.014)]


def torso(p, niveles=TORSO, ancho=1.0, prenda=ARRIBA, bajo=.86, arruga=1.0, meta=2500, extra=None, color='#ffffff', pinta=None, hueso=None, cuello=1.47, hombro=1.08, hasta=.9):
    N = [(z, a * ancho, b * ancho, c) for z, a, b, c in niveles if z >= bajo - .001]
    def campo(P):
        d = torre(P, N); d = d + tela(P, .0062 * arruga, .7, 26) * (paso(1.2, 1.02, P[..., 2]) + .45); d = extra(P, d) if extra else d  # la botonadura y la pretina son del tronco: nunca de la manga
        if hombro:
            m = np.stack([np.abs(P[..., 0]), P[..., 1], P[..., 2]], -1); b = manga(m, 1, hombro, hasta); z = P[..., 2]; b = b + tela(P, .005 * arruga, 2.1, 46) * (paso(1.3, 1.16, z) * paso(1.0, 1.14, z) + .8 * paso(1.02, .92, z)); b = corte(junta(b, cono(m, (.259, .021, hasta + .012), (.257, .019, hasta + .035), .042 * hombro, .042 * hombro), .006), hasta - z, .004)
            d = np.where(z < 1.24, np.maximum(d, .024 - b), d); k = .004 + .042 * paso(1.18, 1.32, z); d = junta(d, b, k)
        return quita(d, cono(P, (0, -.01, 1.43), (0, .02, 1.56), .05, .07), .008)
    return p.malla(campo, (-.34, -.25, min(bajo, hasta) - .04), (.34, .28, cuello + .06), .0092, prenda, hueso or (saco(niveles, ancho, hombro, hasta) if hombro else tronco), color, meta=meta, material=TELA, pinta=pinta)


def cuello(p, tipo='redondo', prenda=ARRIBA, color='#ffffff', meta=200):
    """Lo que remata la ropa contra el cuello: resorte, cuello parado o de camisa."""
    if tipo == 'camisa':
        for s in (-1, 1): p.malla(lambda P, s=s: hilo(P * A([1, 1, 1], np.float32), [(s * .02, -.092, 1.492), (s * .066, -.052, 1.486), (s * .075, .008, 1.468), (s * .05, .068, 1.436), (s * .044, .104, 1.392)], [.0095, .0105, .0115, .014, .006]), (min(s * .004, s * .095), -.11, 1.375), (max(s * .004, s * .095), .125, 1.51), .0048, prenda, tronco, color, meta=meta, material=TELA, suave=1)
        return p
    r, z0, aplasta, inclina, grueso = (.0715, 1.462, .62, .36, .0105) if tipo == 'redondo' else (.071, 1.478, .34, .24, .0105)
    def campo(P):
        d = np.sqrt((np.sqrt((P[..., 0] / 1.04) ** 2 + (P[..., 1] + .01) ** 2) - r) ** 2 + ((P[..., 2] - z0 + (P[..., 1] + .01) * inclina) * aplasta) ** 2) - grueso
        return quita(d, caja(P, (0, .12, 1.45), (.012 + .0, .09, .08), .004), .006) if tipo == 'parado' else d + .0012 * np.sin(np.arctan2(P[..., 0], P[..., 1]) * 46)
    return p.malla(campo, (-.1, -.11, 1.39), (.1, .09, 1.54), .005, prenda, tronco, color, meta=meta, material=TELA, suave=1)


def capota(p, prenda=ARRIBA): return p.malla(lambda P: quita(junta(elipse(P, (0, -.085, 1.42), (.125, .075, .09), 20), hilo(np.stack([np.abs(P[..., 0]), P[..., 1], P[..., 2]], -1), [(.09, -.06, 1.47), (.082, .02, 1.455), (.03, .072, 1.41)], [.032, .028, .02]), .04), elipse(P, (0, -.045, 1.5), (.072, .072, .085), 14), .02) + tela(P, .004, 3, 40), (-.16, -.19, 1.3), (.16, .12, 1.55), .0085, prenda, tronco, meta=620, material=TELA)


def morral(p, meta=1100):
    def campo(P): d = caja(P, (0, -.2, 1.2), (.142, .078, .2), .05); d = junta(d, caja(P, (0, -.28, 1.1), (.108, .034, .09), .03), .01); d = quita(d, caja(P, (0, -.285, 1.215), (.2, .03, .004), .002), .005); return d + tela(P, .003, 5, 24)
    p.malla(campo, (-.18, -.34, .97), (.18, -.1, 1.44), .0092, EXTRA, tronco, meta=meta, material=TELA)
    for s in (-1, 1): p.malla(lambda P, s=s: hilo(P * A([1, 1, 1], np.float32), [(s * .088, -.13, 1.4), (s * .1, -.05, 1.462), (s * .108, .062, 1.43), (s * .112, .134, 1.31), (s * .135, .122, 1.16), (s * .172, -.04, 1.06)], [.0165] * 6), (min(s * .05, s * .2), -.17, 1.02), (max(s * .05, s * .2), .17, 1.5), .0078, EXTRA, tronco, '#c9b8a8', meta=240, material=TELA)
    return p


def bufanda(p, prenda=EXTRA): return p.malla(lambda P: junta(np.sqrt((np.sqrt((P[..., 0] / 1.08) ** 2 + (P[..., 1] + .008) ** 2) - .072) ** 2 + ((P[..., 2] - 1.478 + P[..., 1] * .22) * .72) ** 2) - .034, caja(P - np.stack([.012 * np.sin(P[..., 2] * 20), np.interp(P[..., 2], [1.1, 1.3, 1.45], [.142, .15, .1]).astype(np.float32), P[..., 2] * 0], -1), (.045, 0, 1.28), (.042, .013, .17), .01), .02) + .0035 * np.sin(np.arctan2(P[..., 0], P[..., 1]) * 16 + P[..., 2] * 60), (-.14, -.13, 1.08), (.14, .2, 1.55), .0075, prenda, tronco, meta=900, material=TELA)


def sombrero(p, clase_='aguadeno'):
    O = A([0, -.012, 1.615], np.float32)
    if clase_ == 'boina': return p.malla(lambda P: junta(elipse(P - O, (.02, -.02, .122), (.132, .14, .036), 12), elipse(P - O, (0, -.008, .088), (.094, .116, .03)), .025) + tela(P, .003, 2, 50), (-.16, -.21, 1.66), (.18, .16, 1.82), .0068, ABAJO, cabeza, meta=520, material=TELA)
    if clase_ == 'gorro': return p.malla(lambda P: junta(corte(elipse(P - O, (0, -.008, .062), (.091, .108, .098)), .045 - (P[..., 2] - O[2]) + (P[..., 1]) * .12, .006), np.maximum(elipse(P - O, (0, -.006, .058), (.096, .113, .09)), np.abs(P[..., 2] - O[2] - .058 - P[..., 1] * .12) - .02), .004) + .0022 * np.sin(np.arctan2(P[..., 0], P[..., 1]) * 34), (-.115, -.15, 1.63), (.115, .125, 1.8), .0068, EXTRA, cabeza, meta=620, material=TELA)
    ala = lambda P: np.maximum(np.sqrt((P[..., 0] / 1.0) ** 2 + (P[..., 1] / 1.08) ** 2) - .172, np.abs(P[..., 2] - .078 - .75 * np.abs(P[..., 0]) ** 2 * 1.6 + .5 * np.abs(P[..., 1]) ** 2) - .0045)
    copa = lambda P: quita(corte(torre(P, [(.07, .089, .108, 0), (.12, .086, .102, 0), (.172, .076, .09, 0)]), P[..., 2] - .172, .02), cono(P, (0, -.08, .182), (0, .08, .176), .013, .018), .014)
    p.malla(lambda P: junta(ala(P - O), copa(P - O), .012), (-.19, -.22, 1.66), (.19, .2, 1.81), .0062, FIJO, cabeza, '#efe0bd', meta=1150, pinta=lambda P, c: c * (.9 + .1 * np.sin(np.hypot(P[:, 0], P[:, 1]) * 420))[:, None], suave=1)
    return p.malla(lambda P: np.maximum(torre(P - O, [(.082, .0915, .1105, 0), (.102, .0905, .108, 0)]), np.abs(P[..., 2] - O[2] - .092) - .011), (-.11, -.14, 1.69), (.11, .115, 1.725), .0055, FIJO, cabeza, '#221a18', meta=160, suave=0)


# Personajes ------------------------------------------------------------------------
def estudiante(p):
    bolsillo = lambda P, d: junta(junta(d, caja(P, (0, .128, 1.0), (.105, .022, .062), .02), .008), np.maximum(np.abs(P[..., 2] - .885) - .02, d - .008), .006); rostro(p); pelo(p, 'corto'); manos(p); pantalon(p); zapatos(p, prenda=EXTRA); torso(p, ancho=1.08, extra=bolsillo, hombro=1.12); capota(p); morral(p)
def universitaria(p):
    abierta = lambda P, d: quita(d, caja(P, (0, .15, 1.05), (.004 + .0, .08, .3), .002), .006); rostro(p, mujer=True); pelo(p, 'largo', 1900); manos(p); pantalon(p, .9); zapatos(p, bota=True); torso(p, DAMA, 1.1, extra=abierta, hombro=1.0); bufanda(p)
def abuelo(p):
    def ruana(P):
        q = np.stack([P[..., 0], P[..., 1] + .004, P[..., 2]], -1); t = np.arctan2(P[..., 0], P[..., 1]); baja = paso(1.4, .9, P[..., 2]); N = [(.8, .365, .235, 0), (.95, .345, .22, 0), (1.12, .31, .195, 0), (1.27, .285, .172, 0), (1.36, .25, .142, 0), (1.41, .19, .112, -.004), (1.45, .115, .085, -.01), (1.5, .072, .072, -.012)]; pico = .86 + .1 * np.abs(np.sin(t)) ** 1.5; d = torre(q, N) + baja * .017 * np.sin(t * 9 + np.sin(P[..., 2] * 6) * .8) + baja * .007 * np.sin(t * 21 + 1); d = np.maximum(d, -(d + .02)); d = quita(d, cono(P, (0, -.012, 1.42), (0, .02, 1.6), .056, .066), .008); return corte(d, pico - P[..., 2], .006)
    franjas = lambda P, c: c * np.where((np.abs(P[:, 2] - .985 - .1 * np.abs(np.sin(np.arctan2(P[:, 0], P[:, 1]))) ** 1.5) < .017) | (np.abs(P[:, 2] - 1.045 - .1 * np.abs(np.sin(np.arctan2(P[:, 0], P[:, 1]))) ** 1.5) < .008), .52, 1)[:, None]
    rostro(p, edad=1, nariz=1.18); pelo(p, 'calvo', 420); bigote(p); sombrero(p); manos(p); pantalon(p, 1.08); zapatos(p, bota=True); mangas(p, .98, hasta=.905, desde=1.12); torso(p, prenda=ARRIBA, meta=300, hombro=0)
    p.malla(ruana, (-.41, -.29, .82), (.41, .29, 1.53), .0105, EXTRA, lambda P: (clase(2), np.clip(P[:, 0] / .2, -1, 1), .3 * paso(.12, .3, np.abs(P[:, 0])), 0), meta=2400, material=TELA, pinta=franjas)
def senora(p):
    def f(P): t = np.arctan2(P[..., 0], P[..., 1]); d = torre(P, [(.36, .235, .19, 0), (.6, .215, .172, 0), (.84, .182, .135, 0), (1.0, .148, .11, 0)]) + paso(.95, .4, P[..., 2]) * .013 * np.sin(t * 12 + np.sin(P[..., 2] * 5)); return np.maximum(d, -(d + .022) * (P[..., 2] < .8) - 9 * (P[..., 2] >= .8))
    rostro(p, mujer=True, edad=.7); pelo(p, 'mono', 1300); manos(p); torso(p, DAMA, 1.12, bajo=.86, arruga=.8, hombro=1.04)
    p.malla(f, (-.27, -.23, .37), (.27, .23, 1.01), .0105, ABAJO, falda, meta=1300, material=TELA); pantorrillas = lambda P: hilo(np.stack([np.abs(P[..., 0]), P[..., 1], P[..., 2]], -1), [(.095, .004, .52), (.098, -.014, .32), (.1, -.012, .08)], [.052, .05, .036]); p.malla(pantorrillas, (-.16, -.08, .07), (.16, .07, .55), .0085, PELO, pierna, meta=380, material=TELA); zapatos(p)
    chal = lambda P: (lambda t: corte(np.maximum(torre(P, [(1.08, .3, .212, 0), (1.24, .288, .2, 0), (1.34, .272, .166, -.006), (1.4, .21, .122, -.01), (1.43, .125, .092, -.012), (1.485, .076, .074, -.012)]) + .009 * np.sin(t * 11 + P[..., 2] * 22) * paso(1.45, 1.2, P[..., 2]), -(torre(P, [(1.08, .3, .212, 0), (1.24, .288, .2, 0), (1.34, .272, .166, -.006), (1.4, .21, .122, -.01), (1.43, .125, .092, -.012), (1.485, .076, .074, -.012)]) + .02)), 1.12 + .13 * np.abs(np.sin(t)) * (P[..., 1] < 0) + .0 - P[..., 2] + .12 * (P[..., 1] > 0) * np.abs(P[..., 0]) / .2, .006))(np.arctan2(P[..., 0], P[..., 1])); p.malla(chal, (-.3, -.24, 1.08), (.3, .22, 1.52), .0092, EXTRA, lambda P: (clase(2), np.clip(P[:, 0] / .2, -1, 1), .3 * paso(.12, .28, np.abs(P[:, 0])), 0), meta=1200, material=TELA)
def oficinista(p):
    solapa = lambda P, d: junta(quita(d, caja(P, (0, .16, 1.0), (.0035, .09, .55), .002), .006), np.maximum(hilo(np.stack([np.abs(P[..., 0]), P[..., 1], P[..., 2]], -1), [(.062, .058, 1.47), (.075, .115, 1.36), (.02, .142, 1.16)], [.016, .02, .006]), d - .009), .006)
    def cola(P): t = np.arctan2(P[..., 0], P[..., 1]); d = torre(P, [(.52, .232, .165, 0), (.75, .205, .146, 0), (.93, .185, .132, 0), (1.05, .17, .122, .002)]) + paso(1, .55, P[..., 2]) * .009 * np.sin(t * 9 + 1); d = np.maximum(d, -(d + .02) * (P[..., 2] < .9) - 9 * (P[..., 2] >= .9)); return quita(d, caja(P, (0, .17, .75), (.006, .1, .3), .003), .01)
    rostro(p, barba=.35); pelo(p, 'corto'); manos(p); pantalon(p, .95); zapatos(p, prenda=PELO); torso(p, ancho=1.08, bajo=.96, arruga=.6, extra=solapa, hombro=1.1); p.malla(cola, (-.26, -.19, .53), (.26, .19, 1.06), .01, ARRIBA, falda, meta=1100, material=TELA); p.malla(lambda P: torre(P, [(1.06, .182, .134, .003), (1.095, .183, .135, .004)]) - .004, (-.2, -.15, 1.04), (.2, .16, 1.12), .0092, EXTRA, tronco, meta=220, material=TELA); bufanda(p)
def artista(p):
    abierta = lambda P, d: junta(quita(d, caja(P, (0, .15, 1.1), (.03, .06, .4), .01), .01), np.maximum(np.abs(P[..., 2] - .905) - .022, d - .006), .006); rostro(p, barba=.8, nariz=1.08); barbado(p); pelo(p, 'calvo', 420); sombrero(p, 'gorro'); manos(p); pantalon(p, .88); zapatos(p, bota=True); torso(p, ancho=1.0, prenda=EXTRA, meta=500, hombro=0, extra=lambda P, d: np.maximum(d, np.abs(P[..., 0]) - .092)); torso(p, ancho=1.1, bajo=.86, extra=abierta, arruga=1.3, hombro=1.08); cuello(p, 'redondo', EXTRA); cuello(p, 'parado', ARRIBA, meta=260)
def cuentero(p):
    chaleco = lambda P, d: corte(quita(d, caja(P, (0, .15, 1.36), (.05, .07, .12), .01), .02), np.abs(P[..., 0]) - .148, .01); rostro(p, barba=.6, nariz=1.12); barbado(p); pelo(p, 'corto', 900); sombrero(p, 'boina'); manos(p); pantalon(p, 1.0); zapatos(p, bota=True); torso(p, ancho=1.02, prenda=EXTRA, meta=2000, hombro=1.14, hasta=.99, arruga=1.3); torso(p, ancho=1.09, bajo=.9, extra=chaleco, arruga=.5, cuello=1.44, hombro=0, meta=700)
    cuello(p, 'camisa', EXTRA, meta=220)
    for s in (-1, 1): p.malla(lambda P, s=s: hilo(P, [(s * .243, .008, 1.05), (s * .254, .022, .92)], [.034, .025]), (min(s * .2, s * .3), -.03, .9), (max(s * .2, s * .3), .065, 1.06), .006, PIEL, brazo, meta=120)
def viajera(p):
    """Quien juega: chaqueta de lluvia y morral amarillo."""
    cierre = lambda P, d: junta(quita(d, caja(P, (0, .15, 1.15), (.003, .06, .4), .002), .005), np.maximum(np.abs(P[..., 2] - .9) - .014, d - .007), .005); rostro(p); pelo(p, 'rizado', 1500); manos(p); pantalon(p, .96); zapatos(p, bota=True); torso(p, ancho=1.08, extra=cierre, arruga=.9, hombro=1.12); capota(p); morral(p, 1500)


PERSONAJES = {f.__name__: f for f in (estudiante, universitaria, abuelo, senora, oficinista, artista, cuentero, viajera)}


def escribir(ruta, nombres):
    vistas, accesos, mallas, nodos, trozos, largo = [], [], [], [], [], 0
    def sumar(a, tipo, destino, norma=False):
        nonlocal largo
        b = a.tobytes(); b += b'\0' * (-len(b) % 4); vistas.append({'buffer': 0, 'byteOffset': largo, 'byteLength': len(b), 'target': destino, **({'byteStride': a.itemsize * a.shape[1]} if a.ndim > 1 else {})}); largo += len(b); trozos.append(b)
        accesos.append({'bufferView': len(vistas) - 1, 'componentType': {'f4': 5126, 'i1': 5120, 'u1': 5121, 'u4': 5125, 'u2': 5123}[a.dtype.str[1:]], 'count': len(a), 'type': tipo, **({'normalized': True} if norma else {}), **({'min': a.min(0).tolist(), 'max': a.max(0).tolist()} if tipo == 'VEC3' and a.dtype == np.float32 else {})}); return len(accesos) - 1
    for nombre in nombres:
        t = time.time(); p = Persona(nombre); PERSONAJES[nombre](p); cuenta = []
        for nivel, k in (('a', 1), ('b', .17), ('c', .045)):
            pos, nor, uv, c0, c1, h, ind = p.cocer(k); cuenta.append(len(ind) // 3)
            if len(pos) < 65536: ind = ind.astype(np.uint16)
            mallas.append({'name': f'{nombre}_{nivel}', 'primitives': [{'attributes': {'POSITION': sumar(pos, 'VEC3', 34962), 'NORMAL': sumar(nor, 'VEC3', 34962, True), 'TEXCOORD_0': sumar(uv, 'VEC2', 34962), 'COLOR_0': sumar(c0, 'VEC4', 34962, True), 'COLOR_1': sumar(c1, 'VEC4', 34962, True), '_HUESO': sumar(h, 'VEC4', 34962, True)}, 'indices': sumar(ind, 'SCALAR', 34963)}]}); nodos.append({'name': f'{nombre}_{nivel}', 'mesh': len(mallas) - 1})
        for ob, *_ in p.partes: bpy.data.objects.remove(ob)
        print(f'{nombre:16s} {cuenta[0]:6d} {cuenta[1]:5d}  {time.time() - t:.1f} s', flush=True)
    doc = {'asset': {'version': '2.0', 'generator': 'taller de Bogotá'}, 'extensionsUsed': ['KHR_mesh_quantization'], 'extensionsRequired': ['KHR_mesh_quantization'], 'scene': 0, 'scenes': [{'nodes': list(range(len(nodos)))}], 'nodes': nodos, 'meshes': mallas, 'accessors': accesos, 'bufferViews': vistas, 'buffers': [{'byteLength': largo}]}
    j = json.dumps(doc, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); b = b''.join(trozos)
    with open(ruta, 'wb') as s: s.write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(b)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(b), b'BIN\0') + b)


if __name__ == '__main__':
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    pedidos = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; salida = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'arte', 'piezas', 'personas.glb')
    if pedidos and pedidos[0].endswith('.glb'): salida = pedidos.pop(0)
    escribir(salida, pedidos or list(PERSONAJES)); print(f'{os.path.getsize(salida) / 1e6:.2f} MB')
