"""La plaza de Usaquén: fuente de piedra, las letras del pueblo, carpas del mercado de las pulgas y guirnaldas de bombillos.

`x` corre a la derecha de quien mira y `f` hacia esa persona. Cada pieza nace en el piso, sobre su propio origen.
"""
from math import cos, pi, radians, sin
from random import Random

from orfebre import vasija
from quinta import letrero
from santander import _glifo
from sitio import *
from victorino import cartel

NAME, PREFIX, PITCH = 'pulgas', 'pul_', (20, 20)
PESO = 8_000_000
L_, T_, C_, LONA = 'liso', 'tela', 'canteria', 'juego27'
PALO, PALO_V, TABLON = '#a9794a', '#8a5f38', '#b98a58'
PIEDRA, CLARA, HONDA = '#d6c6a2', '#e6dabd', '#a8987a'
NEGRO = '#25262b'
W_, D_, H_ = 1.35, 1.2, 2.2
VIVOS = ('#c8442f', '#e0a42c', '#2f7f86', '#7b3f7a', '#d9662c', '#3f7a48', '#c8507c', '#2f4f8a')


# --- La carpa ------------------------------------------------------------------------------------------------------
def carpa(p):
    """Cuatro parales de madera y una lona de pico, con faldón de ondas. La lona toma el color de cada puesto."""
    for s in S:
        for k in S:
            box(p, M, s*W_, k*D_, H_/2, .07, .07, H_, PALO, 0 if p.sencilla else .01)
            if not p.sencilla:
                box(p, L_, s*W_, k*D_, .05, .16, .16, .1, '#6f6a60', .01)
                for a, b in ((0, 1), (1, 0)):
                    p.tubo(M, [(s*W_, k*D_, 1.82), (s*(W_-.38*a), k*(D_-.38*b), H_-.03)], .018, 5, color=PALO_V)
        box(p, M, s*W_, 0, H_, .06, 2*D_, .07, PALO, 0)
        box(p, M, 0, s*D_, H_, 2*W_, .06, .07, PALO, 0)
    n, m = (2, 2) if p.sencilla else (9, 7)
    a, b, pico = W_+.14, D_+.14, H_+.95
    for i in range(4):
        u, v = (a, b) if i % 2 == 0 else (b, a)
        co, si = round(cos(i*pi/2)), round(sin(i*pi/2))
        g = lambda x, f, z: (x*co+f*si, -x*si+f*co, z)
        pts, caras = [], []
        for j in range(m+1):
            t = j/m
            for h in range(n+1):
                w = 2*h/n-1
                # La tela se descuelga entre la punta y el borde, como carpa de feria.
                z = pico-(pico-H_-.06)*t**.72-.05*sin(pi*t)*(1-w*w)
                pts.append(g(w*u*t, v*t, z))
        for h in range(n+1):
            w = 2*h/n-1
            pts.append(g(w*u, v+.01, H_-.2-(0 if p.sencilla else .07*abs(sin(w*pi*3)))))
        for j in range(m+1):
            caras += [(j*(n+1)+h, j*(n+1)+h+1, (j+1)*(n+1)+h+1, (j+1)*(n+1)+h)[::-1] for h in range(n)]
        p.malla(LONA, pts, caras, suave=50)
    if p.sencilla:
        return
    p.torno(M, (0, 0, pico-.05), [(.05, 0), (.06, .08), (.03, .14), (.045, .2), (.001, .26)], 8, color=PALO_V)
    p.tubo(L_, [(.35, 0, H_+.5), (.35, 0, 1.98)], .006, 4, color=NEGRO)
    p.torno('luz', (.35, 0, 1.84), [(0, 0), (.045, .03), (.05, .07), (.025, .12), (.02, .15)], 10, color='#ffe3a6')


def mesa(p, f=.72, alto=.76, mantel='#efe4cb', w=2.5, d=.72):
    box(p, M, 0, f, alto, w, d, .04, TABLON, 0 if p.sencilla else .006)
    box(p, T_, 0, f, alto+.024, w-.1, d+.02, .01, mantel, 0)
    box(p, T_, 0, f+d/2+.012, alto*.56, w-.06, .012, alto*.86, mantel, 0)
    for s in S:
        box(p, M, s*(w/2-.08), f, alto/2, .06, d-.1, alto, PALO_V, 0)


