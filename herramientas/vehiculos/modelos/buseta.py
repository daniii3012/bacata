"""Buseta tradicional de Bogotá: caja de carrocero nacional sobre chasis de camión liviano de los noventa.

La rueda de adelante va casi en la punta, la puerta queda detrás de ella, el parabrisas partido ocupa media cara y la cola vuela dos metros.
Medidas: 7,10 m de largo, 2,16 de ancho, 2,85 de alto; 3,815 entre ejes; llanta 7.50-16.
Uso: blender -b --factory-startup -P herramientas/vehiculos/modelos/buseta.py -- <salida.bmv> [--borrador]
"""
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from coche import BORRADOR, Piel, clamp, contorno_2d, desgaste, labio, letrero_cuadricula, mezcla, paso, pestana, recortar_poligono_y
from colectivo import Colectivo, filas_caja, flecos, silla, tablero, timon
from rines import rueda
from taller_blender import CAUCHO, MATE, METAL, PINTURA, PLASTICO, PROPIA, VIDRIO, caja_bisel, torno, tubo

L, W, H, EJES, R, R_ARCO, PISO = 7.10, 1.08, 2.85, (1.06, 4.875), 0.395, 0.475, 0.86
ROJO, ORO, CREMA = '#a81d18', '#dba42a', '#d9d2c0'


def techo(z):
    return H - 0.115 * clamp((1.70 - z) / 1.0) ** 2 - 0.050 * clamp((z - 5.9) / 1.0) ** 2


FICHA = {
    'techo': techo,
    'planta': [(0.0, 0.0), (0.30, 0.006), (0.58, 0.030), (0.80, 0.085), (0.935, 0.170), (0.990, 0.285)],
    'cola': [(0.985, 0.190), (0.90, 0.070), (0.60, 0.016), (0.0, 0.0)],
    'zs': [0.46, 0.66, 0.90, 1.14, 1.38, 1.66, 2.20, 2.80, 3.40, 3.95, 4.40, 4.70, 4.95, 5.20, 5.60, 6.10, 6.60],
    'alturas': [
        (0.330, 1.040, 0.095, 7.010, 0.95), (0.365, 1.076, 0.030, 7.075, 1.0), (0.520, 1.080, 0.000, 7.095, 1.0), (0.655, 1.080, 0.002, 7.100, 1.0), (0.682, 1.080, 0.036, 7.100, 1.0),
        (0.860, 1.080, 0.044, 7.100, 1.0), (1.080, 1.080, 0.062, 7.098, 1.0), (1.255, 1.078, 0.088, 7.094, 1.0), (1.460, 1.074, 0.150, 7.085, 1.0), (1.780, 1.062, 0.248, 7.062, 1.0),
        (2.120, 1.044, 0.352, 7.030, 1.0), (2.390, 1.024, 0.438, 6.990, 0.98), (2.530, 0.990, 0.500, 6.950, 0.96), (2.640, 0.920, 0.580, 6.890, 0.92), (2.715, 0.800, 0.690, 6.800, 0.88)],
}
VENTANA = lambda k: (1.660 + 0.725 * k, 2.318 + 0.725 * k)
Y0, Y1 = 1.420, 2.290


def rect(a, b, c, d, r=0.03, segs=5):
    return contorno_2d([(a, c, r), (b, c, r), (b, d, r), (a, d, r)], segs)


