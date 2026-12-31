"""Santuario del Carmen: gótico florentino a franjas, con torre de reloj, torrecillas, capillas curvas, crucero y cúpula.

El origen está en el centro del frente, a nivel del piso de la iglesia. `f` negativo va hacia el altar.
"""
from gotico import *
from albanil import lienzo, marco
from cantera import silleria
from sitio import T
import tallas

NAME, PREFIX, PITCH = 'carmen', 'car_', (30, 40)
PIEDRA, SOMBRA, VERDE, PLATA = '#ecd9b6', '#231d20', '#33503f', '#c3c8c0'
PISO = -4.6
# Ejes de los pilares, de los pies al crucero.
EJES = (-8.6, -15.6, -22.6, -29.6, -39.4)
MURO, NAVE_X, CRUCERO_X = 11.8, 5.5, 13.3


# ------------------------------------------------------------------ piezas que se repiten
def estribo(p, x0, x1, f0, f1, z1, izq=True, der=True, col=.14, semilla=0):
    """Contrafuerte a franjas con dado, columnas torcidas en las esquinas y arco de remate."""
    pl = ([(x0, f0)] if izq else [])+[(x0, f1), (x1, f1)]+([(x1, f0)] if der else [])
    zc = z1-1.25
    for i, (a, b) in enumerate(lados(pl)):
        with cara(p, a, b) as L:
            zocalo(p, L, PISO, semilla=semilla+i)
            franjas(p, 0, L, 1.55, z1, 0, (), semilla+i)
            if L > .6:
                arquillos(p, L, zc, 1.25, L)
    dado(p, pl)
    for x in (x0+col*1.2, x1-col*1.2):
        torcida(p, x, f1+col*.75, 1.62, col, zc+.2-1.62, cap=.42)
    if not p.sencilla:
        for ok, x in ((izq, x0-col*.6), (der, x1+col*.6)):
            if ok and f1-f0 > .7:
                torcida(p, x, f1-col*1.6, 1.62, col*.9, zc+.2-1.62, cap=.4)


