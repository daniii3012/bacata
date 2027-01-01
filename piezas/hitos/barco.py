"""Biblioteca Virgilio Barco: los gajos del caracol de ladrillo y concreto, el ojo redondo con su escalera, el tambor del vestíbulo, la pasarela y los muebles de leer.

Los gajos nacen sobre el rayo del medio, a cierto radio del centro: `f` sale hacia afuera y `x` va a lo ancho. Las alturas
se cuentan desde la entrada: la sala queda en -2,4, el mezanine en 0,9, la terraza en 4 y la cubierta en 5,8.
"""
from math import atan2, cos, hypot, pi, radians, sin, tan
from random import Random

from mathutils import Vector

from albanil import lienzo, tapia
from naves import en
from sitio import C, I, K, L, S, V, rail
from sitio import box as _box

# El ladrillo toma el color de la obra; la madera va en roble claro, que la veta de tablón oscurece.
B, M = 'juego26', 'pintada'
NAME, PREFIX, PITCH, PESO = 'barco', 'vba_', (30, 30), 9_000_000
GAJO = 270/17
H = radians(GAJO/2)
SALA, MEZ, TERR, CUB, TAMBOR = -2.4, .9, 4., 5.8, 8.5
RV, RR, RB, RS, RC, RM, RF, RX = 7.6, 8., 11.2, 11.6, 18.2, 25., 33., 33.4


def barro(c):
    """Del color que debe verse al tinte que lo logra sobre la textura de ladrillo, que es roja y oscura."""
    lin = [(int(c[i:i+2], 16)/255)**2.2 for i in (1, 3, 5)]
    q = [min(1, (.25+.75*v/b)/2.6) for v, b in zip(lin, (.381, .115, .06))]
    return '#'+''.join(f'{round(255*v**(1/2.2)):02x}' for v in q)


CLARO, MEDIO, HONDO = barro('#c4936a'), barro('#b88660'), barro('#9d7050')
TABLETA = tuple(barro(c) for c in ('#b58865', '#a87b5a', '#c09472', '#9c7152'))
GRIS, GRIS_V, GRIS_H = '#ece4d4', '#f6f0e2', '#bdb5a4'
ROBLE, ROBLE_V, NOGAL = '#b78654', '#cb9a66', '#85593a'
DUELA = ('#bd8f60', '#b18355', '#c99c6c', '#a77b4e')
NEGRO, BRONCE = '#2c2926', '#4a4038'
VERDES = ['#3d6330', '#54803a', '#2f4f2a', '#6f9448']
LOMOS = ('#8a2f25', '#d8b45a', '#2f5a57', '#efe4cb', '#33476b', '#5e6a4a', '#b5532f', '#3a2a22', '#c9c1ae', '#6d3a4e', '#3f7f8c')


# ------------------------------------------------------------------ trazo
def box(p, m, x, f, z, w, d, h, c='#ffffff', b=.008, **kw):
    # El ladrillo va siempre con las hiladas acostadas, mida lo que mida la caja.
    _box(p, m, x, f, z, w, d, h, c, b, **({'veta': 'z'} if m == B else {}), **kw)


def P(r, t, r0):
    return r*sin(t), r*cos(t)-r0


def prisma(p, m, planta, z0, z1, c, bisel=0, techo=None):
    """Prisma de planta libre. `techo` deja la tapa de arriba en otra altura por punto."""
    n = len(planta)
    alto = techo or [z1]*n
    pts = [(x, f, z0) for x, f in planta]+[(x, f, z) for (x, f), z in zip(planta, alto)]
    p.malla(m, pts, [tuple(range(n))[::-1], tuple(range(n, 2*n)), *[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]], color=c, bisel=bisel, suave=30)


def arco(r, a, b, r0, n):
    return [P(r, a+(b-a)*i/n, r0) for i in range(n+1)]


def sector(p, m, r0, ra, rb, z0, z1, c, a=-H, b=H, n=3, bisel=0):
    n = max(1, n if not p.sencilla else 1)
    for i in range(n):
        s, t = a+(b-a)*i/n, a+(b-a)*(i+1)/n
        prisma(p, m, [P(ra, s, r0), P(rb, s, r0), P(rb, t, r0), P(ra, t, r0)], z0, z1, c, bisel)


def piso(p, m, r0, ra, rb, z, tonos, paso=.8, a=-H, b=H, hueco=None):
    """Tabletas en anillos, cada una con su tono."""
    if p.sencilla:
        paso = 4
    n, grupos = max(1, round((rb-ra)/paso)), {}
    if not hueco:
        # Cama del mismo tono: entre anillo y anillo los cortes no casan y se colaba un hilo de luz.
        for i in range(3):
            s, t = a+(b-a)*i/3, a+(b-a)*(i+1)/3
            p.malla(m, [(*P(rb, s, r0), z-.02), (*P(rb, t, r0), z-.02), (*P(ra, t, r0), z-.02), (*P(ra, s, r0), z-.02)], [(0, 1, 2, 3)], color=tonos[0], suave=10)
            if p.partes[-1][0].polygons[0].normal.z < 0:
                p.partes[-1][0].flip_normals()
    for i in range(n):
        u, v = ra+(rb-ra)*i/n, ra+(rb-ra)*(i+1)/n
        k = max(1, round((b-a)*(u+v)/2/paso))
        for j in range(k):
            s, t = a+(b-a)*j/k, a+(b-a)*(j+1)/k
            if hueco and hueco((u+v)/2, (s+t)/2):
                continue
            pts, caras = grupos.setdefault((i*3+j*5+(i*j) % 3) % len(tonos), ([], []))
            q = len(pts)
            pts += [(*P(v, s, r0), z), (*P(v, t, r0), z), (*P(u, t, r0), z), (*P(u, s, r0), z)]
            caras.append((q, q+1, q+2, q+3))
    for k, (pts, caras) in grupos.items():
        p.malla(m, pts, caras, color=tonos[k], suave=10)
        # Cada tableta va suelta y Blender le escoge la cara por su cuenta: todas miran arriba.
        for q in p.partes[-1][0].polygons:
            if q.normal.z < 0:
                q.flip()


