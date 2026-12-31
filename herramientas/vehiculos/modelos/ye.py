"""Camioneta eléctrica: trompa cerrada con una línea de luz, techo de vidrio de punta a punta y cola de pato.

Medidas: 4,790 m de largo, 1,920 de ancho, 1,624 de alto; 2,890 entre ejes; llanta 255/45 R19.
Uso: blender -b --factory-startup -P herramientas/vehiculos/modelos/ye.py -- <salida.bmv> [--borrador]
"""
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from coche import BORRADOR, GOMA, Coche, Piel, clamp, contorno_2d, desgaste, filas, labio, mezcla, nervio, paso, pestana, pliegues, suma
from piel import curva_en_carta, junta
from rines import rueda
from salon import salon
from taller_blender import CAUCHO, DIRECCIONAL, FAROLA, MATE, METAL, PINTURA, PLASTICO, PROPIA, STOP, caja_bisel, tubo

L, W, EJES, R, R_ARCO = 4.790, 0.960, (0.860, 3.750), 0.356, 0.405
NEGRO, LUSTRE = '#1b1c1f', '#08090b'


def techo(z):
    return 1.630 - (0.300 * (2.45 - z) ** 2 if z < 2.45 else 0.128 * (z - 2.45) ** 2)


COLA = [(0.852, 0.176), (0.660, 0.064), (0.345, 0.014), (0.0, 0.0)]
FICHA = {
    'ancho': W, 'ejes': EJES, 'techo': techo, 'cierra_frente': 0.790, 'lomo': 0.008, 'hunde': 0.012, 'recta_cola': 0.62, 'desde_baul': 17,
    'z_lado': [0.385, 0.620, 0.860, 1.140, 1.400, 1.900, 2.450, 3.000, 3.380, 3.750, 4.310],
    'w_lado': [0.925, 0.968, 0.990, 0.994, 0.992, 0.988, 0.988, 0.992, 0.998, 1.000, 0.966],
    'capo': lambda x, z: 0.826 + 0.234 * clamp((z - 0.05) / 1.0) ** 0.74 - 0.020 * (x / 0.7) ** 2,
    'baul': lambda x, z: 1.164 + 0.10 * max(0.0, 4.66 - z) - 0.022 * (x / 0.7) ** 2,
    'plantas': {
        'bomper': ([(0.0, 0.0), (0.150, 0.004), (0.300, 0.016), (0.450, 0.042), (0.612, 0.102), (0.776, 0.214)], COLA),
        'cara': ([(0.0, 0.0), (0.150, 0.004), (0.300, 0.016), (0.450, 0.042), (0.610, 0.104), (0.774, 0.222)], COLA),
    },
    'bajas': [
        (0.900, 0.120, 0.205, 0.210, 0.215, 4.640, 0.285, 'bomper', 0.0), (0.945, 0.046, 0.218, 0.224, 0.230, 4.738, 0.300, 'bomper', 0.0),
        (0.974, 0.014, 0.290, 0.300, 0.305, 4.780, 0.390, 'bomper', 0.0), (0.990, 0.000, 0.450, 0.470, 0.485, 4.790, 0.550, 'bomper', 0.0),
        (0.999, 0.026, 0.748, 0.735, 0.760, 4.716, 0.950, 'bomper', 0.0), (0.998, 0.052, 0.772, 0.810, 0.880, 4.682, 0.986, 'cara', 0.0),
        (0.995, 0.056, 0.798, 0.850, 0.975, 4.672, 1.092, 'cara', 0.02)],
    'filo': [(0.0, 0.816, 0.044), (0.150, 0.817, 0.049), (0.300, 0.820, 0.062), (0.450, 0.827, 0.090), (0.612, 0.842, 0.156), (0.778, 0.866, 0.280),
             (0.878, 0.890, 0.440), (0.928, 0.926, 0.640), (0.947, 0.954, 0.880), (0.950, 0.974, 1.140), (0.948, 0.984, 1.400), (0.944, 0.996, 1.900),
             (0.944, 1.012, 2.450), (0.946, 1.032, 3.000), (0.948, 1.050, 3.380), (0.946, 1.074, 3.750), (0.902, 1.110, 4.290),
             (0.826, 1.136, 4.492), (0.644, 1.151, 4.628), (0.334, 1.160, 4.684), (0.0, 1.162, 4.698)],
    'base': [(0.0, 1.064, 1.020), (0.215, 1.063, 1.028), (0.430, 1.058, 1.052), (0.640, 1.048, 1.098), (0.712, 1.042, 1.124), (0.772, 1.034, 1.160),
             (0.806, 1.028, 1.192), (0.830, 1.024, 1.230), (0.850, 1.022, 1.274), (0.864, 1.022, 1.326), (0.874, 1.026, 1.390), (0.888, 1.036, 1.900),
             (0.892, 1.054, 2.450), (0.890, 1.080, 3.000), (0.882, 1.104, 3.380), (0.864, 1.136, 3.750), (0.812, 1.174, 4.185),
             (0.716, 1.180, 4.384), (0.540, 1.184, 4.490), (0.285, 1.186, 4.530), (0.0, 1.186, 4.540)],
    'altas': [(1.225, 1.190, 1.172, 4.285, 1.266, 0.846), (1.445, 1.325, 1.302, 4.035, 1.356, 0.806), (1.665, 1.440, 1.412, 3.768, 1.441, 0.758),
              (1.865, 1.525, 1.492, 3.492, 1.510, 0.708), (2.060, 1.584, 1.544, 3.215, 1.557, 0.650)],
    'z_tope': [2.305, 2.405, 2.530, 2.670, 2.800, 2.920, 3.040],
}


