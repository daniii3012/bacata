"""Piezas únicas del Chorro de Quevedo: la fuente y la ermita. Uso: blender -b -P piezas/lugares/chorro.py"""
import math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from taller import Pieza, escribir

W, P, M, S, H, L = 'panete', 'pintada', 'madera', 'piedra', 'hierro', 'liso'
CAL, BRONCE, ORO = '#ffffff', '#a37a35', '#c99a3e'
arco = lambda cx, cz, r, n, a0=180, a1=0: [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def espuma(p):
    """La última parte es agua que rompe: blanca."""
    me, mat, tinte, color, cantos, normales = p.partes[-1]; p.partes[-1] = (me, mat, tinte, color, np.ones_like(cantos), normales); return p


def fuente(p):
    """Pila octogonal con columna de cuatro caños."""
    p.torno(S, (0, 0, -.35), [(2.25, 0), (2.25, .46), (2.2, .5), (1.7, .5)], 8, giro=22.5, suave=20)
    for i in range(8):
        a = 45 * i; r = math.radians(a); x, f = 1.52 * math.cos(r), -1.52 * math.sin(r)
        p.moldura(S, (x, f, .15), [(-.16, 0), (.12, 0), (.14, .05), (.1, .1), (.07, .14), (.07, .4), (.11, .46), (.17, .5), (.18, .58), (.15, .62), (-.14, .62), (-.17, .58), (-.16, .5)], 1.27, giro=a + 90, bisel=.012)
        p.placa(S, (1.6 * math.cos(r), -1.6 * math.sin(r), .3), [(-.3, 0), (.3, 0), (.34, .04), (.34, .2), (.3, .24), (-.3, .24), (-.34, .2), (-.34, .04)], .025, giro=a + 90, fino=True)
    p.torno(S, (0, 0, .15), [(1.45, 0), (1.45, .02), (0, .02)], 8, giro=22.5).torno('agua', (0, 0, .6), [(1.42, 0), (.3, .001)], 24, tapas=False)
    p.torno(S, (0, 0, .15), [(.52, 0), (.52, .16), (.46, .22), (.36, .28), (.33, .34), (.31, .95), (.35, 1.0), (.42, 1.04), (.42, 1.12), (.34, 1.17), (.24, 1.22), (.2, 1.3)], 8, giro=22.5, suave=24)
    p.torno(S, (0, 0, 1.44), [(.2, 0), (.24, .03), (.2, .07), (.13, .1), (.13, .14), (.2, .19), (.245, .28), (.25, .36), (.22, .46), (.14, .54), (.05, .58), (.03, .64), (0, .67)], 16)
    for i in range(4):
        a = 90 * i; m = p.marco.copy(); p.marco = m @ Pieza._local(0, 0, 0, a)
        p.torno(S, (0, .29, 1.0), [(.12, 0), (.125, .02), (.1, .045), (.05, .06)], 12, cabeceo=90).tubo(H, [(0, .3, 1.0), (0, .44, 1.01), (0, .5, .97)], [.026, .024, .028], 8, color=BRONCE)
        q = [(0, .5 + .22 * math.sqrt(t) * 1.5, .97 - .38 * t * t) for t in (0, .2, .45, .7, .9, 1)]; p.tubo('agua', q, [.018, .022, .02, .026, .03, .05], 6); espuma(p)
        p.torno('agua', (0, .83, .602), [(.2, 0), (.12, .012), (.02, .03)], 12, tapas=False); espuma(p); p.marco = m


def ermita_frente(p):
    """Fachada encalada con espadaña de dos campanas. Siete metros de ancho; el muro va de f=−0,7 a f=0."""
    g, r, hz = .7, .95, 2.35
    # El muro se parte en franjas para que la sombra propia tenga dónde apoyarse.
    for x0, x1 in ((-3.5, -2.2), (-2.2, -r), (r, 2.2), (2.2, 3.5)):
        for z0, z1 in ((-.6, .9), (.9, hz), (hz, 3.7), (3.7, 5.2)):
            if abs(x0) == r or abs(x1) == r:
                if z0 == hz: continue
            p.caja(W, ((x0 + x1) / 2, -g / 2, (z0 + z1) / 2), (x1 - x0, g, z1 - z0), bisel=0)
    p.placa(W, (0, -g, 0), [(-2.2, hz), (-r, hz)] + arco(0, hz, r, 14)[1:-1] + [(r, hz), (2.2, hz), (2.2, 3.7), (-2.2, 3.7)], g, bisel=0, suave=50)
    for s in (-1, 1): p.placa(W, (0, -g, 0), [(0, 3.7), (s * r, 3.7), (s * r, 5.2), (0, 5.2)] + [(s * .52 * math.sin(math.radians(a)), 4.42 + .52 * math.cos(math.radians(a))) for a in range(0, 181, 15)], g, bisel=0, suave=50)
    p.torno(S, (0, .0, 4.42), [(.5, -.1), (.5, .05), (.56, .08), (.68, .08), (.72, .04), (.72, 0)], 24, cabeceo=90, tapas=False).torno('vidrio', (0, -.32, 4.42), [(.52, 0), (0, .001)], 16, cabeceo=90)
    for a in (0, 45, 90, 135): c, s = .5 * math.cos(math.radians(a)), .5 * math.sin(math.radians(a)); p.tubo(H, [(-c, -.28, 4.42 - s), (c, -.28, 4.42 + s)], .014, 5)
    # Pilastras, zócalo de piedra y cornisa.
    for s in (-1, 1):
        p.caja(W, (s * 3.14, .06, 2.75), (.62, .14, 4.7), bisel=.02).caja(S, (s * 3.14, .08, .1), (.74, .2, .95), bisel=.025).moldura(S, (s * 3.14, 0, 5.0), [(0, 0), (.16, 0), (.2, .05), (.2, .1), (.26, .14), (.26, .2), (0, .2)], .78, bisel=.006)
        p.caja(S, (s * 1.9, .03, .1), (1.72, .08, .8), bisel=.02)
    p.moldura(S, (0, 0, 5.2), [(-.72, 0), (.18, 0), (.24, .05), (.24, .11), (.33, .17), (.38, .25), (.38, .31), (-.72, .34)], 7.2, bisel=.006)
    # Portada: jambas y dovelas.
    for s in (-1, 1):
        for i in range(6): z = i * hz / 6; p.caja(S, (s * (r + .13), .03, z + hz / 12), (.3 + .07 * (i % 2), .16, hz / 6 - .012), bisel=.016)
        p.moldura(S, (s * (r + .13), 0, hz - .06), [(0, 0), (.13, 0), (.17, .05), (.17, .12), (0, .12)], .48, bisel=.006)
    n = 11
    for i in range(n):
        a0, a1 = 180 * i / n + .5, 180 * (i + 1) / n - .5; e = .5 if i == n // 2 else .36
        p.placa(S, (0, -.05, hz), [(rr * math.cos(math.radians(a)), rr * math.sin(math.radians(a))) for rr, a in ((r, a0), (r + e, a0), (r + e, a1), (r, a1))], .16 if i != n // 2 else .22, bisel=.014)
    p.caja(S, (0, .16, -.02), (2.6, .7, .12), bisel=.02)
    # Hojas abiertas hacia adentro, con clavos.
    for s in (-1, 1):
        m = p.marco.copy(); p.marco = m @ Pieza._local(s * (r - .02), -g + .02, 0, -s * 96); w = .93
        for i in range(5): p.caja(M, (-s * w * (i + .5) / 5, 0, 1.18), (w / 5 - .008, .055, 2.34), bisel=.006, color='#d9b48a')
        for z in (.25, 1.15, 2.05):
            p.caja(M, (s * -w / 2, .045, z), (w - .04, .04, .13), bisel=.008, color='#c9a27a')
            for i in range(5): p.torno(H, (s * -(w * (i + .5) / 5), .064, z), [(.028, 0), (.02, .012), (0, .018)], 8, cabeceo=90, fino=True)
        p.marco = m
    # Espadaña.
    z0 = 5.54; b = [(-1.95, 0), (-1.42, 0), (-1.42, 1.0)] + arco(-.88, 1.0, .54, 10)[1:-1] + [(-.34, 1.0), (-.34, 0), (.34, 0), (.34, 1.0)] + arco(.88, 1.0, .54, 10)[1:-1] + [(1.42, 1.0), (1.42, 0), (1.95, 0), (1.95, 2.0), (-1.95, 2.0)]
    p.placa(W, (0, -.6, z0), b, .52, bisel=.015, suave=50)
    for s in (-1, 1): p.placa(W, (0, -.6, z0), [(s * 1.95, 0), (s * 3.3, 0), (s * 3.2, .22), (s * 2.85, .34), (s * 2.5, .62), (s * 2.3, 1.02), (s * 1.95, 1.2)], .5, bisel=.015, suave=50).torno(S, (s * 3.15, -.35, z0 + .1), [(.2, 0), (.2, .08), (.1, .13), (.17, .28), (.13, .42), (0, .62)], 12)
    p.moldura(S, (0, -.34, z0 + 2.0), [(-.36, 0), (.36, 0), (.42, .06), (.42, .12), (.48, .18), (-.48, .18), (-.42, .12), (-.42, .06)], 4.1, bisel=.005)
    p.placa(W, (0, -.58, z0 + 2.18), [(-1.9, 0), (1.9, 0), (1.5, .24), (.9, .5), (.52, .9), (0, 1.02), (-.52, .9), (-.9, .5), (-1.5, .24)], .48, bisel=.015, suave=50)
    for s in (-1, 1):
        m = p.marco.copy(); p.marco = m @ Pieza._local(s * .88, -.34, z0 + 1.38); k = .92 if s > 0 else 1
        p.caja(M, (0, 0, .0), (1.12, .1, .12), bisel=.012).torno(L, (0, 0, -.72 * k), [(.33 * k, 0), (.345 * k, .015), (.3 * k, .08), (.235 * k, .2), (.2 * k, .4), (.185 * k, .54), (.12 * k, .62), (.04 * k, .66)], 18, color=BRONCE, tapas=False).tubo(H, [(0, 0, -.3), (0, 0, -.76)], [.012, .034], 6).tubo(H, [(0, 0, -.08), (0, 0, .02)], .03, 6); p.marco = m
    p.torno(S, (0, -.34, z0 + 3.2), [(.16, 0), (.16, .07), (.09, .12), (.12, .22), (.06, .3)], 10).tubo(H, [(0, -.34, z0 + 3.45), (0, -.34, z0 + 4.25)], .022, 6).tubo(H, [(-.24, -.34, z0 + 4.0), (.24, -.34, z0 + 4.0)], .02, 6)
    for x, z in ((-.24, 4.0), (.24, 4.0), (0, 4.25)): p.torno(H, (x, -.34, z0 + z - .03), [(.001, 0), (.036, .03), (.001, .065)], 6, fino=True)


def bombillo(p): p.torno(L, (0, 0, -.06), [(.011, 0), (.011, .06)], 6, color='#1c1a19').torno('luz', (0, 0, -.17), [(.001, 0), (.026, .02), (.032, .06), (.013, .115)], 8, color='#ffc678')


def soporte(p):
    """Palomilla de hierro para un aviso colgante; el tablero va aparte."""
    p.placa(H, (0, 0, -.2), [(-.04, 0), (.04, 0), (.05, .1), (.04, .4), (-.04, .4), (-.05, .1)], .014).tubo(H, [(0, 0, .12), (0, .95, .12)], .014, 6).torno(H, (0, .95, .08), [(.001, 0), (.03, .03), (.001, .09)], 8)
    p.tubo(H, [(0, .01, -.12), (0, .2, -.08), (0, .34, .02), (0, .4, .11)], .01, 5).tubo(H, [(0, .28 + .1 * (1 - t / 18) * math.cos(t * .5), -.0 + .1 * (1 - t / 18) * math.sin(t * .5)) for t in range(18)], .006, 4, fino=True)
    for f in (.3, .8): p.tubo(H, [(0, f, .12), (0, f, -.02)], .006, 4)


def libros(p):
    """Arrume de libros para mesas."""
    r = p.azar
    for k, (x, f, n) in enumerate(((-.42, .02, 6), (-.12, -.06, 3), (.2, .05, 8), (.5, -.03, 5))):
        z = 0
        for i in range(n): h = r.uniform(.02, .045); p.caja(L, (x + r.uniform(-.015, .015), f + r.uniform(-.015, .015), z + h / 2), (r.uniform(.15, .2), r.uniform(.21, .27), h * .96), giro=r.uniform(-12, 12), bisel=.003, color=r.choice(['#7b2d26', '#2f4a5e', '#c08d3e', '#3c5a40', '#e4d6b6', '#4b2f4e', '#8a5a33'])); z += h


PIEZAS = [('fuente', fuente, {'pared': False, 'piso': True, 'alcance': .8}), ('ermita_frente', ermita_frente, {'pared': False, 'alcance': .8}), ('bombillo', bombillo, {'pared': False}), ('soporte', soporte, {}), ('libros', libros, {'pared': False, 'piso': True})]
if __name__ == '__main__':
    t = time.time(); ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'arte', 'piezas', 'chorro.glb')
    for n, (a, b) in escribir(ruta, PIEZAS).items(): print(f'{n:18s} {a:6d} {b:5d}')
    print(f'{os.path.getsize(ruta) / 1e6:.2f} MB en {time.time() - t:.1f} s')
