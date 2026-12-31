"""Muros con vanos de verdad, tejados de barro y molduras corridas para los hitos.

Todo va en metros: `x` a lo largo del muro, `f` hacia quien lo mira y `z` hacia arriba.
"""
from math import cos, hypot, pi, sin

from sitio import I, K, M, S, T, V, box, strip, sweep

CAL, HUESO, ARENISCA, ZOCALO = '#f6f1e6', '#e9dfcb', '#dcbd84', '#c9b48f'
VINO, SOMBRA = '#6b2519', '#2b2622'
# La textura ya trae el rojo del barro: aquí solo va cuánto se tostó cada teja.
BARROS = ('#ffe2bd', '#eccaa2', '#fff0d8', '#dcb58e', '#f6d6ae')


def contorno(x, z, w, h, arco=False, t=0., n=14):
    """Borde de un vano, de la jamba izquierda a la derecha y separado `t` del hueco. `h` cuenta hasta la clave."""
    a = w/2
    if not arco:
        return [(x-a-t, z), (x-a-t, z+h+t), (x+a+t, z+h+t), (x+a+t, z)]
    r, y = a+t, z+h-a
    return [(x-r, z)]+[(x-r*cos(pi*i/n), y+r*sin(pi*i/n)) for i in range(n+1)]+[(x+r, z)]


def tapia(p, m, x0, x1, z0, z1, g, vanos=(), c=CAL, f=0., n=14):
    """Muro con su cara de afuera en `f` y grueso `g`. Cada vano es (x, z, ancho, alto[, arco])."""
    # Una sola malla cosida: así ninguna junta se nota en la sombra ni en la mancha del pañete.
    aire = [] if p.sencilla else [.32]
    def reglas(lo, hi, bordes):
        fijos = sorted({lo, hi, *[q for q in bordes if lo < q < hi]})
        sueltos = [q+s*d for q in fijos for d in aire for s in S]
        out = list(fijos)
        for q in sorted(sueltos):
            if lo < q < hi and min(abs(q-r) for r in out) > .16:
                out.append(q)
        out.sort()
        if p.sencilla:
            return out
        # Ningún paño pasa de 1,3 m: así la sombra de un rincón no se riega por toda la pared.
        fin = []
        for a, b in zip(out, out[1:]):
            k = max(1, round((b-a)/1.3))
            fin += [a+(b-a)*i/k for i in range(k)]
        return fin+[out[-1]]
    xs = reglas(x0, x1, [q for x, _, w, *_ in vanos for q in (x-w/2, x+w/2)])
    zs = reglas(z0, z1, [q for _, z, _, h, *_ in vanos for q in (z, z+h)])
    lleno = lambda i, j: 0 <= i < len(xs)-1 and 0 <= j < len(zs)-1 and not any(
        abs((xs[i]+xs[i+1])/2-x) < w/2 and z <= (zs[j]+zs[j+1])/2 < z+h for x, z, w, h, *_ in vanos)
    pts, idx, caras = [], {}, []
    def v(i, j, k):
        if (i, j, k) not in idx:
            idx[i, j, k] = len(pts)
            pts.append((xs[i], f-g*k, zs[j]))
        return idx[i, j, k]
    for i in range(len(xs)-1):
        for j in range(len(zs)-1):
            if not lleno(i, j):
                continue
            for k in (0, 1):
                caras.append((v(i, j, k), v(i+1, j, k), v(i+1, j+1, k), v(i, j+1, k)))
            for (di, dj), (p0, p1) in {(-1, 0): ((i, j), (i, j+1)), (1, 0): ((i+1, j), (i+1, j+1)), (0, -1): ((i, j), (i+1, j)), (0, 1): ((i, j+1), (i+1, j+1))}.items():
                if not lleno(i+di, j+dj):
                    caras.append((v(*p0, 0), v(*p1, 0), v(*p1, 1), v(*p0, 1)))
    if caras:
        p.malla(m, pts, caras, color=c, suave=30, corrido=False)
    for x, z, w, h, *arco in vanos:
        if arco and arco[0]:
            r, y, k = w/2, z+h-w/2, 4 if p.sencilla else n//2
            for s in S:
                # Las enjutas van en las mismas medidas del muro: la mancha del pañete pasa de largo.
                q = [(x+s*r*cos(pi*i/2/k), y+r*sin(pi*i/2/k)) for i in range(k+1)]+[(x+s*r, y+r)]
                e = len(q)
                p.malla(m, [(u, f-d, v) for d in (0, g) for u, v in q], [tuple(range(e)), tuple(range(2*e-1, e-1, -1))]+[(i, (i+1) % e, e+(i+1) % e, e+i) for i in range(e)], color=c, suave=30, corrido=False)


