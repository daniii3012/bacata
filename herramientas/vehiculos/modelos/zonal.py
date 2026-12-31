"""Bus zonal azul: el urbano de barrio, de caja brasileña sobre chasis de camión mediano.

La rueda va debajo del conductor, la primera puerta justo detrás de ella y la segunda casi en la cola; el panorámico de una sola pieza se acuesta y da la vuelta a las esquinas.
Medidas: 8,90 m de largo, 2,36 de ancho, 3,02 de alto; 4,60 entre ejes; llanta 235/75 R17.5.
Uso: blender -b --factory-startup -P herramientas/vehiculos/modelos/zonal.py -- <salida.bmv> [--borrador]
"""
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from coche import BORRADOR, Piel, clamp, contorno_2d, desgaste, labio, letrero_cuadricula, mezcla, paso, pestana
from colectivo import Colectivo, filas_caja, silla, tablero, timon
from piel import marco
from rines import rueda
from taller_blender import CAUCHO, LED, MATE, METAL, PINTURA, PLASTICO, PROPIA, VIDRIO, caja_bisel, offset_poligono, panel_2d_sobre_guia, perfil_cinta, torno, tubo

L, W, H, EJES, R, R_ARCO, PISO = 8.90, 1.18, 3.02, (1.34, 5.94), 0.400, 0.490, 0.88
AMARILLO, NEGRO, BARRA = '#e2a81f', '#101113', '#dcab22'


def techo(z):
    return H - 0.135 * clamp((2.10 - z) / 1.2) ** 2 - 0.055 * clamp((z - 7.5) / 1.2) ** 2


FICHA = {
    'techo': techo,
    'planta': [(0.0, 0.0), (0.30, 0.012), (0.58, 0.050), (0.80, 0.122), (0.935, 0.232), (0.990, 0.385)],
    'cola': [(0.985, 0.200), (0.90, 0.075), (0.60, 0.018), (0.0, 0.0)],
    'zs': [0.62, 0.86, 1.10, 1.34, 1.58, 1.86, 2.40, 3.10, 3.80, 4.50, 5.10, 5.45, 5.70, 5.94, 6.18, 6.45, 7.00, 7.60, 8.20],
    'alturas': [
        (0.300, 1.125, 0.115, 8.840, 0.94), (0.345, 1.172, 0.040, 8.925, 1.0), (0.520, 1.180, 0.000, 8.950, 1.0), (0.712, 1.180, 0.004, 8.945, 1.0), (0.742, 1.180, 0.030, 8.900, 1.0),
        (0.930, 1.180, 0.046, 8.900, 1.0), (1.120, 1.180, 0.080, 8.896, 1.0), (1.300, 1.178, 0.132, 8.890, 1.0), (1.520, 1.174, 0.212, 8.876, 1.0), (1.880, 1.162, 0.345, 8.850, 1.0),
        (2.240, 1.143, 0.482, 8.815, 1.0), (2.530, 1.116, 0.598, 8.765, 0.98), (2.690, 1.074, 0.680, 8.710, 0.96), (2.805, 0.990, 0.790, 8.640, 0.92), (2.888, 0.850, 0.940, 8.520, 0.88)],
}
A_VENTANA = [(2.030 + 1.030 * k, 2.985 + 1.030 * k) for k in range(6)]
Y0, Y1 = 1.500, 2.470
PUERTAS = ((2.050, 2.965), (7.200, 8.115))


def rect(a, b, c, d, r=0.03, segs=5):
    return contorno_2d([(a, c, r), (b, c, r), (b, d, r), (a, d, r)], segs)