def viga(p, r0, ra, rb, t, z0, z1, w, c=GRIS):
    """Viga que sale del centro por el ángulo `t`."""
    x, f = P((ra+rb)/2, t, r0)
    box(p, C, x, f, (z0+z1)/2, w, rb-ra, z1-z0, c, .015, giro=t*180/pi)


def columna(p, r0, r, t, z0, z1, rad=.27, c=GRIS_V):
    x, f = P(r, t, r0)
    p.torno(C, (x, f, z0), [(rad, 0), (rad, z1-z0)], 20, color=c)
    if not p.sencilla:
        for z in (z0+2.4, z0+4.8):
            if z < z1-.5:
                p.torno(C, (x, f, z), [(rad+.004, 0), (rad+.004, .012)], 20, tapas=False, color=GRIS_H)


def formaleta(p, r0, ra, rb, z, a=-H, b=H):
    """Huella de las tablas en el cielo de concreto."""
    if p.sencilla:
        return
    n = round((rb-ra)/1.1)
    for i in range(1, n):
        r = ra+(rb-ra)*i/n
        x, f = P(r, 0, r0)
        box(p, C, x, f, z-.006, 2*r*sin((b-a)/2)*.97, .02, .012, GRIS_H, 0)


def cara_r(p, r, r0, t, s=1):
    """Marco parado en la cara de un muro curvo: `s` positivo mira hacia afuera."""
    x, f = P(r, t, r0)
    return en(p, x, f, giro=t*180/pi+(0 if s > 0 else 180))


def vidriera(p, x, z, w, h, f, c='#b4c4c8'):
    """Ventana fija. De cerca queda abierta a la vista, para que desde la sala se vean el agua y el jardín; de lejos lleva su lámina."""
    if not p.sencilla:
        return
    lienzo(p, V, x, z, w, h, False, f, c)
    me = p.partes[-1][0]
    afuera = p.marco.to_3x3() @ Vector((0, -1, 0))
    if me.polygons[0].normal.dot(afuera) < 0:
        me.flip_normals()


# ------------------------------------------------------------------ gajo de la sala
def _sala(p, luz, escalera=False):
    r0 = 18.
    piso(p, B, r0, RS, RM, SALA, TABLETA, .85)
    # Cielo de concreto; donde va el lucernario queda abierto.
    z0, z1 = CUB-.55, CUB-.02
    if luz:
        a, b, w = 14.9, 21.1, 1.35
        for u, v in ((RS, a), (b, RM)):
            sector(p, C, r0, u, v, z0, z1, GRIS)
        for s in S:
            q = [(s*w, a-r0), (s*w, b*cos(H)-r0+.9), P(b, s*H, r0), P(a, s*H, r0)]
            q[1] = (s*w, b-r0)
            prisma(p, C, q if s > 0 else q[::-1], z0, z1, GRIS)
    else:
        sector(p, C, r0, RS, RM, z0, z1, GRIS)
        formaleta(p, r0, RS, RM, z0)
    piso(p, B, r0, RS, RM, CUB, TABLETA, .8, hueco=(lambda r, t: 15.3 < r < 20.7 and abs(r*sin(t)) < 1.1) if luz else None)
    viga(p, r0, RS, RM-.02, -H, 4.66, z0+.02, .36)
    for t in (-H/3, H/3):
        if not luz:
            viga(p, r0, RS, RM, t, 4.98, z0+.02, .2)
    for r, w in ((RC, .3), (RM+.35, .36)):
        sector(p, C, r0, r-w/2, r+w/2, 4.72, z0+.02, GRIS)
    columna(p, r0, RC, -H, SALA, 4.7)
    columna(p, r0, RM+.35, -H, SALA, 4.7)
    # Ventana alta corrida entre la terraza y la cubierta.
    n = 1 if p.sencilla else 3
    for i in range(n):
        t, w = -H+2*H*(i+.5)/n, 2*RM*tan(H/n)
        with cara_r(p, RM, r0, t):
            vidriera(p, 0, TERR+.32, w, z0-TERR-.32, .0, '#9fb2b8')
            box(p, C, 0, .06, TERR+.16, w, .3, .34, GRIS_V, .01)
            if not p.sencilla:
                for x in (-w/2, 0):
                    box(p, I, x, .02, (TERR+.32+z0)/2, .05, .07, z0-TERR-.32, BRONCE, 0)
        if not escalera:
            _pretil(p, r0, RM-.25, RM, CUB, t, H/n)
        else:
            sector(p, C, r0, RM-.25, RM, CUB-.55, CUB, GRIS, t-H/n, t+H/n, 1)
    if escalera:
        w = 1.17/RM
        for a, b in ((-H, -w), (w, H)):
            sector(p, B, r0, RM-.25, RM, CUB, CUB+.88, CLARO, a, b, 1)
            sector(p, C, r0, RM-.29, RM+.04, CUB+.88, CUB+1., GRIS_V, a, b, 1, .012)
        for i in range(12):
            z = CUB-(i+1)*1.8/12 if i < 11 else TERR
            if i < 11:
                box(p, B, 0, RM+.3*(i+.5)-r0, (z+TERR-.02)/2, 2.1, .302, z-TERR+.02, CLARO, 0)
                box(p, B, 0, RM+.3*(i+.5)-r0, z-.03, 2.1, .32, .065, TABLETA[i % 4], .01)
        for s in S:
            pts = [(RM-r0, TERR-.02), (RM+3.7-r0, TERR-.02), (RM+3.7-r0, TERR+.95), (RM-r0, CUB+.98)]
            _lado(p, C, s*1.17, .24, pts, GRIS_V)


