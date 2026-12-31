"""Lo que la gente lleva en la mano: tinto, celular, periódico, bastón, tiple…
Uso: blender -b --factory-startup -P piezas/gente/enseres.py

Cada cosa se modela derecha, donde queda la mano en su gesto, y después se devuelve a la mano en reposo:
así el vaso sale vertical, el celular mira a la cara y el bastón llega al piso.
Medidas en metros, en el marco de la persona: x a su derecha, frente hacia adelante, z arriba.
"""
import json, math, subprocess, sys
from pathlib import Path
import bpy
import numpy as np
AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parent), str(AQUI.parent / 'vecinos')]
import archivo
from taller import Pieza, IND
from companeros import bolsa, paraguas

CREMA, TINTA, HUMO = '#efe8d8', '#22201f', '#3a3d44'
F = lambda f: -f  # en el taller el frente de la pieza mira al revés que el de la persona


def tinto(p, m):
    """Vaso de cartón con su faja, a medio tomar."""
    x, f, z = m.lleva(.032); z -= .035
    p.torno('liso', (x, F(f), z), [(.0245, 0), (.034, .084), (.0352, .0845), (.0352, .087), (.0322, .087), (.0315, .07)], 18, color=CREMA)
    p.torno('liso', (x, F(f), z), [(.0275, .021), (.0318, .057)], 18, color='#a5562c', tapas=False); p.torno('liso', (x, F(f), z), [(.0005, .072), (.0312, .072)], 18, color='#2c1610', tapas=False)


def celular(p, m):
    """Pantalla hacia la palma abierta; la cámara, hacia los dedos."""
    n, arriba = m.palma, m.derecha(m.palma); lado = np.cross(arriba, n); c = m.q + n * .014 + arriba * .022
    def tabla(mat, w, h, g, d, color, r=.007):
        esquinas = [(sx * (w / 2 - (r if i % 2 == j else 0)), sy * (h / 2 - (0 if i % 2 == j else r))) for (sx, sy, j) in ((1, 1, 1), (-1, 1, 0), (-1, -1, 1), (1, -1, 0)) for i in (0, 1)]
        pts = [c + lado * a + arriba * b + n * (d + s * g / 2) for s in (1, -1) for a, b in esquinas]; k = len(esquinas)
        p.malla(mat, [(q[0], F(q[1]), q[2]) for q in pts], [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1)), *[(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)]], color=color, suave=20)
    tabla('esmalte', .072, .15, .0085, 0, TINTA); tabla('luz', .066, .141, .001, .0046, '#a9cfe4', .005); tabla('liso', .062, .03, .0008, .0053, '#f4efe2', .003); tabla('liso', .05, .012, .0008, .0053, '#3f7fa8', .002)
    for i in range(2): q = c + arriba * (.056 - i * .02) + lado * .021 - n * .0055; p.torno('liso', (q[0], F(q[1]), q[2]), [(.0001, -.004), (.0065, -.004), (.0065, .004), (.0001, .004)], 10, color='#0e0e12')


def empanada(p, m):
    x, f, z = m.lleva(.02); q = m.q + m.dedos * .035 + m.palma * .018
    n = 9; borde = [(math.cos(a) * .058, math.sin(a) * .042) for a in np.linspace(0, math.pi, n)]; u, v = m.derecha(m.palma), m.palma; w = np.cross(u, v); pts = [q + w * a + u * b + v * s * .013 * (1 - (b / .05) ** 2) for s in (1, -1) for a, b in borde]
    p.malla('liso', [(t[0], F(t[1]), t[2]) for t in pts], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1)), *[(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]], color='#c98a35', bisel=.004)
    r = [(-.05, -.012), (.05, -.012), (.056, .012), (.02, .024), (-.03, .02), (-.058, .01)]; pts = [q + w * a + u * b - v * .015 for a, b in r]; pts += [q + w * a + u * (b - .002) + v * .016 for a, b in r]
    p.malla('tela', [(t[0], F(t[1]), t[2]) for t in pts], [tuple(range(6)), tuple(range(11, 5, -1)), (0, 6, 7, 1)], color='#f3efe6')