def construir():
    lata = desgaste(EJES, L, W, [], sol=0.5)
    c = Colectivo(Piel(filas_caja(FICHA), lambda i, j: 0.50 if i in (3, 4) and (j < 6 or j > 24) else 0.0, None, nivel=2, relieve=labio(EJES, R, R_ARCO, sale=0.018, techo=1.00, piso=0.34)),
                  EJES, R, R_ARCO, lata, L, W, H)
    cara, lado, cola, encima = c.frente, c.lado, c.atras, c.encima

    # La franja amarilla corre por los costados y la cola; la cara va toda azul.
    c.faja(1.010, 1.095, AMARILLO, lambda p, n: p[2] > 0.74)

    farola = contorno_2d([(0.560, 0.792, 0.030), (0.90, 0.772, 0.16), (1.092, 0.800, 0.060), (1.100, 0.945, 0.060), (0.96, 0.975, 0.10), (0.600, 0.892, 0.050)], 6)
    parrilla = contorno_2d([(-0.470, 1.095, 0.026), (0.470, 1.095, 0.026), (0.545, 1.232, 0.026), (-0.545, 1.232, 0.026)], 5)
    ranuras = [contorno_2d([(0.090, y, 0.008), (0.50, y + 0.006, 0.2), (a, y + 0.030, 0.008), (a + 0.014, y + 0.060, 0.008), (0.50, y + 0.036, 0.2), (0.090, y + 0.030, 0.008)], 4) for y, a in ((1.018, 0.700), (0.952, 0.610))]
    boca = contorno_2d([(-0.560, 0.392, 0.040), (0.560, 0.392, 0.040), (0.735, 0.600, 0.040), (0.35, 0.576, 0.3), (-0.35, 0.576, 0.3), (-0.735, 0.600, 0.040)], 6)
    explora = contorno_2d([(0.800 + math.cos(a / 20 * math.tau) * 0.062, 0.520 + math.sin(a / 20 * math.tau) * 0.062, 0.0) for a in range(20)], 1)
    v_parab = contorno_2d([(-1.030, 1.352, 0.100), (-0.55, 1.318, 0.5), (0.55, 1.318, 0.5), (1.030, 1.352, 0.100), (0.985, 2.600, 0.130), (0.52, 2.672, 0.5), (-0.52, 2.672, 0.5), (-0.985, 2.600, 0.130)], 7)
    v_luneta = rect(-0.800, 0.800, 1.560, 2.420, 0.100, 6)
    stop = rect(0.905, 1.050, 0.800, 1.300, 0.050)
    piloto = contorno_2d([(0.985, 1.250, 0.060), (1.905, 1.452, 0.050), (1.905, Y1, 0.060), (1.300, Y1, 0.12), (1.030, 1.860, 0.20)], 7)
    respiro = rect(8.215, 8.560, Y0, Y1, 0.060)
    ventanas = [rect(a, b, Y0, Y1, 0.062) for a, b in A_VENTANA]
    puertas = [rect(a, b, 0.352, 2.500, 0.050) for a, b in PUERTAS]

    c.paso_de_rueda(0.36)
    b = {k: c.hueco(carta, q) for k, carta, q in (('farola', cara, farola), ('parrilla', cara, parrilla), ('r0', cara, ranuras[0]), ('r1', cara, ranuras[1]), ('boca', cara, boca), ('explora', cara, explora),
                                                  ('parab', cara, v_parab), ('luneta', cola, v_luneta), ('stop', cola, stop), ('piloto', lado, piloto), ('respiro', lado, respiro))}
    bv = [None if k in (0, 5) else c.hueco(lado, q) for k, q in enumerate(ventanas)]
    c.partir()
    bp = [c.piel.recortar(lado, q) for q in puertas]
    for k in (0, 5):
        bv[k] = c.izq.recortar(lado, ventanas[k])
    c.cerrar_piel()

    # Vidrios: el panorámico lleva una banda ahumada arriba, donde va el tablero de la ruta.
    def color_parab(x, y, z, nx, ny, nz):
        k = paso(2.30, 2.52, y)
        return (mezcla(0.07, 0.030, k), mezcla(0.10, 0.045, k), mezcla(0.11, 0.055, k))

    c.poner_vidrio(cara, v_parab, b['parab'], False, color_parab, 0.036, hundir=0.008)
    aro(c, cara, v_parab, 0.060)
    c.poner_vidrio(cola, v_luneta, b['luneta'], False, cinta=0.036, hundir=0.010)
    aro(c, cola, v_luneta, 0.048)
    c.ventana(piloto, b['piloto'])
    c.tira(lado, [(1.345, 1.345), (1.345, 1.90), (1.345, Y1 - 0.014)], 0.030, 0.0020, 0.014, PLASTICO, '#17181a', hundir=0.003)
    c.tira(lado, [(1.350, 1.940), (1.62, 1.940), (1.892, 1.940)], 0.022, 0.0020, 0.012, METAL, '#8d9295', hundir=0.005)
    c.ventana(respiro, b['respiro'])
    for k in range(1, 5):
        c.ventana(ventanas[k], bv[k], 2.080)
    with c.mano(False):
        for k in (0, 5):
            c.ventana(ventanas[k], bv[k], 2.080)

    # Cara: tres faros en una almendra, parrilla negra de barrotes, ranuras a los lados y la boca de abajo.
    c.farola(farola, b['farola'], [(0.672, 0.838, 0.044, 0.034, 'alta'), (0.808, 0.850, 0.062, 0.046, 'baja'), (0.962, 0.876, 0.056, 0.036, 'dir')], hondo=0.030, fondo='#2f5f9c')
    c.rejilla(parrilla, b['parrilla'], (1.118, 1.209), [mezcla(-0.470, 0.470, i / 26) for i in range(27)], 0.050, alto_lama=0.012, empaque=True, hundir=0.010, color='#17181a')
    for k in range(2):
        c.rejilla(ranuras[k], b[f'r{k}'], (), (), 0.040, espejo=True, empaque=False)
    c.rejilla(boca, b['boca'], (0.424, 0.456, 0.488, 0.520, 0.552), [mezcla(-0.42, 0.42, i / 4) for i in range(5)], 0.060, alto_lama=0.013, empaque=True, hundir=0.012, color='#1c1d20')
    c.rejilla(explora, b['explora'], (), (), 0.045, espejo=True, empaque=True)
    c.exploradora(0.800, 0.520, 0.048, hundir=0.018)
    c.tapa(cara, contorno_2d([(-0.700, 0.905, 0.040), (0.0, 0.862, 0.6), (0.700, 0.905, 0.040), (0.930, 1.285, 0.050), (0.50, 1.262, 0.4), (-0.50, 1.262, 0.4), (-0.930, 1.285, 0.050)], 6))
    for x in (0.26, 0.60):
        c.cocuyo(*cara.punto(x, 2.782))
    c.cocuyo(*cola.punto(0.62, 2.700), color='#c4160f', fin=4)
    for x0, x1, y1 in ((-0.62, 0.10, 1.470), (0.22, 0.92, 1.500)):
        c.plumilla(cara, x0, x1, 1.352, y1)

    # Costados: canal del techo, tapas de servicio, juntas de lámina, rejilla del motor, cocuyos y orejas.
    c.tira(lado, [(1.10, 2.560), (4.60, 2.565), (8.42, 2.555)], 0.026, 0.014, 0.006, PROPIA, lata, tramo=0.12)
    for a, z in ((3.10, 3.92), (4.06, 4.88)):
        c.tapa(lado, rect(a, z, 0.420, 0.930, 0.030), espejo=True)
        for q in (a + 0.10, z - 0.10):
            p, n = lado.punto(q, 0.880)
            caja_bisel(c.sobre, (p[0] + 0.003, p[1], p[2]), (0.010, 0.030, 0.056), (0, 0, 0), 0.004, 2, METAL, '#8e9295', espejo=True)
    for z in (3.020, 5.075, 7.125):
        c.junta(lado, [(z, 0.94), (z, 1.20), (z, 1.455)], ancho=0.0032, canto=0.0022)
    for a, z in ((1.96, 5.36), (6.52, 8.60)):
        with c.mano(False):
            c.bocel(lado, [(a, 0.372), ((a + z) / 2, 0.372), (z, 0.372)], 0.040, 0.008)
    with c.mano(True):
        c.bocel(lado, [(3.05, 0.372), (4.2, 0.372), (5.36, 0.372)], 0.040, 0.008)
        c.bocel(lado, [(6.52, 0.372), (6.8, 0.372), (7.12, 0.372)], 0.040, 0.008)
    with c.mano(False):  # toma de aire del calentador, solo del lado del conductor
        for y in [1.150 + 0.030 * i for i in range(5)]:
            c.tira(lado, [(1.560, y), (1.68, y), (1.800, y)], 0.014, 0.0012, 0.004, MATE, '#0b0c0d', tramo=0.06)
    for z in (0.800, 3.52, 4.98, 7.050):
        c.cocuyo(*lado.punto(z, 0.955 if z > 2 else 0.900), tam=(0.070, 0.026, 0.022))
    orejas(c)

    # Espalda: columna de luces redondas, tapa grande, bómper de lámina y escalerilla de luces altas.
    c.stop(stop, b['stop'], [(0.803, 0.925, 'reversa'), (0.929, 1.050, 'dir'), (1.054, 1.175, 'freno'), (1.179, 1.297, 'freno')])
    c.tapa(cola, rect(-0.780, 0.780, 0.960, 1.450, 0.045))
    for k in range(6):
        c.tira(cola, [(-0.430, 1.130 + k * 0.026), (0.0, 1.130 + k * 0.026), (0.430, 1.130 + k * 0.026)], 0.013, 0.0014, 0.004, MATE, '#0b0c0d', espejo=False)
    for x in (0.700,):
        p, n = cola.punto(x, 1.200)
        caja_bisel(c.sobre, (p[0], p[1], p[2] + 0.004), (0.026, 0.095, 0.014), (0, 0, 0), 0.005, 2, METAL, '#8e9295', espejo=True)
    c.tira(cola, [(-0.90, 0.540), (0.0, 0.540), (0.90, 0.540)], 0.062, 0.010, 0.006, CAUCHO, '#15161a', espejo=False)
    for x in (0.80,):
        p, n = cola.punto(x, 0.430)
        caja_bisel(c.adorno, (p[0], p[1], p[2] + 0.004), (0.130, 0.040, 0.012), (0, -0.10, 0), 0.004, 2, 4, '#9c140e', espejo=True)
    c.tercer_stop(2.520, 0.44)

    # Techo: dos claraboyas, el ventilador y la antena.
    for z in (3.10, 6.30):
        y = encima.punto(0.0, z)[0][1]
        caja_bisel(c.opaca, (0.0, y + 0.020, z), (0.72, 0.070, 0.72), (0, 0, 0), 0.026, 3, PROPIA, lata)
        caja_bisel(c.opaca, (0.0, y + 0.062, z), (0.60, 0.042, 0.60), (0, 0, 0), 0.020, 3, PLASTICO, '#c4c8ca')
    y = encima.punto(0.0, 4.70)[0][1]
    torno(c.opaca, [(0.17, -0.02), (0.17, 0.035), (0.21, 0.040), (0.21, 0.075), (0.12, 0.110), (0.001, 0.115)], (0.0, y, 4.70), eje='y', lados=24, fin=PLASTICO, color='#d3d6d7', tapas=False)
    c.antena(0.66, 1.62, 0.44, 0.30)

    c.bajos(0.36, W, escape=-0.62)
    c.placa(0.610, que='placa', sale=0.018)
    c.placa(0.845, True, que='placa', sale=0.004)

    letreros(c, cara, lado, cola)
    vestir_puertas(c, puertas, bp)
    interior(c)
    c.exportar('zonal', rueda(R, 0.235, 0.224, 'lamina', color='#2b5fa3', borrador=BORRADOR))


