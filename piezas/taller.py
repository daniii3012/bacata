"""Taller: convierte partes simples en piezas con bisel, sombra propia, canto gastado y dos niveles de detalle.

Medidas en metros. `x` va a lo largo del muro, `f` hacia afuera del muro y `z` hacia arriba.
Sale un .glb con dos mallas por pieza: `<nombre>_a` completa y `<nombre>_b` sencilla.
COLOR_0 = sombra propia, canto gastado, azar de la parte, material. COLOR_1 = color propio.
"""
import json, math, random, struct
import bmesh, bpy
import numpy as np
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

MATERIALES = ['panete', 'pintada', 'madera', 'teja', 'piedra', 'empedrado', 'laja', 'tablon', 'adobe', 'hierro', 'tela', 'tierra', 'vidrio', 'hoja', 'luz', 'liso', 'agua', 'impreso', 'ladrillo', 'bloque', 'concreto', 'enchape', 'lamina', 'esmalte', 'canteria', 'estuco', *(f'juego{i}' for i in range(26, 32)), 'vitral', 'oro', 'ofrenda', 'lumbre']
IND = {n: i for i, n in enumerate(MATERIALES)}
V = lambda x, f, z: Vector((x, -f, z))


def hexa(c):
    return tuple(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))


class Pieza:
    """Una pieza en construcción. `fino=True` marca lo que se omite en el nivel sencillo."""

    def __init__(self, nombre, nivel, pared=True, piso=False, alcance=.55):
        self.nombre, self.nivel, self.pared, self.piso, self.alcance = nombre, nivel, pared, piso, alcance
        self.azar = random.Random(nombre); self.partes = []; self.marco = Matrix.Identity(4)

    @property
    def sencilla(self): return self.nivel == 'b'

    def mover(self, x=0, f=0, z=0, giro=0, cabeceo=0, ladeo=0, escala=1):
        """Todo lo que se agregue después va en este marco. Giro sobre la vertical, en grados."""
        self.marco = Matrix.Translation(V(x, f, z)) @ Euler((math.radians(cabeceo), math.radians(ladeo), math.radians(giro))).to_matrix().to_4x4() @ Matrix.Scale(escala, 4); return self

    def _sumar(self, bm, mat, veta, color, local=None, bisel=0, segmentos=1, gastado=None, suave=38, corrido=True, normales=None):
        sello = bm.faces.layers.int.new('canto')
        if bisel and not self.sencilla:
            bordes = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .5]
            if bordes:
                for f in bmesh.ops.bevel(bm, geom=bordes, offset=bisel, segments=segmentos, profile=.6, affect='EDGES', clamp_overlap=True)['faces']: f[sello] = 1
        bm.normal_update()
        for f in bm.faces: f.smooth = True
        for e in bm.edges: e.smooth = len(e.link_faces) < 2 or e.calc_face_angle(0) < math.radians(suave)
        uv = bm.loops.layers.uv.new('uv'); corre = (self.azar.random() * 7, self.azar.random() * 7) if corrido else (0, 0)
        ejes = {'x': (Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((1, 0, 0))), 'y': (Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0))), 'z': (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)))}[veta]
        for f in bm.faces:
            n = f.normal; a, b, l = ejes; en_punta = abs(n.dot(l)) > .8
            u, v = ((a, b) if en_punta else (b if abs(n.dot(a)) > abs(n.dot(b)) else a, l))
            for c in f.loops: c[uv].uv = (c.vert.co.dot(u) + corre[0], c.vert.co.dot(v) + corre[1])
        m = self.marco @ (local or Matrix.Identity(4)); bm.transform(m); bm.normal_update()
        tinte = self.azar.random(); me = bpy.data.meshes.new('p'); bm.to_mesh(me); cantos = np.zeros(len(me.polygons), np.int32); me.attributes['canto'].data.foreach_get('value', cantos); bm.free()
        self.partes.append((me, mat, tinte, hexa(color) if isinstance(color, str) else color, cantos if gastado is None else np.full(len(cantos), gastado, np.int32), normales)); return self

    @staticmethod
    def _local(x, f, z, giro=0, cabeceo=0, ladeo=0): return Matrix.Translation(V(x, f, z)) @ Euler((math.radians(cabeceo), math.radians(ladeo), math.radians(giro))).to_matrix().to_4x4()

    def caja(self, mat, en, tam, giro=0, cabeceo=0, ladeo=0, bisel=.008, veta=None, color='#ffffff', fino=False, afina=None, segmentos=1):
        """Caja centrada en `en` = (x, f, z), de tamaño (ancho, fondo, alto). `afina` encoge la cara de arriba."""
        if fino and self.sencilla: return self
        w, d, h = tam; bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); k = afina or (1, 1)
        for v in bm.verts: s = v.co.z > 0; v.co = Vector((v.co.x * w * (k[0] if s else 1), v.co.y * d * (k[1] if s else 1), v.co.z * h))
        return self._sumar(bm, mat, veta or 'xyz'[max(range(3), key=lambda i: tam[i])], color, self._local(*en, giro, cabeceo, ladeo), min(bisel, min(tam) * .32), segmentos)

    def moldura(self, mat, en, perfil, largo, eje='x', giro=0, cabeceo=0, ladeo=0, bisel=0, color='#ffffff', fino=False, suave=30, cerrar=True):
        """Perfil [(f, z), …] corrido a lo largo de `x`."""
        if fino and self.sencilla: return self
        if self.sencilla and len(perfil) > 8: perfil = perfil[::2] + ([perfil[-1]] if len(perfil) % 2 == 0 else [])
        bm = bmesh.new(); a = [bm.verts.new(V(-largo / 2, f, z)) for f, z in perfil]; b = [bm.verts.new(V(largo / 2, f, z)) for f, z in perfil]; n = len(perfil)
        for i in range(n if cerrar else n - 1): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
        if cerrar: bm.faces.new(a[::-1]); bm.faces.new(b)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return self._sumar(bm, mat, 'x', color, self._local(*en, giro, cabeceo, ladeo), bisel, suave=suave)

    def placa(self, mat, en, contorno, grosor, giro=0, cabeceo=0, ladeo=0, bisel=.006, color='#ffffff', fino=False, veta='z', suave=30):
        """Contorno [(x, z), …] con grosor hacia afuera del muro."""
        if fino and self.sencilla: return self
        bm = bmesh.new(); a = [bm.verts.new(V(x, 0, z)) for x, z in contorno]; b = [bm.verts.new(V(x, grosor, z)) for x, z in contorno]; n = len(contorno)
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
        bm.faces.new(a[::-1]); bm.faces.new(b); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return self._sumar(bm, mat, veta, color, self._local(*en, giro, cabeceo, ladeo), bisel, suave=suave)

    def torno(self, mat, en, perfil, lados=12, giro=0, cabeceo=0, ladeo=0, color='#ffffff', fino=False, arco=(0, 360), suave=42, tapas=True, escala=None):
        """Perfil [(radio, z), …] girado sobre su eje. `escala` lo aplasta en sus propios ejes, antes de voltearlo."""
        if fino and self.sencilla: return self
        if self.sencilla:
            lados = max(5, lados // 2)
            if len(perfil) > 5: perfil = [perfil[0]] + perfil[2:-2:3] + [perfil[-1]]
        bm = bmesh.new(); todo = abs(arco[1] - arco[0]) >= 360; pasos = lados if todo else lados + 1; aros = []
        for r, z in perfil: aros.append([bm.verts.new((max(r, 1e-4) * math.cos(t), max(r, 1e-4) * math.sin(t), z)) for t in (math.radians(arco[0] + (arco[1] - arco[0]) * i / lados) for i in range(pasos))])
        for p, q in zip(aros, aros[1:]):
            for i in range(lados): j = (i + 1) % pasos; bm.faces.new((p[i], p[j], q[j], q[i]))
        if tapas and todo:
            if perfil[0][0] > .002: bm.faces.new(aros[0][::-1])
            if perfil[-1][0] > .002: bm.faces.new(aros[-1])
        if escala:
            for v in bm.verts: v.co = Vector(c * k for c, k in zip(v.co, escala))
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return self._sumar(bm, mat, 'z', color, self._local(*en, giro, cabeceo, ladeo), suave=suave, gastado=0)

    def tubo(self, mat, puntos, radio, lados=6, color='#ffffff', fino=False, cerrado=False):
        """Varilla por puntos (x, f, z). `radio` puede ser una lista."""
        if fino and self.sencilla: return self
        if self.sencilla: lados = 3 if lados <= 6 else 4
        if self.sencilla and len(puntos) > 6: puntos = puntos[::2] + ([puntos[-1]] if len(puntos) % 2 == 0 else [])
        pts = [V(*p) for p in puntos]; radios = radio if isinstance(radio, (list, tuple)) else [radio] * len(pts)
        if len(radios) != len(pts): radios = [radios[round(i * (len(radios) - 1) / (len(pts) - 1))] for i in range(len(pts))]
        bm = bmesh.new(); aros = []; ref = None
        for i, p in enumerate(pts):
            a = pts[i - 1] if i or cerrado else p; b = pts[(i + 1) % len(pts)] if i + 1 < len(pts) or cerrado else p; t = (b - a).normalized()
            if ref is None: ref = t.orthogonal().normalized()
            ref = (ref - t * ref.dot(t)).normalized(); o = t.cross(ref); aros.append([bm.verts.new(p + (ref * math.cos(k) + o * math.sin(k)) * radios[i]) for k in (2 * math.pi * j / lados + math.pi / lados for j in range(lados))])
        for i in range(len(aros) - (0 if cerrado else 1)):
            p, q = aros[i], aros[(i + 1) % len(aros)]
            for j in range(lados): bm.faces.new((p[j], p[(j + 1) % lados], q[(j + 1) % lados], q[j]))
        if not cerrado: bm.faces.new(aros[0][::-1]); bm.faces.new(aros[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return self._sumar(bm, mat, 'z', color, suave=65, gastado=0)

    def malla(self, mat, puntos, caras, color='#ffffff', bisel=0, suave=40, veta='z', fino=False, corrido=True):
        if fino and self.sencilla: return self
        bm = bmesh.new(); vs = [bm.verts.new(V(*p)) for p in puntos]
        for c in caras: bm.faces.new([vs[i] for i in c])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return self._sumar(bm, mat, veta, color, bisel=bisel, suave=suave, corrido=corrido)

    def lamina(self, mat, en, ancho, alto, giro=0, cabeceo=0, color='#ffffff', fino=False):
        """Plano con uv de 0 a 1: vidrios y láminas impresas."""
        if fino and self.sencilla: return self
        bm = bmesh.new(); q = [bm.verts.new(V(x * ancho / 2, 0, z * alto / 2)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; bm.faces.new(q); self._sumar(bm, mat, 'z', color, self._local(*en, giro, cabeceo), gastado=0, corrido=False)
        me = self.partes[-1][0]; me.uv_layers[0].data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); return self

    def mata(self, centro, radios, cuantas, largo, colores, flor=None, flores=0, caida=0, semilla=0):
        """Follaje: hojas dobladas repartidas en un volumen, con la luz del volumen entero."""
        r = random.Random(f'{self.nombre}{semilla}'); c = V(*centro); k = 3.2 if self.sencilla else 1; bm = bmesh.new(); tonos = []; normales = []
        def hoja(p, hacia, n, l, a, tono):
            lado = hacia.cross(n).normalized() * a; q = [p, p + hacia * l * .45 + lado + n * l * .05, p + hacia * l, p + hacia * l * .45 - lado + n * l * .05]; vs = [bm.verts.new(v) for v in q]; medio = bm.verts.new(p + hacia * l * .45 - n * l * .1)
            for t in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)) if not self.sencilla else ((0, 1, 2), (0, 2, 3)): bm.faces.new([(vs + [medio])[i] for i in t])
            m = 4 if not self.sencilla else 2; tonos.extend([tono] * m); normales.extend([n] * m)
        for i in range(max(3, int(cuantas / k ** 1.7))):
            while True:
                d = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)))
                if .1 < d.length <= 1: break
            d = d.normalized() * (d.length ** .45); p = c + Vector((d.x * radios[0], d.y * radios[1], d.z * radios[2])); n = (d + Vector((0, 0, .55))).normalized(); hacia = (d * .7 + Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.6, .7) - caida))).normalized(); hacia = (hacia - n * hacia.dot(n) * .6).normalized()
            esflor = i < flores / k ** 1.7; hoja(p + (d * largo * .5 if esflor else Vector()), hacia, n, largo * k * r.uniform(.7, 1.25) * (.6 if esflor else 1), largo * k * r.uniform(.3, .42) * (.9 if esflor else 1), hexa(flor if esflor else r.choice(colores)))
        bm.verts.ensure_lookup_table(); sello = bm.faces.layers.int.new('canto'); bm.loops.layers.uv.new('uv'); bm.transform(self.marco)
        giro = self.marco.to_3x3(); me = bpy.data.meshes.new('p'); bm.to_mesh(me); bm.free(); self.partes.append((me, 'hoja', r.random(), tonos, np.zeros(len(me.polygons), np.int32), [(giro @ n).normalized() for n in normales])); return self

    # Salida ------------------------------------------------------------------
    def cocer(self, rayos=22):
        """Junta las partes en arreglos listos, con la sombra propia ya calculada."""
        vs, caras, base = [], [], 0
        for me, *_ in self.partes:
            if _[0] in ('vidrio',): continue
            co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); vs += [Vector(p) for p in co]; caras += [[base + i for i in p.vertices] for p in me.polygons]; base += len(co)
        lo = np.min([v[:] for v in vs], 0) if vs else np.zeros(3); hi = np.max([v[:] for v in vs], 0) if vs else np.ones(3)
        if self.pared: n = len(vs); vs += [Vector((lo[0] - 2, .012, lo[2] - 2)), Vector((hi[0] + 2, .012, lo[2] - 2)), Vector((hi[0] + 2, .012, hi[2] + 2)), Vector((lo[0] - 2, .012, hi[2] + 2))]; caras.append([n, n + 1, n + 2, n + 3])
        if self.piso: n = len(vs); vs += [Vector((lo[0] - 2, lo[1] - 2, -.004)), Vector((hi[0] + 2, lo[1] - 2, -.004)), Vector((hi[0] + 2, hi[1] + 2, -.004)), Vector((lo[0] - 2, hi[1] + 2, -.004))]; caras.append([n, n + 1, n + 2, n + 3])
        arbol = BVHTree.FromPolygons(vs, caras) if caras else None
        direcciones = [Vector((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z)) for z, a in ((1 - 2 * (i + .5) / 64, i * 2.39996) for i in range(64))]
        filas = []
        for me, mat, tinte, propio, cantos, normales in self.partes:
            me.calc_loop_triangles(); nl = len(me.loops); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
            vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi); no = np.empty(nl * 3, np.float32); me.corner_normals.foreach_get('vector', no); no = no.reshape(-1, 3)
            uv = np.empty(nl * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); deCara = np.empty(nl, np.int32)
            for p in me.polygons: deCara[p.loop_start:p.loop_start + p.loop_total] = p.index
            if normales is not None: no = np.array([normales[i][:] for i in deCara], np.float32)
            luz = np.ones(len(co), np.float32)
            if arbol and mat not in ('vidrio', 'luz', 'impreso', 'agua', 'vitral', 'lumbre'):
                media = np.zeros_like(co); np.add.at(media, vi, no); media /= np.linalg.norm(media, axis=1, keepdims=True) + 1e-9
                for i, (p, n) in enumerate(zip(co, media)):
                    n = Vector(n); o = Vector(p) + n * .004; tapado = usados = 0
                    for d in direcciones:
                        c = d.dot(n)
                        if c < .12: continue
                        usados += c; golpe = arbol.ray_cast(o, d, self.alcance)
                        if golpe[0] is not None: tapado += c * (1 - golpe[3] / self.alcance) ** .7
                    luz[i] = 1 - tapado / max(usados, 1e-6)
            tri = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('loops', tri)
            propios = np.array(propio, np.float32)[deCara] if isinstance(propio, list) else np.broadcast_to(np.array(propio, np.float32), (nl, 3))
            c0 = np.stack([np.clip(luz[vi], 0, 1) * 255, cantos[deCara] * 255., np.full(nl, tinte * 255), np.full(nl, IND[mat])], 1).round().astype(np.uint8); c1 = np.concatenate([propios * 255, np.full((nl, 1), 255)], 1).round().astype(np.uint8)
            pos = np.stack([co[vi][:, 0], co[vi][:, 2], -co[vi][:, 1]], 1); nor = np.stack([no[:, 0], no[:, 2], -no[:, 1]], 1); nor = np.concatenate([(nor * 127).round().astype(np.int8), np.zeros((nl, 1), np.int8)], 1)
            filas.append((pos.astype(np.float32), nor, uv.astype(np.float32), c0, c1, tri)); bpy.data.meshes.remove(me)
        pos, nor, uv, c0, c1 = (np.concatenate([f[i] for f in filas]) for i in range(5)); ind, n = [], 0
        for f in filas: ind.append(f[5] + n); n += len(f[0])
        ind = np.concatenate(ind); clave = np.concatenate([pos.round(5).view(np.uint8).reshape(n, -1), nor.view(np.uint8), uv.round(4).view(np.uint8).reshape(n, -1), c0, c1], 1); clave = np.ascontiguousarray(clave).view(np.dtype((np.void, clave.shape[1]))).ravel()
        _, primero, inverso = np.unique(clave, return_index=True, return_inverse=True); return pos[primero], nor[primero], uv[primero], c0[primero], c1[primero], inverso.ravel()[ind].astype(np.uint32)