def _lado(p, m, x, w, pts, c, bisel=.012):
    """Paño parado de canto: contorno en (f, z), con grueso `w` alrededor de `x`."""
    n = len(pts)
    v = [(x-w/2, f, z) for f, z in pts]+[(x+w/2, f, z) for f, z in pts]
    p.malla(m, v, [tuple(range(n)), tuple(range(n, 2*n))[::-1], *[(i, n+i, n+(i+1) % n, (i+1) % n) for i in range(n)]], color=c, bisel=bisel, suave=30)


def _pretil(p, r0, ra, rb, z, t, h, alto=1.):
    sector(p, C, r0, ra-.02, rb+.02, z-.56, z+.02, GRIS, t-h, t+h, 1)
    sector(p, B, r0, ra, rb, z+.02, z+alto-.14, CLARO, t-h, t+h, 1)
    sector(p, C, r0, ra-.05, rb+.05, z+alto-.14, z+alto, GRIS_V, t-h, t+h, 1, .012)


def sala_luz(p):
    _sala(p, True)


def sala_jardin(p):
    _sala(p, False)


def sala_gradas(p):
    _sala(p, False, True)


def lucernario(p):
    """Diente de ladrillo: una cara de vidrio que mira afuera y una falda larga que baja hacia el centro. Nace en el radio 18."""
    w, g = 1.55, .24
    a, b, c = (-3.3, CUB+.45), (2.35, CUB+2.62), (3.3, CUB+.2)
    for s in S:
        _lado(p, B, s*(w-g/2), g, [(-3.3, CUB-.05), (3.3, CUB-.05), (3.3, CUB+.2), (2.5, CUB+2.56), (2.2, CUB+2.56), (-3.3, CUB+.4)], CLARO, 0)
        _lado(p, C, s*(w-g/2), g+.08, [(-3.36, CUB+.36), (-3.36, CUB+.5), (2.16, CUB+2.72), (2.56, CUB+2.72), (2.56, CUB+2.56), (2.2, CUB+2.56)], GRIS_V, .01)
    _lado(p, B, 0, 2*w-2*g, [(-3.3, CUB+.28), (-3.3, CUB+.42), (2.2, CUB+2.58), (2.5, CUB+2.58), (2.5, CUB+2.44), (2.24, CUB+2.44)], MEDIO, 0)
    box(p, C, 0, -3.2, CUB+.15, 2*w-2*g, .24, .42, GRIS, .01)
    box(p, C, 0, 3.2, CUB+.08, 2*w-2*g, .24, .3, GRIS, .01)
    n = 1 if p.sencilla else 3
    u = (2*w-2*g)/n
    for i in range(n):
        x = -w+g+u*(i+.5)
        q = [(x-u/2, 3.18, CUB+.22), (x+u/2, 3.18, CUB+.22), (x+u/2, 2.42, CUB+2.46), (x-u/2, 2.42, CUB+2.46)]
        p.malla(V, q, [(0, 1, 2, 3)], color='#a9bcc2', corrido=False)
        me = p.partes[-1][0]
        if me.polygons[0].normal.y > 0:
            me.flip_normals()
        if i:
            strip_f(p, I, x-u/2, 3.2, CUB+.22, 2.44, CUB+2.48, .05, .06, BRONCE)
    if not p.sencilla:
        for i in range(8):
            t = (i+.5)/8
            box(p, B, 0, -3.3+5.5*t, CUB+.42+2.16*t+.02, 2*w-2*g, .012, .012, HONDO, 0)


def strip_f(p, m, x, f0, z0, f1, z1, w, d, c, b=.004):
    """Listón inclinado que corre en `f`."""
    l = hypot(f1-f0, z1-z0)
    _lado(p, m, x, w, [(f0-d/2*(z1-z0)/l, z0+d/2*(f1-f0)/l), (f0+d/2*(z1-z0)/l, z0-d/2*(f1-f0)/l), (f1+d/2*(z1-z0)/l, z1-d/2*(f1-f0)/l), (f1-d/2*(z1-z0)/l, z1+d/2*(f1-f0)/l)], c, b)


