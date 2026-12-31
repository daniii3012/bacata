"""Camioneta familiar gris: siete puestos, trompa alta, parrilla partida en dos y molduras negras que abrazan las ruedas.

Medidas: 4,652 m de largo, 1,836 de ancho, 1,633 de alto con rieles; 2,760 entre ejes; llanta 225/50 R17.
Uso: blender -b --factory-startup -P herramientas/vehiculos/modelos/familiar.py -- <salida.bmv> [--borrador]
"""
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from coche import BORRADOR, Coche, Piel, clamp, contorno_2d, desgaste, filas, labio, mezcla, nervio, paso, pestana, pliegues, suma
from rines import rueda
from salon import salon
from taller_blender import DIRECCIONAL, MATE, METAL, PLASTICO, PROPIA, caja_bisel, torno, tubo

L, W, EJES, R, R_ARCO = 4.652, 0.918, (0.900, 3.660), 0.330, 0.392
NEGRO, PLATA = '#1b1c1f', '#8d9194'


def techo(z):
    return 1.600 - (0.046 * ((2.90 - z) / 1.03) ** 2 if z < 2.90 else 0.050 * ((z - 2.90) / 1.38) ** 2)


COLA = [(0.826, 0.120), (0.640, 0.040), (0.330, 0.010), (0.0, 0.0)]
FICHA = {
    'ancho': W, 'ejes': EJES, 'techo': techo, 'cierra_frente': 0.800, 'lomo': 0.010, 'hunde': 0.018,
    'z_lado': [0.375, 0.620, 0.900, 1.180, 1.400, 1.900, 2.450, 3.000, 3.340, 3.660, 4.230],
    'w_lado': [0.930, 0.972, 0.988, 0.992, 0.994, 0.996, 0.996, 0.996, 0.996, 0.995, 0.968],
    'capo': lambda x, z: 0.928 + 0.199 * clamp((z - 0.08) / 1.06) ** 0.66 - 0.020 * (x / 0.7) ** 2,
    'plantas': {
        'bomper': ([(0.0, 0.0), (0.145, 0.004), (0.290, 0.014), (0.430, 0.036), (0.580, 0.086), (0.742, 0.182)], COLA),
        'cara': ([(0.0, 0.0), (0.142, 0.004), (0.282, 0.014), (0.418, 0.036), (0.565, 0.092), (0.735, 0.205)], COLA),
    },
    'bajas': [
        (0.900, 0.150, 0.262, 0.250, 0.250, 4.500, 0.322, 'bomper', 0.0), (0.945, 0.062, 0.272, 0.262, 0.262, 4.592, 0.332, 'bomper', 0.0),
        (0.972, 0.020, 0.350, 0.335, 0.335, 4.636, 0.420, 'bomper', 0.0), (0.988, 0.000, 0.500, 0.490, 0.495, 4.652, 0.560, 'bomper', 0.0),
        (0.996, 0.006, 0.625, 0.640, 0.655, 4.644, 0.690, 'bomper', 0.0), (0.998, 0.030, 0.700, 0.750, 0.785, 4.594, 0.745, 'cara', 0.02),
        (0.997, 0.046, 0.825, 0.870, 0.920, 4.578, 0.930, 'cara', 0.05)],
    'filo': [(0.0, 0.944, 0.080), (0.142, 0.945, 0.085), (0.282, 0.947, 0.100), (0.418, 0.950, 0.130), (0.565, 0.954, 0.194), (0.742, 0.962, 0.312),
             (0.836, 0.968, 0.440), (0.888, 0.976, 0.640), (0.905, 0.982, 0.900), (0.908, 0.985, 1.180), (0.909, 0.987, 1.400), (0.910, 0.992, 1.900),
             (0.910, 1.006, 2.450), (0.910, 1.026, 3.000), (0.909, 1.044, 3.340), (0.906, 1.064, 3.660), (0.878, 1.092, 4.230),
             (0.798, 1.096, 4.440), (0.612, 1.096, 4.534), (0.316, 1.096, 4.566), (0.0, 1.096, 4.573)],
    'base': [(0.0, 1.118, 1.100), (0.205, 1.117, 1.107), (0.410, 1.114, 1.127), (0.612, 1.106, 1.164), (0.678, 1.100, 1.184), (0.736, 1.092, 1.212),
             (0.768, 1.084, 1.238), (0.792, 1.077, 1.268), (0.812, 1.071, 1.304), (0.827, 1.067, 1.346), (0.838, 1.067, 1.400), (0.852, 1.078, 1.900),
             (0.858, 1.100, 2.450), (0.858, 1.128, 3.000), (0.852, 1.146, 3.300), (0.842, 1.166, 3.620), (0.806, 1.190, 4.120),
             (0.722, 1.194, 4.400), (0.548, 1.194, 4.502), (0.286, 1.194, 4.540), (0.0, 1.194, 4.548)],
    'altas': [(1.264, 1.226, 1.200, 4.524, 1.284, 0.822), (1.452, 1.340, 1.316, 4.474, 1.386, 0.790), (1.626, 1.438, 1.424, 4.418, 1.470, 0.752),
              (1.766, 1.508, 1.496, 4.364, 1.520, 0.716), (1.872, 1.548, 1.538, 4.284, 1.548, 0.666)],
    'z_tope': [1.990, 2.200, 2.560, 3.040, 3.390, 3.760, 4.090],
}