def marco(p, x, z, w, h, arco=False, c=HUESO, m=K, f=0., ancho=.16, sale=.07, entra=.05, n=14):
    """Jambas y rosca de una sola moldura."""
    if p.sencilla:
        n = 6
        perfil = [(-.008, -entra), (-.008, sale), (ancho, sale), (ancho, -entra)]
    else:
        # Un pelo por dentro del hueco, para que no titile contra el canto del muro.
        perfil = [(-.008, -entra), (-.008, sale*.7), (ancho*.18, sale), (ancho*.62, sale), (ancho*.72, sale*.55), (ancho*.9, sale*.55), (ancho, sale*.3), (ancho, -entra)]
    bordes = [contorno(x, z, w, h, arco, t, n) for t, _ in perfil]
    sweep(p, [[(b[j][0], f+d, b[j][1]) for b, (_, d) in zip(bordes, perfil)] for j in range(len(bordes[0]))], c, (), m)


def lienzo(p, m, x, z, w, h, arco, f, c, n=14):
    """Cara plana del tamaño del vano, con uv de cero a uno."""
    borde = contorno(x, z, w, h, arco, 0, 6 if p.sencilla else n)
    p.malla(m, [(u, f, v) for u, v in borde], [tuple(range(len(borde)))], color=c, suave=20, corrido=False)
    me = p.partes[-1][0]
    if me.polygons[0].normal.y > 0:
        me.flip_normals()
    for i, l in enumerate(me.loops):
        q = me.vertices[l.vertex_index].co
        me.uv_layers[0].data[i].uv = ((q.x-x)/w+.5, (q.z-z)/h)


def ventana(p, x, z, w, h, arco=False, f=0., hondo=.26, hojas=2, filas=2, c=VINO, cm=HUESO, ancho=.14, sale=.06, repisa=True, vidrio='#ffffff', n=14, m=M):
    """Vidriera metida en el muro, con su marco, su cruceta y su repisa."""
    lienzo(p, V, x, z, w, h, arco, f-hondo+.02, vidrio, n)
    if ancho:
        marco(p, x, z, w, h, arco, cm, K, f, ancho, sale, .04, n)
    e, y = .055, f-hondo+.045
    if p.sencilla:
        # De lejos bastan el hueco oscuro y el parteluz.
        box(p, m, x, y, z+h/2, .07, .05, h-.04, c, 0)
        return
    marco_m = [(-e, -.03), (-e, .03), (.01, .03), (.01, -.03)]
    bordes = [contorno(x, z, w, h, arco, t, 6 if p.sencilla else n) for t, _ in marco_m]
    sweep(p, [[(b[j][0], y+d, b[j][1]) for b, (_, d) in zip(bordes, marco_m)] for j in range(len(bordes[0]))], c, (), m)
    alto = h-(w/2 if arco else 0)
    box(p, m, x, y, z+e/2, w, .06, e, c, 0)
    for i in range(1, hojas):
        u = x-w/2+w*i/hojas
        box(p, m, u, y, z+h/2-(0 if arco else 0), .045, .05, h-.02 if not arco or abs(u-x) < .01 else alto, c, 0)
    for j in range(1, filas+1 if arco else filas):
        box(p, m, x, y, z+alto*j/filas, w, .045, .04, c, 0)
    if repisa:
        box(p, K, x, f+.05-hondo/2+.04, z-.05, w+2*ancho+.08, hondo+.16, .1, cm, .014)