def arco_negro(ze, crece=0.046):
    return [(ze + math.cos(a) * (R_ARCO + crece), R + math.sin(a) * (R_ARCO + crece)) for a in [mezcla(-0.42, math.pi + 0.42, i / 40) for i in range(41)]]


def repisa_cola(p, n):
    """El bómper de atrás sale un par de centímetros por debajo del portón y coge la luz como un escalón blando."""
    x, y, z = p
    if z < EJES[1] + 0.3:
        return (0.0, 0.0, 0.0)
    k = 0.020 * paso(0.790, 0.705, y) * paso(0.440, 0.560, y) * paso(EJES[1] + 0.42, EJES[1] + 0.62, z)
    return (n[0] * k, 0.0, n[2] * k)


def manija_al_ras(c, z, y):
    """Paleta que duerme dentro de la puerta: solo se ven el contorno y la punta donde se empuja."""
    forma = lambda k: contorno_2d([(z - 0.108 - k, y - 0.011 - k, 0.010), (z + 0.050, y - 0.016 - k, 0.03), (z + 0.108 + k, y - 0.016 - k, 0.014), (z + 0.108 + k, y + 0.016 + k, 0.014), (z + 0.050, y + 0.016 + k, 0.03), (z - 0.108 - k, y + 0.011 + k, 0.010)], 4)
    c.panel(c.sobre, c.lado, forma(0.0035), MATE, '#08090a', sube=0.0012, paso_uv=0.03)
    c.panel(c.sobre, c.lado, forma(0.0), PROPIA, '#ffffff', sube=0.0032, paso_uv=0.03, canto=0.0016)


