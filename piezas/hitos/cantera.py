"""Cantería de los hitos: muros de sillares, molduras que doblan esquinas, capiteles, nichos y pináculos.

Metros: `x` a lo largo de la fachada, `f` hacia quien la mira y `z` hacia arriba.
"""
from math import cos, hypot, pi, sin
from random import Random

from albanil import contorno
from sitio import I, K, M, S, box, strip, sweep
from taller import hexa

PIEDRAS = ('#ecdcb6', '#dfc891', '#d3b179', '#e6d6b1', '#cfbd97', '#f2e8cb', '#c79f68', '#e2cd9c')
PESOS = (6, 5, 3, 6, 4, 3, 1, 4)
MOLDURA, OSCURA, DORADO = '#e2d1a6', '#8f8570', '#c79a45'


def silleria(p, x0, x1, z0, z1, f=0., vanos=(), largo=1., alto=.5, semilla=0, tonos=PIEDRAS, pesos=PESOS, m=K, junta=.011, plana=None):
    """Cara de sillares de tonos mezclados con la junta hundida. Cada vano es (x, z, ancho, alto…) y queda libre."""
    r = Random(f'{x0:.2f}{z0:.2f}{semilla}')
    if p.sencilla:
        alto, largo = alto*2.1, largo*2.2
    n = max(1, round((z1-z0)/alto))
    fijos = sorted({z0, z1, *[q for _, z, _, h, *_ in vanos for q in (z, z+h) if z0+.02 < q < z1-.02]})
    lineas = fijos+[q for q in (z0+(z1-z0)*i/n for i in range(1, n)) if min(abs(q-w) for w in fijos) > alto*.36]
    lineas.sort()
    alta = (z0 > 14 if plana is None else plana) and not p.sencilla  # Allá arriba basta la cara: la junta la pone el muro de atrás.
    pts, caras, tinta = [], [], []
    medio = [sum(hexa(t)[i]*w for t, w in zip(tonos, pesos))/sum(pesos[:len(tonos)]) for i in range(3)]
    for k, (a, b) in enumerate(zip(lineas, lineas[1:])):
        c = (a+b)/2
        libres = [(x0, x1)]
        for x, z, w, h, *_ in vanos:
            if z < c < z+h:
                libres = [q for u, v in libres for q in ((u, min(v, x-w/2)), (max(u, x+w/2), v)) if q[1]-q[0] > .03]
        for u, v in libres:
            total = v-u
            cuantos = max(1, round(total/largo+(.35 if k % 2 else -.1)))
            pasos = [r.uniform(.62, 1.38) for _ in range(cuantos)]
            if cuantos > 1:
                pasos[0] *= .55 if k % 2 else 1
            suma, q = sum(pasos), u
            for paso in pasos:
                e = q+total*paso/suma
                tono = hexa(r.choices(tonos, pesos)[0])
                luz = r.uniform(.94, 1.04)
                # De lejos las piedras se funden: solo queda un rastro de su tono.
                tono = tuple(min(1, (t*.5+u_*.5 if p.sencilla else t)*luz) for t, u_ in zip(tono, medio))
                if p.sencilla:  # Sin juntas la pared brilla más: se baja hasta igualar a la de cerca.
                    tono = tuple(t*k_ for t, k_ in zip(tono, (.965, .95, .91)))
                o = len(pts)
                if alta:
                    j = min(junta*1.3, (e-q)*.2)
                    pts += [(q+j, f, a+j), (e-j, f, a+j), (e-j, f, b-j), (q+j, f, b-j)]
                    caras.append((o, o+1, o+2, o+3))
                    tinta.append(tono)
                elif p.sencilla:
                    pts += [(q, f, a), (e, f, a), (e, f, b), (q, f, b)]
                    caras.append((o, o+1, o+2, o+3))
                    tinta.append(tono)
                else:
                    j = min(junta, (e-q)*.2)
                    pts += [(q, f-.02, a), (e, f-.02, a), (e, f-.02, b), (q, f-.02, b), (q+j, f, a+j), (e-j, f, a+j), (e-j, f, b-j), (q+j, f, b-j)]
                    caras += [(o+4, o+5, o+6, o+7), (o, o+1, o+5, o+4), (o+1, o+2, o+6, o+5), (o+2, o+3, o+7, o+6), (o+3, o, o+4, o+7)]
                    hondo = tuple(t*.62 for t in tono)
                    tinta += [tono, hondo, hondo, hondo, hondo]
                q = e
    if not caras:
        return
    p.malla(m, pts, caras, color=tinta, suave=8)
    _frente(p)


