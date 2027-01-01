"""San Victorino: la gran mariposa de lámina plegada y todo lo que se vende a su alrededor.

`x` corre a la derecha de quien mira la plaza desde el sur y `f` hacia esa persona. Cada pieza nace en el piso, sobre su propio origen.
La mariposa es una versión propia: láminas de acero pintado que se doblan por el lomo y se encuentran en un nudo, con ojos y lunas atornillados encima.
"""
from math import cos, pi, sin, sqrt, radians

from mathutils import Vector

from quinta import letrero
from sitio import *

NAME, PREFIX, PITCH = 'victorino', 'vic_', (24, 24)
PESO = 8_000_000
E_, L_, C_, T_ = 'esmalte', 'liso', 'concreto', 'tela'
AZUL, HONDO, CLARO = '#1c58a8', '#163f86', '#2f74c4'
ROJO, VERDE, BLANCO, NEGRO = '#cf3b26', '#9cc136', '#f3eee0', '#1d2027'
LIMITES = dict(mariposa=(16000, 3000), toldo=(13000, 1100), toldo_tenis=(14500, 1600), toldo_hogar=(13000, 1700), perchero=(7000, 900), ropa=(8000, 900), maniquies=(9000, 1300), gorras=(6000, 1000), zorra=(6000, 800), poste=(4000, 600), juguetes=(9500, 1100), maletas=(6000, 800))


# --- Lámina plegada -------------------------------------------------------------------------------------------------
def _plano(o, u, n):
    """Marco de una lámina: `u` a lo largo del lomo, `v` hacia afuera del lomo y `n` la cara."""
    u = Vector(u).normalized()
    v = Vector(n).cross(u).normalized()
    return Vector(o), u, v, u.cross(v)


def chapa(p, plano, borde, color, grueso=.05, alza=0., mat=E_):
    """Lámina plana de contorno libre, con espesor y canto."""
    o, u, v, n = plano
    k = len(borde)
    pts = []
    for h in (alza-grueso/2, alza+grueso/2):
        pts += [tuple(o+u*a+v*b+n*h) for a, b in borde]
    caras = [tuple(range(k))[::-1], tuple(range(k, 2*k))]+[(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)]
    p.malla(mat, pts, caras, color=color, suave=30, corrido=False)


def petalo(largo, ancho, panza=.62, punta=.0, n=22):
    """Medio pétalo sobre su lomo: arranca en punta, engorda hacia `panza` y cierra redondo."""
    pts = []
    for i in range(n+1):
        t = i/n
        q = t/panza if t < panza else 1-(t-panza)/(1-panza)
        r = sin(q*pi/2)**(1.15 if t < panza else .55)
        pts.append((largo*t, max(ancho*r, punta*t)))
    return pts


def luna(a, b, r, giro=0., n=12):
    """Medialuna: medio círculo con el lado recto hacia el nudo."""
    g = radians(giro)
    pts = [(r*sin(pi*i/n), -r*cos(pi*i/n)) for i in range(n+1)]
    return [(a+x*cos(g)-y*sin(g), b+x*sin(g)+y*cos(g)) for x, y in pts]


def disco(a, b, r, n=18):
    return [(a+r*cos(2*pi*i/n), b+r*sin(2*pi*i/n)) for i in range(n)]


def gajo(largo, ancho, n=9):
    """El ojo rojo: un gajo que nace en el nudo y termina redondo."""
    return [(largo*.1, 0)]+[(largo*(.62+.38*sin(pi*i/n)), ancho*(i/n)) for i in range(n+1)]


def tuercas(p, plano, puntos, r=.045):
    if p.sencilla:
        return
    o, u, v, n = plano
    for a, b in puntos:
        for s in S:
            c = o+u*a+v*b+n*(s*.028)
            q = [tuple(c+u*(r*cos(i*pi/3))+v*(r*sin(i*pi/3))) for i in range(6)]
            t = [tuple(c+n*(s*.03)+u*(r*.75*cos(i*pi/3))+v*(r*.75*sin(i*pi/3))) for i in range(6)]
            p.malla(E_, q+t, [tuple(range(6, 12)) if s > 0 else tuple(range(6, 12))[::-1]]+[(i, (i+1) % 6, 6+(i+1) % 6, 6+i) if s > 0 else (6+i, 6+(i+1) % 6, (i+1) % 6, i) for i in range(6)], color='#c9c4b6', suave=30, corrido=False)


def ala(p, nudo, punta, arriba, ancho, angulo, colores=(AZUL, HONDO), panza=.62, dibujo=0, recta=False, lados=(-1, 1)):
    """Una lámina doblada por el lomo que va del nudo a la punta. `angulo` es cuánto abre cada cara; `dibujo` pone ojo y lunas."""
    A, B = Vector(nudo), Vector(punta)
    u = (B-A).normalized()
    largo = (B-A).length
    up = Vector(arriba)
    up = (up-u*up.dot(u)).normalized()
    lado = up.cross(u).normalized()
    g = radians(angulo)
    for s in lados:
        v = lado*(s*cos(g))+up*sin(g)
        n = u.cross(v).normalized()
        plano = (A, u, v, n)
        m = 9 if p.sencilla else 24
        if recta and s == recta:
            borde = [(0, 0), (largo*.2, ancho*.62), (largo*.96, ancho*1.02), (largo, 0)]
        else:
            borde = petalo(largo, ancho, panza, n=m)
        chapa(p, plano, borde, colores[0 if s > 0 else 1])
        tuercas(p, plano, [(largo*t, .09) for t in (.16, .3, .44, .58, .72, .86)]+[(largo*t, ancho*.8) for t in (.55, .72)])
        if dibujo:
            for c in S:
                h = c*.045
                chapa(p, plano, [(a+largo*.07, b*1+.12) for a, b in gajo(largo*.27, ancho*.62, 5 if p.sencilla else 10)], ROJO, .03, h)
                chapa(p, plano, disco(largo*.24, ancho*.36, ancho*.115, 8 if p.sencilla else 18), BLANCO, .03, h*1.6)
                if not p.sencilla:
                    chapa(p, plano, disco(largo*.24, ancho*.36, ancho*.03, 10), NEGRO, .02, h*2)
                for j in range(dibujo):
                    chapa(p, plano, luna(largo*(.42+.17*j), ancho*(.43-.02*j), ancho*(.3-.03*j), 0, 6 if p.sencilla else 14), VERDE, .03, h)


