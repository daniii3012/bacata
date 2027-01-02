"""Aeropuerto El Dorado: aviones, puente de abordaje, mostradores, tablero, filtro, equipaje, el hidroavión colgado y la torre de control.

Los aviones llevan la nariz en el origen y la cola hacia -f. Lo pintado en `G_` toma el color de la aerolínea.
"""
from math import atan2, cos, pi, radians, sin
from random import Random

from justicia import letras
from naves import en
from salitre import asiento as silla_avion, aro
from sitio import *

NAME, PREFIX, PITCH, PESO = 'dorado', 'dor_', (90, 90), 16_000_000
L_, E_, G_, O_, V_, LO = 'liso', 'esmalte', 'juego30', 'luz', 'juego29', 'juego27'
BLANCO, HUESO, GRIS, OSC, NEGRO = '#f3f4f2', '#e8e4d8', '#aeb5b9', '#4b5157', '#232529'
ROJO, AZUL, AMAR, VERDE = '#c8372f', '#2456a6', '#f0b92e', '#2f8a5f'
EJ, R = 4.1, 1.98
PISO_AVION = 3.42


def malla(p, mat, puntos, caras, **kw):
    """Como `p.malla`, pero las caras de ida y vuelta llevan vértices propios."""
    puntos, listas, vistas = list(puntos), [], set()
    if kw.pop('pega', False):
        # Vértices comunes entre paños vecinos: la curva se ve continua.
        sitio_, unicos = {}, []
        for q in puntos:
            k = tuple(round(v, 3) for v in q)
            if k not in sitio_:
                sitio_[k] = len(unicos)
                unicos.append(q)
        caras = [tuple(dict.fromkeys(sitio_[tuple(round(v, 3) for v in puntos[i])] for i in c)) for c in caras]
        caras, puntos = [c for c in caras if len(c) > 2], unicos
    for c in caras:
        if frozenset(c) in vistas:
            n = len(puntos)
            puntos += [puntos[i] for i in c]
            c = tuple(range(n, n+len(c)))
        else:
            vistas.add(frozenset(c))
        listas.append(c)
    return p.malla(mat, puntos, listas, **kw)


# ------------------------------------------------------------------ los aviones
PERFIL = [(0., .06, -.5), (-.35, .5, -.44), (-1., .93, -.33), (-2., 1.36, -.19), (-3.2, 1.7, -.08), (-4.6, 1.91, -.01), (-6., R, 0), (-6.9, R, 0), (-24.5, R, 0), (-27.5, 1.86, .12), (-30.5, 1.5, .44), (-33.5, .98, .9), (-36., .5, 1.3), (-37.6, .2, 1.55)]


