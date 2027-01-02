"""Palacio de Justicia: portada abierta al patio, dos alas de piedra, bloque alto con galería, puente, podio y gradas.

El origen es el centro de la portada a nivel de la terraza; `x` a la derecha de quien mira desde la Plaza y `f` hacia ella.
"""
from math import atan2, cos, pi, sin, sqrt, tan

import bpy
from albanil import lienzo, tapia
from cantera import silleria
from muros import ACERO, ARENAS, HUMO, JUNTA, MEZCLA, alfajia, aplacado, azotea, coronamiento, lado, vidriera
from sitio import B, C, H, I, K, L, S, V, box, disc, rail

NAME, PREFIX, PITCH = 'justicia', 'jus_', (90, 70)
CLARA = ('#efe5cb', '#e8dcbc', '#f3ecd8', '#e2d4b0')
OSCURO, BANDA, TUBO = '#5d564b', '#7a7062', '#3a3d3f'
# Medidas que también usa el montaje (src/mundo/palacio.ts).
PORTADA = dict(x=15., f=-20., boca=9.3, atras=-14.6, adelante=-5.4)
ALA = dict(x=18.5, f=-60., boca=9.8, hondo=2.4)
MAYOR = dict(x=38., f=-22.)
ZL, ZC = 12.4, 17.


def letras(p, texto, x, f, z, alto, c, hondo=.03, centro=True, lejos=False):
    """Letrero en relieve. `lejos` lo deja también en la versión sencilla, para los que se leen desde la calle."""
    if p.sencilla and not lejos:
        return
    cu = bpy.data.curves.new('l', 'FONT')
    cu.body, cu.size, cu.align_x, cu.resolution_u, cu.extrude, cu.space_character = texto, alto*1.38, 'CENTER' if centro else 'LEFT', 1 if p.sencilla else 2, 0 if p.sencilla else hondo, 1.16
    o = bpy.data.objects.new('l', cu)
    me = o.to_mesh()
    pts = [(x+v.co.x, f+hondo+v.co.z, z+v.co.y) for v in me.vertices]
    p.malla('esmalte', pts, [tuple(q.vertices) for q in me.polygons if len(set(q.vertices)) == len(q.vertices)], color=c, suave=20)
    o.to_mesh_clear()
    bpy.data.objects.remove(o)


def banda(p, x0, x1, f, z0, z1, d=.3, c=BANDA, paso=.3):
    """Antepecho de concreto con estrías verticales, como el de los balcones y el puente."""
    box(p, C, (x0+x1)/2, f-d/2, (z0+z1)/2, x1-x0, d, z1-z0, c, 0 if p.sencilla else .012)
    if p.sencilla:
        return
    n = max(1, round((x1-x0)/paso))
    for i in range(n):
        box(p, C, x0+(x1-x0)*(i+.5)/n, f+.022, (z0+z1)/2, (x1-x0)/n*.58, .05, z1-z0-.22, '#8b8071', 0)


def baranda(p, x0, x1, f, z, alto=.42, paso=1.6):
    rail(p, I, (x0, f, z+alto), (x1, f, z+alto), .06, TUBO, 4 if p.sencilla else 8)
    n = max(1, round((x1-x0)/paso))
    for i in range(n+1):
        box(p, I, x0+(x1-x0)*i/n, f, z+alto/2, .035, .035, alto, TUBO, 0)