def rejilla(p, f=-D_+.05, z0=.5, z1=2.1):
    """Malla de alambre donde se cuelga la mercancía."""
    if p.sencilla:
        return
    for i in range(14):
        x = -W_+.1+(2*W_-.2)*i/13
        p.tubo(I, [(x, f, z0), (x, f, z1)], .004, 4, color='#4a4740')
    for j in range(9):
        z = z0+(z1-z0)*j/8
        p.tubo(I, [(-W_+.05, f, z), (W_-.05, f, z)], .004, 4, color='#4a4740')


def mochila(p, x, f, z, c, d, giro=0, k=1.):
    """Mochila tejida: cuerpo redondo con rombos y su gaza larga."""
    p.mover(x, f, z, giro=giro, escala=k)
    n = 7 if p.sencilla else 12
    p.torno(T_, (0, 0, -.78), [(.001, 0), (.11, .01), (.15, .07), (.155, .2), (.14, .31), (.125, .33)], n, color=c)
    if not p.sencilla:
        for z_, r in ((-.72, .157), (-.56, .158), (-.5, .15)):
            p.tubo(L_, [(r*cos(2*pi*i/12), r*sin(2*pi*i/12), z_) for i in range(12)], .007, 3, color=d, cerrado=True)
        for i in range(8):
            g = 2*pi*i/8
            e = [(.16*cos(g+a), .16*sin(g+a), -.64+b) for a, b in ((-.3, 0), (0, .055), (.3, 0), (0, -.055))]
            p.malla(L_, e, [(0, 1, 2, 3)], color=d, suave=10, corrido=False)
            p.malla(L_, [(q[0]*.985, q[1]*.985, q[2]) for q in e], [(3, 2, 1, 0)], color=d, suave=10, corrido=False)
        p.tubo(T_, [(-.13, 0, -.47), (-.09, .01, -.2), (0, .0, 0), (.09, .01, -.2), (.13, 0, -.47)], .013, 5, color=d)
        for s in (-.03, .03):
            p.tubo(L_, [(s, .15, -.47), (s*1.4, .18, -.58)], .006, 4, color=d)
            p.torno(L_, (s*1.4, .18, -.63), [(.001, 0), (.02, .02), (.008, .055)], 6, color=d)
    p.mover()


def ruana(p, x, f, z, c, rayas, giro=0, w=.95, h=1.15):
    """Ruana de lana colgada, con sus franjas y flecos."""
    p.mover(x, f, z, giro=giro)
    n = 2 if p.sencilla else 15
    m = len(rayas)
    alto = 0.
    for j, (t, tono) in enumerate(rayas):
        a, b = alto*h, (alto+t)*h
        alto += t
        pts = [(-w/2+w*i/n, .035*sin(i*1.9+.4)*(.3+q/h), -q) for q in (a, b) for i in range(n+1)]
        p.malla(T_, pts, [(i, i+1, n+2+i, n+1+i)[::-1] for i in range(n)], color=tono or c, suave=60)
        p.malla(T_, [(u, v-.012, q) for u, v, q in pts], [(i, i+1, n+2+i, n+1+i) for i in range(n)], color=tono or c, suave=60)
    if not p.sencilla:
        for i in range(20):
            u = -w/2+w*(i+.5)/20
            p.tubo(L_, [(u, .03*sin(i*.95), -alto*h), (u+.01*sin(i*3), .03*sin(i*.95), -alto*h-.08)], .004, 3, color=rayas[0][1] or c)
        p.tubo(M, [(-w/2-.06, 0, .0), (w/2+.06, 0, 0)], .014, 6, color=PALO_V)
    p.mover()


def sombrero(p, x, f, z, c='#ead9ae', d='#2c2320', k=1., cabeceo=0, giro=0):
    """Sombrero vueltiao."""
    p.mover(x, f, z, giro=giro, cabeceo=cabeceo, escala=k)
    n = 9 if p.sencilla else 16
    p.torno(L_, (0, 0, 0), [(.19, .035), (.215, .02), (.19, .0), (.1, .0), (.095, .07), (.085, .115), (.04, .125), (.001, .115)], n, color=c)
    if not p.sencilla:
        for r, h in ((.2, .034), (.165, .004), (.13, .004)):
            p.tubo(L_, [(r*cos(2*pi*i/n), r*sin(2*pi*i/n), h) for i in range(n)], .0045, 3, color=d, cerrado=True)
        p.torno(L_, (0, 0, .012), [(.099, 0), (.096, .03)], n, color=d, tapas=False)
    p.mover()