def avion(abierto=False, tren=True):
    def hacer(p):
        n = 16 if p.sencilla else 40
        # Ángulos desde arriba; la puerta va de g1 (arriba) a g0 (piso), del lado +x.
        arriba, abajo = atan2(1.52, 1.27), pi-atan2(1.85, .7)
        paso = [arriba+(abajo-arriba)*i/4 for i in range(5)] if not p.sencilla else [arriba, (arriba+abajo)/2, abajo]
        resto = n-len(paso)+1
        ang = paso+[abajo+(2*pi-(abajo-arriba))*i/resto for i in range(1, resto)]
        est = []
        for (f0, r0, z0), (f1, r1, z1) in zip(PERFIL, PERFIL[1:]):
            m = 1 if p.sencilla or f0-f1 < 1.3 else max(1, round((f0-f1)/2.4))
            est += [(f0+(f1-f0)*i/m, r0+(r1-r0)*i/m, z0+(z1-z0)*i/m) for i in range(m)]
        est.append(PERFIL[-1])
        pt = lambda e, g, k=1.: (e[1]*k*sin(g), e[0], EJ+e[2]+e[1]*k*cos(g))
        hueco = lambda a, i: abierto and abs(a[0]+6.) < .01 and i < len(paso)-1
        grupos = {}
        for a, b in zip(est, est[1:]):
            for i in range(len(ang)):
                if hueco(a, i):
                    continue
                h0, h1 = ang[i], ang[(i+1) % len(ang)]
                medio = h0+((h1-h0) % (2*pi))/2
                zc = cos(medio)
                cola = (a[0]+b[0])/2 < -28.5-zc*2.2
                c = (G_, '#ffffff') if cola and zc > -.75 else (L_, BLANCO) if zc > -.62 else (L_, '#b4babe')
                grupos.setdefault(c, []).append((pt(a, h0), pt(b, h0), pt(b, h1), pt(a, h1)))
        for (m, c), l in grupos.items():
            malla(p, m, [q for t in l for q in t], [(4*i, 4*i+1, 4*i+2, 4*i+3) for i in range(len(l))], color=c, suave=40, pega=True)
        # Franja de la aerolínea, ventanillas y puertas.
        for s in S:
            m = 1 if p.sencilla else 9
            for i in range(m):
                f0, f1 = -5.2-20.6*i/m, -5.2-20.6*(i+1)/m
                if abierto and s > 0 and f0 > -7.2:
                    continue
                g = 1.74
                malla(p, G_, [(s*(R+.006)*sin(h), f, EJ+(R+.006)*cos(h)) for f in (f0, f1) for h in (g-.05, g+.06)], [(0, 1, 3, 2)], color='#ffffff')
            k = 12 if p.sencilla else 38
            for i in range(k):
                f = -7.9-.53*i*(37/(k-1))
                if 14.6 < -f < 15.4 and not p.sencilla:
                    continue
                g = 1.375
                p.caja(V_, (s*(R+.004)*sin(g), f, EJ+(R+.004)*cos(g)), (.03, .25 if not p.sencilla else .7, .35), color='#ffffff', bisel=0, ladeo=s*11)
                if not p.sencilla:
                    p.caja(L_, (s*(R-.006)*sin(g), f, EJ+(R-.006)*cos(g)), (.03, .32, .43), color='#cdd3d6', bisel=.02, ladeo=s*11)
            for f in (-6.45, -26.2):
                if p.sencilla or (abierto and s > 0 and f > -10):
                    continue
                e = (f, R if f > -24 else 1.93, 0 if f > -24 else .06)
                cont = [pt((e[0]+d, e[1], e[2]), h, 1.004) for d, h in ((-.43, arriba), (.43, arriba), (.43, (arriba+abajo)/2), (.43, abajo), (-.43, abajo), (-.43, (arriba+abajo)/2))]
                p.tubo(L_, [(s*x, y, z) for x, y, z in cont], .014, 4, color='#9aa2a7', cerrado=True)
            p.tubo(L_, [(s*.34, -1.2, EJ+.36), (s*.3, -1.02, EJ+.2)], .01, 4, color=OSC, fino=True)
        for x, g, w in ((-.98, -52, .62), (-.38, -14, .68), (.38, 14, .68), (.98, 52, .62)):
            f = -1.72-.62*abs(x)**1.5
            p.caja(V_, (x, f, EJ+.66-.1*abs(x)), (w, .05, .5), giro=-g, cabeceo=-46+6*abs(x), color='#ffffff', bisel=0)
        # Alas, con su flecha, su diedro y la aleta de la punta.
        for s in S:
            sec = ((1.5, -11.6, -19.9, 2.72, .62), (6.1, -15.4, -20.1, 3.0, .42), (16.6, -22.2, -23.9, 3.86, .16), (17.1, -22.9, -24.1, 4.15, .1), (17.35, -23.8, -24.6, 5.7, .06))
            pts = []
            for x, a, b, z, h in sec:
                c = a-b
                pts += [(s*x, a, z), (s*x, a-c*.3, z+h*.55), (s*x, a-c*.7, z+h*.3), (s*x, b, z), (s*x, a-c*.5, z-h*.5)]
            cs = [(5*i+j, 5*i+(j+1) % 5, 5*i+5+(j+1) % 5, 5*i+5+j) for i in range(4) for j in range(5)]+[tuple(range(20, 25))]
            malla(p, 'juego31', pts, [c[::-1] for c in cs] if s < 0 else cs, color='#ccd1d4', suave=30)
            for x in (3.8, 7.6, 10.6, 13.4):
                k = (x-6.1)/10.5
                p.caja(L_, (s*x, -20.3-3.6*max(0, k), 2.86+.85*max(0, k)), (.2, 1.5, .24), color='#bcc2c5', bisel=.05, fino=True)
            p.caja(O_, (s*17.1, -22.95, 4.12), (.1, .2, .08), color='#ff6a5a' if s > 0 else '#7dff9a', bisel=0)
            # Motor: boca, aspas, anillo pintado y tobera.
            x, z = s*5.75, 1.92
            pr = [(.9, 0), (1.03, .1), (1.11, .5), (1.13, 1.4), (1.02, 2.7), (.84, 3.4), (.7, 3.35)]
            for a, b, c in ((0, 3, '#d8dde0'), (2, 7, None)):
                q = pr[a:b]
                lad = 12 if p.sencilla else 26
                ring = [[(x+r*sin(2*pi*i/lad), -11.4-d, z+r*cos(2*pi*i/lad)) for i in range(lad)] for r, d in q]
                malla(p, G_ if c is None else 'juego31', [v for r_ in ring for v in r_], [(j*lad+i, j*lad+(i+1) % lad, (j+1)*lad+(i+1) % lad, (j+1)*lad+i) for j in range(len(ring)-1) for i in range(lad)], color=c or '#ffffff', suave=50)
            lad = 12 if p.sencilla else 26
            malla(p, L_, [(x+r*sin(2*pi*i/lad), -11.4-d, z+r*cos(2*pi*i/lad)) for r, d in ((.9, 0), (.88, .9)) for i in range(lad)], [(i+lad, (i+1) % lad+lad, (i+1) % lad, i) for i in range(lad)], color='#7b8287')
            malla(p, L_, [(x, -12.3, z)]+[(x+.88*sin(2*pi*i/lad), -12.3, z+.88*cos(2*pi*i/lad)) for i in range(lad)], [(0, 1+i, 1+(i+1) % lad) for i in range(lad)], color='#1c1e22')
            for i in range(18):
                g = 2*pi*i/18
                malla(p, L_, [(x+r*sin(g+t), -12.2-d, z+r*cos(g+t)) for r, t, d in ((.2, 0, 0), (.86, .05, .02), (.86, .26, .07), (.2, .28, .05))], [(0, 1, 2, 3)], color='#565c62', fino=True)
            p.torno(L_, (x, -12.25, z), [(.24, 0), (.16, .2), (.001, .36)], 12, cabeceo=-90, color='#2a2c31', fino=True)
            p.torno(L_, (x, -15.9, z), [(.001, -.9), (.3, -.55), (.5, 0), (.5, 1.0)], 14, cabeceo=-90, color='#6d5f55')
            malla(p, L_, [(x+q*.14, f, zz) for q in (-1, 1) for f, zz in ((-12., z+1.05), (-15.2, z+.95), (-17.4, 2.86), (-14.6, 2.95))], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (1, 0, 4, 5)], color='#d3d8da')
            # Estabilizador.
            pts = []
            for x_, a, b, z_, h in ((.5, -31.9, -36., 5.2, .3), (6.2, -35.3, -37., 5.75, .1)):
                c = a-b
                pts += [(s*x_, a, z_), (s*x_, a-c*.3, z_+h*.5), (s*x_, b, z_), (s*x_, a-c*.4, z_-h*.5)]
            cs = [(j, (j+1) % 4, 4+(j+1) % 4, 4+j) for j in range(4)]+[(4, 5, 6, 7)]
            malla(p, 'juego31', pts, [c[::-1] for c in cs] if s < 0 else cs, color='#ccd1d4', suave=30)
        # Timón de cola.
        q = [(-27.6, EJ+1.9), (-30.6, EJ+2.5), (-34.9, EJ+7.55), (-37.3, EJ+7.55), (-36.5, EJ+1.5)]
        malla(p, G_, [(x, f, z) for x in (-.16, .16) for f, z in q], [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9)]+[(i, (i+1) % 5, 5+(i+1) % 5, 5+i) for i in range(5)], color='#ffffff', bisel=.05, suave=35)
        p.tubo(L_, [(0, -35.4, EJ+2.1), (0, -36.2, EJ+7.3)], .175, 4, color='#8d9499', fino=True)
        p.caja(O_, (0, -15., EJ+R+.05), (.14, .2, .1), color='#ff5a4a', bisel=0)
        # Tren de aterrizaje.
        if tren:
            def rueda(x, f, r, w):
                p.torno(L_, (x, f, r), [(.001, -w), (r*.86, -w), (r, -w*.5), (r, w*.5), (r*.86, w), (.001, w)], 18, ladeo=90, color=NEGRO)
                for k in S:
                    p.torno('juego31', (x+k*w*1.02, f, r), [(.001, 0), (r*.48, 0), (r*.44, .02)], 12, ladeo=k*90, color='#c9ced1', fino=True)
            for s in S:
                rueda(s*.24, -5.1, .4, .11)
                for x in (3.45, 4.15):
                    rueda(s*x, -17.9, .58, .2)
                p.tubo('juego31', [(s*3.8, -17.9, .58), (s*3.7, -17.7, 2.8)], .12, 8, color='#c9ced1')
                p.tubo('juego31', [(s*3.8, -17.9, 1.2), (s*2.2, -17.8, 2.5)], .05, 6, color='#c9ced1', fino=True)
                p.caja(L_, (s*4.5, -17.8, 1.9), (.05, 1.1, 1.4), color=BLANCO, fino=True)
                p.caja(L_, (s*.42, -4.5, 1.9), (.04, 1.5, .62), color=BLANCO, fino=True)
            p.tubo('juego31', [(0, -5.1, .4), (0, -4.8, 2.3)], .09, 8, color='#c9ced1')
            p.caja(O_, (0, -4.72, 1.5), (.2, .05, .12), color='#fff2c8', bisel=0, fino=True)
        if not abierto:
            return
        # Por dentro: forro, piso, mamparos, portaequipajes y luz.
        l = []
        dentro = [e for e in est if -25.6 < e[0] < -4.4]
        for a, b in zip(dentro, dentro[1:]):
            for i in range(len(ang)):
                if not hueco(a, i):
                    h0, h1 = ang[i], ang[(i+1) % len(ang)]
                    l.append((pt(a, h0, .955), pt(a, h1, .955), pt(b, h1, .955), pt(b, h0, .955)))
        malla(p, L_, [q for t in l for q in t], [(4*i, 4*i+1, 4*i+2, 4*i+3) for i in range(len(l))], color='#ece8dc', suave=40, pega=True)
        box(p, LO, 0, -14.9, PISO_AVION-.06, 3.5, 21., .06, '#3a4f73', 0)
        box(p, LO, 0, -15.4, PISO_AVION+.002, .6, 19.6, .01, '#7a2f2c', 0)
        for f in (-4.55, -25.3):
            p.torno(L_, (0, f, EJ), [(.01, 0), (1.9, 0), (1.9, .06), (.01, .06)], 32, cabeceo=90, color='#dcd6c6')
        box(p, L_, 0, -4.63, PISO_AVION, .8, .05, 1.9, '#8fa0ad', .01)
        for s in S:
            p.caja(L_, (s*1.12, -16., EJ+1.12), (.66, 17.6, .38), color='#f4f0e4', bisel=.06, ladeo=s*-20)
            p.caja(O_, (s*.62, -16., EJ+1.5), (.1, 17.4, .03), color='#fff0cf', bisel=0)
            for i in range(0 if p.sencilla else 32):
                f = -7.9-.53*i
                g = 1.375
                for k, w, h, c, b in ((.953, .36, .48, '#d8d2c2', .05), (.947, .22, .33, '#d3ecf8', .04)):
                    p.caja(L_, (s*R*k*sin(g), f, EJ+R*k*cos(g)), (.014, w, h), color=c, bisel=b, ladeo=s*11)
        box(p, L_, -1.1, -7.25, PISO_AVION, 1.3, .06, 2.1, '#e2dccb', .01)
        box(p, L_, -1.05, -5.2, PISO_AVION, 1.1, .7, 1.1, '#c9ced1', .02)
        for f in (-5.97, -6.93):
            p.tubo('juego31', [pt((f, R, 0), g, 1.005) for g in paso], .045, 6, color=GRIS)
        p.caja(L_, (R+.12, -5.5, EJ+.2), (.1, .9, 1.9), color=BLANCO, bisel=.04, giro=4)
    return hacer


def nombre(texto, emblema):
    """Lo que dice cada aerolínea: el letrero de los dos lados y su figura en la cola."""
    def hacer(p):
        for s in S:
            with en(p, s*1.67, -11.3, EJ+1.04, giro=s*90, cabeceo=-32):
                letras(p, texto, 0, .03, -.36, .74, '#22304f', .08, lejos=True)
            with en(p, s*.17, -34.2, EJ+4.2, giro=s*90):
                emblema(p, s)
    return hacer


def condor(p, s):
    for d in S:
        p.placa(L_, (0, 0, 0), [(0, .2), (d*.5, .75), (d*1.3, .9), (d*1.15, .6), (d*.95, .55), (d*.85, .3), (d*.6, .25), (d*.5, 0), (d*.2, -.1), (0, -.5)], .03, color=BLANCO, bisel=0)
    p.torno(L_, (0, .03, .34), [(.16, 0), (.16, .02), (.001, .03)], 12, cabeceo=-90, color='#f6c9b0')


def sol(p, s):
    p.torno(L_, (0, 0, .2), [(.5, 0), (.5, .03), (.001, .04)], 20, cabeceo=-90, color='#ffe08a')
    for i in range(12):
        g = 2*pi*i/12
        p.placa(L_, (0, 0, .2), [(.6*sin(g-.14), .6*cos(g-.14)), (1.05*sin(g), 1.05*cos(g)), (.6*sin(g+.14), .6*cos(g+.14))], .03, color='#ffe08a', bisel=0)


def frailejon(p, s):
    for i in range(9):
        g = -1.35+2.7*i/8
        p.placa(L_, (0, 0, -.1), [(.1*sin(g-.3), .1*cos(g-.3)), (.95*sin(g-.09), .95*cos(g-.09)), (1.1*sin(g), 1.1*cos(g)), (.95*sin(g+.09), .95*cos(g+.09)), (.1*sin(g+.3), .1*cos(g+.3))], .03, color='#dff0c8' if i % 2 else BLANCO, bisel=0)
    p.caja(L_, (0, .015, -.55), (.26, .03, .9), color='#dccfae', bisel=0)


