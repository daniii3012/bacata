"""Aves de plaza: la paloma, parada y volando, y el vuelo del copetón y de la mirla. Miran hacia f+.

blender -b -P piezas/aves/aves.py

En COLOR_0 el canto gastado marca el cuello tornasol y el azar de la parte marca las alas que baten:
los lee `src/arte/fauna.ts`. Las plumas van en 'tela'; pico, ojos y patas, en 'liso'.
"""
import math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from taller import escribir, hexa

F, L, S = 'tela', 'liso', (-1, 1)
sin, cos, pi = math.sin, math.cos, math.pi


def mezcla(a, b, t):
    t = max(0, min(1, t))
    a, b = (hexa(c) if isinstance(c, str) else c for c in (a, b))
    return tuple(x+(y-x)*t for x, y in zip(a, b))


def paso(a, b, x):
    t = max(0, min(1, (x-a)/(b-a)))
    return t*t*(3-2*t)


def curva(pts, n):
    """Catmull-Rom por los puntos dados: n+1 muestras."""
    out, m = [], len(pts)-1
    for i in range(n+1):
        u = i/n*m
        k = min(int(u), m-1)
        t = u-k
        a, b, c, d = pts[max(k-1, 0)], pts[k], pts[k+1], pts[min(k+2, m)]
        out.append(tuple(.5*(2*q+(r-o)*t+(2*o-5*q+4*r-s)*t*t+(3*q-o-3*r+s)*t**3) for o, q, r, s in zip(a, b, c, d)))
    return out


def marca(p, cuello=None, ala=0.):
    """Deja escritas en la última parte las señas que lee el juego."""
    me, mat, _, propio, cantos, normales = p.partes[-1]
    p.partes[-1] = (me, mat, float(ala), propio, np.zeros(len(cantos), np.int32) if cuello is None else np.array(cuello, np.int32), normales)


def casco(p, secciones, tono, anillos, lados, cuello=None):
    """Cuerpo liso por secciones (f, z, medio ancho, medio alto), de la cola al pico."""
    q = curva(secciones, anillos)
    pts, caras, color, seña = [], [], [], []
    for i, (f, z, w, h) in enumerate(q):
        a, b = q[max(i-1, 0)], q[min(i+1, anillos)]
        tf, tz = b[0]-a[0], b[1]-a[1]
        l = math.hypot(tf, tz)
        nf, nz = -tz/l, tf/l
        for j in range(lados):
            g = 2*pi*j/lados
            # El lomo es más plano que la quilla.
            k = h*cos(g)*(1 if cos(g) < 0 else .94)
            pts.append((max(w, .0005)*sin(g), f+nf*k, z+nz*k))
    for i in range(anillos):
        for j in range(lados):
            k = (j+1) % lados
            caras.append((i*lados+j, i*lados+k, (i+1)*lados+k, (i+1)*lados+j))
            u, g = (i+.5)/anillos, 2*pi*(j+.5)/lados
            color.append(tono(u, g))
            seña.append(1 if cuello and cuello[0] < u < cuello[1] else 0)
    for i in (0, anillos):
        caras.append(tuple(i*lados+j for j in range(lados)))
        color.append(tono(i/anillos, 0))
        seña.append(0)
    p.malla(F, pts, caras, color=color, suave=80)
    marca(p, seña)


class Plumas:
    """Junta plumas sueltas en una sola malla: cada una es una hoja cerrada, con raquis y punta redonda."""

    def __init__(self, p):
        self.p, self.pts, self.caras, self.color = p, [], [], []

    def pon(self, base, eje, normal, largo, ancho, color, punta=None, alza=0., grueso=.0011, tramos=3, forma=(.42, 1, .86), envés=None):
        """`punta` = (desde, color) tiñe el final de la pluma."""
        e = np.array(eje, float)
        e /= np.linalg.norm(e)
        n = np.array(normal, float)
        n -= e*n.dot(e)
        n /= np.linalg.norm(n)
        l = np.cross(e, n)
        b, k = np.array(base, float), len(self.pts)
        for i in range(tramos):
            t = i/tramos
            w = ancho/2*np.interp(t, [0, .5, .86], forma)
            c = b+e*largo*t+n*alza*t*t
            for q in (c-l*w, c+n*(ancho*.09+grueso), c+l*w, c-n*grueso):
                self.pts.append(tuple(q))
        self.pts.append(tuple(b+e*largo+n*alza))
        for i in range(tramos):
            t = (i+.6)/tramos
            c = punta[1] if punta and t > punta[0] else color
            for j in range(4):
                a, d = k+i*4+j, k+i*4+(j+1) % 4
                self.caras.append((a, d, k+tramos*4) if i == tramos-1 else (a, d, d+4, a+4))
                self.color.append(envés if envés and j > 1 else hexa(c) if isinstance(c, str) else c)
        self.caras.append((k+3, k+2, k+1, k))
        self.color.append(hexa(color) if isinstance(color, str) else color)

    def cerrar(self, ala=0.):
        if self.pts:
            self.p.malla(F, self.pts, self.caras, color=self.color, suave=50)
            marca(self.p, None, ala)


