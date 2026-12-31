"""Formas libres para motos y gente: bultos por secciones, tubos con arruga y prendas cosidas en una sola tela."""
import math

import bmesh
import bpy
from taller_blender import Guia, V, clamp, mezcla


def curva(pts, n):
    """Catmull-Rom que pasa por todos los puntos, con `n` muestras. Sirve para puntos de cualquier dimensión."""
    if len(pts) == 2:
        return [tuple(mezcla(a, b, i / (n - 1)) for a, b in zip(*pts)) for i in range(n)]
    p = [tuple(2 * a - b for a, b in zip(pts[0], pts[1]))] + list(pts) + [tuple(2 * a - b for a, b in zip(pts[-1], pts[-2]))]
    fuera = []
    for i in range(n):
        s = i / (n - 1) * (len(pts) - 1)
        k = min(int(s), len(pts) - 2)
        t = s - k
        a, b, c, d = p[k:k + 4]
        fuera.append(tuple(0.5 * (2 * q1 + (q2 - q0) * t + (2 * q0 - 5 * q1 + 4 * q2 - q3) * t * t + (3 * q1 - q0 - 3 * q2 + q3) * t ** 3) for q0, q1, q2, q3 in zip(a, b, c, d)))
    return fuera


def _evaluar(bm, mods):
    me = bpy.data.meshes.new('_c')
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new('_c', me)
    bpy.context.collection.objects.link(obj)
    for tipo, datos in mods:
        m = obj.modifiers.new(tipo, tipo)
        for k, v in datos.items():
            setattr(m, k, v)
    fino = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.meshes.remove(me)
    bm = bmesh.new()
    bm.from_mesh(fino)
    bpy.data.meshes.remove(fino)
    return bm


def _guia(bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    b2 = bm.copy()
    bmesh.ops.triangulate(b2, faces=b2.faces)
    b2.normal_update()
    me = bpy.data.meshes.new('_g')
    b2.to_mesh(me)
    b2.free()
    return Guia(me)


def bulto(malla, filas, fin, color, nivel=2, filo_fila=None, filo_columna=None, tapas=True, espejo=False, entero=False, angulo=48.0):
    """Cuerpo por secciones `filas[i][j] = (x, y, z)`. Por defecto es media sección (x >= 0) y se refleja; con `entero`, cada fila es un aro completo."""
    bm = bmesh.new()
    ni, nj = len(filas), len(filas[0])
    g = [[bm.verts.new(V(*p)) for p in f] for f in filas]
    vueltas = nj if entero else nj - 1
    for i in range(ni - 1):
        for j in range(vueltas):
            k = (j + 1) % nj
            bm.faces.new((g[i][j], g[i][k], g[i + 1][k], g[i + 1][j]))
    if tapas:
        bm.faces.new(g[0][::-1])
        bm.faces.new(g[-1])
    capa = bm.edges.layers.float.new('crease_edge')
    for i in range(ni):
        for j in range(nj):
            if filo_fila and j < vueltas:
                bm.edges.get((g[i][j], g[i][(j + 1) % nj]))[capa] = filo_fila(i, j)
            if filo_columna and i < ni - 1:
                bm.edges.get((g[i][j], g[i + 1][j]))[capa] = filo_columna(i, j)
    mods = [] if entero else [('MIRROR', {'use_clip': True, 'merge_threshold': 0.0008})]
    bm = _evaluar(bm, mods + [('SUBSURF', {'levels': nivel, 'render_levels': nivel, 'use_creases': True})])
    guia = _guia(bm)
    if malla is not None:
        malla.agregar_bmesh(bm, fin, color, espejo=espejo, angulo_suave=angulo)
    else:
        bm.free()
    return guia


def cuna(malla, a, b, fin, color, bisel=0.003, espejo=False, segs=2):
    """Bloque de cuatro esquinas a cuatro esquinas: aspas, soportes y platinas que se adelgazan."""
    bm = bmesh.new()
    va, vb = [bm.verts.new(V(*p)) for p in a], [bm.verts.new(V(*p)) for p in b]
    bm.faces.new(va[::-1])
    bm.faces.new(vb)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((va[i], va[j], vb[j], vb[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bisel:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bisel, segments=segs, profile=0.55, affect='EDGES', clamp_overlap=True)
    malla.agregar_bmesh(bm, fin, color, espejo=espejo, angulo_suave=42.0)


def tripa(eje, gruesos, arruga=None, lados=26, pasos=48, ref=(1.0, 0.0, 0.0), romo=True):
    """Tubo cerrado por una curva, con sección ovalada `(a lo largo de ref, al través)` y pliegues `arruga(t, ángulo) -> metros`."""
    from mathutils import Vector
    pts, rad = [Vector(p) for p in curva(eje, pasos)], curva(gruesos, pasos)
    bm = bmesh.new()
    aros = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, pasos - 1)] - pts[max(i - 1, 0)]).normalized()
        u = Vector(ref) - t * Vector(ref).dot(t)
        u.normalize()
        w = t.cross(u)
        q = i / (pasos - 1)
        cierre = 1.0
        if romo:
            orilla = min(i, pasos - 1 - i)
            cierre = (0.62, 0.88)[orilla] if orilla < 2 else 1.0
        aro = []
        for j in range(lados):
            a = j / lados * math.tau
            d = arruga(q, a) if arruga else 0.0
            v = p + u * (math.cos(a) * (rad[i][0] * cierre + d)) + w * (math.sin(a) * (rad[i][1] * cierre + d))
            aro.append(bm.verts.new(V(*v)))
        aros.append(aro)
    for f, g in zip(aros, aros[1:]):
        for j in range(lados):
            k = (j + 1) % lados
            bm.faces.new((f[j], f[k], g[k], g[j]))
    bm.faces.new(aros[0][::-1])
    bm.faces.new(aros[-1])
    return bm