def portada(p):
    """Portal cuadrado sobre cuatro machones, abierto por sus cuatro lados al patio."""
    X, F, b = PORTADA['x'], PORTADA['f'], PORTADA['boca']
    for sx in S:
        for k, (f0, f1) in enumerate(((PORTADA['adelante'], 0), (F, PORTADA['atras']))):
            x0, x1 = sorted((sx*b, sx*X))
            for i, q in enumerate(('frente', 'der', 'izq', 'atras')):
                a, c = lado(p, q, x0, x1, f0, f1)
                aplacado(p, a, c, 0, ZL, (), .3, 11*k+i+(40 if sx > 0 else 0))
                if not p.sencilla:
                    box(p, K, (a+c)/2, .025, .14, c-a+.05, .05, .28, '#a8987a', .01)
            p.mover()
    # Cuerpo de arriba, corrido, con el tablero de la frase al frente.
    tablero = (0, 12.8, 2*b, 2.5)
    for i, q in enumerate(('frente', 'der', 'izq', 'atras')):
        a, c = lado(p, q, -X, X, F, 0)
        frase = [tablero] if q == 'frente' else []
        aplacado(p, a, c, ZL, ZC, frase, 1.3, 70+i, largo=.95, alto=.92)
        if frase:
            silleria(p, -b, b, 12.8, 15.3, -.13, (), 2.3, 1.25, 5, CLARA, (3, 3, 2, 2), plana=True)
            box(p, K, 0, -.2, 14.05, 2*b, .1, 2.5, '#cdbf9b', 0)
    p.mover()
    coronamiento(p, -X, X, F, 0, ZC, .62, 1.45, semilla=3)
    # Cielo de concreto con su lucernario redondo.
    r, fc, n = 5.7, F/2, 8 if p.sencilla else 24
    ang = sorted({2*pi*i/n for i in range(n)} | {atan2(s*8.8, t*13.8) % (2*pi) for s in S for t in S})
    m = len(ang)
    # Dos placas con el mismo hueco: el cielo raso y la azotea.
    for z, u, w, c, arriba in ((13.7, 13.8, 8.8, '#a2967f', False), (ZC+.46, X-.3, -F/2-.3, '#8d877b', True)):
        pts = []
        for a in ang:
            k = min(u/max(1e-6, abs(cos(a))), w/max(1e-6, abs(sin(a))))
            pts += [((r+.2)*cos(a), fc+(r+.2)*sin(a), z), (k*cos(a), fc+k*sin(a), z)]
        p.malla(C, pts, [(2*i, 2*i+1, 2*((i+1) % m)+1, 2*((i+1) % m)) for i in range(m)], color=c, suave=20)
        me = p.partes[-1][0]
        if (me.polygons[0].normal.z > 0) != arriba:
            me.flip_normals()
    p.torno(C, (0, fc, 13.35), [(r, 0), (r, 4.6), (r+.4, 4.6), (r+.4, 0), (r, 0)], 16 if p.sencilla else 40, color='#b5a88d', suave=30, tapas=False)
    for x in (-11.4, -7.4, 7.4, 11.4):
        box(p, C, x, fc, 13.2, .42, 17.6, 1., OSCURO, 0 if p.sencilla else .02)
    for f in (-2.4, -17.6):
        box(p, C, 0, f, 13.2, 27.6, .42, 1., OSCURO, 0 if p.sencilla else .02)
    if not p.sencilla:
        for sx in S:
            for f in (-4.6, -7.6, -12.4, -15.4):
                box(p, C, sx*9.4, f, 13.3, 3.6, .3, .8, OSCURO, .02)
            for f in (-3.6, -6.1, -13.9, -16.4):
                box(p, I, sx*9.4, f, 13.62, .5, .5, .12, '#2c2a27', .01)
                box(p, 'luz', sx*9.4, f, 13.55, .36, .36, .04, '#ffe3b0', 0)


def frase(p):
    c = '#6b5636'
    for i, t in enumerate(('COLOMBIANOS LAS ARMAS', 'OS HAN DADO INDEPENDENCIA', 'LAS LEYES OS DARÁN LIBERTAD')):
        letras(p, t, 0, -.13, 14.5-i*.68, .42, c)
    letras(p, 'SANTANDER', 7.1, -.13, 13.14, .2, c, .02)
    if p.sencilla:
        for i, w in enumerate((8.2, 9.9, 10.4)):
            box(p, K, 0, -.12, 14.7-i*.68, w, .01, .2, '#b7a781', 0)