def bola(p, en, r, color, n=8):
    p.torno(L, (en[0], en[1], en[2]-r), [(.0002, 0), (r*.7, r*.29), (r, r), (r*.7, r*1.71), (.0002, 2*r)], n, color=color)
    marca(p)


PALOMA = dict(lomo='#8b949c', vientre='#79828a', pecho='#6d6876', cabeza='#4a535d', cuello=('#3f6a5a', '#6a4a70'), manto='#959ea5', barra='#2a2d33',
              remera='#454b53', cola='#69737c', banda='#282b30', rabadilla='#c3c8ca', enves='#c2c7ca', pico='#33302f', cera='#ddd7cd', ojo='#d8682c', pata='#b95345')
COPETON = dict(lomo='#7a5a3e', vientre='#d8cdb4', pecho='#e0d6bf', cabeza='#8f8d86', cuello=('#b5562a', '#b5562a'), manto='#8a6242', barra='#3a2c22',
               remera='#5a4431', cola='#5f4833', banda='#4a3828', rabadilla='#8a7a62', enves='#b9a88c', pico='#5a5148', cera='#5a5148', ojo='#1a1614', pata='#9a7560')
MIRLA = dict(lomo='#2b2c33', vientre='#34353c', pecho='#2f3037', cabeza='#26272d', cuello=('#2b2c33', '#2b2c33'), manto='#2c2d34', barra='#222329',
             remera='#25262c', cola='#24252b', banda='#24252b', rabadilla='#2e2f36', enves='#4a4b53', pico='#e88a2a', cera='#e88a2a', ojo='#e88a2a', pata='#d98230')


def tono(c, garganta, cabeza):
    """Color del cuerpo por largo `u` y vuelta `g` (cero arriba)."""
    def f(u, g):
        bajo = paso(-.2, .6, -cos(g))
        base = mezcla(c['lomo'], c['vientre'], bajo)
        base = mezcla(c['rabadilla'], base, paso(.1, .26, u) if cos(g) > .2 else 1)
        base = mezcla(base, c['pecho'], paso(garganta-.2, garganta-.06, u)*(.35+.65*bajo))
        cuello = mezcla(c['cuello'][1], c['cuello'][0], paso(garganta-.03, cabeza-.02, u))
        base = mezcla(base, cuello, paso(garganta-.07, garganta, u))
        return mezcla(base, c['cabeza'], paso(cabeza-.02, cabeza+.05, u))
    return f


def cara(p, c, f, z, giro=0):
    """Pico con su cera, ojos con aro. `f, z` es la raíz del pico; mira hacia f+."""
    n = 5 if p.sencilla else 8
    p.tubo(L, [(0, f-.004, z), (0, f+.008, z-.001), (0, f+.016, z-.004), (0, f+.0205, z-.0085)], [.0056, .0040, .0029, .0007], n, color=c['pico'])
    marca(p)
    if p.sencilla:
        return
    p.tubo(L, [(0, f-.004, z-.0045), (0, f+.008, z-.0055), (0, f+.0165, z-.0085)], [.0040, .0026, .0005], 6, color=c['pico'])
    marca(p)
    for s in S:
        p.torno(L, (s*.0026, f+.0035, z+.0024), [(.0002, 0), (.0036, .0008), (.0034, .0026), (.0002, .0042)], 7, color=c['cera'])
        marca(p)
        bola(p, (s*.0158, f-.0165, z+.006), .0046, '#8c8a88')
        bola(p, (s*.0169, f-.0161, z+.0061), .0040, c['ojo'])
        bola(p, (s*.0190, f-.0157, z+.0062), .0023, '#0c0b0d', 6)