def bola(centro, radios, lados=20):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=lados, v_segments=lados // 2 + 2, radius=1.0)
    c = V(*centro)
    for v in bm.verts:
        v.co = c + type(c)((v.co.x * radios[0], v.co.y * radios[2], v.co.z * radios[1]))
    return bm


def reflejar(bm):
    b = bm.copy()
    for v in b.verts:
        v.co.x = -v.co.x
    bmesh.ops.reverse_faces(b, faces=b.faces)
    return b


def coser(malla, partes, fin, color, grano=0.008, suaviza=4, espejo=False, angulo=70.0):
    """Une varios cuerpos en una sola tela continua y la entrega con su guía para pegarle bolsillos, correas y letras."""
    junto = bmesh.new()
    for p in partes:
        me = bpy.data.meshes.new('_p')
        bmesh.ops.recalc_face_normals(p, faces=p.faces)
        p.to_mesh(me)
        p.free()
        junto.from_mesh(me)
        bpy.data.meshes.remove(me)
    bm = _evaluar(junto, [('REMESH', {'mode': 'VOXEL', 'voxel_size': grano, 'use_smooth_shade': True}), ('SMOOTH', {'factor': 0.5, 'iterations': suaviza})])
    guia = _guia(bm)
    if malla is not None:
        malla.agregar_bmesh(bm, fin, color, espejo=espejo, angulo_suave=angulo)
    else:
        bm.free()
    return guia


def pliegues(*lista, fuerza=1.9):
    """Arrugas de tela: cada `(t, ángulo, ancho en t, abertura, hondo)` es un doblez que da media vuelta."""
    def f(t, a):
        d = 0.0
        for t0, a0, w, abre, h in lista:
            da = math.atan2(math.sin(a - a0), math.cos(a - a0))
            k = math.exp(-(da / abre) ** 2)
            s = (t - t0 - 0.35 * w * math.sin(da * 2.0)) / w
            d += h * k * (math.exp(-s * s) - 0.75 * math.exp(-((s - 1.25) ** 2) * 1.2))
        return d * fuerza
    return f