def baston(p, m):
    x, f, z = m.q + A(0, 0, -.012); d = m.dedos * A(1, 1, 0); d = d / np.linalg.norm(d)
    asa = [(x - d[0] * .055, F(f - d[1] * .055), z - .018), (x - d[0] * .045, F(f - d[1] * .045), z), (x, F(f), z + .004), (x + d[0] * .035, F(f + d[1] * .035), z - .002), (x + d[0] * .052, F(f + d[1] * .052), z - .03)]
    p.tubo('madera', asa, .0125, 10, color='#8a5a34'); p.tubo('madera', [(x + d[0] * .05, F(f + d[1] * .05), z - .02), (x + d[0] * .045, F(f + d[1] * .045), z - .2), (x + d[0] * .05, F(f + d[1] * .05), .03)], .0105, 10, color='#8a5a34')
    p.tubo('hierro', [(x + d[0] * .05, F(f + d[1] * .05), z - .13), (x + d[0] * .05, F(f + d[1] * .05), z - .115)], .0128, 10, color='#c9b26a'); p.tubo('liso', [(x + d[0] * .05, F(f + d[1] * .05), .036), (x + d[0] * .05, F(f + d[1] * .05), .002)], .0145, 10, color=TINTA)


def colgada(p, m, hacer, asa, escala=1, vuelta=False, corre=.0):
    """Cuelga del puño cerrado una de las piezas aprobadas."""
    x, f, z = m.lleva(.018); p.mover(x + corre, F(f), z + (asa if vuelta else -asa) * escala - .012, 90, 0, 180 if vuelta else 0, escala); hacer(p); p.mover()


def periodico(p, m):
    """Abierto a dos páginas, con titulares, fotos y columnas."""
    w, h, z0, d, b = .262, .375, 1.105, .335, .275
    for s in (1, -1):
        hoja = lambda u, v, a=0: (s * u * w, F(d - (d - b) * u + .018 * math.sin(u * math.pi) - a), z0 + v * h + .012 * u)
        n = 6; pts = [hoja(i / n, v, a) for a in (0, .0035) for v in (0, 1) for i in range(n + 1)]; k = n + 1; caras = []
        for i in range(n): caras += [(i, i + 1, k + i + 1, k + i), (2 * k + i, 3 * k + i, 3 * k + i + 1, 2 * k + i + 1), (k + i, k + i + 1, 3 * k + i + 1, 3 * k + i), (i, 2 * k + i, 2 * k + i + 1, i + 1)]
        caras += [(n, 2 * k + n, 3 * k + n, k + n)]; p.malla('liso', pts, caras if s > 0 else [c[::-1] for c in caras], color='#e9e2d0', suave=60)
        def mancha(u0, u1, v0, v1, tono, cara):
            a = -.0012 if cara else .0047; q = [hoja(u, v, a) for u, v in ((u0, v0), ((u0 + u1) / 2, v0), (u1, v0), (u1, v1), ((u0 + u1) / 2, v1), (u0, v1))]; c = [(0, 1, 4, 5), (1, 2, 3, 4)]; p.malla('liso', q, c if (s > 0) == bool(cara) else [t[::-1] for t in c], color=tono, suave=60)
        for cara in (0, 1):
            mancha(.08, .92, .86, .94, '#2a2726' if s > 0 else '#7a2f26', cara); mancha(.08, .6, .795, .825, '#5a544e', cara); mancha(.5, .92, .46, .76, '#8d8a80' if cara else '#7d8a90', cara)
            for c, (a, z) in enumerate(((.08, .44), (.5, .92))):
                for i in range(9 if c == 0 else 5): mancha(a, z if i % 4 else z - .1, .71 - i * .07 if c == 0 else .39 - i * .07, .735 - i * .07 if c == 0 else .415 - i * .07, '#a29b8e', cara)


