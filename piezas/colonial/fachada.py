"""Piezas coloniales de fachada y cubierta. Uso: blender -b -P piezas/colonial/fachada.py"""
import math, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from taller import Pieza, escribir

P, M, S, H, L = 'pintada', 'madera', 'piedra', 'hierro', 'liso'
# Perfiles torneados: (radio, altura) para un barrote de 1 m
BARROTE = [(.024, 0), (.024, .06), (.034, .075), (.034, .1), (.018, .125), (.026, .2), (.036, .3), (.03, .4), (.018, .47), (.034, .49), (.034, .51), (.018, .53), (.03, .6), (.036, .7), (.026, .8), (.018, .875), (.034, .9), (.034, .925), (.024, .94), (.024, 1)]
BALAUSTRE = [(.03, 0), (.03, .1), (.02, .12), (.033, .15), (.045, .27), (.038, .4), (.02, .5), (.031, .53), (.031, .56), (.02, .59), (.026, .78), (.034, .86), (.02, .88), (.03, .9), (.03, 1)]
escalar = lambda perfil, alto, r=1: [(a * r, b * alto) for a, b in perfil]
CORNISA = [(0, 0), (.05, 0), (.06, .02), (.06, .05), (.1, .08), (.14, .1), (.14, .13), (.17, .14), (.17, .18), (0, .18)]


def marco(p, w, z0, z1, f=.0, grueso=.09, fondo=.16, mat=P, umbral=True):
    p.caja(mat, (-(w - grueso) / 2, f - fondo / 2, (z0 + z1) / 2), (grueso, fondo, z1 - z0)).caja(mat, ((w - grueso) / 2, f - fondo / 2, (z0 + z1) / 2), (grueso, fondo, z1 - z0)).caja(mat, (0, f - fondo / 2, z1 - grueso / 2), (w, fondo + .01, grueso))
    if umbral: p.caja(mat, (0, f - fondo / 2 + .01, z0 + grueso / 2), (w, fondo + .03, grueso))


def tablero(p, x, f, z, w, h, mat=P, giro=0, cuarterones=((0, 1),), grueso=.045, fino=False):
    """Hoja de madera con cuarterones hundidos. `x` es la bisagra; el giro abre la hoja."""
    m = p.marco.copy(); s = 1 if w > 0 else -1; w = abs(w); p.marco = m @ Pieza._local(x, f, z, giro)
    t = .085; p.caja(mat, (s * t / 2, 0, h / 2), (t, grueso, h), bisel=.005).caja(mat, (s * (w - t / 2), 0, h / 2), (t, grueso, h), bisel=.005)
    cortes = sorted({a for a, _ in cuarterones} | {b for _, b in cuarterones})
    for c in cortes: zz = min(max(c * h, t / 2), h - t / 2); p.caja(mat, (s * w / 2, 0, zz), (w - 2 * t, grueso * .96, t), bisel=.005)
    for a, b in cuarterones:
        z0, z1 = max(a * h, 0) + (t if a == 0 else t / 2), min(b * h, h) - (t if b == 1 else t / 2); cx = s * w / 2; ww = w - 2 * t; hh = z1 - z0; zc = (z0 + z1) / 2
        p.caja(mat, (cx, -.004, zc), (ww + .01, .014, hh + .01), bisel=0).caja(mat, (cx, .002, zc), (ww - .05, .026, hh - .05), bisel=.012, fino=True)
    p.marco = m