def tejidos(p):
    """Ruanas, mochilas y sombreros."""
    carpa(p)
    mesa(p, mantel='#b9482f')
    rejilla(p)
    R = lambda a, b, c: [(.1, a), (.05, None), (.05, b), (.05, None), (.04, c), (.42, None), (.04, c), (.05, None), (.05, b), (.05, None), (.1, a)]
    for i, (x, c, r) in enumerate(((-.85, '#8a6a4c', R('#e6d8b8', '#3a2c24', '#c9a468')), (.02, '#c9bda4', R('#4a3a30', '#8a3a2c', '#4a3a30')), (.88, '#3d4654', R('#d9cdb2', '#b8442f', '#e0b04a')))):
        ruana(p, x, -D_+.12, 2.08, c, r, 0, .8)
    for s in S:
        for i in range(4):
            c, d = ((VIVOS[i], '#f2e6c8'), ('#efe4c8', VIVOS[(i*3+2) % 8]))[(i+(s > 0)) % 2]
            mochila(p, s*(W_-.02), -.75+.48*i, 2.12, c, d, 90*s)
    for i in range(5):
        mochila(p, -1.05+.52*i, D_-.02, 2.14, ('#efe4c8', '#c8442f', '#2f7f86', '#e0a42c', '#7b3f7a')[i], ('#7b3f7a', '#f2e6c8', '#f2e6c8', '#3a2c24', '#e8c25a')[i], 0, .8)
    for i in range(4):
        for j in range(1 if p.sencilla else 1+(i*3) % 3):
            sombrero(p, -.96+.5*i, .62, .8+.045*j, ('#ead9ae', '#e2cf9e')[j % 2], giro=20*j)
    if not p.sencilla:
        for i in range(7):
            p.mover(.95, .5+.07*i, .8)
            p.caja(T_, (0, 0, .03+.055*(i % 3)), (.32, .2, .05), color=VIVOS[i], bisel=.02)
            p.mover()
    cartel(p, -.2, D_+.15, 2.0, (('HECHO A MANO', .1),), '#f4ecd6', 1.0, .2)


def cuadrito(p, x, f, z, w, h, r, giro=0, cabeceo=0):
    """Pintura de feria: cerros, tejados o flores, a pinceladas gruesas."""
    p.mover(x, f, z, giro=giro, cabeceo=cabeceo)
    box(p, M, 0, -.012, 0, w+.06, .03, h+.06, r.choice(('#6b4128', '#d9c49a', '#2b2724', '#a9794a')), 0 if p.sencilla else .006)
    cielo = r.choice(('#8fc0cf', '#e8b06a', '#b9a3c9', '#dfe3d2'))
    capa = lambda pts, c, y: p.malla(L_, [(u*w/2, y, v*h/2) for u, v in pts], [tuple(range(len(pts)))[::-1]], color=c, suave=10, corrido=False)
    capa([(-1, 1), (1, 1), (1, -1), (-1, -1)], cielo, .006)
    if p.sencilla:
        capa([(-1, .1), (-.3, .45), (.3, .0), (1, .4), (1, -1), (-1, -1)], r.choice(('#4f7f6a', '#5a5f8a', '#c9a24c', '#a4472c')), .012)
        capa([(-1, -.45), (1, -.3), (1, -1), (-1, -1)], r.choice(VIVOS), .016)
    else:
        k = r.random()
        if k < .7:
            for j, c in enumerate(r.choice((('#4f7f6a', '#2f5f4a', '#c9a24c'), ('#5a5f8a', '#3a4468', '#d9662c')))):
                n = 7
                a = [(-1+2*i/n, .45-.42*j+r.uniform(-.16, .2)*(1 if j < 2 else .2)) for i in range(n+1)]
                capa(a+[(1, -1), (-1, -1)], c, .009+.003*j)
            for i in range(4):
                u = -.75+.42*i
                v = -.62+r.uniform(-.1, .1)
                capa([(u, v+.24), (u+.3, v+.24), (u+.3, v-.16), (u, v-.16)], r.choice(('#f2ead8', '#c8442f', '#e0a42c', '#2f7f86')), .019)
                capa([(u-.05, v+.24), (u+.15, v+.44), (u+.35, v+.24)], '#a4472c', .021)
            capa([(.5+.14*cos(-2*pi*i/10), .66+.14*sin(-2*pi*i/10)) for i in range(10)], '#f6e3a0', .0085)
        else:
            capa([(-.3, -.15), (.3, -.15), (.2, -.8), (-.2, -.8)], r.choice(VIVOS), .012)
            for i in range(11):
                u, v, q = r.uniform(-.6, .6), r.uniform(-.05, .75), r.uniform(.12, .22)
                capa([(u+q*cos(-2*pi*j/7), v+q*.8*sin(-2*pi*j/7)) for j in range(7)], r.choice(VIVOS), .014+.0012*i)
    p.mover()