def arco(p, eje, lomo, f0, f1, color, otro):
    """Cinta doblada a lo largo: sube, cruza por encima y baja. `eje` son los dobleces (x, z) y `lomo` cuánto sale el filo del medio."""
    fm = (f0+f1)/2
    k = len(eje)
    def afuera(i):
        q, r = Vector(eje[max(0, i-1)]), Vector(eje[min(k-1, i+1)])
        d = (r-q).normalized()
        return Vector((-d.y, d.x))
    for s, c in ((-1, otro), (1, color)):
        borde = f0 if s < 0 else f1
        for i in range(k-1):
            A, B = Vector(eje[i]), Vector(eje[i+1])
            na, nb = afuera(i), afuera(i+1)
            # El borde de afuera ondula: angosto en las patas, ancho arriba.
            ga, gb = [(borde-fm)*(.72+.42*max(0, min(1, (e[1]-1.2)/5))) for e in (eje[i], eje[i+1])]
            q = [(A.x+na.x*lomo, fm, A.y+na.y*lomo), (B.x+nb.x*lomo, fm, B.y+nb.y*lomo), (B.x, fm+gb, B.y), (A.x, fm+ga, A.y)]
            v = [Vector(e) for e in q]
            n = (v[1]-v[0]).cross(v[3]-v[0]).normalized()*.026
            pts = [tuple(e-n) for e in v]+[tuple(e+n) for e in v]
            p.malla(E_, pts, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], color=c, suave=12, corrido=False)
            if not p.sencilla:
                u = (v[1]-v[0])
                w = (v[3]-v[0]).normalized()
                tuercas(p, (v[0], u.normalized(), w, u.normalized().cross(w).normalized()), [(u.length*t, .1) for t in (.2, .5, .8)])


def mariposa(p):
    """Trece metros de punta a punta y ocho de alto. Las alas bajas se apoyan en el agua por la punta."""
    K = (0, .1, 3.9)
    # Atrás, el abanico de alas altas; a los lados, las que bajan hasta el agua; adelante, el arco de la cabeza.
    for s in S:
        ala(p, K, (s*4.5, -2.9, 7.5), (0, -.2, 1), 2.6, 22, (AZUL, HONDO), .62)
        ala(p, K, (s*1.7, -4.4, 7.0), (s*.2, -.2, 1), 2.1, 32, (HONDO, AZUL), .62)
        ala(p, K, (s*6.5, 1.3, .12), (s*.34, .55, 1), 2.75, 14, (AZUL, CLARO), .56, dibujo=2)
        ala(p, K, (s*3.4, -3.9, .12), (s*.5, -.8, .5), 1.9, 28, (HONDO, AZUL), .58)
        ala(p, K, (s*2.6, 1.5, 6.9), (s*.2, .5, 1), 1.5, 30, (CLARO, AZUL), .66, dibujo=1)
    arco(p, [(-2.25, .12), (-2.35, 2.6), (-2.15, 5.0), (-1.2, 6.9), (0, 7.5), (1.2, 6.9), (2.15, 5.0), (2.35, 2.6), (2.25, .12)], .55, 1.5, 3.9, CLARO, AZUL)
    # Por dentro del arco, el cuerpo: dos láminas de pie con el ojo y las lunas.
    for s in S:
        ala(p, (0, 1.1, .12), (0, 1.3, 5.6), (s, 0, 0), 1.0, 18, (HONDO, AZUL), .6, dibujo=2, lados=(s,))
        for x, f in ((s*6.5, 1.3), (s*3.4, -3.9), (s*2.25, 2.7)):
            box(p, C_, x, f, -.1, .7, .7, .5, '#8d8a82', 0 if p.sencilla else .02)
    box(p, C_, 0, 1.1, -.1, .7, .7, .5, '#8d8a82', 0 if p.sencilla else .02)


# --- Lo que se vende ------------------------------------------------------------------------------------------------
TELAS = ('#2b4a78', '#d8d2c4', '#a83a3a', '#22262e', '#e0b040', '#4c7a5a', '#c86a8c', '#7d8fa6', '#e8e4da', '#6b3f66', '#d9793a', '#35606e')
JEANS = ('#2c4468', '#3b5a86', '#22304a', '#55749c', '#1d2230')
TUBO_, SOMBRA, CARTEL = '#b4b8b6', '#23252b', ('#f6e23c', '#ff8f3c', '#a7e04c', '#ff6fa8')
SILUETAS = dict(
    camisa=[(-.27, -.72), (.27, -.72), (.26, -.2), (.38, -.33), (.5, -.2), (.28, -.02), (.1, 0), (0, -.05), (-.1, 0), (-.28, -.02), (-.5, -.2), (-.38, -.33), (-.26, -.2)],
    jean=[(-.24, -1.02), (-.07, -1.02), (0, -.3), (.07, -1.02), (.24, -1.02), (.22, -.12), (.19, 0), (-.19, 0), (-.22, -.12)],
    vestido=[(-.33, -1.0), (0, -1.04), (.33, -1.0), (.17, -.42), (.21, -.16), (.13, 0), (.05, -.1), (-.05, -.1), (-.13, 0), (-.21, -.16), (-.17, -.42)],
    chaqueta=[(-.3, -.78), (.3, -.78), (.29, -.2), (.36, -.74), (.5, -.72), (.42, -.12), (.26, -.01), (.1, .02), (0, -.03), (-.1, .02), (-.26, -.01), (-.42, -.12), (-.5, -.72), (-.36, -.74), (-.29, -.2)],
)