def vidriera(p, x, f, z, w, h, cols=2, filas=3, mat=P, giro=0):
    m = p.marco.copy(); s = 1 if w > 0 else -1; w = abs(w); p.marco = m @ Pieza._local(x, f, z, giro); t = .06
    p.caja(mat, (s * t / 2, 0, h / 2), (t, .04, h), bisel=.005).caja(mat, (s * (w - t / 2), 0, h / 2), (t, .04, h), bisel=.005).caja(mat, (s * w / 2, 0, t / 2), (w - 2 * t, .038, t), bisel=.005).caja(mat, (s * w / 2, 0, h - t / 2), (w - 2 * t, .038, t), bisel=.005)
    for i in range(1, cols): p.caja(mat, (s * (t + (w - 2 * t) * i / cols), 0, h / 2), (.024, .03, h - 2 * t), bisel=.004)
    for j in range(1, filas): p.caja(mat, (s * w / 2, 0, t + (h - 2 * t) * j / filas), (w - 2 * t, .03, .024), bisel=.004)
    p.lamina('vidrio', (s * w / 2, -.004, h / 2), w - 2 * t, h - 2 * t); p.marco = m


# Ventanas: el origen queda abajo y al centro del vano ---------------------------
def ventana_volada(p):
    """La ventana arrodillada: repisa de mampostería, barrotes torneados y guardapolvo."""
    w, h = 1.16, 1.86
    p.moldura('panete', (0, 0, 0), [(-.02, -.72), (.03, -.7), (.05, -.62), (.07, -.5), (.13, -.36), (.23, -.22), (.33, -.16), (.36, -.14), (.36, -.06), (-.02, -.06)], w + .3)
    p.caja(S, (0, .2, -.03), (w + .4, .44, .07), bisel=.014)
    for x in (-1, 1): p.caja(P, (x * (w / 2 + .06), .3, h / 2), (.085, .085, h), bisel=.012)
    for z in (.05, h * .52, h - .04): p.caja(P, (0, .3, z), (w + .1, .07, .07), bisel=.01)
    for x in (-1, 1):
        for z in (.05, h * .52, h - .04): p.caja(P, (x * (w / 2 + .06), .15, z), (.06, .3, .06), bisel=.008)
    n = 7
    for i in range(n):
        x = (i - (n - 1) / 2) * w / n
        p.torno(P, (x, .3, .08), escalar(BARROTE, h * .52 - .11), 8).torno(P, (x, .3, h * .52 + .03), escalar(BARROTE, h * .48 - .1), 8)
    for x in (-1, 1): p.torno(P, (x * (w / 2 + .06), .15, .08), escalar(BARROTE, h * .52 - .11), 8, fino=True).torno(P, (x * (w / 2 + .06), .15, h * .52 + .03), escalar(BARROTE, h * .48 - .1), 8, fino=True)
    p.moldura(P, (0, 0, h), [(-.02, 0), (.36, 0), (.38, .03), (.38, .06), (.42, .09), (.44, .1), (.44, .14), (.2, .24), (-.02, .3)], w + .34).caja(P, (0, .18, h + .02), (w + .22, .36, .03), bisel=.004, fino=True)
    marco(p, w, 0, h, -.06, .08, .12); tablero(p, -w / 2 + .08, -.12, .08, w / 2 - .08, h - .16, cuarterones=((0, .34), (.34, .67), (.67, 1))); vidriera(p, w / 2 - .08, -.12, .08, -(w / 2 - .08), h - .16, 1, 4)
    p.lamina('vidrio', (0, -.2, h / 2), w, h)


def ventana_postigos(p):
    """Contraventanas abiertas contra el muro, dintel de madera y alféizar de piedra."""
    w, h = 1.12, 1.62
    p.caja(S, (0, .02, -.05), (w + .34, .3, .1), bisel=.016).caja(M, (0, -.05, h + .1), (w + .6, .16, .2), bisel=.018)
    marco(p, w, 0, h, -.04, .075, .14)
    for s in (-1, 1): vidriera(p, s * (w / 2 - .075), -.1, .07, -s * (w / 2 - .078), h - .15, 2, 4)
    for s, g in ((-1, 168), (1, -171)): tablero(p, s * (w / 2 + .01), .035, .02, -s * (w / 2 + .01), h - .04, giro=g, cuarterones=((0, .3), (.3, .65), (.65, 1)))
    for s in (-1, 1):
        for z in (.3, 1.3): p.caja(H, (s * (w / 2 + .05), .06, z), (.16, .012, .035), bisel=0, fino=True)