def domo(p):
    """Cúpula rebajada de vidrio con malla de acero en triángulos."""
    r, alto, n, m = 6.1, 3.2, 10 if p.sencilla else 20, 3 if p.sencilla else 5
    R = (r*r+alto*alto)/(2*alto)
    lim = atan2(r, R-alto)
    filas = []
    for j in range(m):
        t = lim*(1-j/m)
        filas.append([(R*sin(t)*sin(2*pi*(i+(j % 2)/2)/n), R*sin(t)*cos(2*pi*(i+(j % 2)/2)/n), R*cos(t)-(R-alto)) for i in range(n)])
    pts = [q for f in filas for q in f]+[(0, 0, alto)]
    caras = []
    for j in range(m-1):
        for i in range(n):
            a, b, c, d = j*n+i, j*n+(i+1) % n, (j+1)*n+i, (j+1)*n+(i+1) % n
            caras += [(a, b, c), (b, d, c)] if j % 2 == 0 else [(a, d, c), (a, b, d)]
    caras += [((m-1)*n+i, (m-1)*n+(i+1) % n, m*n) for i in range(n)]
    for mat, c, k, fuera in ((V, '#8fa6bb', 1.012, True), ('luz', '#9fc0d8', 1.004, False)):
        p.malla(mat, [(x*k, f*k, z*k+.35) for x, f, z in pts], caras, color=c, suave=5)
        me = p.partes[-1][0]
        suma = sum(q.normal.z for q in me.polygons)
        if (suma > 0) != fuera:
            me.flip_normals()
    bordes = {tuple(sorted(e)) for a, b, c in caras for e in ((a, b), (b, c), (c, a))}
    if not p.sencilla:
        for a, b in sorted(bordes):
            u, v = pts[a], pts[b]
            rail(p, I, (u[0], u[1], u[2]+.35), (v[0], v[1], v[2]+.35), .1, '#34393d', 5)
    p.torno(C, (0, 0, 0), [(r-.35, 0), (r+.55, 0), (r+.55, .3), (r+.2, .42), (r-.35, .42), (r-.35, 0)], 16 if p.sencilla else 40, color='#a99c82', tapas=False, suave=30)


def columna(p, x, f, r, h, c='#e5d6ae', n=28):
    """Fuste redondo de tambores, sin basa ni capitel."""
    if p.sencilla:
        p.torno(K, (x, f, 0), [(r, 0), (r, h)], 10, color=c, suave=50)
        return
    perfil, k = [(r+.05, 0), (r+.05, .3), (r, .32)], max(1, round((h-.32)/1.55))
    for i in range(1, k):
        z = .32+(h-.32)*i/k
        perfil += [(r, z-.012), (r-.02, z-.006), (r-.02, z+.006), (r, z+.012)]
    p.torno(K, (x, f, 0), perfil+[(r, h)], n, color=c, suave=34)


