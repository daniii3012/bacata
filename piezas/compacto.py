"""Compacta los .glb del taller para que viajen livianos: posiciones en 16 bits, diferencias entre vértices vecinos y gzip.

El .glb queda como archivo de trabajo; el juego lee el .pza, que abre `src/piezas/compacto.ts`.
    blender -b -P piezas/compacto.py -- [nombre ...]
"""
import gzip, json, struct, sys
from pathlib import Path
import numpy as np

# Estos los lee el juego tal cual, con sus propios atributos.
APARTE = ('flora', 'personas', 'vecinos')
ARTE = Path(__file__).resolve().parents[1]/'public/arte/piezas'
TIPO = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
LARGO = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def abrir(ruta):
    """Mallas de un .glb: (nombre, atributos, índices)."""
    b = Path(ruta).read_bytes()
    n = struct.unpack('<I', b[12:16])[0]
    doc, base = json.loads(b[20:20+n]), 28+n

    def leer(i):
        a = doc['accessors'][i]
        v = doc['bufferViews'][a['bufferView']]
        t, k = np.dtype(TIPO[a['componentType']]), LARGO[a['type']]
        paso, o = v.get('byteStride', t.itemsize*k), base+v.get('byteOffset', 0)+a.get('byteOffset', 0)
        return np.ndarray((a['count'], k), t, b, o, (paso, t.itemsize)).copy()
    for nodo in doc['nodes']:
        q = doc['meshes'][nodo['mesh']]['primitives'][0]
        yield nodo['name'], {k: leer(i) for k, i in q['attributes'].items()}, leer(q['indices']).ravel().astype(np.int64)


def saltos(a, bits):
    """Diferencia con el vértice anterior, en zigzag y con los bytes separados por peso."""
    a = a.astype(np.int64)
    d = np.diff(a, prepend=0)
    m = 1 << bits
    d = (d+m//2) % m-m//2
    z = np.where(d < 0, -2*d-1, 2*d)
    return b''.join(((z >> s) & 255).astype(np.uint8).tobytes() for s in range(0, bits, 8))


def compactar(ruta):
    ruta, cabeza, cuerpo = Path(ruta), [], []
    if ruta.stem in APARTE:
        return ruta
    for nombre, a, ind in abrir(ruta):
        # Los vértices se ordenan como los van pidiendo los triángulos: así los vecinos quedan seguidos.
        _, primero, inv = np.unique(ind, return_index=True, return_inverse=True)
        orden = np.argsort(primero)
        lugar = np.empty(len(orden), np.int64)
        lugar[orden] = np.arange(len(orden))
        usados = ind[np.sort(primero)]
        ind = lugar[inv.ravel()]
        pos, uv = a['POSITION'][usados].astype(np.float64), a['TEXCOORD_0'][usados].astype(np.float64)
        ficha = {'n': nombre, 'v': len(pos), 'i': len(ind)}
        for clave, datos in (('p', pos), ('t', uv)):
            lo, hi = datos.min(0), datos.max(0)
            paso = np.maximum((hi-lo)/65535, 1e-9)
            ficha[clave] = [*map(float, lo), *map(float, paso)]
            e = np.clip(np.round((datos-lo)/paso), 0, 65535)
            cuerpo += [saltos(e[:, j], 16) for j in range(e.shape[1])]
        for clave, k in (('NORMAL', 3), ('COLOR_0', 4), ('COLOR_1', 3)):
            d = a[clave][usados]
            cuerpo += [saltos(d[:, j], 8) for j in range(k)]
        cuerpo.append(saltos(ind, 24))
        cabeza.append(ficha)
    j = json.dumps(cabeza, separators=(',', ':')).encode()
    sale = ruta.with_suffix('.pza')
    sale.write_bytes(gzip.compress(struct.pack('<I', len(j))+j+b''.join(cuerpo), 9, mtime=0))
    return sale


if __name__ == '__main__':
    pedidos = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for r in sorted(ARTE.glob('*.glb')):
        if (r.stem in pedidos) if pedidos else r.stem not in APARTE:
            s = compactar(r)
            print(f'{r.stem:14} {r.stat().st_size/1e6:6.1f} MB → {s.stat().st_size/1e6:5.1f} MB')