def puente(p):
    """Puente de abordaje en escuadra: sale del muro (f=0), baja medio metro y dobla hacia la puerta del avión."""
    z0, z1, c = 4.02, PISO_AVION, '#c3c9cc'
    L1, W = 15.2, 1.28
    zf = lambda f: z0+(z1-z0)*min(1, -f/12.7)
    # Tramo largo: piso, techo, y costados de lámina abajo y vidrio arriba.
    n = 8
    for i in range(n):
        a, b = -12.7*i/n, -12.7*(i+1)/n
        malla(p, LO, [(-W, a, zf(a)), (W, a, zf(a)), (W, b, zf(b)), (-W, b, zf(b))], [(0, 3, 2, 1), (1, 2, 3, 0)], color='#46566e')
        for s in S:
            for h0, h1, m, col in ((-.25, .95, L_, c), (2.15, 2.65, L_, c)):
                malla(p, m, [(s*W, a, zf(a)+h0), (s*W, b, zf(b)+h0), (s*W, b, zf(b)+h1), (s*W, a, zf(a)+h1)], [(0, 1, 2, 3), (3, 2, 1, 0)], color=col)
            p.caja(G_, (s*W, a, zf(a)+1.2), (.1, .1, 2.9), color='#8d959a')
        malla(p, L_, [(-W, a, zf(a)+2.65), (W, a, zf(a)+2.65), (W, b, zf(b)+2.65), (-W, b, zf(b)+2.65)], [(0, 1, 2, 3), (3, 2, 1, 0)], color='#d8dcde')
        p.caja(O_, (0, (a+b)/2, zf((a+b)/2)+2.6), (.16, 1., .03), color='#fff4dc', bisel=0)
    # Codo y cabina.
    p.caja(LO, (-1.96, -13.95, z1-.03), (6.5, 2.5, .06), color='#46566e', bisel=0)
    p.caja(L_, (-1.96, -13.95, z1+2.67), (6.5, 2.6, .08), color='#d8dcde')
    p.caja(O_, (-1.6, -13.95, z1+2.6), (4.6, .16, .03), color='#fff4dc', bisel=0)
    p.caja(L_, (-1.96, -15.2, z1+.35), (6.5, .07, 1.2), color=c)
    p.caja(L_, (-1.96, -15.2, z1+2.4), (6.5, .07, .5), color=c)
    p.caja(L_, (W, -13.95, z1+1.2), (.07, 2.5, 2.9), color=c)
    p.caja(L_, (-3.24, -12.7, z1+.35), (3.9, .07, 1.2), color=c)
    p.caja(L_, (-3.24, -12.7, z1+2.4), (3.9, .07, .5), color=c)
    for x in (-5.1, -3.2, -1.3, .6):
        p.caja(G_, (x, -15.2, z1+1.2), (.1, .12, 2.9), color='#8d959a')
        if x < -1:
            p.caja(G_, (x, -12.7, z1+1.2), (.1, .12, 2.9), color='#8d959a')
    # Fuelle contra el avión.
    for i in range(5):
        x = -5.25-i*.13
        q = [(x, -15.3+.04*i, z1-.2), (x, -15.3+.04*i, z1+2.5), (x, -14.9, z1+2.85), (x, -13., z1+2.85), (x, -12.6-.04*i, z1+2.5), (x, -12.6-.04*i, z1-.2)]
        p.tubo(LO, q, .085, 5, color='#2f3338')
    # Apoyos: tambor en el muro, columna y carro con ruedas.
    p.torno(L_, (0, .1, 0), [(.9, 0), (.9, .3), (.42, .4), (.42, 3.3), (1.3, 3.65)], 18, color=BLANCO)
    for s in S:
        p.caja(G_, (s*.95, -10.6, 2.2), (.28, .34, 3.), color='#8d959a')
    p.caja(G_, (0, -10.6, 1.), (2.9, .5, .4), color='#e0a52a')
    for s in S:
        p.torno(L_, (s*1.1, -10.6, .5), [(.001, -.17), (.42, -.17), (.5, -.1), (.5, .1), (.42, .17), (.001, .17)], 16, ladeo=90, color=NEGRO)
    p.caja(G_, (1.75, -12.6, 1.95), (.8, 1.2, .06), color='#8d959a', fino=True)
    for i in range(12):
        p.caja(G_, (1.75, -11.9+.28*i, 3.3-.27*i), (.8, .26, .03), color='#8d959a', fino=True)


# ------------------------------------------------------------------ el salón
def mostrador(p):
    """Un puesto de registro: mueble, báscula, banda y pantalla azul arriba. Quien viaja llega por +f."""
    p.caja(L_, (-.38, .1, .55), (1.06, .62, 1.1), color=HUESO, bisel=.02)
    p.caja(L_, (-.38, .16, 1.12), (1.14, .78, .05), color='#8a6a4a')
    p.caja(L_, (-.38, .42, .55), (1.0, .02, .9), color='#1f4f8f')
    p.caja(L_, (-.38, .435, .78), (.7, .01, .06), color=AMAR, bisel=0, fino=True)
    p.caja(G_, (.54, .25, .17), (.66, 1.1, .34), color='#9aa2a6')
    p.caja(LO, (.54, .25, .35), (.54, 1.08, .03), color='#2a2c30')
    p.caja(G_, (.54, -1., .22), (.66, 1.4, .3), color='#9aa2a6')
    p.caja(LO, (.54, -1., .38), (.54, 1.38, .03), color='#2a2c30')
    for s in S:
        p.caja(G_, (.54+s*.3, -.4, .46), (.04, 2.5, .14), color='#c9ced1', fino=True)
    p.caja(L_, (-.3, -.12, 1.36), (.5, .05, .34), color=NEGRO, cabeceo=-8)
    p.caja(O_, (-.3, -.155, 1.36), (.44, .01, .28), color='#9fd0ff', bisel=0, cabeceo=-8, fino=True)
    p.caja(L_, (-.3, -.14, 1.17), (.08, .08, .08), color=NEGRO, fino=True)
    p.caja(L_, (-.3, -.28, 1.16), (.42, .15, .02), color='#33363b', fino=True)
    for x in (-.9, .9):
        p.caja(G_, (x, -.3, 1.55), (.07, .07, 3.1), color='#8d959a')
    p.caja(L_, (0, -.3, 2.75), (1.9, .12, .56), color='#15304f')
    p.caja(O_, (0, -.235, 2.75), (1.74, .01, .44), color='#2f7fd6', bisel=0)
    letras(p, 'REGISTRO', 0, -.225, 2.78, .15, BLANCO, .012)
    for i in range(3):
        p.caja(L_, (-.3+.3*i, -.225, 2.62), (.22, .01, .035), color='#cfe4ff', bisel=0, fino=True)


VUELOS = [('CD 104', 'LETICIA', '06:40', '1', 'EMBARCA'), ('MU 221', 'CARTAGENA', '07:05', '5', 'EMBARCA'), ('FR 018', 'PASTO', '07:20', '3', 'A TIEMPO'), ('CD 330', 'SAN ANDRES', '07:45', '7', 'A TIEMPO'), ('MU 505', 'QUIBDO', '08:10', '2', 'POR NEBLINA'), ('FR 112', 'YOPAL', '08:25', '4', 'A TIEMPO'), ('CD 072', 'MEDELLIN', '08:40', '6', 'A TIEMPO'), ('MU 340', 'RIOHACHA', '09:00', '2', 'A TIEMPO'), ('FR 226', 'BUCARAMANGA', '09:15', '3', 'A TIEMPO')]


def tablero(p):
    """El tablero de tablillas que suena al cambiar. Cuelga del techo; el origen es su borde de abajo."""
    W, H = 9.6, 4.3
    p.caja(L_, (0, 0, H/2), (W, .5, H), color='#1b1c20', bisel=.04)
    for s in S:
        p.tubo(G_, [(s*3.6, 0, H), (s*3.6, 0, H+5.5)], .03, 6, color='#8d959a')
    for giro in (0, 180):
        with en(p, 0, 0, 0, giro=giro):
            p.caja(L_, (0, .252, H-.36), (W-.3, .02, .5), color=AMAR)
            letras(p, 'SALIDAS', -3.5, .265, H-.5, .3, '#1b1c20', .012, lejos=True)
            for t, x in (('DESTINO', -1.5), ('HORA', 1.15), ('PUERTA', 2.35), ('ESTADO', 3.75)):
                letras(p, t, x, .265, H-.44, .16, '#1b1c20', .01)
            for j, fila in enumerate(VUELOS):
                z = H-1.02-j*.37
                for x, w in ((-3.85, 1.25), (-1.45, 2.5), (1.15, .95), (2.35, .6), (3.75, 1.65)):
                    p.caja(L_, (x, .255, z), (w, .02, .29), color='#2a2c31', bisel=0)
                    p.caja(L_, (x, .267, z), (w, .004, .012), color='#101114', bisel=0, fino=True)
                for t, x in zip(fila, (-3.85, -1.45, 1.15, 2.35, 3.75)):
                    letras(p, t, x, .268, z-.085, .17 if t != 'POR NEBLINA' else .14, '#ffd98a' if t == 'POR NEBLINA' else '#9dffb0' if t == 'EMBARCA' else BLANCO, .006)


def senal(texto, flecha, c='#1b1c20', d=AMAR):
    """Señal negra colgante, de dos caras."""
    def hacer(p):
        w = .34+.21*len(texto)+.5
        p.caja(L_, (0, 0, .25), (w, .14, .5), color=c, bisel=.02)
        for s in S:
            p.tubo(G_, [(s*w*.36, 0, .5), (s*w*.36, 0, 3.4)], .016, 5, color='#8d959a')
        for giro in (0, 180):
            with en(p, 0, 0, 0, giro=giro):
                letras(p, texto, .25 if flecha < 0 else -.25, .075, .14, .22, BLANCO, .01, lejos=True)
                k = flecha*(1 if giro == 0 else -1)
                x = k*(w/2-.3)
                p.caja(L_, (x, .075, .25), (.4, .01, .4), color=d, bisel=0)
                if flecha:
                    p.placa(L_, (x, .08, .25), [(-k*.13, .03), (k*.02, .03), (k*.02, .11), (k*.15, 0), (k*.02, -.11), (k*.02, -.03), (-k*.13, -.03)], .008, color=c, bisel=0)
    return hacer