def tela(c):
    """Lo claro va liso: la trama lo hace ver mugroso."""
    return L_ if sum(int(c[i:i+2], 16) for i in (1, 3, 5)) > 540 else T_


def prenda(p, cual, x, f, z, color, giro=0, talla=1.):
    """Una prenda colgada de su gancho. `z` es la altura del tubo."""
    mat = tela(color)
    p.mover(x, f, z-.13, giro=giro)
    q = [(a*talla, b*talla) for a, b in SILUETAS[cual]]
    if p.sencilla:
        w = max(a for a, _ in q)*1.5
        h = -min(b for _, b in q)
        p.malla(mat, [(-w/2, 0, -h), (w/2, 0, -h), (w/2, 0, 0), (-w/2, 0, 0)], [(0, 1, 2, 3)], color=color)
    else:
        p.placa(mat, (0, -.02, 0), q, .045 if cual != 'chaqueta' else .08, color=color, bisel=.006)
        p.tubo(I, [(-.17*talla, 0, -.03), (0, 0, .05), (.17*talla, 0, -.03)], .006, 4, color=TUBO_)
        p.tubo(I, [(0, 0, .05), (0, 0, .13), (.02, 0, .145)], .005, 4, color=TUBO_)
        if cual == 'jean':
            for s in S:
                box(p, L_, s*.095*talla, .03, -.17*talla, .1*talla, .006, .1*talla, '#1b2740', 0)
            box(p, L_, 0, .028, -.035*talla, .36*talla, .008, .05*talla, '#5a3a22', 0)
        elif cual == 'chaqueta':
            box(p, L_, 0, .045, -.42*talla, .012, .006, .7*talla, '#d8d4c8', 0)
        elif cual == 'camisa' and int(x*37+f*11) % 3 == 0:
            box(p, L_, 0, .027, -.27*talla, .2*talla, .006, .13*talla, CARTEL[int(x*13) % 4], 0)
    p.mover()


def pila(p, x, f, z, n, colores, w=.3, d=.24, giro=0):
    """Ropa doblada, una prenda sobre otra."""
    if p.sencilla:
        box(p, tela(colores[0]), x, f, z+n*.018, w, d, n*.036, colores[0], 0, giro=giro)
        return
    for i in range(n):
        box(p, tela(colores[i % len(colores)]), x+.008*sin(i*2.1), f+.006*cos(i*3.3), z+.018+i*.036, w-.012*(i % 2), d, .034, colores[i % len(colores)], .011, giro=giro+2.5*sin(i*1.7))


def cartel(p, x, f, z, textos, color, w=.5, h=.34, giro=0, cabeceo=0, dos=False):
    """Cartulina de color con el precio a mano."""
    p.mover(x, f, z, giro=giro, cabeceo=cabeceo)
    box(p, L_, 0, 0, 0, w, .012, h, color, 0)
    if not p.sencilla:
        # Cada renglón se encoge hasta caber en la cartulina.
        altos = [min(a, w*.9/(len(t)*.82)) for t, a in textos]
        aire = (h-sum(altos))/(len(altos)+1)
        z0 = h/2
        for (t, _), a in zip(textos, altos):
            z0 -= aire+a
            letrero(p, t, 0, .008, z0, a, '#1a1a1e', .003)
            if dos:
                p.mover(x, f, z, giro=giro+180)
                letrero(p, t, 0, .008, z0, a, '#1a1a1e', .003)
                p.mover(x, f, z, giro=giro, cabeceo=cabeceo)
    p.mover()


def tubo(p, a, b, r=.02, c=TUBO_):
    p.tubo(L_, [a, b], r, 8, color=c)


def armazon(p):
    """Puesto de madrugón: tres metros por dos y medio, tubo y lona a dos aguas. La lona toma el color de cada puesto."""
    W_, D_, H_ = 1.5, 1.25, 2.25
    for s in S:
        for k in S:
            tubo(p, (s*W_, k*D_, 0), (s*W_, k*D_, H_), .024)
            box(p, L_, s*W_, k*D_, .03, .12, .12, .06, SOMBRA, 0 if p.sencilla else .008)
        tubo(p, (s*W_, -D_, H_), (s*W_, D_, H_))
        tubo(p, (s*W_, -D_, H_), (s*W_, 0, H_+.55), .016)
        tubo(p, (s*W_, D_, H_), (s*W_, 0, H_+.55), .016)
        tubo(p, (-W_, s*D_, H_), (W_, s*D_, H_))
    tubo(p, (-W_, 0, H_+.55), (W_, 0, H_+.55))
    # Lona con panza entre tubos y su faldón.
    n = 3 if p.sencilla else 12
    for s in S:
        pts, caras = [], []
        for j in range(5):
            t = j/4
            for i in range(n+1):
                u = i/n
                x = (-W_-.09)+(2*W_+.18)*u
                panza = -.07*sin(pi*u)*sin(pi*min(1, t*1.05))-.012*sin(u*pi*6)*t
                pts.append((x, s*(D_+.1)*t, H_+.59-.55*t+panza))
        for i in range(n+1):
            u = i/n
            pts.append(((-W_-.09)+(2*W_+.18)*u, s*(D_+.115+.012*sin(u*pi*9)), H_-.2-.035*abs(sin(u*pi*5))))
        m = n+1
        for j in range(5):
            for i in range(n):
                caras.append((j*m+i, j*m+i+1, (j+1)*m+i+1, (j+1)*m+i))
        p.malla('juego27', pts, caras, suave=60)
    if not p.sencilla:
        p.tubo(L_, [(-.9, 0, H_+.52), (-.9, 0, 2.2)], .006, 5, color=SOMBRA)
        p.torno('luz', (-.9, 0, 2.06), [(0, 0), (.045, .03), (.05, .07), (.025, .12), (.02, .15)], 10, color='#fff0c4')