def pata(p, c, s, f, z0, alto, abre=1.):
    """Muslo emplumado, caña y cuatro dedos con uña."""
    p.tubo(L, [(s*.020, f-.002, alto), (s*.021, f-.009, alto*.52), (s*.021, f, z0+.004)], [.0052, .0036, .0034], 6, color=c['pata'])
    marca(p)
    for g, l in ((0, .034), (34, .027), (-34, .027), (180, .019)):
        a = math.radians(g*abre)
        dx, df = sin(a), cos(a)
        x = s*.021
        p.tubo(L, [(x, f, z0+.0045), (x+dx*l*.55, f+df*l*.55, z0+.0052), (x+dx*l*.86, f+df*l*.86, z0+.0034)], [.0034, .0028, .0021], 5, color=c['pata'])
        marca(p)
        if not p.sencilla:
            p.tubo(L, [(x+dx*l*.84, f+df*l*.84, z0+.0036), (x+dx*l, f+df*l, z0+.0014)], [.0018, .0004], 4, color='#2f2624')
            marca(p)


BAJA = .014


def paloma(p):
    c = PALOMA
    cuerpo = [(-.142, .0985, .009, .004), (-.112, .0995, .0165, .0085), (-.086, .1015, .027, .018), (-.055, .109, .041, .032), (-.022, .1175, .050, .043), (.012, .127, .053, .050), (.040, .1385, .0485, .0485),
              (.059, .155, .038, .039), (.0685, .173, .0275, .0285), (.0725, .189, .0215, .0225), (.076, .202, .0192, .0205), (.082, .2135, .0193, .0205), (.0905, .2215, .0172, .0183), (.099, .2243, .0128, .0138), (.105, .2235, .0072, .0082)]
    p.mover(z=-BAJA)
    casco(p, cuerpo, tono(c, .53, .68), 15 if p.sencilla else 36, 9 if p.sencilla else 22, (.49, .71))
    # Relleno entre las puntas de las alas y la cola.
    casco(p, [(-.150, .1035, .0095, .0035), (-.120, .1035, .018, .0085), (-.088, .1055, .0275, .0185), (-.050, .1105, .040, .034)], lambda u, g: hexa(c['remera']) if u < .55 else hexa(c['lomo']), 5 if p.sencilla else 10, 8 if p.sencilla else 14)
    cara(p, c, .1055, .2222)
    for s in S:
        p.mover()
        pata(p, c, s, .004, 0, .092-BAJA)
        p.mover(z=-BAJA)
        if not p.sencilla:
            p.tubo(F, [(s*.022, .006, .106), (s*.022, .003, .082), (s*.021, -.004, .066)], [.017, .0135, .0055], 9, color=c['vientre'])
            marca(p)
    # Ala plegada: un paño combado sobre el costado, y encima las plumas por filas, como tejas.
    # Cada estación sigue el óvalo del cuerpo: (medio ancho, f, z, medio alto, ángulo de abajo, ángulo de arriba).
    linea = curva([(.0485, .047, .143, .047, -22, 44), (.0555, .022, .1325, .0525, -42, 70), (.0560, -.015, .1195, .0495, -42, 82), (.0480, -.055, .1110, .0405, -38, 87), (.0265, -.098, .1035, .0160, -34, 89), (.0120, -.150, .1040, .0052, -24, 89)], 24)

    def ala(u, v, alza=0.):
        def en(u, v):
            u = max(0, min(1, u))*24
            i = min(int(u), 23)
            x, f, z, h, g0, g1 = (a+(b-a)*(u-i) for a, b in zip(linea[i], linea[i+1]))
            g = math.radians(g0+(g1-g0)*(v+1)/2)
            return np.array([x*cos(g), f, z+h*sin(g)])
        q, du, dv = en(u, v), en(min(1, u+.03), v)-en(max(0, u-.03), v), en(u, v+.1)-en(u, v-.1)
        n = np.cross(dv, du)
        n /= np.linalg.norm(n)
        if n[0]*.6+n[2]*v < 0:
            n = -n
        return q+n*alza, n
    m = 5 if p.sencilla else 12
    for s in S:
        esp = lambda q: (s*q[0], q[1], q[2])
        pts, caras, tonos = [], [], []
        nv = 3 if p.sencilla else 6
        for i in range(m+1):
            for j in range(nv+1):
                pts.append(esp(ala(i/m, -1+2*j/nv, .0008)[0]))
        dentro = len(pts)
        pts += [(q[0]*.8, q[1], q[2]) for q in pts]
        for i in range(m):
            for j in range(nv):
                a = i*(nv+1)+j
                k = [a, a+1, a+nv+2, a+nv+1]
                caras += [tuple(k), tuple(b+dentro for b in reversed(k))]
                u = (i+.5)/m
                t = c['remera'] if u > .72 else c['barra'] if p.sencilla and .4 < u < .6 else c['manto']
                tonos += [hexa(t)]*2
        borde = [i*(nv+1) for i in range(m+1)]+[m*(nv+1)+j for j in range(1, nv+1)]+[i*(nv+1)+nv for i in range(m-1, -1, -1)]+[j for j in range(nv-1, 0, -1)]
        for a, b in zip(borde, borde[1:]+borde[:1]):
            caras.append((a, b, b+dentro, a+dentro))
            tonos.append(hexa(c['manto']))
        p.malla(F, pts, caras, color=tonos, suave=60)
        marca(p)
        if p.sencilla:
            continue
        w = Plumas(p)

        def pon(u, v, du, dv, largo, ancho, color, sobre=.0012, punta=None, **k):
            q, n = ala(u, v, sobre)
            r, _ = ala(min(1, u+du), v+dv, sobre)
            w.pon(esp(q), esp(r-q), esp(n), largo, ancho, color, punta, **k)
        # Remeras: seis hojas oscuras que cruzan sobre la cola.
        for i in range(6):
            pon(.50+i*.030, -.60+i*.24, .30, .06, .108-i*.006, .0135, mezcla(c['remera'], c['barra'], .2+(i % 2)*.35), .0016+i*.0007, alza=.002)
        # Secundarias con las dos barras negras.
        for i in range(8):
            pon(.36+i*.010, -.84+i*.235, .24, .05, .066, .0165, c['manto'], .0030+i*.0004, (.52, c['barra']), tramos=4)
        for i in range(9):
            pon(.25, -.88+i*.22, .24, .03, .052, .0165, mezcla(c['manto'], c['lomo'], .25), .0044, (.60, c['barra']), tramos=4)
        # Cobertoras: filas cortas y redondas.
        for fila, (u, n, l) in enumerate(((.17, 9, .034), (.105, 9, .030), (.045, 8, .027), (-.005, 6, .024))):
            for i in range(n):
                v = -.88+1.80*(i+.5*(fila % 2))/(n-.5)
                pon(max(0, u), v, .22, .02, l, .0165, mezcla(c['manto'], c['lomo'], .5*((i*7+fila*3) % 5)/4), .0052+fila*.0006, alza=-.0006)
        w.cerrar()
    # Cola: doce timoneras apenas abiertas.
    w = Plumas(p)
    n = 5 if p.sencilla else 11
    for i in range(n):
        t = (i/(n-1)-.5)*2
        w.pon((t*.013, -.088, .1015-abs(t)*.004), (t*.17, -1, -.10), (t*.25, 0, 1), .100-abs(t)*.007, .017 if n > 5 else .03, c['cola'], (.70, c['banda']), tramos=4 if n > 5 else 2)
    w.cerrar()