def techo(x, f):
    """Altura de la cubierta ondulada del salón."""
    return 16.2-1.6*cos(2*pi*x/24)+.03*f


def columna(f0):
    """Tambor blanco y cuatro brazos de acero que abren hasta la onda de la cubierta."""
    def hacer(p):
        p.torno(L_, (0, 0, 0), [(.74, 0), (.74, .22), (.68, .26), (.68, 4.4), (.72, 4.46), (.5, 4.7)], 26, color=BLANCO)
        p.torno(G_, (0, 0, 4.6), [(.3, 0), (.24, 4.6)], 16, color='#dfe3e4')
        for s in S:
            for t in S:
                z = techo(3.9, f0+t*3.1)-.55
                p.tubo(G_, [(0, 0, 9.), (s*1.3, t*1.1, 11.2), (s*3.9, t*3.1, z)], [.17, .14, .09], 10, color='#dfe3e4')
                p.torno(G_, (s*3.9, t*3.1, z-.15), [(.09, 0), (.26, .2), (.26, .3)], 10, color='#8d959a', fino=True)
        p.torno(G_, (0, 0, 8.9), [(.24, 0), (.34, .16), (.34, .36), (.2, .5)], 14, color='#8d959a')
    return hacer


def cubierta(p):
    """Onda de 24 metros: lámina blanca arriba, listones claros abajo, luces y el cierre contra las salas."""
    F0, F1 = -7., 57.
    n = 10 if p.sencilla else 24
    xs = [-12+24*i/n for i in range(n+1)]
    malla(p, 'lamina', [(x, f, techo(x, f)) for x in xs for f in (F0, F1)], [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(n)], color='#eceeed', suave=60)
    malla(p, L_, [(x, f, techo(x, f)-.42) for x in xs for f in (F0, F1-.3)], [(2*i+1, 2*i+3, 2*i+2, 2*i) for i in range(n)], color='#4a4138', suave=60)
    m = 12 if p.sencilla else 36
    for i in range(m):
        x = -12+24*(i+.5)/m
        w = 24/m*.39
        q = [(x+d, f, techo(x+d, f)-h) for h in (.5, .44) for d, f in ((-w, F0), (w, F0), (w, F1-.3), (-w, F1-.3))]
        malla(p, L_, q, [(3, 2, 1, 0), (0, 1, 5, 4), (2, 3, 7, 6)], color='#ead6b6' if i % 3 else '#e0c9a4')
    for x in (-9., -3., 3., 9.):
        for f in range(-3, 55, 6):
            k = -3.2*pi/24*-sin(2*pi*x/24)
            p.caja(O_, (x, f, techo(x, f)-.53), (.2, 2.6, .03), color='#fff3da', bisel=0, ladeo=-degrees_(k))
    # Canto de la cubierta hacia la ciudad y cierre contra las salas.
    for f, z0, c, v in ((F1, .95, '#f4f5f3', 1), (F0+1., 6.5, '#e3e5e2', -1)):
        pts = [q for x in xs for q in ((x, f, techo(x, f)-(z0 if v > 0 else 0)+(0 if v > 0 else -(techo(x, f)-12.))), (x, f, techo(x, f)+.04))]
        cs = [(2*i, 2*i+2, 2*i+3, 2*i+1) for i in range(n)]
        malla(p, L_, pts, cs+[c_[::-1] for c_ in cs], color=c)
    malla(p, L_, [q for x in xs for q in ((x, F1, techo(x, F1)-.95), (x, F1-1.4, techo(x, F1-1.4)-.5))], [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(n)], color='#dfe2e0')
    p.caja(O_, (0, F0+1.09, 12.35), (23.6, .03, .08), color='#fff3da', bisel=0)
    for x in (-12., -6., 0., 6.):
        p.tubo(G_, [(x, F0+1.1, 12.), (x, F0+1.1, techo(x, F0+1)-.5)], .05, 6, color='#8d959a', fino=True)


def degrees_(k):
    return atan2(k, 1)*180/pi


def fachada(puerta):
    """Retícula de aluminio de 24 metros. Los vidrios los pone el mundo."""
    def hacer(p):
        c = '#5a646a'
        for i in range(8):
            x = -12+3*i
            z0 = 3.4 if puerta and x == 0 else 0
            z1 = techo(x, 44)-.5
            p.caja(G_, (x, 0, (z0+z1)/2), (.1, .34, z1-z0), color=c)
            if not p.sencilla:
                p.caja(G_, (x, .2, (z0+z1)/2), (.05, .1, z1-z0), color='#aab2b6', bisel=0)
        for z in (.12, 3.4, 6.7, 10., 13.3):
            for x0, x1 in ((-12, -3), (-3, 3), (3, 12)):
                if z < 1 and puerta and x0 == -3:
                    continue
                p.caja(G_, ((x0+x1)/2, 0, z), (x1-x0, .22, .24 if z < 1 else .1), color=c, bisel=0)
        n = 8 if p.sencilla else 16
        for i in range(n):
            a, b = -12+24*i/n, -12+24*(i+1)/n
            za, zb = techo(a, 44)-.5, techo(b, 44)-.5
            malla(p, G_, [(x, f, z) for f in (-.15, .15) for x, z in ((a, za-.25), (b, zb-.25), (b, zb+.1), (a, za+.1))], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1)], color=c)
        # Parasoles de lámina perforada en la parte alta.
        for z in (10.6, 11.2, 11.8, 12.4):
            p.caja(G_, (0, .55, z), (24., .36, .04), color='#dfe3e4', cabeceo=18, bisel=0)
        for x in range(-12, 12, 3):
            p.caja(G_, (x, .42, 11.5), (.04, .5, 2.2), color='#8d959a', bisel=0, fino=True)
        if puerta:
            p.caja(L_, (0, .5, 3.25), (6.4, 1.6, .5), color='#1b1c20', bisel=.03)
            p.caja(O_, (0, .5, 2.985), (5.6, .5, .02), color='#fff3da', bisel=0)
            for giro in (0, 180):
                with en(p, 0, .5, 0, giro=giro):
                    letras(p, 'SALIDAS Y LLEGADAS' if giro == 0 else 'TAXIS Y BUSES', 0, .81, 3.12, .24, AMAR, .01, lejos=True)
            for s in S:
                p.caja(G_, (s*2.95, .2, 1.5), (.14, .7, 3.), color=c)
                for x in (1.62, 2.86):
                    p.caja(G_, (s*x, .12, 1.5), (.06, .06, 2.9), color='#aab2b6')
                for z in (.1, 2.9):
                    p.caja(G_, (s*2.24, .12, z), (1.24, .06, .09), color='#aab2b6')
                p.caja(V_, (s*2.24, .12, 1.5), (1.2, .015, 2.7), color='#ffffff', bisel=0) if p.sencilla else None
    return hacer


def zt(f):
    """Altura del techo de las salas de espera."""
    return 11.+1.7*sin(pi/2*(f+43.)/38.)


def ventanal(puerta):
    """Veinte metros de la cara que da a la plataforma: abajo servicio, arriba vidrio. f=0 es el plano del vidrio."""
    def hacer(p):
        c = '#5a646a'
        p.caja(L_, (0, -.05, 1.82), (20., .3, 3.94), color='#b9bcb9', bisel=0)
        p.caja(L_, (0, -.06, 3.86), (20., .5, .34), color=BLANCO, bisel=.02)
        for i in range(8):
            p.caja(L_, (-8.75+2.5*i, -.215, 1.7), (2.42, .05, 3.3), color='#d6d8d4' if i % 2 else '#cdd0cc', bisel=.01, fino=True)
        for x, w in ((-6.2, 3.4), (5., 3.4)):
            p.caja('lamina', (x, -.26, 1.45), (w, .05, 2.9), color='#7e8a92' if x < 0 else '#3c5f86')
            p.caja(L_, (x, -.25, 2.98), (w+.3, .1, .16), color=AMAR)
            for s in S:
                p.caja(L_, (x+s*(w/2+.1), -.3, .5), (.16, .16, 1.), color=AMAR, fino=True)
        p.caja(L_, (9.2, -.26, 1.05), (1., .05, 2.1), color='#8a2f2b', fino=True)
        p.caja(O_, (0, -.3, 3.4), (18., .04, .05), color='#ffe6b8', bisel=0, fino=True)
        z1 = zt(-40)-.5
        for i in range(8):
            x = -10+2.5*i
            p.caja(G_, (x, 0, (3.9+z1)/2), (.1, .3, z1-3.9), color=c)
        for z in (4.02, 6.6, 9.2, z1):
            for x0, x1 in ((-10, -2.5), (-2.5, 0), (0, 10)):
                if puerta and x0 == -2.5 and z < 5:
                    continue
                p.caja(G_, ((x0+x1)/2, 0, z), (x1-x0, .22, .22 if z < 5 or z == z1 else .1), color=c, bisel=0)
        if puerta:
            p.caja(L_, (-1.25, 0, 6.5), (2.5, .5, .3), color='#1b1c20', bisel=.02)
            p.caja(O_, (-1.25, .26, 6.5), (1.9, .01, .14), color='#7dff9a', bisel=0)
    return hacer