def construir():
    lata = desgaste(EJES, L, W, [], sol=0.7)
    c = Colectivo(Piel(filas_caja(FICHA), lambda i, j: 0.55 if i in (3, 4) and j < 6 else 0.0, None, nivel=2, relieve=labio(EJES, R, R_ARCO, sale=0.020, techo=1.00, piso=0.34)),
                  EJES, R, R_ARCO, lata, L, W, H)
    cara, lado, cola, encima = c.frente, c.lado, c.atras, c.encima

    # Pintura de empresa: franja roja que arranca en la cara y se abre hacia la cola, con filete dorado.
    adelante, atras = (lambda p, n: p[2] < 3.30), (lambda p, n: p[2] > L - 0.6 and n[0] <= 0.2)
    c.faja(0.955, 1.055, ROJO, adelante, hasta=3.30)
    c.faja(1.085, 1.110, ORO, adelante)
    c.faja(0.640, 1.320, ROJO, atras)
    c.faja(1.350, 1.375, ORO, atras)
    curva = lambda y0, y1: [(3.30 + 2.2 * t, mezcla(y0, y1, paso(0.0, 1.0, t))) for t in [i / 14 for i in range(15)]]
    c.forro(lado, [curva(0.955, 0.640) + [(7.3, 0.640), (7.3, 1.320)] + curva(1.055, 1.320)[::-1]], PINTURA, ROJO)
    c.forro(lado, [curva(1.085, 1.350) + [(7.3, 1.350), (7.3, 1.375)] + curva(1.110, 1.375)[::-1]], PINTURA, ORO)
    c.forro(cara, [rect(-0.90, 0.90, 2.395, 2.560, 0.05)], PINTURA, ROJO)

    farola = rect(0.545, 0.850, 0.762, 0.925, 0.022)
    direccional = contorno_2d([(0.868, 0.762, 0.018), (1.004, 0.762, 0.020), (1.004, 0.925, 0.020), (0.868, 0.925, 0.018)])
    parrilla = contorno_2d([(-0.440, 0.784, 0.020), (0.440, 0.784, 0.020), (0.490, 0.912, 0.020), (-0.490, 0.912, 0.020)], 4)
    boca = rect(-0.50, 0.50, 0.420, 0.505, 0.022)
    v_parab = contorno_2d([(0.020, 1.262, 0.030), (0.50, 1.266, 0.3), (0.955, 1.300, 0.085), (0.905, 2.300, 0.110), (0.48, 2.352, 0.3), (0.020, 2.358, 0.030)], 6)
    v_luneta = rect(-0.720, 0.720, 1.500, 2.240, 0.085, 6)
    stop = rect(0.835, 0.985, 0.720, 1.180, 0.022)
    piloto = contorno_2d([(0.760, 1.300, 0.050), (1.545, 1.300, 0.045), (1.545, Y1, 0.060), (1.010, Y1, 0.10), (0.800, 1.900, 0.16)], 6)
    puerta = rect(1.640, 2.330, 0.200, 2.345, 0.050)
    ventanas = [rect(*VENTANA(k), Y0, Y1, 0.060) for k in range(7)]

    c.paso_de_rueda(0.36)
    b = {k: c.hueco(carta, q) for k, carta, q in (('farola', cara, farola), ('dir', cara, direccional), ('parrilla', cara, parrilla), ('boca', cara, boca), ('parab', cara, v_parab), ('luneta', cola, v_luneta),
                                                  ('stop', cola, stop), ('piloto', lado, piloto))}
    bv = [c.hueco(lado, q) if k else None for k, q in enumerate(ventanas)]
    c.partir()
    b['puerta'] = c.piel.recortar(lado, puerta)
    bv[0] = c.izq.recortar(lado, ventanas[0])
    c.cerrar_piel()

    # Vidrios.
    def color_parab(x, y, z, nx, ny, nz):
        k = paso(2.08, 2.30, y)
        return (mezcla(0.07, 0.03, k), mezcla(0.10, 0.06, k), mezcla(0.11, 0.09, k))

    c.poner_vidrio(cara, v_parab, b['parab'], True, color_parab, 0.034, 0.018, hundir=0.010)
    c.poner_vidrio(cola, v_luneta, b['luneta'], False, cinta=0.034, hundir=0.010)
    c.ventana(piloto, b['piloto'])
    for k in range(1, 7):
        c.ventana(ventanas[k], bv[k], 1.985)
    with c.mano(False):
        c.ventana(ventanas[0], bv[0], 1.985)

    # Cara: farolas rectangulares, parrilla de lamas y tapa de servicio.
    c.farola(farola, b['farola'], [(0.624, 0.843, 0.066, 0.052, 'baja'), (0.772, 0.843, 0.066, 0.052, 'alta')], hondo=0.034, divisores=[((0.698, 0.768), (0.698, 0.919))])
    c.stop(direccional, b['dir'], [(0.70, 1.0, 'dir')], carta=cara)
    c.borde(cara, contorno_2d([(0.525, 0.742, 0.03), (1.020, 0.742, 0.03), (1.020, 0.945, 0.03), (0.525, 0.945, 0.03)]), 0.014, 0.006, 0.010, PLASTICO, '#1b1c1f')
    c.rejilla(parrilla, b['parrilla'], (0.808, 0.832, 0.856, 0.880, 0.903), [mezcla(-0.36, 0.36, i / 4) for i in range(5)], 0.055, filete=(0.014, 0.006), alto_lama=0.013, hundir=0.008, color='#24262a')
    c.rejilla(boca, b['boca'], (0.442, 0.463, 0.484), (), 0.050, alto_lama=0.010, empaque=True)
    c.tapa(cara, rect(-0.830, 0.830, 0.985, 1.215, 0.045))
    for x in (0.50, 0.70):
        p, n = cara.punto(x, 1.200)
        caja_bisel(c.sobre, (p[0], p[1], p[2] - 0.004), (0.075, 0.022, 0.012), (0, 0, 0), 0.004, 2, METAL, '#9b9fa2', espejo=True)
    p, n = cara.punto(0.720, 0.505)
    c.exploradora(0.700, 0.470, 0.050, hundir=-0.020)
    caja_bisel(c.sobre, (0.700, 0.470, cara.punto(0.70, 0.47)[0][2] - 0.004), (0.125, 0.118, 0.020), (0, 0, 0), 0.012, 3, PLASTICO, '#17181a', espejo=True)
    for x in (0.0, 0.30, 0.60):
        c.cocuyo(*cara.punto(x, 2.600), espejo=x > 0)
    for x0, x1 in ((-0.78, -0.16), (0.10, 0.72)):
        c.plumilla(cara, x0, x1, 1.290, 1.560)

    # Costados: bocel, canal del techo, bodegas, juntas de lámina y cocuyos.
    c.tira(lado, [(0.90, 2.448), (3.80, 2.448), (6.62, 2.440)], 0.022, 0.014, 0.006, PROPIA, lata, tramo=0.10)
    for a, z in ((2.410, 4.390), (5.360, 6.760)):
        c.bocel(lado, [(a, 0.700), ((a + z) / 2, 0.700), (z, 0.700)], 0.048, 0.014)
    with c.mano(False):
        c.bocel(lado, [(1.560, 0.700), (1.95, 0.700), (2.400, 0.700)], 0.048, 0.014)
    for a, z in ((2.62, 3.24), (3.44, 4.06), (5.56, 6.32)):
        c.tapa(lado, rect(a, z, 0.415, 0.640, 0.025), espejo=True)
        p, n = lado.punto((a + z) / 2, 0.600)
        caja_bisel(c.sobre, (p[0] + 0.003, p[1], p[2]), (0.010, 0.026, 0.085), (0, 0, 0), 0.004, 2, METAL, '#8e9295', espejo=True)
    for z in (2.480, 3.930, 5.380):
        c.junta(lado, [(z, 0.760), (z, 1.05), (z, 1.370)], ancho=0.0032, canto=0.0022)
    c.junta(lado, [(0.80, 1.262), (1.10, 1.262), (1.560, 1.262)], ancho=0.0032, canto=0.0022)
    for z, y in ((2.95, 0.785), (4.20, 0.785), (6.62, 0.785)):
        c.cocuyo(*lado.punto(z, y))
    c.oreja(2.300, 0.840)

    # Espalda: luneta, franjas de precaución, luces de pie y bómper de canal.
    c.stop(stop, b['stop'], [(0.722, 0.868, 'reversa'), (0.872, 1.020, 'dir'), (1.024, 1.180, 'freno')])
    c.borde(cola, rect(0.820, 1.000, 0.705, 1.195, 0.028), 0.012, 0.005, 0.008, PLASTICO, '#17181a')
    c.panel(c.sobre, cola, rect(-0.640, 0.640, 0.880, 1.280, 0.012, 2), PINTURA, '#e2b021', sube=0.0014, espejo=False)
    for k in range(-1, 5):
        y = 0.70 + k * 0.17
        franja = recortar_poligono_y([(0.0, y + 0.22), (0.636, y - 0.10), (0.636, y - 0.015), (0.0, y + 0.305)], 0.884, 1.276)
        if len(franja) > 2:
            c.panel(c.sobre, cola, franja, PINTURA, '#17171a', sube=0.0024)
    c.tapa(cola, rect(-0.690, 0.690, 0.830, 1.330, 0.040))
    for x in (0.34, 0.80):
        c.cocuyo(*cola.punto(x, 2.560), color='#c4160f', fin=4)
    caja_bisel(c.opaca, (0.0, 0.500, L + 0.055), (1.96, 0.150, 0.075), (0, 0, 0), 0.018, 3, PLASTICO, '#212327')
    for x in (0.55,):
        caja_bisel(c.opaca, (x, 0.480, L - 0.02), (0.07, 0.10, 0.12), (0, 0, 0), 0.008, 1, PLASTICO, '#17181a', espejo=True)
    c.plumilla(cola, 0.0, -0.40, 1.525, 1.600)

    # Techo: claraboyas, cornetas y antena.
    for z in (2.55, 4.95):
        y = encima.punto(0.0, z)[0][1]
        caja_bisel(c.opaca, (0.0, y + 0.022, z), (0.70, 0.070, 0.66), (0, 0, 0), 0.026, 3, PROPIA, lata)
        caja_bisel(c.opaca, (0.0, y + 0.062, z), (0.58, 0.040, 0.54), (0, 0, 0), 0.018, 3, PLASTICO, '#c9c5b8')
    for x, largo in ((-0.16, 0.46), (0.02, 0.36)):
        y, z = encima.punto(x, 1.75)[0][1] + 0.062, 1.62
        torno(c.adorno, [(0.058, -largo), (0.052, -largo + 0.012), (0.030, -largo + 0.09), (0.016, -largo + 0.22), (0.012, -0.04), (0.030, -0.02), (0.030, 0.03), (0.001, 0.034)], (x, y, z), eje='z', lados=20, fin=METAL, color='#d9dcdd', tapas=False)
        caja_bisel(c.adorno, (x, y - 0.042, z - 0.04), (0.030, 0.060, 0.04), (0, 0, 0), 0.004, 1, METAL, '#8f9396')
    c.antena(0.62, 1.30, 0.52, 0.34)

    c.bajos(0.36, W, escape=-0.55)
    c.placa(0.590, que='placa', sale=0.004)
    c.placa(0.690, True, que='placa')

    # Tablas de ruta detrás del vidrio y letrero pintado en la visera.
    for x, y, k in ((-0.44, 1.475, 1.0), (0.40, 1.440, 0.72)):
        p, _ = cara.punto(x, y)
        w, h = 0.240 * k, 0.109 * k
        letrero_cuadricula(c.letreros, 'tabla', [[(x + w, y - h, p[2] - 0.006 - h * 0.30), (x + w, y + h, p[2] - 0.006 + h * 0.30)], [(x - w, y - h, p[2] - 0.006 - h * 0.30), (x - w, y + h, p[2] - 0.006 + h * 0.30)]], [[(0.0, 0.29, -0.96)] * 2] * 2)
    pos, nor = [], []
    for i in range(17):
        x = mezcla(0.640, -0.640, i / 16)
        dos = [cara.punto(x, y) for y in (2.400, 2.555)]
        pos.append([tuple(p[k] + n[k] * 0.0055 for k in range(3)) for p, n in dos])
        nor.append([n for _, n in dos])
    letrero_cuadricula(c.letreros, 'visera', pos, nor)
    for s in (1, -1):  # la placa también va pintada en los costados
        pos, nor = [], []
        for z in ((3.62, 3.94, 4.26) if s < 0 else (4.26, 3.94, 3.62)):
            dos = [lado.punto(z, y) for y in (1.140, 1.330)]
            pos.append([(s * (p[0] + 0.0022), p[1], p[2]) for p, _ in dos])
            nor.append([(s * n[0], n[1], n[2]) for _, n in dos])
        letrero_cuadricula(c.letreros, 'placa', pos, nor)

    vestir_puerta(c, puerta, b['puerta'])
    interior(c)
    c.exportar('buseta', rueda(R, 0.210, 0.212, 'lamina', color='#cfcac0', borrador=BORRADOR))