def ventana_reja(p):
    """Reja de forja con roleos, sobresaliente, y vidriera detrás."""
    w, h = 1.2, 1.56; e = .1
    p.caja(S, (0, .06, -.045), (w + .26, .36, .09), bisel=.015).caja('panete', (0, .02, h + .09), (w + .3, .1, .17), bisel=.02)
    marco(p, w, 0, h, -.05, .07, .12)
    for s in (-1, 1): vidriera(p, s * (w / 2 - .07), -.1, .06, -s * (w / 2 - .072), h - .13, 2, 3)
    n = 10
    for i in range(n + 1):
        x = (i / n - .5) * w; p.tubo(H, [(x, e, .02), (x, e, h - .04)], .0085, 4)
        if i % 2 and i < n: p.torno(H, (x, e, h * .5 - .03), [(.009, 0), (.02, .02), (.02, .04), (.009, .06)], 6, fino=True)
    for z in (.1, .42, h - .34, h - .08): p.caja(H, (0, e, z), (w + .02, .012, .03), bisel=0)
    for s in (-1, 1):
        for z in (.1, h - .08): p.tubo(H, [(s * w / 2, e, z), (s * w / 2, -.03, z)], .009, 4)
    for i in range(5):
        x = (i - 2) * w / 5
        for z, k in ((.26, 1), (h - .21, -1)): p.tubo(H, [(x + .055 * math.cos(t) * (1 - t / 9.5), e, z + k * .1 * math.sin(t) * (1 - t / 9.5)) for t in [q * .55 for q in range(14)]], .006, 4, fino=True)


def ventana_chica(p):
    """Ventana de segundo piso, un postigo entreabierto."""
    w, h = .84, 1.12
    p.caja('panete', (0, .02, -.05), (w + .24, .16, .1), bisel=.02).caja(M, (0, -.05, h + .07), (w + .4, .14, .14), bisel=.014); marco(p, w, 0, h, -.03, .07, .14)
    for s, g in ((-1, 34), (1, -4)): tablero(p, s * (w / 2 - .07), -.05, .06, -s * (w / 2 - .072), h - .12, giro=g, cuarterones=((0, .5), (.5, 1)))
    p.lamina('vidrio', (0, -.13, h / 2), w - .1, h - .1)


def puerta_balcon(p):
    """Puertaventana de dos hojas; una se quedó abierta."""
    w, h = 1.14, 2.26; marco(p, w, 0, h, -.02, .08, .16); p.caja(M, (0, -.03, h + .08), (w + .44, .14, .16), bisel=.014)
    for s, g in ((-1, 0), (1, 52)):
        x = s * (w / 2 - .08); a = -s * (w / 2 - .082); vidriera(p, x, -.09, .78, a, h - .88, 1, 4, giro=g); tablero(p, x, -.09, .04, a, .74, giro=g)
    p.lamina('vidrio', (0, -.17, h / 2), w - .1, h)


# Puertas: el origen queda en el umbral -------------------------------------------
def jamba(p, w, h, ancho=.26, sale=.07):
    """Sillares alternados y dintel de tres piezas."""
    for s in (-1, 1):
        z = 0
        for i, a in enumerate((.42, .34, .4, .36, .38, .33, .4)):
            a = min(a, h - z)
            if a < .05: break
            b = ancho + (.09 if i % 2 == 0 else 0); p.caja(S, (s * (w / 2 + b / 2), sale / 2 - .06, z + a / 2), (b, sale + .16, a - .012), bisel=.018); z += a
    t = w + 2 * ancho + .18; p.caja(S, (0, sale / 2 - .045, h + .17), (.36, sale + .2, .36), bisel=.02, afina=(1.18, 1))
    for s in (-1, 1): p.caja(S, (s * (.18 + (t / 2 - .18) / 2 + .01), sale / 2 - .06, h + .16), (t / 2 - .2, sale + .16, .31), bisel=.018)