def sala(p):
    """Veinte metros de techo de las salas: curva suave, listones, claraboya y luces."""
    F0, F1 = -43.5, -5.
    n = 5 if p.sencilla else 10
    fs = [F0+(F1-F0)*i/n for i in range(n+1)]
    for z, m, c, r in ((0., 'lamina', '#e4e7e6', 1), (-.45, L_, '#4a4138', -1)):
        cs = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(n)]
        malla(p, m, [(x, f, zt(f)+z) for f in fs for x in (-10., 10.)], cs if r > 0 else [q[::-1] for q in cs], color=c, suave=50)
    k = 10 if p.sencilla else 26
    for i in range(k):
        x = -10+20*(i+.5)/k
        w = 20/k*.4
        cs = [(2*j+1, 2*j, 2*j+2, 2*j+3)[::-1] for j in range(n)]
        malla(p, L_, [(x+d, f, zt(f)-.52) for f in fs for d in (-w, w)], [q[::-1] for q in cs], color='#ead6b6' if i % 3 else '#e0c9a4', suave=50)
    for f in (-37., -31., -25., -19., -13., -8.):
        for x in (-7.5, -2.5, 2.5, 7.5):
            p.caja(O_, (x, f, zt(f)-.56), (2.2, .2, .03), color='#fff3da', bisel=0)
    for f, d in ((F0, 1.), (F1, .7)):
        p.caja(L_, (0, f, zt(f)-.35), (20., .2, d), color='#f4f5f3', bisel=0)
    p.caja('juego29', (0, -22., zt(-22.)+.3), (6., 9., .3), color='#ffffff')
    for x, f in ((-7., -30.), (7., -14.)):
        p.caja(G_, (x, f, zt(f)+.7), (2.2, 3., 1.3), color='#b9c0c2', bisel=.04)
        p.torno(G_, (x, f, zt(f)+1.35), [(.8, 0), (.8, .2), (.001, .2)], 16, color='#8d959a', fino=True)


def zm(v):
    """Bóveda de los muelles, medida desde su eje."""
    return 11.21+1.9*(1-(v/18.)**2)


def muelle(p):
    """Veinte metros de bóveda de muelle: lámina, listones, claraboya corrida y luces. El eje del muelle va sobre x."""
    V = 18.7
    n = 6 if p.sencilla else 14
    vs = [-V+2*V*i/n for i in range(n+1)]
    for z, m, c, r in ((0., 'lamina', '#e4e7e6', 1), (-.45, L_, '#4a4138', -1)):
        cs = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(n)]
        malla(p, m, [(x, v, zm(v)+z) for v in vs for x in (-10., 10.)], cs if r > 0 else [q[::-1] for q in cs], color=c, suave=50)
    k = 10 if p.sencilla else 26
    for i in range(k):
        x = -10+20*(i+.5)/k
        w = 20/k*.4
        malla(p, L_, [(x+d, v, zm(v)-.52) for v in vs for d in (-w, w)], [(2*j+1, 2*j, 2*j+2, 2*j+3) for j in range(n)], color='#ead6b6' if i % 3 else '#e0c9a4', suave=50)
    for v in (-14., -7., 7., 14.):
        for x in (-7.5, -2.5, 2.5, 7.5):
            p.caja(O_, (x, v, zm(v)-.57), (2.2, .2, .03), color='#fff3da', bisel=0)
    p.caja(O_, (0, 0, zm(0)-.56), (19.6, 1.2, .03), color='#eef6ff', bisel=0)
    p.caja('juego29', (0, 0, zm(0)+.14), (20., 2.6, .34), color='#ffffff', bisel=0)
    for s in S:
        p.caja(L_, (0, s*V, zm(V)-.28), (20., .18, .8), color='#f4f5f3', bisel=0)
    p.caja(G_, (4., 9., zm(9.)+.6), (2.4, 2., 1.2), color='#b9c0c2', bisel=.04)


def pilar(p):
    """Pilar redondo de las salas, con su anillo de luz."""
    p.torno(L_, (0, 0, 0), [(.5, 0), (.5, .2), (.42, .24), (.42, 9.)], 22, color=BLANCO)
    p.torno(O_, (0, 0, 3.1), [(.43, 0), (.47, .02), (.47, .1), (.43, .12)], 22, color='#fff3da')


def escalera(p):
    """Escalera eléctrica de 3,9 metros de subida hacia -f; el pie queda en f=0."""
    n, t, h = 15, .42, .26
    for i in range(n):
        p.caja(G_, (0, -t*(i+.5), h*(i+1)-.13), (1., t, .26), color='#8d959a', bisel=0)
        for k in range(8):
            p.caja(G_, (-.44+.126*k, -t*(i+.5), h*(i+1)+.004), (.05, t-.02, .012), color='#5b6166', bisel=0, fino=True)
        p.caja(L_, (0, -t*i-.02, h*(i+1)+.006), (1., .035, .014), color='#e6b432', bisel=0, fino=True)
    for s in S:
        x = s*.62
        b = [(.9, 0), (-.1, 0), (-t*n-.9, h*n), (-t*n-.9, h*n-.5), (-t*n, h*n-.5), (.2, -.0), (.9, -.0)]
        malla(p, G_, [(x+q*.1, f, z) for q in S for f, z in ((.9, 0), (.9, .16), (0, .3), (-t*n, h*n+.3), (-t*n-1., h*n+.3), (-t*n-1., h*n-.3), (-t*n, h*n-.5), (-.3, 0))], [tuple(range(7, -1, -1)), tuple(range(8, 16))]+[(i, (i+1) % 8, 8+(i+1) % 8, 8+i) for i in range(8)], color='#c9ced1', suave=20)
        malla(p, V_, [(x, f, z) for f, z in ((.7, .16), (.7, 1.), (0, 1.14), (-t*n, h*n+1.05), (-t*n-.9, h*n+1.05), (-t*n-.9, h*n+.3), (-t*n, h*n+.3), (0, .3))], [tuple(range(8)), tuple(range(7, -1, -1))], color='#dfeef2')
        p.tubo(L_, [(x, .78, .3), (x, .86, .7), (x, .72, 1.04), (x, 0, 1.18), (x, -t*n, h*n+1.1), (x, -t*n-.9, h*n+1.1), (x, -t*n-1.05, h*n+.8), (x, -t*n-.98, h*n+.4)], .05, 7, color='#1f2125')


def silla(p):
    """Fila de cuatro sillas de sala de espera; mira hacia +f."""
    p.caja(G_, (0, -.02, .36), (2.44, .08, .07), color='#8d959a')
    for x in (-.95, .95):
        p.tubo(G_, [(x, .28, .03), (x, 0, .34), (x, -.3, .03)], .028, 6, color='#c9ced1')
    for i in range(4):
        x = -.915+.61*i
        p.moldura(LO, (x, 0, 0), [(.27, .4), (.28, .46), (.05, .445), (-.17, .43), (-.25, .62), (-.33, .92), (-.37, .92), (-.3, .6), (-.22, .39)], .54, bisel=.02, color='#2b2e34', suave=50)
        for s in S:
            p.caja(G_, (x+s*.295, -.03, .62), (.03, .36, .03), color='#c9ced1', fino=True)


def filtro(p):
    """Seguridad: arco, banda con rayos X y bandejas. Se pasa hacia -f."""
    for s in S:
        p.caja(L_, (s*.72, 0, 1.1), (.14, .6, 2.2), color='#d9dde0', bisel=.02)
        p.caja(O_, (s*.72, .305, 1.75), (.05, .01, .3), color='#7dff9a', bisel=0, fino=True)
    p.caja(L_, (0, 0, 2.26), (1.58, .6, .22), color='#d9dde0', bisel=.02)
    p.caja(O_, (0, .305, 2.26), (.5, .01, .08), color='#7dff9a', bisel=0)
    p.caja(G_, (1.72, 0, .36), (.86, 4.6, .6), color='#9aa2a6')
    p.caja(LO, (1.72, 0, .68), (.7, 4.5, .04), color='#25272b')
    p.caja(L_, (1.72, -.1, 1.12), (.98, 1.5, .86), color='#e6e8e6', bisel=.05)
    p.caja(L_, (1.72, .66, .98), (.7, .02, .5), color='#25272b')
    for i in range(6):
        p.caja(LO, (1.44+.112*i, .68, .97), (.1, .01, .48), color='#3a3d43', bisel=0, fino=True)
    p.caja(L_, (1.72, -.1, 1.62), (.4, .5, .14), color='#1f4f8f', fino=True)
    for f, c in ((1.3, '#6f7b86'), (1.9, '#6f7b86'), (-1.5, '#6f7b86')):
        p.caja(L_, (1.72, f, .75), (.46, .36, .1), color=c, bisel=.02)
        p.caja(LO, (1.72, f, .8), (.34, .24, .1), color=Random(str(f)).choice(('#8a4a3a', '#33507a', '#c9a24a')), bisel=.03, fino=True)
    p.caja(L_, (2.52, -.4, .5), (.5, .7, 1.), color=HUESO, bisel=.02)
    p.caja(L_, (2.52, -.4, 1.24), (.5, .06, .36), color=NEGRO, giro=90, fino=True)


def fila(p):
    """Postes con cinta, dos metros."""
    for x in (-1., 1.):
        p.torno(G_, (x, 0, 0), [(.17, 0), (.17, .02), (.05, .05), (.03, .08), (.03, .96), (.045, .98), (.045, 1.06), (.001, 1.07)], 12, color='#c9ced1')
    p.caja(L_, (0, 0, .97), (1.94, .006, .06), color='#1f4f8f', bisel=0)