def cuadros(p):
    """Pinturas colgadas por los tres lados y dos caballetes al frente."""
    r = Random(11)
    carpa(p)
    rejilla(p)
    for j, (z, filas) in enumerate(((1.72, ((-.95, .5, .62), (-.3, .62, .5), (.38, .5, .62), (1.0, .46, .46))), (.98, ((-.85, .7, .52), (0, .6, .7), (.86, .72, .55))))):
        for x, w, h in filas:
            cuadrito(p, x, -D_+.09, z, w, h, r)
    for s in S:
        for f, z, w, h in ((-.6, 1.66, .56, .46), (.12, 1.7, .5, .6), (-.5, 1.0, .6, .5), (.2, .96, .5, .44)):
            cuadrito(p, s*(W_-.07), f, z, w, h, r, -90*s)
        # Caballete de campo.
        x = s*.72
        for q in S:
            strip(p, M, x+q*.3, 0, x+q*.06, 1.55, .98, .035, .03, PALO_V)
        p.tubo(M, [(x, .6, 0), (x, .95, 1.5)], .016, 5, color=PALO_V)
        box(p, M, x, 1.03, .68, .66, .07, .035, PALO_V, 0)
        cuadrito(p, x, 1.04, 1.02, .62, .6 if s < 0 else .5, r, 0, -6)
    if not p.sencilla:
        # Huacal con láminas sueltas.
        for q in S:
            box(p, M, 0, .75+q*.17, .17, .5, .02, .3, TABLON, .004)
            box(p, M, q*.25, .75, .17, .02, .34, .3, TABLON, .004)
        for i in range(8):
            box(p, L_, 0, .62+.034*i, .3, .42, .008, .34, VIVOS[i] if i % 2 else '#efe6d0', 0, cabeceo=-7)


def ceramica(p):
    """Ollas, platos y máscaras de barro."""
    carpa(p)
    mesa(p, mantel='#2f5f66')
    barro = ('#9a5b38', '#b8703f', '#7a4028', '#c98a56', '#38302c', '#dccaa2')
    for j, (f, z) in enumerate(((-D_+.28, .74), (-D_+.28, 1.18), (-D_+.28, 1.62))):
        box(p, M, 0, f, z, 2.4, .32, .035, TABLON, 0)
        for i in range(7):
            k, c = 1.05+.35*((i*5+j*3) % 3), barro[(i*3+j*2) % 6]
            if p.sencilla:
                box(p, L_, -1.02+.34*i, f, z+.14, .17, .17, .24, c, 0)
            else:
                vasija(p, (-1.02+.34*i, f, z+.018), k, 40*i, c, (i+j) % 3, '#efe2c2' if (i*2+j) % 5 == 0 else None)
    for s in S:
        box(p, M, s*1.18, -D_+.28, .9, .05, .32, 1.8, PALO_V, 0)
    if p.sencilla:
        for i in range(5):
            box(p, L_, -1+.5*i, .72, .86, .28, .3, .16, barro[i], 0)
        return
    for i in range(6):
        vasija(p, (-1.06+.24*i, .56+.06*(i % 2), .792), 1.0+.3*(i % 2), 25*i, barro[i], (i+1) % 3, '#f2e6c8')
    for i in range(5):
        # Platos pintados, parados en su atril.
        x = .42+.2*i if i < 4 else .1
        f, c = (.6 if i % 2 else .86), VIVOS[(i*3+1) % 8]
        p.torno(L_, (x, f, .93), [(.001, .0), (.07, .004), (.12, .022), (.13, .03), (.118, .03), (.06, .014), (.001, .012)], 18, cabeceo=72, color='#f2ead6')
        p.torno(L_, (x, f+.006, .932), [(.098, .016), (.11, .026)], 18, cabeceo=72, tapas=False, color=c)
        p.torno(L_, (x, f+.006, .932), [(.034, .012), (.03, .018), (.001, .02)], 7, cabeceo=72, color=c)
    # Máscaras y soles colgados al frente.
    for i in range(5):
        x, c = -1.0+.5*i, ('#d9662c', '#e0a42c', '#b8703f', '#c8442f', '#e8c25a')[i]
        p.tubo(L_, [(x, D_-.03, 2.16), (x, D_-.03, 2.0)], .004, 4, color=NEGRO)
        p.torno(L_, (x, D_-.05, 1.9), [(.1, 0), (.095, .03), (.06, .055), (.001, .065)], 18, cabeceo=90, color=c)
        for h in range(12):
            g = 2*pi*h/12
            strip(p, L_, x+.1*cos(g), 1.9+.1*sin(g), x+(.15+.02*(h % 2))*cos(g), 1.9+(.15+.02*(h % 2))*sin(g), D_-.04, .03, .02, c)
        for s in S:
            p.torno(L_, (x+s*.033, D_+.0, 1.92), [(.012, 0), (.001, .008)], 8, cabeceo=90, color=NEGRO)