def pinaculo(p):
    """Templete de cuatro columnas torcidas con su aguja. Se para sobre el contrafuerte."""
    box(p, K, 0, 0, .08, 1.26, 1.26, .16, CAL, .02)
    for i in range(4):
        with en(p, giro=90*i):
            hiladas(p, -.53, .53, [(.16, 1.3, CAL, 9)], .53, junta=0)
            if not p.sencilla:
                p.placa(E_, (0, .53, 0), [(-.24, 1.08), (-.24, .62), (0, .36), (.24, .62), (.24, 1.08)], .05, bisel=.01, color=ROJO)
                p.placa(L_, (0, .575, 0), [(-.13, .98), (-.15, .7), (0, .52), (.15, .7), (.13, .98)], .03, bisel=0, color=ORO)
                for s in S:
                    box(p, K, s*.42, .55, .73, .05, .04, .9, '#fdf6e6', 0)
    corrida(p, [(-.53, .53), (.53, .53), (.53, -.53), (-.53, -.53)], [(-.05, 1.26), (.05, 1.26), (.12, 1.36), (.12, 1.44), (-.1, 1.5)], CAL, K, cerrada=True)
    box(p, K, 0, 0, 1.44, 1., 1., .1, CAL, 0)
    for s in S:
        for t in S:
            torcida(p, s*.36, t*.36, 1.49, .075, 1.42, cap=.2, vuelta=.7)
    for i in range(4):
        with en(p, giro=90*i):
            w = Vano(0, 2.86, .56, .02, .6)
            z = 2.86
            hiladas(p, -.5, .5, [(z, z+.42, CAL, 9), (z+.42, z+.8, CAL, 9)], .47, [w], lambda v: (-.5+max(0, v-z-.36)*.9, .5-max(0, v-z-.36)*.9), junta=0)
            if not p.sencilla:
                arquivolta(p, w, [(0, -.12), (0, .03), (.05, .03), (.05, -.12)], CAL, f=.47, n=5)
                for s in S:
                    rayo(p, (s*.58, .5, z+.3), (0, .5, z+.86), .045)
                floron(p, 0, .5, z+.84, .3)
    sweep(p, [[(a*x, a*y, v) for x, y in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for a, v in ((.44, 3.36), (.4, 3.5), (.05, 5.05))], CAL, (), K)
    if not p.sencilla:
        for s in S:
            for t in S:
                for i in range(3):
                    k = .37-.1*i
                    gancho(p, s*k, t*k, 3.72+.42*i, (s*.7, .3), .5)
    floron(p, 0, 0, 4.98, .62)


def rejilla(p, x, z, w, h, f=.12):
    """Ventana de sótano con barrotes en el pie de piedra."""
    box(p, L_, x, f+.004, z+h/2, w, .01, h, SOMBRA, 0)
    marco(p, x, z, w, h, False, '#a5a196', K, f, .1, .05)
    if not p.sencilla:
        cajitas(p, I, [(x-w/2+w*(i+.5)/5, f+.03, z+h/2, .025, .025, h) for i in range(5)]+[(x, f+.03, z+h*t, w, .03, .03) for t in (.3, .7)], '#4a4a45')


# ------------------------------------------------------------------ portadas
SANTOS = {
    0: ([(-.42, .66, '#8a4a34', '#d9c08c', dict(velo=False)), (.44, .64, '#4a5f8c', '#e6d3a4', dict(velo=False)), (0, .9, '#f3ead6', '#6b4630')], ('#8f9a62', '#6f7f4c')),
    1: ([(0, .92, '#6e4a30', '#d9c9a4', dict(velo=False))], ('#8c9a6a', '#5f7450')),
    -1: ([(0, .92, '#efe3cb', '#6e4a30')], ('#a08a5a', '#7a6a42')),
}


def portada(p, x, f, k, tema):
    """Puerta con dintel tallado, tímpano pintado, arco apuntado, gablete con estrella y agujas a los lados."""
    with en(p, x, f, 0, escala=k):
        puerta, tim = Vano(0, 0, 2.7, 4.25, None), Vano(0, 5.05, 2.75, .02, .42)
        fino = not p.sencilla
        # Jambas en tres resaltos con mosaico y columnilla.
        for s in S:
            box(p, K, s*1.52, -.42, 2.52, .34, 1.5, 5.06, PIEDRA, 0)
            box(p, K, s*1.86, .06, 2.52, .38, .46, 5.06, PIEDRA, .02)
            box(p, K, s*2.2, .02, 2.52, .34, .3, 5.06, CAL, .02)
            box(p, K, s*1.85, .1, .22, .52, .56, .44, '#b9b3a4', .02)
            torcida(p, s*1.5, .3, .44, .085, 4.1, cap=.36, vuelta=.8)
            if fino:
                with en(p, s*1.86, .29, 0, ladeo=-90):
                    cenefa(p, 4.3, -.09, .18)
            # Aguja del costado.
            box(p, K, s*2.3, .16, 6.1, .3, .3, 2.2, PIEDRA, .02)
            box(p, K, s*2.3, .16, 7.22, .42, .42, .1, CAL, .015)
            if fino:
                for i in range(4):
                    with en(p, s*2.3, .16, 7.26, giro=90*i):
                        p.placa(K, (0, .14, 0), [(-.19, 0), (.19, 0), (0, .4)], .05, bisel=0, color=CAL)
            sweep(p, [[(s*2.3+a*q, .16+a*w, v) for q, w in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for a, v in ((.13, 7.27), (.015, 8.5))], CAL, (), K)
            floron(p, s*2.3, .16, 8.44, .36)
        box(p, K, 0, -.42, 4.62, 3.4, 1.5, .8, PIEDRA, 0)
        # Dintel: figuritas entre arcos y dos cintas de mosaico.
        box(p, K, 0, .1, 4.66, 4.7, .5, .74, PIEDRA, .02)
        if fino:
            with en(p, -2.05, .36, 4.42):
                arquillos(p, 4.1, 0, .44, .29, sale=.05, c='#f3e6c8')
            with en(p, -2.3, .36, 4.88):
                cenefa(p, 4.6, 0, .13)
        corrida(p, [(-2.36, -.1), (-2.36, .36), (2.36, .36), (2.36, -.1)], [(-.02, 5.), (.05, 5.), (.14, 5.08), (.14, 5.15), (-.02, 5.17)], CAL, K)
        # Tímpano.
        fresco_figuras(p, tim, .02, *SANTOS[tema][:1], suelo=SANTOS[tema][1])
        arquivolta(p, tim, [(0, 0), (0, .16), (.05, .2), (.1, .16), (.1, 0)], ORO, L_, 0, 12, False)
        arquivolta(p, tim, [(.1, -.02), (.1, .22), (.2, .3), (.3, .26), (.34, .32), (.46, .34), (.5, .24), (.5, -.02)], PIEDRA, K, 0, 14, False)
        if fino:
            for j, (u, v) in enumerate(tim.borde(.4, 11, False)):
                p.torno(L_, (u, .32, v), [(.045, 0), (.03, .04), (.001, .05)], 6, cabeceo=90, color=ORO if j % 2 else CAL)
        # Gablete.
        hueco = Vano(0, 5.05, 3.5, .02, .42)
        gablete(p, 0, 5.12, 4.6, 5.6, -.06, .22, hueco, PIEDRA, 6, 1.)
        aro(p, 0, 8.0, .52, [(-.03, .1), (-.03, .24), (.06, .28), (.12, .2), (.12, .1)], CAL, f=0, n=20)
        p.torno(L_, (0, .15, 8.), [(.52, 0), (.52, .02)], 20, cabeceo=90, color='#e6cf9a')
        estrella(p, 0, 8., .4, .17)
        if fino:
            for u, v, r in ((0, 9.05, .17), (-.62, 7.35, .15), (.62, 7.35, .15)):
                p.placa(L_, (u, .16, v), [(-r, -r*.8), (r, -r*.8), (0, r)], .05, bisel=.01, color=AZUL)
                p.placa(L_, (u, .2, v), [(-r*.45, -r*.5), (r*.45, -r*.5), (0, r*.45)], .03, bisel=0, color=ORO)


def hoja_verde(p):
    """Hoja de la puerta, de lámina verde con herrajes plateados. Bisagra en x = 0, cierra hacia +x."""
    w, h = 1.33, 4.2
    box(p, 'esmalte', w/2, 0, h/2, w, .09, h, VERDE, .01)
    if p.sencilla:
        return
    for s in S:
        d = s*.05
        for u, v, a, b in ((w/2, h*.76, w*.42, h*.34), (w/2, h*.3, w*.42, h*.38)):
            for t in S:
                box(p, 'esmalte', u+t*a/2, d, v, .045, .03, b, PLATA, .006)
                box(p, 'esmalte', u, d, v+t*b/2, a, .03, .045, PLATA, .006)
        for x in (.12, w-.12):
            for i in range(11):
                z = .3+(h-.6)*i/10
                p.placa('esmalte', (x, d-.012, z), [(0, -.12), (.045, 0), (0, .12), (-.045, 0)], .024, bisel=0, color=PLATA)
                if i % 2:
                    p.placa('esmalte', (x, d-.01, z), [(-.09, 0), (0, .035), (.09, 0), (0, -.035)], .02, bisel=0, color=PLATA)


# ------------------------------------------------------------------ frente
RC, ZR = (6.0, -.62, 1.5), 16.4
torreta = lambda s: sorted(((s*RC[0]+RC[2]*cos(a), RC[1]+RC[2]*sin(a)) for a in (pi/8+pi/4*i for i in range(4))), key=lambda q: q[0])


def frente(p):
    fino = not p.sencilla
    # Paño del medio con la puerta y el rosetón.
    puerta, ojo = Vano(0, 0, 4.2, 5.1, .4), Ojo(0, 13.55, 1.62)
    with cara(p, (-3.3, 0), (3.3, 0)) as L:
        d, o = Vano(3.3, 0, 4.2, 5.1, .4), Ojo(3.3, 13.55, 1.62)
        zocalo(p, L, PISO, vanos=[Vano(3.3, -.05, 4.2, 6, None)])
        franjas(p, 0, L, .32, ZR, 0, [d, o])
    portada(p, 0, 0, 1., 0)
    aro(p, 0, 13.55, 1.62, [(-.02, -.36), (-.02, .06), (.44, .06), (.44, -.02)], n=36, tonos=(ROJO, '#f0dfb8'))
    aro(p, 0, 13.55, 1.62, [(-.12, -.36), (-.12, .1), (.02, .14), (.02, -.02)], CAL, n=36)
    aro(p, 0, 13.55, 2.04, [(0, -.02), (0, .12), (.1, .12), (.14, -.02)], CAL, n=36)
    if fino:
        for i in range(12):
            a = pi*i/6
            p.torno(L_, (1.84*cos(a), .06, 13.55+1.84*sin(a)), [(.11, 0), (.07, .04), (.001, .05)], 6, cabeceo=90, color=ORO)
    roseton(p, 0, 13.55, 1.52, 0)
    # Pilastras con ángel y torrecillas de escalera.
    for s in S:
        a, b = sorted((s*3.3, s*4.62))
        estribo(p, a, b, -.6, .5, ZR, semilla=3+s)
        x = (a+b)/2
        p.torno(K, (x, .56, 7.2), [(.02, 0), (.12, .16), (.08, .3), (.22, .62), (.3, .8), (.3, .92)], 12, color=CAL)
        torcida(p, x, .58, 5.3, .09, 1.96, cap=.3, vuelta=.7)
        p.torno(K, (x, .56, 4.8), [(.02, 0), (.1, .14), (.2, .4), (.2, .5)], 10, color=CAL)
        tallas.angel(p, x, .62, 8.12, s, 1.4, '#e4d3ac')
        gablete(p, x, 10.5, 1.0, 1.25, .42, .5, None, CAL, 3, .55)
        for t in S:
            box(p, K, x+t*.4, .66, 10.3, .12, .5, .5, CAL, .01)
        # Remate con mosaico bajo la cornisa.
        box(p, K, x, .56, 14.9, 1.5, .3, .18, CAL, .02)
        if fino:
            for t in S:
                p.placa(L_, (x+t*.3, .5, 15.35), [(-.2, -.2), (.2, -.2), (.2, .2), (-.2, .2)], .07, bisel=.01, color=ROJO)
                p.placa(L_, (x+t*.3, .56, 15.35), [(0, -.17), (.17, 0), (0, .17), (-.17, 0)], .03, bisel=0, color=ORO)
        q = torreta(s)
        q = [(q[0][0], -1.)]+q+[(q[-1][0], -1.)]
        for i, (u, v) in enumerate(lados(q)):
            alto = [[4.2, 9.6], [6.6, 11.8], [4.6, 13.2]][i-1] if 0 < i < 4 else []
            with cara(p, u, v) as L:
                w = [Vano(L/2, z, .2, 1.05, .8) for z in alto]
                zocalo(p, L, PISO, semilla=i)
                franjas(p, 0, L, 1.55, ZR, 0, w, i+7)
                for h in w:
                    lleno(p, h, -.2, SOMBRA)
                    arquivolta(p, h, [(0, -.22), (0, .05), (.09, .07), (.13, .02), (.13, -.02)], CAL, n=4)
                    if fino:
                        box(p, K, L/2, .05, h.z-.05, .46, .14, .1, CAL, .01)
        dado(p, q)
        torcida(p, s*7.62, -.24, 1.62, .15, ZR-1.62, cap=.45)
    planta = [(-7.62, -.5)]+torreta(-1)+[(-4.62, .5), (-3.3, .5), (-3.3, 0), (3.3, 0), (3.3, .5), (4.62, .5)]+torreta(1)+[(7.62, -.5)]
    entablamento(p, planta, ZR, 1.7, .36)
    # Corona de hojas sobre las torrecillas.
    if fino:
        for s in S:
            for a, b in lados(torreta(s)):
                with cara(p, a, b, ZR+1.7) as L:
                    for i in range(3):
                        gancho(p, L*(i+.5)/3, .2, 0, (0, 1), 1.7)
    box(p, K, 0, -4.2, ZR+1.55, 14.6, 7.6, .2, '#8d877b', 0)

    # Frentes de las naves laterales, con el faldón que baja hacia afuera.
    f, za, zb = -.4, 14.3, 12.0
    for s in S:
        a, b = sorted((s*7.4, s*11.9))
        L = b-a
        linea = lambda v: L*(za-v)/(za-zb)
        filo = (lambda v: (0, min(L, max(0, linea(v))))) if s > 0 else (lambda v: (L-min(L, max(0, linea(v))), L))
        x = s*9.62
        with cara(p, (a, f), (b, f)):
            franjas(p, 0, L, .32, za, 0, [Vano(x-a, 0, 3.0, 3.7, .42)], 11+s, filo)
            zocalo(p, L, PISO, vanos=[Vano(x-a, -.05, 3.0, 6, None)])
        portada(p, x, f, .72, s)
        g = atan2(za-zb, L)
        with en(p, a, f, za if s > 0 else zb, ladeo=degrees(g)*s):
            l = L/cos(g)
            fondo(p, l, .75)
            arquillos(p, l, 0, .72, .58)
            cenefa(p, l, .78, .15, .1)
            if fino:
                n = round(l/.26)
                cajitas(p, K, [(l*(j+.5)/n, .17, 1.05, .12, .17, .17) for j in range(n)], CAL)
            corrida(p, [(0, 0), (l, 0)], [(-.03, .7), (.12, .7), (.12, .77), (.09, .93), (.1, 1.13), (.3, 1.15), (.4, 1.27), (.4, 1.36), (-.3, 1.4)], CAL, K)
            corrida(p, [(0, 0), (l, 0)], [(-.03, 1.36), (.43, 1.36), (.43, 1.41), (-.3, 1.46)], MUSGO, K)
            parapeto(p, l, 1.42, 1.15, -.06)
        # Contrafuerte de la esquina.
        a, b = sorted((s*11.8, s*13.5))
        estribo(p, a, b, -1.9, .3, 12.3, semilla=20+s, col=.16)
        for q, w in (((a, .3), (b, .3)), ((b, .3), (b, -1.9)) if s > 0 else ((a, -1.9), (a, .3))):
            with cara(p, q, w) as L:
                x = L/2
                if fino:
                    for i in range(4):
                        t = pi/2*i+pi/4
                        p.torno(E_, (x+.2*cos(t), .07, .92+.2*sin(t)), [(.19, 0), (.19, .02)], 12, cabeceo=90, color=ROSA)
                    aro(p, x, .92, .16, [(0, .06), (0, .13), (.05, .13), (.05, .06)], CAL, n=12)
        entablamento(p, [(a, -1.9), (a, .3), (b, .3), (b, -1.9)], 12.3, 1.5, .4)
        box(p, K, (a+b)/2, -.8, 13.75, 1.7, 2.2, .1, CAL, 0)
        with cara(p, (b, -1.9), (a, -1.9)) as L:
            zocalo(p, L, PISO, f=0)
            franjas(p, 0, L, .32, 13.8, 0)
    # Techo de las naves laterales, detrás de la baranda.
    for s in S:
        p.malla(T, [(s*5.4, -.6, 15.2), (s*11.9, -.6, 13.3), (s*11.9, -1.7, 13.3), (s*5.4, -1.7, 15.2)], [(0, 1, 2, 3)], color='#ffe2bd')
        hacia(p, s*8, -1, 99)


# ------------------------------------------------------------------ torre
def triple(p):
    """Tres ventanas ojivales entre columnas torcidas, con sus cuatro ruedas, dentro de un marco claro."""
    w = [Vano(x, 19.5, .92, 2.7, .62) for x in (-1.12, 0, 1.12)]
    ojos = [Ojo(x, 23.95, .34) for x in (-1.62, -.56, .56, 1.62)]
    hiladas(p, -2.05, 2.05, [(19.5, 24.5, '#f0ddb0', 9)], 3.72, w+ojos, junta=0)
    hiladas(p, -2.75, 2.75, [(18.0+.5*i, 18.5+.5*i, CAL, 1.) for i in range(15)], 3.9, [Vano(0, 19.5, 4.1, 5., None)])
    box(p, L_, 0, 3.0, 22, 6.0, .02, 6.4, SOMBRA, 0)
    marco(p, 0, 19.5, 4.1, 5., False, CAL, K, 3.9, .12, .06, .2)
    if p.sencilla:
        return
    for h in w:
        arquivolta(p, h, [(0, -.3), (0, .06), (.05, .06), (.07, 0)], ORO, K, 3.72, 7, False)
    for o in ojos:
        aro(p, o.x, o.z, o.r, [(0, -.3), (0, .06), (.06, .06), (.08, 0)], ORO, f=3.72, n=14)
        for i in range(4):
            a = pi/2*i
            box(p, K, o.x+.27*cos(a), 3.68, o.z+.27*sin(a), .14, .08, .14, CAL, 0, ladeo=45)
    for x in (-1.62, -.56, .56, 1.62):
        torcida(p, x, 3.74, 19.5, .09, 2.86, cap=.32, vuelta=.7)


def campanario(p):
    """Gran arco con dos lancetas y su rueda."""
    arco = Vano(0, 26.35, 4.5, 4.15, .16)
    franjas(p, -2.75, 2.75, 26.35, 31.3, 3.9, [arco], 4)
    franjas(p, -3.9, 3.9, 31.3, 34.8, 3.9, [arco], 5, fina=0)
    dovelas(p, arco, [(-.02, -.66), (-.02, .06), (.34, .06), (.34, -.02)], (CAL, CAL), f=3.9, jamba=True)
    capa = Vano(0, 30.4, 4.5, .1, .16)
    arquivolta(p, capa, [(.34, -.02), (.34, .42), (.42, .5), (.6, .52), (.72, .4), (.8, .4), (.8, -.02)], CAL, K, 3.9, 14)
    if not p.sencilla:
        b = capa.borde(.53, 13)
        for u, v in b[1:-1]:
            p.torno(L_, (u, 4.4, v), [(.1, 0), (.06, .05), (.001, .06)], 6, cabeceo=90, color=ORO)
    f = 3.3
    lan = [Vano(x, 26.35, 1.42, 3.3, .55) for x in (-.88, .88)]
    ojo = Ojo(0, 31.75, .78)
    franjas(p, -2.3, 2.3, 26.35, 33.3, f, lan+[ojo], 6, lambda v: (-max(.02, arco.medio(v)), max(.02, arco.medio(v))), 0)
    box(p, L_, 0, 2.6, 29.7, 5.2, .02, 7.4, SOMBRA, 0)
    if p.sencilla:
        return
    dovelas(p, Vano(0, 29.6, 3.5, .1, .3), [(.0, -.1), (0, .1), (.14, .1), (.14, -.02)], (ORO, ORO), f=f)
    for h in lan:
        arquivolta(p, h, [(0, -.36), (0, .1), (.09, .12), (.16, .08), (.16, -.02)], '#f0ddb0', K, f, 8, False)
        arquivolta(p, h, [(.16, -.02), (.16, .06), (.2, .06), (.2, -.02)], ORO, L_, f, 8, False)
    aro(p, 0, 31.75, .78, [(-.03, -.36), (-.03, .1), (.12, .14), (.2, .06), (.2, -.02)], '#f0ddb0', f=f, n=22)
    for i in range(4):
        a = pi/2*i+pi/4
        p.placa(K, (.52*cos(a), f-.12, 31.75+.52*sin(a)), [(-.05*sin(a)-.3*cos(a), .05*cos(a)-.3*sin(a)), (-.13*sin(a), .13*cos(a)), (.26*cos(a), .26*sin(a)), (.13*sin(a), -.13*cos(a)), (.05*sin(a)-.3*cos(a), -.05*cos(a)-.3*sin(a))], .12, bisel=0, color='#f0ddb0')
    for x in (-1.62, 0, 1.62):
        torcida(p, x, f+.06, 26.4, .1, 3.45, cap=.36, vuelta=.75)
    box(p, K, 0, f-.1, 26.42, 4.4, .7, .14, CAL, .02)


def torre(p):
    fino = not p.sencilla
    for i in range(4):
        with en(p, 0, -4.0, 0, giro=90*i):
            triple(p)
            campanario(p)
            with en(p, -2.75, 3.9, 25.5):
                cenefa(p, 5.5, .12, .5, .08)
            corrida(p, [(-2.75, 3.9), (2.75, 3.9)], [(-.02, 25.42), (.14, 25.42), (.2, 25.5), (.1, 25.6), (-.02, 25.6)], CAL, K)
            corrida(p, [(-2.75, 3.9), (2.75, 3.9)], [(-.02, 26.1), (.12, 26.1), (.28, 26.24), (.28, 26.34), (-.02, 26.4)], CAL, K)
            # Pilastra de cada esquina: pedestal claro, franjas y tres columnas torcidas.
            q = [(2.7, 3.9), (2.7, 4.08), (4.08, 4.08), (4.08, 2.7), (3.9, 2.7)]
            for a, b in lados(q):
                with cara(p, a, b) as L:
                    hiladas(p, 0, L, [(18.0+.57*j, 18.57+.57*j, CAL, 1.) for j in range(4)], .08, semilla=i)
                    franjas(p, 0, L, 20.28, 30.3, 0, (), i, fina=0)
                    if L > .6:
                        arquillos(p, L, 29.2, 1.1, L)
            corrida(p, q, [(-.02, 20.2), (.16, 20.2), (.16, 20.3), (.05, 20.42), (-.02, 20.42)], CAL, K)
            for x, f in ((2.84, 4.16), (3.98, 4.16), (4.16, 3.98), (4.16, 2.84)):
                if fino or x > 3:
                    torcida(p, x, f, 20.42, .13, 9.1, cap=.42)
            entablamento(p, q, 30.0, 1.3, .3, arcos=False)
            # Balcón redondo de la esquina.
            with en(p, 3.62, 3.62, 0):
                p.torno(K, (0, 0, 32.7), [(.05, 0), (.2, .1), (.3, .4), (.62, .72), (1.02, .98), (1.12, 1.1), (1.12, 1.25), (.9, 1.25)], 20, color=CAL)
                p.torno(K, (0, 0, 33.95), [(.98, 0), (.98, .74), (1.12, .8), (1.12, .94), (.9, .94), (.9, 0)], 20, color=CAL if p.sencilla else '#d9caa8', tapas=False)
                if fino:
                    for j in range(14):
                        a = 2*pi*j/14
                        with en(p, 1.0*sin(a), 1.0*cos(a), 34.34, giro=degrees(a)):
                            aro(p, 0, 0, .15, [(0, -.03), (0, .04), (.05, .04), (.05, -.03)], CAL, n=8)
                    for j in range(10):
                        a = 2*pi*j/10
                        hoja(p, .5*cos(a), .5*sin(a), 32.95, (cos(a), sin(a)), .3, .85, .55, CAL, K, False)
                torcida(p, .0, .0, 30.9, .16, 1.95, cap=.4)
    corrida(p, [(-3.9, -.1), (3.9, -.1), (3.9, -7.9), (-3.9, -7.9)], [(-.05, 34.6), (.1, 34.6), (.24, 34.8), (.24, 34.92), (-.4, 35.)], CAL, K, cerrada=True)
    box(p, K, 0, -4.0, 34.9, 7.8, 7.8, .14, MUSGO, 0)
    # Octágono de los relojes.
    A = 3.2
    R = A/cos(pi/8)
    oct_ = [(R*sin(pi/8+pi/4*i-pi/4), R*cos(pi/8+pi/4*i-pi/4)) for i in range(9)]
    with en(p, 0, -4.0, 0):
        for i, (a, b) in enumerate(lados(oct_)):
            with cara(p, a, b) as L:
                franjas(p, 0, L, 34.9, 39.6, 0, (), i, fina=0)
                torcida(p, 0, .06, 35.0, .14, 4.5, cap=.42)
                if i % 2 == 0:
                    x, z = L/2, 37.25
                    p.torno(L_, (x, 0, z), [(.98, 0), (.98, .1)], 28, cabeceo=90, color='#f7f1e2')
                    aro(p, x, z, .98, [(-.04, 0), (-.04, .16), (.1, .2), (.16, .1), (.16, 0)], CAL, n=28)
                    for h in range(12):
                        g = pi*h/6
                        box(p, I, x+.8*sin(g), .11, z+.8*cos(g), .05, .02, .17 if h % 3 == 0 else .1, '#2b2624', 0, ladeo=degrees(g))
                    for g, l, e in ((305, .5, .07), (60, .72, .05)):
                        t = g*pi/180
                        box(p, I, x+l*.42*sin(t), .125, z+l*.42*cos(t), e, .02, l, '#2b2624', 0, ladeo=g)
                    arquivolta(p, Vano(x, 35.4, 2.2, 2.3, .05), [(0, -.02), (0, .24), (.08, .3), (.2, .26), (.2, -.02)], CAL, K, n=9)
                else:
                    arquillos(p, L, 38.5, .8, .55)
        entablamento(p, oct_[:8], 39.3, 1.4, .42, cerrada=True, arcos=False)
        if fino:
            for i in range(0, 8, 2):
                a, b = oct_[i], oct_[i+1]
                with cara(p, a, b) as L:
                    gablete(p, L/2, 40.55, 2.1, 1.0, -.1, .35, None, CAL, 2, .5)
        # Aguja: costillas claras con hojas y paños rojos.
        z0, z1, r0, r1 = 40.6, 48.9, 3.05, .42
        P = lambda i, t, d=0.: ((r0+(r1-r0)*t+d)*sin(pi/8+pi/4*i), (r0+(r1-r0)*t+d)*cos(pi/8+pi/4*i), z0+(z1-z0)*t)
        pts = [P(i, t, -.06) for i in range(8) for t in (0, 1)]
        p.malla(E_, pts, [(2*i, 2*((i+1) % 8), 2*((i+1) % 8)+1, 2*i+1) for i in range(8)], color=CAL, suave=10)
        for q in p.partes[-1][0].polygons:
            c = p.marco.inverted() @ q.center
            if (p.marco.to_3x3().inverted() @ q.normal).to_2d().dot(c.to_2d()) < 0:
                q.flip()
        for i in range(8):
            rayo(p, P(i, 0, .02), P(i, 1, .02), .13)
            # Paño rojo hundido entre dos costillas.
            a, b, c = P(i, .03), P(i+1, .03), P(i, .8)
            d = P(i+1, .8)
            m = lambda u, v, t: tuple(x+(y-x)*t for x, y in zip(u, v))
            pts = [m(a, b, .26), m(a, b, .74), m(c, d, .5)]
            n = ((a[0]+b[0])/2, (a[1]+b[1])/2)
            l = hypot(*n)
            pts = [(x+n[0]/l*.05, y+n[1]/l*.05, z) for x, y, z in pts]
            p.malla(E_, pts, [(0, 1, 2)], color='#a5413a')
            hacia(p, n[0]*9, n[1]*9, 44)
            if fino:
                for j in range(6):
                    u = P(i, .06+.145*j, .12)
                    with en(p, 0, 0, 0, giro=0):
                        s = (sin(pi/8+pi/4*i), cos(pi/8+pi/4*i))
                        k = 1.5-.12*j
                        p.tubo(K, [u, (u[0]+s[0]*.16*k, u[1]+s[1]*.16*k, u[2]+.04), (u[0]+s[0]*.24*k, u[1]+s[1]*.24*k, u[2]+.16*k), (u[0]+s[0]*.14*k, u[1]+s[1]*.14*k, u[2]+.22*k)], [.07*k, .08*k, .12*k, .04], 5, color=CAL)
        for i in range(4):
            with en(p, giro=90*i):
                gablete(p, 0, 46.2, .7, .95, .72, .4, None, CAL, 2, .35)
                p.torno(L_, (0, 1.1, 46.45), [(.17, 0), (.17, .04)], 10, cabeceo=90, color=SOMBRA)
        p.torno(K, (0, 0, 48.8), [(.55, 0), (.6, .12), (.42, .24), (.36, .5), (.52, .7), (.5, .86), (.2, 1.0), (.12, 1.3), (.2, 1.42), (.08, 1.55)], 12, color=MUSGO)
        for u, v in (((0, 0, 50.2), (0, 0, 52.0)), ((-.55, 0, 51.35), (.55, 0, 51.35))):
            p.tubo(I, [u, v], .075, 6, color='#57524a')
        if fino:
            for q in ((0, 0, 52.05), (-.6, 0, 51.35), (.6, 0, 51.35)):
                p.torno(I, (q[0], q[1], q[2]-.1), [(.02, 0), (.13, .1), (.02, .2)], 8, color='#57524a')


# ------------------------------------------------------------------ costados
def costado(p):
    """Tramo de siete metros: capilla de tres caras con su vidriera, media pilastra a cada lado, cornisa y baranda. Mira a +x."""
    fino = not p.sencilla
    with cara(p, (MURO, 3.5), (MURO, -3.5)) as L:
        # La capilla sale hasta el borde del andén.
        q = [(.75, -.1), (1.6, 1.68), (5.4, 1.68), (6.25, -.1)]
        z1, w = 9.2, Vano(1.9, 2.7, 1.15, 4.1, .6)
        franjas(p, 0, .8, 9.2, 12.1, 0, (), 1)
        franjas(p, .8, 6.2, 9.9, 12.1, 0, (), 1)
        franjas(p, 6.2, L, 9.2, 12.1, 0, (), 2)
        # Paño corto que cierra entre la capilla y la pilastra.
        for a, i in ((.5, 1), (6.1, 2)):
            franjas(p, a, a+.4, .32, 9.2, 0, (), i, fina=0)
            with en(p, a, 0, 0):
                zocalo(p, .4, PISO)
        for i, (a, b) in enumerate(lados(q)):
            with cara(p, a, b) as l:
                zocalo(p, l, PISO, semilla=i)
                franjas(p, 0, l, .32, z1, 0, [w] if i == 1 else (), i)
                if i == 1:
                    vitral(p, w, -.14)
                    arquivolta(p, w, [(0, -.32), (0, .06), (.1, .1), (.2, .1), (.28, .03), (.28, -.02)], CAL, K, 0, 9)
                    box(p, K, l/2, .06, w.z-.07, 1.75, .3, .14, CAL, .02)
                    rejilla(p, l/2, -.75, .8, .85)
        entablamento(p, q, z1, 1.15, .32, arcos=False)
        p.malla('lamina', [(q[0][0], 0, 11.0), (q[1][0], 1.9, 10.3), (q[2][0], 1.9, 10.3), (q[3][0], 0, 11.0)], [(0, 1, 2, 3)], color='#9a8f84')
        hacia(p, 3.5, 3, 99)
        # Medias pilastras.
        for x0, x1, i in ((0, .6, 0), (L-.6, L, 1)):
            pl = [(x0, .9), (x1, .9), (x1, 0)] if not i else [(x0, 0), (x0, .9), (x1, .9)]
            for a, b in lados(pl):
                with cara(p, a, b) as l:
                    zocalo(p, l, PISO)
                    franjas(p, 0, l, .32, 12.1, 0, (), i+4)
            torcida(p, x1-.14 if not i else x0+.14, 1.0, 1.62, .14, 10.2, cap=.42)
        corrida(p, [(0, .9), (.6, .9), (.6, 0)], [(-.02, 1.4), (.14, 1.44), (.14, 1.55), (-.02, 1.62)], CAL, K)
        corrida(p, [(L-.6, 0), (L-.6, .9), (L, .9)], [(-.02, 1.4), (.14, 1.44), (.14, 1.55), (-.02, 1.62)], CAL, K)
        entablamento(p, [(0, .9), (.6, .9), (.6, 0), (L-.6, 0), (L-.6, .9), (L, .9)], 12.1, 1.4, .36)
        with en(p, .6, 0, 13.45):
            parapeto(p, L-1.2, 0, 1.15, .05)
        for x in (.3, L-.3):
            box(p, K, x, .35, 13.5, .6, 1.5, .12, CAL, 0)
    # Techo de la nave lateral.
    p.malla('lamina', [(NAVE_X-.1, 3.5, 13.9), (MURO, 3.5, 13.35), (MURO, -3.5, 13.35), (NAVE_X-.1, -3.5, 13.9)], [(0, 1, 2, 3)], color='#9a8f84')
    hacia(p, 8, 0, 99)


F0, F1, CRUZ = -29.0, -40.0, -34.5


def brazo(p):
    """Crucero por fuera, mirando a +x: frontón, ojo de buey, dos lancetas y pilastras con columnas torcidas."""
    fino = not p.sencilla
    X = CRUCERO_X
    with cara(p, (X, F0), (X, F1)) as L:
        ojo, lan = Ojo(L/2, 11.5, 1.35), [Vano(L/2+s*1.75, 2.6, 1.1, 5.0, .6) for s in S]
        cima, base = 17.2, 14.6
        filo = lambda v: (1.5+max(0, (v-base)/(cima-base))*(L/2-1.5), L-1.5-max(0, (v-base)/(cima-base))*(L/2-1.5))
        franjas(p, 1.5, L-1.5, .32, cima, 0, [ojo]+lan, 3, filo)
        zocalo(p, L, PISO)
        for w in lan:
            vitral(p, w, -.14)
            arquivolta(p, w, [(0, -.32), (0, .06), (.1, .1), (.2, .1), (.28, .03), (.28, -.02)], CAL, K, 0, 9)
            box(p, K, w.x, .06, w.z-.07, 1.7, .3, .14, CAL, .02)
            rejilla(p, w.x, -.9, .9, .9)
        dado(p, [(1.5, 0), (L-1.5, 0)])
        aro(p, ojo.x, ojo.z, ojo.r, [(-.02, -.36), (-.02, .06), (.4, .06), (.4, -.02)], n=32, tonos=(ROJO, '#f0dfb8'))
        aro(p, ojo.x, ojo.z, ojo.r, [(-.1, -.36), (-.1, .1), (.02, .14), (.02, -.02)], CAL, n=32)
        aro(p, ojo.x, ojo.z, ojo.r+.38, [(0, -.02), (0, .12), (.1, .12), (.14, -.02)], CAL, n=32)
        with en(p, ojo.x, 0, 0):
            roseton(p, 0, ojo.z, ojo.r-.1, 0, .14)
        for a, b in ((0, 1.5), (L-1.5, L)):
            estribo(p, a, b, -.2, .4, 15.0, semilla=int(a))
        g = atan2(cima-base, L/2-1.5)
        l = (L/2-1.5)/cos(g)
        for s in S:
            x, z = (1.5, base) if s < 0 else (L/2, cima)
            with en(p, x, 0, z, ladeo=degrees(g)*s):
                fondo(p, l, .75)
                arquillos(p, l, 0, .72, .58)
                cenefa(p, l, .78, .15, .1)
                corrida(p, [(0, 0), (l, 0)], [(-.03, .7), (.12, .7), (.12, .77), (.09, .93), (.1, 1.13), (.3, 1.15), (.4, 1.27), (.4, 1.36), (-.3, 1.4)], CAL, K)
                corrida(p, [(0, 0), (l, 0)], [(-.03, 1.36), (.43, 1.36), (.43, 1.41), (-.3, 1.46)], MUSGO, K)
        floron(p, L/2, .1, cima+1.7, 1.1)
        for a, b in ((0, 1.5), (L-1.5, L)):
            entablamento(p, [(a, -.2), (a, .4), (b, .4), (b, -.2)], 15.0, 1.5, .36)
            box(p, K, (a+b)/2, -.3, 16.45, 1.5, 1.4, .12, CAL, 0)
        p.malla(E_, [(1.4, -.05, 16.2), (L-1.4, -.05, 16.2), (L/2, -.05, 18.6)], [(0, 1, 2)], color=CAL)
        hacia(p, L/2, 9, 17)
    # Costados del brazo: el bajo que dobla hacia el andén y el alto por encima de las naves.
    for a, b, n in (((NAVE_X, F0), (X, F0), 0), ((X, F1), (NAVE_X, F1), 1)):
        with cara(p, a, b) as L:
            u = (L-(X-MURO)-.1, L) if not n else (0, X-MURO+.1)
            franjas(p, *u, .32, 13.2, 0, (), n)
            zocalo(p, L, PISO, f=.02)
            franjas(p, 0, L, 13.2, 15.0, 0, (), n+2, fina=0)
            entablamento(p, [(0, 0), (L, 0)], 15.0, 1.5, .36)
            with en(p, 0, 0, 16.45):
                parapeto(p, L-(1.4 if not n else 0), 0, 1.15, -.1) if not n else None
            if n:
                with en(p, 1.4, 0, 16.45):
                    parapeto(p, L-1.4, 0, 1.15, -.1)
    # Cubierta a dos aguas.
    c = (F0+F1)/2
    for s in S:
        p.malla(T, [(4.8, c+s*5.4, 16.3), (X-.1, c+s*5.4, 16.3), (X-.1, c, 18.9), (4.8, c, 18.9)], [(0, 1, 2, 3)], color='#ffe2bd')
        hacia(p, 9, c+s*30, 60)


def alta(p):
    """Muros altos de la nave con sus ojos de buey, cornisa y tejado."""
    z0, z1 = 13.2, 16.9
    for giro in (0, 180):
        with en(p, 0, 0 if not giro else F0, 0, giro=giro):
            # Visto desde la derecha: x corre de los pies al crucero.
            a, b = ((NAVE_X, -1.0), (NAVE_X, F0+.1)) if not giro else ((NAVE_X, -.1), (NAVE_X, F0+1.0))
            with cara(p, a, b) as L:
                ejes = [(-1.0-(e+3.5)) if not giro else ((e+3.5)-F0-.1) for e in EJES[:4]]
                ojos = [Ojo(x, 14.75, .82) for x in ejes]
                franjas(p, 0, L, z0, z1, 0, ojos, 1, fina=0)
                for o in ojos:
                    aro(p, o.x, o.z, o.r, [(-.02, -.3), (-.02, .06), (.26, .06), (.26, -.02)], n=20, tonos=(ROJO, '#f0dfb8'))
                    roseton(p, o.x, o.z, o.r, 0, .24, 6)
                entablamento(p, [(0, 0), (L, 0)], z1, 1.3, .34)
        s = 1 if not giro else -1
        # El tejado se recorta contra el tambor: por dentro no se asoma bajo la linterna.
        W, sube = NAVE_X+.3, lambda x: 20.6-2.5*abs(x)/(NAVE_X+.3)
        p.malla(T, [(s*x, f, sube(x)) for x, f in ((W, -7.6), (W, CRUZ), (4.68, CRUZ), (4.68, CRUZ+1.94), (1.94, CRUZ+4.68), (0, CRUZ+4.68), (0, -7.6))], [tuple(range(7))], color='#ffe2bd')
        hacia(p, s*40, -18, 60)
    p.moldura(T, (0, (-7.6+CRUZ+4.7)/2, 20.6), [(-.16, 0), (-.1, .1), (0, .14), (.1, .1), (.16, 0)], -7.6-CRUZ-4.7, giro=90, color='#eccaa2', cerrar=False)


def cupula(p):
    """Tambor de ocho lados sobre el crucero, con ventanas de arco a franjas, techo rojo de costillas claras y linterna."""
    fino = not p.sencilla
    A, Z0, Z1 = 4.75, 17.0, 23.6
    R = A/cos(pi/8)
    oct_ = [(R*sin(pi/8+pi/4*i-pi/4), R*cos(pi/8+pi/4*i-pi/4)) for i in range(9)]
    for i, (a, b) in enumerate(lados(oct_)):
        with cara(p, a, b) as L:
            w = Vano(L/2, 19.4, 1.9, 1.7, .2)
            franjas(p, 0, L, Z0, Z1, 0, [w], i, fina=0)
            dovelas(p, w, [(0, -.3), (0, .07), (.8, .07), (.8, -.02)], (ROJO, CAL), .34)
            arquivolta(p, w, [(-.04, -.3), (-.04, .12), (.06, .14), (.06, 0)], CAL, K, 0, 9)
            vitral(p, w, -.13)
            box(p, K, L/2, -.2, 20.6, .12, .16, 2.6, CAL, 0)
            box(p, K, L/2, .05, 19.33, 2.3, .3, .14, CAL, 0)
            torcida(p, 0, .08, 17.4, .14, 6.1, cap=.42)
    entablamento(p, oct_[:8], Z1, 1.3, .42, cerrada=True)
    r0, r1, z0, z1 = 5.0, 1.15, 24.85, 28.7
    P = lambda i, t, d=0.: ((r0+(r1-r0)*t+d)*sin(pi/8+pi/4*i), (r0+(r1-r0)*t+d)*cos(pi/8+pi/4*i), z0+(z1-z0)*t)
    for i in range(8):
        a, b, c, d = P(i, 0), P(i+1, 0), P(i+1, 1), P(i, 1)
        n = ((a[0]+b[0])/2, (a[1]+b[1])/2)
        p.malla(E_, [a, b, c, d], [(0, 1, 2, 3)], color=CAL)
        hacia(p, n[0]*20, n[1]*20, 60)
        m = lambda u, v, t: tuple(x+(y-x)*t for x, y in zip(u, v))
        l = hypot(*n)
        q = [m(m(a, b, u), m(d, c, u), t) for u, t in ((.12, .05), (.88, .05), (.84, .9), (.16, .9))]
        p.malla(E_, [(x+n[0]/l*.05, y+n[1]/l*.05, z+.05) for x, y, z in q], [(0, 1, 2, 3)], color='#a5413a')
        hacia(p, n[0]*20, n[1]*20, 60)
        rayo(p, P(i, 0, .04), P(i, 1, .04), .12)
    # Linterna.
    p.torno(K, (0, 0, 28.6), [(1.35, 0), (1.35, .2), (1.15, .3), (1.15, .62), (1.3, .7), (1.3, .8), (.4, .82)], 16, color=CAL)
    p.torno(L_, (0, 0, 29.4), [(.55, 0), (.55, 2.4)], 8, color=SOMBRA)
    for i in range(8):
        a = pi/8+pi/4*i
        torcida(p, .98*sin(a), .98*cos(a), 29.42, .085, 1.75, cap=.24, vuelta=.7)
        with en(p, giro=45*i):
            w = Vano(0, 31.0, .56, .12, .5)
            hiladas(p, -.42, .42, [(31.0, 31.9, CAL, 9)], .94, [w], junta=0)
            if fino:
                gablete(p, 0, 31.6, .8, .75, .72, .28, None, CAL, 0, .3)
    p.torno(K, (0, 0, 31.85), [(1.02, 0), (1.2, .1), (1.2, .2), (.95, .26)], 8, giro=22.5, color=CAL)
    p.torno(E_, (0, 0, 32.1), [(.92, 0), (.1, 2.7)], 8, giro=22.5, color='#a5413a')
    for i in range(8):
        a = pi/8+pi/4*i
        rayo(p, (.94*sin(a), .94*cos(a), 32.1), (.1*sin(a), .1*cos(a), 34.8), .06)
    p.torno(K, (0, 0, 34.7), [(.16, 0), (.24, .12), (.1, .24), (.08, .5), (.2, .62), (.06, .76)], 10, color=CAL)
    for u, v in (((0, 0, 35.4), (0, 0, 36.7)), ((-.4, 0, 36.2), (.4, 0, 36.2))):
        p.tubo(I, [u, v], .055, 6, color='#57524a')


def abside(p):
    """Presbiterio y ábside por fuera, con las dos sacristías bajas."""
    C, R, n = -45.6, 5.75, 5
    pol = [(R*cos(pi*i/n), C-R*sin(pi*i/n)) for i in range(n+1)]
    pol = [(NAVE_X+.25, F1)]+pol+[(-NAVE_X-.25, F1)]
    for i, (a, b) in enumerate(lados(pol)):
        with cara(p, a, b) as L:
            w = [Vano(L/2, 5.4, 1.1, 6.0, .6)] if 0 < i < 6 and i != 3 else []
            franjas(p, 0, L, 9.2, 15.0, 0, w, i, fina=0)
            franjas(p, 0, L, .32, 9.2, 0, w, i, fina=0)
            zocalo(p, L, PISO, f=.02)
            for h in w:
                vitral(p, h, -.14)
                arquivolta(p, h, [(0, -.3), (0, .06), (.1, .1), (.24, .1), (.28, -.02)], CAL, K, 0, 9)
            if i:
                torcida(p, 0, .08, 1.6, .13, 13.4, cap=.42)
    entablamento(p, pol, 15.0, 1.5, .36)
    cima = (0, C, 19.2)
    for i, (a, b) in enumerate(lados(pol[1:-1])):
        k = 1.05
        q = [(a[0]*k, C+(a[1]-C)*k, 16.45), (b[0]*k, C+(b[1]-C)*k, 16.45), cima]
        p.malla(T, q, [(0, 1, 2)], color='#ffe2bd')
        hacia(p, (a[0]+b[0])*20, C+(a[1]+b[1]-2*C)*20, 60)
        rayo(p, q[0], cima, .1)
    for s in S:
        # Muro del crucero por encima de la sacristía.
        with cara(p, *(((MURO+.1, F1), (NAVE_X, F1)) if s > 0 else ((-NAVE_X, F1), (-MURO-.1, F1)))) as L:
            franjas(p, 0, L, 9.2, 13.2, 0, (), 5)
        p.malla(T, [(s*6.1, F1+.5, 16.45), (s*6.1, C, 16.45), (0, C, 19.2), (0, F1+.5, 19.2)], [(0, 1, 2, 3)], color='#ffe2bd')
        hacia(p, s*40, C, 60)
        # Sacristía.
        q = [(MURO, F1+.1), (MURO, -44.6), (10.2, -46.4), (NAVE_X, -46.4)] if s > 0 else [(-NAVE_X, -46.4), (-10.2, -46.4), (-MURO, -44.6), (-MURO, F1+.1)]
        for i, (a, b) in enumerate(lados(q)):
            with cara(p, a, b) as L:
                w = [Vano(L/2, 3.2, 1.1, 2.4, .6)] if L > 2.6 else []
                franjas(p, 0, L, .32, 9.2, 0, w, i)
                zocalo(p, L, PISO)
                for h in w:
                    vitral(p, h, -.14)
                    arquivolta(p, h, [(0, -.3), (0, .06), (.1, .1), (.24, .1), (.28, -.02)], CAL, K, 0, 9)
                with en(p, 0, 0, 10.3):
                    parapeto(p, L, 0, 1.1, -.05)
        entablamento(p, q, 9.2, 1.15, .34, arcos=True)
        p.malla('lamina', [(s*5.5, F1, 10.4), (s*11.9, F1, 10.2), (s*11.9, -44.6, 10.2), (s*10.2, -46.4, 10.2), (s*5.5, -46.4, 10.4)], [(0, 1, 2, 3, 4)], color='#9a8f84')
        hacia(p, s*8, -43, 99)


# ------------------------------------------------------------------ gradas
def gradas(p):
    """Balcón frente a la puerta mayor, con su baranda de flores de lis, la puerta de la cripta y los muros que bajan con los escalones."""
    fino = not p.sencilla
    c = '#eae3cf'
    a, f0, f1 = 4.4, 2.1, 6.2
    planta = [(-a, f0-.3), (-a, f1), (a, f1), (a, f0-.3)]
    for i, (u, v) in enumerate(lados(planta)):
        with cara(p, u, v) as L:
            w = [Vano(L/2, -3.2, 2.3, 2.75, None)] if i == 1 else []
            hiladas(p, 0, L, [(PISO+.42*j, PISO+.42*(j+1), c, .95) for j in range(11)], 0, w, m=K, semilla=i, junta=.012)
            if fino:
                hiladas(p, 0, L, [(PISO, 0, '#b3aa95', 60)], -.05, w, m=K, junta=0)
            if i == 1:
                for x in (.35, L/2-1.62, L/2+1.62, L-.35):
                    box(p, K, x, .03, -1.9, .62, .2, 3.9, c, .02)
                for s in S:
                    with en(p, L/2+s*1.13, -.12, -3.2, giro=0 if s < 0 else 180, escala=.66):
                        hoja_verde(p)
                box(p, K, L/2, -.2, -.32, 2.4, .5, .26, c, .01)
    corrida(p, planta, [(-.05, -.18), (.1, -.18), (.2, -.08), (.2, 0), (-.05, .02)], c, K)
    for u, v, e in (((-a+.1, f1-.1), (a-.1, f1-.1), 0), ((a-.1, f1-.1), (a-.1, f0+.3), 0), ((-a+.1, f0+.3), (-a+.1, f1-.1), 0)):
        with cara(p, u, v) as L:
            parapeto(p, L, 0, 1.08, 0, c, True, .92)
    for x in (-a+.1, -1.62, 1.62, a-.1):
        box(p, K, x, f1-.1, .6, .5, .5, 1.2, c, .02)
        box(p, K, x, f1-.1, 1.24, .62, .62, .1, c, .02)
        sweep(p, [[(x+k*q, f1-.1+k*w, z) for q, w in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for k, z in ((.27, 1.29), (.05, 1.44))], c, (), K)
    for s in S:
        box(p, K, s*(a-.1), f0+.2, .6, .46, .46, 1.2, c, .02)
        box(p, K, s*(a-.1), f0+.2, 1.24, .58, .58, .1, c, .02)
        # Muro de la punta: acompaña los escalones hasta hundirse en la loma.
        x0, x1 = sorted((s*13.3, s*13.62))
        linea = [(-.4, .62), (2.2, .62), (9.6, .62-7.4*.4853)]
        for (fa, za), (fb, zb) in lados(linea):
            sweep(p, [[(x, f, z) for x, z in ((x0, PISO), (x1, PISO), (x1, zt), (x0, zt))] for f, zt in ((fa, za), (fb, zb))], c, (), K)
            sweep(p, [[(x, f, z) for x, z in ((x0-.06, zt-.01), (x1+.06, zt-.01), (x1+.06, zt+.1), (x0-.06, zt+.1))] for f, zt in ((fa, za), (fb, zb))], '#d8cfb8', (), K)


def pedestal(p):
    """Remate del muro de las gradas."""
    c = '#eae3cf'
    box(p, K, 0, 0, .1, .66, .66, 1.9, c, .02)
    box(p, K, 0, 0, 1.1, .8, .8, .12, c, .02)
    sweep(p, [[(k*q, k*w, z) for q, w in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for k, z in ((.33, 1.16), (.06, 1.36))], c, (), K)
    if not p.sencilla:
        for i in range(4):
            with en(p, giro=90*i):
                marco(p, 0, .25, .3, .55, False, '#f3edda', K, .33, .05, .03)


from carmen_nave import INTERIOR

PARTS = dict(frente=frente, torre=torre, pinaculo=pinaculo, costado=costado, brazo=brazo, alta=alta, cupula=cupula, abside=abside, gradas=gradas, pedestal=pedestal, puerta=hoja_verde, **INTERIOR)
SIN_PISO = tuple(PARTS)
# Triángulos que caben de cerca y de lejos.
LIMITES = dict(frente=(120000, 13000), torre=(120000, 10000), brazo=(30000, 4200), alta=(24000, 4800), cupula=(36000, 4800), abside=(46000, 5600), costado=(13000, 1600), nave=(18000, 2400), capilla=(9000, 1700), cruce=(76000, 18000), presbiterio=(32000, 6000), mayor=(46000, 5000), entrada=(13000, 2200), coro=(16000, 2800), altar_a=(14000, 1800), altar_b=(14000, 1800), gradas=(10000, 1300), pilar_c=(8000, 1600))
ALCANCE = {}
PESO = 40_000_000