def maleta(p):
    """Maleta rígida parada sobre sus ruedas; se tiñe."""
    p.caja(G_, (0, 0, .36), (.44, .25, .6), color='#ffffff', bisel=.05, segmentos=3)
    for i in range(5):
        for s in S:
            p.caja(G_, (-.15+.075*i, s*.127, .36), (.025, .012, .48), color='#e8e8e8', bisel=0, fino=True)
    for s in S:
        for f in S:
            p.torno(L_, (s*.16, f*.08, .035), [(.001, -.02), (.035, -.02), (.035, .02), (.001, .02)], 8, ladeo=90, color=NEGRO, fino=True)
    p.tubo(L_, [(-.1, -.08, .66), (-.1, -.08, .98), (.1, -.08, .98), (.1, -.08, .66)], .012, 5, color='#3c4045')
    p.caja(L_, (0, 0, .69), (.16, .03, .03), color='#3c4045', fino=True)


def carrito(p):
    """Carrito con equipaje de varios colores."""
    for s in S:
        p.tubo(G_, [(s*.27, .5, .16), (s*.27, -.42, .16), (s*.27, -.5, 1.02)], .018, 6, color='#c9ced1')
    for z in (.5, .8, 1.02):
        p.tubo(G_, [(-.27, -.42-.08*(z-.16), z), (.27, -.42-.08*(z-.16), z)], .015, 5, color='#c9ced1')
    p.caja(G_, (0, .05, .16), (.54, .92, .03), color='#9aa2a6')
    for x, f in ((-.24, -.38), (.24, -.38), (0, .44)):
        p.torno(L_, (x, f, .07), [(.001, -.025), (.07, -.025), (.07, .025), (.001, .025)], 10, ladeo=90, color=NEGRO)
    for z, w, h, c, g in ((.18, .5, .3, '#33507a', 2), (.49, .46, .26, '#a8452f', -4), (.76, .4, .2, '#c9a24a', 7)):
        p.caja(LO, (0, .04, z+h/2), (w, .7, h), color=c, bisel=.05, giro=g, segmentos=2)
        p.caja(L_, (0, .4, z+h/2), (.14, .02, .04), color=NEGRO, giro=g, fino=True)