def aro(c, carta, contorno, ancho):
    """Orla negra impresa por dentro del vidrio."""
    panel_2d_sobre_guia(c.opaca, carta.punto, contorno, huecos=[offset_poligono(contorno, ancho)], paso_uv=0.07, fin=PINTURA, color='#0a0b0d', espejo=False, hem_inset=0.0, hem_rad=0.0, flange_hondo=0.0, offset_n=-0.0125, volver_borde=False)


def orejas(c):
    """Espejos de brazo que cuelgan por delante del poste, con su parche amarillo para que los vean venir."""
    y, z = 2.420, 1.060
    p, _ = c.lado.punto(z, y)
    x = p[0] + 0.170
    tubo(c.sobre, [(p[0] - 0.03, y + 0.03, z), (p[0] + 0.06, y + 0.085, z - 0.10), (x - 0.03, y + 0.075, z - 0.30), (x, y - 0.01, z - 0.40), (x, y - 0.14, z - 0.41)], [0.026, 0.026, 0.024, 0.021, 0.018], lados=12, fin=PLASTICO, color=NEGRO, espejo=True)
    for h, alto, tono in ((0.300, 0.340, '#c3ced5'), (0.565, 0.165, '#b7c4cc')):
        caja_bisel(c.opaca, (x, y - h, z - 0.420), (0.205, alto, 0.092), (0, 0.16, 0), 0.036, 5, PLASTICO, '#17181b', espejo=True)
        caja_bisel(c.adorno, (x + 0.006, y - h, z - 0.373), (0.170, alto * 0.86, 0.006), (0, 0.16, 0), 0.0028, 1, METAL, tono, espejo=True)
    caja_bisel(c.adorno, (x - 0.007, y - 0.320, z - 0.4665), (0.150, 0.130, 0.004), (0, 0.16, 0), 0.0016, 1, PINTURA, AMARILLO, espejo=True)


