"""Oficio gótico: arcos apuntados, muros a franjas, columnas torcidas, arquillos, barandas caladas, gabletes y pináculos.

Metros: `x` a lo largo de la fachada, `f` hacia quien la mira y `z` hacia arriba.
"""
from contextlib import contextmanager
from math import acos, atan2, cos, degrees, floor, hypot, pi, sin, sqrt
from random import Random

from cantera import corrida, hoja
from naves import en, hacia
from sitio import I, K, M, S, V, box, sweep
from taller import hexa

E_, L_ = 'estuco', 'liso'
ROJO, ROJO_H = '#ad3a3c', '#7c2a2d'
CAL, CAL_H = '#f6eddb', '#c9bba2'
ROSA, ORO, AZUL, MUSGO, GRIS = '#d3968c', '#d9a648', '#3d4f8f', '#6f695e', '#8f8d84'
MOSAICO = (ORO, '#4a5f9c', '#b2443f', '#e8cf8e', '#5f8a7a')
FASE, ALBA, PASO = 1.55, .5, .92   # primera franja clara, su alto y el paso de clara más roja


@contextmanager
def cara(p, a, b, z=0.):
    """Marco parado en `a`, con `x` hacia `b` y `f` hacia afuera. Se recorre de izquierda a derecha, vista desde afuera."""
    dx, df = b[0]-a[0], b[1]-a[1]
    with en(p, a[0], a[1], z, giro=degrees(atan2(-df, dx))):
        yield hypot(dx, df)


def lados(planta):
    return list(zip(planta, planta[1:]))


# ------------------------------------------------------------------ vanos
class Vano:
    """Hueco de ancho `w` que arranca en `z`. `h` llega al arranque del arco; `q` es cuánto se apunta, o None si es recto."""
    def __init__(self, x, z, w, h, q=.45):
        self.x, self.z, self.r, self.h, self.q = x, z, w/2, h, q
        self.c = 0 if q is None else self.r*q
        self.R = self.r+self.c
        self.y = z+h
        self.tope = self.y+(0 if q is None else sqrt(self.R**2-self.c**2))
        self.cortes = (z, self.y, self.tope)

    def medio(self, v):
        if v < self.z-1e-6 or v > self.tope+1e-6:
            return 0
        return self.r if v <= self.y+1e-6 else max(0, sqrt(max(0, self.R**2-(v-self.y)**2))-self.c)

    def borde(self, t=0., n=12, jamba=True):
        x, r = self.x, self.r+t
        if self.q is None:
            return [(x-r, self.z), (x-r, self.y+t), (x+r, self.y+t), (x+r, self.z)]
        g = acos(self.c/(self.R+t))
        izq = [(x+self.c-(self.R+t)*cos(g*i/n), self.y+(self.R+t)*sin(g*i/n)) for i in range(n+1)]
        der = [(2*x-u, v) for u, v in izq[-2::-1]]
        return ([(x-r, self.z)] if jamba and self.h > .01 else [])+izq+der+([(x+r, self.z)] if jamba and self.h > .01 else [])


class Ojo:
    def __init__(self, x, z, r):
        self.x, self.z, self.r = x, z, r
        self.cortes = (z-r, z, z+r)

    def medio(self, v):
        return sqrt(max(0, self.r**2-(v-self.z)**2))


# ------------------------------------------------------------------ muros a franjas
def hiladas(p, x0, x1, filas, f=0., vanos=(), filo=None, m=E_, semilla=0, junta=.008, hondo=.0, trama=1.5):
    """Cara de muro por hiladas (a, b, tono, largo de cada pieza). Con varios tonos, cada pieza toma el suyo. Los vanos y el `filo` cortan cada hilada al sesgo."""
    r = Random(f'{x0:.2f}{semilla}')
    pts, caras, tinta = [], [], []
    filo = filo or (lambda v: (x0, x1))
    for a, b, tono, largo in filas:
        # Un paño liso va en retícula, para que la sombra de los rincones no se riegue por todo el muro.
        liso = largo >= 40 and trama and not p.sencilla
        cortes = sorted({a, b, *([trama*i for i in range(int(a/trama)-1, int(b/trama)+2) if a+.2 < trama*i < b-.2] if liso else []), *[c for w in vanos for c in w.cortes if a+.02 < c < b-.02]})
        for a_, b_ in zip(cortes, cortes[1:]):
            c = (a_+b_)/2
            e = 1e-4
            (la, ra), (lb, rb) = filo(a_+e), filo(b_-e)
            tramos = []
            for w in sorted((w for w in vanos if w.medio(c) > 0), key=lambda w: w.x):
                ma, mb = w.medio(a_+e), w.medio(b_-e)
                tramos.append((la, lb, w.x-ma, w.x-mb))
                la, lb = w.x+ma, w.x+mb
            tramos.append((la, lb, ra, rb))
            for la, lb, ra, rb in tramos:
                ra, rb = max(la, ra), max(lb, rb)
                if max(ra-la, rb-lb) < .03:
                    continue
                u, v = max(la, lb), min(ra, rb)
                n = max(1, round((v-u)/largo)) if v > u else 1
                corte = [] if n < 2 else sorted(u+(v-u)*(i+r.uniform(-.22, .22))/n for i in range(1, n))
                if liso:
                    corte = [trama*i for i in range(int(x0/trama)-1, int(x1/trama)+2) if u+.05 < trama*i < v-.05]
                ba, bb = [la]+corte+[ra], [lb]+corte+[rb]
                j = 0 if p.sencilla else junta
                for i in range(len(ba)-1):
                    q = [(ba[i], a_), (ba[i+1], a_), (bb[i+1], b_), (bb[i], b_)]
                    k = r.uniform(.93, 1.05) if largo < 40 else 1.  # Un paño liso no se parte en tonos.
                    t = tuple(min(1, w*k) for w in hexa(r.choice(tono) if isinstance(tono, (list, tuple)) else tono))
                    dx = lambda s, w: min(j, max(0, w)*.3)*s
                    wa, wb = ba[i+1]-ba[i], bb[i+1]-bb[i]
                    pts_ = [(q[0][0]+dx(1, wa), f, a_+j), (q[1][0]-dx(1, wa), f, a_+j), (q[2][0]-dx(1, wb), f, b_-j), (q[3][0]+dx(1, wb), f, b_-j)]
                    if wa < .012:
                        pts_ = [pts_[0], pts_[2], pts_[3]]
                    elif wb < .012:
                        pts_ = pts_[:3]
                    o = len(pts)
                    pts += pts_
                    caras.append(tuple(range(o, o+len(pts_))))
                    tinta.append(t)
    if not caras:
        return
    p.malla(m, pts, caras, color=tinta, suave=8)
    me = p.partes[-1][0]
    # Todas miran hacia afuera: se voltean una por una, porque la malla viene suelta.
    n = p.marco.to_3x3().inverted()
    for q in me.polygons:
        if (n @ q.normal).y > 0:
            q.flip()