def cornisa(p, x0, x1, z, alto, sale, c=HUESO, m=K, f=0., inglete=(0, 0)):
    """Moldura corrida con perfil de gola. `inglete` alarga cada punta para cerrar esquinas."""
    perfil = [(-.05, 0), (.12, 0), (.16, .16), (.42, .3), (.52, .46), (.52, .56), (.86, .72), (1, .84), (1, 1), (-.05, 1)]
    if p.sencilla:
        perfil = [(-.05, 0), (.16, 0), (1, .8), (1, 1), (-.05, 1)]
    sweep(p, [[(x+s*k*max(0, a)*sale, f+a*sale, z+b*alto) for a, b in perfil] for x, s, k in ((x0, -1, inglete[0]), (x1, 1, inglete[1]))], c, (), m)


def faldon(p, a, b, c, d, paso=.27, r=.083, canto=.1, forro='#efe6d4', alero=True, semilla=0):
    """Tejado plano de cuatro esquinas (x, f, z): alero de `a` a `b` y arriba de `d` a `c`. De cerca lleva cada canal."""
    from mathutils import Vector
    A, B, C, D = (Vector((q[0], -q[1], q[2])) for q in (a, b, c, d))
    u = (B-A).normalized()
    n = u.cross(D-A).normalized()
    if n.z < 0:
        n = -n
    v = n.cross(u)
    if v.z < 0:
        v = -v
    pl = lambda q: (q.x, -q.y, q.z)
    baja = n*canto
    p.malla(T, [pl(q) for q in (A, B, C, D)], [(0, 1, 2, 3)], color=BARROS[1], suave=10, veta='x' if abs(u.y) > .7 else 'y')
    if p.partes[-1][0].polygons[0].normal.z < 0:
        p.partes[-1][0].flip_normals()
    fondo = [q-baja for q in (A, B, C, D)]
    p.malla('panete', [pl(q) for q in (A, B, C, D, *fondo)], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7)], color=forro, suave=10)
    if p.sencilla:
        return
    L = (B-A).length
    e = lambda q: ((q-A).dot(u), (q-A).dot(v))
    (cx, cy), (dx, dy) = e(C), e(D)
    grupos = {k: ([], []) for k in range(len(BARROS))}
    total = max(1, round(L/paso))
    for i in range(total):
        s = (i+.5)*L/total
        alto = dy
        if dx > .01 and s < dx:
            alto = dy*s/dx
        if cx < L-.01 and s > cx:
            alto = cy*(L-s)/(L-cx)
        if alto < .25:
            continue
        pts, caras = grupos[(i*7+i//3+semilla) % len(BARROS)]
        o = len(pts)
        base = A+u*s
        for y, k, dz in ((-.07, 1.06, .012), (alto, .94, 0)):
            for j in range(5):
                g = pi*j/4
                pts.append(pl(base+v*y+u*(cos(g)*r*k)+n*(sin(g)*r*k*1.05+dz)))
        caras += [(o+j, o+j+1, o+j+6, o+j+5) for j in range(4)]
        if alero:
            caras.append((o+4, o+3, o+2, o+1, o))
    for k, (pts, caras) in grupos.items():
        if pts:
            p.malla(T, pts, caras, color=BARROS[k], suave=60, veta='x' if abs(u.y) > .7 else 'y')


def caballete(p, a, b, r=.15, tramo=.44):
    """Teja de cumbrera, una sobre otra."""
    largo = hypot(*(j-i for i, j in zip(a, b)))
    if p.sencilla:
        p.tubo(T, [a, b], r, 4, color=BARROS[0])
        return
    n = max(1, round(largo/tramo))
    q = lambda t: tuple(i+(j-i)*t for i, j in zip(a, b))
    for i in range(n):
        p.tubo(T, [q(i/n), q(min(1, (i+1.12)/n))], [r*1.05, r*.9], 8, color=BARROS[i*3 % 5])


def corona(p, cx, cf, z, dentro, fuera, alto, barro=True):
    """Alero de teja que da la vuelta a una torre cuadrada. `dentro` y `fuera` son medios lados."""
    for i in range(4):
        a, b, c, d = [(-fuera, fuera), (fuera, fuera), (dentro, dentro), (-dentro, dentro)]
        co, si = round(cos(i*pi/2)), round(sin(i*pi/2))
        g = lambda q, y: (cx+q[0]*co+q[1]*si, cf-q[0]*si+q[1]*co, y)
        faldon(p, g(a, z), g(b, z), g(c, z+alto), g(d, z+alto), .235, .072, .07, semilla=i)
        if not p.sencilla:
            p.tubo(T, [g(b, z+.04), g(c, z+alto+.03)], .085, 7, color=BARROS[0])


def cono(p, cx, cf, r0, r1, z0, z1, g0, g1, paso=.27, r=.083, cada=14):
    """Tejado en abanico entre dos ángulos, medidos desde el frente hacia la derecha."""
    n = max(4, cada//(3 if p.sencilla else 1))
    P = lambda g, q, z: (cx+q*sin(g), cf+q*cos(g), z)
    ang = [g0+(g1-g0)*i/n for i in range(n+1)]
    p.malla(T, [P(g, r0, z0) for g in ang]+[P(g, r1, z1) for g in ang], [(i, i+1, n+2+i, n+1+i) for i in range(n)], color=BARROS[1], suave=50)
    if p.partes[-1][0].polygons[0].normal.z < 0:
        p.partes[-1][0].flip_normals()
    p.malla('panete', [P(g, r0, z0) for g in ang]+[P(g, r0, z0-.1) for g in ang]+[P(g, r0-.9, z0-.1+(z1-z0)*.9/max(.1, r0-r1)*.4) for g in ang],
            [(i, i+1, n+2+i, n+1+i) for i in range(n)]+[(n+1+i, n+2+i, 2*n+3+i, 2*n+2+i) for i in range(n)], color='#efe6d4', suave=50)
    if p.sencilla:
        return
    total = round(abs(g1-g0)*r0/paso)
    grupos = {k: ([], []) for k in range(len(BARROS))}
    largo = hypot(r0-r1, z1-z0)
    for i in range(total):
        g = g0+(g1-g0)*(i+.5)/total
        # Hacia arriba las canales se juntan: una de cada dos se queda a mitad de camino.
        hasta = 1 if i % 2 == 0 else min(1, .55*r0/max(.1, r0-r1))
        pts, caras = grupos[(i*7+i//3) % len(BARROS)]
        o = len(pts)
        for t in (-.07/largo, hasta):
            q, z = r0+(r1-r0)*t, z0+(z1-z0)*t
            k = r*max(.45, q/r0)
            for j in range(5):
                h = pi*j/4
                a = g+cos(h)*k/q
                pts.append(P(a, q+sin(h)*k*(z1-z0)/largo, z+sin(h)*k*(r0-r1)/largo))
        caras += [(o+j, o+j+1, o+j+6, o+j+5) for j in range(4)]+[(o+4, o+3, o+2, o+1, o)]
    for k, (pts, caras) in grupos.items():
        if pts:
            p.malla(T, pts, caras, color=BARROS[k], suave=60)


def sillares(p, x, f, z, w, d, h, hilada=.55, colores=(ARENISCA, '#d3b176', '#e2c792', '#cfa96b'), m=K, junta=.012):
    """Pilar macizo de bloques, con la junta hundida."""
    if p.sencilla:
        box(p, m, x, f, z+h/2, w, d, h, ARENISCA, 0)
        return
    n = max(1, round(h/hilada))
    box(p, m, x, f, z+h/2, w-.04, d-.04, h, '#a98f62', 0)
    for i in range(n):
        a = h/n
        box(p, m, x, f, z+a*(i+.5), w, d, a-junta, colores[(i*5+int(abs(x)*3)) % len(colores)], .014)