def arco_negro(ze, crece=0.074):
    """Moldura del guardabarro, un poco cuadrada, como en la de verdad."""
    puntos = []
    for i in range(37):
        a = mezcla(-0.42, math.pi + 0.42, i / 36)
        k = (abs(math.cos(a)) ** 2.5 + abs(math.sin(a)) ** 2.5) ** (-1 / 2.5)
        puntos.append((ze + math.cos(a) * (R_ARCO + crece) * k, R + math.sin(a) * (R_ARCO + crece) * k))
    return puntos


def construir():
    lata = desgaste(EJES, L, W, [(2.170, 0.925), (3.240, 0.975)], sol=0.15)
    c = Coche(Piel(filas(FICHA), *pliegues(capo=0.66, bomper=0.10, filo=0.34, repisa=0.66, cola_filo=0.22), nivel=2 if BORRADOR else 3,
                   relieve=suma(labio(EJES, R, R_ARCO, sale=0.018, techo=1.00, piso=0.28), nervio(0.900, 0.040, 1.00, 4.50, 0.015, 0.075, 0.130), nervio(0.500, 0.034, 1.34, 3.14, 0.019, 0.020, 0.120))),
              EJES, R, R_ARCO, lata, radio_carta=0.84, cintura=1.185)
    lado, frente, atras, parab, luneta, encima = c.lado, c.frente, c.atras, c.parab, c.luneta, c.encima

    farola = contorno_2d([(0.452, 0.690, 0.014), (0.700, 0.700, 0.10), (0.880, 0.742, 0.060), (0.962, 0.850, 0.050), (0.986, 0.962, 0.020), (0.800, 0.940, 0.12), (0.560, 0.872, 0.10), (0.500, 0.838, 0.020)], 6)
    arriba = contorno_2d([(-0.366, 0.850, 0.012), (0.0, 0.846, 0.3), (0.366, 0.850, 0.012), (0.390, 0.908, 0.016), (0.0, 0.920, 0.3), (-0.390, 0.908, 0.016)], 5)
    abajo = contorno_2d([(-0.250, 0.604, 0.070), (0.0, 0.596, 0.3), (0.250, 0.604, 0.070), (0.366, 0.704, 0.060), (0.378, 0.788, 0.016), (0.0, 0.780, 0.3), (-0.378, 0.788, 0.016), (-0.366, 0.704, 0.060)], 6)
    boca = contorno_2d([(-0.430, 0.342, 0.020), (0.0, 0.338, 0.2), (0.430, 0.342, 0.020), (0.410, 0.452, 0.024), (0.0, 0.452, 0.2), (-0.410, 0.452, 0.024)], 4)
    explo = contorno_2d([(0.520, 0.356, 0.040), (0.760, 0.350, 0.055), (0.822, 0.410, 0.050), (0.740, 0.462, 0.040), (0.500, 0.456, 0.024)], 6)
    corte = 0.548
    stop_a = contorno_2d([(0.402, 0.892, 0.022), (corte - 0.004, 0.892, 0.006), (corte - 0.004, 1.072, 0.006), (0.440, 1.030, 0.040), (0.398, 0.990, 0.030)], 5)
    stop_b = contorno_2d([(corte + 0.004, 0.892, 0.006), (0.800, 0.898, 0.030), (0.818, 1.040, 0.030), (0.700, 1.106, 0.08), (0.606, 1.152, 0.030), (corte + 0.004, 1.078, 0.010)], 6)
    nicho = contorno_2d([(-0.268, 0.892, 0.030), (0.268, 0.892, 0.030), (0.292, 1.066, 0.020), (-0.292, 1.066, 0.020)], 4)
    v_del = contorno_2d([(1.500, 1.104, 0.016), (2.302, 1.130, 0.020), (2.378, 1.488, 0.026), (2.130, 1.474, 0.12), (1.860, 1.384, 0.12), (1.660, 1.246, 0.060)], 6)
    v_tras = contorno_2d([(2.440, 1.136, 0.020), (3.346, 1.182, 0.024), (3.322, 1.494, 0.028), (2.500, 1.494, 0.024)])
    v_cuarto = contorno_2d([(3.448, 1.190, 0.022), (3.850, 1.226, 0.060), (3.962, 1.322, 0.065), (3.850, 1.448, 0.090), (3.424, 1.492, 0.024)], 6)
    v_parab = contorno_2d([(-0.700, 1.140, 0.030), (0.0, 1.140, 0.3), (0.700, 1.140, 0.030), (0.580, 1.492, 0.045), (0.0, 1.514, 0.3), (-0.580, 1.492, 0.045)], 6)
    v_lun = contorno_2d([(-0.610, 1.216, 0.050), (0.0, 1.206, 0.3), (0.610, 1.216, 0.050), (0.655, 1.262, 0.040), (0.585, 1.490, 0.050), (0.0, 1.508, 0.3), (-0.585, 1.490, 0.050), (-0.655, 1.262, 0.040)], 6)

    # Lo negro: parales, molduras de las ruedas, estribos y la parte baja de los bómperes.
    c.forro(lado, [contorno_2d([(2.286, 1.108, 0.0), (2.462, 1.114, 0.0), (2.520, 1.514, 0.0), (2.362, 1.508, 0.0)], 1), contorno_2d([(3.326, 1.158, 0.0), (3.470, 1.168, 0.0), (3.446, 1.512, 0.0), (3.302, 1.514, 0.0)], 1)], PLASTICO, '#111214')
    c.forro(lado, [arco_negro(EJES[0]), arco_negro(EJES[1]), contorno_2d([(1.24, 0.18, 0.0), (3.34, 0.18, 0.0), (3.34, 0.372, 0.0), (1.24, 0.362, 0.0)], 1)], PLASTICO, NEGRO)
    c.forro(frente, [contorno_2d([(-1.32, 0.18, 0.0), (1.32, 0.18, 0.0), (1.32, 0.420, 0.0), (0.862, 0.424, 0.030), (0.780, 0.486, 0.040), (0.0, 0.480, 0.3), (-0.780, 0.486, 0.040), (-0.862, 0.424, 0.030), (-1.32, 0.420, 0.0)], 4)], PLASTICO, NEGRO)
    c.forro(atras, [contorno_2d([(-1.32, 0.18, 0.0), (1.32, 0.18, 0.0), (1.32, 0.512, 0.0), (0.0, 0.496, 0.4), (-1.32, 0.512, 0.0)], 5)], PLASTICO, NEGRO)
    c.paso_de_rueda(0.272)
    b = {k: c.hueco(carta, q) for k, carta, q in (('del', lado, v_del), ('tras', lado, v_tras), ('cuarto', lado, v_cuarto), ('parab', parab, v_parab), ('lun', luneta, v_lun), ('farola', frente, farola), ('arriba', frente, arriba),
                                                  ('abajo', frente, abajo), ('boca', frente, boca), ('explo', frente, explo), ('sa', atras, stop_a), ('sb', atras, stop_b), ('nicho', luneta, nicho))}
    c.cerrar_piel()

    def color_parab(x, y, z, nx, ny, nz):
        k = paso(1.420, 1.500, y)
        return (mezcla(0.07, 0.04, k), mezcla(0.10, 0.22, k), mezcla(0.11, 0.16, k))

    c.poner_vidrio(lado, v_del, b['del'])
    c.poner_vidrio(lado, v_tras, b['tras'], color='#0c1113')
    c.poner_vidrio(lado, v_cuarto, b['cuarto'], color='#0c1113', serigrafia=0.016)
    c.poner_vidrio(parab, v_parab, b['parab'], False, color_parab, 0.022, 0.036)
    c.poner_vidrio(luneta, v_lun, b['lun'], False, color='#0c1113', cinta=0.018, serigrafia=0.046)
    c.tira(lado, [(1.420, 1.082), (1.900, 1.098), (2.380, 1.118)], 0.022, 0.005, 0.006)
    c.tira(lado, [(2.394, 1.119), (2.900, 1.143), (3.400, 1.168)], 0.022, 0.005, 0.006)
    c.panel(c.sobre, lado, contorno_2d([(1.392, 1.080, 0.010), (1.512, 1.086, 0.006), (1.700, 1.262, 0.012), (1.668, 1.264, 0.010)], 3), PLASTICO, '#15161a', sube=0.0026, canto=0.002)

    # Juntas: puertas, capó, bómperes, portón y tapa de la gasolina.
    c.junta(lado, [(1.352, 0.300), (1.318, 0.420), (1.292, 0.600), (1.288, 0.850), (1.300, 1.000), (1.350, 1.066), (1.520, 1.196), (1.740, 1.352), (1.960, 1.466), (2.180, 1.520), (2.400, 1.532)])
    c.junta(lado, [(2.352, 0.300), (2.346, 0.600), (2.346, 0.900), (2.362, 1.120), (2.400, 1.350), (2.424, 1.532)])
    c.junta(lado, [(2.400, 1.532), (2.900, 1.536), (3.360, 1.532), (3.402, 1.500), (3.412, 1.340), (3.414, 1.160), (3.404, 0.960), (3.372, 0.810), (3.290, 0.690), (3.216, 0.560), (3.190, 0.420), (3.180, 0.300)])
    c.junta3([(0.0, 0.944, 0.088), (0.282, 0.948, 0.108), (0.430, 0.953, 0.142), (0.570, 0.958, 0.206), (0.700, 0.968, 0.300), (0.782, 0.984, 0.430), (0.812, 1.004, 0.620),
              (0.812, 1.034, 0.860), (0.796, 1.060, 1.080), (0.752, 1.086, 1.190)])
    c.junta(frente, [(0.905, 0.790), (0.980, 0.740), (c.s_arco(0.705, True) - 0.075, 0.700)])
    c.junta3([luneta.punto(*q)[0] for q in ((0.0, 0.720), (0.28, 0.720), (0.470, 0.722))]
             + [atras.punto(*q)[0] for q in ((0.510, 0.730), (0.540, 0.780), (corte, 0.880))])
    c.junta3([atras.punto(*q)[0] for q in ((corte + 0.002, 1.084), (0.590, 1.150), (0.600, 1.180))]
             + [luneta.punto(*q)[0] for q in ((0.700, 1.215), (0.698, 1.290), (0.665, 1.400), (0.625, 1.500), (0.540, 1.540), (0.34, 1.552), (0.0, 1.556))])
    c.junta(atras, [(0.822, 0.910), (0.870, 0.840), (0.930, 0.740), (c.s_arco(0.660, False) + 0.0, 0.660)])
    c.tapa(lado, [(3.985 + math.cos(k / 32 * math.tau) * 0.090, 1.028 + math.sin(k / 32 * math.tau) * 0.090) for k in range(32)])

    # Cara: dos bocas de panal con filo cromado y una barra del color de la lata entre ellas.
    c.farola(farola, b['farola'], [(0.612, 0.768, 0.058, 0.050, 'baja'), (0.752, 0.806, 0.050, 0.046, 'alta'), (0.892, 0.876, 0.034, 0.028, 'dir')], hondo=0.032, divisores=[((0.520, 0.722), (0.850, 0.752)), ((0.836, 0.760), (0.846, 0.930))])
    for q, borde in ((arriba, b['arriba']), (abajo, b['abajo'])):
        c.rejilla(q, borde, (), (), 0.050, filete=(0.015, 0.006))
        c.panal(frente, q, 0.030, 0.014)
    c.rejilla(boca, b['boca'], (), (), 0.050, empaque=True)
    c.panal(frente, boca, 0.034, 0.012)
    c.rejilla(explo, b['explo'], (), (), 0.034, espejo=True, empaque=True)
    c.exploradora(0.690, 0.406, 0.044, hundir=0.016)
    c.panel(c.sobre, frente, contorno_2d([(-0.480, 0.276, 0.010), (0.0, 0.272, 0.2), (0.480, 0.276, 0.010), (0.560, 0.322, 0.012), (0.450, 0.326, 0.010), (0.0, 0.322, 0.2), (-0.450, 0.326, 0.010), (-0.560, 0.322, 0.012)], 4), METAL, PLATA, sube=0.013, canto=0.006, espejo=False)
    z = frente.punto(0.0, 0.818)[0][2]
    caja_bisel(c.adorno, (0.0, 0.818, z - 0.002), (0.150, 0.016, 0.012), (0, 0, 0), 0.006, 3, METAL, '#d3d6d8')

    # Cola: luz partida por el portón, clara arriba y roja abajo; barra cromada sobre la placa.
    c.stop(stop_a, b['sa'], [(0.890, 1.022, 'freno'), (1.026, 1.080, 'reversa')], plato_r=0.42)
    c.stop(stop_b, b['sb'], [(0.890, 1.032, 'freno'), (1.036, 1.160, 'dir_clara')], plato_r=0.40)
    pestana(c.opaca, b['nicho'], 0.022, PROPIA, lata, espejo=False)
    c.panel(c.opaca, luneta, nicho, PROPIA, lata, sube=-0.022, espejo=False)
    c.panel(c.adorno, luneta, contorno_2d([(-0.300, 1.074, 0.010), (0.300, 1.074, 0.010), (0.306, 1.136, 0.014), (-0.306, 1.136, 0.014)], 4), METAL, '#d6dadc', sube=0.010, canto=0.006, espejo=False)
    c.tercer_stop(1.532, 0.30)
    c.tira(luneta, [(-0.560, 0.752), (0.0, 0.756), (0.560, 0.752)], 0.030, 0.004, 0.006, espejo=False)
    c.tira(atras, [(0.440, 0.640), (0.520, 0.640), (0.600, 0.642)], 0.024, 0.004, 0.006, fin=4, color='#8f120c')
    c.tira(luneta, [(0.090, 0.600), (0.135, 0.600), (0.180, 0.600)], 0.046, 0.004, 0.006, fin=4, color='#a3140e', espejo=False)
    c.tira(luneta, [(0.184, 0.600), (0.230, 0.600), (0.276, 0.600)], 0.046, 0.004, 0.006, fin=METAL, color='#dfe3e5', espejo=False)
    c.panel(c.sobre, luneta, contorno_2d([(-0.440, 0.352, 0.010), (0.440, 0.352, 0.010), (0.540, 0.432, 0.012), (0.390, 0.440, 0.016), (0.350, 0.412, 0.016), (-0.350, 0.412, 0.016), (-0.390, 0.440, 0.016), (-0.540, 0.432, 0.012)], 4), METAL, PLATA, sube=0.012, canto=0.006, espejo=False)

    # Rieles largos que siguen por el borde del portón hasta las luces.
    en = lambda z, k: (encima.punto(0.632, z)[0][0], encima.punto(0.632, z)[0][1] + k, z)
    ruta = [en(z, k) for z, k in ((2.010, -0.004), (2.110, 0.022), (2.300, 0.034), (2.700, 0.037), (3.200, 0.037), (3.700, 0.035), (4.000, 0.030), (4.140, 0.016))] + [tuple(p[k] + n[k] * 0.008 for k in range(3)) for p, n in (luneta.punto(0.640, 1.505), luneta.punto(0.664, 1.440))]
    tubo(c.sobre, ruta, [0.012, 0.017, 0.019, 0.019, 0.019, 0.019, 0.019, 0.018, 0.017, 0.014], lados=12, fin=PLASTICO, color=NEGRO, espejo=True)
    for z in (2.260, 3.120, 3.960):
        p = en(z, 0.012)
        caja_bisel(c.sobre, p, (0.030, 0.046, 0.090), (0, 0, 0), 0.010, 3, PLASTICO, NEGRO, espejo=True)
    c.tira(luneta, [(0.648, 1.490), (0.678, 1.400), (0.706, 1.300), (0.718, 1.215)], 0.040, 0.010, 0.008)
    c.antena(0.0, 4.080, 0.16, 0.16)
    c.cuello(1.104, 1.116, 0.13, 0.690)
    c.plumilla(parab, -0.60, 0.03, 1.150, 1.206)
    c.plumilla(parab, 0.05, 0.60, 1.144, 1.196)
    c.plumilla(luneta, 0.0, -0.36, 1.222, 1.254)

    c.manija(2.170, 0.925, 'agarre', color='lata', chapa=True)
    c.manija(3.240, 0.975, 'agarre', color='lata')
    c.espejos(1.530, 1.140, (0.196, 0.158, 0.110), color='lata')
    p, _ = lado.punto(1.225, 0.905)
    caja_bisel(c.adorno, (p[0] + 0.001, p[1], p[2]), (0.010, 0.024, 0.050), (0, 0, 0), 0.007, 3, DIRECCIONAL, '#e8e2d8', espejo=True)
    c.bajos(0.262, W, guarda=False, escape=-0.52)
    c.placa(0.532)
    c.placa(0.978, True, sale=-0.022)

    salon(c, kx=1.19, y0=0.130, z0=0.050, kz=1.160, techo=(0.570, 2.000, 4.140), retrovisor=(1.440, 1.790), tela='#45464a', borde_tela='#303135',
          parales=[([(1.440, 1.090), (1.640, 1.250), (1.860, 1.400), (2.060, 1.500)], 0.024, '#6c6a66'), ([(2.352, 0.600), (2.356, 1.100), (2.400, 1.340), (2.424, 1.520)], 0.034, '#4a4b4f'),
                   ([(3.406, 1.180), (3.398, 1.340), (3.384, 1.505)], 0.036, '#5a5956'), ([(4.080, 1.220), (4.040, 1.360), (3.980, 1.480)], 0.044, '#6c6a66')])
    tercera_fila(c)
    c.exportar('familiar', rueda(R, 0.225, 0.216, 'aleacion', color='#b4b8bc', borrador=BORRADOR, aspas=5, grueso=0.076, centro=0.33, tapa='#8f9397'))


def tercera_fila(c):
    """Las dos sillas de atrás, donde siempre van los primos."""
    s = c.salon
    caja_bisel(s, (0.0, 0.470, 4.020), (1.36, 0.030, 0.760), (0, 0, 0), 0.006, 1, MATE, '#18181a')
    for x in (-0.300, 0.300):
        caja_bisel(s, (x, 0.780, 3.820), (0.480, 0.120, 0.400), (0.05, 0, 0), 0.040, 3, MATE, '#45464a')
        caja_bisel(s, (x, 1.060, 4.040), (0.460, 0.500, 0.100), (-0.20, 0, 0), 0.040, 3, MATE, '#45464a')
        for d in (-0.055, 0.055):
            tubo(s, [(x + d, 1.290, 4.085), (x + d, 1.360, 4.100)], 0.006, lados=8, fin=METAL, color='#a6aab0')
        caja_bisel(s, (x, 1.385, 4.104), (0.215, 0.120, 0.080), (-0.14, 0, 0), 0.030, 3, MATE, '#303135')


construir()