def rotulo(c, que, s, z0, z1, y0, y1, n=4):
    """Letrero pintado en un costado: `s` = 1 a la derecha, -1 a la izquierda."""
    pos, nor = [], []
    for i in range(n):
        t = i / (n - 1)
        z = mezcla(z1, z0, t) if s > 0 else mezcla(z0, z1, t)
        dos = [c.lado.punto(z, y) for y in (y0, y1)]
        pos.append([(s * (p[0] + 0.0024), p[1], p[2]) for p, _ in dos])
        nor.append([(s * m[0], m[1], m[2]) for _, m in dos])
    letrero_cuadricula(c.letreros, que, pos, nor)


def letreros(c, cara, lado, cola):
    # Tablero de la ruta: caja negra detrás del vidrio, con las letras de puntos.
    a, b = cara.punto(0.0, 2.400)[0], cara.punto(0.0, 2.600)[0]
    inclina = math.atan2(b[2] - a[2], b[1] - a[1])
    y, z = 2.490, cara.punto(0.62, 2.490)[0][2] + 0.060
    caja_bisel(c.opaca, (0.0, y, z + 0.040), (1.500, 0.230, 0.070), (inclina * 0.8, 0, 0), 0.010, 2, PLASTICO, '#0b0c0d')
    s, k = math.sin(inclina * 0.8), math.cos(inclina * 0.8)
    en = lambda x, h: (x, y + h * k + 0.0365 * s, z + 0.040 + h * s - 0.0365 * k)
    letrero_cuadricula(c.letreros, 'barrio', [[en(0.700, -0.0875), en(0.700, 0.0875)], [en(-0.700, -0.0875), en(-0.700, 0.0875)]], [[(0.0, s, -k)] * 2] * 2)

    for q in (1, -1):
        rotulo(c, 'urbano', q, 3.62 if q < 0 else 3.56, 5.00 if q < 0 else 4.94, 1.180, 1.396)
        rotulo(c, 'movil', q, *((1.400, 1.920) if q > 0 else (2.14, 2.84)), *((1.140, 1.270) if q > 0 else (1.190, 1.365)))
    # Entrada y salida: cuadrito blanco con flecha al lado de cada puerta.
    with c.mano(True):
        for z, sube in ((3.170, 1), (7.020, -1)):
            y = 1.300
            c.panel(c.sobre, lado, rect(z - 0.075, z + 0.075, y - 0.075, y + 0.075, 0.010, 2), PINTURA, '#e9ebec', sube=0.0016, espejo=False)
            f = [(z - 0.011, y - 0.050 * sube), (z + 0.011, y - 0.050 * sube), (z + 0.011, y + 0.008 * sube), (z + 0.040, y + 0.008 * sube), (z, y + 0.054 * sube), (z - 0.040, y + 0.008 * sube), (z - 0.011, y + 0.008 * sube)]
            c.panel(c.sobre, lado, f if sube > 0 else f[::-1], PINTURA, '#17181a', sube=0.0028, espejo=False, paso_uv=0.03)
    for que, x0, x1, y0, y1, carta, d in (('movil', 0.925, 0.625, 0.628, 0.703, cara, -1), ('movil', -0.74, -0.26, 1.312, 1.432, cola, 1)):
        pos, nor = [], []
        for i in range(5):
            dos = [carta.punto(mezcla(x0, x1, i / 4), mezcla(y0, y1, h / 3)) for h in range(4)]
            pos.append([tuple(p[j] + n[j] * 0.0028 for j in range(3)) for p, n in dos])
            nor.append([n for _, n in dos])
        letrero_cuadricula(c.letreros, que, pos, nor)