def escribir(ruta, piezas, extra=None):
    """`piezas` = [(nombre, función(p), opciones)]. Escribe los dos niveles de cada una en un solo .glb."""
    vistas, accesos, mallas, nodos, trozos, largo, cuenta = [], [], [], [], [], 0, {}
    def sumar(a, tipo, destino, norma=False):
        nonlocal largo
        b = a.tobytes(); b += b'\0' * (-len(b) % 4); vistas.append({'buffer': 0, 'byteOffset': largo, 'byteLength': len(b), 'target': destino, **({'byteStride': a.itemsize * a.shape[1]} if a.ndim > 1 else {})}); largo += len(b); trozos.append(b)
        accesos.append({'bufferView': len(vistas) - 1, 'componentType': {'f4': 5126, 'i1': 5120, 'u1': 5121, 'u4': 5125, 'u2': 5123}[a.dtype.str[1:]], 'count': len(a), 'type': tipo, **({'normalized': True} if norma else {}), **({'min': a.min(0).tolist(), 'max': a.max(0).tolist()} if tipo == 'VEC3' and a.dtype == np.float32 else {})}); return len(accesos) - 1
    for nombre, hacer, op in piezas:
        for nivel in 'ab':
            p = Pieza(nombre, nivel, **{k: v for k, v in op.items() if k in ('pared', 'piso', 'alcance')}); hacer(p); pos, nor, uv, c0, c1, ind = p.cocer(); cuenta.setdefault(nombre, []).append(len(ind) // 3)
            if len(pos) < 65536: ind = ind.astype(np.uint16)
            mallas.append({'name': f'{nombre}_{nivel}', 'primitives': [{'attributes': {'POSITION': sumar(pos, 'VEC3', 34962), 'NORMAL': sumar(nor, 'VEC3', 34962, True), 'TEXCOORD_0': sumar(uv, 'VEC2', 34962), 'COLOR_0': sumar(c0, 'VEC4', 34962, True), 'COLOR_1': sumar(c1, 'VEC4', 34962, True)}, 'indices': sumar(ind, 'SCALAR', 34963)}]})
            nodos.append({'name': f'{nombre}_{nivel}', 'mesh': len(mallas) - 1, **({'extras': op['datos']} if nivel == 'a' and 'datos' in op else {})})
    doc = {'asset': {'version': '2.0', 'generator': 'taller de Bogotá'}, 'extensionsUsed': ['KHR_mesh_quantization'], 'extensionsRequired': ['KHR_mesh_quantization'], 'scene': 0, 'scenes': [{'nodes': list(range(len(nodos)))}], 'nodes': nodos, 'meshes': mallas, 'accessors': accesos, 'bufferViews': vistas, 'buffers': [{'byteLength': largo}]}
    j = json.dumps(doc, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); b = b''.join(trozos)
    with open(ruta, 'wb') as s: s.write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(b)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(b), b'BIN\0') + b)
    from compacto import compactar
    compactar(ruta); return cuenta