def volando(p, c, cola=1., copete=False, alas=1.):
    """Cuerpo tendido y alas abiertas en su punto medio; el batir lo pone el juego."""
    cuerpo = [(-.115, .120, .010, .006), (-.090, .121, .026, .016), (-.055, .121, .041, .030), (-.018, .121, .049, .040), (.020, .1235, .049, .042), (.052, .128, .041, .037),
              (.076, .134, .029, .029), (.095, .140, .0215, .0225), (.110, .1445, .0195, .0205), (.123, .147, .0172, .0183), (.133, .1475, .0125, .0135), (.139, .1465, .0072, .008)]
    casco(p, cuerpo, tono(c, .56, .72), 12 if p.sencilla else 28, 8 if p.sencilla else 18, (.50, .74) if c is PALOMA else None)
    cara(p, c, .1395, .1452)
    if copete:
        p.tubo(F, [(0, .118, .160), (0, .104, .172), (0, .088, .181)], [.013, .010, .001], 7, color=c['barra'])
        marca(p)
    for s in S:
        p.tubo(L, [(s*.018, -.03, .088), (s*.016, -.065, .092), (s*.014, -.088, .100)], [.0045, .0035, .0012], 5, color=c['pata'])
        marca(p)
        w = Plumas(p)
        env = hexa(c['enves'])
        k = alas
        X = lambda x: s*(.022+x*k)
        # Borde de ataque: hombro, codo, muñeca y punta.
        filo = lambda t: np.interp(t, [0, .3, .52, 1], [.050, .060, .074, .030])
        if p.sencilla:
            for a, b, l0, l1 in ((0, .5, .118, .116), (.5, 1, .116, .05)):
                xa, xb = a*.29, b*.29
                fa, fb = filo(a), filo(b)
                q = [(X(xa), fa, .138), (X(xb), fb, .142), (X(xb), fb-l1, .137), (X(xa), fa-l0, .133)]
                pts = q+[(x, f, z-.004) for x, f, z in q]
                p.malla(F, pts, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], color=c['manto'] if a == 0 else c['remera'])
                marca(p, None, 1)
            continue
        # Brazo: un huso aplanado que da el espesor.
        eje = curva([(.0, .040, .137), (.09, .046, .141), (.155, .058, .143), (.215, .044, .142), (.262, .026, .141)], 12)
        gordo = curva([(.019, .011), (.017, .009), (.013, .007), (.009, .0045), (.003, .0015)], 12)
        pts, caras = [], []
        for (x, f, z), (a, h) in zip(eje, gordo):
            for j in range(8):
                g = 2*pi*j/8
                pts.append((X(x), f+a*cos(g), z+h*sin(g)))
        for i in range(12):
            for j in range(8):
                caras.append((i*8+j, i*8+(j+1) % 8, i*8+8+(j+1) % 8, i*8+8+j))
        caras += [tuple(range(8)), tuple(range(96, 104))]
        p.malla(F, pts, caras, color=[mezcla(c['manto'], c['enves'], 1 if sin(2*pi*(j+.5)/8) < 0 else 0) for i in range(12) for j in range(8)]+[hexa(c['manto'])]*2, suave=70)
        marca(p, None, 1)
        # Secundarias: van hacia atrás, con la barra negra cerca de la punta.
        for i in range(10):
            x = .004+i*.0165
            w.pon((X(x), .040+i*.0012, .1365+i*.0004), (s*(.02+i*.022), -1, -.03), (0, 0, 1), .112, .024, c['manto'], (.68, c['barra']), tramos=4, envés=env)
        # Primarias: abren en abanico desde la muñeca hasta la punta.
        for i in range(10):
            t = i/9
            a = math.radians(12+t*66)
            x = .158+t*.090
            w.pon((X(x), .050-t*.022, .1385+t*.0012), (s*sin(a)*k, -cos(a), 0), (0, 0, 1), .112+.020*sin(pi*min(1, t*1.2)), .0205-.005*t, mezcla(c['remera'], c['barra'], .25*(i % 2)), tramos=4, envés=mezcla(c['enves'], c['remera'], .35), forma=(.5, 1, .62))
        # Cobertoras en dos filas.
        for fila, (n, x0, x1, f, l, z) in enumerate(((11, .0, .235, .044, .056, .1405), (10, .008, .215, .056, .042, .1435))):
            for i in range(n):
                t = i/(n-1)
                x = x0+(x1-x0)*t
                a = t*t*.85
                w.pon((X(x), f+.016*sin(pi*min(1, t*1.1))-.016*t*t, z+.002*sin(pi*t)), (s*sin(a), -cos(a), -.05), (0, 0, 1), l*(1-.25*t), .0245, mezcla(c['manto'], c['lomo'], .5*((i*3+fila) % 4)/3), tramos=3, envés=env)
        # Álula.
        w.pon((X(.152), .066, .145), (s*.8, .02, .02), (0, 0, 1), .040, .011, c['remera'], envés=env)
        w.cerrar(1)
    w = Plumas(p)
    n = 5 if p.sencilla else 12
    for i in range(n):
        t = (i/(n-1)-.5)*2
        w.pon((t*.012, -.096, .1225-abs(t)*.002), (t*.62, -1, -.02), (t*.1, 0, 1), (.104-abs(t)*.008)*cola, .0225 if n > 5 else .045, c['cola'], (.70, c['banda']), tramos=4 if n > 5 else 2, envés=mezcla(c['enves'], c['cola'], .5))
    w.cerrar()


def paloma_vuelo(p): volando(p, PALOMA)


def copeton_vuelo(p):
    p.mover(escala=.44)
    volando(p, COPETON, .95, True, .82)


def mirla_vuelo(p):
    p.mover(escala=.625)
    volando(p, MIRLA, 1.45, False, .9)


AVES = [(f.__name__, f, {'pared': False, 'piso': f is paloma, 'alcance': .06}) for f in (paloma, paloma_vuelo, copeton_vuelo, mirla_vuelo)]
if __name__ == '__main__':
    t = time.time()
    ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'arte', 'piezas', 'aves.glb')
    for n, (a, b) in escribir(ruta, AVES).items():
        print(f'{n:18s} {a:6d} {b:5d}')
    print(f'{os.path.getsize(ruta)/1e6:.2f} MB en {time.time()-t:.1f} s')