def ala(p):
    """Cuerpo lateral de punta a punta: boca con dos columnas y balcón, costados con ranuras, azotea."""
    X, F, b, hondo = ALA['x'], ALA['f'], ALA['boca'], ALA['hondo']
    boca, tablero = (0, 0, 2*b, ZL), (0, 12.8, 2*b, 2.5)
    aplacado(p, *lado(p, 'frente', -X, X, F, 0), -6.6, ZC, [boca, tablero], hondo, 1)
    silleria(p, -b, b, 12.8, 15.3, -.13, (), 2.45, 1.25, 8, CLARA, (3, 3, 2, 2), plana=True)
    box(p, K, 0, -.2, 14.05, 2*b, .1, 2.5, '#cdbf9b', 0)
    # Mejillas de la boca.
    for s in S:
        p.mover(-s*b, 0, 0, giro=90*s)
        silleria(p, *sorted((0, s*hondo)), 0, ZL, .022, (), .8, .95, 20+s, ARENAS, MEZCLA, plana=False)
    p.mover(0, -hondo, 0)
    vs = [(0, 1.5, 7.4, 3.3)]+[(s*7.75, 1.5, 1.9, 3.3) for s in S]+[(0, 7.7, 7.4, 3.5)]+[(s*7.75, 7.7, 1.9, 3.5) for s in S]
    aplacado(p, -b, b, 0, ZL, vs, .4, 30)
    for x, z, w, h in vs:
        vidriera(p, x, z, w, h, 0, .3, 6 if w > 3 else 2, 3)
        if z < 5:
            alfajia(p, x, z, w, 0, .3)
    p.mover(0, -hondo, 0)
    box(p, C, 0, .55, 6.55, 2*b, 1.1, .3, OSCURO, 0 if p.sencilla else .02)
    banda(p, -b, b, 1.12, 6.4, 7.95, .16)
    baranda(p, -b, b, 1.02, 7.95)
    if not p.sencilla:
        for x in (-7.7, -2.4, 2.4, 7.7):
            box(p, 'luz', x, .6, 6.385, .3, .3, .03, '#ffe3b0', 0)
            box(p, 'luz', x, .9, ZL-.02, .3, .3, .03, '#ffe3b0', 0)
    p.mover()
    for s in S:
        columna(p, s*5.5, -.95, .6, ZL)
    # Costados: parejas de ventanitas, ranuras altas y vidrieras corridas abajo.
    vanos = [(d+k, z, .62, 1.15) for d in (4.6, 9.4, 14.2) for k in (0, 1.25) for z in (9.6, 12.9)]
    vanos += [(d, 8.7, 1.25, 5.4) for d in (20.5, 24.3, 28.1, 31.9)]+[(d, 2.6, 2.5, 2.5) for d in (20.5, 24.3, 28.1, 31.9)]
    vanos += [(d, z, 2.3, 2.5) for d in (42, 47, 52, 57) for z in (4.6, 8.9, 13.2)]
    for s, q in ((1, 'der'), (-1, 'izq')):
        a, c = lado(p, q, -X, X, F, 0)
        vs = [(s*d, z, w, h) for d, z, w, h in vanos]
        aplacado(p, a, c, -6.6, ZC, vs, .5, 50+s, 1.05, .95, 5.)
        for x, z, w, h in vs:
            vidriera(p, x, z, w, h, 0, .34, 1 if w < 1 else 2 if w < 2.4 else 3, 1 if h < 2 else 2 if h < 3 else 5)
    a, c = lado(p, 'atras', -X, X, F, 0)
    vs = [(x, z, 2.6, 2.5) for x in (-13.5, -8.1, -2.7, 2.7, 8.1, 13.5) for z in (4.6, 8.9, 13.2)]
    aplacado(p, a, c, -6.6, ZC, vs, .5, 60, 1.05, .95, 5.)
    for v in vs:
        vidriera(p, *v, 0, .34, 3, 2)
    p.mover()
    coronamiento(p, -X, X, F, 0, ZC, .62, 1.45, semilla=9)
    azotea(p, -X, X, F, 0, ZC+.4)
    for x, f, w, d, h in ((-9, -14, 4.5, 3, 1.3), (7, -22, 3, 6, 1.5), (0, -33, 6, 4, 1.7)):
        box(p, H, x, f, ZC+.4+h/2, w, d, h, '#9a9c98', 0 if p.sencilla else .03)
        if not p.sencilla:
            for i in range(6):
                box(p, H, x, f+d/2+.01, ZC+.7+i*.16, w*.86, .03, .07, '#5f625f', 0)


