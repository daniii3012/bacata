"""Objetos de calle, plantas, animales y muebles. Uso: blender -b -P piezas/calle/menudo.py"""
import math, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from taller import Pieza, escribir

P, M, S, H, L, T, C = 'pintada', 'madera', 'piedra', 'hierro', 'liso', 'tela', 'adobe'
BARRO, HOJAS, GERANIO = '#e8a07c', ['#4d7a36', '#6c9440', '#3c6430', '#86a64c'], '#d23a34'
circ = lambda r, n, a0=0, a1=360: [(r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
roleo = lambda x, f, z, r, vueltas=1.6, s=1, a0=0: [(x, f + s * r * (1 - t / 22) * math.cos(a0 + t * vueltas * .29), z + r * (1 - t / 22) * math.sin(a0 + t * vueltas * .29)) for t in range(22)]


def linterna(p, x, f, z, k=1):
    """Farol de cuatro caras con cúpula y vidrio encendido."""
    p.torno(H, (x, f, z - .02 * k), [(.045 * k, 0), (.1 * k, .02 * k), (.1 * k, .045 * k)], 4, giro=45).torno('luz', (x, f, z + .03 * k), [(.085 * k, 0), (.125 * k, .29 * k)], 4, giro=45, color='#ffd48a')
    for i in range(4): a = math.radians(45 + 90 * i); p.tubo(H, [(x + .098 * k * math.cos(a), f + .098 * k * math.sin(a), z + .02 * k), (x + .14 * k * math.cos(a), f + .14 * k * math.sin(a), z + .33 * k)], .009 * k, 4)
    p.torno(H, (x, f, z + .32 * k), [(.17 * k, 0), (.17 * k, .02 * k), (.1 * k, .1 * k), (.085 * k, .15 * k), (.05 * k, .17 * k), (.045 * k, .21 * k), (.018 * k, .23 * k), (.028 * k, .26 * k), (0, .3 * k)], 4, giro=45, suave=20)


def farol_pared(p):
    p.placa(H, (0, 0, -.28), [(-.045, 0), (.045, 0), (.06, .1), (.045, .5), (0, .56), (-.045, .5), (-.06, .1)], .018)
    p.tubo(H, [(0, .01, .14), (0, .2, .2), (0, .42, .17), (0, .56, .06)], .013, 6).tubo(H, [(0, .01, -.18), (0, .13, -.1), (0, .3, .04), (0, .4, .15)], .01, 5).tubo(H, roleo(0, .2, .06, .07), .007, 4, fino=True).tubo(H, [(0, .56, .06), (0, .56, .0)], .008, 4)
    linterna(p, 0, .56, -.52, 1.02); p.tubo(H, [(0, .56, 0), (0, .56, -.2)], .007, 4)


def farol_piso(p):
    p.torno(H, (0, 0, 0), [(.2, 0), (.2, .06), (.15, .09), (.13, .2), (.15, .24), (.09, .3), (.075, .62), (.1, .66), (.06, .72), (.05, 1.5), (.065, 1.54), (.045, 1.6), (.038, 2.5), (.07, 2.54), (.07, 2.58), (.03, 2.62)], 12)
    for s in (-1, 1): p.tubo(H, [(s * .03, 0, 2.34), (s * .2, 0, 2.38), (s * .3, 0, 2.34)], .012, 5, fino=True)
    linterna(p, 0, 0, 2.64, 1.25)


def maceta(p, x, f, z, r, alto=None, color=BARRO):
    h = alto or r * 1.7; p.torno(L, (x, f, z), [(r * .62, 0), (r * .66, .01), (r * .9, h * .78), (r, h * .8), (r * 1.04, h * .9), (r, h), (r * .88, h), (r * .84, h * .9)], 14, color='#b4623f' if color == BARRO else color, tapas=False).torno('tierra', (x, f, z + h * .88), [(r * .86, 0), (0, .02)], 10)
    return z + h


def macetas(p):
    for x, f, r, flor in ((-.3, .24, .17, GERANIO), (.12, .2, .21, '#e27ba0'), (.46, .28, .13, '#f0c23a')): z = maceta(p, x, f, 0, r); p.mata((x, f, z + r * .95), (r * 1.25, r * 1.25, r * 1.1), int(520 * r), .1, HOJAS, flor, int(150 * r), semilla=x)


def maceta_balcon(p):
    """Matera larga que cuelga de la baranda, con geranios desbordados."""
    p.caja(M, (0, .1, -.1), (.86, .17, .17), bisel=.012).mata((0, .13, .1), (.46, .17, .16), 120, .1, HOJAS, GERANIO, 46).mata((0, .24, -.12), (.42, .08, .2), 70, .09, HOJAS, GERANIO, 22, caida=.8, semilla=2)
    for x in (-.32, .32): p.tubo(H, [(x, .0, .02), (x, .03, -.02), (x, .03, -.2), (x, .18, -.2)], .008, 4, fino=True)


def buganvilla(p):
    """Tronco retorcido pegado al muro que estalla arriba."""
    p.tubo(M, [(0, .12, 0), (.06, .1, .5), (-.05, .09, 1.1), (.08, .1, 1.7), (-.02, .12, 2.3), (.2, .14, 2.8)], [.055, .05, .042, .038, .03, .02], 6).tubo(M, [(-.05, .09, 1.1), (-.3, .1, 1.7), (-.55, .13, 2.2)], [.035, .026, .016], 5)
    for i, (x, f, z, a, b, n) in enumerate(((.1, .3, 2.75, .75, .5, 330), (-.65, .24, 2.35, .55, .4, 190), (.75, .24, 2.5, .5, .36, 160), (.2, .34, 3.15, .7, .3, 170))): p.mata((x, f, z), (a, .3, b), n, .13, ['#466d33', '#5f8a3c'], '#d8398a', int(n * .62), caida=.35, semilla=i)


def hiedra(p):
    for i in range(7): x = p.azar.uniform(-.9, .9); z = i * .34 + .1; p.mata((x * (1 - i / 11), .05, z), (.5, .05, .3), 95, .11, ['#33582c', '#446e34', '#557f3c'], semilla=i)


def arbol(p):
    """Árbol viejo de plaza: tronco ancho y copa por racimos."""
    p.tubo(M, [(0, 0, -.1), (.02, 0, .3), (.1, .05, 1.1), (.02, .1, 1.9), (.12, .02, 2.6)], [.3, .22, .18, .16, .13], 9)
    ramas = [((1.3, .4, 3.7), .1), ((-1.2, .7, 3.6), .1), ((.4, -1.3, 3.8), .09), ((-.4, 1.1, 4.3), .07), ((-.7, -.8, 4.2), .07), ((.3, .1, 4.8), .07)]
    for i, ((x, f, z), r) in enumerate(ramas): p.tubo(M, [(.06, .05, 2.0 + .1 * i), (x * .45, f * .45, 2.6 + i * .08), (x, f, z)], [r, r * .7, r * .35], 6).mata((x, f, z + .25), (1.1, 1.05, .78), 760, .16, ['#4a7232', '#5f8a3a', '#7da24a', '#39602c'], semilla=i)


def barril(p):
    n = 14; perfil = [(.25, 0), (.29, .16), (.31, .4), (.29, .64), (.25, .8)]
    if p.sencilla: p.torno(M, (0, 0, 0), perfil, 20)
    else:
        for i in range(n): p.torno(M, (0, 0, 0), perfil, 2, arco=(360 * i / n + .7, 360 * (i + 1) / n - .7))
    for z, r in ((.07, .271), (.22, .302), (.58, .302), (.73, .271)): p.torno(H, (0, 0, z - .02), [(r, 0), (r + .006, 0), (r + .006, .045), (r, .045)], 18)
    p.torno(M, (0, 0, .76), [(.245, 0), (.245, .012), (0, .013)], 14)


def banca(p):
    for i in range(4): p.caja(P, (0, .08 + i * .105, .45), (1.6, .085, .035), bisel=.008)
    for i in range(3): p.caja(P, (0, .02 - i * .025, .58 + i * .12), (1.6, .03, .085), cabeceo=-10, bisel=.008)
    for x in (-.66, .66): p.tubo(H, [(x, .46, 0), (x, .42, .22), (x, .47, .42), (x, .1, .42), (x, .03, .55), (x, -.05, .9)], .018, 6).tubo(H, [(x, 0, 0), (x, .09, .2), (x, .06, .42)], .018, 6).tubo(H, [(x, .03, .6), (x, .3, .64), (x, .46, .58), (x, .47, .42)], .013, 5)


def mesa(p):
    p.torno(M, (0, 0, .7), [(.4, 0), (.41, .01), (.41, .03), (.4, .04), (0, .04)], 18).torno(M, (0, 0, .05), [(.05, 0), (.05, .1), (.035, .14), (.055, .26), (.035, .38), (.045, .6), (.09, .65)], 10)
    for i in range(3): a = 120 * i; p.caja(M, (.15 * math.cos(math.radians(a)), .15 * math.sin(math.radians(a)), .06), (.36, .06, .06), giro=-a, bisel=.012)
    p.torno(L, (.12, .1, .74), [(.034, 0), (.045, .03), (.042, .08), (.048, .1), (.042, .1), (.036, .03)], 10, color='#8b4a2c').torno(L, (-.13, -.06, .74), [(.034, 0), (.045, .03), (.042, .08), (.048, .1), (.042, .1), (.036, .03)], 10, color='#8b4a2c', fino=True)


def butaco(p):
    p.torno(M, (0, 0, .42), [(.16, 0), (.17, .015), (.16, .04), (0, .035)], 12)
    for i in range(3): a = math.radians(120 * i + 30); p.tubo(M, [(.09 * math.cos(a), .09 * math.sin(a), .43), (.17 * math.cos(a), .17 * math.sin(a), 0)], [.02, .016], 6)
    p.tubo(M, [(.13 * math.cos(math.radians(120 * i + 30)), .13 * math.sin(math.radians(120 * i + 30)), .2) for i in range(3)], .009, 4, cerrado=True, fino=True)


def silla(p):
    for x in (-.18, .18): p.caja(M, (x, .17, .22), (.036, .036, .44)).caja(M, (x, -.17, .46), (.036, .036, .92), cabeceo=-3)
    p.caja(T, (0, 0, .45), (.42, .4, .03), color='#c9a468').caja(M, (0, .18, .4), (.38, .025, .05)).caja(M, (0, -.17, .4), (.38, .025, .05))
    for z in (.62, .74, .86): p.caja(M, (0, -.185, z), (.34, .018, .06), cabeceo=-3)
    for z in (.14, .24): p.caja(M, (0, .17, z), (.34, .018, .02), fino=True)


def guacal(p, x, f, z, giro=0, w=.5, d=.34, h=.27):
    m = p.marco.copy(); p.marco = m @ Pieza._local(x, f, z, giro)
    for sx in (-1, 1):
        for sf in (-1, 1): p.caja(M, (sx * (w / 2 - .02), sf * (d / 2 - .02), h / 2), (.03, .03, h), bisel=.003)
    for i in range(3):
        zz = .04 + i * (h - .06) / 2
        for sf in (-1, 1): p.caja(M, (0, sf * d / 2, zz), (w, .01, .062), bisel=.002)
        for sx in (-1, 1): p.caja(M, (sx * w / 2, 0, zz), (.01, d, .062), bisel=.002)
    p.caja(M, (0, 0, .02), (w - .02, d - .02, .012), bisel=0); return m


def guacales(p):
    m = guacal(p, -.2, .22, 0, 4)
    for i in range(9): p.torno(L, (-.17 + (i % 5) * .085, -.08 + (i // 5) * .13, .19 + (i % 2) * .02), [(.001, 0), (.035, .015), (.045, .045), (.035, .075), (.001, .09)], 8, color=['#e08a2a', '#d8772a', '#e29b3a'][i % 3])
    p.marco = m; m = guacal(p, .36, .2, 0, -9); p.marco = m; m = guacal(p, .3, .2, .275, 6)
    for i in range(6): p.torno(L, (-.15 + (i % 3) * .14, -.06 + (i // 3) * .12, .03), [(.034, 0), (.036, .02), (.036, .17), (.014, .23), (.013, .29), (.017, .3)], 8, color=['#2f5a34', '#5a3a1c', '#38633f'][i % 3])
    p.marco = m


def canasto(p):
    n = 16; perfil = [(.17, 0), (.21, .1), (.24, .22)]
    for j in range(8): z = .015 + j * .028; r = .17 + z * .32; p.tubo(M, [((r + (.006 if (i + j) % 2 else -.006)) * math.cos(2 * math.pi * i / n), (r + (.006 if (i + j) % 2 else -.006)) * math.sin(2 * math.pi * i / n), z) for i in range(n)], .014, 5, cerrado=True, color='#ffe2b0')
    p.tubo(M, [(.24 * math.cos(t), 0, .22 + .24 * math.sin(t)) for t in [math.pi * i / 10 for i in range(11)]], .013, 5, color='#ffe2b0').torno(T, (0, 0, .15), [(.2, 0), (.2, .05), (.1, .09), (0, .1)], 12, color='#e8ddc8')
    for i in range(7): a = i * .9; p.torno(L, (.1 * math.cos(a) * (i > 0), .1 * math.sin(a) * (i > 0), .21 + (.03 if i == 0 else 0)), [(.001, 0), (.05, .01), (.062, .03), (.045, .06), (.001, .07)], 8, color=['#c98c44', '#b87a34', '#d59b52'][i % 3])


def moya(p):
    """Vasija grande de barro para fermentar la chicha."""
    p.torno(L, (0, 0, 0), [(.12, 0), (.16, .02), (.3, .22), (.37, .45), (.34, .66), (.22, .8), (.17, .85), (.17, .9), (.23, .97), (.22, .985), (.18, .96), (.15, .88)], 20, color='#9a5636')
    for z, r in ((.52, .372), (.56, .366)): p.torno(L, (0, 0, z), [(r, 0), (r + .006, .008), (r, .016)], 20, color='#5e2e1e', fino=True)
    for s in (-1, 1): p.tubo(L, [(s * .3, 0, .72), (s * .4, 0, .74), (s * .39, 0, .62), (s * .345, 0, .58)], .02, 6, color='#8c4c30')


def mucura(p):
    p.torno(L, (0, 0, 0), [(.07, 0), (.15, .08), (.18, .18), (.14, .28), (.055, .35), (.045, .48), (.07, .53), (.06, .53), (.035, .47)], 16, color='#b56a42').tubo(L, [(.05, 0, .46), (.13, 0, .44), (.15, 0, .3)], .014, 6, color='#a85f3a')


def bicicleta(p):
    """Bicicleta de panadería recostada en el muro, con canasto."""
    p.mover(ladeo=0, cabeceo=-9, f=.36)
    R = .34
    for x in (-.55, .55):
        p.tubo(L, [(x + R * math.cos(t), 0, R + R * math.sin(t)) for t in [2 * math.pi * i / 26 for i in range(26)]], .019, 6, cerrado=True, color='#26211f').tubo(H, [(x + (R - .025) * math.cos(t), 0, R + (R - .025) * math.sin(t)) for t in [2 * math.pi * i / 20 for i in range(20)]], .009, 4, cerrado=True, color='#ffffff')
        for i in range(12): a = math.pi * i / 6; p.tubo(H, [(x, (-.02 if i % 2 else .02), R), (x + (R - .03) * math.cos(a), 0, R + (R - .03) * math.sin(a))], .0025, 3, fino=True)
        p.tubo(H, [(x, -.05, R), (x, .05, R)], .022, 6); p.tubo(P, [(x + (R + .035) * math.cos(t), 0, R + (R + .035) * math.sin(t)) for t in [math.radians(20 + 14 * i) for i in range(11)]], .012, 4)
    a, b, c, d = (-.55, 0, R), (-.12, 0, .3), (-.28, 0, .84), (.36, 0, .86)
    for q in ((a, b), (b, c), (a, c), (c, d), (b, (.4, 0, .74)), ((.55, 0, R), (.38, 0, .8)), ((.38, 0, .8), (.34, 0, .98))): p.tubo(P, list(q), .016, 6)
    p.tubo(H, [(.18, -.26, 1.0), (.3, -.22, 1.04), (.34, 0, 1.0), (.3, .22, 1.04), (.18, .26, 1.0)], .011, 5).caja(L, (-.3, 0, .92), (.26, .15, .05), bisel=.02, color='#4a2c1c').torno(H, (-.12, 0, .3), [(.09, -.01), (.09, .01)], 14, cabeceo=90).tubo(H, [(-.12, .09, .3), (-.02, .11, .2)], .009, 4)
    for j in range(6): z = .92 + j * .035; p.tubo(M, [(.62 + sx * .17, sf * .15, z) for sx, sf in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .012, 4, cerrado=True, color='#ffe2b0')
    for i in range(5): p.torno(L, (.52 + (i % 3) * .1, -.05 + (i // 3) * .1, 1.02), [(.001, 0), (.05, .02), (.05, .07), (.001, .1)], 8, color='#c98c44', fino=True)


def contador(p):
    p.caja(H, (0, .07, 0), (.3, .14, .4), color='#c8c4bc').caja('vidrio', (0, .142, .06), (.16, .006, .13), bisel=0).tubo(H, [(.06, .07, -.2), (.06, .05, -1.3)], .014, 5).tubo(H, [(-.06, .07, .2), (-.06, .03, .9), (-.06, .03, 2.0)], .012, 5)


def bajante(p):
    """Canal y tubo de lluvia, de un metro; se apilan."""
    p.tubo(H, [(0, .08, 0), (0, .08, 1.0)], .045, 8, color='#d8a890').torno(H, (0, .08, .93), [(.052, 0), (.055, .03), (.052, .06)], 8, color='#d8a890').caja(H, (0, .03, .5), (.13, .06, .025), bisel=.003, fino=True)


def tapa(p):
    p.torno(H, (0, 0, -.02), [(.36, 0), (.36, .03), (.31, .03), (.31, .024), (0, .024)], 22)
    for i in range(3): p.torno(H, (0, 0, .002), [(.08 + i * .09, 0), (.08 + i * .09, .008), (.1 + i * .09, .008), (.1 + i * .09, 0)], 20, fino=True)


def bolardo(p): p.torno(S, (0, 0, -.1), [(.15, 0), (.15, .42), (.13, .46), (.12, .6), (.15, .64), (.15, .68), (.12, .74), (.06, .8), (0, .81)], 14)


def caneca(p):
    for i in range(16): a = 360 * i / 16; p.caja(M, (.22 * math.cos(math.radians(a)), .22 * math.sin(math.radians(a)), .42), (.012, .07, .68), giro=-a, bisel=.003)
    for z in (.14, .68): p.torno(H, (0, 0, z), [(.228, 0), (.236, 0), (.236, .03), (.228, .03)], 16)
    p.torno(H, (0, 0, .02), [(.05, 0), (.05, .1), (.2, .1)], 10).torno(L, (0, 0, .74), [(.2, 0), (.235, .02), (.23, .05), (.17, .05)], 16, color='#2e3a34')


def carrito_obleas(p):
    """Carro de obleas: madera pintada, frascos, sombrilla y letrero."""
    p.caja(P, (0, 0, .72), (1.2, .62, .5), bisel=.015).caja(M, (0, 0, .99), (1.32, .74, .04), bisel=.012).caja('panete', (0, .315, .72), (.98, .012, .34), bisel=.004, color='#f3e3b8')
    for x in (-.4, .4): p.tubo(M, [(x + .3 * math.cos(t), .37, .31 + .3 * math.sin(t)) for t in [2 * math.pi * i / 18 for i in range(18)]], .024, 6, cerrado=True); [p.tubo(M, [(x, .37, .31), (x + .29 * math.cos(math.pi * i / 4), .37, .31 + .29 * math.sin(math.pi * i / 4))], .011, 4, fino=True) for i in range(8)]; p.torno(M, (x, .4, .31), [(.05, 0), (.05, .04), (0, .05)], 10, cabeceo=90)
    for x in (-.4, .4): p.tubo(M, [(x, -.28, .5), (x, -.28, 0)], .025, 5)
    p.tubo(M, [(-.6, -.2, .84), (-.95, -.2, .92)], .018, 5).tubo(M, [(-.6, .2, .84), (-.95, .2, .92)], .018, 5).tubo(M, [(-.95, -.26, .92), (-.95, .26, .92)], .02, 6)
    for i, c in enumerate(('#8a4a1e', '#c0392b', '#efe3c4', '#5b2f6d', '#d9892b', '#8a4a1e')): x = -.46 + (i % 3) * .2; f = .2 - (i // 3) * .22; p.torno(L, (x, f, 1.01), [(.06, 0), (.066, .02), (.066, .13), (.05, .16)], 10, color=c).torno(L, (x, f, 1.17), [(.054, 0), (.054, .03), (0, .035)], 10, color='#d8d2c4')
    for i in range(5): p.torno(L, (.32, .1, 1.01 + i * .014), [(.13, 0), (.13, .009), (0, .01)], 16, color='#e8cf95' if i % 2 else '#dfc080')
    p.tubo(M, [(.1, -.22, .5), (.1, -.22, 2.35)], .02, 6); n = 8; R = 1.15
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; q = lambda t, r, z: (.1 + r * math.cos(t), -.22 + r * math.sin(t), z); m = (a + b) / 2; col = '#c23b2e' if i % 2 else '#f0e4c8'
        p.malla(T, [q(a, 0, 2.42), q(a, R * .55, 2.27), q(b, R * .55, 2.27), q(a, R, 2.02), q(m, R * .96, 2.05), q(b, R, 2.02), q(a, R * 1.005, 1.9), q(m, R * .965, 1.86), q(b, R * 1.005, 1.9)], [(0, 1, 2), (1, 3, 4, 5, 2), (3, 6, 7, 4), (4, 7, 8, 5)], color=col); p.tubo(M, [(.1, -.22, 2.4), q(a, R * .55, 2.25), q(a, R, 2.0)], .008, 4, fino=True)


def pizarra(p):
    for s in (-1, 1): p.caja(M, (0, .16 + s * .13, .46), (.6, .025, .92), cabeceo=s * 14, bisel=.006).caja(L, (0, .16 + s * .145, .49), (.5, .025, .74), cabeceo=s * 14, bisel=0, color='#26312c')


def guirnalda(p):
    """Cuerda de bombillos de un metro de luz: se estira de muro a muro."""
    y = lambda t: -.34 * 4 * t * (1 - t); n = 18; p.tubo(L, [(-.5 + i / n, 0, y(i / n)) for i in range(n + 1)], [.003] * (n + 1), 4, color='#1c1a19')
    for i in range(7): t = (i + .5) / 7; p.torno(L, (-.5 + t, 0, y(t) - .055), [(.007, 0), (.007, .05)], 6, color='#1c1a19').torno('luz', (-.5 + t, 0, y(t) - .14), [(.001, 0), (.012, .015), (.014, .045), (.007, .09)], 7, color='#ffcf86')


def ruana(p):
    """Ruana doblada sobre la baranda."""
    cols = ['#7a2f2a', '#c9a36a', '#7a2f2a', '#3b3f55', '#c9a36a', '#7a2f2a']
    for i, c in enumerate(cols): x = -.42 + i * .168; p.moldura(T, (x + .084, 0, 0), [(-.05, -.42), (-.045, -.1), (-.03, .015), (.02, .035), (.06, .01), (.075, -.2), (.09, -.62), (.075, -.62), (.06, -.2), (.045, 0), (.018, .018), (-.02, 0), (-.032, -.1), (-.036, -.42)], .168, color=c)
    for i in range(22): x = -.41 + i * .039; p.tubo(T, [(x, .083, -.62), (x + p.azar.uniform(-.01, .01), .085, -.69)], .004, 3, color='#c9a36a', fino=True)


def gato(p, sentado=True):
    c = '#5a4636'; k = '#e9dcc6'
    p.torno(L, (0, 0, 0), [(.001, 0), (.09, .01), (.105, .07), (.09, .16), (.06, .24), (.045, .27)], 12, color=c).torno(L, (0, .05, .24), [(.001, 0), (.045, .015), (.06, .05), (.05, .085), (.001, .105)], 12, color=c)
    for s in (-1, 1): p.malla(L, [(s * .015, .05, .325), (s * .055, .05, .305), (s * .045, .06, .375), (s * .035, .075, .31)], [(0, 1, 2), (1, 3, 2), (3, 0, 2)], color=c, suave=10).tubo(L, [(s * .04, .06, .16), (s * .035, .1, .02)], [.024, .018], 6, color=k).torno(L, (s * .022, .105, .29), [(.001, 0), (.008, .004), (.001, .008)], 6, color='#b9c94a', fino=True)
    p.torno(L, (0, .075, .1), [(.001, 0), (.04, .02), (.045, .07), (.001, .13)], 8, color=k).tubo(L, [(0, -.08, .02), (.08, -.1, .02), (.16, -.02, .02), (.15, .09, .025)], [.022, .02, .017, .01], 6, color=c)


def perro(p):
    """Criollo echado al sol."""
    c, k = '#b98a52', '#efe1c6'
    p.tubo(L, [(-.34, 0, .11), (-.24, 0, .13), (0, .02, .14), (.2, .02, .15), (.32, .01, .2)], [.07, .115, .12, .12, .085], 10, color=c).tubo(L, [(.28, .01, .2), (.4, .02, .27)], [.075, .06], 8, color=c).torno(L, (.43, .02, .22), [(.001, 0), (.06, .02), (.074, .07), (.055, .12), (.001, .14)], 10, color=c).tubo(L, [(.47, .02, .27), (.58, .03, .25), (.61, .03, .245)], [.042, .032, .022], 8, color=k).torno(L, (.615, .03, .235), [(.001, 0), (.014, .01), (.001, .022)], 6, color='#1d1816')
    for s in (-1, 1): p.malla(L, [(.4, .02 + s * .055, .345), (.45, .02 + s * .06, .34), (.43, .02 + s * .105, .26), (.39, .02 + s * .09, .28)], [(0, 1, 2, 3)], color='#7e5a33').tubo(L, [(.26, s * .08, .1), (.42, s * .1, .035), (.52, s * .1, .03)], [.045, .03, .026], 6, color=c).tubo(L, [(-.26, s * .1, .1), (-.14, s * .15, .06), (-.26, s * .17, .03), (-.12, s * .18, .025)], [.075, .05, .03, .024], 6, color=c)
    p.tubo(L, [(-.38, 0, .1), (-.5, .06, .04), (-.55, .18, .03)], [.03, .022, .012], 6, color=c)


def paloma(p):
    c = '#8b909b'; p.tubo(L, [(0, -.14, .1), (0, -.07, .115), (0, .02, .13), (0, .075, .155), (0, .085, .19)], [.018, .042, .052, .038, .024], 8, color=c).torno(L, (0, .095, .185), [(.001, 0), (.022, .008), (.026, .024), (.001, .046)], 8, color='#5e6f7a').malla(L, [(-.006, .118, .208), (.006, .118, .208), (0, .148, .2), (0, .12, .2)], [(0, 1, 2), (1, 3, 2), (3, 0, 2)], color='#3b3430').tubo(L, [(0, .06, .15), (0, .078, .172)], [.036, .03], 8, color='#4d7a6c', fino=True)
    for s in (-1, 1): p.malla(L, [(s * .03, .05, .15), (s * .054, 0, .12), (s * .02, -.17, .1), (s * .035, -.04, .16)], [(0, 1, 2, 3)], color='#6d727d').tubo(L, [(s * .018, .01, .09), (s * .02, .015, 0)], .004, 4, color='#b5553c')


def malabarista(p):
    """Figura verde que camina por los tejados del barrio."""
    c = '#5f8f74'; t = lambda q, r, n=8: p.tubo(L, q, r, n, color=c)
    t([(0, 0, .92), (.02, 0, 1.1), (.05, 0, 1.36), (.05, 0, 1.46)], [.12, .11, .14, .06]); p.torno(L, (.06, 0, 1.47), [(.001, 0), (.075, .04), (.09, .11), (.07, .19), (.001, .22)], 10, color=c).torno(L, (.06, 0, 1.62), [(.17, 0), (.17, .012), (.095, .03), (.08, .12), (0, .13)], 14, color='#4c7a62')
    t([(0, .06, .92), (.16, .08, .55), (.1, .06, .08), (.2, .07, .05)], [.085, .06, .045, .035]); t([(0, -.06, .92), (-.3, -.08, .7), (-.62, -.1, .5), (-.6, -.1, .62)], [.085, .058, .042, .03]); t([(.05, .15, 1.36), (.1, .4, 1.42), (.16, .5, 1.72)], [.05, .038, .028]); t([(.05, -.15, 1.36), (.04, -.42, 1.3), (.1, -.62, 1.52)], [.05, .038, .028])
    for i in range(4): a = math.pi * (.15 + .7 * i / 3); p.torno(L, (.18, .55 * math.cos(a), 1.75 + .62 * math.sin(a)), [(.001, 0), (.045, .015), (.055, .055), (.045, .095), (.001, .11)], 8, color='#c9973c')


# Interiores ---------------------------------------------------------------------
def mostrador(p):
    p.caja(M, (0, 0, 1.03), (2.2, .62, .06), bisel=.015).caja(P, (0, .2, .5), (2.1, .05, 1.0)).caja(P, (0, -.05, .06), (2.12, .5, .12), bisel=.01)
    for i in range(5): p.caja(P, (-.84 + i * .42, .232, .53), (.34, .02, .72), bisel=.01)
    for x in (-1.04, 1.04): p.caja(P, (x, -.02, .5), (.05, .48, 1.0))
    p.torno(L, (.7, .02, 1.06), [(.08, 0), (.12, .05), (.13, .14), (.09, .22), (.1, .24)], 14, color='#9a5636').torno(L, (-.75, 0, 1.06), [(.05, 0), (.05, .1), (.06, .11)], 10, color='#c9a23a')


def estante(p, libros=False):
    w, h = 1.6, 2.2; r = p.azar
    for x in (-w / 2, w / 2): p.caja(M, (x, .16, h / 2), (.045, .32, h))
    p.caja(M, (0, .01, h / 2), (w, .02, h), bisel=0).moldura(M, (0, .0, h), [(0, 0), (.34, 0), (.37, .03), (.37, .07), (0, .07)], w + .12)
    for i in range(6):
        z = .06 + i * .42; p.caja(M, (0, .16, z), (w - .04, .3, .032), bisel=.004)
        if i == 5: break
        x = -w / 2 + .05
        while x < w / 2 - .09:
            if libros:
                b, a = r.uniform(.022, .055), r.uniform(.2, .32); p.caja(L, (x + b / 2, .17, z + .016 + a / 2), (b * .94, r.uniform(.15, .21), a), ladeo=r.choice([0, 0, 0, 4]), bisel=.003, color=r.choice(['#7b2d26', '#2f4a5e', '#c08d3e', '#3c5a40', '#e4d6b6', '#4b2f4e', '#8a5a33', '#20313a'])); x += b + (.06 if r.random() < .06 else .002)
            else:
                c = r.choice(['#3b6340', '#5e3d1e', '#a9b9b2', '#8c3a2a', '#c9a24a']); a = r.uniform(.8, 1.15); p.torno(L, (x + .045, .16, z + .016), [(.036, 0), (.038, .01), (.038, .15 * a), (.014, .21 * a), (.013, .27 * a), (.017, .275 * a), (0, .28 * a)], 8, color=c).caja(L, (x + .045, .199, z + .09), (.05, .002, .06), bisel=0, color='#efe4c6', fino=True); x += r.uniform(.095, .13)


def estante_libros(p): estante(p, True)


def lampara(p):
    """Lámpara colgante de mimbre; el origen es el techo."""
    p.tubo(L, [(0, 0, 0), (0, 0, -.72)], .006, 4, color='#241d18').torno(M, (0, 0, -1.02), [(.27, 0), (.25, .08), (.18, .2), (.08, .29), (.03, .31)], 18, color='#ffdca0', tapas=False).torno('luz', (0, 0, -1.0), [(.001, 0), (.05, .03), (.05, .09), (.02, .14)], 10, color='#ffcf86')


def altar(p):
    """Retablo dorado con nicho, columnas salomónicas y velas."""
    O = '#d2a03c'; p.caja(S, (0, .55, .12), (3.2, 1.3, .24)).caja('panete', (0, .5, .72), (2.2, .7, .96), color='#f1e6cf').caja(T, (0, .5, 1.21), (2.4, .78, .03), color='#fbf5e6').placa(L, (0, .03, 1.2), [(-1.35, 0), (1.35, 0), (1.35, 1.75), (1.05, 1.95), (.7, 2.45), (.35, 2.75), (0, 2.85), (-.35, 2.75), (-.7, 2.45), (-1.05, 1.95), (-1.35, 1.75)], .08, color='#7d2f26')
    p.moldura(L, (0, .1, 2.85), [(0, 0), (.12, 0), (.16, .04), (.16, .1), (.22, .13), (.22, .17), (0, .17)], 2.8, color=O)
    for x in (-1.15, -.62, .62, 1.15): p.tubo(L, [(x + .035 * math.cos(i * .85), .2 + .035 * math.sin(i * .85), 1.32 + i * .062) for i in range(24)], .05, 8, color=O).torno(L, (x, .2, 1.22), [(.09, 0), (.09, .04), (.06, .08)], 10, color=O).torno(L, (x, .2, 2.76), [(.055, 0), (.1, .06), (.1, .09)], 10, color=O)
    p.placa(L, (0, .11, 1.42), [(x * 1.02, z * 1.0) for x, z in [(-.36, 0), (.36, 0), (.36, .8)] + [(.36 * math.cos(math.radians(a)), .8 + .36 * math.sin(math.radians(a))) for a in range(20, 180, 20)] + [(-.36, .8)]], .02, color='#20384a')
    p.torno(T, (0, .2, 1.45), [(.17, 0), (.2, .03), (.13, .45), (.1, .62), (.05, .68)], 12, color='#e9dfc9').torno(T, (0, .2, 1.45), [(.21, .02), (.17, .4), (.12, .66), (.09, .84), (0, .9)], 12, color='#33557c', arco=(200, 520)).torno(L, (0, .21, 2.11), [(.001, 0), (.055, .03), (.06, .08), (.001, .14)], 10, color='#b98260')
    for i in range(12): a = math.radians(15 * i + 7); p.tubo(L, [(.13 * math.cos(a), .15, 2.18 + .13 * math.sin(a)), (.24 * math.cos(a), .15, 2.18 + .24 * math.sin(a))], [.008, .002], 4, color=O, fino=True)
    for x in (-.95, -.75, .75, .95): p.torno(L, (x, .62, 1.225), [(.05, 0), (.02, .03), (.02, .14), (.035, .16)], 8, color=O).torno(L, (x, .62, 1.38), [(.018, 0), (.018, .17)], 8, color='#f6ecd4').torno('luz', (x, .62, 1.55), [(.001, 0), (.01, .015), (.001, .045)], 6, color='#ffb648')


def banca_iglesia(p):
    p.caja(M, (0, .1, .44), (2.0, .36, .04)).caja(M, (0, -.1, .72), (2.0, .035, .5), cabeceo=-7).caja(M, (0, -.12, .98), (2.04, .07, .05), bisel=.015)
    for x in (-.98, .98): p.placa(M, (x - .025, .3, 0), [(0, 0), (.05, 0), (.05, .6), (0, .6)], .03).caja(M, (x, .08, .3), (.05, .44, .6)).caja(M, (x, -.1, .5), (.05, .08, 1.0), cabeceo=-7)


MENUDO = [(f.__name__, f, op) for f, op in ((farol_pared, {}), (farol_piso, {'pared': False, 'piso': True}), (macetas, {'piso': True}), (maceta_balcon, {'pared': False}), (buganvilla, {'piso': True, 'alcance': .8}), (hiedra, {'piso': True}), (arbol, {'pared': False, 'piso': True, 'alcance': 1.6}), (barril, {'pared': False, 'piso': True}), (banca, {'pared': False, 'piso': True}), (mesa, {'pared': False, 'piso': True}), (butaco, {'pared': False, 'piso': True}), (silla, {'pared': False, 'piso': True}), (guacales, {'piso': True}), (canasto, {'pared': False, 'piso': True}), (moya, {'pared': False, 'piso': True}), (mucura, {'pared': False, 'piso': True}), (bicicleta, {'piso': True}), (contador, {}), (bajante, {}), (tapa, {'pared': False}), (bolardo, {'pared': False, 'piso': True}), (caneca, {'pared': False, 'piso': True}), (carrito_obleas, {'pared': False, 'piso': True}), (pizarra, {'pared': False, 'piso': True}), (guirnalda, {'pared': False}), (ruana, {'pared': False}), (gato, {'pared': False, 'piso': True}), (perro, {'pared': False, 'piso': True}), (paloma, {'pared': False, 'piso': True}), (malabarista, {'pared': False}), (mostrador, {'pared': False, 'piso': True}), (estante, {}), (estante_libros, {}), (lampara, {'pared': False}), (altar, {'piso': True}), (banca_iglesia, {'pared': False, 'piso': True}))]
if __name__ == '__main__':
    t = time.time(); ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'arte', 'piezas', 'menudo.glb')
    for n, (a, b) in escribir(ruta, MENUDO).items(): print(f'{n:18s} {a:6d} {b:5d}')
    print(f'{os.path.getsize(ruta) / 1e6:.2f} MB en {time.time() - t:.1f} s')