def viejeras(p):
    """Lo que salió del cuarto de San Alejo: gramófono, radio de capilla, teléfonos, lámparas, relojes y maletas."""
    carpa(p)
    mesa(p, mantel='#4a2f2a')
    box(p, M, 0, -D_+.34, .92, 2.3, .42, .04, TABLON, 0)
    for s in S:
        box(p, M, s*1.1, -D_+.34, .46, .05, .4, .92, PALO_V, 0)
    n = 8 if p.sencilla else 20
    oro, caoba = '#c79a4a', '#6b3a22'
    # Gramófono de bocina.
    p.caja(M, (-.86, .68, .88), (.38, .34, .18), color=caoba, bisel=.012)
    p.torno(L_, (-.86, .68, .972), [(.15, 0), (.15, .012), (0, .014)], n, color='#1b1b1f')
    p.torno(L_, (-.86, .68, .985), [(.045, 0), (0, .002)], n, color='#b8442f')
    p.tubo(L_, [(-.86, .55, .98), (-.86, .5, 1.12), (-.86, .56, 1.24)], [.016, .02, .03], 8, color=oro)
    p.torno(L_, (-.86, .55, 1.22), [(.03, 0), (.045, .1), (.09, .2), (.17, .28), (.25, .31), (.235, .305), (.15, .265), (.07, .18), (.03, .08)], n, cabeceo=52, color=oro, tapas=False)
    # Radio de capilla.
    q = [(-.15, 0)]+[(-.15*cos(pi*i/n), .2+.17*sin(pi*i/n)) for i in range(n+1)]+[(.15, 0)]
    p.placa(M, (-.38, .68, .79), q, .18, bisel=.006, color='#8a5a34')
    p.placa(L_, (-.38, .775, .79), [(-.1, .17)]+[(-.1*cos(pi*i/n), .21+.11*sin(pi*i/n)) for i in range(n+1)]+[(.1, .17)], .006, bisel=0, color='#d3b577')
    p.torno(L_, (-.38, .775, .89), [(.045, 0), (.04, .01), (0, .012)], n, cabeceo=90, color='#f4dda0')
    # Teléfono de disco.
    for x, c in ((-.04, '#1d1d22'), (1.08, '#a5352b')):
        p.caja(L_, (x, .72, .84), (.2, .2, .1), color=c, bisel=.02, afina=(.7, .6))
        p.torno(L_, (x, .78, .87), [(.055, 0), (.05, .012), (.02, .014), (0, .014)], n, cabeceo=35, color='#e9dfc6')
        p.tubo(L_, [(x-.12, .68, .93), (x-.07, .68, .955), (x+.07, .68, .955), (x+.12, .68, .93)], [.032, .016, .016, .032], 8, color=c)
    # Lámpara con pantalla, quinqué y reloj de péndulo.
    p.torno(L_, (.3, .66, .79), [(.08, 0), (.07, .02), (.02, .05), (.03, .12), (.015, .2), (.015, .28)], n, color=oro)
    p.torno(T_, (.3, .66, 1.04), [(.16, 0), (.09, .2)], n, color='#e6c98a', tapas=False)
    p.torno(L_, (.58, .7, .79), [(.06, 0), (.07, .03), (.06, .08), (.025, .1), (.03, .12)], n, color='#4f8a86')
    p.torno('vidrio', (.58, .7, .91), [(.028, 0), (.045, .06), (.022, .14), (.024, .2)], n, color='#dfe9e6', tapas=False)
    p.caja(M, (.82, .62, 1.0), (.22, .12, .42), color=caoba, bisel=.012)
    p.torno(L_, (.82, .69, 1.1), [(.075, 0), (.07, .012), (0, .014)], n, cabeceo=90, color='#f4efe0')
    box(p, L_, .82, .684, .92, .1, .006, .16, '#2a1a12', 0)
    p.torno(L_, (.82, .69, .89), [(.026, 0), (0, .01)], 10, cabeceo=90, color=oro)
    # Maletas, libros y victrola en el estante de atrás.
    for i, (w, h, c) in enumerate(((.72, .22, '#8a5a34'), (.62, .18, '#3f5a4a'), (.5, .16, '#7a2f2a'))):
        z = .94+sum((.22, .18, .16)[:i])+h/2
        p.caja(L_, (-.72, -D_+.34, z), (w, .36, h-.01), color=c, bisel=.02)
        if not p.sencilla:
            for s in S:
                box(p, L_, -.72+s*w*.3, -D_+.525, z, .035, .01, h-.02, '#d3b577', 0)
            p.tubo(L_, [(-.78, -D_+.53, z), (-.76, -D_+.56, z), (-.68, -D_+.56, z), (-.66, -D_+.53, z)], .01, 5, color=NEGRO)
    for i in range(4 if p.sencilla else 15):
        h = .2+.05*((i*7) % 4)
        box(p, L_, -.18+.046*i*(1 if not p.sencilla else 3), -D_+.34, .94+h/2, .04 if not p.sencilla else .12, .17, h, VIVOS[i % 8] if i % 3 else '#6b4a30', 0)
    vasija(p, (.72, -D_+.34, .94), 1.5, 0, '#3f6a8a', 1, '#f2e6c8')
    p.torno(L_, (1.0, -D_+.34, .94), [(.1, 0), (.09, .02), (.02, .05), (.02, .2), (.09, .26), (.1, .34), (.08, .34), (.001, .26)], n, color='#b9bcc0')
    if not p.sencilla:
        # Espejo ovalado, jaulas y llaves colgadas.
        p.torno(L_, (.1, -D_+.07, 1.72), [(.26, 0), (.26, .03), (.2, .04), (.2, .02)], 24, cabeceo=90, color=oro, tapas=False)
        p.torno('vidrio', (.1, -D_+.07, 1.72), [(.2, .02), (0, .021)], 24, cabeceo=90, color='#c9d8dc')
        for x, c in ((-.95, '#2b2724'), (.98, '#b8863a')):
            p.tubo(I, [(x, .2, H_), (x, .2, 2.02)], .005, 4, color=NEGRO)
            p.torno(I, (x, .2, 1.58), [(.13, 0), (.13, .02)], 14, color=c)
            for i in range(14):
                g = 2*pi*i/14
                p.tubo(I, [(x+.13*cos(g), .2+.13*sin(g), 1.6), (x+.13*cos(g), .2+.13*sin(g), 1.84), (x+.07*cos(g), .2+.07*sin(g), 1.96), (x, .2, 2.02)], .004, 3, color=c)
    # Banquito con arrume de discos.
    box(p, M, .5, .05, .42, .5, .4, .04, PALO_V, 0)
    for s in S:
        box(p, M, .5+s*.2, .05, .2, .05, .34, .4, PALO_V, 0)
    for i in range(0 if p.sencilla else 9):
        box(p, L_, .5, -.07+.028*i, .6, .32, .01, .32, VIVOS[(i*3) % 8], 0, cabeceo=-9)
    cartel(p, .0, D_+.15, 2.0, (('ANTIGÜEDADES', .1),), '#efe0b8', 1.0, .2)