def mostrador(p, falda, alto=.78):
    """La mesa del frente, con su tela colgando."""
    box(p, L_, 0, .86, alto, 2.7, .74, .045, '#c79a66', 0 if p.sencilla else .006)
    box(p, T_, 0, 1.235, alto*.6, 2.72, .014, alto*.8, falda, 0)
    for s in S:
        for k in S:
            tubo(p, (s*1.2, .86+k*.28, 0), (s*1.2, .86+k*.28, alto-.01), .017)


def toldo(p):
    """Ropa por arrume: camisetas, jeans y chaquetas colgadas por tres lados."""
    W_, D_ = 1.5, 1.25
    armazon(p)
    # Mesa del frente con pilas de ropa y, atrás, bultos sin abrir.
    mostrador(p, '#3a4450')
    for i in range(6):
        for j in range(2):
            c = [TELAS[(i*3+j*5+q) % len(TELAS)] for q in range(5)] if j else [JEANS[(i+q) % 5] for q in range(5)]
            pila(p, -1.12+i*.45, .7+j*.31, .805, 5+(i*3+j*2) % 5, c, .36, .27, 4*sin(i+j))
    for i, (x, w, h) in enumerate(((-1.0, .72, .62), (-.2, .8, .5), (.75, .7, .7))):
        p.caja('impreso' if False else T_, (x, -.85, h/2), (w, .5, h), color=('#d8d2c2', '#23262e', '#c9c3b2')[i], bisel=.06)
        if not p.sencilla:
            for k in (-1, 1):
                box(p, L_, x+k*w*.22, -.597, h/2, .045, .006, h*.98, '#9c6b3c', 0)
                box(p, L_, x+k*w*.22, -.85, h+.002, .045, .5, .006, '#9c6b3c', 0)
    # Colgado: atrás dos filas, a los lados una y al frente las que se asoman bajo el faldón.
    tubo(p, (-W_, -D_+.03, 1.2), (W_, -D_+.03, 1.2), .014)
    for i in range(6):
        prenda(p, ('camisa', 'chaqueta', 'camisa')[i % 3], -1.22+i*.49, -D_+.07, 2.2, TELAS[(i*5+1) % 12], 0, .92)
        prenda(p, 'jean', -1.22+i*.49, -D_+.07, 1.2, JEANS[i % 5], 0, .95)
    for s in S:
        for i in range(4):
            prenda(p, ('vestido', 'camisa', 'jean', 'chaqueta')[(i+(s > 0)) % 4], s*(W_-.05), -.85+i*.5, 2.2, TELAS[(i*7+(3 if s > 0 else 8)) % 12], 90*s, .95)
    for i, x in enumerate((-1.1, -.55, .55, 1.1)):
        prenda(p, 'camisa', x, D_-.02, 2.2, TELAS[(i*4+2) % 12], 0, .8)
    cartel(p, 0, D_+.13, 1.93, (('TODO A', .12), ('10.000', .17)), CARTEL[0], .74, .42)
    cartel(p, -1.25, 1.26, .6, (('3 X 25', .13),), CARTEL[3], .5, .22)
    cartel(p, 1.2, 1.26, .56, (('POR DOCENA', .07), ('MÁS BARATO', .07)), CARTEL[2], .72, .28)


def teni(p, x, f, z, c, suela, giro=0):
    """Un tenis: suela con puntera, capellada, lengüeta y cordones."""
    p.mover(x, f, z, giro=giro)
    if p.sencilla:
        box(p, L_, 0, 0, .05, .09, .27, .1, c, 0)
        p.mover()
        return
    planta = [(.038*cos(g)*(1.12 if sin(g) > 0 else .94), .135*sin(g)) for g in (2*pi*i/14 for i in range(14))]
    k = len(planta)
    for base, alto, e, col in ((0, .03, 1.06, suela), (.03, .034, 1., c)):
        pts = [(a*e, b*e, base) for a, b in planta]+[(a*e*(1 if col == suela else .86), b*e*(1 if col == suela else .95), base+alto*(1 if col == suela or b > .02 else 1.9)) for a, b in planta]
        p.malla(L_, pts, [tuple(range(k))[::-1], tuple(range(k, 2*k))]+[(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)], color=col, suave=50)
    p.caja(L_, (0, -.045, .098), (.058, .1, .03), cabeceo=-14, color='#1e2027', bisel=.008)
    for i in range(3):
        box(p, L_, 0, .012+i*.022, .084-.008*i, .05, .008, .006, '#f2f0ea', 0)
    p.mover()


def toldo_tenis(p):
    """Tenis en gradas, cajas atrás y bolsos colgados."""
    W_, D_ = 1.5, 1.25
    armazon(p)
    mostrador(p, '#7a2f2a', .62)
    tonos = ('#f0eee8', '#22252c', '#c23a30', '#2c5fa6', '#e3a92e', '#4a8f62', '#d56a9a', '#8b93a0')
    for j in range(3):
        box(p, L_, 0, 1.1-.24*j, .645+.12*j, 2.7, .24, .012, '#d8c6a4', 0)
        if j:
            box(p, L_, 0, 1.22-.24*j, .645+.12*j-.06, 2.7, .012, .12, '#c9b48e', 0)
        for i in range(11):
            c = tonos[(i*3+j*5) % 8]
            teni(p, -1.24+i*.248, 1.1-.24*j, .652+.12*j, c, '#f4f1e8' if c != '#f0eee8' else ('#22252c', '#c23a30')[i % 2], 8*sin(i*2+j))
    for i in range(7):
        for j in range(3+(i*5) % 3):
            box(p, L_, -1.2+i*.4, -.9, .075+.15*j, .36, .26, .142, ('#d9662c', '#2a2d36', '#e9e4d6', '#2f6aa8')[(i+j*3) % 4], 0 if p.sencilla else .005)
            if not p.sencilla:
                box(p, L_, -1.2+i*.4, -.765, .12+.15*j, .364, .008, .035, '#f2efe6', 0)
    for s in S:
        for i in range(4):
            bolso(p, s*(W_-.06), -.9+i*.5, 2.2, ('#8a4a28', '#1f2128', '#b8384a', '#c79a4a', '#3c5a80')[(i*2+(s > 0)) % 5], 90*s)
    for i in range(5):
        bolso(p, -1.15+i*.575, -D_+.07, 2.2, ('#c79a4a', '#5a2f48', '#1f2128', '#a33a2e', '#6b7f52')[i], 0)
    cartel(p, 0, D_+.13, 1.93, (('TENIS', .15), ('45.000', .17)), CARTEL[1], .74, .44)
    cartel(p, -.9, 1.26, .36, (('TODAS LAS TALLAS', .1),), CARTEL[0], .9, .18)
    cartel(p, .95, 1.26, .36, (('BOLSOS 20.000', .1),), CARTEL[3], .74, .18)