def porton(p):
    """Portón de tablones con clavos, postigo y aldaba."""
    w, h = 1.86, 2.72; jamba(p, w, h); p.caja(S, (0, .16, .04), (w + .5, .62, .12), bisel=.02); marco(p, w, .08, h, -.08, .11, .16, umbral=False)
    for s in (-1, 1):
        ancho = w / 2 - .12; n = 4
        for i in range(n): p.caja(P, (s * (.012 + ancho * (i + .5) / n), -.17, .1 + (h - .22) / 2), (ancho / n - .006, .05, h - .24), bisel=.007)
        for z in (.34, .95, 1.62, h - .4):
            p.caja(P, (s * (ancho / 2 + .01), -.135, z), (ancho, .03, .13), bisel=.006)
            for i in range(5): p.torno(H, (s * (.07 + (ancho - .12) * i / 4), -.12, z), [(.021, 0), (.018, .009), (.008, .016), (0, .018)], 6, cabeceo=90, fino=True)
        p.tubo(H, [(s * .16 + .045 * math.cos(t), -.095, 1.36 + .055 * math.sin(t)) for t in [q * math.pi / 5 for q in range(10)]], .009, 5, fino=True, cerrado=True).torno(H, (s * .16, -.135, 1.41), [(.035, 0), (.03, .015), (.012, .035), (0, .04)], 8, cabeceo=90)
    p.tubo(P, [(.13, -.128, .22), (.13, -.128, 1.88), (.7, -.128, 1.88), (.7, -.128, .22)], .012, 4, fino=True)


def puerta_tablero(p):
    """Puerta de una hoja con seis cuarterones y montante de vidrio."""
    w, h = 1.06, 2.62; p.caja(S, (0, .12, .03), (w + .36, .46, .1), bisel=.018); marco(p, w, .06, h, -.02, .085, .18, umbral=False); p.caja(P, (0, -.1, 2.13), (w - .1, .15, .08), bisel=.01)
    tablero(p, -w / 2 + .085, -.12, .08, w - .17, 2.0, cuarterones=((0, .3), (.3, .42), (.42, .78), (.78, 1)), grueso=.05); vidriera(p, -w / 2 + .085, -.12, 2.17, w - .17, h - 2.25, 4, 1)
    p.moldura(P, (0, -.02, h), CORNISA, w + .22).torno(H, (.34, -.09, 1.08), [(.012, 0), (.012, .03), (.028, .045), (.028, .065), (0, .075)], 8, cabeceo=90).caja(H, (.34, -.09, 1.0), (.045, .012, .2), bisel=.004, fino=True)


def puerta_abierta(p):
    """Marco con las hojas abiertas hacia adentro: se puede pasar."""
    w, h = 1.4, 2.4; p.caja(S, (0, .1, .025), (w + .4, .44, .09), bisel=.018); marco(p, w, .05, h, -.02, .1, .22, umbral=False); p.caja(M, (0, -.03, h + .1), (w + .56, .18, .2), bisel=.018)
    for s, g in ((-1, 97), (1, -101)): tablero(p, s * (w / 2 - .1), -.2, .07, -s * (w / 2 - .1), h - .19, giro=g, cuarterones=((0, .3), (.3, .62), (.62, 1)), grueso=.05)


