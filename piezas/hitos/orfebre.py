"""Orfebrería: láminas repujadas, alambre y fundición a la cera perdida. Cada pieza se hace a su propio tamaño y se agranda con `k`.

`en` es (x, f, z); `giro` la vuelve sobre la vertical y `cab` la recuesta. El material activo queda en `AU[0]`: 'oro' en las salas y 'ofrenda' en el cuarto que se enciende.
"""
from math import atan2, cos, exp, hypot, pi, radians, sin

from sitio import *

AU = ['oro']
TUMBAGA, FINO, PALIDO, COBRE = '#d99a35', '#ecb93f', '#f3d171', '#c27a3a'
TONOS = (FINO, TUMBAGA, PALIDO, FINO, COBRE, TUMBAGA)


def puesto(en, giro=0., k=1., cab=0.):
    """Lleva un punto de la pieza a su lugar."""
    s, c, u, v = sin(radians(giro)), cos(radians(giro)), sin(radians(cab)), cos(radians(cab))
    def q(x, f, z):
        x, f, z = x*k, f*k, z*k
        f, z = f*v-z*u, f*u+z*v
        return en[0]+x*c+f*s, en[1]-x*s+f*c, en[2]+z
    return q


def repujado(p, q, borde, relieve, anillos=6, lados=26, c=FINO, canto=.012):
    """Lámina martillada: `borde(a)` da el contorno y `relieve(u, v, t)` cuánto sale el oro en cada punto."""
    if p.sencilla:
        anillos, lados = 2, max(8, lados//3)
    pts, caras = [q(0, relieve(0, 0, 0), 0)], []
    for i in range(1, anillos+1):
        t = i/anillos
        for j in range(lados):
            a = 2*pi*j/lados
            r = borde(a)*t
            u, v = r*cos(a), r*sin(a)
            pts.append(q(u, relieve(u, v, t), v))
    for j in range(lados):
        caras.append((0, 1+j, 1+(j+1) % lados))
    for i in range(anillos-1):
        o, w = 1+i*lados, 1+(i+1)*lados
        caras += [(o+j, w+j, w+(j+1) % lados, o+(j+1) % lados) for j in range(lados)]
    if canto and not p.sencilla:
        o, w = 1+(anillos-1)*lados, len(pts)
        for j in range(lados):
            a = 2*pi*j/lados
            pts.append(q(borde(a)*.985*cos(a), relieve(borde(a)*cos(a), borde(a)*sin(a), 1)-canto, borde(a)*.985*sin(a)))
        caras += [(o+j, w+j, w+(j+1) % lados, o+(j+1) % lados) for j in range(lados)]
    p.malla(AU[0], pts, caras, color=c, suave=50)


def monte(u, v, x, z, a, b, h):
    """Un bulto suave en (x, z)."""
    return h*exp(-((u-x)/a)**2-((v-z)/b)**2)


def hilo(p, q, pts, r, lados=5, c=FINO, cerrado=False):
    p.tubo(AU[0], [q(*w) for w in pts], r, lados, color=c, cerrado=cerrado)


def bola(p, q, x, f, z, r, c=FINO, n=8, alto=1.):
    m = 3 if p.sencilla else 5
    n = 5 if p.sencilla else n
    pts, caras = [], []
    for i in range(m+1):
        t = pi*i/m
        for j in range(n):
            a = 2*pi*j/n
            pts.append(q(x+r*sin(t)*cos(a), f+r*sin(t)*sin(a), z-r*alto*cos(t)))
    for i in range(m):
        for j in range(n):
            e = (i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j)
            if i == 0:
                e = (e[0], e[2], e[3])
            elif i == m-1:
                e = (e[0], e[1], e[2])
            caras.append(e)
    p.malla(AU[0], pts, caras, color=c, suave=60)


def vuelta(p, q, perfil, n=20, c=FINO, m=None, x=0., f=0.):
    """Cuerpo torneado sobre su eje, en el marco de la pieza."""
    if p.sencilla:
        n = max(6, n//3)
        perfil = perfil if len(perfil) < 6 else [perfil[0], *perfil[2:-2:3], perfil[-1]]
    pts = [q(x+r*cos(2*pi*j/n), f+r*sin(2*pi*j/n), z) for r, z in perfil for j in range(n)]
    caras = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(len(perfil)-1) for j in range(n)]
    p.malla(m or AU[0], pts, caras, color=c, suave=46)


def plancha(p, q, borde, g=.012, c=FINO):
    """Silueta recortada en lámina, con su grueso."""
    n = len(borde)
    pts = [q(x, 0, z) for x, z in borde]+[q(x, g, z) for x, z in borde]
    p.malla(AU[0], pts, [tuple(range(n))[::-1], tuple(range(n, 2*n))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], color=c, suave=25)


# ---- piezas ----

def poporo(p, en, k=1., giro=0., c=FINO):
    """Calabazo quimbaya: cuerpo de cuatro gajos, cuello largo y cuatro esferas en la boca. Mide 24 cm."""
    q = puesto(en, giro, k)
    n, filas = (10 if p.sencilla else 36), [(.042, 0), (.05, .004), (.05, .012), (.036, .02), (.03, .028), (.044, .04), (.066, .058), (.078, .08), (.078, .098), (.066, .118), (.046, .134), (.031, .146), (.027, .158), (.026, .178), (.028, .198), (.034, .212), (.03, .218)]
    if p.sencilla:
        filas = filas[::3]+[filas[-1]]
    pts = []
    for r, z in filas:
        gajo = .1*max(0, 1-abs(z-.09)/.055)
        pts += [q(r*(1+gajo*(abs(cos(2*a))-.55))*cos(a), r*(1+gajo*(abs(cos(2*a))-.55))*sin(a), z) for a in (2*pi*j/n for j in range(n))]
    p.malla(AU[0], pts, [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(len(filas)-1) for j in range(n)]+[tuple(range((len(filas)-1)*n, len(filas)*n))], color=c, suave=50)
    for i in range(4):
        a = pi/4+pi/2*i
        bola(p, q, .036*cos(a), .036*sin(a), .222, .0165, PALIDO, 12)
    if p.sencilla:
        return
    for z, r in ((.142, .0345), (.15, .031), (.2, .0295)):
        hilo(p, q, [(r*cos(2*pi*j/24), r*sin(2*pi*j/24), z) for j in range(24)], .0016*k, 4, PALIDO, True)
    for i in range(28):
        a = 2*pi*i/28
        bola(p, q, .052*cos(a), .052*sin(a), .0075, .0034, PALIDO, 6)


def disco(p, en, r=.1, giro=0., c=FINO, puntos=16, cab=0.):
    q = puesto(en, giro, r, cab)
    anillo = lambda t: .1*(1-t*t)+.05*exp(-((t-.72)/.06)**2)+.16*exp(-(t/.2)**2)
    repujado(p, q, lambda a: 1, lambda u, v, t: anillo(t), 9, 30, c, .03)
    if p.sencilla:
        return
    for i in range(puntos):
        a = 2*pi*i/puntos
        bola(p, q, .87*cos(a), .035, .87*sin(a), .045, PALIDO, 6, .9)
    for i in range(6):
        a = 2*pi*i/6
        bola(p, q, .46*cos(a), .08, .46*sin(a), .08, c, 8)


def mascara(p, en, k=1., giro=0., c=FINO, aro=True):
    """Máscara funeraria con nariguera de media luna y orejeras. Mide 30 cm sin escalar."""
    q = puesto(en, giro, k)
    def cara(u, v, t):
        h = .07*max(0, 1-(u/.125)**2-(v/.165)**2)**.6
        h += monte(u, v, 0, -.005, .016, .045, .03)+monte(u, v, 0, -.035, .024, .014, .018)
        for s in S:
            h += monte(u, v, s*.05, .035, .024, .013, .016)-monte(u, v, s*.05, .035, .022, .003, .012)+monte(u, v, s*.052, .062, .034, .008, .009)+monte(u, v, s*.062, -.03, .024, .03, .008)
        return h+monte(u, v, 0, -.082, .036, .012, .015)-monte(u, v, 0, -.082, .034, .003, .012)
    repujado(p, q, lambda a: (abs(cos(a)/.122)**2.5+abs(sin(a)/.155)**2.5)**-.4, cara, 13, 40, c)
    if aro:
        nariguera(p, q(0, .108, -.062), k*.62, giro, PALIDO, 5)
        for s in S:
            hilo(p, q, [(s*.128, .01, .01), (s*.142, .014, -.005), (s*.142, .014, -.03)], .003*k, 4, c)
            disco(p, q(s*.142, .012, -.062), .034*k, giro, TUMBAGA, 0)
    if p.sencilla:
        return
    for i in range(17):
        a = pi*(.1+.8*i/16)
        bola(p, q, .118*cos(a), .016, .15*sin(a), .0052, PALIDO, 6)


def nariguera(p, en, k=1., giro=0., c=FINO, dijes=7, cab=0.):
    """Media luna con dijes que tiemblan. 14 cm de punta a punta."""
    q = puesto(en, giro, k, cab)
    n = 7 if p.sencilla else 18
    fuera = [(.07*cos(a), .058*sin(a)) for a in (pi+.35+(pi-.7)*i/n for i in range(n+1))]
    dentro = [(.052*cos(a), .012+.03*sin(a)) for a in (2*pi-.3-(pi-.6)*i/n for i in range(n+1))]
    plancha(p, q, fuera+dentro, .004, c)
    if p.sencilla:
        return
    hilo(p, q, [(.064*cos(a), .006, .052*sin(a)) for a in (pi+.4+(pi-.8)*i/16 for i in range(17))], .0014*k, 4, PALIDO)
    for i in range(dijes):
        a = pi+.5+(pi-1)*i/max(1, dijes-1)
        x, z = .07*cos(a), .058*sin(a)
        hilo(p, q, [(x, .003, z), (x, .005, z-.012)], .001*k, 4, c)
        plancha(p, puesto(q(x, .004, z-.02), giro, k), [(.009*cos(b), .011*sin(b)) for b in (2*pi*j/8 for j in range(8))], .002, PALIDO)


def orejera(p, en, k=1., giro=0., c=FINO):
    """Filigrana zenú: abanico de aros y trenzas. 11 cm."""
    q = puesto(en, giro, k)
    for r in ((.052,) if p.sencilla else (.052, .042, .032, .021)):
        hilo(p, q, [(r*cos(a), 0, r*sin(a)) for a in (pi+.2+(pi-.4)*i/14 for i in range(15))], .0022*k, 4, c)
    if p.sencilla:
        return
    for i in range(13):
        a = pi+.25+(pi-.5)*i/12
        z = 1 if i % 2 else -1
        hilo(p, q, [(.018*cos(a), 0, .018*sin(a)), (.03*cos(a+.05*z), .003, .03*sin(a+.05*z)), (.042*cos(a-.05*z), .003, .042*sin(a-.05*z)), (.053*cos(a), 0, .053*sin(a))], .0014*k, 4, PALIDO)
    hilo(p, q, [(-.02, 0, 0), (-.014, .004, .012), (0, .006, .018), (.014, .004, .012), (.02, 0, 0)], .0026*k, 5, c)


def pectoral(p, en, k=1., giro=0., c=FINO, clase=0):
    """Pecho calima en forma de corazón, con su cara al centro y pezones repujados. 28 cm."""
    q = puesto(en, giro, k)
    borde = (lambda a: .125*(1+.2*cos(2*a)+.12*cos(4*a)-.05*sin(3*a))) if clase == 0 else (lambda a: .13*(1+.16*abs(cos(1.5*a+pi/4))-.16*exp(-((a-pi/2)/.35)**2)))
    def cuerpo(u, v, t):
        h = .02*(1-t*t)+.006*exp(-((t-.88)/.05)**2)
        for s in S:
            h += monte(u, v, s*.085, -.012, .024, .024, .02)
            h += monte(u, v, s*.014, .035, .008, .005, .008)
        h += .034*max(0, 1-(u/.036)**2-((v-.022)/.046)**2)**.6+monte(u, v, 0, .018, .006, .016, .012)+monte(u, v, 0, -.004, .013, .004, .007)
        return h
    repujado(p, q, borde, cuerpo, 12, 40, c)
    if p.sencilla:
        return
    nariguera(p, q(0, .052, .004), k*.36, giro, PALIDO, 0)
    for i in range(26):
        a = 2*pi*i/26
        r = borde(a)*.93
        bola(p, q, r*cos(a), .007, r*sin(a), .0032, PALIDO, 5)


def tunjo(p, en, k=1., giro=0., c=TUMBAGA, clase=0):
    """Figura muisca de lámina y alambre. 15 cm."""
    q = puesto(en, giro, k)
    plancha(p, q, [(-.022, 0), (.022, 0), (.034, .062), (.026, .088), (.012, .094), (.017, .112), (.013, .134), (-.013, .134), (-.017, .112), (-.012, .094), (-.026, .088), (-.034, .062)], .003, c)
    if p.sencilla:
        return
    a = k*.0013
    hilo(p, q, [(-.022, .003, 0), (.022, .003, 0), (.034, .003, .062), (.026, .003, .088), (-.026, .003, .088), (-.034, .003, .062)], a, 4, PALIDO, True)
    for s in S:
        hilo(p, q, [(s*.026, .004, .084), (s*.031, .006, .062), (s*.012, .008, .052 if clase % 2 else .06)], a*1.5, 4, PALIDO)
        hilo(p, q, [(s*.01, .004, 0), (s*.011, .006, .02), (s*.013, .005, .036)], a*1.5, 4, PALIDO)
        hilo(p, q, [(s*.0035, .004, .118), (s*.011, .005, .118)], a*1.4, 4, PALIDO)
        hilo(p, q, [(s*.017, .003, .134), (s*.021, .003, .146), (s*.012, .003, .15)], a, 4, PALIDO)
        hilo(p, q, [(s*.012, .004, -.001), (s*.013, .006, -.012), (s*.008, .009, -.013)], a*1.7, 4, c)
    hilo(p, q, [(0, .004, .122), (0, .007, .112)], a*1.5, 4, PALIDO)
    hilo(p, q, [(-.007, .004, .104), (.007, .004, .104)], a*1.3, 4, PALIDO)
    for z in (.074, .08):
        hilo(p, q, [(-.018, .004, z+.006), (0, .007, z-.004), (.018, .004, z+.006)], a, 4, PALIDO)
    if clase:
        hilo(p, q, [(.012, .009, .02), (.014, .009, .1)], a*1.3, 4, c)
        bola(p, q, .0142, .009, .102, .0036, PALIDO, 6)


def casco(p, en, k=1., giro=0., c=FINO):
    """Casco quimbaya: media esfera con dos figuras repujadas. 22 cm de ancho."""
    q = puesto(en, giro, k)
    n = 12 if p.sencilla else 44
    filas = [(1, 0), (1.03, .06), (1, .12), (.99, .3), (.94, .5), (.84, .7), (.66, .87), (.4, .97), (.12, 1.01), (.0, 1.01)]
    if p.sencilla:
        filas = filas[::3]+[filas[-1]]
    pts = []
    for r, z in filas:
        for j in range(n):
            a = 2*pi*j/n
            u, h = atan2(sin(a), cos(a)), .0
            for w in (pi/2, -pi/2):
                d = (a-w+pi) % (2*pi)-pi
                h += .1*exp(-(d/.2)**2-((z-.62)/.1)**2)+.1*exp(-(d/.13)**2-((z-.36)/.16)**2)
                for s in S:
                    h += .06*exp(-((d-s*.3)/.07)**2-((z-.4)/.13)**2)+.05*exp(-((d-s*.12)/.06)**2-((z-.16)/.06)**2)
            pts.append(q(.11*(r+h)*cos(a), .11*(r+h)*sin(a), .115*z))
    p.malla(AU[0], pts, [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(len(filas)-1) for j in range(n)], color=c, suave=50)
    if p.sencilla:
        return
    for z, r, m in ((.012, .1145, 40), (.03, .1095, 0)):
        if m:
            for i in range(m):
                a = 2*pi*i/m
                bola(p, q, r*cos(a), r*sin(a), z, .0032, PALIDO, 5)


def rana(p, en, k=1., giro=0., c=FINO, cab=0.):
    """Rana fundida, 5 cm."""
    q = puesto(en, giro, k, cab)
    bola(p, q, 0, .008, 0, .014, c, 10, 1.45)
    bola(p, q, 0, .01, .02, .0115, c, 8, .85)
    if p.sencilla:
        return
    for s in S:
        bola(p, q, s*.007, .019, .023, .004, PALIDO, 6)
        hilo(p, q, [(s*.01, .008, .012), (s*.023, .01, .02), (s*.026, .003, .03)], .0024*k, 4, c)
        hilo(p, q, [(s*.009, .008, -.012), (s*.026, .012, -.004), (s*.02, .004, -.022), (s*.028, .002, -.027)], .0027*k, 4, c)


def ave(p, en, k=1., giro=0., c=FINO, clase=0, cab=0.):
    """Ave de alas abiertas: cola en abanico, pecho en relieve y pico. 13 cm de ala a ala."""
    q = puesto(en, giro, k, cab)
    if clase == 0:
        medio = [(.008, .036), (.02, .03), (.045, .036), (.066, .026), (.062, .008), (.04, -.002), (.017, -.006), (.012, -.02), (.034, -.056), (.012, -.06)]
    else:  # Mariposa.
        medio = [(.006, .026), (.02, .046), (.052, .052), (.064, .034), (.05, .008), (.026, 0), (.048, -.014), (.044, -.038), (.02, -.036), (.006, -.016)]
    plancha(p, q, medio+[(-x, z) for x, z in medio[::-1]], .004, c)
    if p.sencilla:
        return
    bola(p, q, 0, .008, .002, .011, c, 8, 1.7)
    if clase == 0:
        bola(p, q, 0, .012, .034, .0088, c, 8)
        hilo(p, q, [(0, .018, .036), (0, .032, .03), (0, .036, .02)], [.0045*k, .003*k, .0008*k], 5, PALIDO)
        for s in S:
            bola(p, q, s*.0065, .018, .037, .0024, PALIDO, 5)
            for i in range(4):
                hilo(p, q, [(s*(.018+.012*i), .005, .027), (s*(.02+.013*i), .005, .002+.003*i)], .0012*k, 4, PALIDO)
            for i in range(3):
                hilo(p, q, [(s*.004*i, .005, -.022), (s*(.002+.013*i), .005, -.054)], .0012*k, 4, PALIDO)
    else:
        for s in S:
            hilo(p, q, [(s*.003, .008, .024), (s*.012, .012, .044), (s*.018, .012, .046)], .001*k, 4, PALIDO)
            for x, z, r in ((.042, .034, .008), (.034, -.022, .007)):
                bola(p, q, s*x, .003, z, r, PALIDO, 8)


def baston(p, en, k=1., giro=0., c=FINO, clase=0, cab=0.):
    """Remate de bastón zenú con su ave encima. 30 cm."""
    q = puesto(en, giro, k, cab)
    vuelta(p, q, [(.009, 0), (.012, .004), (.009, .012), (.008, .15), (.011, .156), (.008, .162), (.012, .172), (.013, .18)], 12, c)
    bola(p, q, 0, .0, .196, .015, c, 10, 1.05)
    hilo(p, q, [(0, .008, .2), (0, .03, .216 if clase else .206), (0, .046, .206), (0, .056, .19)], [.009*k, .0075*k, .006*k, .0012*k], 6, c)
    hilo(p, q, [(0, -.008, .194), (0, -.036, .19), (0, -.052, .182)], [.01*k, .008*k, .003*k], 6, c)
    if p.sencilla:
        return
    for s in S:
        bola(p, q, s*.0075, .03, .213, .003, PALIDO, 6)
    for i in range(6):
        hilo(p, q, [(.0125*cos(a), .0125*sin(a), .02+.018*i) for a in (2*pi*j/10 for j in range(10))], .0012*k, 4, PALIDO, True)


def collar(p, en, k=1., giro=0., c=FINO, clase=0, n=21):
    """Sarta abierta sobre un busto invisible; al centro van las cuentas grandes. 24 cm de ancho."""
    q = puesto(en, giro, k)
    n = 9 if p.sencilla else n
    for i in range(n):
        t = 2*i/(n-1)-1
        x, z, g = .115*sin(t*1.75)/sin(1.75)*(1 if abs(t) < .9 else .98), -.15*cos(t*1.45), 1-.55*abs(t)
        if clase == 0:
            bola(p, q, x, .006, z, .0088*g+.002, c if i % 2 else PALIDO, 7)
        elif clase == 1:
            if i % 2 == 0:
                rana(p, q(x, 0, z), k*g*.62, giro, c)
            else:
                bola(p, q, x, .004, z, .004, PALIDO, 6)
        else:
            plancha(p, puesto(q(x, .004, z), giro, k), [(-.004*g-.001, .006), (.004*g+.001, .006), (.008*g, -.034*g), (0, -.044*g), (-.008*g, -.034*g)], .003, c if i % 2 else TUMBAGA)
    hilo(p, q, [(.115*sin(t*1.75)/sin(1.75), .003, -.15*cos(t*1.45)) for t in (i/8-1 for i in range(17))], .0012*k, 3, COBRE)


def caracol(p, en, k=1., giro=0., c=FINO, cab=0.):
    """Caracol marino forrado en lámina. 22 cm."""
    q = puesto(en, giro, k, cab)
    n = 14 if p.sencilla else 64
    pts, radios = [], []
    for i in range(n+1):
        t = i/n
        r = .064*(1-t)**1.25+.003
        a = t*2*pi*4.1+.8
        pts.append((r*.82*cos(a), r*.82*sin(a), -.07+.19*t**.82))
        radios.append(k*(.05*(1-t)**1.15+.0035))
    hilo(p, q, pts, radios, 5 if p.sencilla else 10, c)
    if p.sencilla:
        return
    hilo(p, q, [(.038, .036, -.05), (.05, .058, -.085), (.026, .052, -.12), (.004, .02, -.135)], [.022*k, .018*k, .011*k, .004*k], 8, c)
    for i in range(9):
        a = i*.7+.8
        t = i/9*.42
        r = .064*(1-t)**1.25*.82+.05*(1-t)**1.15
        bola(p, q, r*cos(a), r*sin(a), -.07+.19*t**.82+.012, .0062*(1-t), PALIDO, 6)


def murcielago(p, en, k=1., giro=0., c=TUMBAGA):
    """Hombre murciélago tairona: tocado en abanico, visera, nariguera y manos en la cintura. 16 cm."""
    q = puesto(en, giro, k)
    n = 8 if p.sencilla else 26
    fuera = [(.074*cos(a)*(1+.05*(j % 2)), .096+.06*sin(a)*(1+.05*(j % 2))) for j, a in ((j, -.42+(pi+.84)*j/n) for j in range(n+1))]
    plancha(p, q, fuera+[(-.026, .076), (.026, .076)], .004, c)
    bola(p, q, 0, .014, .088, .021, c, 12, 1.05)
    bola(p, q, 0, .012, .036, .024, c, 12, 1.25)
    if p.sencilla:
        return
    for s in S:
        hilo(p, q, [(s*.02, .012, .056), (s*.046, .016, .05), (s*.046, .022, .03), (s*.022, .03, .024)], [.0075*k, .0068*k, .0062*k, .0056*k], 6, c)
        hilo(p, q, [(s*.012, .012, .014), (s*.018, .018, -.004), (s*.017, .014, -.026), (s*.018, .03, -.032)], [.0105*k, .0095*k, .0078*k, .006*k], 6, c)
        bola(p, q, s*.0085, .032, .093, .0036, PALIDO, 7)
        for r in (.018, .012, .006):
            hilo(p, q, [(s*.052+r*cos(a), .006, .104+r*sin(a)) for a in (2*pi*i/12 for i in range(12))], .0014*k, 4, PALIDO, True)
        hilo(p, q, [(s*.021, .018, .084), (s*.026, .016, .078), (s*.026, .016, .07)], .0024*k, 5, PALIDO)
    for r in (.05, .058, .066):
        hilo(p, q, [(r*cos(a), .006, .096+r*.8*sin(a)) for a in (pi*(.02+.96*i/18) for i in range(19))], .0013*k, 4, PALIDO)
    hilo(p, q, [(-.017, .028, .1), (0, .037, .103), (.017, .028, .1)], .003*k, 5, c)
    bola(p, q, 0, .036, .084, .0055, c, 7)
    nariguera(p, q(0, .038, .08), k*.24, giro, PALIDO, 0)
    hilo(p, q, [(-.011, .032, .073), (0, .036, .071), (.011, .032, .073)], .0022*k, 5, PALIDO)
    hilo(p, q, [(.022*cos(a), .012+.024*sin(a), .02) for a in (2*pi*i/16 for i in range(16))], .003*k, 5, PALIDO, True)


def vasija(p, en, k=1., giro=0., c='#9a5b38', clase=0, raya='#e9d6b2'):
    """Cerámica pintada: alcarraza, urna o cuenco."""
    q = puesto(en, giro, k)
    perfiles = ([(.03, 0), (.07, .02), (.1, .07), (.105, .12), (.085, .17), (.05, .2), (.035, .215), (.034, .235), (.046, .25), (.04, .25)],
                [(.04, 0), (.055, .03), (.075, .1), (.082, .2), (.078, .27), (.06, .3), (.064, .315), (.08, .335), (.074, .335)],
                [(.035, 0), (.04, .015), (.07, .04), (.11, .08), (.125, .12), (.118, .122), (.1, .085)])
    vuelta(p, q, perfiles[clase], 24 if raya else 14, c, 'liso')
    if p.sencilla or not raya:
        return
    z, r = ((.12, .106), (.2, .083), (.1, .119))[clase]
    for i in range(18):
        a, b, d = (2*pi*(i+w)/18 for w in (0, .5, 1))
        p.tubo('liso', [q(r*cos(a), r*sin(a), z-.018), q(r*1.005*cos(b), r*1.005*sin(b), z+.018), q(r*cos(d), r*sin(d), z-.018)], .0022*k, 4, color=raya)
    for s in S:
        p.tubo('liso', [q(r*1.002*cos(a), r*1.002*sin(a), z+s*.026) for a in (2*pi*j/24 for j in range(24))], .002*k, 4, color=raya, cerrado=True)
    if clase == 0:
        p.tubo('liso', [q(-.034, 0, .225), q(-.075, 0, .235), q(-.095, 0, .19), q(-.09, 0, .15)], .008*k, 7, color=c)


def figurin(p, en, k=1., giro=0., c=FINO, tocado=False, vara=False):
    """Acompañante de la balsa: cuerpo de lámina, cara de triángulo y brazos de alambre. 4 cm."""
    q = puesto(en, giro, k)
    plancha(p, q, [(-.008, 0), (.008, 0), (.0115, .018), (.009, .025), (-.009, .025), (-.0115, .018)], .005, c)
    plancha(p, q, [(-.0062, .025), (.0062, .025), (.0082, .036), (.005, .0395), (-.005, .0395), (-.0082, .036)], .005, c)
    if p.sencilla:
        return
    for s in S:
        hilo(p, q, [(s*.01, .003, .023), (s*.014, .008, .016), (s*.006, .011, .013)], .0013*k, 4, PALIDO)
        hilo(p, q, [(s*.002, .0055, .034), (s*.0052, .0055, .0345)], .0008*k, 4, PALIDO)
        hilo(p, q, [(s*.0045, .003, .0), (s*.005, .007, -.003)], .0022*k, 4, c)
    # Contorno de cuerda alrededor de la lámina, por las dos caras, y la cara de alambre.
    for f, w in ((.0031, PALIDO), (-.0031, c)):
        hilo(p, q, [(-.008, f, 0), (.008, f, 0), (.0115, f, .018), (.009, f, .025), (-.009, f, .025), (-.0115, f, .018)], .0009*k, 5, w, True)
        hilo(p, q, [(-.0062, f, .0255), (.0062, f, .0255), (.0082, f, .036), (.005, f, .0395), (-.005, f, .0395), (-.0082, f, .036)], .0009*k, 5, w, True)
    hilo(p, q, [(0, .0045, .0355), (0, .0062, .0305)], .001*k, 5, PALIDO)
    hilo(p, q, [(-.0026, .0052, .0282), (.0026, .0052, .0282)], .0008*k, 4, PALIDO)
    for j in range(3 if tocado else 1):
        hilo(p, q, [(-.0088+.0018*j, .0046, .0225-.0012*j), (0, .0054, .0175-.0036*j), (.0088-.0018*j, .0046, .0225-.0012*j)], .0008*k, 4, PALIDO)
    if tocado:
        for s in S:
            bola(p, q, s*.0094, .001, .0312, .0019, PALIDO, 7)
        hilo(p, q, [(-.0066, .0042, .0385), (0, .005, .0392), (.0066, .0042, .0385)], .0013*k, 5, PALIDO)
        hilo(p, q, [(-.0068, -.004, .0385), (.0068, -.004, .0385)], .0013*k, 5, PALIDO)
    if tocado:
        for i in range(7):
            a = pi*(.12+.76*i/6)
            hilo(p, q, [(.005*cos(a), .002, .038+.003*sin(a)), (.012*cos(a), .002, .04+.011*sin(a))], .0011*k, 4, PALIDO)
            bola(p, q, .0128*cos(a), .002, .0405+.0118*sin(a), .0014, FINO, 6)
    if vara:
        hilo(p, q, [(.007, .012, -.002), (.0075, .012, .05)], .0009*k, 4, TUMBAGA)
        plancha(p, puesto(q(.0075, .012, .044), giro, k), [(0, .006), (.007, .004), (.007, -.003), (0, -.001)], .0012, PALIDO)


def balsa(p, en, k=1., giro=0.):
    """La balsa muisca: ovillos de tronco en los bordes, el cacique con su tocado en el trono y su gente alrededor. 20 cm de largo."""
    q = puesto(en, giro, k)
    a, b, n = .097, .05, (10 if p.sencilla else 40)
    borde = [(a*cos(t), b*sin(t), .004) for t in (2*pi*i/n for i in range(n))]
    for r, z in ((1, .004), (.93, .009), (.86, .005)):
        hilo(p, q, [(x*r, f*r, z) for x, f, _ in borde], .0042*k, 6, TUMBAGA if r < 1 else FINO, True)
    for i in range(-7, 8):
        x = i*.0115
        w = b*.86*(1-(x/(a*.88))**2)**.5 if abs(x) < a*.86 else 0
        if w:
            hilo(p, q, [(x, -w, .004), (x, w, .004)], .0043*k, 4 if p.sencilla else 6, FINO if i % 2 else TUMBAGA)
    if not p.sencilla:
        for i in range(12):
            t = 2*pi*(i+.5)/12
            x, f = a*1.02*cos(t), b*1.04*sin(t)
            hilo(p, q, [(x+.006*(1-j/16)*cos(j*.9), f+.006*(1-j/16)*sin(j*.9), .0085) for j in range(17)], .0009*k, 4, PALIDO)
    # El cacique, al doble de alto, sobre su asiento.
    vuelta(p, q, [(.014, .006), (.015, .012), (.012, .013), (.012, .018), (.0145, .019), (.0145, .022), (.0, .022)], 14, TUMBAGA, None, -.018)
    figurin(p, q(-.018, 0, .025), k*1.9, giro, FINO, True)
    if not p.sencilla:
        for s in S:
            hilo(p, q, [(-.018+s*.03, -.006, .006), (-.018+s*.031, -.006, .07)], .0013*k, 4, FINO)
            plancha(p, puesto(q(-.018+s*.031, -.006, .066), giro, k), [(-.008, -.008), (.008, -.008), (.01, .008), (-.01, .008)], .0015, PALIDO)
            for j in range(4):
                bola(p, q, -.018+s*.031+(j-1.5)*.005, -.004, .076, .0022, PALIDO, 5)
    for i, (x, f, g) in enumerate(((-.07, .012, 60), (-.066, -.016, 120), (-.045, .031, 20), (-.044, -.031, 160), (.012, .034, -10), (.012, -.034, 190), (.036, .026, -30), (.036, -.026, 210), (.054, .01, -80), (.054, -.012, -100), (.074, .0, -90))):
        figurin(p, q(x, f, .012), k*(.86+.1*(i % 3)), giro+g, TUMBAGA if i % 2 else FINO, i % 4 == 0, i % 3 == 1)


def turno(p, desde, v):
    """Anota cuándo le toca encenderse a lo que se agregó desde la parte `desde`."""
    for i in range(desde, len(p.partes)):
        me, mat, _, *resto = p.partes[i]
        p.partes[i] = (me, mat, max(0, min(1, v)), *resto)


def tolima(p, en, k=1., giro=0., c=PALIDO):
    """Figura tolima: hombre recortado en ángulos, con remate de media luna. 24 cm."""
    q = puesto(en, giro, k)
    medio = [(.012, .118), (.02, .098), (.014, .084), (.052, .088), (.094, .06), (.1, .03), (.084, .028), (.076, .046), (.04, .058), (.026, .036), (.03, .012), (.066, -.002), (.074, -.034), (.058, -.034), (.052, -.016), (.018, -.02), (.014, -.056), (.046, -.09), (.05, -.112), (.018, -.088)]
    plancha(p, q, medio+[(-x, z) for x, z in medio[::-1]], .005, c)
    if p.sencilla:
        return
    for s in S:
        hilo(p, q, [(s*.004, .007, .1), (s*.012, .007, .102)], .0014*k, 4, TUMBAGA)
        for i in range(5):
            hilo(p, q, [(s*(.02+.009*i), .007, .08-.004*i), (s*(.018+.009*i), .007, .064-.003*i)], .0013*k, 4, TUMBAGA)
    for i in range(4):
        hilo(p, q, [(-.018, .007, .05-.018*i), (.018, .007, .05-.018*i)], .0014*k, 4, TUMBAGA)


class Leve:
    """La misma pieza hecha con el nivel sencillo, para las que se ven de a cientos."""
    sencilla = True

    def __init__(self, p):
        self.p = p

    def __getattr__(self, n):
        return getattr(self.p, n)