def banda(p):
    """Banda de equipaje: óvalo de 15 por 5 con su isla. Las maletas las mueve el mundo."""
    A, B = 5., 2.5
    def ov(r, m=14):
        return [(A+r*sin(pi*i/m), r*cos(pi*i/m)) for i in range(m+1)]+[(-A-r*sin(pi*i/m), -r*cos(pi*i/m)) for i in range(m+1)]
    for r0, r1, z0, z1, m, c in ((B, B, 0, .34, L_, '#d3d7d8'), (B, B-.1, .34, .4, G_, '#8d959a'), (B-.1, 1.2, .4, .4, LO, '#26282c'), (1.2, 1.12, .4, .5, G_, '#8d959a'), (1.12, 1.12, .5, .52, L_, HUESO)):
        a, b = ov(r0), ov(r1)
        n = len(a)
        malla(p, m, [(x, f, z0) for x, f in a]+[(x, f, z1) for x, f in b], [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[(n+i, n+(i+1) % n, (i+1) % n, i) for i in range(n)], color=c)
    a = ov(1.12)
    malla(p, L_, [(x, f, .52) for x, f in a], [tuple(range(len(a)-1, -1, -1))], color=HUESO)
    for i in range(44):
        x = -4.9+9.8*(i % 22)/21
        p.caja(LO, (x, (1 if i < 22 else -1)*1.83, .406), (.02, 1.2, .006), color='#3d4046', bisel=0, fino=True)
    for x in (-3., 3.):
        p.caja(G_, (x, 0, 1.5), (.14, .14, 2.), color='#8d959a')
    p.caja(L_, (0, 0, 2.6), (6.6, .3, .7), color='#1b1c20', bisel=.03)
    for giro in (0, 180):
        with en(p, 0, 0, 0, giro=giro):
            letras(p, 'EQUIPAJE', -1.2, .155, 2.47, .28, BLANCO, .012, lejos=True)
            p.caja(O_, (2.1, .155, 2.6), (1.7, .01, .44), color='#2f7fd6', bisel=0)
    p.caja(G_, (0, 0, .95), (1.5, 1.2, .9), color='#c9ced1', bisel=.03)
    p.caja(L_, (0, .61, .8), (.9, .02, .5), color='#26282c', fino=True)


def cafe(p):
    """Barra de café en isla."""
    for w, d, h, z, c in ((5.2, 2.6, 1.05, .525, '#6b3f2a'), (5.5, 2.9, .07, 1.09, '#e6ddc8')):
        p.caja(L_, (0, 0, z), (w, d, h), color=c, bisel=.02)
    for i in range(17):
        for s in S:
            p.caja(L_, (-2.4+.3*i, s*1.315, .55), (.05, .03, .9), color='#8a5a3a', bisel=0, fino=True)
    for x in S:
        for f in S:
            p.tubo(G_, [(x*2.3, f*1., 1.1), (x*2.3, f*1., 3.)], .03, 6, color='#3c4045')
    p.caja(L_, (0, 0, 3.15), (5.6, 3., .36), color='#26221e', bisel=.03)
    for giro in (0, 180):
        with en(p, 0, 0, 0, giro=giro):
            letras(p, 'TINTO DE ALTURA', 0, 1.51, 3.04, .24, '#ffd98a', .02, lejos=True)
    p.torno(G_, (1.3, .3, 1.12), [(.19, 0), (.2, .07), (.17, .1), (.17, .6), (.2, .66), (.13, .78), (.04, .86), (.001, .9)], 18, color='#d6b25a')
    p.caja(G_, (-.9, .1, 1.36), (1., .6, .48), color='#c9ced1', bisel=.03)
    p.caja('vidrio', (-2., .8, 1.32), (1.1, .5, .4), color='#a8c4c8')
    for i in range(10):
        p.torno(L_, (-2.4+.09*i, .8+.1*(i % 2), 1.17), [(.001, -.02), (.055, -.01), (.05, .03), (.001, .045)], 8, color=('#e0a84a', '#c98a3a')[i % 2], fino=True)
    for i in range(12):
        p.torno(L_, (.1+.1*(i % 6), .95+.1*(i//6), 1.13), [(.03, 0), (.04, .09), (.035, .09), (.028, .01)], 9, color=BLANCO, fino=True)
    for x in (-1.5, 0., 1.5):
        p.torno(O_, (x, 0, 2.7), [(.001, -.09), (.09, -.03), (.08, .06), (.001, .12)], 10, color='#ffe2a8')
        for s in S:
            p.torno(L_, (x, s*1.95, 0), [(.2, 0), (.2, .02), (.03, .05), (.03, .68), (.18, .7), (.19, .76), (.001, .78)], 14, color='#b8452f')


def tienda(texto, c, c2, clase):
    """Frente de local de seis metros, para el lado de la ciudad; su fondo está en f=0."""
    def hacer(p):
        az = Random(texto)
        p.caja(L_, (0, .06, 1.7), (6., .1, 3.4), color=HUESO)
        p.caja(L_, (0, 1.3, 3.15), (6., .16, .7), color=c, bisel=.02)
        letras(p, texto, 0, 1.385, 3.02, .3, c2, .03, lejos=True)
        for s in S:
            p.caja(L_, (s*2.94, .7, 1.7), (.12, 1.3, 3.4), color=c)
        p.caja(L_, (0, .7, 3.46), (6., 1.4, .08), color=c)
        p.caja(O_, (0, .9, 3.4), (5.4, .2, .03), color='#fff0cf', bisel=0)
        for z in (.5, 1.1, 1.7, 2.3):
            p.caja(L_, (0, .3, z), (5.7, .42, .04), color='#a67a4a')
            for i in range(19 if not p.sencilla else 7):
                x = -2.65+5.3*i/(18 if not p.sencilla else 6)
                k = az.choice(('#e8304f', '#ffb52e', '#1f8f8a', '#3f6ff0', '#7bd06a', '#f4f0e4', '#c86a3a', '#6a3ad0'))
                h = az.uniform(.16, .42)
                if clase == 'libros':
                    for j in range(3 if not p.sencilla else 1):
                        p.caja(L_, (x-.08+.08*j, .34, z+.02+h*.45+.05), (.055 if not p.sencilla else .5, .2, h*.9+.1), color=az.choice((k, '#33507a', '#a8452f', HUESO)), bisel=0)
                elif i % 3 == 0:
                    p.torno(L_, (x, .34, z+.02), [(.05, 0), (.1, h*.3), (.09, h*.6), (.04, h*.85), (.05, h)], 10, color=k)
                elif i % 3 == 1:
                    p.caja(LO, (x, .34, z+.02+h/2), (.24, .1, h), color=k, bisel=.02)
                    p.caja(LO, (x, .395, z+.02+h*.6), (.24, .006, .04), color=BLANCO, bisel=0, fino=True)
                else:
                    p.torno(LO, (x, .36, z+.02), [(.16, 0), (.17, .02), (.1, .04), (.1, .12), (.001, .15)], 12, color='#e8d8b0')
        p.caja(L_, (1.9, 1.0, .5), (1.4, .5, 1.), color=c, bisel=.02)
        p.caja(L_, (1.9, 1.0, 1.02), (1.5, .6, .05), color=HUESO)
        p.caja(L_, (1.9, .98, 1.16), (.3, .24, .22), color=NEGRO, fino=True)
    return hacer


def embarque(p):
    """Mostrador de la puerta: pantalla arriba, lector de pasabordos y cinta. Se hace fila por +f."""
    p.caja(L_, (0, 0, .55), (1.7, .6, 1.1), color=HUESO, bisel=.02)
    p.caja(L_, (0, .05, 1.12), (1.8, .76, .05), color='#8a6a4a')
    p.caja(L_, (0, .31, .55), (1.6, .02, .9), color='#1f4f8f')
    p.caja(L_, (-.3, -.1, 1.34), (.46, .05, .32), color=NEGRO, cabeceo=-8, fino=True)
    p.torno(G_, (1.3, .3, 0), [(.14, 0), (.14, .02), (.05, .05), (.05, .98), (.12, 1.02), (.12, 1.1), (.001, 1.12)], 12, color='#8d959a')
    p.caja(O_, (1.3, .33, 1.13), (.12, .1, .015), color='#7dff9a', bisel=0)
    for x in (-.8, .8):
        p.caja(G_, (x, -.25, 1.5), (.06, .06, 3.), color='#8d959a')
    p.caja(L_, (0, -.25, 2.7), (1.9, .12, .8), color='#1b1c20', bisel=.02)
    p.caja(O_, (.35, -.185, 2.7), (1., .01, .6), color='#2f7fd6', bisel=0)


def numero(n):
    def hacer(p):
        letras(p, str(n), -.6, -.18, 2.5, .44, AMAR, .02, lejos=True)
    return hacer


def jardinera(p):
    p.caja('concreto', (0, 0, .3), (2.6, .9, .6), color='#c4bfb4', bisel=.03)
    p.caja('tierra', (0, 0, .6), (2.4, .7, .03), color='#4a3628')
    for x in (-.8, 0., .8):
        p.mata((x, 0, .95), (.46, .36, .42), 110, .26, ('#2f7a4a', '#4f9a55', '#3a8a5a'), flor='#e8304f' if x else '#ffd34a', flores=12, semilla=int(x*10)+3)


def hidroavion(p):
    """Monoplano de flotadores de los años veinte, en lámina corrugada. Cuelga: el origen está en su centro."""
    c, d = '#c9ced1', '#9aa2a7'
    sec = [(3.6, .42, .5), (3.2, .52, .62), (1.2, .6, .74), (-1.4, .56, .7), (-4., .3, .42), (-5.6, .06, .3)]
    for (f0, w0, h0), (f1, w1, h1) in zip(sec, sec[1:]):
        q = lambda f, w, h: [(-w, f, -h), (w, f, -h), (w, f, h*.7), (w*.6, f, h), (-w*.6, f, h), (-w, f, h*.7)]
        malla(p, G_, q(f0, w0, h0)+q(f1, w1, h1), [(6+i, 6+(i+1) % 6, (i+1) % 6, i) for i in range(6)], color=c, suave=20)
    p.caja(G_, (0, 3.6, 0), (.8, .1, .95), color=d, bisel=.04)
    for i in range(20):
        f = 3.-.38*i
        k = 1 if f > -1.4 else max(.12, 1-(-1.4-f)/4.4)
        for s in S:
            p.caja(G_, (s*.585*k, f, .0), (.03, .05, 1.1*k), color=d, bisel=0, fino=True)
    for s in S:
        pts = [(s*x, f, z) for x, a, b, z, h in ((.3, 2.1, -.5, -.5, .2), (7.4, 1.7, .1, .05, .06)) for f, z in ((a, z), (a-.7, z+h), (b, z), (a-.9, z-h))]
        cs = [(j, (j+1) % 4, 4+(j+1) % 4, 4+j) for j in range(4)]+[(4, 5, 6, 7)]
        malla(p, G_, pts, [q[::-1] for q in cs] if s < 0 else cs, color=c)
        for i in range(16):
            x = .8+.42*i
            p.caja(G_, (s*x, .75+.0*i, -.3+.075*x), (.05, 2.1-.07*i, .02), color=d, bisel=0, ladeo=-s*4.3, fino=True)
        # Flotador con sus montantes.
        fl = [(3.9, .06, .02), (3., .26, .22), (1., .36, .3), (-1.2, .34, .26), (-3.4, .08, .06)]
        for (f0, w0, h0), (f1, w1, h1) in zip(fl, fl[1:]):
            q = lambda f, w, h: [(s*1.3-w, f, -1.9), (s*1.3, f, -1.9-h), (s*1.3+w, f, -1.9), (s*1.3+w*.8, f, -1.9+h), (s*1.3-w*.8, f, -1.9+h)]
            malla(p, G_, q(f0, w0, h0)+q(f1, w1, h1), [(5+i, 5+(i+1) % 5, (i+1) % 5, i) for i in range(5)], color=d, suave=25)
        for a, b in (((s*1.3, 2., -1.65), (s*.5, 1.8, -.6)), ((s*1.3, -.6, -1.65), (s*.5, -.4, -.6)), ((s*1.3, 2., -1.65), (s*.5, -.2, -.6))):
            p.tubo(G_, [a, b], .035, 6, color='#6d7478')
        malla(p, G_, [(s*x, f, .35) for x, f in ((.1, -4.5), (2., -4.9), (2., -5.6), (.1, -5.6))], [(0, 1, 2, 3), (3, 2, 1, 0)], color=c)
        for f in (.9, .1, -.7):
            p.caja(V_, (s*.6, f, .25), (.03, .5, .36), color='#ffffff', bisel=0)
        with en(p, s*.58, -2.3, -.1, giro=s*90):
            letras(p, 'A-20', 0, .02, 0, .42, '#22304f', .012)
    p.placa(G_, (-.03, -5.6, .3), [(0, 0), (0, 1.5), (.7, 1.45), (1.1, 0)], .06, giro=90, color='#ffd34a', bisel=.01)
    p.torno(G_, (0, 3.68, .05), [(.001, .34), (.12, .2), (.16, 0)], 12, cabeceo=-90, color='#8a5a3a')
    for s in S:
        p.placa(L_, (0, 3.8, .05), [(0, -.05), (s*.5, -.11), (s*1.35, -.04), (s*1.35, .05), (s*.5, .08), (0, .05)], .035, ladeo=24, color='#8a5a3a', bisel=.008)
    p.caja(V_, (0, 2., .92), (.9, .04, .34), color='#ffffff', cabeceo=-20, bisel=0)
    for x in S:
        for f in (2., -2.4):
            p.tubo(G_, [(x*.5, f, .6), (x*1.4, f, 7.)], .01, 4, color='#6d7478')


# ------------------------------------------------------------------ la plataforma y la torre
def tractor(p):
    """Tractor de equipaje con dos vagones cargados, en fila hacia -f."""
    p.caja(E_, (0, 0, .62), (1.3, 2.6, .5), color='#e6a82a', bisel=.06)
    p.caja(E_, (0, .85, .98), (1.2, .8, .34), color='#e6a82a', bisel=.06)
    p.caja(LO, (0, -.35, .98), (.9, .5, .16), color=NEGRO, bisel=.04)
    p.caja(LO, (0, -.62, 1.25), (.9, .14, .5), color=NEGRO, bisel=.04)
    p.tubo(L_, [(0, .42, 1.), (0, .2, 1.35)], .025, 6, color=NEGRO)
    p.tubo(L_, aro(.19, 12, .18, 1.38, 0.), .018, 5, color=NEGRO)
    for x in S:
        for f in (.85, -.85):
            p.torno(L_, (x*.62, f, .34), [(.001, -.12), (.28, -.12), (.34, -.06), (.34, .06), (.28, .12), (.001, .12)], 16, ladeo=90, color=NEGRO)
    p.caja(O_, (0, -1.1, 1.5), (.14, .14, .14), color='#ffb52e', bisel=0)
    az = Random('vagones')
    for f0 in (-3.3, -6.5):
        p.caja(G_, (0, f0, .5), (1.5, 2.7, .1), color='#8d959a')
        p.tubo(G_, [(0, f0+1.3, .5), (0, f0+2., .5)], .035, 6, color=NEGRO)
        for x in S:
            for f in S:
                p.torno(L_, (x*.6, f0+f*.9, .22), [(.001, -.08), (.22, -.08), (.22, .08), (.001, .08)], 12, ladeo=90, color=NEGRO)
                p.tubo(G_, [(x*.72, f0+f*1.3, .5), (x*.72, f0+f*1.3, 1.9)], .025, 5, color='#8d959a')
        p.caja(LO, (0, f0, 1.95), (1.6, 2.8, .06), color='#1f4f8f', bisel=.02)
        for i in range(14 if not p.sencilla else 4):
            k = az.choice(('#33507a', '#a8452f', '#c9a24a', '#2f6f62', '#3a3c42', '#8a4a6a', '#7bb0c8'))
            p.caja(LO, (-.42+.42*(i % 3), f0-1.+.5*((i//3) % 5), .72+.3*(i//9)), (.38, .46, .28), color=k, bisel=.04, giro=az.uniform(-8, 8))


def mastil(p):
    """Reflectores de plataforma a 20 metros."""
    p.torno(G_, (0, 0, 0), [(.5, 0), (.5, .1), (.28, .2), (.14, 20.)], 14, color='#a9b0b3')
    p.torno(G_, (0, 0, 19.6), [(.9, 0), (.95, .08), (.9, .16)], 18, color='#8d959a', tapas=False)
    for i in range(8):
        g = 2*pi*i/8
        with en(p, .95*sin(g), .95*cos(g), 19.7, giro=-360*i/8):
            p.caja(G_, (0, .1, 0), (.5, .2, .4), color=OSC, cabeceo=-38)
            p.caja(O_, (0, .2, -.07), (.42, .02, .32), color='#fff2d8', bisel=0, cabeceo=-38)


def farola(p):
    p.torno(G_, (0, 0, 0), [(.2, 0), (.2, .06), (.09, .14), (.06, 8.)], 10, color='#8d959a')
    for s in S:
        p.tubo(G_, [(0, 0, 7.7), (s*.5, 0, 8.3), (s*1.7, 0, 8.5)], .04, 6, color='#8d959a')
        p.caja(L_, (s*1.95, 0, 8.5), (.8, .26, .1), color='#8d959a', bisel=.03)
        p.caja(O_, (s*1.95, 0, 8.44), (.66, .18, .02), color='#ffe6b8', bisel=0)


def bandera(p):
    """Asta con la bandera de la ciudad, quieta en su pliegue."""
    p.torno(G_, (0, 0, 0), [(.3, 0), (.3, .2), (.08, .3), (.05, 11.)], 12, color='#dfe3e4')
    p.torno(G_, (0, 0, 11.), [(.001, -.02), (.1, .08), (.001, .2)], 10, color='#d6b25a')
    n = 4 if p.sencilla else 14
    for z0, z1, c in ((9.7, 10.8, '#f2c62e'), (8.6, 9.7, '#c8372f')):
        pts = [(.06+3.1*i/n, .26*sin(i*4.4/n)*(i/n), z-.16*(i/n)) for z in (z0, z1) for i in range(n+1)]
        malla(p, LO, pts, [q for i in range(n) for q in ((i, i+1, n+2+i, n+1+i), (n+1+i, n+2+i, i+1, i))], color=c, suave=60)


def bienvenida(p):
    """El saludo de la ciudad, en letras de dos metros sobre su base."""
    p.caja('concreto', (0, 0, .25), (17.4, 1.7, .5), color='#c4bfb4', bisel=.04)
    x = -7.5
    for c, k in zip('BACATÁ', ('#e8304f', '#ffb52e', '#1f8f8a', '#3f6ff0', '#f0447a', '#f07a2e')):
        letras(p, c, x, -.3, .5, 2.3 if c != 'Á' else 2.3, k, .6, lejos=True)
        x += 3.
    letras(p, 'BIENVENIDOS A', 0, .87, .14, .24, '#22304f', .02)


def torre(p):
    """Torre de control de 62 metros: fuste que se abre, anillos y la cabina de vidrio inclinado."""
    H = 50.
    lad = 12 if p.sencilla else 8
    for i in range(12 if not p.sencilla else 4):
        m = 12 if not p.sencilla else 4
        r = lambda t: 3.6-1.3*sin(min(1, t*1.25)*pi*.5)+2.1*max(0, t-.72)**1.4*4
        a, b = i/m, (i+1)/m
        ring = [[(r(t)*sin(2*pi*(j+.5)/lad), r(t)*cos(2*pi*(j+.5)/lad), H*t) for j in range(lad)] for t in (a, b)]
        malla(p, L_, ring[0]+ring[1], [(j, lad+j, lad+(j+1) % lad, (j+1) % lad) for j in range(lad)], color='#dcd8cf', suave=20)
        if not p.sencilla:
            for j in range(0, lad, 2):
                g = 2*pi*(j)/lad
                q = (r((a+b)/2)*cos(pi/lad)+.03)
                p.caja(V_, (q*sin(g), q*cos(g), H*(a+b)/2), (.7, .08, H/m*.62), color='#ffffff', giro=-360*j/lad, bisel=0)
    p.torno(L_, (0, 0, H), [(3.9, -.6), (5.9, .6), (5.9, 1.5), (5.2, 1.6)], 32, color='#dcd8cf')
    p.torno(G_, (0, 0, H+1.5), [(5.2, 0), (5.2, 2.6)], 32, color='#c9ced1', tapas=False)
    for i in range(24):
        g = 2*pi*i/24
        p.caja(V_, (5.24*sin(g), 5.24*cos(g), H+2.9), (.9, .05, 1.1), giro=-360*i/24, color='#ffffff', bisel=0, fino=True)
    p.torno(L_, (0, 0, H+4.1), [(5.2, 0), (6.5, .3), (6.5, .7), (4.4, .75)], 32, color='#e6e2d8')
    p.tubo(G_, aro(6.3, 32, 0, H+5.8), .04, 6, color='#8d959a')
    for i in range(32):
        g = 2*pi*i/32
        p.tubo(G_, [(6.3*sin(g), 6.3*cos(g), H+4.8), (6.3*sin(g), 6.3*cos(g), H+5.8)], .025, 4, color='#8d959a', fino=True)
    n = 12
    for i in range(n):
        g0, g1 = 2*pi*i/n, 2*pi*(i+1)/n
        q = lambda r_, g, z: (r_*sin(g), r_*cos(g), z)
        malla(p, V_, [q(4.3, g0, H+5.5), q(4.3, g1, H+5.5), q(5.3, g1, H+8.3), q(5.3, g0, H+8.3)], [(0, 3, 2, 1)], color='#ffffff')
        p.tubo(G_, [q(4.32, g0, H+4.8), q(5.33, g0, H+8.3)], .07, 6, color='#3c4045')
        malla(p, L_, [q(4.3, g0, H+4.8), q(4.3, g1, H+4.8), q(4.3, g1, H+5.5), q(4.3, g0, H+5.5)], [(0, 3, 2, 1)], color=BLANCO)
    p.torno(L_, (0, 0, H+8.3), [(5.7, 0), (5.9, .2), (5.7, .5), (2., 1.), (.001, 1.05)], 32, color=BLANCO)
    p.tubo(G_, [(0, 0, H+9.2), (0, 0, H+16.)], [.2, .06], 8, color=ROJO)
    for z in (11., 13.):
        p.tubo(G_, [(-.9, 0, H+z), (.9, 0, H+z)], .03, 5, color='#8d959a', fino=True)
    p.torno(L_, (2.2, 1., H+9.1), [(.2, 0), (.2, 1.1), (.9, 1.3), (.9, 1.9), (.001, 2.3)], 14, color=BLANCO)
    p.caja(O_, (0, 0, H+16.1), (.3, .3, .3), color='#ff4a3a', bisel=0)
    p.torno(O_, (0, 0, H+6.6), [(.001, -.1), (3.4, -.02), (3.4, .02), (.001, .1)], 20, color='#8fd0a8')
    p.caja(L_, (0, 0, 1.9), (15., 15., 3.8), color='#cfcabe', bisel=.06)
    for giro in (0, 90, 180, 270):
        with en(p, 0, 0, 0, giro=giro):
            for i in range(6):
                p.caja(V_, (-5.75+2.3*i, 7.52, 2.1), (1.7, .06, 1.5), color='#ffffff', bisel=0)
    p.caja(L_, (0, 0, 3.95), (15.6, 15.6, .3), color='#dcd8cf', bisel=.03)


PARTS = dict(avion=avion(), avion_abierto=avion(abierto=True), avion_vuelo=avion(tren=False), nombre_condor=nombre('CÓNDOR', condor), nombre_muisca=nombre('MUISCA', sol), nombre_paramo=nombre('PÁRAMO', frailejon), puente=puente, butaca=silla_avion,
             mostrador=mostrador, tablero=tablero, senal_salidas=senal('SALIDAS', 1), senal_llegadas=senal('LLEGADAS', -1), senal_puertas=senal('PUERTAS 1 A 19', 1), senal_registro=senal('REGISTRO', -1), senal_ciudad=senal('A LA CIUDAD', -1),
             columna_a=columna(10.), columna_b=columna(34.), cubierta=cubierta, fachada=fachada(False), fachada_p=fachada(True), ventanal=ventanal(False), ventanal_p=ventanal(True), sala=sala, muelle=muelle, pilar=pilar, escalera=escalera, silla=silla, filtro=filtro, fila=fila, maleta=maleta, carrito=carrito, banda=banda, cafe=cafe, tienda_a=tienda('ARTESANÍAS', '#8a2f2b', '#ffe08a', 'ruanas'), tienda_b=tienda('LIBROS Y MAPAS', '#1f5f5a', BLANCO, 'libros'), tienda_c=tienda('DULCES DE LA SABANA', '#c86a2a', BLANCO, 'dulces'),
             embarque=embarque, jardinera=jardinera, hidroavion=hidroavion, tractor=tractor, mastil=mastil, farola=farola, bandera=bandera, bienvenida=bienvenida, torre=torre, **{f'numero_{n}': numero(n) for n in range(1, 20)})
SIN_PISO = tuple(n for n in PARTS if n not in ('mostrador', 'columna_a', 'columna_b', 'pilar', 'silla', 'filtro', 'cafe', 'embarque', 'jardinera', 'banda', 'bienvenida', 'torre'))
LIMITES = {n: (26000, 4200) for n in PARTS} | dict(avion=(30000, 5200), avion_vuelo=(30000, 5200), avion_abierto=(46000, 7000), tablero=(60000, 4200), torre=(20000, 4200), bienvenida=(20000, 9000))
ALCANCE = {n: .5 for n in PARTS} | dict(avion=1.2, avion_abierto=1., avion_vuelo=1.2, torre=1.4, puente=.9, columna_a=1., columna_b=1., cubierta=1.6, sala=1.6, muelle=1.6, fachada=1.4, fachada_p=1.4, ventanal=1.4, ventanal_p=1.4, pilar=.8, hidroavion=.8, tablero=.6)