# ------------------------------------------------------------------ mezanine y fachada
def _borde(p, puerta=False, corta=0, gradas=False):
    """Del mezanine al agua. `corta` quita el antepecho donde llega la escalera de la punta."""
    r0 = 29.
    piso(p, B, r0, RM, RF, SALA, TABLETA, .95)
    sector(p, C, r0, RM+.02, RF+.1, MEZ-.36, MEZ-.02, GRIS)
    piso(p, M, r0, RM, RF, MEZ, DUELA, .7)
    sector(p, C, r0, RM, RF+.1, TERR-.5, TERR-.04, GRIS)
    piso(p, B, r0, RM+(3.3 if gradas else 0), 32.4, TERR, TABLETA, .8)
    if gradas:
        piso(p, B, r0, RM, RM+3.3, TERR, TABLETA, .8, hueco=lambda r, t: abs(r*sin(t)) < .8)
    for z in (MEZ-.36, TERR-.5):
        viga(p, r0, RM+.1, RF+.1, -H, z-.34, z+.02, .34)
        formaleta(p, r0, RM, RF, z)
    a, b = -H, H
    if corta:
        k = 2.2/RM
        a, b = (-H+k, H) if corta < 0 else (-H, H-k)
    sector(p, C, r0, RM, RM+.2, MEZ-.52, MEZ+.9, GRIS_V, a, b, 3)
    sector(p, M, r0, RM-.05, RM+.25, MEZ+.9, MEZ+1.02, NOGAL, a, b, 3, .012)
    if corta:
        a, b = (-H, -H+k) if corta < 0 else (H-k, H)
        sector(p, C, r0, RM, RM+.2, MEZ-.36, MEZ-.01, GRIS_V, a, b, 1)
    # Fachada en tres paños: ventanas cuadradas metidas en el ladrillo y una faja de vidrio arriba.
    for i in (-1, 0, 1):
        t, w = i*2*H/3, RX*tan(H/3)
        with cara_r(p, RX, r0, t):
            sale = puerta and not i
            v = (0, SALA, 2.2, 2.5) if sale else (0, SALA+.55, 1.75, 1.95)
            f = (0, MEZ+.95, 2*w-.5, 1.4)
            tapia(p, B, -w, w, SALA-.5, TERR-.42, RX-RF, [v, f], CLARO)
            for x, z, a_, h in (v, f):
                if sale and h > 2:
                    for s in S:
                        box(p, I, s*(a_/2-.03), -.2, z+h/2, .06, .12, h, BRONCE, 0)
                        box(p, V, s*1.06, .42, z+h/2-.05, .05, 1.0, h-.12, '#a9bcc2', 0)
                    box(p, C, 0, .3, z+h+.12, a_+.9, .9, .2, GRIS_V, .015)
                    continue
                vidriera(p, x, z, a_, h, -.3)
                if p.sencilla:
                    continue
                box(p, C, x, .02, z-.05, a_+.12, .16, .1, GRIS_V, .01)
                n = 2 if h > 1.9 else 3
                for j in range(1, n):
                    box(p, I, x-a_/2+a_*j/n, -.28, z+h/2, .05, .07, h, BRONCE, 0)
                # Dintel de ladrillos parados.
                m = round(a_/.16)
                for j in range(m):
                    box(p, L, x-a_/2+a_*(j+.5)/m, .004, z+h+.12, a_/m-.014, .02, .22, ('#c98d68', '#bb7d58', '#d59a75')[(j*5) % 3], 0)
            box(p, C, 0, .03, MEZ-.05, 2*w+.02, .12, .34, GRIS, .01)
    # Jardinera de la terraza, con su borde de concreto y las flores que cuelgan.
    sector(p, C, r0, RF, RX+.14, TERR-.5, TERR+.95, GRIS_V, n=3, bisel=.02)
    sector(p, C, r0, 32.3, 32.45, TERR-.04, TERR+.8, GRIS_V, n=3, bisel=.012)
    sector(p, 'tierra', r0, 32.45, RF, TERR-.04, TERR+.72, '#6a5040', n=3)
    if not p.sencilla:
        for i in range(5):
            x, f = P(RX+.2, -H+2*H*(i+.5)/5, r0)
            p.mata((x, f, TERR+.52), (.62, .1, .5), 70, .12, VERDES, '#f4eee2', 12, caida=.8, semilla=20+i)


def borde(p):
    _borde(p)


def borde_puerta(p):
    _borde(p, True)


def borde_gradas(p):
    _borde(p, gradas=True)


def borde_ini(p):
    _borde(p, corta=-1)


def borde_fin(p):
    _borde(p, corta=1)