def libro(p, m):
    w, h, z0 = .125, .19, 1.02
    for s in (1, -1):
        def en(u, v, a): return (s * (u * w + .002), F(.3 + v * h * .62 - a * .78), z0 + v * h * .78 + .02 * math.sin(u * math.pi) + .012 * u + a * .62)
        for tono, a0, a1, m0 in (('#7a2f35', -.004, 0, 1.04), ('#efe6d0', 0, .012, 1)):
            n = 4; k = n + 1; pts = [en(i / n * m0, v, a) for a in (a0, a1) for v in (0, 1) for i in range(k)]; c = []
            for i in range(n): c += [(i, i + 1, k + i + 1, k + i), (2 * k + i, 3 * k + i, 3 * k + i + 1, 2 * k + i + 1), (k + i, k + i + 1, 3 * k + i + 1, 3 * k + i), (i, 2 * k + i, 2 * k + i + 1, i + 1)]
            c.append((n, 2 * k + n, 3 * k + n, k + n)); p.malla('liso', pts, [q[::-1] for q in c] if s > 0 else c, color=tono, suave=60)
        for i in range(11):
            q = [en(u, v, .0128) for u, v in ((.14, .84 - i * .07), (.88 if i % 5 else .6, .84 - i * .07), (.88 if i % 5 else .6, .86 - i * .07), (.14, .86 - i * .07))]; p.malla('liso', q, [(3, 2, 1, 0) if s < 0 else (0, 1, 2, 3)], color='#8f887c')