def mayor(p):
    """Bloque de atrás: pórtico al patio, tres filas de ventanas y galería de columnas bajo la cornisa."""
    X, F, n, paso = MAYOR['x'], MAYOR['f'], 10, 7.4
    ejes = [(i-(n-1)/2)*paso for i in range(n)]
    zg, hg = 24.2, 3.2
    portico, galeria = (0, 0, 44.4, 4.6), (0, zg, n*paso, hg)
    bajas = [(x, z, 2.7, 2.9) for x in ejes[2:8] for z in (6.3, 10.6, 14.9)]
    altas = [(x, 19.8, 2.4, 3.1) for x in ejes]
    a, c = lado(p, 'frente', -X, X, F, 0)
    aplacado(p, a, c, 0, 27.6, [portico, galeria]+bajas+altas, 1.5, 100, .95, .95, 5.)
    for x, z, w, h in bajas+altas:
        vidriera(p, x, z, w, h, 0, .36, 3, 3)
        if z > 6 and z < 15:
            alfajia(p, x, z, w, 0, .36)
    # Galería del último piso.
    p.mover(0, -1.5, 0)
    vs = [(x, zg+.7, 4.7, 2.1) for x in ejes]
    aplacado(p, -n*paso/2, n*paso/2, zg, zg+hg, vs, .3, 120, 1.0, .8, 0)
    for v in vs:
        vidriera(p, *v, 0, .2, 5, 2)
    p.mover()
    for i in range(n+1):
        x = (i-n/2)*paso
        if 0 < i < n:
            p.torno(K, (x, -.5, zg), [(.46, 0), (.46, hg)], 10 if p.sencilla else 24, color='#e5d6ae', suave=50)
    # Pórtico: columnas al patio y vidriera de piso a techo.
    for x in (-18.5, -11.1, -3.7, 3.7, 11.1, 18.5):
        columna(p, x, -.75, .55, 4.6)
    p.mover(0, -3.7, 0)
    box(p, K, 0, -.2, 2.3, 44.4, .1, 4.6, '#6d6658', 0)
    for i in range(12):
        x = (i-5.5)*3.7
        puerta = i in (5, 6)
        vidriera(p, x, .02 if puerta else .45, 3.4, 4.1 if puerta else 3.65, 0, .02, 2, 1 if puerta else 2, '#4b4032', '#d8dfe2')
        if puerta and not p.sencilla:
            for s in S:
                rail(p, I, (x+s*.16, .16, .8), (x+s*.16, .16, 2.0), .045, '#b08d4f', 8)
    if not p.sencilla:
        box(p, K, 0, .06, .22, 44.4, .2, .44, '#a8987a', .012)
        box(p, K, 0, .08, .22, 7.4, .22, .46, '#5b5447', 0)
        for i in range(12):
            box(p, 'luz', (i-5.5)*3.7, 1.8, 4.585, .42, .42, .03, '#ffe3b0', 0)
    p.mover()
    box(p, C, 0, -2.6, 4.75, 44.4, 2.3, .3, '#9d9280', 0)
    for s in S:
        box(p, K, s*22.35, -2.6, 2.3, .3, 2.3, 4.6, '#d9c79c', 0)
    # Costados y espalda.
    vs = [(d, z, 2.6, h) for d in (4.4, 11, 17.6) for z, h in ((19.8, 3.1), (24.8, 2.1))]
    for s, q in ((1, 'der'), (-1, 'izq')):
        a, c = lado(p, q, -X, X, F, 0)
        w = [(s*d, z, u, h) for d, z, u, h in vs]
        aplacado(p, a, c, 16, 27.6, w, .5, 130+s, 1.05, .95, 0)
        for v in w:
            vidriera(p, *v, 0, .34, 3, 2)
    a, c = lado(p, 'atras', -X, X, F, 0)
    w = [(x, z, 2.7, 2.7) for x in ejes for z in (3.4, 7.7, 12, 16.3, 20.6, 24.4)]
    aplacado(p, a, c, -6.6, 27.6, w, .5, 140, 1.2, .95, 4.)
    for v in w:
        vidriera(p, *v, 0, .34, 3, 2)
    p.mover()
    z = coronamiento(p, -X, X, F, 0, 27.6, .95, 1.7, semilla=17)
    azotea(p, -X, X, F, 0, 28.1)
    # Cuartos de máquinas que se asoman detrás del antepecho.
    for x, f, w, d, h in ((21, -13, 5, 5, 4.6), (31, -12, 8, 6, 3.4), (-22, -12, 9, 5, 2.4)):
        box(p, C, x, f, 28.1+h/2, w, d, h, '#b6ab92', 0 if p.sencilla else .03)
        box(p, C, x, f, 28.1+h, w+.3, d+.3, .2, '#8f8671', 0)
        if not p.sencilla:
            for i in range(7):
                box(p, H, x, f+d/2+.02, 28.1+h*.45+i*.17, w*.7, .04, .08, '#4f514e', 0)