def bolso(p, x, f, z, c, giro=0):
    """Bolso colgado de su correa."""
    p.mover(x, f, z, giro=giro)
    if p.sencilla:
        box(p, L_, 0, 0, -.6, .32, .08, .26, c, 0)
        p.mover()
        return
    p.tubo(L_, [(-.13, 0, -.5), (-.07, 0, -.22), (0, 0, -.01), (.07, 0, -.22), (.13, 0, -.5)], .009, 6, color=c)
    p.placa(L_, (0, -.05, -.74), [(-.17, 0), (.17, 0), (.145, .24), (.1, .27), (-.1, .27), (-.145, .24)], .1, color=c, bisel=.02)
    p.placa(L_, (0, .05, -.62), [(-.15, .15), (-.13, .03), (0, -.01), (.13, .03), (.15, .15)], .012, color=c, bisel=.004)
    box(p, I, 0, .068, -.605, .03, .012, .03, '#d9b45c', .004)
    p.mover()


def toldo_hogar(p):
    """Cobijas, almohadas, toallas y platones: lo de la casa."""
    W_, D_ = 1.5, 1.25
    armazon(p)
    mostrador(p, '#35586a', .7)
    cobijas = ('#b5503c', '#4f7fa8', '#d9a842', '#6d4a7c', '#e4ddcc', '#5d8a5c', '#c4708c')
    for i in range(5):
        for j in range(3+(i*2) % 3):
            c = cobijas[(i*3+j*2) % 7]
            x, z = -1.06+i*.53, .79+.135*j
            p.caja(tela(c), (x, .84, z), (.48, .54, .125), color=c, bisel=0 if p.sencilla else .045, giro=3*sin(i+j*2))
            if not p.sencilla:
                for q in (-.14, 0, .14):
                    p.caja(L_, (x+q, 1.115, z), (.035, .012, .09), color=cobijas[(i+j+2) % 7], bisel=.004, giro=3*sin(i+j*2))
    for i in range(4):
        for j in range(3-i % 2):
            p.caja(L_, (-1.0+i*.66, -.85, .12+.19*j), (.6, .42, .2), color=('#f2efe6', '#dfe8ee', '#f0dfe2')[(i+j) % 3], bisel=0 if p.sencilla else .08, segmentos=2, giro=5*sin(i*3+j))
    for i, c in enumerate(('#e0493a', '#3a86c8', '#f0c63a', '#57a864')):
        for j in range(3):
            p.torno(L_, (-.95+i*.62, -.2, .04+.05*j), [(.17, 0), (.19, .02), (.25, .16), (.262, .165), (.24, .155), (.18, .03), (0, .03)], 10 if p.sencilla else 22, color=c, tapas=False)
    for s in S:
        for i in range(3):
            c = cobijas[(i*2+(3 if s > 0 else 0)) % 7]
            p.mover(s*(W_-.03), -.75+i*.72, 0, giro=90*s)
            box(p, tela(c), 0, 0, 1.68, .6, .035, 1.05, c, 0 if p.sencilla else .012)
            if not p.sencilla:
                for z in (1.28, 1.36, 2.0):
                    box(p, L_, 0, .019, z, .602, .006, .03, '#f2ead8', 0)
            p.mover()
    for i in range(4):
        c = cobijas[(i*3+1) % 7]
        box(p, tela(c), -1.1+i*.73, -D_+.05, 1.62, .66, .03, 1.15, c, 0 if p.sencilla else .012)
        if not p.sencilla:
            for q in range(3):
                box(p, L_, -1.1+i*.73, -D_+.068, 1.3+.3*q, .5, .006, .12, cobijas[(i+q*2) % 7], 0)
    cartel(p, 0, D_+.13, 1.93, (('COBIJA TÉRMICA', .1), ('28.000', .17)), CARTEL[3], .9, .44)
    cartel(p, -.85, 1.26, .42, (('LLEVE 3 PAGUE 2', .1),), CARTEL[2], .86, .18)
    cartel(p, .95, 1.26, .42, (('PLATÓN 6.000', .1),), CARTEL[0], .7, .18)


def perchero(p):
    """Perchero redondo de dos pisos, lleno."""
    for i in range(3):
        g = 2*pi*i/3
        tubo(p, (0, 0, .12), (.62*sin(g), .62*cos(g), .05), .02)
        if not p.sencilla:
            p.torno(L_, (.62*sin(g), .62*cos(g), 0), [(.02, 0), (.045, .03), (.02, .06)], 8, color=SOMBRA)
    tubo(p, (0, 0, .1), (0, 0, 1.78), .025)
    aro = [(.52*sin(2*pi*i/18), .52*cos(2*pi*i/18), 1.72) for i in range(18)]
    p.tubo(I, aro, .016, 6, color=TUBO_, cerrado=True)
    for i in range(3):
        g = 2*pi*i/3+.4
        tubo(p, (0, 0, 1.74), (.52*sin(g), .52*cos(g), 1.72), .012)
    n = 10 if p.sencilla else 20
    for i in range(n):
        g = 360*i/n
        a = radians(g)
        prenda(p, ('camisa', 'chaqueta', 'vestido')[(i*7) % 3], .53*sin(a), .53*cos(a), 1.72, TELAS[(i*5) % 12], g+90, .86)
    cartel(p, 0, 0, 2.02, (('REMATE', .13), ('15.000', .13)), CARTEL[1], .6, .4, dos=True)