def vestir_puerta(c, contorno, borde):
    """Puerta plegable, siempre abierta: las dos hojas van dobladas contra el paral de adelante."""
    with c.mano(True):
        pestana(c.opaca, borde, 0.055, PROPIA, c.lata)
        c.borde(c.lado, contorno, 0.022, 0.004, 0.012, CAUCHO, '#141517')
        for z, x0, x1 in ((1.690, 0.700, 1.020), (1.742, 0.712, 1.032)):
            m = (x0 + x1) / 2
            for x in (x0 + 0.018, x1 - 0.018):
                caja_bisel(c.opaca, (x, 1.385, z), (0.036, 1.850, 0.034), (0, 0, 0), 0.008, 2, METAL, '#a7abad')
            for y, h in ((0.560, 0.200), (1.260, 0.060), (2.285, 0.050)):
                caja_bisel(c.opaca, (m, y, z), (x1 - x0 - 0.05, h, 0.026), (0, 0, 0), 0.006, 1, METAL, '#a7abad')
            for y0, y1 in ((0.665, 1.228), (1.292, 2.258)):
                caja_bisel(c.vidrio, (m, (y0 + y1) / 2, z), (x1 - x0 - 0.070, y1 - y0, 0.006), (0, 0, 0), 0.002, 1, VIDRIO, '#12191c')
            caja_bisel(c.opaca, (x1 + 0.004, 1.385, z), (0.016, 1.840, 0.022), (0, 0, 0), 0.006, 2, CAUCHO, '#101113')
        # Pasamanos y escalones con su filo de aluminio.
        tubo(c.salon, [(0.985, 0.70, 2.326), (0.985, 0.70, 2.262), (0.980, 0.74, 2.244), (0.958, 1.10, 2.236), (0.955, 1.65, 2.236), (0.980, 2.06, 2.244), (0.985, 2.10, 2.262), (0.985, 2.10, 2.326)], 0.0165, lados=10, fin=METAL, color='#d3d6d7')
        tubo(c.salon, [(0.722, 1.00, 1.745), (0.722, 1.00, 1.800), (0.745, 1.01, 1.812), (0.990, 1.10, 1.812), (1.012, 1.11, 1.800), (1.012, 1.11, 1.745)], 0.0140, lados=8, fin=METAL, color='#d3d6d7')
        for x0, x1, y in ((0.740, 1.058, 0.430), (0.440, 0.760, 0.645)):
            caja_bisel(c.salon, ((x0 + x1) / 2, y - 0.020, 1.985), (x1 - x0, 0.040, 0.660), (0, 0, 0), 0.005, 1, MATE, '#33353a')
            caja_bisel(c.salon, (x1 - 0.014, y + 0.002, 1.985), (0.034, 0.010, 0.650), (0, 0, 0), 0.003, 1, METAL, '#b9bcbd')
        for x, y0, y1 in ((0.742, 0.430, 0.630), (0.442, 0.645, PISO)):
            caja_bisel(c.salon, (x, (y0 + y1) / 2, 1.985), (0.014, y1 - y0, 0.660), (0, 0, 0), 0.003, 1, MATE, '#24262a')
        for z in (1.652, 2.322):
            caja_bisel(c.salon, (0.745, 0.640, z), (0.620, 0.440, 0.016), (0, 0, 0), 0.004, 1, MATE, '#5a5852')
        caja_bisel(c.salon, (0.560, 1.180, 2.350), (0.700, 0.640, 0.030), (0, 0, 0), 0.010, 2, PLASTICO, '#6d6a62')