def vestir_puertas(c, puertas, bordes):
    """Dos puertas de dos hojas, cerradas: marco azul, vidrio alto y caucho en el encuentro."""
    with c.mano(True):
        for contorno, borde, (a, b) in zip(puertas, bordes, PUERTAS):
            pestana(c.opaca, borde, 0.060, PROPIA, c.lata)
            c.borde(c.lado, contorno, 0.022, 0.003, 0.012, CAUCHO, '#141517')
            medio = (a + b) / 2
            for u0, u1 in ((a + 0.014, medio - 0.007), (medio + 0.007, b - 0.014)):
                hoja, vidrio = rect(u0, u1, 0.372, 2.480, 0.030), rect(u0 + 0.078, u1 - 0.078, 0.640, 2.380, 0.075, 7)
                panel_2d_sobre_guia(c.opaca, c.lado.punto, hoja, huecos=[vidrio], paso_uv=0.075, fin=PROPIA, color=c.lata, espejo=False, hem_inset=0.0, hem_rad=0.003, flange_hondo=0.014, offset_n=-0.032)
                c.panel(c.vidrio, c.lado, vidrio, VIDRIO, '#10171a', sube=-0.040, espejo=False, paso_uv=0.080)
                marco(c.sobre, [c.lado.punto(*q) for q in vidrio], perfil_cinta(0.026, 0.0030, 0.012), CAUCHO, '#141517', hundir=0.032, espejo=False)
                x = (u0 + 0.040) if u0 < medio - 0.1 else (u1 - 0.040)
                p = [c.lado.punto(x, y)[0] for y in (1.02, 1.35, 1.68)]
                tubo(c.sobre, [(p[0][0] - 0.034, p[0][1], x), (p[0][0] + 0.002, p[0][1] + 0.02, x), (p[1][0] + 0.004, p[1][1], x), (p[2][0] + 0.002, p[2][1] - 0.02, x), (p[2][0] - 0.034, p[2][1], x)], 0.0110, lados=8, fin=PLASTICO, color=NEGRO, espejo=False)
            c.tira(c.lado, [(medio, 0.385), (medio, 1.4), (medio, 2.470)], 0.026, 0.006, 0.016, CAUCHO, '#101113', espejo=False, hundir=0.030)
            p, _ = c.lado.punto(medio, 0.330)
            caja_bisel(c.sobre, (p[0] - 0.012, 0.338, medio), (0.030, 0.026, b - a - 0.03), (0, 0, 0), 0.006, 2, PINTURA, AMARILLO)
            # Escalones que se ven por el vidrio.
            for x0, x1, y in ((0.800, 1.100, 0.540), (0.500, 0.820, 0.710)):
                caja_bisel(c.salon, ((x0 + x1) / 2, y - 0.020, medio), (x1 - x0, 0.040, b - a - 0.02), (0, 0, 0), 0.005, 1, MATE, '#33353a')
                caja_bisel(c.salon, (x1 - 0.014, y + 0.002, medio), (0.034, 0.010, b - a - 0.03), (0, 0, 0), 0.003, 1, PINTURA, AMARILLO)
            for z in (a - 0.012, b + 0.012):
                caja_bisel(c.salon, (0.815, 0.655, z), (0.620, 0.470, 0.016), (0, 0, 0), 0.004, 1, MATE, '#54585c')
            for z in (a - 0.030, b + 0.030):
                tubo(c.salon, [(0.700, PISO, z), (0.700, 1.40, z), (0.700, 2.560, z)], 0.0170, lados=9, fin=PINTURA, color=BARRA)
                caja_bisel(c.salon, (0.900, 1.330, z), (0.370, 0.620, 0.018), (0, 0, 0), 0.008, 2, PLASTICO, '#4d5155')