def construir():
    lata = desgaste(EJES, L, W, [(2.160, 0.905), (3.200, 0.935)], sol=0.10)
    c = Coche(Piel(filas(FICHA), *pliegues(capo=0.52, bomper=0.0, filo=0.46, repisa=0.52, cola_filo=0.55), nivel=2 if BORRADOR else 3,
                   relieve=suma(labio(EJES, R, R_ARCO, sale=0.016, techo=0.98, piso=0.28), nervio(0.835, 0.036, 1.05, 4.40, 0.012, 0.10, 0.16), nervio(0.400, 0.060, 1.36, 3.26, 0.026, 0.034, 0.150), repisa_cola)),
              EJES, R, R_ARCO, lata, radio_carta=0.84, cintura=1.160)
    lado, frente, atras, parab, luneta, encima = c.lado, c.frente, c.atras, c.parab, c.luneta, c.encima
    espejado = lambda pts: [(-a, b, r) for a, b, r in reversed(pts)]

    ceja = contorno_2d([(0.420, 0.776, 0.006), (0.620, 0.780, 0.10), (0.800, 0.798, 0.08), (1.010, 0.858, 0.006), (0.985, 0.868, 0.010), (0.800, 0.842, 0.08), (0.620, 0.813, 0.10), (0.420, 0.798, 0.006)], 5)
    faro = contorno_2d([(0.600, 0.666, 0.012), (0.690, 0.634, 0.040), (0.850, 0.6275, 0.040), (0.948, 0.644, 0.010), (0.948, 0.690, 0.010), (0.760, 0.690, 0.12), (0.600, 0.680, 0.008)], 5)
    branquia = contorno_2d([(0.836, 0.372, 0.014), (0.872, 0.372, 0.014), (0.930, 0.440, 0.040), (0.950, 0.560, 0.080), (0.950, 0.624, 0.006), (0.922, 0.618, 0.006), (0.916, 0.540, 0.060), (0.894, 0.450, 0.040)], 5)
    boca = contorno_2d([(-0.640, 0.282, 0.024), (0.0, 0.278, 0.3), (0.640, 0.282, 0.024), (0.540, 0.384, 0.030), (0.0, 0.388, 0.3), (-0.540, 0.384, 0.030)], 5)
    stop_q = contorno_2d([(0.470, 0.994, 0.010), (0.640, 1.000, 0.08), (0.790, 1.030, 0.05), (0.880, 1.078, 0.006), (0.700, 1.092, 0.08), (0.470, 1.090, 0.010)], 5)
    v_del = contorno_2d([(1.480, 1.050, 0.014), (2.292, 1.066, 0.018), (2.372, 1.482, 0.024), (2.170, 1.476, 0.14), (1.900, 1.392, 0.14), (1.660, 1.236, 0.080)], 6)
    v_tras = contorno_2d([(2.438, 1.070, 0.018), (3.300, 1.108, 0.020), (3.200, 1.424, 0.024), (2.900, 1.476, 0.14), (2.508, 1.490, 0.022)], 6)
    v_cuarto = contorno_2d([(3.372, 1.114, 0.018), (3.660, 1.152, 0.10), (3.846, 1.212, 0.020), (3.580, 1.334, 0.16), (3.274, 1.411, 0.018)], 6)
    v_parab = contorno_2d([(-0.735, 1.098, 0.030), (0.0, 1.094, 0.3), (0.735, 1.098, 0.030), (0.592, 1.482, 0.050), (0.0, 1.520, 0.3), (-0.592, 1.482, 0.050)], 6)
    v_techo = contorno_2d([(-0.545, 2.020, 0.050), (0.0, 1.990, 0.4), (0.545, 2.020, 0.050), (0.552, 2.860, 0.030), (0.0, 2.880, 0.4), (-0.552, 2.860, 0.030)], 6)
    v_lun = contorno_2d([(-0.550, 2.945, 0.030), (0.0, 2.960, 0.4), (0.550, 2.945, 0.030), (0.612, 3.560, 0.3), (0.655, 4.170, 0.080), (0.560, 4.316, 0.080), (0.0, 4.424, 0.5), (-0.560, 4.316, 0.080), (-0.655, 4.170, 0.080), (-0.612, 3.560, 0.3)], 6)

    # Lo negro: parales, filetes de las ruedas, estribos, labio de adelante, difusor y el techo alrededor de los vidrios.
    c.forro(lado, [contorno_2d([(2.278, 1.053, 0.0), (2.452, 1.057, 0.0), (2.520, 1.494, 0.0), (2.352, 1.490, 0.0)], 1), contorno_2d([(3.286, 1.097, 0.0), (3.388, 1.103, 0.0), (3.292, 1.420, 0.0), (3.186, 1.433, 0.0)], 1)], PLASTICO, '#0e0f11')
    c.forro(lado, [arco_negro(EJES[0]), arco_negro(EJES[1]), contorno_2d([(1.20, 0.14, 0.0), (3.42, 0.14, 0.0), (3.42, 0.300, 0.0), (1.20, 0.292, 0.0)], 1)], PLASTICO, NEGRO)
    c.forro(frente, [contorno_2d([(-1.32, 0.14, 0.0), (1.32, 0.14, 0.0), (1.32, 0.300, 0.0), (0.900, 0.288, 0.05), (0.0, 0.266, 0.4), (-0.900, 0.288, 0.05), (-1.32, 0.300, 0.0)], 4)], PLASTICO, NEGRO)
    c.forro(atras, [contorno_2d([(-1.32, 0.14, 0.0), (1.32, 0.14, 0.0), (1.32, 0.330, 0.0), (0.800, 0.352, 0.04), (0.640, 0.440, 0.06), (0.540, 0.590, 0.030), (0.0, 0.600, 0.4), (-0.540, 0.590, 0.030), (-0.640, 0.440, 0.06), (-0.800, 0.352, 0.04), (-1.32, 0.330, 0.0)], 5)], PLASTICO, NEGRO)
    c.forro(atras, [contorno_2d([(-0.462, 0.992, 0.010), (0.462, 0.992, 0.010), (0.462, 1.092, 0.010), (-0.462, 1.092, 0.010)], 3)], PINTURA, LUSTRE)
    c.forro(encima, [contorno_2d([(-0.590, 1.760, 0.02), (0.590, 1.760, 0.02), (0.585, 2.960, 0.3), (0.640, 3.560, 0.3), (0.690, 4.185, 0.10), (0.590, 4.354, 0.10), (0.0, 4.466, 0.5), (-0.590, 4.354, 0.10), (-0.690, 4.185, 0.10), (-0.640, 3.560, 0.3), (-0.585, 2.960, 0.3)], 5)], PINTURA, LUSTRE)
    c.paso_de_rueda(0.250)
    b = {k: c.hueco(carta, q) for k, carta, q in (('del', lado, v_del), ('tras', lado, v_tras), ('cuarto', lado, v_cuarto), ('parab', parab, v_parab), ('techo', encima, v_techo), ('lun', encima, v_lun),
                                                  ('ceja', frente, ceja), ('faro', frente, faro), ('branquia', frente, branquia), ('boca', frente, boca), ('stop', atras, stop_q))}
    c.cerrar_piel(arcos=(PLASTICO, NEGRO))

    # Tapa sobre los parales negros: son tan angostos que al aligerar la malla se pican.
    for q in ([(2.284, 1.058, 0.0), (2.448, 1.062, 0.0), (2.514, 1.488, 0.0), (2.358, 1.485, 0.0)], [(3.292, 1.102, 0.0), (3.382, 1.108, 0.0), (3.286, 1.414, 0.0), (3.192, 1.427, 0.0)]):
        c.panel(c.sobre, lado, contorno_2d(q, 1), PLASTICO, '#0e0f11', sube=0.0007)
    c.poner_vidrio(lado, v_del, b['del'], color='#10171a')
    c.poner_vidrio(lado, v_tras, b['tras'], color='#0b1012')
    c.poner_vidrio(lado, v_cuarto, b['cuarto'], color='#0b1012', serigrafia=0.014)
    c.poner_vidrio(parab, v_parab, b['parab'], False, '#12191c', 0.020, 0.034)
    c.poner_vidrio(encima, v_techo, b['techo'], False, '#0a0f12', 0.014, 0.040)
    c.poner_vidrio(encima, v_lun, b['lun'], False, '#0a0f12', 0.014, 0.044)
    c.tira(lado, [(1.474, 1.036), (1.900, 1.043), (2.336, 1.051)], 0.018, 0.0035, 0.006, CAUCHO, GOMA)
    c.tira(lado, [(2.350, 1.052), (2.900, 1.076), (3.368, 1.098), (3.660, 1.137), (3.850, 1.198)], 0.018, 0.0035, 0.006, CAUCHO, GOMA)
    c.panel(c.sobre, lado, contorno_2d([(1.394, 1.034, 0.010), (1.494, 1.040, 0.006), (1.664, 1.226, 0.012), (1.634, 1.228, 0.010)], 3), PLASTICO, '#121316', sube=0.0026, canto=0.002)

    # Juntas: puertas, capó, bómperes y el portón que sube con todo y vidrio.
    c.junta(lado, [(1.378, 0.292), (1.350, 0.440), (1.338, 0.640), (1.344, 0.850), (1.366, 0.976), (1.424, 1.030), (1.600, 1.222), (1.850, 1.412), (2.110, 1.498), (2.250, 1.507), (2.396, 1.511)])
    c.junta(lado, [(2.342, 0.292), (2.334, 0.600), (2.334, 0.900), (2.349, 1.048)])
    junta(c.sobre, curva_en_carta(lado, [(2.349, 1.048), (2.392, 1.310), (2.417, 1.492)]), '#0e0f11', fin=PLASTICO)
    c.junta(lado, [(2.396, 1.511), (2.900, 1.500), (3.180, 1.456), (3.262, 1.420)])
    junta(c.sobre, curva_en_carta(lado, [(3.262, 1.420), (3.316, 1.260), (3.372, 1.096)]), '#0e0f11', fin=PLASTICO)
    c.junta(lado, [(3.372, 1.096), (3.412, 0.960), (3.404, 0.850), (3.330, 0.735), (3.262, 0.610), (3.240, 0.460), (3.236, 0.296)])
    c.junta3([(0.560, 0.840, 0.130), (0.592, 0.890, 0.300), (0.622, 0.955, 0.560), (0.650, 1.010, 0.820), (0.672, 1.042, 1.040)])
    c.junta(frente, [(1.012, 0.858), (1.060, 0.812), (c.s_arco(0.735, True) - 0.055, 0.752)])
    c.junta3([luneta.punto(*q)[0] for q in ((0.0, 0.622), (0.300, 0.620), (0.470, 0.622), (0.536, 0.664), (0.556, 0.800), (0.562, 0.970))])
    c.junta(atras, [(0.428, 0.752), (0.600, 0.750), (0.780, 0.738), (c.s_arco(0.700, False) - 0.068, 0.716)])
    c.junta(encima, [(0.694, 4.520), (0.732, 4.400), (0.742, 4.230), (0.722, 3.940), (0.686, 3.560), (0.640, 3.160), (0.606, 2.930)])
    c.junta(encima, [(0.606, 2.930), (0.300, 2.918), (0.0, 2.914)])

    # Cara cerrada: la línea de luz bajo el capó, los faros escondidos más abajo y las branquias que peinan el aire.
    c.farola(ceja, b['ceja'], [], hondo=0.020, fondo='#30343a')
    c.tira(frente, [(0.432, 0.7875), (0.620, 0.7965), (0.800, 0.8210), (0.930, 0.8450)], 0.0110, 0.0015, 0.006, FAROLA, '#f6f9fb', hundir=0.012, malla=c.adorno)
    c.tira(frente, [(0.700, 0.7930), (0.820, 0.8080), (0.950, 0.8395)], 0.0050, 0.0010, 0.005, DIRECCIONAL, '#d9a054', hundir=0.013, malla=c.adorno)
    c.tira(frente, [(-0.416, 0.7860), (-0.200, 0.7835), (0.0, 0.7825), (0.200, 0.7835), (0.416, 0.7860)], 0.0095, 0.0016, 0.006, FAROLA, '#f1f5f8', espejo=False, tramo=0.02, malla=c.adorno)
    c.farola(faro, b['faro'], [(0.712, 0.661, 0.023, 0.020, 'baja'), (0.790, 0.660, 0.023, 0.020, 'baja'), (0.872, 0.661, 0.021, 0.018, 'alta')], hondo=0.030, fondo='#1c1e21')
    c.rejilla(branquia, b['branquia'], (), (), 0.060, espejo=True)
    c.rejilla(boca, b['boca'], (0.302, 0.322, 0.342, 0.362), (-0.36, -0.12, 0.12, 0.36), 0.060, empaque=True, alto_lama=0.0065)
    p, _ = frente.punto(0.0, 0.392)
    caja_bisel(c.adorno, (0.0, 0.396, p[2] - 0.002), (0.040, 0.018, 0.014), (0, 0, 0), 0.006, 3, PLASTICO, '#0c0d0f')
    c.placa(0.512)

    # Cola: una regla de luz roja metida bajo la cola de pato y un difusor negro que carga la placa.
    c.stop(stop_q, b['stop'], [(0.980, 1.120, 'freno')], plato_r=0.0)
    c.tira(atras, [(0.486, 1.0720), (0.640, 1.0740), (0.840, 1.0740)], 0.0085, 0.0015, 0.005, STOP, '#e0241a', hundir=0.008, malla=c.adorno)
    c.tira(atras, [(0.486, 1.0080), (0.640, 1.0150), (0.770, 1.0370)], 0.0110, 0.0015, 0.005, DIRECCIONAL, '#a5563a', hundir=0.008, malla=c.adorno)
    c.tira(atras, [(-0.466, 1.0780), (-0.200, 1.0800), (0.0, 1.0805), (0.200, 1.0800), (0.466, 1.0780)], 0.0140, 0.0020, 0.006, STOP, '#c81812', espejo=False, malla=c.adorno)
    c.tira(atras, [(-0.462, 1.0040), (0.0, 1.0060), (0.462, 1.0040)], 0.0050, 0.0015, 0.004, STOP, '#4a0d0a', espejo=False, malla=c.adorno)
    c.tercer_stop(1.500, 0.22, inclina=-0.30, dentro=0.150)
    c.tira(atras, [(0.350, 0.5640), (0.420, 0.5640), (0.500, 0.5590)], 0.015, 0.003, 0.004, STOP, '#8f120c')
    c.panel(c.sobre, atras, contorno_2d([(-0.560, 0.252, 0.014), (0.560, 0.252, 0.014), (0.500, 0.306, 0.020), (0.300, 0.330, 0.030), (0.0, 0.334, 0.3), (-0.300, 0.330, 0.030), (-0.500, 0.306, 0.020)], 4), PLASTICO, '#2c2e33', sube=0.012, canto=0.006, espejo=False)
    c.placa(0.462, True)

    # Costado: manijas al ras, la cámara del guardabarro y los espejos.
    for z, y in ((2.160, 0.905), (3.210, 0.936)):
        manija_al_ras(c, z, y)
    c.panel(c.sobre, lado, contorno_2d([(1.168, 0.842, 0.004), (1.276, 0.812, 0.008), (1.296, 0.846, 0.008)], 4), PLASTICO, '#101114', sube=0.0040, canto=0.003)
    c.tira(lado, [(1.190, 0.8405), (1.284, 0.8450)], 0.004, 0.0060, 0.004, DIRECCIONAL, '#d9a054')
    c.espejos(1.572, 1.036, (0.168, 0.118, 0.100), color='lata')
    c.cuello(1.083, 1.060, 0.19, 0.705, ancho=0.042)
    c.plumilla(parab, -0.62, 0.04, 1.106, 1.150)
    c.plumilla(parab, 0.06, 0.62, 1.100, 1.144)
    c.bajos(0.208, W, guarda=False, escape=None)

    salon(c, kx=1.22, y0=0.135, z0=0.020, kz=1.175, retrovisor=(1.398, 1.800), tela='#d6d1c6', borde_tela='#c3beb2', banca=(-0.075, -0.085), pantalla=True,
          parales=[([(1.430, 1.040), (1.640, 1.236), (1.880, 1.402), (2.140, 1.488)], 0.024, '#a5a199'), ([(2.340, 0.600), (2.348, 1.060), (2.392, 1.310), (2.418, 1.490)], 0.034, '#8f8b83'),
                   ([(3.380, 1.110), (3.322, 1.270), (3.250, 1.430)], 0.034, '#8f8b83'), ([(2.140, 1.488), (2.500, 1.498), (2.900, 1.486), (3.240, 1.428), (3.560, 1.340), (3.860, 1.226)], 0.026, '#a5a199')])
    c.exportar('ye', rueda(R, 0.255, 0.2415, 'aleacion', color='#aeb3b8', borrador=BORRADOR, aspas=5, grueso=0.044, centro=0.27, ye=True, tuerce=0.20, tapa='#1a1b1e'))


construir()
