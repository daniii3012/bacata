"""Basílica de Lourdes: torre central que pasa de cuadrada a ocho lados, dos portadas menores, naves de teja y girola con capillas.

El origen está en el centro del frente, a nivel del piso de la iglesia. `f` negativo va hacia el altar.
"""
from gotico import *
from cantera import hoja
from sitio import T

NAME, PREFIX, PITCH = 'lourdes', 'lou_', (30, 40)
PISO = -1.7
SILLAR = ('#ecd6a4', '#e2c184', '#dcb377', '#e6cc94', '#d3a263', '#f3e6c6', '#e2d0a8', '#e8d2a0', '#ead8b2', '#dbc08a', '#efdcb0')
LISA = ('#ead7ac', '#e4cfa0', '#efdfb8', '#e7d2a6')
MOLD, LLUVIA, JUNTA, REVOQUE, SOMBRA = '#e3cd9d', '#7a705e', '#9c8359', '#ecdcb8', '#231d20'
CAOBA, TEJA = '#8a4a2c', '#ffe2bd'
# Centro de la torre, muros de las naves, ejes de los apoyos y cabecera.
TC, MURO, ALTO_X = -5.3, 11.9, 5.75
EJES = (-11.6, -18.6, -25.6, -32.6, -39.6)
G0 = EJES[-1]
GIROLA = ((MURO, G0), (4.0, G0-8.8), (4.0, G0-15.4), (2.0, G0-17.6))
ABSIDE = ((ALTO_X, G0), (2.5, G0-3.4))
ALA, CORTE = (8.5, -3.6), 11.0


# ------------------------------------------------------------------ muros y molduras
def piedra(p, x0, x1, z0, z1, f=0., vanos=(), filo=None, semilla=0, corte=CORTE):
    """Sillar dorado de tonos mezclados hasta `corte`; de ahí para arriba, piedra lisa de piezas grandes."""
    q, filas = 2.3 if p.sencilla else 1, []
    for a, b, tonos, alto, largo in ((z0, min(z1, corte), SILLAR, .5, .95), (max(z0, corte), z1, LISA, .7, 1.7)):
        if b-a > .02:
            n = max(1, round((b-a)/(alto*q)))
            filas += [(a+(b-a)*i/n, a+(b-a)*(i+1)/n, tonos, largo*q) for i in range(n)]
    hiladas(p, x0, x1, filas, f, vanos, filo, K, semilla, .009)
    if not p.sencilla:
        hiladas(p, x0, x1, [(z0, z1, JUNTA, 60)], f-.035, vanos, filo, K, semilla, 0, trama=0)


def revoque(p, x0, x1, z0, z1, f=0., vanos=(), filo=None):
    hiladas(p, x0, x1, [(z0, z1, REVOQUE, 60)], f, vanos, filo, E_, junta=0, trama=.8)


def faja(p, planta, z, alto, sale, cerrada=False, c=MOLD):
    """Moldura corrida con su lomo oscuro de lluvia."""
    corrida(p, planta, [(-.04, z), (.18*sale, z), (.26*sale, z+.2*alto), (.62*sale, z+.42*alto), (.66*sale, z+.54*alto), (sale, z+.68*alto), (sale, z+.9*alto), (-.04, z+.92*alto)], c, K, cerrada=cerrada,
            basta=[(-.04, z), (.2*sale, z), (sale, z+.68*alto), (sale, z+.9*alto), (-.04, z+.92*alto)])
    corrida(p, planta, [(-.04, z+.89*alto), (sale+.02, z+.89*alto), (sale+.02, z+.97*alto), (-.04, z+1.35*alto)], LLUVIA, K, cerrada=cerrada)


def separa(planta, d, cerrada=False):
    """La misma planta corrida `d` metros hacia afuera, con las esquinas en inglete."""
    q = list(planta)+([planta[0]] if cerrada else [])
    nor = [(-(b[1]-a[1])/hypot(b[0]-a[0], b[1]-a[1]), (b[0]-a[0])/hypot(b[0]-a[0], b[1]-a[1])) for a, b in lados(q)]
    out = []
    for i, (x, f) in enumerate(q):
        u, v = (nor[i-1], nor[i % len(nor)]) if cerrada else (nor[max(0, i-1)], nor[min(len(nor)-1, i)])
        k = 1+u[0]*v[0]+u[1]*v[1]
        out.append((x+(u[0]+v[0])/k*d, f+(u[1]+v[1])/k*d))
    return out


def pie(p, planta, cerrada=False):
    """Zócalo de sillares anchos con su bisel."""
    for i, (a, b) in enumerate(lados(separa(planta, .16, cerrada))):
        with cara(p, a, b) as L:
            n = 1 if p.sencilla else 4
            hiladas(p, 0, L, [(PISO+(.64-PISO)*j/n, PISO+(.64-PISO)*(j+1)/n, ('#d9c08c', '#cfb47e', '#dfc997', '#c9ad76'), 1.25) for j in range(n)], 0, (), None, K, i, .01)
            if not p.sencilla:
                hiladas(p, 0, L, [(PISO, .64, JUNTA, 60)], -.04, (), None, K, i, 0, trama=0)
    corrida(p, planta, [(-.04, .6), (.17, .62), (.12, .72), (.14, .8), (.02, .96), (-.04, .96)], '#d9c08c', K, cerrada=cerrada, basta=[(-.04, .6), (.17, .64), (-.04, .96)])


def cordon(p, pts, perfil, f=0., c=MOLD, m=K):
    """Moldura tendida sobre una curva del muro (x, z), de izquierda a derecha. `perfil` son pares (hacia afuera de la curva, salida)."""
    filas = []
    for i, (x, z) in enumerate(pts):
        a, b = pts[max(0, i-1)], pts[min(len(pts)-1, i+1)]
        l = hypot(b[0]-a[0], b[1]-a[1])
        n = (-(b[1]-a[1])/l, (b[0]-a[0])/l)
        filas.append([(x+n[0]*t, f+d, z+n[1]*t) for t, d in perfil])
    sweep(p, filas, c, (), m, 34)