def interior(c):
    s, a = c.salon, c.adorno
    (p0, p1), (p2, p3) = PUERTAS
    for x0, x1, z0, z1 in ((-1.13, 0.50, 0.50, 8.74), (0.50, 1.13, 0.62, p0), (0.50, 1.13, p1, p2), (0.50, 1.13, p3, 8.74)):
        caja_bisel(s, ((x0 + x1) / 2, PISO - 0.020, (z0 + z1) / 2), (x1 - x0, 0.040, z1 - z0), (0, 0, 0), 0.004, 1, MATE, '#45484c')
    pared = lambda x, z0, z1, y0, y1, dentro, tono: caja_bisel(s, (x, (y0 + y1) / 2, (z0 + z1) / 2), (0.022, y1 - y0, z1 - z0), (0, 0, dentro), 0.004, 1, MATE, tono)
    pared(-1.126, 1.02, 8.50, PISO, 1.470, 0.0, '#9aa0a4')
    for z0, z1 in ((1.02, p0 - 0.02), (p1 + 0.02, p2 - 0.02), (p3 + 0.02, 8.50)):
        pared(1.126, z0, z1, PISO, 1.470 if z0 > 2 else 1.240, 0.0, '#9aa0a4')
    for x in (-1, 1):
        pared(x * 1.050, 1.36, 8.26, 2.490, 2.680, x * 0.20, '#c9cdcf')
        for z in [1.965] + [q[1] + 0.037 for q in A_VENTANA]:
            caja_bisel(s, (x * 1.112, 1.985, z), (0.024, 1.000, 0.056), (0, 0, x * 0.050), 0.006, 1, MATE, '#c9cdcf')
        caja_bisel(s, (x * 0.720, 2.800, 4.80), (0.620, 0.016, 6.80), (0, 0, x * -0.270), 0.004, 1, MATE, '#d5d8d9')
        caja_bisel(a, (x * 0.560, 2.835, 4.95), (0.100, 0.012, 6.60), (0, 0, x * -0.270), 0.004, 1, LED, '#e8eef2')
    caja_bisel(s, (0.0, 2.880, 4.95), (0.90, 0.016, 6.90), (0, 0, 0), 0.004, 1, MATE, '#d5d8d9')
    caja_bisel(s, (0.0, 1.220, 8.745), (1.96, 0.680, 0.022), (0, 0, 0), 0.004, 1, MATE, '#9aa0a4')
    caja_bisel(s, (0.920, 2.000, 8.650), (0.170, 0.960, 0.022), (-0.09, 0, 0), 0.004, 1, MATE, '#c9cdcf', espejo=True)

    # Barras amarillas: dos corridas en el techo con sus manijas, y parales con timbre.
    for x in (-0.340, 0.340):
        tubo(s, [(x, 2.800, 1.98), (x, 2.660, 2.06), (x, 2.640, 3.4), (x, 2.640, 6.6), (x, 2.660, 8.20), (x, 2.800, 8.28)], 0.0165, lados=9, fin=PINTURA, color=BARRA)
        for z in [2.75 + 0.62 * i for i in range(9)]:
            tubo(s, [(x, 2.640, z), (x, 2.520, z + 0.01)], 0.0075, lados=5, fin=MATE, color='#26282c')
            tubo(s, [(x + math.cos(i / 10 * math.tau) * 0.050, 2.470 + math.sin(i / 10 * math.tau) * 0.050, z + 0.01) for i in range(10)], 0.0080, lados=5, fin=PLASTICO, color='#26282c', cerrado=True)
    for x, z in ((0.340, 3.560), (-0.340, 3.560), (0.340, 5.620), (-0.340, 5.620), (-0.340, 7.200)):
        tubo(s, [(x, PISO, z), (x, 1.80, z), (x, 2.640, z)], 0.0170, lados=9, fin=PINTURA, color=BARRA)
        caja_bisel(a, (x, 1.93, z + 0.022), (0.052, 0.066, 0.028), (0, 0, 0), 0.008, 2, PLASTICO, '#c0261c')

    # Sillas de plástico: azules las preferenciales de adelante, rojas las demás.
    rojo, azul = '#a62a24', '#2a5b9e'
    for k in range(7):
        z = 2.42 + 0.790 * k
        silla(s, a, -0.735, z, PISO, 0.760, tela=azul if k < 2 else rojo, vivo='#c9c4bc' if k < 2 else '#d86a5c', tubos=BARRA)
        if 3.35 < z < 6.95:
            silla(s, a, 0.735, z, PISO, 0.760, tela=azul if z < 3.6 else rojo, vivo='#c9c4bc' if z < 3.6 else '#d86a5c', tubos=BARRA)
    silla(s, a, 0.0, 8.28, PISO, 2.10, 5, tela=rojo, vivo='#d86a5c', tubos=BARRA)

    # Torniquete de tres brazos y validador verde a la entrada.
    caja_bisel(s, (0.130, PISO + 0.460, 3.060), (0.200, 0.920, 0.300), (0, 0, 0), 0.030, 3, METAL, '#a9aeb2')
    caja_bisel(s, (0.130, PISO + 0.950, 3.060), (0.230, 0.070, 0.340), (0, 0, 0), 0.026, 3, PLASTICO, '#26282c')
    for i in range(3):
        t = i / 3 * math.tau + 0.52
        tubo(s, [(-0.005, PISO + 0.760, 3.060), (-0.200, PISO + 0.760 + math.sin(t) * 0.270, 3.060 + math.cos(t) * 0.270)], 0.0170, lados=8, fin=METAL, color='#d3d6d7')
    tubo(s, [(0.250, PISO, 3.320), (0.250, 1.75, 3.320), (0.250, 2.640, 3.320)], 0.0170, lados=9, fin=PINTURA, color=BARRA)
    caja_bisel(s, (0.250, 2.060, 3.270), (0.170, 0.270, 0.090), (-0.12, 0, 0), 0.020, 3, PLASTICO, '#2f8f4a')
    caja_bisel(a, (0.250, 2.105, 3.218), (0.120, 0.090, 0.006), (-0.12, 0, 0), 0.003, 1, LED, '#bfe3ff')

    # Puesto del conductor detrás de su mampara, con tablero envolvente y pantalla.
    caja_bisel(s, (0.0, 1.170, 0.680), (2.02, 0.330, 0.400), (0.12, 0, 0), 0.075, 4, PLASTICO, '#2a2c30')
    caja_bisel(s, (0.0, 1.345, 0.560), (1.92, 0.034, 0.340), (0.08, 0, 0), 0.014, 3, MATE, '#1c1d20')
    tablero(s, a, -0.600, 1.330, 0.800, 0.540)
    timon(s, -0.600, 1.390, 1.110, 0.235)
    caja_bisel(s, (-0.140, 1.440, 0.860), (0.200, 0.130, 0.030), (-0.30, 0.30, 0), 0.012, 2, PLASTICO, '#17181a')
    caja_bisel(a, (-0.143, 1.445, 0.878), (0.170, 0.100, 0.004), (-0.30, 0.30, 0), 0.002, 1, LED, '#8fd0ff')
    caja_bisel(s, (0.060, 1.050, 1.260), (0.560, 0.340, 0.820), (0, 0, 0), 0.080, 4, MATE, '#33353a')
    tubo(s, [(-0.120, 1.18, 1.18), (-0.150, 1.38, 1.19), (-0.180, 1.50, 1.24)], [0.012, 0.011, 0.010], lados=8, fin=PLASTICO, color='#1a1b1e')
    torno(a, [(0.001, 0.030), (0.020, 0.024), (0.026, 0.0), (0.018, -0.022), (0.010, -0.028)], (-0.184, 1.522, 1.248), eje='y', lados=14, fin=PLASTICO, color='#101113', tapas=False)
    caja_bisel(s, (-0.620, 1.060, 1.620), (0.360, 0.340, 0.360), (0, 0, 0), 0.030, 3, PLASTICO, '#1b1c1f')
    caja_bisel(s, (-0.620, 1.300, 1.610), (0.500, 0.130, 0.480), (-0.06, 0, 0), 0.050, 4, MATE, '#2a2d33')
    caja_bisel(s, (-0.620, 1.660, 1.850), (0.480, 0.640, 0.110), (0.14, 0, 0), 0.050, 4, MATE, '#2a2d33')
    caja_bisel(s, (-0.620, 2.040, 1.905), (0.270, 0.160, 0.085), (0.14, 0, 0), 0.034, 3, MATE, '#2a2d33')
    caja_bisel(s, (-0.640, 1.420, 2.010), (0.900, 1.060, 0.024), (0, 0, 0), 0.010, 2, PLASTICO, '#4d5155')
    caja_bisel(c.vidrio, (-0.640, 2.240, 2.010), (0.900, 0.560, 0.008), (0, 0, 0), 0.002, 1, VIDRIO, '#141a1d')
    caja_bisel(s, (0.0, 2.300, 0.860), (0.420, 0.110, 0.034), (0.20, 0, 0), 0.016, 3, PLASTICO, '#17181a')
    caja_bisel(a, (0.0, 2.302, 0.880), (0.392, 0.086, 0.006), (0.20, 0, 0), 0.003, 1, METAL, '#c2cdd4')


construir()