def bandas(z0, z1):
    k = floor((z0-FASE)/PASO)-1
    while FASE+k*PASO < z1:
        a = FASE+k*PASO
        for u, v, c in ((a, a+ALBA, 0), (a+ALBA, a+PASO, 1)):
            u, v = max(u, z0), min(v, z1)
            if v-u > .012:
                yield u, v, c
        k += 1


def franjas(p, x0, x1, z0, z1, f=0., vanos=(), semilla=0, filo=None, fina=7.):
    """Muro del Carmen: dos hiladas de bloque claro y tres de ladrillo rojo. Desde `fina` hacia arriba se alargan las piezas."""
    if p.sencilla:
        hiladas(p, x0, x1, [(a, b, (CAL, ROJO)[c], 40) for a, b, c in bandas(z0, z1)], f, vanos, filo, semilla=semilla)
        return
    filas = []
    for a, b, c in bandas(z0, z1):
        n = max(1, round((b-a)/((.25, .14)[c])))
        cerca = a < fina
        filas += [(a+(b-a)*i/n, a+(b-a)*(i+1)/n, (CAL, ROJO)[c], ((.72, .5) if cerca else (1.1, 1.7))[c]) for i in range(n)]
    hiladas(p, x0, x1, filas, f, vanos, filo, semilla=semilla)
    hiladas(p, x0, x1, [(a, b, (CAL_H, ROJO_H)[c], 40) for a, b, c in bandas(z0, z1)], f-.05, vanos, filo, semilla=semilla, junta=0)


def zocalo(p, L, z0=-4.4, z1=.32, f=.12, vanos=(), semilla=0):
    """Pie de sillares grises, manchado de lluvia. Va en el marco de `cara`."""
    n = max(1, round((z1-z0)/(.42 if not p.sencilla else 1.2)))
    tonos = ('#97948a', '#8a877c', '#a19d91', '#7f7c73')
    r = Random(semilla)
    hiladas(p, -f if f > 0 else 0, L+(f if f > 0 else 0), [(z0+(z1-z0)*i/n, z0+(z1-z0)*(i+1)/n, r.choice(tonos), .8) for i in range(n)], f, vanos, None, K, semilla, .01)
    if not p.sencilla:
        hiladas(p, -f if f > 0 else 0, L+(f if f > 0 else 0), [(z0, z1, '#5f5c55', 60)], f-.05, vanos, None, K, semilla, 0)


def dado(p, planta, vanos=(), cada=.95):
    """Faja clara al pie del muro, con nichos rosados y su moldura. `vanos` va por lado: {índice: [Vano, …]}."""
    vanos = dict(vanos)
    for i, (a, b) in enumerate(lados(planta)):
        with cara(p, a, b) as L:
            hiladas(p, 0, L, [(.32, 1.55, CAL, 40)], .06, vanos.get(i, ()), semilla=i)
            if p.sencilla or L < .7:
                continue
            n = max(1, round(L/cada))
            for j in range(n):
                x = L*(j+.5)/n
                if any(abs(x-w.x) < w.r+.3 for w in vanos.get(i, ())):
                    continue
                w = Vano(x, .56, min(.42, L/n*.5), .36, .6)
                lleno(p, w, .068, ROSA)
                arquivolta(p, w, [(0, .05), (0, .1), (.05, .1), (.07, .07), (.07, .05)], '#fbf3e2', n=4)
    corrida(p, planta, [(-.02, .3), (.16, .3), (.16, .36), (.1, .44), (.05, .46)], CAL, K)
    corrida(p, planta, [(.05, 1.36), (.13, 1.4), (.19, 1.47), (.19, 1.55), (.08, 1.62), (-.02, 1.64)], CAL, K)


def lleno(p, w, f, c, m=E_, n=8):
    """Placa del tamaño del vano."""
    b = w.borde(0, 4 if p.sencilla else n)
    p.malla(m, [(u, f, v) for u, v in b], [tuple(range(len(b)))], color=c, suave=20, corrido=False)
    me = p.partes[-1][0]
    if (p.marco.to_3x3().inverted() @ me.polygons[0].normal).y > 0:
        me.flip_normals()
    for l in me.loops:
        q = p.marco.inverted() @ me.vertices[l.vertex_index].co
        me.uv_layers[0].data[l.index].uv = ((q.x-w.x)/(2*w.r)+.5, (q.z-w.z)/(w.tope-w.z))