def ropa(p):
    """Mesa de rebusque: un montón de ropa, cajas debajo y el precio en un palo."""
    box(p, L_, 0, 0, .74, 1.9, 1.05, .04, '#a97c4c', 0 if p.sencilla else .006)
    for s in S:
        for k in S:
            tubo(p, (s*.82, k*.42, 0), (s*.82, k*.42, .73), .018)
        box(p, L_, 0, s*.54, .82, 1.92, .025, .16, '#8a6238', 0 if p.sencilla else .005)
        box(p, L_, s*.95, 0, .82, .025, 1.05, .16, '#8a6238', 0 if p.sencilla else .005)
    n = 14 if p.sencilla else 46
    for i in range(n):
        r, g = sqrt((i+.5)/n), i*2.4
        x, f = .78*r*cos(g), .4*r*sin(g)
        z = .8+.3*(1-r*r)+.03*sin(i*5.1)
        p.caja(T_, (x, f, z), (.38+.08*sin(i), .27, .07), giro=i*47 % 360, cabeceo=16*sin(i*2.3), ladeo=14*cos(i*1.9), color=TELAS[(i*7) % 12], bisel=0 if p.sencilla else .024)
    if not p.sencilla:
        # Mangas y perneras que cuelgan del borde.
        for i, (x, s) in enumerate(((-.7, 1), (-.2, 1), (.45, 1), (.8, 1), (-.4, -1), (.3, -1))):
            c = TELAS[(i*5+2) % 12]
            w, h = .13+.03*sin(i*2.7), .3+.08*cos(i*1.9)
            p.caja(T_, (x, s*.47, .925), (w, .24, .03), color=c, cabeceo=4*s, bisel=.01)
            p.caja(T_, (x+.015*sin(i), s*.582, .925-h/2), (w*1.04, .028, h), color=c, ladeo=5*sin(i*1.3), bisel=.01)
    for x, c in ((-.45, '#c89a63'), (.4, '#b78a55')):
        box(p, L_, x, .05, .21, .62, .5, .42, c, 0 if p.sencilla else .008)
        if not p.sencilla:
            box(p, L_, x, .303, .21, .62, .005, .06, '#e3d3ae', 0)
    tubo(p, (.86, -.45, .7), (.86, -.45, 1.86), .012, '#8a6238')
    cartel(p, .86, -.43, 1.8, (('ESCOJA', .12), ('5.000', .16)), CARTEL[0], .6, .42, dos=True)


def maniquies(p):
    """Media docena de caderas con jean, en fila sobre su tarima, y dos torsos con camiseta."""
    box(p, L_, 0, 0, .09, 2.3, .62, .18, '#8d6a44', 0 if p.sencilla else .01)
    m = 8 if p.sencilla else 18
    for i in range(4):
        x = -.84+i*.56
        c = JEANS[i]
        tubo(p, (x, .02, .18), (x, .02, .5), .016)
        for s in S:
            p.tubo(T_, [(x+s*.085, .02, .42), (x+s*.088, .03, .62), (x+s*.092, .045, .82), (x+s*.075, .02, 1.05)], [.06, .064, .08, .092], m, color=c)
        p.torno(T_, (x, .015, .9), [(0, .0), (.1, .01), (.158, .08), (.166, .17), (.155, .26), (.142, .34)], m, color=c)
        p.torno(L_, (x, .01, 1.225), [(.146, 0), (.146, .035), (0, .036)], m, color='#4d321f')
        if not p.sencilla:
            box(p, I, x, .152, 1.243, .045, .012, .032, '#d9b45c', .003)
            for s in S:
                p.caja(L_, (x+s*.07, -.15, 1.06), (.09, .012, .09), color='#1d2a44', cabeceo=-6, bisel=.003)
    for s in S:
        x = s*.56
        tubo(p, (x, -.2, .18), (x, -.2, 1.5), .02)
        c = TELAS[2 if s < 0 else 5]
        p.torno(T_, (x, -.2, 1.42), [(.165, 0), (.155, .12), (.185, .34), (.2, .46), (.12, .56), (.07, .6)], m, color=c)
        p.torno(L_, (x, -.2, 2.0), [(.055, 0), (.05, .07), (0, .075)], m, color='#efe7d7')
        for k in S:
            p.tubo(T_, [(x+k*.16, -.2, 1.9), (x+k*.25, -.19, 1.8), (x+k*.27, -.18, 1.68)], [.075, .07, .066], 10, color=c)
        if not p.sencilla:
            box(p, L_, x, -.012, 1.8, .16, .008, .12, BLANCO, 0)
    cartel(p, 0, .32, .1, (('LEVANTACOLA 35.000', .1),), CARTEL[3], 1.3, .15)


def gorras(p):
    """Panel de gorras y gafas, apoyado en su pata."""
    p.mover(cabeceo=0)
    alto, ancho = 1.9, 1.3
    for s in S:
        tubo(p, (s*ancho/2, .1, 0), (s*ancho/2, -.12, alto), .018)
        tubo(p, (s*ancho/2, -.55, 0), (s*ancho/2, -.12, alto*.96), .014)
    for i in range(6 if p.sencilla else 11):
        z = .5+1.36*i/(5 if p.sencilla else 10)
        tubo(p, (-ancho/2, .1-.22*z/alto, z), (ancho/2, .1-.22*z/alto, z), .006)
    tonos = ('#1c1f28', '#b8352c', '#f0ece0', '#24508c', '#d9a52c', '#3d6b48', '#6d3a72', '#d86a2c')
    for j in range(4):
        z = 1.66-.29*j
        for i in range(5):
            x = -.5+i*.25
            c = tonos[(i*3+j*5) % 8]
            p.mover(x, .14-.22*z/alto, z, cabeceo=62)
            p.torno(T_, (0, 0, 0), [(.092, 0), (.09, .045), (.07, .082), (.035, .102), (0, .106)], 8 if p.sencilla else 14, color=c)
            if not p.sencilla:
                pts = [(.088*sin(a)*(1+e*.12), .088*cos(a)*(1+e*.95), .004-.018*e) for e in (0, 1) for a in [radians(-62+124*q/8) for q in range(9)]]
                p.malla(T_, pts, [(q, q+1, 10+q, 9+q) for q in range(8)], color=tonos[(i+j) % 8])
            p.mover()
    if not p.sencilla:
        for i in range(5):
            x = -.5+i*.25
            for s in S:
                p.mover(x+s*.034, .115, .56, cabeceo=8)
                disc(p, L_, 0, 0, 0, .029, .008, ('#17181c', '#3a2a5a', '#7a2a2a')[i % 3], 12)
                p.mover()
            tubo(p, (x-.012, .12, .565), (x+.012, .12, .565), .004, '#c9a24a')
    cartel(p, 0, -.08, 2.02, (('GORRAS', .13),), CARTEL[2], .74, .22, dos=True)