# ------------------------------------------------------------------ muros de las puntas
def _remate(p, s):
    """Muro recto que cierra el caracol, con el ojo de vidrio y la escalera detrás. Nace en el radio 22; `s` dice hacia qué lado queda el patio."""
    r0, zo, ro, rj = 22., .95, 3., 21.3
    # `u` crece hacia adentro del edificio; el muro arranca un poco afuera para tapar la última viga y su columna.
    g, o = .68, .28
    X = lambda u: -s*u
    n = 20 if p.sencilla else 48
    lado = 3.4
    cu, cz = rj-r0, zo
    def cuadro(t):
        c_, s_ = cos(t), sin(t)
        k = lado/max(abs(c_), abs(s_))
        return cu+k*c_, cz+k*s_
    for u, m in ((-o, B), (g-o, B)):
        pts, caras = [], []
        for i in range(n):
            t = 2*pi*(i+.5)/n
            a = (cu+ro*cos(t), cz+ro*sin(t))
            pts += [(X(u), *a), (X(u), *cuadro(t))]
        for i in range(n):
            j = (i+1) % n
            caras.append((2*i, 2*i+1, 2*j+1, 2*j))
            # La esquina del cuadro que queda entre dos rayos.
            e0, e1 = pts[2*i+1], pts[2*j+1]
            if abs(abs(e0[1]-cu)-lado) > 1e-6 or abs(abs(e1[2]-cz)-lado) > 1e-6:
                if abs(e0[1]-e1[1]) > 1e-6 and abs(e0[2]-e1[2]) > 1e-6:
                    q = len(pts)
                    pts.append((X(u), cu+lado*(1 if e0[1]+e1[1] > 2*cu else -1), cz+lado*(1 if e0[2]+e1[2] > 2*cz else -1)))
                    caras.append((2*i+1, q, 2*j+1))
        p.malla(m, pts, caras, color=CLARO, suave=10)
        me = p.partes[-1][0]
        quiere = s if u < 0 else -s
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(me)
        for f in bm.faces:
            f.normal_update()
            if f.normal.x*quiere < 0:
                f.normal_flip()
        bm.to_mesh(me)
        bm.free()
    # Lo que queda del paño alrededor del cuadro del ojo.
    def pano(ra, rb, z0, z1, m=B, c=CLARO):
        if rb-ra > .01 and z1-z0 > .01:
            box(p, m, X(g/2-o), (ra+rb)/2-r0, (z0+z1)/2, g, rb-ra, z1-z0, c, 0)
    zb, zt = cz-lado, cz+lado
    a, b = rj-lado, rj+lado
    pano(RB, a, -3, CUB+.86)
    pano(b, RM, -3, CUB+.86)
    pano(a, b, -3, zb)
    pano(a, b, zt, CUB+.86)
    pano(RM, 29.4, -3, TERR+.86)
    pano(31.4, RX, -3, TERR+.86)
    pano(29.4, 31.4, .1, TERR+.86)
    pano(29.4, 31.4, -3, SALA-.01, C, GRIS)
    # Corona de ladrillos parados y vidrio del ojo.
    with en(p, s*o, cu, giro=90*s):
        m = 16 if p.sencilla else 84
        for i in range(m):
            t = 2*pi*i/m
            box(p, L if not p.sencilla else B, (ro+.14)*cos(t), .015, cz+(ro+.14)*sin(t), 2*pi*(ro+.14)/m-(.016 if not p.sencilla else 0), .05, .3, ('#cf926c', '#bf805b', '#dba27e', '#b6764f')[(i*7) % 4] if not p.sencilla else MEDIO, 0, ladeo=90-t*180/pi)
        p.torno(B, (0, -g-.005, cz), [(ro, 0), (ro, g+.01)], 20 if p.sencilla else 64, cabeceo=90, tapas=False, color=HONDO)
        # Carpintería fina: una cruz corrida hacia un lado.
        h = lambda d: 2*(ro*ro-d*d)**.5
        for d in (-1.1, 1.1):
            box(p, I, d, -g/2, cz, .05, .06, h(d), BRONCE, 0)
        box(p, V, 0, -g/2, cz-ro*.5, h(ro*.5)-.05, .012, .02, '#b4c4c8', 0)
    box(p, C, X(g/2-o), (RB+RM)/2-r0, CUB+.93, g+.12, RM-RB, .14, GRIS_V, .012)
    box(p, C, X(g/2-o), (RM+RX)/2-r0, TERR+.93, g+.12, RX-RM, .14, GRIS_V, .012)
    # Machón de concreto en el quiebre, como una bisagra.
    box(p, C, X(g/2-o-.06), RM-r0+.25, (CUB+1.05-3)/2, g+.3, 1., CUB+4.05, GRIS_V, .03)
    if not p.sencilla:
        for i in range(1, 8):
            box(p, C, X(-o-.212), RM-r0-.25+i*.125, (CUB-2)/2, .006, .012, CUB+3.9, GRIS_H, 0)
    box(p, C, X(-o-.2), 30.4-r0, .3, .6, 2.7, .2, GRIS_V, .015)
    # La escalera de la sala al mezanine.
    hu, al, n = .3, (MEZ-SALA)/22, 22
    for i in range(n):
        z, f = SALA+al*(i+1), 18.4+hu*(i+.5)-r0
        box(p, B, X(1.35), f, z-.035, 1.7, hu+.03, .07, TABLETA[i % 4], .008)
        box(p, C, X(1.35), f, z-.13, 1.68, hu+.01, .14, GRIS, 0)
    for u in (.46, 2.3):
        f0, f1 = 18.4-r0-.15, RM-r0+.05
        k = al/hu
        _lado(p, C, X(u), .18 if u > 1 else .1, [(f0, SALA-.02), (f0+.9, SALA-.02), (f1, MEZ-.45), (f1, MEZ+1.0), (f0, SALA+.9)], GRIS_V, .012)


def remate_sur(p):
    _remate(p, 1)


def remate_norte(p):
    _remate(p, -1)