def tiple(p, m):
    """Tiple: caja de cedro, boca con roseta, doce cuerdas y clavijero."""
    c, e = A(.085, .195, 1.075), A(-.4, .215, 1.262); eje = (e - c) / np.linalg.norm(e - c); n = A(.05, .98, -.12); n = n - eje * (n @ eje); n /= np.linalg.norm(n); lado = np.cross(n, eje); q = lambda u, v, d: tuple((lambda t: (t[0], F(t[1]), t[2]))(c + eje * u + lado * v + n * d))
    medio = [(-.19, .0), (-.186, .06), (-.165, .105), (-.12, .13), (-.07, .13), (-.03, .108), (.005, .09), (.04, .088), (.08, .095), (.115, .085), (.138, .05), (.144, .0)]; borde = medio + [(u, -v) for u, v in medio[-2:0:-1]]; k = len(borde)
    def tapa(d0, d1, r, tono, mat='liso', tono2=None):
        pts = [q(u * r - (1 - r) * .02, v * r, d) for d in (d0, d1) for u, v in borde]; p.malla(mat, pts, [tuple(range(k))[::-1], tuple(range(k, 2 * k))], color=tono, suave=30); p.malla(mat, pts, [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)], color=tono2 or tono, suave=50)
    tapa(-.045, .036, 1, '#c88a48', tono2='#6b3418'); tapa(.036, .0375, .985, '#d9a35c')
    disco = lambda u, r, d, tono: p.malla('liso', [q(u + r * math.cos(a), r * math.sin(a), d) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)], [tuple(range(16))], color=tono)
    disco(.035, .05, .0385, '#5b2f18'); disco(.035, .044, .0392, '#e3c27e'); disco(.035, .037, .04, '#1d1310')
    def barra(u0, u1, v0, v1, d0, d1, tono, mat='liso'): p.malla(mat, [q(u, s * v, d) for d in (d0, d1) for u, v in ((u0, v0), (u1, v1)) for s in (1, -1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], color=tono)
    barra(-.115, -.095, .055, .055, .037, .046, '#3a2015'); barra(.085, .47, .025, .021, .014, .044, '#4a2716'); barra(.075, .47, .024, .0205, .044, .048, '#231510'); barra(.47, .59, .03, .036, .0, .022, '#6b3418')
    for i in range(9): u = .14 + .035 * i * (1.02 if i < 5 else 1); barra(u, u + .002, .0235, .0235, .048, .0492, '#c9b26a', 'liso')
    for i in range(4): v = (i - 1.5) * .0105; p.tubo('liso', [q(-.105, v * 1.5, .0475), q(.47, v, .0515)], .0011, 4, color='#d9d3c2')
    for i in range(6):
        for s in (1, -1): u = .483 + i * .018; p.tubo('liso', [q(u, s * .03, .012), q(u, s * .052, .012)], .0045, 5, color='#e8dcc0')


def escoba(p, m):
    """El palo pasa por las dos manos; abajo, el abanico de paja llega al piso con el tronco inclinado."""
    a, b = A(.02, .24, 1.2), A(-.06, .3, .93); d = (b - a) / np.linalg.norm(b - a); alto = a - d * .22; pie = b + d * .82; t = lambda v: (v[0], F(v[1]), v[2]); p.tubo('madera', [t(alto), t(a), t(b), t(pie)], .0115, 9, color='#c9975a'); lado = np.cross(d, A(0, 1, 0)); lado /= np.linalg.norm(lado); n = np.cross(lado, d); fin = pie + d * .2
    pts = [t(pie + d * u + lado * s * w + n * r * g) for u, w, g in ((-.02, .022, .018), (.03, .06, .024), (.2, .15, .02)) for s, r in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    p.malla('tela', pts, [(0, 1, 2, 3), (8, 11, 10, 9), *[(i + j, i + j + 4, i + (j + 1) % 4 + 4, i + (j + 1) % 4) for i in (0, 4) for j in range(4)]], color='#d1a94e', bisel=.005)
    for u, w, g in ((.0, .047, .026), (.028, .064, .029)): p.malla('tela', [t(pie + d * (u + e) + lado * s * w + n * r * g) for e in (0, .008) for s, r in ((1, 1), (-1, 1), (-1, -1), (1, -1))], [(j, j + 4, (j + 1) % 4 + 4, (j + 1) % 4) for j in range(4)] + [(3, 2, 1, 0), (4, 5, 6, 7)], color='#a83a2c')
    for i in range(9): s = (i - 4) / 4.3; p.tubo('tela', [t(pie + d * .06 + lado * s * .075 + n * .024), t(fin + lado * s * .148 + n * .021)], .0022, 4, color='#a57c30')


A = lambda *v: np.array(v, float)
class Mano:
    """La mano derecha en un gesto, en el marco de la persona (x, frente, z)."""
    def __init__(self, m):
        g = lambda v: A(v[0], -v[2], v[1]); self.q = g(m['q']); self.reposo = g(m['reposo']); self.ejes = np.stack([g(m['ejes'][0]), -g(m['ejes'][2]), g(m['ejes'][1])]); self.dedos = -self.ejes[2]; self.palma = -self.ejes[0]
    def lleva(self, d): return self.q + self.palma * d
    def derecha(self, n): v = -self.dedos * -1; v = v - n * (v @ n); return v / np.linalg.norm(v)
    def devolver(self, pos, nor): R = self.ejes; return (pos - self.q) @ R.T + self.reposo, nor @ R.T


COSAS = {
    'tinto': (tinto, 'tinto.a'), 'celular': (celular, 'celular.a'), 'empanada': (empanada, 'come.b'), 'baston': (baston, 'baston.a'),
    'bolsa': (lambda p, m: colgada(p, m, lambda p: bolsa(p, 0), .512, .82, corre=.012), 'bolsa.a'), 'maletin': (lambda p, m: colgada(p, m, lambda p: bolsa(p, 0, True), .358, .86), 'bolsa.a'), 'paraguas': (lambda p, m: colgada(p, m, lambda p: paraguas(p, 0, False), .03, .8, True), 'bolsa.a'),
    'periodico': (periodico, None), 'libro': (libro, None), 'tiple': (tiple, None), 'escoba': (escoba, None),
}

if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    marcos = json.loads(subprocess.check_output(['node', str(AQUI / 'marcos.ts'), *sorted({g for _, g in COSAS.values() if g})], text=True)); salen = {}
    for n, (hacer, gesto) in COSAS.items():
        p = Pieza(n, 'a', pared=False, piso=False, alcance=.18); m = Mano(marcos[gesto]) if gesto else None; hacer(p, m); pos, nor, uv, c0, c1, ind = p.cocer()
        if m:  # de tres.js a la persona, a la mano en reposo y de vuelta
            q, v = m.devolver(np.stack([pos[:, 0], -pos[:, 2], pos[:, 1]], 1), np.stack([nor[:, 0], -nor[:, 2], nor[:, 1]], 1).astype(float)); pos = np.stack([q[:, 0], q[:, 2], -q[:, 1]], 1).astype(np.float32); nor = np.concatenate([np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1).round().clip(-127, 127), np.zeros((len(v), 1))], 1).astype(np.int8)
        # Rígido: todo el objeto sigue a un solo hueso, sin doblarse.
        c0[:, 1] = 255; h = np.zeros((len(pos), 4), np.int8)
        if m: h[:] = (round(127 * 2 / 3), 127, 127, 127)
        salen[f'mano_{n}_a'] = (pos, nor, uv.astype(np.float32), c0, c1, h, ind.astype(np.uint16)); print(f'{n:11s} {len(ind) // 3:5d} triángulos', flush=True)
    archivo.GLB = AQUI.parents[1] / 'public/arte/piezas/enseres.glb'; archivo.guardar(salen)