def puente(p):
    """Pasarela cerrada de un ala a la otra, que atraviesa la portada. Origen al centro."""
    box(p, C, 0, 0, 6.95, 50, 2.6, .35, OSCURO, 0 if p.sencilla else .02)
    for q in (0, 180):
        p.mover(0, 0, 0, giro=q)
        banda(p, -25, 25, 1.36, 6.78, 8.45, .14)
        baranda(p, -25, 25, 1.28, 8.45)
    p.mover()
    if not p.sencilla:
        for i in range(9):
            box(p, 'luz', (i-4)*5.6, 0, 6.765, .3, .3, .03, '#ffe3b0', 0)


def reja(p):
    """Reja entre la portada y un ala: diez metros."""
    h = 4.5
    for x in (-4.94, -1.7, 1.7, 4.94):
        box(p, I, x, 0, h/2+.05, .11, .11, h+.1, TUBO, 0 if p.sencilla else .008)
    for z in (.16, 2.7, h-.25):
        box(p, I, 0, 0, z, 9.9, .05, .07, TUBO, 0)
    n = 20 if p.sencilla else 62
    for i in range(n):
        x = -4.9+9.8*(i+.5)/n
        box(p, I, x, 0, h/2+.04, .03 if not p.sencilla else .045, .03, h-.16, '#474b4e', 0)


RAMPA = dict(x=6., f=1.2, huella=.34, alza=.165, n=23, borde=9., x0=-53.3, x1=53.5)


def podio(p):
    """Muro de la terraza sobre la Plaza con bolardos y tubo, y las gradas metidas en él."""
    R = RAMPA
    x0, x1, F = R['x0'], R['x1'], R['borde']
    hondo = lambda x: -(3.35-.0605*x)-.9  # La loma sube hacia el oriente: abajo no se gasta piedra.
    def tramo(a, b, k):
        n = max(1, round((b-a)/7.9))
        for i in range(n):
            u, v = a+(b-a)*i/n, a+(b-a)*(i+1)/n
            z0 = min(-.95, -.95*round(-hondo(u)/.95+.4))
            aplacado(p, u, v, z0, -.02, (), .5, k+i, 1.05, .95, 1)
    p.mover(0, F, 0)
    tramo(x0, -R['x'], 200)
    tramo(R['x'], x1, 220)
    p.mover(x0, 0, 0, giro=-90)
    aplacado(p, -2.0, F, -6.65, -.02, (), .5, 240, 1.05, .95, 1)
    # Mejillas de la escalera.
    for s in S:
        p.mover(s*R['x'], 0, 0, giro=-90*s)
        a, b = sorted((s*R['f'], s*F))
        aplacado(p, a, b, -4.75, -.02, (), .4, 250+s, 1.0, .95, 1)
    p.mover()
    def cofre(a, b, f):
        n = max(1, round((b-a)/2.1))
        for i in range(n):
            box(p, K, a+(b-a)*(i+.5)/n, f, .07, (b-a)/n-.012, .56, .18, ('#cdbd96', '#d8c9a3', '#c2b088')[i % 3], 0 if p.sencilla else .02)
    def barra(a, b, f):
        n = max(1, round((b-a)/1.75))
        for i in range(n+1):
            x = a+(b-a)*i/n
            if p.sencilla:
                box(p, K, x, f, .42, .24, .24, .56, '#bfae86', 0)
            else:
                p.torno(K, (x, f, .15), [(.17, 0), (.17, .05), (.135, .09), (.12, .5), (.14, .54), (.14, .6), (.07, .66)], 14, color='#cbb98f', suave=40)
        rail(p, I, (a, f, .56), (b, f, .56), .075, TUBO, 5 if p.sencilla else 10)
        if not p.sencilla:
            rail(p, I, (a, f, .32), (b, f, .32), .05, TUBO, 8)
    for a, b, f, g in ((x0, -R['x'], F-.24, 0), (R['x'], x1-1.6, F-.24, 0)):
        cofre(a, b, f)
        barra(a+.24, b-.24, f)
    p.mover(x0+.24, 0, 0, giro=-90)
    cofre(-2.0, F-.5, 0)
    barra(-1.8, F-.24, 0)
    for s in S:
        p.mover(s*(R['x']+.24), 0, 0, giro=-90*s)
        a, b = sorted((s*(R['f']-.3), s*(F-.5)))
        cofre(a, b, 0)
        barra(*sorted((s*(R['f']-.1), s*(F-.24))), 0)
    p.mover()
    # Gradas de losas largas, con pasamanos a los dos lados.
    tonos = ('#c9b994', '#d3c5a2', '#bcab84', '#ddd0ae', '#c4b28a')
    for i in range(R['n']):
        f, z, m = R['f']+i*R['huella'], -(i+1)*R['alza'], 1 if p.sencilla else 7
        for j in range(m):
            w = 2*R['x']/m
            box(p, K, -R['x']+w*(j+.5), f+R['huella']/2+.0, z-.1, w-.006, R['huella']+.03, .2, tonos[(i*3+j*2+(i*j) % 3) % 5], 0 if p.sencilla else .012)
    box(p, K, 0, R['f']-.14, -.1, 2*R['x'], .3, .2, '#d3c5a2', 0 if p.sencilla else .012)
    for x in (-R['x']+.3, 0, R['x']-.3):
        a, b = (R['f']+.1, .9), (R['f']+R['n']*R['huella']-.4, .9-(R['n']-1.2)*R['alza'])
        rail(p, I, (x, a[0], a[1]), (x, b[0], b[1]), .06, TUBO, 5 if p.sencilla else 10)
        for k in range(5):
            t = k/4
            f = a[0]+(b[0]-a[0])*t
            zt = a[1]+(b[1]-a[1])*t
            box(p, I, x, f, zt-.5, .045, .045, 1., TUBO, 0)