def zorra(p):
    """Zorra de carga con tres pacas amarradas, apoyada en su uña."""
    p.mover(0, 0, 0, cabeceo=-9)
    for s in S:
        tubo(p, (s*.24, -.03, .1), (s*.24, -.03, 1.42), .02, '#a83428')
        p.tubo(I, [(s*.24, -.03, 1.4), (s*.24, -.1, 1.5), (s*.24, -.2, 1.52)], .02, 8, color='#a83428')
    for z in (.35, .75, 1.15):
        tubo(p, (-.24, -.03, z), (.24, -.03, z), .015, '#a83428')
    box(p, I, 0, .18, .105, .52, .4, .016, '#a83428', 0)
    for i, (h, c, w) in enumerate(((.46, '#d9d3c4', .66), (.42, '#262a33', .7), (.4, '#cfc4a6', .6))):
        z = .12+sum((.46, .42, .4)[:i])
        p.caja(T_, (.02*(i-1), .26, z+h/2), (w, .46, h-.01), color=c, bisel=.055, giro=3*(i-1))
        if not p.sencilla:
            for k in S:
                box(p, L_, k*w*.24, .497, z+h/2, .04, .008, h*.96, '#a4713e', 0)
            letrero(p, ('MEDELLÍN', 'BOGOTÁ', 'FRÁGIL')[i], 0, .496, z+h*.42, .085, '#1f2a48' if i != 1 else '#e8e2d0', .004)
    if not p.sencilla:
        for x in (-.2, .2):
            p.tubo(L_, [(x, -.02, .2), (x*1.3, .5, .25), (x*1.25, .505, 1.2), (x, .26, 1.42), (x, -.03, 1.3)], .008, 5, color='#e8b23a')
    p.mover()
    for s in S:
        p.torno(L_, (s*.3, -.08, .14), [(.05, -.03), (.13, -.03), (.14, -.015), (.14, .015), (.13, .03), (.05, .03)], 8 if p.sencilla else 20, cabeceo=0, ladeo=90, color=SOMBRA)
        disc(p, I, s*.3, -.08, .14, .05, .01, TUBO_, 10)


def poste(p):
    """Poste blanco de nueve metros con el pie azul y cuatro reflectores."""
    n = 8 if p.sencilla else 18
    p.torno(C_, (0, 0, 0), [(.42, -.3), (.42, .22), (.36, .28), (0, .28)], n, color='#a7a49b')
    p.torno(E_, (0, 0, .28), [(.17, 0), (.165, .06), (.14, .1), (.128, 2.2)], n, color='#2457a4', tapas=False)
    p.torno(E_, (0, 0, 2.48), [(.128, 0), (.075, 6.5), (0, 6.55)], n, color='#e9e8e2', tapas=False)
    for g in (45, 135, 225, 315):
        p.mover(giro=g)
        tubo(p, (0, 0, 8.7), (0, .7, 8.82), .03, '#e9e8e2')
        p.caja(E_, (0, .78, 8.78), (.34, .3, .12), cabeceo=28, color='#d5d6d2', bisel=.02)
        p.caja('luz', (0, .81, 8.715), (.28, .24, .012), cabeceo=28, color='#fff3d2', bisel=0)
        p.mover()
    if not p.sencilla:
        for i in range(4):
            box(p, I, .27*cos(i*pi/2+.78), .27*sin(i*pi/2+.78), .3, .05, .05, .05, '#7d7c78', .006)