def bezier(q, n):
    return [tuple(sum(k*a[j] for k, a in zip(((1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3), q)) for j in (0, 1)) for t in (i/n for i in range(n+1))]


def espejo(izq, x=0.):
    """Curva completa a partir de la mitad (separación del eje, z), del pie a la punta."""
    return [(x-u, v) for u, v in izq]+[(x+u, v) for u, v in izq[-2::-1]]


def ciego(p, w, f=0., hondo=.1, c='#dcc692'):
    """Lanceta tapiada: fondo hundido con su bocel."""
    lleno(p, w, f-hondo, c, K, 5)
    arquivolta(p, w, [(0, -hondo), (0, .015), (.05, .035), (.1, .0)], MOLD, K, f, 5)


CRUZ_ = [(-.06, 0), (.06, 0), (.06, .34), (.26, .34), (.26, .46), (.06, .46), (.06, .74), (-.06, .74), (-.06, .46), (-.26, .46), (-.26, .34), (-.06, .34)]


def cruz(p, x, f, z, k=1., c=MOLD):
    """Cruz de brazos trebolados sobre su botón."""
    p.torno(K, (x, f, z), [(.16*k, 0), (.1*k, .08*k), (.17*k, .2*k), (.07*k, .34*k)], 8, color=c)
    p.placa(K, (x, f-.05*k, z+.3*k), [(u*k, v*k) for u, v in CRUZ_], .1*k, bisel=0, color=c)
    if not p.sencilla:
        for u, v in ((0, .78), (-.3, .4), (.3, .4)):
            p.torno(K, (x+u*k, f-.06*k, z+(.3+v)*k), [(.11*k, 0), (.11*k, .12*k)], 8, cabeceo=90, color=c)


def copete(p, x, z, w, h, f, hondo=.34, vano=None, ganchos=6, remate=.34, espalda=False, cruz_=0.):
    """Gablete que baja a sus apoyos: paño, cornisa inclinada de una pieza con sus hojas y remate en la punta."""
    a, l = w/2, hypot(w/2, h)
    n, g = (h/l, a/l), f+hondo
    filo = lambda v: (x-a*(1-(v-z)/h), x+a*(1-(v-z)/h))
    piedra(p, x-a, x+a, z, z+h, g, [vano] if vano else (), filo, 5)
    if espalda:
        with en(p, x, f, 0, giro=180):
            hiladas(p, -a, a, [(z+h*i/4, z+h*(i+1)/4, REVOQUE, 40) for i in range(4)], 0, (), lambda v: (-a*(1-(v-z)/h), a*(1-(v-z)/h)), K, junta=0)
    e = remate
    # La cornisa va de un apoyo al otro pasando por la punta: así no quedan juntas abiertas arriba.
    P = lambda s, t, u: (x+s*(a*(1-t)+n[0]*u), z+h*t+n[1]*u)
    k = h/a
    punta = lambda u: (x, z+h+u*l/a)
    perfil = [(-.5*e, g-.02), (-.5*e, g+.07), (-.1*e, g+.13), (.3*e, g+.13), (.42*e, g+.2), (.72*e, g+.2), (.72*e, f-.04), (-.5*e, f-.04)]
    filas = []
    for q in (0, 1, 2):
        filas.append([((punta(u)[0], d, punta(u)[1]) if q == 1 else (P(-1 if q == 0 else 1, 0, u)[0], d, P(-1 if q == 0 else 1, 0, u)[1])) for u, d in perfil])
    sweep(p, filas, MOLD, (), K, 20)
    for s in S:
        # Apoyo de cada pata.
        q = P(s, 0, .1*e)
        box(p, K, q[0], (f+g)/2+.04, q[1]-.09, e*1.5, hondo+.3, .24, MOLD, 0 if p.sencilla else .02)
        if not p.sencilla:
            for i in range(ganchos):
                u, v = P(s, (i+.7)/(ganchos+.4), .7*e)
                gancho(p, u, g-hondo*.35, v, (s*n[0], n[1]), e*2.6, MOLD)
    if cruz_:
        cruz(p, x, g-hondo*.4, punta(.5*e)[1], cruz_)
    else:
        floron(p, x, g-hondo*.4, punta(.5*e)[1], e*2.4, MOLD)


# ------------------------------------------------------------------ portadas y ventanas
def roseta_madera(p, x, z, r, f):
    """Rueda calada de la madera sobre la puerta: ojos en corona alrededor de una estrella de vidrio."""
    p.torno(V, (x, f+.01, z), [(r, 0), (r, .015)], 24, cabeceo=90, color='#7f93b6')
    aro(p, x, z, r, [(-.03, 0), (-.03, .06), (.05, .08), (.1, .03), (.1, 0)], CAOBA, M, f, 24)
    if p.sencilla:
        return
    n = 10
    for i in range(n):
        a = 2*pi*(i+.5)/n
        aro(p, x+r*.76*cos(a), z+r*.76*sin(a), r*.15, [(-.01, .01), (-.01, .05), (.05, .05), (.05, .01)], CAOBA, M, f, 8)
        p.tubo(M, [(x+r*.24*cos(a), f+.04, z+r*.24*sin(a)), (x+r*.58*cos(a), f+.04, z+r*.58*sin(a))], .022, 4, color=CAOBA)
    aro(p, x, z, r*.58, [(-.02, .01), (-.02, .06), (.03, .06), (.03, .01)], CAOBA, M, f, 20)
    aro(p, x, z, r*.2, [(-.02, .01), (-.02, .07), (.04, .07), (.04, .01)], CAOBA, M, f, 12)


def ordenes(p, w, n, paso, hondo, f=0., jamba=True):
    """Arquivoltas abocinadas: cada orden es un bocel y un filete, un paso más adentro que el anterior."""
    e, d = paso, hondo/n
    perfil = [(n*e+.1, -.03), (n*e+.1, .09), (n*e+.02, .13), (n*e-.02, .02)]
    for k in range(n):
        t, y = (n-k)*e, -d*k
        perfil += [(t-e*.12, y+.02), (t-e*.34, y+.05), (t-e*.56, y+.02), (t-e*.62, y-d*.35), (t-e*.92, y-d*.4), (t-e*.98, y-d)]
    if p.sencilla:
        perfil = [(n*e+.1, -.03), (n*e+.1, .1)]+[q for k in range(n) for q in (((n-k)*e, -d*k), ((n-k)*e-e*.9, -d*k-.02))][::1]+[(0, -hondo)]
    perfil += [(0, -hondo-.12), (n*e+.1, -hondo-.12)]
    arquivolta(p, w, perfil, MOLD, K, f, 12, jamba)
    # Capiteles pequeños donde arranca el arco, uno por orden.
    if jamba and not p.sencilla:
        for s in S:
            for k in range(n):
                t, y = (n-k)*e-e*.34, -d*k
                x = w.x+s*(w.r+t)
                p.torno(K, (x, f+y-.02, w.y-.26), [(e*.3, 0), (e*.34, .03), (e*.28, .06), (e*.36, .2), (e*.52, .26), (e*.52, .32), (e*.3, .34)], 8, color='#ead6a6')


def portada(p, r, lintel, y, alza, n, paso, hondo, gab, k=1.):
    """Puerta abocinada bajo su gablete, con pilares que lo reciben, dintel y rueda de madera."""
    q = ((alza/r)**2-1)/2
    puerta, boca = Vano(0, 0, 2*r, y, q), n*paso
    ordenes(p, puerta, n, paso, hondo)
    a, z, h = gab
    for s in S:
        x = s*(a-.17)
        box(p, K, x, .2, z/2-.4, .42*k, .5, z-.2, MOLD, 0 if p.sencilla else .02)
        box(p, K, x, .24, .42, .56*k, .66, .84, '#d9c08c', 0 if p.sencilla else .03)
        if not p.sencilla:
            for t in S:
                p.torno(K, (x+t*.13*k, .47, .84), [(.09, 0), (.1, .06), (.055, .12), (.055, z-1.65), (.1, z-1.4), (.1, z-1.3)], 8, color='#ead6a6')
    # El paño del gablete sigue el borde de la última arquivolta.
    hueco = Vano(0, y, 2*(r+boca), .01, 0)
    hueco.c, hueco.R = puerta.c, puerta.R+boca
    hueco.tope = y+sqrt(hueco.R**2-hueco.c**2)
    hueco.cortes = (hueco.z, hueco.y, hueco.tope)
    hiladas(p, -a, a, [(y, z, SILLAR, .9)] if z > y+.05 else [], .4, [hueco], None, K, 3) if z > y+.05 else None
    copete(p, 0, z, 2*a, h, .06, .34, hueco, 6, .32*k, cruz_=1.5*k)
    arquivolta(p, hueco, [(-.05, .0), (-.05, .36), (.06, .47), (.14, .42), (.16, .3)], MOLD, K, 0, 12, False)
    # Dintel y tímpano de madera.
    tim = Vano(0, lintel, 2*r, y-lintel, q)
    lleno(p, tim, -hondo-.02, CAOBA, M)
    box(p, M, 0, -hondo+.02, lintel+.02, 2*r, .16, .26, '#7a3f26', 0 if p.sencilla else .02)
    roseta_madera(p, 0, y+alza*.3, r*.56, -hondo)
    box(p, K, 0, -.35, -.06, 2*(r+boca), hondo+1.0, .12, '#d9c9a4', 0)


def hoja_madera(p):
    """Hoja de la puerta, de cedro oscuro con tableros en punta. Bisagra en x = 0, cierra hacia +x."""
    w, h = 1.45, 3.72
    box(p, M, w/2, 0, h/2, w, .09, h, CAOBA, .01)
    if p.sencilla:
        return
    for s in S:
        d = s*.055
        for z, b in ((.2, .95), (1.3, 1.0)):
            box(p, M, w/2, d, z+b/2, w-.36, .04, b, '#9c5836', .015)
            box(p, M, w/2, d*1.3, z+b/2, w-.62, .04, b-.28, '#8a4a2c', .015)
        for x in (w*.31, w*.69):
            v = Vano(x, 2.5, .44, .72, .8)
            with en(p, giro=0 if s > 0 else 180):
                u = Vano(x if s > 0 else -x, 2.5, .44, .72, .8)
                lleno(p, u, .05, '#74402a', M, 5)
                arquivolta(p, u, [(0, .04), (0, .085), (.05, .085), (.06, .04)], '#a35f3b', M, n=5)
        p.tubo(I, [(w-.14, d*1.2, 1.32), (w-.14, d*2.4, 1.36), (w-.14, d*2.4, 1.62), (w-.14, d*1.2, 1.66)], .018, 5, color='#c79a45')


def lucernario(p, x, z, w, y, alza, f, n=2, sube=0., figura=True):
    """Ventana alta: abocinado, vidriera, parteluz y, con `sube`, un guardapolvo en curva y contracurva."""
    r = w/2
    v = Vano(x, z, w, y-z, ((alza/r)**2-1)/2)
    d = .38 if n > 1 else .24
    vitral(p, v, f-d-.02)
    ordenes(p, v, n, .22, d, f)
    box(p, K, x, f+.02, z-.1, w+n*.44+.3, .36, .2, MOLD, 0 if p.sencilla else .02)
    if sube:
        a = r+n*.22+.3
        izq = bezier([(a, y+.05), (a, y+.62*sube), (.2*a, y+.56*sube), (0, y+sube)], 4 if p.sencilla else 12)
        cordon(p, espejo(izq, x), [(-.1, f-.02), (-.1, f+.1), (.02, f+.2), (.1, f+.16), (.12, f-.02)])
        for s in S:
            p.torno(K, (x+s*a, f+.1, y-.28), [(.02, 0), (.12, .08), (.17, .2), (.13, .34)], 8, color=MOLD)
        floron(p, x, f+.08, y+sube-.05, .75, MOLD)
        if not p.sencilla:
            for s in S:
                for i in (5, 7, 9):
                    u, q = izq[i]
                    gancho(p, x+s*u, f+.1, q, (s*.6, .8), .8, MOLD)
    return v


# ------------------------------------------------------------------ torre: del piso a la primera cornisa
PILAR = [(3.35, 5.3), (3.35, 6.25), (5.2, 6.25), (5.2, 5.2), (6.25, 5.2), (6.25, 3.35), (5.3, 3.35)]
Z1 = 19.0


def pilar_esquina(p, z0, semilla):
    """Dos contrafuertes en ángulo: sillar hasta los once metros y lancetas ciegas de ahí para arriba."""
    for i, (a, b) in enumerate(lados(PILAR)):
        with cara(p, a, b) as L:
            w = [Vano(L/2, 12.1, L*.5, 4.9, .5)] if L > .94 else []
            piedra(p, 0, L, z0, Z1, 0, w, None, semilla*7+i)
            for v in w:
                ciego(p, v, 0, .1)
    if z0 < 0:
        pie(p, PILAR)
    if z0 < 6:
        faja(p, PILAR, 6.1, .5, .26)
    faja(p, PILAR, 10.9, .24, .1)
    faja(p, PILAR, Z1-.1, .72, .42)


def paño_torre(p, puerta):
    """Lienzo entre dos contrafuertes: ventana con guardapolvo, estrías y el gran copete del ojo."""
    vano = Vano(0, 8.6, 2.0+.88, 3.0, 0)
    q = ((2.0/1.0)**2-1)/2
    vano.c, vano.R = q, 1+q+.44
    vano.tope = vano.y+sqrt(vano.R**2-vano.c**2)
    vano.cortes = (vano.z, vano.y, vano.tope)
    boca = []
    if puerta:
        r, y, alza, abre = 1.5, 3.9, 2.6, 5*.22
        k = ((alza/r)**2-1)/2
        b = Vano(0, PISO, 2*(r+abre), y-PISO, 0)
        b.c, b.R = r*k, r*(1+k)+abre
        b.tope = y+sqrt(b.R**2-b.c**2)
        b.cortes = (b.z, b.y, b.tope)
        boca = [b]
    piedra(p, -3.36, 3.36, PISO if puerta else 9.6, 18.2, 0, [vano]+boca if puerta else [vano], None, 2)
    lucernario(p, 0, 8.6, 2.0, 11.6, 2.0, 0, 2, 5.3)
    if puerta:
        portada(p, r, 3.72, y, alza, 5, .22, 1.2, (2.86, 5.5, 4.9))
    # Estrías entre el guardapolvo y el copete.
    curva = bezier([(1.74, 11.65), (1.74, 14.9), (.35, 14.6), (0, 16.9)], 20)
    if not p.sencilla:
        tiras = []
        for i in range(-7, 8):
            x = i*.44
            piso = max([14.4]+[v+.55 for u, v in curva if u >= abs(x)-.05])
            if piso < 17.6:
                tiras.append((x, .03, (piso+17.9)/2, .1, .1, 17.9-piso))
        cajitas(p, K, tiras, '#efdfb8')


OJIVA = [(3.3, 18.0), (1.25, 19.5), (.62, 22.4), (.2, 26.0)]


def copete_ojo(p):
    """Paño calado que sube en curva desde la cornisa hasta un florón, con su ojo de vidrio."""
    izq = bezier(OJIVA, 24)
    ojo = Ojo(0, 19.85, .72)

    def filo(v):
        for (a, za), (b, zb) in zip(izq, izq[1:]):
            if v <= zb:
                u = a+(b-a)*max(0, (v-za))/(zb-za)
                return -u, u
        return -.2, .2
    n = 6 if p.sencilla else 16
    filas = [(18.0+8.0*i/n, 18.0+8.0*(i+1)/n, LISA, 40) for i in range(n)]
    hiladas(p, -3.3, 3.3, filas, .16, [ojo], filo, K, junta=0)
    with en(p, 0, -.2, 0, giro=180):
        hiladas(p, -3.3, 3.3, [f for f in filas if f[1] > 19.4], 0, [ojo], filo, K, junta=0)
    c = izq[::4] if p.sencilla else izq
    cordon(p, espejo(c), [(-.16, .14), (-.16, .24), (.0, .32), (.12, .26), (.14, -.22), (-.16, -.22)])
    aro(p, 0, ojo.z, ojo.r, [(-.02, -.22), (-.02, .2), (.08, .3), (.2, .26), (.24, .14)], MOLD, K, 0, 24)
    roseton(p, 0, ojo.z, ojo.r, .16, .2, 8)
    p.torno(K, (0, .02, 25.8), [(.2, 0), (.24, .1), (.18, .2), (.22, .7), (.42, .95), (.42, 1.05), (.2, 1.1)], 10, color=MOLD)
    floron(p, 0, .02, 26.85, .8, MOLD)
    if not p.sencilla:
        for i in range(5):
            a = 2*pi*i/5
            hoja(p, .19*cos(a), .02+.19*sin(a), 26.0, (cos(a), sin(a)), .24, .7, .22, '#ead6a6', K, False)
        for s in S:
            for i in (9, 12, 15, 18, 21):
                u, v = izq[i]
                gancho(p, s*(u+.1), .04, v, (s*.9, .4), .8, MOLD)


def torre(p):
    """Cuerpo cuadrado, de la puerta mayor a la primera cornisa."""
    # Machón escalonado que lo une con las portadas menores, y el muro que asoma entre los dos.
    for s in S:
        with cara(p, *(((5.3, -1.9), (5.3, -3.2)) if s > 0 else ((-5.3, -3.2), (-5.3, -1.9)))) as L:
            piedra(p, 0, L, PISO, 9.7)
        q = [(5.2, -3.1), (6.2, -3.1), (6.2, -4.6)] if s > 0 else [(-6.2, -4.6), (-6.2, -3.1), (-5.2, -3.1)]
        for i, (a, b) in enumerate(lados(q)):
            with cara(p, a, b) as L:
                piedra(p, 0, L, PISO, 13.6, 0, (), None, i, 9.9)
        pie(p, q)
        for z, h, d in ((6.1, .5, .22), (9.7, .34, .14), (13.3, .5, .2)):
            faja(p, q, z, h, d)
        p.malla(K, [(s*5.2, -3.1, 13.75), (s*6.2, -3.1, 13.75), (s*6.2, -4.6, 13.75), (s*5.2, -4.6, 13.75)], [(0, 1, 2, 3)], color=LLUVIA)
        hacia(p, s*5.7, 0, 99)
    with en(p, 0, TC):
        for i in range(4):
            with en(p, giro=90*i):
                pilar_esquina(p, PISO if i in (0, 3) else 9.6, i)
                with en(p, 0, 5.3):
                    if i != 2:
                        paño_torre(p, i == 0)
                    else:
                        piedra(p, -3.36, 3.36, 16.8, 18.2)
                    copete_ojo(p)
                # Vierteaguas entre el cuerpo cuadrado y el de ocho lados.
                p.malla(K, [(-5.3, 5.3, 19.2), (5.3, 5.3, 19.2), (2.4, 4.0, 20.3), (-2.4, 4.0, 20.3)], [(0, 1, 2, 3)], color=LLUVIA)
                hacia(p, 0, 30, 60)
                p.malla(K, [(x, f, 19.62) for x, f in PILAR], [tuple(range(7))], color=LLUVIA)
                hacia(p, 4, 4, 99)


# ------------------------------------------------------------------ campanario
OCHO = [(-2.4, 4.1), (2.4, 4.1), (4.1, 2.4), (4.1, -2.4), (2.4, -4.1), (-2.4, -4.1), (-4.1, -2.4), (-4.1, 2.4)]


def calada(p, L, z, h, n, f=0., g=.16, c=MOLD, cruces=False):
    """Baranda de arquitos en punta, con su cinta de cuadrifolios arriba. Se ve por los dos lados."""
    w, zb = L/n, h*.18 if cruces else 0
    v = [Vano(w*(i+.5), z+.14, w*.66, h*.56 if cruces else h*.6, .5) for i in range(n)]
    ojos = [Ojo(w*(i+.5), z+h-.16-zb/2, min(zb*.42, w*.34)) for i in range(n)] if cruces else []
    box(p, K, L/2, f, z+.07, L, g+.1, .14, c, 0)
    box(p, K, L/2, f, z+h-.06, L, g+.14, .14, c, 0 if p.sencilla else .02)
    for giro in (0, 180):
        with en(p, L/2, f, 0, giro=giro):
            u = [Vano(q.x-L/2, q.z, 2*q.r, q.h, q.q) for q in v]
            o = [Ojo(q.x-L/2, q.z, q.r) for q in ojos]
            hiladas(p, -L/2, L/2, [(z+.14, z+h-.12, c, 60)], g/2, u+o, None, K, junta=0)
    if p.sencilla:
        return
    for q in v:
        arquivolta(p, q, [(0, -g/2), (0, g/2), (.012, g/2), (.012, -g/2)], c, K, f, 4)
    for q in ojos:
        aro(p, q.x, q.z, q.r, [(-.01, -g/2), (-.01, g/2+.03), (.04, g/2+.03), (.04, -g/2)], c, K, f, 12)
        for a in (0, pi/2):
            box(p, K, q.x, f, q.z, q.r*1.9, g*.6, .06, c, 0, ladeo=degrees(a)+45)
    if cruces:
        for i in range(n):
            p.placa(K, (w*(i+.5), f-.05, z+h), [(-.05, 0), (.05, 0), (.05, .14), (.15, .14), (.15, .24), (.05, .24), (.05, .38), (-.05, .38), (-.05, .24), (-.15, .24), (-.15, .14), (-.05, .14)], .1, bisel=0, color=c)


def reloj(p, x, z, r, f):
    p.torno(L_, (x, f, z), [(r, 0), (r, .08)], 28, cabeceo=90, color='#f4efe2')
    aro(p, x, z, r, [(-.04, 0), (-.04, .14), (.08, .2), (.16, .1), (.16, 0)], MOLD, K, f, 28)
    for h in range(12):
        g = pi*h/6
        box(p, I, x+r*.8*sin(g), f+.09, z+r*.8*cos(g), .05, .02, r*(.24 if h % 3 == 0 else .16), '#2b2624', 0, ladeo=degrees(g))
    for g, l, e in ((305, .5, .07), (60, .74, .05)):
        t = g*pi/180
        box(p, I, x+r*l*.42*sin(t), f+.105, z+r*l*.42*cos(t), e, .02, r*l, '#2b2624', 0, ladeo=g)


def cara_campanas(p):
    """Dos vanos gemelos con parteluz y cuadrifolio, calados de lado a lado. Marco: centro de la cara, `f` = 0 en el muro."""
    zs, y = 20.7, 27.5
    grandes = [Vano(s*1.17, zs, 1.86, y-zs, .8) for s in S]
    piedra(p, -2.4, 2.4, 19.6, 30.9, 0, grandes, None, 4)
    with en(p, 0, -.62, 0, giro=180):
        hiladas(p, -2.4, 2.4, [(19.6, 30.9, '#cdb789', 60)], 0, [Vano(-w.x, zs, 1.86, y-zs, .8) for w in grandes], None, K, junta=0)
    for w in grandes:
        arquivolta(p, w, [(0, -.62), (0, .02), (.06, .09), (.12, .03), (.17, .03), (.2, .12), (.28, .12), (.3, 0)], MOLD, K, 0, 10)
        dos, ojo = [Vano(w.x+t*.45, zs, .74, 26.4-zs, .7) for t in S], Ojo(w.x, 28.0, .33)
        filo = lambda v, w=w: (w.x-max(.02, w.medio(v)), w.x+max(.02, w.medio(v)))
        for giro, q in ((0, -.24), (180, .4)):
            with en(p, 0, 0, 0, giro=giro):
                m = 1 if not giro else -1
                hiladas(p, -9, 9, [(26.4, w.tope-.01, LISA[0], 60)], q, [Vano(m*v.x, 26.39, .74, .02, .7) for v in dos]+[Ojo(m*ojo.x, ojo.z, ojo.r)], (lambda v, w=w, m=m: (m*w.x-max(.02, w.medio(v)), m*w.x+max(.02, w.medio(v)))), K, junta=0)
        for x in (w.x-.86, w.x, w.x+.86):
            p.torno(K, (x, -.32, zs), [(.13, 0), (.14, .1), (.075, .22), (.075, 5.3), (.1, 5.36), (.08, 5.42), (.13, 5.62), (.15, 5.7)], 6 if p.sencilla else 10, color=MOLD)
        if p.sencilla:
            continue
        for v in dos:
            arquivolta(p, Vano(v.x, 26.4, .74, .01, .7), [(0, -.16), (0, .03), (.05, .03), (.06, 0)], MOLD, K, -.24, 6, False)
        aro(p, ojo.x, ojo.z, ojo.r, [(-.02, -.16), (-.02, .03), (.06, .05), (.08, 0)], MOLD, K, -.24, 16)
        for i in range(4):
            a = pi/2*i+pi/4
            p.placa(K, (ojo.x+.25*cos(a), -.38, ojo.z+.25*sin(a)), [(.12*cos(a+q), .12*sin(a+q)) for q in (0, 2.3, -2.3)], .1, bisel=0, color=MOLD)
    with en(p, -2.2, -.1, 0):
        calada(p, 4.4, zs, 1.75, 8, 0, .14)
    box(p, K, 0, -.2, zs-.06, 4.7, .9, .18, MOLD, 0)


def chaflan(p, L):
    """Cara menor del campanario: lancetas ciegas en dos alturas."""
    w = [Vano(L/2, 20.8, 1.1, 7.2, .7)]
    piedra(p, 0, L, 19.6, 30.9, 0, w, None, 6)
    ciego(p, w[0], 0, .22, '#cdb582')
    if not p.sencilla:
        p.torno(K, (L/2, -.12, 20.8), [(.1, 0), (.1, .12), (.055, .2), (.055, 6.6), (.1, 6.8)], 8, color=MOLD)


def campanario(p):
    """Cuerpo de ocho lados con sus relojes, la gran cornisa y la baranda de arriba. Las agujas van aparte."""
    fino = not p.sencilla
    with en(p, 0, TC):
        q = OCHO+[OCHO[0]]
        for i, (a, b) in enumerate(lados(q)):
            with cara(p, a, b) as L:
                if i % 2 == 0:
                    with en(p, L/2):
                        cara_campanas(p)
                else:
                    chaflan(p, L)
                # Columnilla de la arista.
                p.torno(K, (0, .02, 19.6), [(.22, 0), (.24, .12), (.14, .3), (.14, 8.6), (.18, 8.7), (.15, 8.8), (.27, 9.2), (.27, 9.3), (.16, 9.4), (.16, 11.3)], 6 if p.sencilla else 10, color=MOLD)
                # Friso: arquillos, hojas y rueda de reloj.
                hiladas(p, 0, L, [(30.9, 34.9, LISA, 60)], 0, m=K, junta=0)
                arquillos(p, L, 31.0, 1.25, .8, 0, .16, '#ead6a6')
                if i % 2 == 0:
                    reloj(p, L/2, 31.75, .74, .2)
                if fino:
                    n = round(L/.6)
                    for j in range(n):
                        x = L*(j+.5)/n
                        aro(p, x, 33.35, .17, [(-.03, .1), (-.03, .24), (.05, .24), (.05, .1)], '#ead6a6', K, 0, 8)
                    n = round(L/.3)
                    cajitas(p, K, [(L*(j+.5)/n, .42, 33.86, .15, .34, .22) for j in range(n)], MOLD)
        corrida(p, OCHO, [(-.04, 32.3), (.2, 32.3), (.34, 32.5), (.34, 32.62), (.2, 32.72), (.12, 32.8), (.12, 33.62), (.24, 33.7), (.3, 34.0), (.62, 34.08), (.74, 34.3), (.8, 34.36), (.8, 34.62), (-.04, 34.66)], MOLD, K, cerrada=True,
                basta=[(-.04, 32.3), (.3, 32.5), (.12, 32.8), (.12, 33.6), (.8, 34.3), (.8, 34.62), (-.04, 34.66)])
        corrida(p, OCHO, [(-.04, 34.6), (.84, 34.6), (.84, 34.72), (.5, 34.95), (-.3, 35.0)], LLUVIA, K, cerrada=True)
        p.malla(K, [(x*.98, f*.98, 34.95) for x, f in OCHO], [tuple(range(8))], color=LLUVIA)
        hacia(p, 0, 0, 99)
        p.malla(M, [(x*.9, f*.9, 19.7) for x, f in OCHO], [tuple(range(8))], color='#6b5138')
        hacia(p, 0, 0, 99)
        p.malla(M, [(x*.9, f*.9, 30.4) for x, f in OCHO], [tuple(range(8))], color='#4a3726')
        hacia(p, 0, 0, 0)
        for i in range(4):
            with en(p, giro=90*i):
                with en(p, -2.5, 4.05, 34.95):
                    calada(p, 5.0, 0, 3.7, 7, 0, .2, MOLD, True)
                box(p, K, 0, 4.05, 35.0, 5.2, .5, .2, MOLD, 0)
        # Campanas y su viga.
        for x, r, z in ((-1.15, .62, 24.2), (1.15, .5, 24.6), (0, .4, 26.4)):
            p.torno('esmalte', (x, 0, z), [(r, 0), (r*.92, .1*r), (r*.72, .5*r), (r*.6, 1.2*r), (r*.44, 1.55*r), (.05, 1.75*r)], 10 if p.sencilla else 18, color='#8a7348')
            if fino:
                p.tubo(I, [(x, 0, z+r*1.7), (x, 0, z+r*1.7+.4)], .06, 6, color='#4a4238')
        for z, w in ((25.75, .22), (27.5, .2)):
            box(p, M, 0, 0, z, 7.4, .24, w, '#6b4630', 0)


def pinaculo(p):
    """Aguja de 7,3 m sobre un dado de metro y medio: lanceta en cada cara, gabletes que caen en las columnillas, hojas y florón."""
    fino, a = not p.sencilla, .72
    pl = [(-a, a), (a, a), (a, -a), (-a, -a)]
    corrida(p, pl, [(-.05, -.02), (.12, -.02), (.12, .14), (.05, .24), (-.05, .26)], MOLD, K, cerrada=True)
    for i in range(4):
        with en(p, giro=90*i):
            w = Vano(0, .5, .62, 1.75, .8)
            copa = lambda v: (-a*min(1, (4.35-v)/1.55), a*min(1, (4.35-v)/1.55))
            hiladas(p, -a, a, [(.1, 1.4, LISA, 9), (1.4, 2.8, LISA, 9), (2.8, 4.3, LISA, 9)], a, [w], copa, K, i, 0)
            lleno(p, w, a-.12, '#cdb582', K, 5)
            if fino:
                arquivolta(p, w, [(0, -.12), (0, .02), (.05, .05), (.1, .0)], MOLD, K, a, 5)
            cordon(p, [(-a-.04, 2.76), (0, 4.42), (a+.04, 2.76)], [(-.05, a-.03), (-.05, a+.07), (.1, a+.09), (.12, a-.12), (-.05, a-.12)])
            if fino:
                for s in S:
                    for t in (.3, .66):
                        gancho(p, s*(a+.08)*(1-t), a, 2.76+1.66*t+.1, (s*.8, .6), .6, MOLD)
                floron(p, 0, a, 4.45, .42, MOLD)
            p.torno(K, (a-.02, a-.02, .22), [(.11, 0), (.12, .06), (.07, .12), (.07, 2.2), (.12, 2.45), (.13, 2.56)], 6 if p.sencilla else 8, color=MOLD)
    e, z0, z1 = .6, 3.1, 6.75
    sweep(p, [[(k*x, k*y, v) for x, y in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for k, v in ((e, z0), (.07, z1))], LISA[0], (), K)
    if fino:
        for s in S:
            for t in S:
                for i in range(6):
                    k = e+(.07-e)*(i+1.4)/7.6
                    gancho(p, s*k, t*k, z0+(z1-z0)*(i+1.4)/7.6, (s*.75, .35), 1.05-.07*i, MOLD)
        for i in range(6):
            q = (i+1.4)/7.6
            k = e+(.07-e)*q
            cajitas(p, K, [(0, s*(k+.03), z0+(z1-z0)*q+.1, .13, .12, .16) for s in S]+[(s*(k+.03), 0, z0+(z1-z0)*q+.1, .12, .13, .16) for s in S], MOLD)
    floron(p, 0, 0, z1-.12, .8, MOLD)


def pedestal(p):
    """Dado alto con lancetas donde se paran las agujas de atrás."""
    a = .86
    pl = [(-a, a), (a, a), (a, -a), (-a, -a)]
    for i in range(4):
        with en(p, giro=90*i):
            w = Vano(0, .7, .8, 2.3, .7)
            piedra(p, -a, a, 0, 4.3, a, [w], None, i, -9)
            ciego(p, w, a, .12, '#cdb582')
    corrida(p, pl, [(-.04, 3.9), (.06, 3.92), (.14, 4.1), (.2, 4.18), (.2, 4.32), (-.4, 4.42)], MOLD, K, cerrada=True)


# ------------------------------------------------------------------ portadas menores y machones de las puntas
def ala(p):
    """Frente de una nave lateral: puerta, nicho con su cruz y gablete empinado. Origen al centro de la puerta."""
    a, fino = 2.45, not p.sencilla
    r, y, alza, abre = 1.15, 3.1, 2.1, 4*.2
    q = ((alza/r)**2-1)/2
    b = Vano(0, PISO, 2*(r+abre), y-PISO, 0)
    b.c, b.R = r*q, r*(1+q)+abre
    b.tope = y+sqrt(b.R**2-b.c**2)
    b.cortes = (b.z, b.y, b.tope)
    n = Vano(0, 7.2, 1.9, 2.75, .75)
    piedra(p, -a, a, PISO, 11.6, 0, [b, n], None, 9, 10.4)
    portada(p, r, 2.86, y, alza, 4, .2, .95, (2.1, 4.75, 3.7), .8)
    lleno(p, n, -.5, LISA[1], K, 8)
    ordenes(p, Vano(0, 7.2, 1.9, 2.75, .75), 1, .24, .48, 0)
    cordon(p, Vano(0, 9.95, 2.4, .01, .75).borde(.12, 8, False), [(-.04, -.02), (-.04, .14), (.06, .2), (.12, .12), (.12, -.02)])
    # Cruz en su aro, dentro del nicho.
    aro(p, 0, 9.6, .36, [(-.05, -.02), (-.05, .06), (.05, .06), (.05, -.02)], MOLD, K, -.5, 16)
    box(p, K, 0, -.46, 9.6, .1, .08, 1.0, MOLD, 0)
    box(p, K, 0, -.46, 9.6, .72, .08, .1, MOLD, 0)
    pie(p, [(-a, 0), (-r-abre-.3, 0)])
    pie(p, [(r+abre+.3, 0), (a, 0)])
    for u, v in ((-a, -1.62), (1.62, a)):
        faja(p, [(u, 0), (v, 0)], 6.1, .5, .22)
        faja(p, [(u, 0), (min(v, u+.95) if u < 0 else v, 0)] if u < 0 else [(v-.95, 0), (v, 0)], 9.7, .34, .16)
    ojo = Ojo(0, 13.6, .3)
    copete(p, 0, 11.6, 2*a, 5.0, -.62, .66, ojo, 8, .3, True)
    p.torno(L_, (0, -.05, 13.6), [(.3, 0), (.3, .02)], 14, cabeceo=90, color=SOMBRA)
    aro(p, 0, 13.6, .3, [(-.02, -.1), (-.02, .06), (.06, .12), (.12, .04)], MOLD, K, .04, 16)
    if fino:
        for s in S:
            p.placa(K, (s*1.05, .05, 12.5), [(-.34, -.3), (.34, -.3), (0, .42)] if s > 0 else [(-.34, -.3), (.34, -.3), (0, .42)], .05, bisel=.01, color='#efdfb8')
        p.placa(K, (0, .05, 14.75), [(-.24, -.3), (.24, -.3), (0, .34)], .05, bisel=.01, color='#efdfb8')


CRUCETA = [(-1.42, -.8), (-1.42, .8), (-1.1, .8), (-1.1, 1.1), (-.8, 1.1), (-.8, 1.42), (.8, 1.42), (.8, 1.1), (1.1, 1.1), (1.1, .8), (1.42, .8), (1.42, -.8), (1.1, -.8), (1.1, -1.1), (.8, -1.1), (.8, -1.42), (-.8, -1.42), (-.8, -1.1), (-1.1, -1.1), (-1.1, -.8)]


def esquina(p):
    """Machón de la punta, de planta en cruz, donde se paran cinco agujas."""
    for i, (a, b) in enumerate(lados(CRUCETA+[CRUCETA[0]])):
        with cara(p, a, b) as L:
            piedra(p, 0, L, PISO, 11.9, 0, (), None, i, 9.9)
    pie(p, CRUCETA, True)
    faja(p, CRUCETA, 6.1, .5, .22, True)
    faja(p, CRUCETA, 9.7, .34, .14, True)
    faja(p, CRUCETA, 11.6, .5, .26, True)
    p.malla(K, [(x, f, 12.05) for x, f in CRUCETA], [tuple(range(20))], color=LLUVIA)
    hacia(p, 0, 0, 99)


# ------------------------------------------------------------------ naves
VENTANA = dict(z=2.3, w=1.7, y=4.75, alza=1.95)


def alero(p, L, z, alto=.8, cada=.62):
    """Arquillos y cornisa bajo la teja, en el marco de `cara`."""
    arquillos(p, L, z, alto, cada, 0, .1, '#efe0ba')
    faja(p, [(0, 0), (L, 0)], z+alto, .6, .36)


def claristorio(p, L, ejes, z0=12.9):
    """Muro alto de la nave: cuatro lancetas entre columnillas sobre una cinta de cuadrifolios. Marco de `cara`."""
    vanos = [Vano(x+u, 13.9, .8, 1.75 if abs(u) < 1 else 1.2, .7) for x in ejes for u in (-1.75, -.6, .6, 1.75)]
    revoque(p, 0, L, z0, 17.0, 0, vanos)
    for v in vanos:
        vitral(p, v, -.16, cols=2)
        arquivolta(p, v, [(0, -.3), (0, .05), (.07, .08), (.13, .03), (.13, -.02)], MOLD, K, 0, 5)
    for x in ejes:
        box(p, K, x, .05, 13.82, 4.7, .24, .14, MOLD, 0)
        if not p.sencilla:
            for i in range(8):
                aro(p, x-2.1+.6*i, 13.45, .17, [(-.02, 0), (-.02, .06), (.06, .06), (.06, 0)], MOLD, K, 0, 8)
    alero(p, L, 16.0, .8)


def tejado(p, puntos, mira):
    p.malla(T, puntos, [tuple(range(len(puntos)))], color=TEJA)
    hacia(p, *mira)


def tramo(largo, capilla=False, alto_=True):
    def hacer(p):
        """Costado derecho de la nave: muro bajo con su ventana, tejado, muro alto y media cubierta. Origen en el eje de la iglesia, al centro del tramo."""
        b, v = largo/2, VENTANA
        with cara(p, (MURO, b), (MURO, -b)) as L:
            if capilla:
                capilla_afuera(p, L)
            else:
                w = Vano(L/2, v['z'], v['w']+.44, v['y']-v['z'], 0)
                q = ((v['alza']/(v['w']/2))**2-1)/2
                w.c, w.R = v['w']/2*q, v['w']/2*(1+q)+.22
                w.tope = w.y+sqrt(w.R**2-w.c**2)
                w.cortes = (w.z, w.y, w.tope)
                piedra(p, 0, L, PISO, 2.2, 0, (), None, int(largo))
                revoque(p, 0, L, 2.2, 9.6, 0, [w])
                faja(p, [(0, 0), (L, 0)], 2.1, .2, .1)
                lucernario(p, L/2, v['z'], v['w'], v['y'], v['alza'], 0, 1)
                cordon(p, Vano(L/2, v['y'], v['w']+.9, .01, q).borde(.1, 8, False), [(-.05, -.02), (-.05, .1), (.05, .16), (.12, .08), (.12, -.02)])
                pie(p, [(0, 0), (L, 0)])
                alero(p, L, 8.7, .8)
        tejado(p, [(MURO+.42, b, 10.12), (MURO+.42, -b, 10.12), (ALTO_X-.5, -b, 13.24), (ALTO_X-.5, b, 13.24)], (30, 0, 60))
        if not alto_:
            return
        with cara(p, (ALTO_X, b), (ALTO_X, -b)) as L:
            claristorio(p, L, [L/2])
        tejado(p, [(ALTO_X+.4, b, 17.42), (ALTO_X+.4, -b, 17.42), (0, -b, 20.3), (0, b, 20.3)], (30, 0, 90))
    return hacer


SALE = [(0, 0), (.2, 0), (.2, 1.4), (2.1, 3.3), (4.9, 3.3), (6.8, 1.4), (6.8, 0), (7.0, 0)]


def capilla_afuera(p, L):
    """Capilla de cinco lados que sale del muro, con tres vidrieras y su tejado en abanico."""
    v = VENTANA
    q = ((v['alza']/(v['w']/2))**2-1)/2
    for i, (a, b) in enumerate(lados(SALE)):
        with cara(p, a, b) as l:
            ven = 2 <= i <= 4
            w = Vano(l/2, v['z'], 1.4+.44, v['y']-v['z'], 0)
            w.c, w.R = .7*q, .7*(1+q)+.22
            w.tope = w.y+sqrt(w.R**2-w.c**2)
            w.cortes = (w.z, w.y, w.tope)
            piedra(p, 0, l, PISO, 2.2, 0, (), None, i)
            revoque(p, 0, l, 2.2, 9.6, 0, [w] if ven else ())
            if ven:
                lucernario(p, l/2, v['z'], 1.4, v['y'], .7*sqrt(1+2*q), 0, 1)
            if l > 1:
                arquillos(p, l, 8.7, .8, .62, 0, .1, '#efe0ba')
            if 1 < i < 6:
                p.torno(K, (0, .02, .9), [(.2, 0), (.2, .3), (.13, .4), (.13, 7.4), (.2, 7.7)], 6 if p.sencilla else 9, color=MOLD)
    pie(p, SALE)
    faja(p, SALE, 2.1, .2, .1)
    faja(p, SALE, 9.5, .6, .36)
    cima = (3.5, 0, 11.4)
    k = [(x+(.25 if x > 5 else -.25 if x < 2 else 0), f+.42 if f > 1 else f, 10.12) for x, f in SALE[1:-1]]
    for a, b in zip(k, k[1:]):
        tejado(p, [a, b, cima], (3.5+(a[0]+b[0]-7)*9, 40, 60))


def contrafuerte(p):
    """Estribo del muro bajo, en dos retallos. Mira a +f; origen en la cara del muro."""
    a = .55
    q1, q2 = [(-a, 0), (-a, 1.15), (a, 1.15), (a, 0)], [(-a, 0), (-a, .7), (a, .7), (a, 0)]
    for z0, z1, q in ((PISO, 5.6, q1), (5.6, 10.4, q2)):
        for i, (u, v) in enumerate(lados(q)):
            with cara(p, u, v) as L:
                piedra(p, 0, L, z0, z1, 0, (), None, i, 7.4)
    pie(p, q1)
    p.malla(K, [(-a-.06, 1.24, 5.5), (a+.06, 1.24, 5.5), (a+.06, .66, 6.3), (-a-.06, .66, 6.3)], [(0, 1, 2, 3)], color=LLUVIA)
    hacia(p, 0, 9, 20)
    for s in S:
        p.malla(K, [(s*a, 1.15, 5.55), (s*a, .69, 5.55), (s*a, .69, 6.2)], [(0, 1, 2)], color=MOLD)
        hacia(p, s*9, 1, 6)
    faja(p, q1, 5.25, .3, .1)
    faja(p, q2, 10.0, .46, .2)


def contra_alto(p):
    """Pilastra del muro alto, por encima del tejado."""
    a = .42
    q = [(-a, 0), (-a, .5), (a, .5), (a, 0)]
    for i, (u, v) in enumerate(lados(q)):
        with cara(p, u, v) as L:
            hiladas(p, 0, L, [(12.4, 17.3, LISA, 60)], 0, m=K, junta=0)
    faja(p, q, 17.0, .44, .16)


# ------------------------------------------------------------------ cabecera
def cabecera(p):
    """Girola baja con sus ventanas, capilla de la Virgen al fondo y ábside alto de tres caras."""
    v, fino = VENTANA, not p.sencilla
    q = ((v['alza']/(v['w']/2))**2-1)/2
    bajo = list(GIROLA)+[(-x, f) for x, f in GIROLA[::-1]]
    for i, (a, b) in enumerate(lados(bajo)):
        with cara(p, a, b) as L:
            ejes = {0: (L*.3, L*.7), 6: (L*.3, L*.7), 1: (L*.28, L*.72), 5: (L*.28, L*.72)}.get(i, ())
            ws = []
            for x in ejes:
                w = Vano(x, v['z'], v['w']+.44, v['y']-v['z'], 0)
                w.c, w.R = v['w']/2*q, v['w']/2*(1+q)+.22
                w.tope = w.y+sqrt(w.R**2-w.c**2)
                w.cortes = (w.z, w.y, w.tope)
                ws.append(w)
            piedra(p, 0, L, PISO, 2.2, 0, (), None, i+30)
            revoque(p, 0, L, 2.2, 9.6, 0, ws)
            for x in ejes:
                lucernario(p, x, v['z'], v['w'], v['y'], v['alza'], 0, 1)
            arquillos(p, L, 8.7, .8, .62, 0, .1, '#efe0ba')
            if i == 3:
                aro(p, L/2, 6.2, .7, [(-.05, 0), (-.05, .1), (.06, .14), (.12, 0)], MOLD, K, 0, 20)
                p.torno(V, (L/2, .01, 6.2), [(.68, 0), (.68, .02)], 20, cabeceo=90, color='#7f93b6')
    pie(p, bajo)
    faja(p, bajo, 2.1, .2, .1)
    faja(p, bajo, 9.5, .6, .36)
    alto_ = list(ABSIDE)+[(-x, f) for x, f in ABSIDE[::-1]]
    for i, (a, b) in enumerate(lados(alto_)):
        with cara(p, a, b) as L:
            claristorio(p, L, [L/2])
    # Tejados bajos: de la cornisa al muro alto, y dos aguas sobre la capilla.
    e, m = 10.12, 13.0
    A = ABSIDE
    for s in S:
        g = lambda q, z: (s*q[0], q[1], z)
        tejado(p, [g((MURO+.42, G0), e), g((4.2, G0-9.3), e), g(A[1], m), g(A[0], m)], (s*40, -60, 60))
        tejado(p, [g((4.42, G0-9.0), e), g((4.42, G0-15.5), e), (0, G0-13.9, 12.6), (0, G0-4.4, 12.6), g((2.5, G0-6.8), 11.55)], (s*40, -48, 60))
        tejado(p, [g(A[1], m), g((4.2, G0-9.3), e), (0, G0-4.4, 12.6), (0, G0-3.4, m)], (s*3, -80, 80))
        tejado(p, [g((4.42, G0-15.5), e), g((2.2, G0-18.0), e), (0, G0-13.9, 12.6)], (s*20, -80, 60))
        # Tejado alto: faldones del ábside.
        tejado(p, [g((ALTO_X+.4, G0), 17.42), g((2.68, G0-3.8), 17.42), (0, G0, 20.3)], (s*30, -80, 60))
    tejado(p, [(-2.2, G0-18.0, e), (2.2, G0-18.0, e), (0, G0-13.9, 12.6)], (0, -99, 60))
    tejado(p, [(-2.68, G0-3.8, 17.42), (2.68, G0-3.8, 17.42), (0, G0, 20.3)], (0, -99, 60))
    if fino:
        for s in S:
            rayo(p, (s*2.68, G0-3.8, 17.5), (0, G0, 20.38), .1, '#e0a184', T)


def caballete(p):
    """Tejas de cumbrera de la nave mayor, con su veleta de cruz al final."""
    p.moldura(T, (0, (G0-10.2)/2, 20.28), [(-.18, 0), (-.1, .12), (0, .16), (.1, .12), (.18, 0)], -10.2-G0, giro=90, color='#eccaa2', cerrar=False)
    cruz(p, 0, G0, 20.3, 1.3)


# ------------------------------------------------------------------ gradas y reja
GRADAS = dict(n=6, alza=.15, huella=.36, f=2.4, x=14.6)


def gradas(p):
    """Rellano y seis escalones a todo lo ancho del frente."""
    g, c = GRADAS, ('#d8c7a0', '#cdbb94', '#dfcfaa', '#d2bf98')
    r = Random(4)
    for i in range(g['n']):
        z, f = -g['alza']*i, g['f']+g['huella']*i
        n = 1 if p.sencilla else 12
        x0 = -g['x']-.3*i
        w = -2*x0/n
        for j in range(n):
            box(p, K, x0+w*(j+.5), f-.45, z-.09, w-.006, .94, .18, r.choice(c), 0 if p.sencilla else .012)
        box(p, K, 0, f-.6, z-.6, -2*x0-.1, .7, .95, '#b9a984', 0)


from lourdes_nave import INTERIOR


# ------------------------------------------------------------------ plaza
def reja(p):
    """Tres metros de reja con puntas de lanza sobre un murete. Origen al centro."""
    h = '#26282a'
    box(p, K, 0, 0, .1, 3.0, .34, .6, '#c9b58a', 0 if p.sencilla else .02)
    for z in (.62, 1.85):
        box(p, I, 0, 0, z, 3.0, .04, .05, h, 0)
    n = 5 if p.sencilla else 18
    cajitas(p, I, [(-1.5+3*(i+.5)/n, 0, 1.24, .03 if p.sencilla else .022, .022, 1.7) for i in range(n)], h)
    if not p.sencilla:
        for i in range(n):
            p.torno(I, (-1.5+3*(i+.5)/n, 0, 2.08), [(.012, 0), (.034, .05), (.002, .17)], 4, color=h)
        for i in range(6):
            aro(p, -1.25+.5*i, 1.68, .1, [(-.012, -.012), (-.012, .012), (.012, .012), (.012, -.012)], h, I, 0, 10)
    box(p, I, -1.5, 0, 1.3, .08, .08, 2.0, h, 0)
    p.torno(I, (-1.5, 0, 2.3), [(.05, 0), (.07, .06), (.05, .12), (.001, .16)], 8, color=h)


def banco(p):
    """Banca de tablas con patas de hierro fundido. Mira a +f."""
    c, h = ('#b5835a', '#a87650', '#c08f64'), '#2b3331'
    for i in range(2 if p.sencilla else 5):
        w = .24 if p.sencilla else .085
        box(p, M, 0, -.2+(.25 if p.sencilla else .1)*i, .44-.012*i*(i < 3), 2.0, w, .04, c[i % 3], 0 if p.sencilla else .008)
    for i in range(1 if p.sencilla else 4):
        z = .72 if p.sencilla else .56+.105*i
        box(p, M, 0, -.27-.022*i, z, 2.0, .03, .36 if p.sencilla else .085, c[(i+1) % 3], 0 if p.sencilla else .008)
    for s in S:
        p.tubo(I, [(s*.82, .22, 0), (s*.82, .2, .2), (s*.82, .24, .4), (s*.82, -.2, .4), (s*.82, -.3, .7), (s*.82, -.36, .94)], .026, 5, color=h)
        p.tubo(I, [(s*.82, -.3, 0), (s*.82, -.22, .2), (s*.82, -.22, .4)], .026, 5, color=h)
        if not p.sencilla:
            p.tubo(I, [(s*.82, -.29, .66), (s*.82, .0, .68), (s*.82, .22, .64), (s*.82, .25, .56), (s*.82, .2, .4)], .02, 5, color=h)


def farola(p):
    """Farola de la plaza: poste acanalado y dos brazos curvos con su globo."""
    h, n = '#2b3331', 6 if p.sencilla else 12
    p.torno(I, (0, 0, 0), [(.24, 0), (.24, .12), (.15, .2), (.13, .7), (.17, .78), (.09, .9), (.06, 2.6), (.09, 2.66), (.055, 2.74), (.045, 4.3), (.09, 4.36), (.03, 4.5), (.001, 4.72)], n, color=h)
    for s in S:
        arco_ = [(s*(.05+.72*sin(pi*.5*i/8)), 0, 3.75+.62*(1-cos(pi*.5*i/8))+.16*sin(pi*i/8)) for i in range(9)]
        p.tubo(I, arco_[::4] if p.sencilla else arco_, .028, 5, color=h)
        if not p.sencilla:
            p.tubo(I, [(s*(.42+.17*(1-.1*i)*cos(.75*i)), 0, 3.92+.17*(1-.1*i)*sin(.75*i)) for i in range(9)], .014, 4, color=h)
        p.torno(I, (s*.77, 0, 4.24), [(.04, .14), (.13, .02), (.13, -.02), (.05, -.04)][::-1], n, color=h)
        p.torno('luz', (s*.77, 0, 3.84), [(.002, 0), (.12, .05), (.18, .16), (.17, .27), (.09, .37)], 8 if p.sencilla else 14, color='#fff3d9')


# Las piezas del fondo nacen donde están, para que el detalle salga cuando uno llega a ellas.
ORIGEN = dict(cabecera=G0-6, caballete=(G0-10.2)/2, pies=EJES[0], nartex=-6., abside=G0, girola=G0-4.5, virgen=G0-12.5, presbiterio=G0+3, comulgatorio=G0+5)


def desde(f0, pieza):
    def hacer(p):
        with en(p, 0, -f0):
            pieza(p)
    return hacer


PARTS = dict(torre=torre, campanario=campanario, pinaculo=pinaculo, pedestal=pedestal, ala=ala, esquina=esquina, tramo=tramo(7.0), arranque=tramo(7.0, False, False), tramo_capilla=tramo(7.0, True), contrafuerte=contrafuerte, contra_alto=contra_alto,
             cabecera=cabecera, caballete=caballete, gradas=gradas, puerta=hoja_madera, reja=reja, farola=farola, banco=banco, **INTERIOR)
PARTS.update({n: desde(f, PARTS[n]) for n, f in ORIGEN.items()})
SIN_PISO = tuple(PARTS)
# Triángulos que caben de cerca y de lejos.
LIMITES = dict(torre=(120000, 14000), campanario=(120000, 14000), ala=(40000, 5000), cabecera=(60000, 8000), tramo=(16000, 2400), tramo_capilla=(24000, 3400), esquina=(8000, 1800), nave=(36000, 4000), pilar=(12000, 1200), lateral_t=(10000, 1400),
               capilla=(16000, 1800), pies=(20000, 2200), nartex=(12000, 1800), abside=(28000, 3600), girola=(34000, 4000), virgen=(46000, 6500), comulgatorio=(10000, 1200))
ALCANCE = {}
PESO = 40_000_000