def puerta_arco(p):
    """Puerta de la ermita: arco de medio punto con sillares."""
    w, h, r = 1.5, 1.9, .75; p.caja(S, (0, .14, .03), (w + .7, .56, .1), bisel=.02)
    for s in (-1, 1):
        z = 0
        for i, a in enumerate((.44, .36, .42, .36, .32)): b = .24 + (.08 if i % 2 == 0 else 0); p.caja(S, (s * (w / 2 + b / 2), -.03, z + a / 2), (b, .22, a - .012), bisel=.018); z += a
    n = 11
    for i in range(n):
        a0, a1 = math.pi * i / n + .008, math.pi * (i + 1) / n - .008; R = r + (.34 if i == n // 2 else .28); p.placa(S, (0, -.14, h), [(math.cos(a) * q, math.sin(a) * q) for a, q in ((a0, r), ((a0 + a1) / 2, r), (a1, r), (a1, R), ((a0 + a1) / 2, R), (a0, R))], .23, bisel=.015)
    m = 8; q = r + .05
    for i in range(m):
        x0, x1 = (-r + w * i / m) * q / r + .003, (-r + w * (i + 1) / m) * q / r - .003; za, zb = (h + math.sqrt(max(q * q - x * x, 0)) for x in (x0, x1)); p.placa(P, (0, -.24, 0), [(x0, .06), (x1, .06), (x1, zb), ((x0 + x1) / 2, h + math.sqrt(max(q * q - ((x0 + x1) / 2) ** 2, 0))), (x0, za)], .05, bisel=.006)
    for z in (.36, 1.1, 1.84):
        p.caja(H, (0, -.185, z), (w - .1, .012, .055), bisel=.003)
        for i in range(8): p.torno(H, (-r + w * (i + .5) / m, -.18, z), [(.02, 0), (.016, .01), (0, .017)], 6, cabeceo=90, fino=True)
    p.tubo(H, [(.1 + .045 * math.cos(t), -.15, 1.2 + .055 * math.sin(t)) for t in [q * math.pi / 5 for q in range(10)]], .009, 5, cerrado=True)


# Balcón: tramos de 1,2 m -----------------------------------------------------------
BF = .86
def pie(p, x, f, z0, z1):
    """Pie derecho con capitel y zapata."""
    h = z1 - z0; p.caja(P, (x, f, z0 + .5), (.11, .11, 1), bisel=.012).torno(P, (x, f, z0 + 1), [(.052, 0), (.05, .06), (.036, .08), (.05, .12), (.05, .15), (.036, .18), (.044, .5 * (h - 1)), (.034, h - 1.34), (.05, h - 1.3), (.05, h - 1.26), (.036, h - 1.23), (.05, h - 1.18), (.05, h - 1)], 10).caja(P, (x, f, z1 - .05), (.13, .13, .1), bisel=.012)


def zapata(p, x, f, z):
    p.placa(P, (x, f - .045, z), [(-.32, .1), (.32, .1), (.32, .05), (.24, .035), (.2, -.01), (.12, -.03), (.06, -.05), (-.06, -.05), (-.12, -.03), (-.2, -.01), (-.24, .035), (-.32, .05)], .09, veta='x', bisel=.008)


def balcon_tramo(p):
    w = 1.2
    for x in (-.3, .3): p.moldura(M, (x, 0, -.13), [(-.1, -.09), (BF - .06, -.09), (BF, -.07), (BF + .03, -.03), (BF + .06, -.02), (BF + .1, .02), (BF + .1, .07), (-.1, .07)], .11, bisel=.008)
    for i in range(6): p.caja(M, (0, BF * (i + .5) / 6 + .01, -.035), (w + .002, BF / 6 - .006, .035), bisel=.004)
    p.moldura(P, (0, BF, -.02), [(0, -.06), (.03, -.06), (.05, -.03), (.05, .02), (0, .03)], w + .002)
    p.caja(P, (0, BF - .04, .1), (w, .07, .06), bisel=.008).moldura(P, (0, BF - .04, .94), [(-.05, 0), (-.03, -.03), (.03, -.03), (.05, 0), (.055, .03), (.035, .055), (-.035, .055), (-.055, .03)], w + .002)
    for i in range(8): p.torno(P, (-w / 2 + w * (i + .5) / 8, BF - .04, .13), escalar(BALAUSTRE, .79), 8)


def balcon_lado(p):
    """Baranda de costado; cierra el balcón y lleva el pie derecho de la esquina."""
    p.caja(P, (0, BF / 2 - .04, .1), (.07, BF - .06, .06), bisel=.008).caja(P, (0, BF / 2 - .04, .955), (.1, BF, .08), bisel=.02).caja(P, (0, BF / 2, -.02), (.05, BF + .05, .09), bisel=.008)
    for i in range(5): p.torno(P, (0, .06 + (BF - .16) * (i + .5) / 5, .13), escalar(BALAUSTRE, .79), 8)


def balcon_pie(p): pie(p, 0, BF - .04, 0, 2.28); zapata(p, 0, BF - .04, 2.3)


def balcon_corto(p):
    """Balcón de un solo vano, apoyado en ménsulas, con baranda de hierro."""
    w, f = 1.5, .55
    for x in (-.5, .5): p.placa(M, (x - .05, 0, 0), [(0, 0), (.1, 0), (.1, -.1), (0, -.1)], f, bisel=.01).moldura(M, (x, 0, -.1), [(0, 0), (f * .9, 0), (f * .84, -.05), (f * .6, -.09), (f * .42, -.17), (f * .18, -.25), (.02, -.4), (0, -.42)], .1, bisel=.008)
    for i in range(4): p.caja(M, (0, f * (i + .5) / 4 + .01, .02), (w, f / 4 - .006, .04), bisel=.005)
    a = [(-w / 2 + .04, 0), (-w / 2 + .04, f - .04), (w / 2 - .04, f - .04), (w / 2 - .04, 0)]
    for z, r in ((.12, .008), (.92, .014), (.8, .007)): p.tubo(H, [(x, y, z) for x, y in a], r, 5)
    puntos = [(-w / 2 + .04, y) for y in (.12, .24, .36)] + [(-w / 2 + .04 + (w - .08) * i / 13, f - .04) for i in range(14)] + [(w / 2 - .04, y) for y in (.36, .24, .12)]
    for i, (x, y) in enumerate(puntos):
        p.tubo(H, [(x, y, .04), (x, y, .92)], .0075, 4)
        if i % 2 == 0: p.torno(H, (x, y, .44), [(.008, 0), (.022, .03), (.022, .05), (.008, .08)], 6, fino=True)


# Cubierta: pendiente fija de .42. El origen va en el filo del muro, el alero sale hacia afuera -------
PEND = .42; ANG = math.degrees(math.atan(PEND)); VUELO = .78
def alero(p):
    """1,2 m de alero: canecillos tallados, tablazón y tapa."""
    w = 1.2
    for x in (-.45, -.15, .15, .45): p.moldura(M, (x, 0, 0), [(-.12, .07 + .12 * PEND), (-.12, -.09 + .12 * PEND), (VUELO * .62, -.09 - VUELO * .62 * PEND), (VUELO * .7, -.05 - VUELO * .7 * PEND), (VUELO * .8, -.075 - VUELO * .8 * PEND), (VUELO * .92, -.03 - VUELO * .92 * PEND), (VUELO * .98, .01 - VUELO * .98 * PEND), (VUELO * .98, .07 - VUELO * .98 * PEND)], .085, bisel=.007)
    k = 5
    for i in range(k): f = -.1 + (VUELO + .12) * (i + .5) / k; p.caja(M, (0, f, .085 - f * PEND), (w + .002, (VUELO + .12) / k * 1.08 - .006, .025), cabeceo=ANG, bisel=.003)
    p.caja(P, (0, VUELO + .015, .06 - VUELO * PEND), (w + .002, .03, .12), bisel=.006)


def arco(r, n, z=0): return [(r * math.cos(math.pi * i / n), z + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
def hilada(p, y0, largo, ancho, dz, boca=False):
    """Una teja que cubre y una que canaliza, con su hilada montada sobre la anterior."""
    n = 3 if p.sencilla else 6; r0, r1 = ancho * .36, ancho * .3; g = .014; sube = .02; j = p.azar.uniform(-.006, .006); gir = p.azar.uniform(-1.5, 1.5)
    for mat, cx, inv in (('teja', 0, False), ('teja', ancho / 2, True)):
        pts, caras = [], []
        for y, r, z in ((y0, r0, sube), (y0 - largo - .04, r1, -.004)):
            for a, b in arco(r, n): pts.append((cx + a + j, y, dz + z + (b * .82 if not inv else .035 - b * .62)))
        m = n + 1
        for i in range(n): caras.append((i, i + 1, m + i + 1, m + i))
        if not p.sencilla:
            b0 = len(pts)
            for a, b in arco(r0 - g, n): pts.append((cx + a + j, y0, dz + sube + (b * .82 - .004 if not inv else .035 - b * .62 + .012)))
            for i in range(n): caras.append((i, b0 + i, b0 + i + 1, i + 1))
        p.malla(mat, pts, caras, color='#ffffff', suave=50)
    if boca: p.torno('panete', (0, y0 - .02, dz + sube), [(ancho * .3, -.01), (ancho * .3, .01)], 10, cabeceo=90, arco=(0, 360), color='#d9cdb8', fino=True)


ANCHO = .26; CURSO = .36
def tejas(p):
    """Una hilera de cinco tejas, acostada: baja hacia afuera desde el origen."""
    for i in range(5): hilada(p, -i * CURSO, CURSO, ANCHO, .0)
def tejas_filo(p):
    for i in range(2): hilada(p, -i * CURSO, CURSO, ANCHO, .0, boca=i == 0)
def teja_una(p): hilada(p, 0, CURSO, ANCHO, .0)


def caballete(p):
    """Teja de cumbrera, pegada con mezcla."""
    n = 4 if p.sencilla else 7; r = .15; pts, caras = [], []
    for y, k in ((.21, 1), (-.21, .86)):
        for a, b in arco(r * k, n): pts.append((a, y, b * .85 - .01))
    for i in range(n): caras.append((i, i + 1, n + 2 + i, n + 1 + i))
    p.malla('teja', pts, caras, suave=50); p.moldura('panete', (0, 0, 0), [(-.2, -.05), (-.2, .012), (-.16, -.05)], .17, giro=90, color='#cdbfa6', fino=True).caja('panete', (0, 0, -.01), (.34, .42, .05), bisel=.015, color='#cdbfa6')


FACHADA = [('ventana_volada', ventana_volada, {'datos': {'vano': [1.16, 1.86]}}), ('ventana_postigos', ventana_postigos, {'datos': {'vano': [1.12, 1.62]}}), ('ventana_reja', ventana_reja, {'datos': {'vano': [1.2, 1.56]}}), ('ventana_chica', ventana_chica, {'datos': {'vano': [.84, 1.12]}}), ('puerta_balcon', puerta_balcon, {'datos': {'vano': [1.14, 2.26]}}),
           ('porton', porton, {'datos': {'vano': [1.86, 2.72]}}), ('puerta_tablero', puerta_tablero, {'datos': {'vano': [1.06, 2.62]}}), ('puerta_abierta', puerta_abierta, {'datos': {'vano': [1.4, 2.4]}}), ('puerta_arco', puerta_arco, {'datos': {'vano': [1.5, 2.65]}}),
           ('balcon_tramo', balcon_tramo, {}), ('balcon_lado', balcon_lado, {}), ('balcon_pie', balcon_pie, {}), ('balcon_corto', balcon_corto, {}), ('alero', alero, {}),
           ('tejas', tejas, {'pared': False, 'alcance': .12}), ('tejas_filo', tejas_filo, {'pared': False, 'alcance': .12}), ('teja_una', teja_una, {'pared': False, 'alcance': .12}), ('caballete', caballete, {'pared': False, 'alcance': .2})]
if __name__ == '__main__':
    t = time.time(); ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'arte', 'piezas', 'colonial.glb')
    for n, (a, b) in escribir(ruta, FACHADA).items(): print(f'{n:18s} {a:6d} {b:5d}')
    print(f'{os.path.getsize(ruta) / 1e6:.2f} MB en {time.time() - t:.1f} s')