def juguetes(p):
    """Mesa de juguetes: muñecos, carros, pelotas en malla y globos amarrados al palo."""
    box(p, L_, 0, 0, .7, 1.7, .8, .04, '#a97c4c', 0 if p.sencilla else .006)
    box(p, T_, 0, .405, .43, 1.72, .012, .54, '#b5342c', 0)
    for s in S:
        for k in S:
            tubo(p, (s*.74, k*.32, 0), (s*.74, k*.32, .69), .016)
    vivos = ('#e2453a', '#3b83cf', '#f2c230', '#5bb055', '#e86aa4', '#8a55b4')
    m = 8 if p.sencilla else 16
    for i in range(5):
        x, f = -.66+i*.33, -.18
        c = ('#b98452', '#e8dcc4', '#e79ab8', '#8c98a8', '#caa468')[i]
        p.torno(T_, (x, f, .72), [(0, 0), (.09, .02), (.11, .1), (.085, .18), (.05, .21)], m, color=c)
        p.torno(T_, (x, f+.01, .92), [(0, 0), (.06, .02), (.08, .08), (.062, .14), (0, .16)], m, color=c)
        if not p.sencilla:
            for s in S:
                p.torno(T_, (x+s*.06, f, 1.04), [(0, 0), (.03, .015), (.03, .035), (0, .05)], 8, color=c)
                p.tubo(T_, [(x+s*.09, f+.02, .88), (x+s*.13, f+.07, .82)], .032, 8, color=c)
                p.tubo(T_, [(x+s*.05, f+.07, .76), (x+s*.07, f+.17, .75)], .036, 8, color=c)
                box(p, L_, x+s*.026, f+.082, 1.01, .014, .01, .014, NEGRO, 0)
            p.torno(T_, (x, f+.07, .955), [(0, 0), (.03, .01), (.024, .03), (0, .036)], 8, color='#f1e6d2')
    for i in range(6):
        x, f, c = -.68+i*.27, .22, vivos[i]
        box(p, E_, x, f, .775, .2, .1, .05, c, 0 if p.sencilla else .012)
        box(p, V, x-.01, f, .815, .1, .085, .035, '#6f8fa4', 0 if p.sencilla else .01)
        if not p.sencilla:
            for s in S:
                for k in S:
                    p.mover(x+s*.06, f+k*.052, .75, giro=0)
                    disc(p, L_, 0, -.006, 0, .022, .012, SOMBRA, 10)
                    p.mover()
    tubo(p, (-.8, -.36, .7), (-.8, -.36, 2.1), .014)
    for i in range(9):
        g = i*2.4
        x, f, z = -.8+.26*cos(g)*(1-.05*i), -.36+.26*sin(g)*(1-.05*i), 2.15+.11*i
        p.torno(E_, (x, f, z), [(0, 0), (.022, .012), (.062, .045), (.1, .09), (.12, .15), (.118, .2), (.09, .25), (.048, .278), (0, .286)], m, color=vivos[i % 6])
        if not p.sencilla:
            p.tubo(L_, [(x, f, z), (-.8, -.36, 1.95)], .003, 3, color='#e8e4da')
    tubo(p, (.8, -.36, .7), (.8, -.36, 1.95), .014)
    for i in range(8):
        g = i*2.1
        p.torno(E_, (.8+.13*cos(g), -.36+.13*sin(g), 1.12+.1*i), [(0, 0), (.05, .014), (.087, .05), (.1, .1), (.087, .15), (.05, .186), (0, .2)], m, color=vivos[(i*5) % 6])
    cartel(p, 0, .42, .5, (('JUGUETE A 8.000', .12),), CARTEL[0], 1.3, .2)


def maletas(p):
    """Maletas y morrales en gradas, del más grande al más chico."""
    tonos = ('#23262e', '#a8322c', '#2a5c94', '#d9a02c', '#54476e', '#3f7a62')
    for i in range(4):
        w, h = .5-.055*i, .74-.09*i
        x, c = -.88+i*.55, tonos[i]
        p.caja(E_, (x, 0, .06+h/2), (w, .28-.02*i, h), color=c, bisel=.045)
        if p.sencilla:
            continue
        for j in range(5):
            box(p, E_, x+(j-2)*w*.17, (.28-.02*i)/2+.004, .06+h/2, .02, .012, h*.82, c, .004)
        for s in S:
            p.torno(L_, (x+s*w*.38, 0, 0), [(.02, 0), (.035, .02), (.035, .045), (.02, .06)], 10, color=SOMBRA)
            tubo(p, (x+s*w*.2, -.08, .06+h), (x+s*w*.2, -.08, .06+h+.28), .009)
        box(p, L_, x, -.08, .06+h+.29, w*.5, .03, .03, SOMBRA, .008)
    box(p, L_, .1, -.52, .42, 2.3, .4, .84, '#a98257', 0 if p.sencilla else .01)
    for i in range(5):
        x, c = -.85+i*.47, tonos[(i*5+1) % 6]
        p.caja(T_, (x, -.5, .84+.22), (.32, .2, .44), color=c, bisel=.05)
        if p.sencilla:
            continue
        p.caja(T_, (x, -.385, .84+.15), (.25, .07, .22), color=tonos[(i*5+2) % 6], bisel=.025)
        box(p, L_, x, -.348, .84+.25, .2, .006, .01, '#d9d4c4', 0)
        p.tubo(T_, [(x-.05, -.5, 1.28), (x, -.5, 1.34), (x+.05, -.5, 1.28)], .01, 6, color=SOMBRA)
    cartel(p, .1, -.7, 1.62, (('MORRALES Y MALETAS', .14),), CARTEL[1], 1.7, .24, dos=True)
    for s in S:
        tubo(p, (.1+s*.8, -.71, .8), (.1+s*.8, -.71, 1.72), .012)


def bafle(p):
    """Bafle con el micrófono encima: de aquí sale la oferta."""
    box(p, 'madera', 0, 0, .42, .42, .36, .84, '#1e1f24', 0 if p.sencilla else .015)
    m = 10 if p.sencilla else 24
    for z, r in ((.27, .165), (.62, .1)):
        p.torno(L_, (0, .185, z), [(r, 0), (r, .012), (r*.86, .014), (r*.4, -.03), (0, -.022)], m, cabeceo=90, color='#3a3c44')
        if not p.sencilla:
            p.torno(L_, (0, .17, z), [(r*.3, 0), (r*.2, .018), (0, .024)], 14, cabeceo=90, color='#8d9096')
    if not p.sencilla:
        for i in range(4):
            box(p, I, (.17 if i % 2 else -.17), .182, .06 if i < 2 else .78, .05, .012, .05, '#8d9096', .006)
        p.tubo(L_, [(.05, 0, .85), (.12, .04, .88), (.19, .05, .87)], .017, 8, color='#14151a')
        p.torno(I, (.04, 0, .82), [(0, 0), (.026, .01), (.032, .035), (.02, .055), (0, .06)], 10, color='#9b9da3')
        p.tubo(L_, [(.19, .05, .87), (.27, .1, .6), (.3, .16, .2), (.34, .3, .02), (.6, .42, .015)], .006, 5, color='#14151a')


PARTS = dict(mariposa=mariposa, toldo=toldo, toldo_tenis=toldo_tenis, toldo_hogar=toldo_hogar, perchero=perchero, ropa=ropa, maniquies=maniquies, gorras=gorras, zorra=zorra, poste=poste, juguetes=juguetes, maletas=maletas, bafle=bafle)