def interior(c):
    s, a = c.salon, c.adorno
    # Piso, forro de los costados, cielo raso y pared del fondo.
    for x0, x1, z0, z1 in ((-1.03, 0.44, 0.34, 6.96), (0.44, 1.03, 0.34, 1.645), (0.44, 1.03, 2.325, 6.96)):
        caja_bisel(s, ((x0 + x1) / 2, PISO - 0.020, (z0 + z1) / 2), (x1 - x0, 0.040, z1 - z0), (0, 0, 0), 0.004, 1, MATE, '#3a3b3d')
    for z in [0.62 + 0.42 * i for i in range(15)]:
        caja_bisel(s, (0.055, PISO + 0.002, z), (0.40, 0.006, 0.012), (0, 0, 0), 0.002, 1, METAL, '#6f7275')
    pared = lambda x, z0, z1, y0, y1, dentro, tono: caja_bisel(s, (x, (y0 + y1) / 2, (z0 + z1) / 2), (0.022, y1 - y0, z1 - z0), (0, 0, dentro), 0.004, 1, MATE, tono)
    pared(-1.032, 0.62, 6.74, PISO, 1.395, 0.0, '#b9ae97')
    pared(1.032, 0.62, 1.630, PISO, 1.275, 0.0, '#b9ae97')
    pared(1.032, 2.345, 6.74, PISO, 1.395, 0.0, '#b9ae97')
    for x in (-1, 1):
        pared(x * 0.978, 0.98, 6.72, 2.315, 2.510, x * 0.16, CREMA)
        for z in [1.605] + [VENTANA(k)[1] + 0.034 for k in range(7)]:
            if x < 0 or z > 2.33 or z < 1.62:
                caja_bisel(s, (x * 1.018, 1.860, z), (0.024, 0.950, 0.052), (0, 0, x * 0.045), 0.006, 1, MATE, CREMA)
        caja_bisel(s, (x * 0.660, 2.625, 3.86), (0.500, 0.016, 5.40), (0, 0, x * -0.260), 0.004, 1, MATE, '#cfc8b6')
    caja_bisel(s, (0.0, 2.688, 3.86), (0.86, 0.016, 5.40), (0, 0, 0), 0.004, 1, MATE, '#cfc8b6')
    caja_bisel(s, (0.0, 1.170, 6.965), (1.76, 0.620, 0.022), (0, 0, 0), 0.004, 1, MATE, '#b9ae97')
    for x in (0.80,):
        caja_bisel(s, (x, 1.930, 6.880), (0.150, 0.900, 0.022), (-0.09, 0, 0), 0.004, 1, MATE, CREMA, espejo=True)
    # Pasamanos del techo, parales y timbre.
    for x in (-0.300, 0.300):
        tubo(s, [(x, 2.640, 1.62), (x, 2.520, 1.70), (x, 2.505, 3.0), (x, 2.505, 5.2), (x, 2.520, 6.50), (x, 2.640, 6.58)], 0.0160, lados=9, fin=METAL, color='#cfd3d4')
        for z in (2.40, 3.85, 5.30):
            tubo(s, [(x, 2.505, z), (x, 2.660, z)], 0.011, lados=6, fin=METAL, color='#cfd3d4')
    for x, z in ((0.300, 2.385), (-0.300, 3.850), (0.300, 5.300)):
        tubo(s, [(x, PISO, z), (x, 1.70, z), (x, 2.505, z)], 0.0165, lados=9, fin=METAL, color='#cfd3d4')
        caja_bisel(a, (x, 1.86, z + 0.022), (0.052, 0.066, 0.028), (0, 0, 0), 0.008, 2, PLASTICO, '#c0261c')

    # Bancas: de a dos a cada lado y la larga del fondo.
    for k in range(6):
        z = 2.02 + 0.735 * k
        silla(s, a, -0.655, z, PISO, 0.720)
        if k >= 1:
            silla(s, a, 0.655, z - 0.01, PISO, 0.720)
    silla(s, a, 0.0, 6.50, PISO, 1.98, 5)

    # Puesto del conductor: timón acostado, tablero, tapa del motor, palanca larga y silla con cubierta de pepas.
    caja_bisel(s, (0.0, 1.080, 0.420), (1.92, 0.300, 0.300), (0.12, 0, 0), 0.060, 4, PLASTICO, '#2c2d31')
    caja_bisel(s, (0.0, 1.235, 0.330), (1.80, 0.030, 0.260), (0.06, 0, 0), 0.012, 3, MATE, '#7d1d1a')
    tablero(s, a, -0.520, 1.215, 0.540, 0.500)
    timon(s, -0.520, 1.275, 0.835)
    caja_bisel(s, (0.060, 1.020, 1.120), (0.560, 0.320, 0.980), (0, 0, 0), 0.075, 4, MATE, '#4a2320')
    tubo(s, [(-0.060, 1.10, 0.98), (-0.090, 1.32, 0.98), (-0.130, 1.52, 1.06)], [0.011, 0.010, 0.009], lados=8, fin=METAL, color='#b8bcbe')
    torno(a, [(0.001, 0.036), (0.022, 0.028), (0.031, 0.0), (0.022, -0.024), (0.010, -0.032)], (-0.135, 1.545, 1.070), eje='y', lados=16, fin=VIDRIO, color='#8a1c2a', tapas=False)
    caja_bisel(s, (-0.560, 1.250, 1.310), (0.480, 0.120, 0.460), (-0.06, 0, 0), 0.045, 3, MATE, '#2b2c30')
    caja_bisel(s, (-0.560, 1.050, 1.310), (0.340, 0.300, 0.340), (0, 0, 0), 0.020, 2, MATE, '#1b1c1f')
    caja_bisel(s, (-0.560, 1.590, 1.560), (0.470, 0.620, 0.100), (0.16, 0, 0), 0.045, 3, MATE, '#2b2c30')
    for i in range(6):
        for k in range(8):
            y = 1.36 + k * 0.066
            torno(s, [(0.001, 0.010), (0.016, 0.004), (0.016, -0.004), (0.001, -0.010)], (-0.560 + (i - 2.5) * 0.066, y, 1.450 + (y - 1.36) * 0.17), eje='z', lados=6, fin=MATE, color='#9a6a3a', tapas=False)
    caja_bisel(s, (-0.560, 1.880, 1.700), (0.900, 0.030, 0.020), (0, 0, 0), 0.006, 1, METAL, '#b8bcbe')

    # Adornos: fleco en el parabrisas, espejo ancho con borlas, tapete y un muñeco en el tablero.
    pts = [c.frente.punto(x, 2.262)[0] for x in (-0.80, -0.40, 0.0, 0.40, 0.80)]
    for p, q in zip(pts, pts[1:]):
        flecos(s, (p[0], p[1], p[2] + 0.055), (q[0], q[1], q[2] + 0.055), 9)
    caja_bisel(s, (0.0, 2.150, 0.560), (0.520, 0.120, 0.034), (0.20, 0, 0), 0.016, 3, PLASTICO, '#17181a')
    caja_bisel(a, (0.0, 2.152, 0.580), (0.490, 0.096, 0.006), (0.20, 0, 0), 0.003, 1, METAL, '#c2cdd4')
    flecos(s, (-0.24, 2.088, 0.566), (0.24, 2.088, 0.566), 9, 0.050)
    for x, tono in ((0.420, '#e6c23a'), (0.545, '#c3352a')):
        torno(a, [(0.001, 0.0), (0.030, 0.004), (0.034, 0.030), (0.024, 0.055), (0.012, 0.064), (0.024, 0.076), (0.027, 0.095), (0.016, 0.114), (0.001, 0.118)], (x, 1.250, 0.330), eje='y', lados=14, fin=MATE, color=tono, tapas=False)


construir()