def joyas(p):
    """Collares, aretes, atrapasueños y móviles de viento."""
    carpa(p)
    mesa(p, mantel='#2b2735')
    r = Random(5)
    if p.sencilla:
        for i in range(4):
            box(p, L_, -.9+.6*i, .7, .9, .3, .2, .24, VIVOS[i], 0)
    else:
        for i in range(5):
            # Busto de terciopelo con su collar.
            x = -1.0+.5*i
            p.placa(T_, (x, .52, .79), [(-.1, 0), (.1, 0), (.13, .17), (.05, .25), (.045, .33), (-.045, .33), (-.05, .25), (-.13, .17)], .07, bisel=.02, color=('#d9cdb8', '#7a2f3a')[i % 2])
            for k, q in enumerate((.055, .085)):
                c = VIVOS[(i*3+k*2) % 8]
                for j in range(11):
                    g = pi*(1.08+.84*j/10)
                    p.torno(L_, (x+q*cos(g), .565, 1.03+q*1.5*sin(g)), [(.001, 0), (.0095, .009), (.001, .018)], 6, color=c)
        for i in range(3):
            box(p, M, -.78+.78*i, .88, .81, .62, .26, .035, '#6b4128', .006)
            for j in range(10):
                x, f = -1.03+.78*i+.055*j, .82+.1*(j % 2)
                p.torno(L_, (x, f, .83), [(.016, 0), (.016, .007), (.009, .007), (.009, 0)], 9, color=(VIVOS[(j*3+i) % 8], '#c9ccd0', '#d8b04a')[j % 3], tapas=False)
    for i in range(6):
        # Atrapasueños: aro, red y plumas.
        x, f, z, g = ((-.9, D_-.02, 1.9, 0), (0, D_-.02, 1.84, 0), (.9, D_-.02, 1.92, 0), (-W_+.03, .1, 1.8, 90), (W_-.03, .1, 1.8, 90), (0, -D_+.1, 1.6, 0))[i]
        k, c = (1., .8, 1.1, 1.3, 1.3, 2.3)[i], VIVOS[(i*3) % 8]
        p.mover(x, f, z, giro=g, escala=k)
        n = 8 if p.sencilla else 20
        p.tubo(L_, [(.11*cos(2*pi*j/n), 0, .11*sin(2*pi*j/n)) for j in range(n)], .008, 5, color=c, cerrado=True)
        if not p.sencilla:
            for a in range(3):
                q = .105-.032*a
                p.tubo(L_, [(q*(1 if j % 2 == 0 else .78)*cos(2*pi*j/16+a*.2), 0, q*(1 if j % 2 == 0 else .78)*sin(2*pi*j/16+a*.2)) for j in range(16)], .0018, 3, color='#f2e6c8', cerrado=True)
            p.torno(L_, (0, 0, -.01), [(.001, 0), (.01, .01), (.001, .02)], 6, color='#2f7f86')
        for s in (-.07, 0, .07):
            h = -.11 if s == 0 else -.085
            p.tubo(L_, [(s, 0, h), (s, 0, h-.07)], .002, 3, color='#f2e6c8')
            p.placa(L_, (s, 0, h-.17), [(0, .1), (.016, .06), (.012, 0), (0, -.03), (-.012, 0), (-.016, .06)], .003, bisel=0, color=r.choice(('#f2ead8', c, '#d9b46a')))
        p.mover()
    if not p.sencilla:
        for x in (-.45, .45):
            p.tubo(L_, [(x, .7, H_), (x, .7, 2.05)], .003, 3, color=NEGRO)
            p.torno(M, (x, .7, 2.03), [(.06, 0), (.06, .015), (0, .018)], 10, color=PALO)
            for i in range(6):
                g = 2*pi*i/6
                p.tubo(L_, [(x+.045*cos(g), .7+.045*sin(g), 2.0), (x+.045*cos(g), .7+.045*sin(g), 1.72-.03*i)], .008, 6, color='#c9ccd0')