# ------------------------------------------------------------------ tambor
def tambor(p):
    """Techo redondo del vestíbulo y de la rampa, con la linterna al centro y el frente de la entrada. Nace en el centro."""
    n = 24 if p.sencilla else 72
    z = TAMBOR-.45
    p.torno(C, (0, 0, 0), [(2.1, z), (11.85, z), (11.9, z+.06), (11.9, TAMBOR+.12), (11.6, TAMBOR+.16), (2.1, TAMBOR+.3), (2.1, z)], n, tapas=False, color=GRIS)
    p.torno(B, (0, 0, 0), [(2.45, TAMBOR+.1), (2.45, TAMBOR+1.15), (2.5, TAMBOR+1.2), (2.1, TAMBOR+1.2), (2.1, z)], n//2 if p.sencilla else 48, tapas=False, color=CLARO)
    p.torno(V, (0, 0, TAMBOR+1.16), [(2.2, 0), (.01, .75)], 12, tapas=False, color='#c4d2d6')
    for i in range(12):
        t = pi*i/6
        if not p.sencilla:
            rail(p, I, (2.2*cos(t), 2.2*sin(t), TAMBOR+1.18), (0, 0, TAMBOR+1.94), .05, BRONCE, 4)
    # Vigas que salen de la linterna, columnas sobre el antepecho de la rampa y las de afuera.
    for i in range(24):
        t = radians(-135+GAJO*i*.9999) if i < 18 else radians(135+(i-17)*90/7)
        viga(p, 0, 2.3, 11.5, t, z-.42, z+.02, .22)
        if i % 2 == 0 and i < 18:
            columna(p, 0, 7.8, t, 0, z-.4, .2)
        if i < 18:
            columna(p, 0, 11.4, t, 0, z-.4, .2)
    p.torno(C, (0, 0, 0), [(7.62, z-.42), (7.98, z-.42), (7.98, z), (7.62, z), (7.62, z-.42)], n, tapas=False, color=GRIS)
    # Faja de ladrillo y vidrio sobre la cubierta, con la salida de la rampa.
    sale = (118.5, 132.5)
    m = 17 if p.sencilla else 34
    for i in range(m):
        a, b = -135+270*i/m, -135+270*(i+1)/m
        c = (a+b)/2
        for u, v in ([(a, b)] if b <= sale[0] or a >= sale[1] else [q for q in ((a, sale[0]), (sale[1], b)) if q[1]-q[0] > .1]):
            sector(p, C, 0, RB+.14, RS+.02, CUB-.9, CUB-.3, GRIS, radians(u), radians(v), 1)
            sector(p, B, 0, RB+.14, RS, CUB-.3, CUB+.55, CLARO, radians(u), radians(v), 1)
            sector(p, C, 0, RB+.08, RS+.05, CUB+.55, CUB+.66, GRIS_V, radians(u), radians(v), 1)
            t, w = radians((u+v)/2), 2*11.45*tan(radians(v-u)/2)
            with cara_r(p, 11.45, 0, t):
                vidriera(p, 0, CUB+.66, w, z-CUB-.66, 0)
                if not p.sencilla:
                    box(p, I, -w/2, .0, (CUB+.66+z)/2, .05, .08, z-CUB-.66, BRONCE, 0)
    for g in sale:
        x, f = P(11.4, radians(g), 0)
        box(p, C, x, f, CUB+1.2, .2, .5, 2.6, GRIS_V, .015, giro=g)
    # Frente de la entrada: cinco paños de ladrillo con ventanales parados y el portal al medio.
    for i in range(5):
        g = 135+18*(i+.5)
        t, w = radians(g), RS*tan(radians(9))
        with cara_r(p, RS, 0, t):
            if i == 2:
                tapia(p, B, -w, w, SALA-.5, z, .4, [(0, 0, 3.2, 2.95), (0, 3.7, 2.6, 2.9)], CLARO)
                box(p, C, 0, .25, 3.15, 3.66, .95, .34, GRIS_V, .02)
                vidriera(p, 0, 3.7, 2.6, 2.9, -.24)
                for s in S:
                    box(p, I, s*.43, -.22, 5.15, .06, .08, 2.9, BRONCE, 0)
                    box(p, V, s*1.52, -.95, 1.45, .05, 1.2, 2.7, '#b4c4c8', 0)
                    box(p, C, s*1.72, .02, 1.5, .22, .5, 3., GRIS_V, .015)
            else:
                v = (0, .6, 1.5, 5.6)
                tapia(p, B, -w, w, SALA-.5, z, .4, [v], CLARO)
                vidriera(p, *v, -.26)
                box(p, C, 0, .03, .52, 1.7, .2, .14, GRIS_V, .012)
                if not p.sencilla:
                    for q in (2.4, 4.2):
                        box(p, I, 0, -.24, q, 1.5, .07, .06, BRONCE, 0)
                    box(p, I, 0, -.24, 3.4, .05, .07, 5.6, BRONCE, 0)


# ------------------------------------------------------------------ pasarela
def pasarela(p):
    """Módulo de 4,1 m de la pasarela de entrada: piso de tableta entre antepechos y pérgola de concreto con vidrio. Corre en `f`."""
    l = 24.4/6
    n, m = (1, 2) if p.sencilla else (5, 5)
    for i in range(n):
        for j in range(m):
            w, d = 4.2/n, l/m
            box(p, B, -2.1+w*(i+.5), -l/2+d*(j+.5), -.05, w-.008, d-.008, .1, TABLETA[(i*3+j*5) % 4], 0)
    for s in S:
        box(p, C, s*2.275, 0, .15, .35, l, 1.7, GRIS_V, .02)
        box(p, B, s*2.3, 0, -1.75, .3, l, 2.1, MEDIO, 0)
        box(p, C, s*2.275, l/2-.25, 2.2, .3, .44, 2.5, GRIS, .02)
        box(p, C, s*2.2, 0, 3.55, .42, l, .5, GRIS_V, .02)
        if not p.sencilla:
            for i in range(1, 9):
                box(p, C, s*2.452, 0, -.7+i*.19, .004, l, .008, GRIS_H, 0)
            box(p, C, s*2.05, 0, .03, .1, l, .06, GRIS_H, 0)
    k = 2 if p.sencilla else 5
    for i in range(k):
        f = -l/2+l*(i+.5)/k
        box(p, C, 0, f, 3.5, 4., .16, .34, GRIS, .012)
    q = [(-1.98, -l/2, 3.7), (1.98, -l/2, 3.7), (1.98, l/2, 3.7), (-1.98, l/2, 3.7)]
    p.malla(V, q, [(0, 1, 2, 3)], color='#c9d6d8', corrido=False)
    if p.partes[-1][0].polygons[0].normal.z < 0:
        p.partes[-1][0].flip_normals()


# ------------------------------------------------------------------ muebles
def silla(p, x, f, giro):
    """Silla baja de roble con asiento de cuero, vista de frente hacia `f`."""
    with en(p, x, f, giro=giro):
        if p.sencilla:
            box(p, M, 0, 0, .43, .46, .44, .07, ROBLE, 0)
            box(p, M, 0, -.2, .66, .46, .04, .42, ROBLE, 0)
            for s in S:
                box(p, M, s*.21, 0, .2, .035, .4, .4, NOGAL, 0)
            return
        for s in S:
            box(p, M, s*.21, -.2, .42, .035, .045, .84, ROBLE, .006, cabeceo=5)
            box(p, M, s*.21, .18, .22, .035, .045, .44, ROBLE, .006)
            box(p, M, s*.21, 0, .2, .025, .36, .035, ROBLE, 0)
        box(p, 'tela', 0, 0, .45, .45, .43, .055, '#6d4630', .018)
        box(p, 'tela', 0, -.215, .72, .43, .04, .24, '#6d4630', .014, cabeceo=5)


def libro_abierto(p, x, f, z, giro, c=0):
    with en(p, x, f, z, giro=giro):
        for s in S:
            box(p, L, s*.085, 0, .014, .165, .23, .022, '#f4ecd8', 0, ladeo=-s*6)
        box(p, L, 0, 0, .002, .36, .25, .006, LOMOS[c % len(LOMOS)], 0)


def lampara(p, x, f, z):
    p.torno(I, (x, f, z), [(.09, 0), (.09, .015), (.012, .03), (.012, .38)], 10, color='#8c7440')
    p.torno(L, (x, f, z+.32), [(.15, 0), (.1, .13), (.03, .15)], 6 if p.sencilla else 14, color='#3f6a4e', tapas=False)
    p.torno('luz', (x, f, z+.335), [(.05, 0), (.05, .05), (.01, .07)], 6, color='#ffe2a6')


def mesa(p):
    """Mesa larga de lectura con seis sillas, lámparas y libros abiertos."""
    w, d = 3.2, 1.05
    box(p, M, 0, 0, .735, w, d, .05, ROBLE_V, .01)
    box(p, M, 0, 0, .68, w-.16, d-.16, .07, NOGAL, 0)
    for s in S:
        box(p, M, s*(w/2-.28), 0, .34, .07, d-.2, .66, ROBLE, .008)
    if not p.sencilla:
        box(p, M, 0, 0, .3, w-.6, .06, .12, ROBLE, .006)
        r = Random('mesa')
        for i in range(7):
            x, f = r.uniform(-1.4, 1.4), r.choice(S)*.28
            if i < 4:
                libro_abierto(p, -1.15+.72*i, f, .765, r.uniform(-14, 14)+(180 if f > 0 else 0), i*3)
            else:
                for j in range(r.randint(1, 3)):
                    box(p, L, x, -f, .775+.032*j, .24, .17, .03, r.choice(LOMOS), .002, giro=r.uniform(-20, 20))
    for x in (-.8, .8):
        lampara(p, x, 0, .76)
    for i in range(3):
        for s in S:
            silla(p, -1.06+1.06*i, s*.72, 180 if s > 0 else 0)


def _libros(p, l, z, x, s, r):
    """Una tabla de libros de `l` metros que corre en `f`, del lado `s`."""
    f = -l/2+.04
    while f < l/2-.08:
        if p.sencilla:
            a, h = .42, .25
        else:
            a, h = r.uniform(.028, .075), r.uniform(.19, .29)
            if r.random() < .05:
                f += r.uniform(.08, .2)
                continue
        a = min(a, l/2-.04-f)
        box(p, L, x+s*.13, f+a/2, z+h/2, .2, a-.003, h, r.choice(LOMOS), 0)
        f += a


def _mueble_libros(p, l, alto, tablas):
    r = Random(f'libros{l}{alto}')
    for s in S:
        box(p, M, 0, s*(l/2-.02), alto/2, .62, .045, alto, ROBLE, .008)
    box(p, M, 0, 0, alto-.02, .66, l+.02, .045, ROBLE_V, .008)
    box(p, M, 0, 0, alto/2, .02, l-.06, alto-.05, NOGAL, 0)
    n = 1 if p.sencilla else max(2, round(l/1.02))
    for i in range(tablas):
        z = .09+(alto-.14)*i/tablas
        box(p, M, 0, 0, z-.012, .6, l-.08, .024, ROBLE, 0)
        for s in S:
            _libros(p, l, z, 0, s, r)
    for i in range(1, n):
        box(p, M, 0, -l/2+l*i/n, alto/2, .58, .022, alto-.06, ROBLE, 0)


def estante(p):
    """Estantería de doble cara; corre en `f`."""
    _mueble_libros(p, 4.1, 2.12, 5)
    if not p.sencilla:
        for s in S:
            box(p, L, 0, s*2.06, 1.6, .3, .012, .16, '#f2ead8', .003)
            box(p, L, 0, s*2.068, 1.6, .2, .004, .03, '#8a2f25', 0)


def bajo(p):
    """Estante bajo, con novedades encima; corre en `x`."""
    with en(p, giro=90):
        _mueble_libros(p, 2.6, 1.0, 3)
    if not p.sencilla:
        for i in range(5):
            box(p, L, -1+.5*i, 0, 1.13, .19, .03, .26, LOMOS[(i*4+1) % len(LOMOS)], .003, cabeceo=-14)


def poltronas(p):
    """Dos poltronas de cuero, mesita y lámpara de pie."""
    for s in S:
        with en(p, s*.95, 0, giro=-s*14):
            box(p, 'tela', 0, .05, .3, .72, .72, .26, '#8a5636', .06)
            box(p, 'tela', 0, -.36, .55, .72, .2, .56, '#7d4c2f', .06, cabeceo=8)
            for d in S:
                box(p, M, d*.41, 0, .36, .07, .8, .46, NOGAL, .015)
    p.torno(M, (0, .1, 0), [(.16, 0), (.16, .03), (.03, .05), (.03, .42), (.3, .43), (.3, .47)], 18, color=ROBLE_V)
    if not p.sencilla:
        box(p, L, .05, .12, .49, .24, .17, .035, '#33476b', .003, giro=18)
    p.torno(I, (0, -.55, 0), [(.14, 0), (.14, .02), (.014, .04), (.014, 1.5)], 10, color=BRONCE)
    p.torno(L, (0, -.55, 1.42), [(.2, 0), (.14, .28)], 14, color='#efe2c2', tapas=False)
    p.torno('luz', (0, -.55, 1.48), [(.06, 0), (.06, .1)], 6, color='#ffe2a6')


def barra(p):
    """Mesón corrido contra el antepecho del mezanine, con cuatro puestos que miran a la sala."""
    box(p, M, 0, -.35, .74, 5., .52, .05, ROBLE_V, .01)
    for x in (-2.4, -.8, .8, 2.4):
        box(p, M, x, -.33, .36, .05, .44, .72, ROBLE, .006)
    for i in range(4):
        x = -1.85+1.23*i
        silla(p, x, .3, 180)
        if i % 2:
            lampara(p, x+.4, -.5, .765)
        elif not p.sencilla:
            libro_abierto(p, x, -.3, .768, 180, i+2)


def mostrador(p):
    """Préstamo de libros: mueble de roble con tapa de piedra, pantalla y libros devueltos."""
    box(p, M, 0, 0, .52, 3.3, .7, 1.0, ROBLE, .012)
    if not p.sencilla:
        for i in range(21):
            box(p, M, -1.6+.16*i, .36, .55, .03, .03, .86, ROBLE_V, 0)
    box(p, K, 0, .03, 1.05, 3.4, .84, .06, '#d8d0c0', .012)
    box(p, K, 0, .0, .05, 3.3, .66, .1, NEGRO, 0)
    box(p, I, -.9, -.1, 1.36, .5, .04, .32, NEGRO, .008, cabeceo=8)
    box(p, 'luz', -.9, -.125, 1.36, .45, .004, .27, '#9fc4d8', 0, cabeceo=8)
    box(p, I, -.9, -.1, 1.14, .05, .05, .16, NEGRO, 0)
    r = Random('devueltos')
    for i in range(0 if p.sencilla else 9):
        box(p, L, .5+.32*(i//4), 0, 1.1+.034*(i % 4), .25, .18, .032, r.choice(LOMOS), .002, giro=r.uniform(-15, 15))


def catalogo(p):
    """Dos pantallas de consulta, de pie."""
    box(p, M, 0, 0, 1.0, 1.85, .62, .05, ROBLE_V, .01)
    for s in S:
        box(p, M, s*.85, 0, .5, .06, .55, 1., ROBLE, .006)
        with en(p, s*.45, .02):
            box(p, I, 0, -.08, 1.3, .48, .04, .32, NEGRO, .008, cabeceo=-8)
            box(p, 'luz', 0, -.055, 1.3, .43, .004, .27, '#a7c8d4', 0, cabeceo=-8)
            box(p, I, 0, .16, 1.035, .4, .14, .02, '#d8d2c6', .004)


def rueda(p):
    """Banca redonda del vestíbulo, con un jardín de sombra bajo la linterna."""
    n = 14 if p.sencilla else 40
    p.torno(B, (0, 0, 0), [(1.55, 0), (1.55, .38), (1.1, .38)], n, tapas=False, color=CLARO)
    p.torno(M, (0, 0, .38), [(1.72, 0), (1.74, .02), (1.74, .07), (1.72, .09), (1.1, .09), (1.1, 0)], n, tapas=False, color=ROBLE_V)
    p.torno(C, (0, 0, .36), [(1.12, 0), (1.12, .36), (.98, .36), (.98, .24), (0, .24)], n, tapas=False, color=GRIS_V)


def matera(p):
    """Jardinera de la cubierta: ladrillo con borde de concreto, setos y flores. Mide dos metros y medio por uno ochenta."""
    w, d = 2.5, 1.8
    for s in S:
        box(p, B, 0, s*(d/2-.1), .28, w, .2, .62, CLARO, 0)
        box(p, B, s*(w/2-.1), 0, .28, .2, d-.4, .62, CLARO, 0)
        box(p, C, 0, s*(d/2-.11), .63, w+.06, .28, .09, GRIS_V, .012)
        box(p, C, s*(w/2-.11), 0, .63, .28, d-.5, .09, GRIS_V, .012)
    box(p, 'tierra', 0, 0, .5, w-.4, d-.4, .06, '#6a5040', 0)


def claro(fn):
    """Vidrios sin sorteo propio: el edificio decide que ninguno lleve cortinas."""
    def hecho(p):
        fn(p)
        p.partes = [(q[0], q[1], 0., *q[3:]) if q[1] == V else q for q in p.partes]
        for me, m, *_ in p.partes:
            if m != V:
                continue
            # Visto desde adentro, el vidrio lleva un velo a los lados: con la franja del medio queda limpio.
            uv = me.uv_layers[0].data
            a = [u.uv[0] for u in uv]
            lo, an = min(a), max(max(a)-min(a), 1e-6)
            for u in uv:
                u.uv = (.3+.4*(u.uv[0]-lo)/an, u.uv[1])
    return hecho


PARTS = dict(sala_luz=sala_luz, sala_jardin=sala_jardin, sala_gradas=sala_gradas, lucernario=lucernario, borde=borde, borde_puerta=borde_puerta, borde_gradas=borde_gradas, borde_ini=borde_ini, borde_fin=borde_fin, remate_sur=remate_sur, remate_norte=remate_norte, tambor=tambor, pasarela=pasarela, mesa=mesa, estante=estante, bajo=bajo, poltronas=poltronas, barra=barra, mostrador=mostrador, catalogo=catalogo, rueda=rueda, matera=matera)
PARTS = {n: claro(f) for n, f in PARTS.items()}
SIN_PISO = {n for n in PARTS if n not in ('mesa', 'estante', 'bajo', 'poltronas', 'mostrador', 'catalogo')}
LIMITES = {n: (26000, 5200) for n in PARTS}
ALCANCE = {n: .9 for n in PARTS if n.startswith(('sala', 'borde', 'remate', 'tambor'))}