def _frente(p, hacia=-1):
    """Las mallas abiertas pueden quedar al revés: aquí se voltean hacia quien mira la fachada."""
    me = p.partes[-1][0]
    n = p.marco.to_3x3().inverted() if abs(p.marco.to_3x3().determinant()-1) < 1e-3 else None
    suma = 0
    for q in list(me.polygons)[::7]:
        v = n @ q.normal if n else q.normal
        suma += v.y*q.area
    if suma*hacia < 0:
        me.flip_normals()


def corrida(p, planta, perfil, c=MOLDURA, m=K, basta=None, suave=28, cerrada=False):
    """Moldura que sigue una planta quebrada (x, f) de izquierda a derecha. `perfil` son pares (salida, z)."""
    if p.sencilla:
        perfil = basta or ([perfil[0]]+perfil[1:-1:max(1, (len(perfil)-2)//3)]+[perfil[-1]] if len(perfil) > 6 else perfil)
    q = list(planta)
    if cerrada:
        q = q+[q[0]]
    norma = []
    for a, b in zip(q, q[1:]):
        l = hypot(b[0]-a[0], b[1]-a[1])
        norma.append((-(b[1]-a[1])/l, (b[0]-a[0])/l))
    filas = []
    for i, (x, f) in enumerate(q):
        if cerrada:
            u, v = norma[i-1], norma[i % len(norma)]
        else:
            u, v = norma[max(0, i-1)], norma[min(len(norma)-1, i)]
        k = 1+u[0]*v[0]+u[1]*v[1]
        n = ((u[0]+v[0])/k, (u[1]+v[1])/k)
        filas.append([(x+n[0]*s, f+n[1]*s, z) for s, z in perfil])
    sweep(p, filas, c, (), m, suave)


def gola(z, alto, sale, dentro=-.06):
    """Cornisa clásica: filete, cuarto bocel, corona y gola."""
    return [(dentro, z), (.1*sale, z), (.14*sale, z+.12*alto), (.36*sale, z+.26*alto), (.44*sale, z+.4*alto), (.44*sale, z+.46*alto),
            (.8*sale, z+.5*alto), (.8*sale, z+.72*alto), (.86*sale, z+.76*alto), (.96*sale, z+.88*alto), (sale, z+.95*alto), (sale, z+alto), (dentro, z+alto)]


def goteron(p, planta, z, sale, dentro=-.06, c=OSCURA, cerrada=False):
    """Lomo de la cornisa, negro de lluvia."""
    corrida(p, planta, [(dentro, z-.01), (sale+.03, z-.01), (sale+.03, z+.05), (sale*.5, z+.1), (dentro, z+.13)], c, K, cerrada=cerrada, basta=[(dentro, z), (sale+.03, z), (sale+.03, z+.06), (dentro, z+.12)])


def basamento(z, alto, sale):
    """Moldura de zócalo, vista por arriba."""
    return [(-.06, z), (sale, z), (sale, z+.35*alto), (sale*.9, z+.5*alto), (sale*.45, z+.66*alto), (sale*.3, z+.9*alto), (0, z+alto), (-.06, z+alto)]


def escalones(pasos, izquierda=None, derecha=None):
    """Planta quebrada a partir de tramos seguidos (x0, x1, f)."""
    out = []
    if izquierda is not None:
        out.append((pasos[0][0], izquierda))
    for a, b, f in pasos:
        for q in ((a, f), (b, f)):
            if not out or hypot(out[-1][0]-q[0], out[-1][1]-q[1]) > 1e-4:
                out.append(q)
    if derecha is not None:
        out.append((pasos[-1][1], derecha))
    return out


def pilastra(p, a, b, z0, z1, f0, f1, semilla=0, capitel=.9, base=.42, tonos=PIEDRAS):
    """Pilastra lisa de sillares con basa y capitel toscano."""
    zb, zc = z0+base, z1-capitel
    box(p, K, (a+b)/2, (f0+f1)/2-.02, (z0+z1)/2, b-a-.03, f1-f0-.01, z1-z0, '#d8c497', 0)
    silleria(p, a, b, zb, zc, f1, (), 1.1, .5, semilla, tonos)
    pl = [(a, f0), (a, f1), (b, f1), (b, f0)]
    corrida(p, pl, [(-.04, z0), (.1, z0), (.1, z0+.16), (.13, z0+.2), (.1, z0+.27), (.05, z0+.3), (.05, z0+.36), (0, z0+base), (-.04, z0+base)])
    corrida(p, pl, [(-.04, zc), (.05, zc), (.05, zc+.07), (.01, zc+.09), (.01, zc+capitel*.46), (.06, zc+capitel*.5), (.12, zc+capitel*.66), (.17, zc+capitel*.72), (.17, zc+capitel*.94), (.2, zc+capitel), (-.04, zc+capitel)])


def hoja(p, x, f, z, d, ancho, alto, vuelo, c=DORADO, m='liso', fino=True):
    """Hoja de acanto: sube pegada al vaso y se dobla en la punta. `d` es hacia dónde sale, en planta."""
    u, v = d
    w = (-v, u)
    filas = []
    corte = ((0, .72, 0, .3), (.3, 1, .1, .5), (.62, .92, .22, .5), (.86, .66, .62, .4), (.96, .4, 1, .3), (.84, .14, 1.12, .2)) if fino else ((0, .8, 0, .3), (.6, .95, .2, .5), (.96, .5, .9, .3), (.84, .2, 1.1, .2))
    for t, a, s, g in corte:
        s, a, g = s*vuelo, a*ancho/2, g*ancho*.22
        filas.append([(x+u*s-w[0]*a, f+v*s-w[1]*a, z+t*alto), (x+u*(s+g), f+v*(s+g), z+t*alto-(0 if t < .8 else -g*.4)),
                      (x+u*s+w[0]*a, f+v*s+w[1]*a, z+t*alto), (x+u*(s-g*.5), f+v*(s-g*.5), z+t*alto)])
    sweep(p, filas, c, (), m, 50)


def voluta(p, x, f, z, d, r, c=DORADO, m='liso', grueso=.2, vueltas=1.6, n=15):
    """Espiral que sale hacia `d` y se enrolla sobre sí misma."""
    u, v = d
    q = [(r*(1-.8*i/n), pi*.75-2*pi*vueltas*i/n) for i in range(n+1)]
    p.tubo(m, [(x+u*a*cos(g), f+v*a*cos(g), z+a*sin(g)) for a, g in q], [r*grueso*(1.15-.5*i/n) for i in range(n+1)], 6, color=c)


def corintio(p, x, f, z, r, h, c=DORADO, m='liso', tabla=None, fino=True):
    """Capitel de vaso con dos coronas de hojas, volutas en las esquinas y ábaco de lados hundidos."""
    if p.sencilla:
        p.torno(m, (x, f, z), [(r, 0), (r*1.15, h*.4), (r*1.5, h*.86), (r*1.5, h)], 12, color=c)
        return
    p.torno(m, (x, f, z), [(r*1.08, -.02*h), (r*1.12, .02*h), (r*1.02, .06*h), (r*.98, .5*h), (r*1.22, .84*h)], 18, color=c)
    for i in range(8):
        a = pi*i/4
        hoja(p, x+r*cos(a), f+r*sin(a), z+.04*h, (cos(a), sin(a)), r*.86, h*.44, r*.36, c, m, fino)
        a += pi/8
        hoja(p, x+r*cos(a), f+r*sin(a), z+.1*h, (cos(a), sin(a)), r*.74, h*.68, r*.42, c, m, fino)
    for i in range(4):
        a = pi/4+pi*i/2
        d = (cos(a), sin(a))
        voluta(p, x+d[0]*r*1.42, f+d[1]*r*1.42, z+.76*h, d, r*.27, c, m, .3, n=15 if fino else 8)
        if not fino:
            continue
        b = pi*i/2
        d = (cos(b), sin(b))
        voluta(p, x+d[0]*r*1.12-d[1]*r*.2, f+d[1]*r*1.12+d[0]*r*.2, z+.76*h, (-d[1], d[0]), r*.16, c, m, .3)
        voluta(p, x+d[0]*r*1.12+d[1]*r*.2, f+d[1]*r*1.12-d[0]*r*.2, z+.76*h, (d[1], -d[0]), r*.16, c, m, .3)
        p.torno(m, (x+d[0]*r*1.24, f+d[1]*r*1.24, z+.84*h), [(.001, 0), (r*.17, .05*h), (r*.12, .12*h), (.001, .15*h)], 8, color=c)
    abaco(p, x, f, z+.87*h, r*1.62, r*1.26, .13*h, tabla or c, m if not tabla else 'estuco')


def abaco(p, x, f, z, a, b, h, c, m):
    """Tabla de esquinas chaflanadas y lados hundidos."""
    borde = []
    for i in range(4):
        g = pi*i/2
        for k in range(-3, 4):
            t = k/3*.88
            s = b+(a-b)*t*t/.77
            borde.append((s*cos(g)-t*a*sin(g), s*sin(g)+t*a*cos(g)))
    n = len(borde)
    pts = [(x+u*k, f+v*k, z+w) for k, w in ((.93, 0), (1, h*.45), (1, h)) for u, v in borde]
    p.malla(m, pts, [tuple(reversed(range(n))), tuple(range(2*n, 3*n))]+[(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in (0, 1) for i in range(n)], color=c, suave=30)


def corintio_plano(p, x, z, w, d, h, c=DORADO, m='liso', f=0., fino=True):
    """El mismo capitel sobre una pilastra: tres caras a partir del muro."""
    box(p, m, x, f+d/2, z+h*.46, w*1.02, d*1.02, h*.92, c, 0)
    if p.sencilla:
        box(p, m, x, f+d/2, z+h*.9, w*1.3, d*1.4, h*.2, c, 0)
        return
    for i in range(3):
        u = x+(i-1)*w*.35
        hoja(p, u, f+d, z+.04*h, (0, 1), w*.36, h*.44, w*.16, c, m, fino)
    for i in range(4):
        hoja(p, x+(i-1.5)*w*.31, f+d, z+.12*h, (0, 1), w*.3, h*.66, w*.19, c, m, fino)
    for s in S:
        hoja(p, x+s*w/2, f+d*.5, z+.06*h, (s, 0), d*.8, h*.5, w*.16, c, m, fino)
        voluta(p, x+s*w*.56, f+d*1.12, z+.76*h, (s*.7, .7), w*.13, c, m, .3, n=15 if fino else 7)
        if not fino:
            continue
        voluta(p, x+s*w*.14, f+d*1.1, z+.78*h, (-s, 0), w*.08, c, m, .3)
    corrida(p, [(x-w/2, f-.02), (x-w/2, f+d), (x+w/2, f+d), (x+w/2, f-.02)], [(-.02, z+.88*h), (.1*w, z+.88*h), (.14*w, z+.94*h), (.14*w, z+h), (-.02, z+h)], c, m)


def jonico(p, x, z, w, d, h, c=MOLDURA, f=0.):
    """Capitel de volutas sobre una pilastra."""
    pl = [(x-w/2, f-.02), (x-w/2, f+d), (x+w/2, f+d), (x+w/2, f-.02)]
    corrida(p, pl, [(-.02, z), (.03, z), (.03, z+.1*h), (0, z+.14*h), (0, z+.3*h), (.05, z+.42*h), (.06, z+.62*h), (.02, z+.72*h), (.02, z+.78*h), (.08, z+.82*h), (.1, z+.92*h), (.1, z+h), (-.02, z+h)], c)
    r = h*.36
    for s in S:
        p.torno(K, (x+s*w*.47, f+d-.02, z+h*.5), [(r, 0), (r, .1), (r*.7, .1)], 18, cabeceo=90, color=c)
        if not p.sencilla:
            n = 14
            q = [(r*(.92-.72*i/n), pi/2-s*2*pi*1.7*i/n) for i in range(n+1)]
            p.tubo(K, [(x+s*w*.47+a*cos(g), f+d+.09, z+h*.5+a*sin(g)) for a, g in q], [.035*(1.1-.4*i/n) for i in range(n+1)], 5, color='#efe2c0')
            p.torno(K, (x+s*w*.47, f+d+.07, z+h*.5), [(r*.2, 0), (r*.16, .06), (.001, .08)], 8, cabeceo=90, color='#efe2c0')


def columna(p, x, f, z, r, h, c=MOLDURA, m=K, n=26, basa=None):
    """Basa ática de medio diámetro sobre su plinto y fuste con éntasis. Devuelve la cota donde arranca el capitel."""
    b = basa or r
    if p.sencilla:
        box(p, m, x, f, z+b*.2, r*2.7, r*2.7, b*.4, c, 0)
        p.torno(m, (x, f, z+b*.4), [(r*1.2, 0), (r, b*.6), (r*.86, h-b*.4)], 14, color=c)
        return z+h
    box(p, m, x, f, z+b*.17, r*2.76, r*2.76, b*.34, c, .02)
    y = b*.34
    perfil = [(r*1.36, y), (r*1.4, y+.1*b), (r*1.36, y+.22*b), (r*1.2, y+.26*b), (r*1.14, y+.34*b), (r*1.2, y+.42*b), (r*1.26, y+.46*b), (r*1.26, y+.54*b), (r*1.16, y+.62*b), (r*1.06, y+.64*b), (r, y+.74*b)]
    alto = h-b*1.08
    perfil += [(r, y+.74*b+alto*.3), (r*.965, y+.74*b+alto*.62), (r*.88, h-r*.2), (r*.97, h-r*.16), (r*.97, h-r*.06), (r*.88, h)]
    p.torno(m, (x, f, z), perfil, n, color=c, suave=34)
    return z+h


def nicho(p, x, z, w, h, f, hondo=.8, c='#d9c493', concha=False, m=K):
    """Hueco de medio punto con el fondo curvo; arriba, un cuarto de esfera o una concha."""
    n, r = (6 if p.sencilla else 16), w/2
    y = z+h-r
    P = lambda i, k: (x-r*cos(pi*i/n)*k, f-hondo*sin(pi*i/n)*k)
    pts = [(*P(i, 1), a) for a in (z, y) for i in range(n+1)]
    p.malla(m, pts, [(i, i+1, n+2+i, n+1+i) for i in range(n)], color=c, suave=50)
    _frente(p)
    k = 4 if p.sencilla else 8
    pts = []
    for j in range(k+1):
        g = pi/2*j/k
        for i in range(n+1):
            q = 1+(.05*(1 if i % 2 else -1)*cos(g)*sin(g)*2 if concha and not p.sencilla else 0)
            a, b = P(i, cos(g)*q)
            pts.append((a, b, y+r*sin(g)*q))
    p.malla(m, pts, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(k) for i in range(n)], color='#efe2be' if concha else c, suave=20 if concha else 50)
    _frente(p)
    # Repisa sobre la que se para el santo.
    p.malla(m, [(*P(i, 1), z+.01) for i in range(n+1)], [tuple(range(n+1))], color=c, suave=20)
    me = p.partes[-1][0]
    if me.polygons[0].normal.z < 0:
        me.flip_normals()


def pinaculo(p, x, f, z, h, c='#cdbb8f', lado=.52):
    """Obelisco sobre su dado, con bola en la punta."""
    box(p, K, x, f, z+h*.09, lado, lado, h*.18, c, .02)
    box(p, K, x, f, z+h*.2, lado*1.16, lado*1.16, h*.05, OSCURA, .015)
    p.caja(K, (x, f, z+h*.55), (lado*.78, lado*.78, h*.66), color=c, bisel=.02, afina=(.3, .3))
    p.torno(K, (x, f, z+h*.86), [(.05, 0), (.05, h*.02), (h*.055, h*.05), (h*.06, h*.08), (h*.04, h*.115), (.012, h*.135), (.004, h*.17)], 10, color=OSCURA)


def clavos(p, puntos, r=.035, sale=.03, c='#3b2a1c'):
    """Cabezas de clavo, todas en una sola malla."""
    if p.sencilla or not puntos:
        return
    pts, caras = [], []
    for x, f, z in puntos:
        o = len(pts)
        pts += [(x+r*cos(pi*i/3), f, z+r*sin(pi*i/3)) for i in range(6)]+[(x, f+sale, z)]
        caras += [(o+i, o+(i+1) % 6, o+6) for i in range(6)]
    p.malla(I, pts, caras, color=c, suave=60)
    _frente(p)


def porton(p, x, z, w, h, f, tono='#8a5a32', filas=11, cols=4, bandas=5):
    """Hoja de tablones con largueros y clavos, puesta en `x` como centro."""
    box(p, M, x, f-.05, z+h/2, w, .1, h, tono, 0)
    if p.sencilla:
        return
    n = max(3, round(w/.24))
    for i in range(n):
        box(p, M, x-w/2+w*(i+.5)/n, f+.004, z+h/2, w/n-.012, .02, h-.03, (tono, '#7c4f2b', '#94643a')[(i*2+int(h*3)) % 3], .004)
    for j in range(bandas):
        box(p, M, x, f+.02, z+.18+(h-.36)*j/(bandas-1), w-.04, .035, .2, '#7a4c2a', .01)
    clavos(p, [(x-w/2+w*(i+.5)/cols, f+.013 if j % 2 else f+.037, z+.18+(h-.36)*j/(filas-1)) for i in range(cols) for j in range(filas)], .042, .034)


def rosca(p, x, z, w, h, f, ancho=.34, sale=.09, c=MOLDURA, clave=True, n=18):
    """Arquivolta moldurada con impostas y clave."""
    k = 8 if p.sencilla else n
    perfil = [(0, -.05), (0, sale*.55), (ancho*.3, sale*.55), (ancho*.34, sale*.8), (ancho*.7, sale*.8), (ancho*.76, sale*1.2), (ancho, sale*1.2), (ancho, -.05)]
    if p.sencilla:
        perfil = [(0, -.05), (0, sale), (ancho, sale), (ancho, -.05)]
    bordes = [contorno(x, z, w, h, True, t, k) for t, _ in perfil]
    sweep(p, [[(b[j][0], f+d, b[j][1]) for b, (_, d) in zip(bordes, perfil)] for j in range(1, len(bordes[0])-1)], c, (), K, 34)
    y = z+h-w/2
    for s in S:
        silleta = x+s*(w/2+ancho/2)
        box(p, K, silleta, f+sale*.45, (z+y)/2-.09, ancho, sale*.9+.06, y-z-.18, c, .01)
        box(p, K, silleta, f+sale*.7, y-.07, ancho+.12, sale*1.6+.08, .2, c, .02)
    if clave and not p.sencilla:
        p.caja(K, (x, f+sale*.9, z+h+ancho*.62), (w*.16+.1, sale*2.2+.08, ancho*1.5), color='#eadbb4', bisel=.02)
        for s in S:
            voluta(p, x+s*w*.05, f+sale*2+.05, z+h+ancho*1.06, (s, 0), .09, '#eadbb4', K, .3)