# --- La plaza ------------------------------------------------------------------------------------------------------
def fuente(p):
    """Pila de ocho lados, columna de piedra y taza por donde rebosa el agua."""
    R = 2.15
    g8 = [pi/8+i*pi/4 for i in range(8)]
    P_ = lambda r, i, z: (r*cos(g8[i % 8]), r*sin(g8[i % 8]), z)
    perfil = [(R+.16, -.7), (R+.16, .1), (R+.04, .16), (R+.04, .44), (R+.14, .5), (R+.14, .58), (R-.24, .58), (R-.24, .5), (R-.18, .44), (R-.18, -.1)]
    for a, b in zip(perfil, perfil[1:]):
        p.malla(C_, [P_(a[0], i, a[1]) for i in range(8)]+[P_(b[0], i, b[1]) for i in range(8)], [(i, (i+1) % 8, 8+(i+1) % 8, 8+i) for i in range(8)], color=CLARA if b[1] >= .5 or a[1] >= .5 else PIEDRA, suave=12)
    p.malla(C_, [P_(R-.1, i, -.02) for i in range(8)], [tuple(range(8))], color=HONDA)
    p.malla('agua', [P_(R-.17, i, .36) for i in range(8)], [tuple(range(8))], color='#6f979c')
    n = 12 if p.sencilla else 32
    p.torno(C_, (0, 0, 0), [(.6, -.02), (.6, .42), (.5, .5), (.34, .56), (.26, .7), (.3, .8), (.34, 1.0), (.3, 1.24), (.2, 1.38), (.24, 1.46), (.5, 1.54), (.92, 1.68), (1.02, 1.78), (1.0, 1.84), (.92, 1.82), (.5, 1.68), (.2, 1.68), (.15, 1.8), (.13, 2.1), (.2, 2.2), (.22, 2.3), (.12, 2.42), (.07, 2.5), (.001, 2.56)], n, color=PIEDRA)
    p.torno('agua', (0, 0, 1.78), [(.93, 0), (0, .001)], n, color='#6f979c', tapas=False)
    if p.sencilla:
        return
    for i in range(8):
        # Gajos tallados en la panza de la taza y placas en cada cara de la pila.
        g = 2*pi*i/8
        p.tubo(C_, [(.26*cos(g), .26*sin(g), 1.46), (.54*cos(g), .54*sin(g), 1.52), (.95*cos(g), .95*sin(g), 1.69)], [.05, .07, .05], 7, color=CLARA)
        p.mover(giro=45*i)
        r = (R+.04)*cos(pi/8)
        box(p, C_, 0, r+.01, .3, 1.15, .03, .16, CLARA, .01)
        p.mover()
    for i in range(16):
        a = 2*pi*(i+.5)/16
        p.tubo(L_, [((1.0+.36*t**.6)*cos(a), (1.0+.36*t**.6)*sin(a), 1.82-1.45*t**1.8) for t in (0, .1, .25, .45, .7, 1)], .012, 5, color='#e4f0f2')
    for i in range(5):
        a = 2*pi*i/5
        p.tubo(L_, [(.5*t*cos(a), .5*t*sin(a), 2.52+.75*t-1.5*t*t) for t in (0, .2, .4, .6, .8, 1)], .009, 5, color='#e4f0f2')