def arquivolta(p, w, perfil, c=CAL, m=K, f=0., n=10, jamba=True):
    """Moldura alrededor del vano. `perfil` son pares (separación del hueco, salida)."""
    n = 4 if p.sencilla else n
    bordes = [w.borde(t, n, jamba) for t, _ in perfil]
    sweep(p, [[(b[j][0], f+d, b[j][1]) for b, (_, d) in zip(bordes, perfil)] for j in range(len(bordes[0]))], c, (), m, 34)


def dovelas(p, w, perfil, tonos=(ROJO, CAL), cada=.42, f=0., m=E_, jamba=False, fino=3):
    """Arco de piezas alternadas en dos tonos."""
    largo = w.R*acos(w.c/w.R)
    k = max(3, round(largo/cada)) | 1
    n = k*(1 if p.sencilla else fino)
    bordes = [w.borde(t, n, jamba) for t, _ in perfil]
    q, pts = len(perfil), []
    for j in range(len(bordes[0])):
        pts += [(b[j][0], f+d, b[j][1]) for b, (_, d) in zip(bordes, perfil)]
    filas = len(bordes[0])
    extra = 1 if jamba and w.h > .01 else 0
    caras, tinta = [], []
    for j in range(filas-1):
        i = min(max(0, j-extra), 2*n-1)
        i = i if i < n else 2*n-1-i
        t = tonos[(i//(n//k)) % 2]
        for a in range(q):
            b = (a+1) % q
            caras.append((j*q+a, j*q+b, (j+1)*q+b, (j+1)*q+a))
            tinta.append(hexa(t))
    caras += [tuple(range(q)), tuple(range((filas-1)*q, filas*q))]
    tinta += [hexa(tonos[0])]*2
    p.malla(m, pts, caras, color=tinta, suave=34)


def aro(p, x, z, r, perfil, c=CAL, m=K, f=0., n=28, tonos=None):
    """Moldura redonda contra el muro. Con `tonos` va por piezas alternadas."""
    n = 10 if p.sencilla else n
    q, pts, caras, tinta = len(perfil), [], [], []
    for i in range(n):
        a = 2*pi*i/n
        pts += [(x+(r+t)*cos(a), f+d, z+(r+t)*sin(a)) for t, d in perfil]
        for j in range(q):
            k = (j+1) % q
            i2 = (i+1) % n
            caras.append((i*q+j, i*q+k, i2*q+k, i2*q+j))
            tinta.append(hexa(tonos[(i//2) % len(tonos)] if tonos else c))
    p.malla(m, pts, caras, color=tinta, suave=34)


# ------------------------------------------------------------------ columnas y capiteles
def capitel(p, x, f, z, r, h, c=CAL, n=6, tabla=True):
    """Vaso con una corona de hojas y su tabla."""
    p.torno(K, (x, f, z), [(r*1.02, 0), (r*1.2, .06*h), (r*1.02, .12*h), (r*1.1, .5*h), (r*1.5, .86*h), (r*1.5, h*.88)], 10, color=c)
    if tabla:
        box(p, K, x, f, z+h*.94, r*3.3, r*3.3, h*.14, c, 0 if p.sencilla else .012)
    if p.sencilla:
        return
    for i in range(n):
        a = 2*pi*(i+.5)/n
        hoja(p, x+r*cos(a), f+r*sin(a), z+.14*h, (cos(a), sin(a)), r*1.0, h*.7, r*.6, c, K, False)


def torcida(p, x, f, z, r, h, c=CAL, basa=True, cap=.0, vuelta=1.05, tintas=MOSAICO):
    """Columna entorchada con hilos de mosaico en las canales. `cap` es el alto del capitel, incluido en `h`."""
    fuste = h-cap
    if p.sencilla:
        p.torno(K, (x, f, z), [(r, 0), (r, h)], 10, color='#ddcfb2')
        if cap:
            box(p, K, x, f, z+h-cap/2, r*3.1, r*3.1, cap, c, 0)
        return
    b = r*1.9 if basa else 0
    if basa:
        box(p, K, x, f, z+r*.35, r*3.1, r*3.1, r*.7, c, .012)
        p.torno(K, (x, f, z+r*.7), [(r*1.45, 0), (r*1.5, r*.25), (r*1.2, r*.5), (r*1.3, r*.8), (r*1.02, r*1.2)], 12, color=c)
    n, radios = 9, (1.05, 1.05, .8)
    k = max(3, round((fuste-b)/vuelta*6))
    pts, caras, tinta = [], [], []
    for j in range(k+1):
        y = b+(fuste-b)*j/k
        for i in range(n):
            a = 2*pi*(i/n+y/vuelta)
            pts.append((x+r*radios[i % 3]*cos(a), f+r*radios[i % 3]*sin(a), z+y))
    claro, sombra = hexa(c), tuple(v*.84 for v in hexa(c))
    hilo = [tuple(a*.5+b*.5 for a, b in zip(hexa(t), hexa('#dcc89c'))) for t in tintas]
    for j in range(k):
        for i in range(n):
            i2 = (i+1) % n
            caras.append((j*n+i, j*n+i2, (j+1)*n+i2, (j+1)*n+i))
            tinta.append(claro if i % 3 == 0 else sombra if i % 3 == 1 else hilo[(j//3+i//3) % len(hilo)])
    caras += [tuple(range(n)), tuple(range(k*n, k*n+n))]
    tinta += [claro]*2
    p.malla(K, pts, caras, color=tinta, suave=50)
    if cap:
        capitel(p, x, f, z+fuste, r, cap, c, 5)


# ------------------------------------------------------------------ frisos y remates corridos
def cajitas(p, m, lista, c):
    """Muchas cajas (x, f, z, ancho, fondo, alto) en una sola malla."""
    pts, caras = [], []
    for x, f, z, w, d, h in lista:
        o = len(pts)
        pts += [(x+s*w/2, f+t*d/2, z+u*h/2) for u in S for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        caras += [(o, o+1, o+2, o+3), (o+4, o+5, o+6, o+7), (o, o+1, o+5, o+4), (o+1, o+2, o+6, o+5), (o+2, o+3, o+7, o+6), (o+3, o, o+4, o+7)]
    if caras:
        p.malla(m, pts, caras, color=c, suave=20)


def arquillos(p, L, z, alto=.78, cada=.64, f=0., sale=.09, c=CAL):
    """Arcadas ciegas de tres lóbulos que cuelgan de la cornisa y dejan ver el rojo."""
    n = max(1, round(L/cada))
    w = L/n
    a, k = w*.4, alto
    abre = [(-a, 0), (-a, .3*k), (-a*.62, .36*k), (-a*.86, .5*k), (-a*.62, .62*k), (-a*.3, .66*k), (0, .84*k)]
    if p.sencilla:
        abre = [(-a, 0), (-a*.8, .5*k), (0, .84*k)]
    abre += [(-u, v) for u, v in abre[-2::-1]]
    pts, caras = [], []
    for i in range(n):
        x = w*(i+.5)
        o, q = len(pts), len(abre)
        for d in (f+sale, f-.02):
            pts += [(x+u, d, z+v) for u, v in abre]+[(x+w/2, d, z), (x+w/2, d, z+k), (x, d, z+k), (x-w/2, d, z+k), (x-w/2, d, z)]
        t = q+5
        # Cara: mitad izquierda y derecha, en abanico desde la esquina de arriba.
        h = q//2
        caras += [(o+q+4, o, *(o+j for j in range(1, h+1)), o+q+2, o+q+3), (o+q-1, o+q, o+q+1, o+q+2, *(o+j for j in range(h, q-1)))]
        caras += [(o+j, o+j+1, o+t+j+1, o+t+j) for j in range(q-1)]
        caras += [(o+q+4, o, o+t, o+t+q+4), (o+q-1, o+q, o+t+q, o+t+q-1)]
    p.malla(K, pts, caras, color=c, suave=24)
    me = p.partes[-1][0]
    inv = p.marco.to_3x3().inverted()
    if sum((inv @ q.normal).y*q.area for q in me.polygons if abs((inv @ q.normal).y) > .9) > 0:
        me.flip_normals()


def fondo(p, L, h, c=ROJO, z=0.):
    """Pared detrás de los arquillos."""
    hiladas(p, 0, L, [(z, z+h, c, 60)], 0, junta=0)


def cenefa(p, L, z, h=.16, f=0., tintas=MOSAICO, fondo='#f0dca6'):
    """Cinta de mosaico: rombos de color sobre crema."""
    if p.sencilla:
        box(p, E_, L/2, f, z+h/2, L, .04, h, '#d9b468', 0)
        return
    n = max(1, round(L/(h*1.5)))
    w = L/n
    pts, caras, tinta = [], [], []
    for i in range(n):
        x, o = w*i, len(pts)
        pts += [(x, f+.02, z), (x+w, f+.02, z), (x+w, f+.02, z+h), (x, f+.02, z+h), (x+w/2, f+.02, z+.02), (x+w-.012, f+.02, z+h/2), (x+w/2, f+.02, z+h-.02), (x+.012, f+.02, z+h/2)]
        caras += [(o+4, o+5, o+6, o+7), (o, o+1, o+5, o+4), (o+1, o+2, o+6, o+5), (o+2, o+3, o+7, o+6), (o+3, o, o+4, o+7)]
        tinta += [hexa(tintas[i % len(tintas)])]+[hexa(fondo)]*4
    p.malla(L_, pts, caras, color=tinta, suave=10)
    _afuera(p)


def _afuera(p):
    me = p.partes[-1][0]
    inv = p.marco.to_3x3().inverted()
    for q in me.polygons:
        if (inv @ q.normal).y > 0:
            q.flip()


def entablamento(p, planta, z, alto=1.6, sale=.5, cerrada=False, arcos=True, saltar=()):
    """Arquillos, cinta de mosaico, dentículos y corona negra de lluvia, por todos los lados de la planta. Devuelve la cota de arriba."""
    k = alto/1.6
    q = list(planta)+([planta[0]] if cerrada else [])
    for i, (a, b) in enumerate(lados(q)):
        if i in saltar:
            continue
        with cara(p, a, b, z) as L:
            if L < .12:
                continue
            fondo(p, L, .8*k, ROJO if arcos else CAL)
            if arcos:
                arquillos(p, L, 0, .78*k, .64*k)
            cenefa(p, L, .84*k, .16*k, .1)
            if not p.sencilla:
                n = max(1, round(L/(.27*k)))
                cajitas(p, K, [(L*(j+.5)/n, .17*k, 1.14*k, .13*k, .18*k, .18*k) for j in range(n)], CAL)
    corrida(p, planta, [(-.03, z+.76*k), (.12, z+.76*k), (.12, z+.83*k), (.09, z+.84*k), (.09, z+1.02*k), (.1*k, z+1.23*k), (.3*sale/.5, z+1.25*k), (sale*.8, z+1.36*k), (sale, z+1.4*k), (sale, z+1.5*k), (-.03, z+1.5*k)], CAL, K, cerrada=cerrada,
            basta=[(-.03, z+.76*k), (.1, z+.76*k), (.1, z+1.2*k), (sale, z+1.4*k), (sale, z+1.5*k), (-.03, z+1.5*k)])
    corrida(p, planta, [(-.03, z+1.49*k), (sale+.03, z+1.49*k), (sale+.03, z+1.54*k), (sale*.5, z+1.6*k), (-.2, z+1.62*k)], MUSGO, K, cerrada=cerrada, basta=[(-.03, z+1.49*k), (sale+.03, z+1.49*k), (-.2, z+1.6*k)])
    return z+alto


def flor_de_lis(p, x, z, r, f, c):
    """Flor de tres pétalos dentro de un círculo de la baranda."""
    for u, v, k in ((0, .16, 1.), (-.42, -.02, .72), (.42, -.02, .72)):
        p.placa(K, (x+u*r, f-.035, z+v*r), [(-.13*r*k, -.5*r), (-.3*r*k, .0), (-.2*r*k, .34*r*k), (0, .62*r*k), (.2*r*k, .34*r*k), (.3*r*k, .0), (.13*r*k, -.5*r)], .07, bisel=0, color=c)
    box(p, K, x, f, z-.3*r, r*1.1, .09, r*.16, c, 0)


def parapeto(p, L, z=0., h=1.15, f=0., c=CAL, lis=False, cada=None):
    """Baranda calada: riel, pasamano y una fila de círculos con su flor."""
    d = .2
    box(p, K, L/2, f, z+.07, L, d, .14, c, 0)
    box(p, K, L/2, f, z+h-.08, L, d+.08, .16, c, 0 if p.sencilla else .02)
    if p.sencilla:
        box(p, K, L/2, f, z+h/2, L, d*.5, h-.2, '#cfc2aa', 0)
        return
    r = (h-.3)/2
    n = max(1, round(L/(cada or r*2.02)))
    w = L/n
    r = min(r, w/2)
    y = z+h/2-.01
    for i in range(n):
        x = w*(i+.5)
        aro(p, x, y, r-.07, [(0, -.06), (0, .06), (.075, .06), (.075, -.06)], c, f=f, n=14)
        if lis:
            flor_de_lis(p, x, y, r-.07, f, c)
        else:
            q = r-.07
            for g in (0, .5, 1, 1.5):
                a = pi*g+pi/4
                p.placa(K, (x, f-.035, y), [(q*.16*cos(a), q*.16*sin(a)), (q*.62*cos(a-.42), q*.62*sin(a-.42)), (q*.98*cos(a), q*.98*sin(a)), (q*.62*cos(a+.42), q*.62*sin(a+.42))], .07, bisel=0, color=c)
        for s in (0, 1):
            u = x+(w/2-.0)*(1 if s else -1)
            if s or i == 0:
                cajitas(p, K, [(u, f, y+t*(r-.05), .16, .1, .14) for t in S], c)


def gancho(p, x, f, z, d, k=1., c=CAL):
    """Hoja rizada que trepa por un gablete. `d` es hacia dónde sale, en (x, z)."""
    if p.sencilla:
        return
    u, v = d
    p.tubo(K, [(x, f, z), (x+u*.12*k, f, z+v*.12*k+.02*k), (x+u*.2*k, f, z+v*.2*k+.1*k), (x+u*.14*k, f, z+v*.14*k+.16*k)], [.05*k, .06*k, .085*k, .035*k], 5, color=c)


def floron(p, x, f, z, k=1., c=CAL):
    """Remate: nudo, cuatro hojas abiertas y botón."""
    p.torno(K, (x, f, z), [(.09*k, 0), (.07*k, .1*k), (.16*k, .16*k), (.16*k, .22*k), (.06*k, .3*k), (.05*k, .46*k), (.12*k, .62*k), (.1*k, .74*k), (.002, .84*k)], 8, color=c)
    if not p.sencilla:
        for i in range(4):
            a = pi*i/2
            hoja(p, x+.05*k*cos(a), f+.05*k*sin(a), z+.34*k, (cos(a), sin(a)), .2*k, .3*k, .2*k, c, K, False)


def estrella(p, x, z, r, f, c=AZUL, orla=ORO):
    for k, q, d in ((1.18, orla, 0), (.86, c, .02)):
        pts = [(r*k*(1 if i % 2 == 0 else .42)*sin(pi*i/5), r*k*(1 if i % 2 == 0 else .42)*cos(pi*i/5)) for i in range(10)]
        p.placa(L_, (x, f+d, z), pts, .03, bisel=0, color=q)


def gablete(p, x, z, w, h, f, hondo=.3, vano=None, c='#ecd9b6', ganchos=5, remate=1.):
    """Triángulo empinado que baja a sus dos apoyos, con molduras, hojas trepadoras y florón."""
    a = w/2
    filas = [(z+h*i/8, z+h*(i+1)/8, c, 40) for i in range(8)]
    hiladas(p, x-a, x+a, filas, f+hondo, [vano] if vano else (), lambda v: (x-a*(1-(v-z)/h), x+a*(1-(v-z)/h)), K, junta=0)
    l = hypot(a, h)
    n = (h/l, a/l)
    e = .2*remate
    for s in S:
        # Cada faldón es una moldura con su canto y su espalda.
        P = lambda t, u, d: (x+s*(a*(1-t)+n[0]*u), d, z+h*t+n[1]*u)
        perfil = [(-e*.7, f+hondo-.02), (-e*.7, f+hondo+.06), (-e*.2, f+hondo+.12), (e*.5, f+hondo+.16), (e*.8, f+hondo+.1), (e*.8, f-.05), (-e*.7, f-.05)]
        sweep(p, [[P(t, u, d) for u, d in perfil] for t in (0, 1)], CAL, (), K)
        if not p.sencilla:
            for i in range(ganchos):
                q = P((i+.6)/ganchos*.96, e*.8, f+hondo*.5)
                gancho(p, *q, (s*n[0], n[1]), remate*1.25)
    floron(p, x, f+hondo*.5, z+h+.05, remate*1.25)


def rayo(p, a, b, r, c=CAL, m=K):
    p.tubo(m, [a, b], r, 6, color=c)


# ------------------------------------------------------------------ pintura mural
def fresco(p, w, f, tono, n=26, m=None, brillo=L_):
    """Pintura sobre el vano: `tono(u, v)` recibe de -1 a 1 a lo ancho y de 0 a 1 a lo alto, y devuelve un color."""
    if p.sencilla:
        n = 8
    m = m or max(6, round(n*(w.tope-w.z)/(2*w.r)))
    if p.sencilla:
        m = min(m, 9)
    r = Random(7)
    zs = [w.z+(w.tope-w.z-.01)*j/m for j in range(m+1)]
    t = lambda i: r.uniform(-.12, .12) if 0 < i < n and not p.sencilla else 0
    pts = [(w.x+max(.004, w.medio(v))*(2*(i+t(i))/n-1), f, v) for v in zs for i in range(n+1)]
    caras = [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(m) for i in range(n)]
    color = []
    for q in caras:
        u = sum(pts[k][0]-w.x for k in q)/4/w.r
        v = (sum(pts[k][2] for k in q)/4-w.z)/(w.tope-w.z)
        color.append(tuple(max(0, min(1, c*r.uniform(.95, 1.05))) for c in tono(u, v)))
    p.malla(brillo, pts, caras, color=color, suave=30)
    _afuera(p)


def mezcla(a, b, t):
    t = max(0, min(1, t))
    A, B = hexa(a) if isinstance(a, str) else a, hexa(b) if isinstance(b, str) else b
    return tuple(x*(1-t)+y*t for x, y in zip(A, B))


class Pintura:
    """Ilustración por capas de color plano, con contornos suaves, sobre la superficie `f`. Coordenadas en metros (x, z)."""
    def __init__(self, x=0., z=0., k=1.):
        self.x, self.z, self.k, self.capas = x, z, k, []

    def en(self, x, z, k=1., s=1):
        """Otra hoja sobre la misma pintura, corrida, a escala y, con `s` negativo, en espejo."""
        q = Pintura.__new__(Pintura)
        q.capas, q.k = self.capas, self.k*k
        q.x, q.z, q.s = self.x+x*self.k*getattr(self, 's', 1), self.z+z*self.k, s*getattr(self, 's', 1)
        return q

    def _p(self, u, v):
        return self.x+u*self.k*getattr(self, 's', 1), self.z+v*self.k

    def mancha(self, pts, c, suave=4, recto=False):
        """Forma cerrada que pasa por los puntos."""
        n = len(pts)
        q = []
        for i in range(n):
            a, b, d, e = (pts[(i+j) % n] for j in (-1, 0, 1, 2))
            if recto:
                q.append(b)
                continue
            for j in range(suave):
                t = j/suave
                q.append(tuple(.5*(2*b[k]+(d[k]-a[k])*t+(2*a[k]-5*b[k]+4*d[k]-e[k])*t*t+(3*b[k]-a[k]-3*d[k]+e[k])*t**3) for k in (0, 1)))
        self.capas.append(([self._p(*w) for w in q], hexa(c) if isinstance(c, str) else c))
        return self

    def ovalo(self, x, z, a, b, c, n=16):
        return self.mancha([(x+a*cos(2*pi*i/n), z+b*sin(2*pi*i/n)) for i in range(n)], c, recto=True)

    def trazo(self, pts, ancho, c):
        """Pincelada que se adelgaza en las puntas."""
        m = len(pts)
        izq, der = [], []
        for i, (x, z) in enumerate(pts):
            a, b = pts[max(0, i-1)], pts[min(m-1, i+1)]
            l = hypot(b[0]-a[0], b[1]-a[1]) or 1
            n, w = (-(b[1]-a[1])/l, (b[0]-a[0])/l), ancho*(.12+.88*sin(pi*(i+.35)/(m-.3)))/2
            izq.append((x+n[0]*w, z+n[1]*w))
            der.append((x-n[0]*w, z-n[1]*w))
        return self.mancha(izq+der[::-1], c, 3)

    def pintar(self, p, f, dentro=None, paso=.0022, m=L_):
        """Deja la pintura en la pieza. `dentro` es el vano que la recorta."""
        pts, caras, tinta = [], [], []
        for i, (q, c) in enumerate(self.capas):
            o = len(pts)
            if dentro:
                q = [(max(dentro.x-dentro.medio(min(dentro.tope, max(dentro.z, z))), min(dentro.x+dentro.medio(min(dentro.tope, max(dentro.z, z))), x)), min(dentro.tope, max(dentro.z, z))) for x, z in q]
            pts += [(x, f+.004+paso*i, z) for x, z in q]
            caras.append(tuple(range(o, o+len(q))))
            tinta.append(c)
        p.malla(m, pts, caras, color=tinta, suave=10)
        _afuera(p)


def rostro(d, x, z, k, piel='#e3b08a', pelo=None, mira=.25):
    """Cara de tres cuartos: óvalo, sombra, cejas, ojos, nariz y boca."""
    q = d.en(x, z, k)
    s = mezcla(piel, '#7a3f2c', .38)
    if pelo:
        q.ovalo(0, .12, 1.22, 1.3, pelo)
    q.mancha([(-.78, .5), (-.4, 1.05), (.3, 1.08), (.76, .6), (.74, -.1), (.42, -.86), (.05, -1.12), (-.38, -.9), (-.74, -.2)], piel)
    q.mancha([(.36, 1.02), (.76, .6), (.74, -.1), (.42, -.86), (.05, -1.12), (.3, -.6), (.42, .0), (.36, .5)], mezcla(piel, '#9a5236', .3))
    for u in (-.4+mira*.4, .22+mira*.4):
        q.trazo([(u-.2, .3), (u, .38), (u+.2, .28)], .09, mezcla(s, '#2a1812', .4))
        q.mancha([(u-.16, .06), (u, .15), (u+.16, .05), (u, .0)], '#3a241c')
    q.trazo([(mira*.45, .2), (mira*.6+.02, -.22), (mira*.35, -.28)], .09, s)
    q.trazo([(-.2+mira*.4, -.58), (mira*.4, -.62), (.22+mira*.4, -.56)], .13, '#a94a3c')


def persona(d, x, z, h, manto, tunica='#8a5a3a', piel='#e0ab84', pelo='#3a251b', manos=True, halo=True, velo=True, s=1):
    """Figura de pie, de manto y túnica con sus pliegues. `h` es el alto en metros."""
    q = d.en(x, z, h, s)
    m1, m2, m3 = mezcla(manto, '#fff3d6', .24), manto, mezcla(manto, '#1d1218', .42)
    t2 = mezcla(tunica, '#1d1218', .34)
    if halo:
        q.ovalo(0, .87, .135, .135, '#c98f2e', 24)
        q.ovalo(0, .87, .125, .125, '#f7dc86', 24)
    q.mancha([(-.13, .8), (-.2, .66), (-.215, .5), (-.19, .3), (-.235, .1), (-.25, 0), (.25, 0), (.22, .14), (.195, .32), (.21, .5), (.2, .66), (.13, .8)], m2)
    q.mancha([(.06, .78), (.13, .8), (.2, .66), (.21, .5), (.195, .32), (.22, .14), (.25, 0), (.12, 0), (.13, .2), (.1, .45), (.12, .62)], m3)
    q.mancha([(-.13, .79), (-.2, .66), (-.212, .5), (-.187, .3), (-.232, .1), (-.2, .06), (-.16, .3), (-.18, .5), (-.165, .66)], m1)
    q.mancha([(-.07, .77), (.06, .77), (.085, .6), (.075, .4), (.115, .15), (.12, 0), (-.12, 0), (-.1, .18), (-.08, .42), (-.1, .6)], tunica)
    for a, b, c in ((-.05, .5, -.07), (.0, .48, .0), (.045, .46, .07)):
        q.trazo([(a, b), ((a+c)/2+.012, .25), (c, .02)], .022, t2)
    for a, b in ((-.155, .52), (.165, .5), (-.18, .28)):
        q.trazo([(a, b), (a-.012, b-.16), (a-.03 if a < 0 else a+.02, b-.3)], .02, m3 if a < 0 else mezcla(m3, '#000000', .3))
    if manos:
        # Mangas que se juntan sobre el pecho.
        q.mancha([(-.18, .66), (-.1, .69), (-.01, .6), (-.03, .545), (-.12, .52), (-.19, .56)], m1)
        q.mancha([(.17, .66), (.1, .69), (.01, .6), (.03, .545), (.12, .52), (.18, .56)], mezcla(m2, m3, .4))
        q.mancha([(-.035, .57), (-.022, .64), (0, .685), (.022, .64), (.036, .57), (0, .545)], piel)
        q.trazo([(.0, .56), (.002, .62), (.002, .67)], .008, mezcla(piel, '#7a3f2c', .5))
    q.mancha([(-.045, .76), (-.035, .81), (.035, .81), (.045, .76), (0, .735)], mezcla(piel, '#9a5236', .35))
    if velo:
        q.mancha([(-.085, .95), (0, .985), (.085, .95), (.115, .85), (.12, .74), (.06, .76), (.066, .85), (0, .93), (-.066, .85), (-.06, .76), (-.12, .74), (-.115, .85)], m2)
        rostro(q, 0, .855, .06, piel)
        q.mancha([(-.087, .95), (0, .99), (.087, .95), (.118, .85), (.07, .845), (.045, .915), (0, .932), (-.045, .915), (-.07, .845), (-.118, .85)], m2)
        q.trazo([(-.112, .84), (-.08, .945), (0, .984)], .016, m1)
    else:
        rostro(q, 0, .86, .06, piel, pelo)
        q.mancha([(-.076, .86), (-.074, .93), (-.03, .965), (.04, .963), (.078, .92), (.076, .85), (.055, .905), (-.04, .91)], pelo)
    return q


def fresco_figuras(p, w, f, grupo, cielo=('#d9b464', '#f3e2ae'), suelo=None):
    """Fondo dorado con sus rayos y las figuras de `grupo`: (x, alto, manto, túnica, opciones), con x en fracción del medio ancho."""
    fresco(p, w, f, lambda u, v: mezcla(cielo[1], cielo[0], min(1, hypot(u*.8, (v-.62)*1.3))), 14)
    if p.sencilla:
        n = Pintura()
        for x, h, m, t, *_ in grupo:
            H = h*(w.tope-w.z)
            n.mancha([(w.x+x*w.r-H*.2, w.z), (w.x+x*w.r+H*.2, w.z), (w.x+x*w.r+H*.12, w.z+H*.8), (w.x+x*w.r-H*.12, w.z+H*.8)], m, recto=True)
        n.pintar(p, f+.01, w)
        return
    d = Pintura()
    alto = w.tope-w.z
    cx, cz = w.x, w.z+alto*.6
    for i in range(18):
        a = 2*pi*(i+.5)/18
        l = alto*.9
        d.mancha([(cx, cz), (cx+l*cos(a-.05), cz+l*sin(a-.05)), (cx+l*cos(a+.05), cz+l*sin(a+.05))], mezcla(cielo[1], '#fff6d6', .5), recto=True)
    if suelo:
        r = Random(5)
        for i, c in enumerate(suelo):
            b = alto*(.16-.05*i)
            d.mancha([(w.x-w.r, w.z), *[(w.x-w.r+2*w.r*j/7, w.z+b*r.uniform(.7, 1.25)) for j in range(8)], (w.x+w.r, w.z)], c)
    for x, h, m, t, *op in grupo:
        persona(d, w.x+x*w.r, w.z+alto*.015, alto*h, m, t, **(op[0] if op else {}))
    d.pintar(p, f, w)


# ------------------------------------------------------------------ rosetón
def roseton(p, x, z, r, f=0., hondo=.32, petalos=8, luz=False, tonos=('#3f5fa3', '#a8433c', '#d9a648', '#4d8a72')):
    """Vidriera redonda: ojo, pétalos y plomos. `luz` la pinta encendida, para verla desde adentro."""
    y, m = f-hondo, 'vitral' if luz else V
    if not luz:
        p.torno(V, (x, y-.05, z), [(r, 0), (r, .05)], 28, cabeceo=90, color='#8fa2b8')
    else:
        p.torno('vitral', (x, y-.05, z), [(r, 0), (r, .05)], 12 if p.sencilla else 28, cabeceo=90, color='#8fa6d2')
    if p.sencilla:
        aro(p, x, z, r*.3, [(-.05, -.02), (-.05, .06), (.05, .06), (.05, -.02)], CAL, f=y, n=8)
        for i in range(petalos):
            a = 2*pi*i/petalos
            p.tubo(K, [(x+r*.32*cos(a), y+.03, z+r*.32*sin(a)), (x+r*cos(a), y+.03, z+r*sin(a))], .05, 4, color=CAL)
        return
    pts, caras, tinta = [], [], []
    for i in range(petalos):
        a = 2*pi*(i+.5)/petalos
        q = pi/petalos*.86
        gota = [(r*.33, 0), (r*.55, -q*.8), (r*.8, -q*.86), (r*.94, -q*.4), (r*.98, 0), (r*.94, q*.4), (r*.8, q*.86), (r*.55, q*.8)]
        for k, (e, c) in enumerate(((1, tonos[i % len(tonos)]), (.62, tonos[(i+2) % len(tonos)]))):
            o = len(pts)
            cx = r*.68
            for d, g in gota:
                u, v = d*cos(g)-cx, d*sin(g)
                u, v = cx+u*e, v*e
                pts.append((x+u*cos(a)-v*sin(a), y+.012+.006*k, z+u*sin(a)+v*cos(a)))
            caras.append(tuple(range(o, o+8)))
            tinta.append(tuple(min(1, h*1.0) for h in hexa(c)))
        rayo(p, (x+r*.3*cos(a+pi/petalos), y+.05, z+r*.3*sin(a+pi/petalos)), (x+r*cos(a+pi/petalos), y+.05, z+r*sin(a+pi/petalos)), .055)
    for i in range(6):
        a = pi*i/3
        o = len(pts)
        pts += [(x, y+.02, z), (x+r*.26*cos(a), y+.02, z+r*.26*sin(a)), (x+r*.26*cos(a+pi/3), y+.02, z+r*.26*sin(a+pi/3))]
        caras.append((o, o+1, o+2))
        tinta.append(hexa(tonos[i % 4]))
    p.malla('vitral' if luz else L_, pts, caras, color=tinta if luz else [tuple(v*.55 for v in t) for t in tinta], suave=10)
    _afuera(p)
    aro(p, x, z, r*.28, [(-.035, 0), (-.035, .09), (.035, .09), (.035, 0)], CAL, f=y, n=16)
    aro(p, x, z, r*.985, [(-.05, 0), (-.05, .1), (.03, .1), (.03, 0)], CAL, f=y, n=28)


def vitral(p, w, f, luz=False, cols=3, paso=.42, tonos=('#3f5fa3', '#a8433c', '#d9a648', '#4d8a72', '#7d9cc4', '#c98a5a')):
    """Vidriera alta de rombos emplomados."""
    if not luz:
        lleno(p, w, f, '#8fa2b8', V)
    if luz:
        arquivolta(p, w, [(0, f), (0, .015), (.03, .015), (.03, f)], '#efe0b6', E_, 0, 8)
    if p.sencilla:
        if luz:
            lleno(p, w, f, '#7d90b8', 'vitral')
        return
    r = Random(int(w.x*10+w.z*7))
    n = round((w.tope-w.z)/paso)
    pts, caras, tinta = [], [], []
    for j in range(n):
        a, b = w.z+(w.tope-w.z)*j/n, w.z+(w.tope-w.z)*(j+1)/n
        c = (a+b)/2
        m = w.medio(c)
        for i in range(cols):
            x = w.x-w.r+2*w.r*(i+.5)/cols
            e = w.r/cols
            if abs(x-w.x)+e*.5 > m:
                continue
            o = len(pts)
            pts += [(x-e*.92, f+.012, c), (x, f+.012, a+.02), (x+e*.92, f+.012, c), (x, f+.012, b-.02)]
            caras.append((o, o+1, o+2, o+3))
            t = hexa(r.choice(tonos))
            tinta.append(t if luz else tuple(v*.6 for v in t))
    if luz:
        lleno(p, w, f, '#8fa6d2', 'vitral')
    p.malla('vitral' if luz else L_, pts, caras, color=tinta, suave=10)
    _afuera(p)
    for i in range(1, cols):
        box(p, I, w.x-w.r+2*w.r*i/cols, f+.03, (w.z+w.y)/2, .03, .03, w.y-w.z, '#3b3936', 0)
    for j in range(1, n, 2):
        box(p, I, w.x, f+.03, w.z+(w.tope-w.z)*j/n, 2*w.medio(w.z+(w.tope-w.z)*j/n), .03, .03, '#3b3936', 0)