def garaje(p):
    """Dos portones de servicio en el sótano del ala occidental. Origen al centro, a nivel de la terraza."""
    for s in S:
        x = s*1.95
        box(p, C, x, .02, -4.1, 3.5, .1, 2.9, '#3b3833', 0)
        n = 4 if p.sencilla else 13
        for i in range(n):
            box(p, H, x, .09, -5.5+2.75*(i+.5)/n, 3.2, .04, 2.75/n*.82, '#5f6366', 0 if p.sencilla else .006)
        for k in S:
            box(p, K, x+k*1.72, .08, -4.05, .24, .22, 3., '#d3c39a', 0 if p.sencilla else .015)
    box(p, K, 0, .14, -2.5, 7.9, .4, .3, '#c9b88c', 0 if p.sencilla else .02)


def jardinera(p):
    """Matera larga de piedra con pencas y flores, y su banca de concreto."""
    box(p, K, 0, 0, .3, 4.2, 1.3, .6, '#d2c198', 0 if p.sencilla else .025)
    box(p, 'tierra', 0, 0, .59, 3.9, 1.0, .06, '#4a3a2b', 0)
    box(p, C, 0, .98, .42, 4.0, .56, .1, '#a99e88', 0 if p.sencilla else .02)
    for x in (-1.5, 0, 1.5):
        box(p, C, x, .96, .19, .14, .42, .38, '#8d836f', 0 if p.sencilla else .01)
    for k, x in enumerate((-1.4, -.5, .45, 1.35)):
        p.mata((x, 0, .95), (.5, .42, .42), 22 if p.sencilla else 74, .3, ['#4a6b38', '#6c8a45', '#35532e'], ('#d5483a', '#e8c14a', '#b98ad0', '#e9e3d6')[k], 0 if p.sencilla else 9, semilla=k)


PARTS = dict(portada=portada, frase=frase, domo=domo, ala=ala, mayor=mayor, puente=puente, reja=reja, podio=podio, garaje=garaje, jardinera=jardinera)
LIMITES = dict(portada=(52000, 7000), frase=(9000, 200), domo=(9000, 900), ala=(92000, 16000), mayor=(80000, 16000), puente=(9000, 1200), reja=(1600, 600), podio=(52000, 9000), garaje=(1800, 400), jardinera=(5000, 1400))
SIN_PISO = ('portada', 'frase', 'domo', 'ala', 'mayor', 'puente', 'podio', 'garaje')
ALCANCE = dict(portada=1.6, ala=1.4, mayor=1.4, puente=1., podio=.9, domo=.9)
PESO = 26_000_000