def letras(p):
    """USAQUÉN, en letras blancas que se paran sobre el muro de ladrillo."""
    hechas = [_glifo(ch, 1.5, .42, .03, 1 if p.sencilla else 5) for ch in 'USAQUÉN']
    aire = .16
    ancho = sum(h[3] for h in hechas)+aire*6
    box(p, 'concreto', 0, 0, .05, ancho+.7, .8, .1, '#b6b0a4', 0 if p.sencilla else .015)
    x = -ancho/2
    for pts, planas, canto, w in hechas:
        q = [(a+x+w/2, b, z+.1) for a, b, z in pts]
        p.malla('esmalte', q, planas, color='#f8f6ef', suave=20)
        p.malla('esmalte', q, canto, color='#dcd8cc', suave=50)
        x += w+aire
    print('letras', round(ancho, 2))


def guirnalda(p):
    """Seis metros de cable con bombillos, que cuelga entre dos postes. Nace en la mitad, a la altura de la punta."""
    n = 6 if p.sencilla else 24
    q = lambda t: (-3+6*t, 0, -.62*4*t*(1-t))
    p.tubo(L_, [q(i/n) for i in range(n+1)], .008 if not p.sencilla else .014, 4, color=NEGRO)
    for i in range(13):
        x, f, z = q((i+.5)/13)
        if not p.sencilla:
            p.torno(L_, (x, f, z-.06), [(.018, 0), (.018, .06)], 7, color=NEGRO)
        p.torno('luz', (x, f, z-.16), [(.001, 0), (.04, .03), (.045, .06), (.018, .1)], 4 if p.sencilla else 9, color='#ffd27a')


def poste(p):
    """Poste de madera para las guirnaldas, metido en una caneca de barro con flores."""
    p.torno(M, (0, 0, -.3), [(.055, 0), (.045, 4.3), (.001, 4.34)], 6 if p.sencilla else 12, color=PALO_V)
    p.torno(L_, (0, 0, -.1), [(.24, 0), (.3, .5), (.34, .54), (.34, .6), (.28, .6), (.26, .5), (0, .5)], 8 if p.sencilla else 20, color='#b06a44')
    if not p.sencilla:
        p.mata((0, 0, .62), (.34, .34, .22), 90, .16, ['#2f5a2c', '#47743a', '#5f8a45'], '#d6497c', 34, semilla=4)
        for z in (3.9, 3.7):
            p.tubo(I, [(.05*cos(2*pi*i/10), .05*sin(2*pi*i/10), z) for i in range(10)], .008, 4, color=NEGRO, cerrado=True)


PARTS = dict(tejidos=tejidos, cuadros=cuadros, ceramica=ceramica, viejeras=viejeras, joyas=joyas, fuente=fuente, letras=letras, guirnalda=guirnalda, poste=poste)
SIN_PISO = ('fuente', 'guirnalda', 'poste', 'letras')
LIMITES = dict(tejidos=(20000, 1800), cuadros=(12000, 1200), ceramica=(26000, 1500), viejeras=(16000, 2400), joyas=(20000, 1500), fuente=(9000, 1400), letras=(9000, 1600), guirnalda=(2200, 480), poste=(3000, 200))
ALCANCE = {}
