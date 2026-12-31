"""Hyundai Atos Prime (2004–2008) de taxi: el "zapatico".

Ficha técnica: 3,565 m de largo, 1,525 de ancho, 1,570 de alto; 2,380 entre ejes; llanta 155/70 R13.
Uso: blender -b --factory-startup -P herramientas/vehiculos/modelos/zapatico.py -- <salida.bmv> [--borrador]
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from coche import BORRADOR, Coche, Piel, clamp, contorno_2d, desgaste, filas, labio, mezcla, paso, pliegues
from rines import rueda
from salon import salon
from taller_blender import DIRECCIONAL, METAL, PLASTICO, PROPIA, caja_bisel, exportar_binario, torno

L, W, EJES, R, R_ARCO = 3.565, 0.7625, (0.680, 3.060), 0.274, 0.316


def techo(z):
    """Lomo del techo: sube suave desde el parabrisas y cae apenas hacia la cola."""
    return 1.570 - (0.032 * ((2.15 - z) / 0.60) ** 2 if z < 2.15 else 0.046 * ((z - 2.15) / 0.94) ** 2)


COLA = [(0.655, 0.098), (0.500, 0.030), (0.265, 0.007), (0.0, 0.0)]
FICHA = {
    'ancho': W, 'ejes': EJES, 'techo': techo, 'cierra_frente': 0.792,
    'z_lado': [0.300, 0.460, 0.680, 0.900, 1.080, 1.500, 2.000, 2.500, 2.800, 3.060, 3.290],
    'w_lado': [0.938, 0.976, 0.992, 0.997, 1.000, 1.000, 1.000, 0.998, 0.994, 0.986, 0.955],
    'capo': lambda x, z: 0.735 + 0.232 * clamp((z - 0.10) / 0.85) ** 0.80 - 0.012 * (x / 0.6) ** 2,
    # La columna 3 es el pliegue que baja del paral por el capó y sigue por el bómper: le da la cara al zapatico.
    'plantas': {
        'bomper': ([(0.0, 0.0), (0.120, 0.003), (0.240, 0.007), (0.345, 0.009), (0.462, 0.050), (0.612, 0.136)], COLA),
        'cara': ([(0.0, 0.0), (0.115, 0.006), (0.225, 0.017), (0.330, 0.026), (0.440, 0.088), (0.600, 0.180)], COLA),
    },
    # Medio ancho, z y altura adelante, altura al costado (adelante y atrás), z y altura atrás, planta y cuánto corre la esquina.
    'bajas': [
        (0.880, 0.120, 0.222, 0.212, 0.212, 3.470, 0.225, 'bomper', 0.0), (0.935, 0.048, 0.226, 0.224, 0.224, 3.522, 0.232, 'bomper', 0.0),
        (0.970, 0.014, 0.292, 0.300, 0.300, 3.552, 0.300, 'bomper', 0.0), (0.986, 0.000, 0.430, 0.450, 0.455, 3.565, 0.440, 'bomper', 0.0),
        (0.992, 0.010, 0.545, 0.575, 0.590, 3.556, 0.552, 'bomper', 0.0), (0.993, 0.048, 0.602, 0.655, 0.690, 3.497, 0.600, 'cara', 0.02),
        (0.992, 0.068, 0.664, 0.745, 0.800, 3.478, 0.745, 'cara', 0.05)],
    # Filo del capó adelante, línea de carácter al costado.
    'filo': [(0.0, 0.736, 0.098), (0.112, 0.738, 0.103), (0.215, 0.742, 0.115), (0.324, 0.756, 0.132), (0.430, 0.752, 0.182), (0.600, 0.778, 0.272),
             (0.692, 0.804, 0.372), (0.738, 0.828, 0.505), (0.750, 0.848, 0.690), (0.753, 0.862, 0.900), (0.754, 0.872, 1.080), (0.754, 0.882, 1.500),
             (0.754, 0.892, 2.000), (0.752, 0.902, 2.500), (0.748, 0.908, 2.800), (0.740, 0.910, 3.060), (0.712, 0.910, 3.285),
             (0.640, 0.908, 3.372), (0.490, 0.906, 3.432), (0.258, 0.904, 3.452), (0.0, 0.904, 3.458)],
    # Base de los vidrios: parabrisas, ventanas y luneta.
    'base': [(0.0, 0.966, 0.945), (0.172, 0.966, 0.950), (0.342, 0.967, 0.964), (0.508, 0.972, 0.992), (0.558, 0.970, 1.006), (0.604, 0.975, 1.026),
             (0.628, 0.978, 1.044), (0.646, 0.981, 1.064), (0.660, 0.984, 1.088), (0.671, 0.986, 1.115), (0.680, 0.987, 1.150), (0.690, 0.992, 1.500),
             (0.692, 1.000, 2.000), (0.688, 1.008, 2.500), (0.678, 1.012, 2.800), (0.662, 1.014, 3.030), (0.634, 1.014, 3.230),
             (0.572, 1.012, 3.335), (0.440, 1.010, 3.388), (0.232, 1.008, 3.408), (0.0, 1.008, 3.413)],
    # z y altura adelante, altura al costado, z y altura atrás, medio ancho.
    'altas': [(1.082, 1.102, 1.105, 3.352, 1.120, 0.664), (1.232, 1.245, 1.248, 3.283, 1.248, 0.634), (1.392, 1.388, 1.386, 3.207, 1.374, 0.597),
              (1.512, 1.482, 1.472, 3.142, 1.466, 0.565), (1.590, 1.527, 1.515, 3.070, 1.508, 0.522)],
    'z_tope': [1.690, 1.850, 2.080, 2.400, 2.650, 2.830, 2.960],
}


def construir():
    lata = desgaste(EJES, L, W, [(1.905, 0.842), (2.790, 0.858)])
    c = Coche(Piel(filas(FICHA), *pliegues(), nivel=2 if BORRADOR else 3, relieve=labio(EJES, R, R_ARCO)), EJES, R, R_ARCO, lata, eje_frente=0.62, eje_atras=2.98)
    lado, frente, atras, parab, luneta, encima = c.lado, c.frente, c.atras, c.parab, c.luneta, c.encima

    farola = contorno_2d([(0.462, 0.616, 0.022), (0.720, 0.646, 0.05), (0.905, 0.712, 0.034), (0.925, 0.790, 0.022), (0.740, 0.764, 0.08), (0.560, 0.744, 0.05), (0.408, 0.733, 0.016)])
    parrilla = contorno_2d([(-0.262, 0.622, 0.030), (0.0, 0.616, 0.2), (0.262, 0.622, 0.030), (0.366, 0.722, 0.014), (0.0, 0.713, 0.2), (-0.366, 0.722, 0.014)])
    boca = contorno_2d([(-0.600, 0.272, 0.03), (0.0, 0.262, 0.2), (0.600, 0.272, 0.03), (0.700, 0.368, 0.03), (0.40, 0.362, 0.03), (0.0, 0.358, 0.1), (-0.40, 0.362, 0.03), (-0.700, 0.368, 0.03)], 4)
    stop = contorno_2d([(0.606, 0.628, 0.018), (0.785, 0.624, 0.030), (0.850, 0.690, 0.040), (0.826, 0.880, 0.05), (0.752, 0.978, 0.030), (0.652, 0.966, 0.020)])
    nicho = contorno_2d([(-0.215, 0.672, 0.016), (0.215, 0.672, 0.016), (0.240, 0.862, 0.018), (-0.240, 0.862, 0.018)], 4)
    v_del = contorno_2d([(1.300, 1.012, 0.020), (1.958, 1.020, 0.022), (1.985, 1.442, 0.030), (1.720, 1.436, 0.06), (1.545, 1.310, 0.05)])
    v_tras = contorno_2d([(2.062, 1.022, 0.022), (2.848, 1.034, 0.040), (2.770, 1.300, 0.08), (2.610, 1.428, 0.06), (2.085, 1.443, 0.026)])
    v_parab = contorno_2d([(-0.556, 0.998, 0.030), (0.0, 0.984, 0.3), (0.556, 0.998, 0.030), (0.448, 1.456, 0.040), (0.0, 1.474, 0.3), (-0.448, 1.456, 0.040)], 6)
    v_lun = contorno_2d([(-0.520, 1.034, 0.036), (0.0, 1.028, 0.3), (0.520, 1.034, 0.036), (0.448, 1.420, 0.045), (0.0, 1.432, 0.3), (-0.448, 1.420, 0.045)], 6)

    c.paso_de_rueda(0.222)
    b = {k: c.hueco(carta, q) for k, carta, q in (('del', lado, v_del), ('tras', lado, v_tras), ('parab', parab, v_parab), ('lun', luneta, v_lun), ('farola', frente, farola),
                                                  ('parrilla', frente, parrilla), ('boca', frente, boca), ('stop', atras, stop), ('nicho', luneta, nicho))}
    c.cerrar_piel()

    def color_parab(x, y, z, nx, ny, nz):
        k = paso(1.365, 1.448, y)
        return (mezcla(0.07, 0.04, k), mezcla(0.10, 0.28, k), mezcla(0.11, 0.14, k))

    c.poner_vidrio(lado, v_del, b['del'])
    c.poner_vidrio(lado, v_tras, b['tras'])
    c.poner_vidrio(parab, v_parab, b['parab'], False, color_parab, 0.022, 0.034)
    c.poner_vidrio(luneta, v_lun, b['lun'], False, cinta=0.020, serigrafia=0.026)
    c.tira(lado, [(1.285, 1.006), (1.628, 1.010), (1.972, 1.014)], 0.020, 0.005, 0.006)
    c.tira(lado, [(2.050, 1.016), (2.453, 1.022), (2.856, 1.028)], 0.020, 0.005, 0.006)
    c.tira(lado, [(2.640, 1.026), (2.632, 1.22), (2.618, 1.424)], 0.018, 0.004, 0.012)
    c.panel(c.sobre, lado, contorno_2d([(1.190, 1.006, 0.010), (1.292, 1.008, 0.006), (1.500, 1.268, 0.012), (1.478, 1.272, 0.010)], 3), PLASTICO, '#17181b', sube=0.0026, canto=0.002)

    # Juntas: puertas, capó, bómperes, portón y tapa de la gasolina.
    c.junta(lado, [(1.030, 0.292), (1.024, 0.520), (1.030, 0.760), (1.046, 0.930), (1.120, 1.010), (1.290, 1.150), (1.470, 1.310), (1.640, 1.435), (1.800, 1.484), (2.018, 1.490)])
    c.junta(lado, [(2.022, 0.296), (2.022, 0.70), (2.024, 1.10), (2.018, 1.490)])
    c.junta(lado, [(2.018, 1.490), (2.330, 1.488), (2.560, 1.474), (2.720, 1.402), (2.850, 1.240), (2.922, 1.060), (2.930, 0.930), (2.880, 0.790), (2.795, 0.680), (2.722, 0.540), (2.698, 0.420), (2.690, 0.300)])
    c.junta(lado, [(1.030, 0.292), (1.50, 0.292), (2.10, 0.296), (2.690, 0.300)])
    c.junta3([(0.0, 0.740, 0.100), (0.215, 0.746, 0.117), (0.330, 0.756, 0.142), (0.470, 0.766, 0.200), (0.585, 0.786, 0.274), (0.655, 0.820, 0.372), (0.676, 0.865, 0.520),
              (0.672, 0.915, 0.720), (0.648, 0.956, 0.930), (0.600, 0.974, 1.010)])
    c.junta(frente, [(0.905, 0.706), (0.960, 0.640), (c.s_arco(0.590, True) - 0.02, 0.588)])
    c.junta(frente, [(0.268, 0.618), (0.360, 0.610), (0.462, 0.612)])
    c.junta3([luneta.punto(*q)[0] for q in ((0.0, 0.612), (0.20, 0.612), (0.380, 0.613))]
             + [atras.punto(*q)[0] for q in ((0.560, 0.616), (0.588, 0.650), (0.594, 0.780), (0.622, 0.920), (0.640, 0.978), (0.688, 1.008))]
             + [luneta.punto(*q)[0] for q in ((0.570, 1.080), (0.540, 1.250), (0.498, 1.410), (0.440, 1.478), (0.30, 1.490), (0.0, 1.494))])
    c.junta(atras, [(0.560, 0.614), (0.780, 0.606), (0.900, 0.606), (c.s_arco(0.600, False) - 0.02, 0.602)])
    c.tapa(lado, contorno_2d([(3.130, 0.735, 0.03), (3.255, 0.735, 0.03), (3.250, 0.860, 0.03), (3.128, 0.860, 0.03)]))

    # Farolas de cristal claro: baja redonda adentro y direccional en la punta.
    c.farola(farola, b['farola'], [(0.626, 0.697, 0.049, 0.046, 'baja'), (0.834, 0.726, 0.034, 0.022, 'dir')], divisores=[((0.744, 0.654), (0.764, 0.762))])
    c.rejilla(parrilla, b['parrilla'], (0.640, 0.658, 0.676, 0.694), [mezcla(-0.30, 0.30, i / 10) for i in range(11)], filete=(0.009, 0.0035))
    c.rejilla(boca, b['boca'], (), (), 0.055, empaque=True)
    for y in (0.286, 0.306, 0.326, 0.346):
        c.tira(frente, [(-0.455, y), (0.0, y), (0.455, y)], 0.008, 0.004, 0.016, color='#1b1c20', espejo=False, hundir=0.022)
    c.tira(frente, [(0.470, 0.268), (0.470, 0.317), (0.470, 0.366)], 0.016, 0.004, 0.040, color='#1a1b1f', hundir=0.008)
    c.exploradora(0.565, 0.320)
    c.stop(stop, b['stop'], [(0.610, 0.708, 'reflejo'), (0.712, 0.782, 'reversa'), (0.786, 0.858, 'dir'), (0.862, 0.985, 'freno')])
    c.tercer_stop(1.462)

    # Boceles negros y faldón.
    c.bocel(frente, [(0.520, 0.512), (0.70, 0.516), (0.86, 0.522), (c.s_arco(0.525, True) - 0.03, 0.526)])
    sb = c.s_arco(0.510, False) - 0.03
    c.bocel(atras, [(-sb, 0.508), (-0.5, 0.504), (0.0, 0.502), (0.5, 0.504), (sb, 0.508)], espejo=False)
    c.bocel(lado, [(1.046, 0.520), (1.526, 0.526), (2.006, 0.532)], 0.042)
    c.bocel(lado, [(2.040, 0.520), (2.370, 0.526), (2.700, 0.532)], 0.042)
    c.tira(frente, [(-0.80, 0.232), (-0.4, 0.232), (0.0, 0.230), (0.4, 0.232), (0.80, 0.232)], 0.026, 0.004, 0.030, espejo=False)

    # Portón: nicho de la placa y manija.
    from piel import pestana
    pestana(c.opaca, b['nicho'], 0.022, PROPIA, lata, espejo=False)
    c.panel(c.opaca, luneta, nicho, PROPIA, lata, sube=-0.022, espejo=False)
    z = luneta.punto(0.0, 0.884)[0][2]
    caja_bisel(c.opaca, (0.0, 0.880, z + 0.008), (0.46, 0.034, 0.034), (0.08, 0, 0), 0.007, 2, PLASTICO, '#16171a')
    torno(c.adorno, [(0.001, 0.0), (0.009, 0.0), (0.009, 0.008), (0.007, 0.009), (0.001, 0.009)], (0.165, 0.880, z + 0.022), eje='z', lados=12, fin=METAL, color='#8f9397')

    # Techo, cuello del capó y plumillas.
    c.tira(encima, [(0.470, 1.600), (0.502, 1.740), (0.522, 2.050), (0.520, 2.450), (0.502, 2.800), (0.470, 3.040)], 0.013, 0.0032, 0.006)
    c.antena(-0.40, 1.640)
    c.cuello(0.978, 0.955, 0.16, 0.560)
    c.plumilla(parab, -0.45, 0.02, 1.000, 1.056)
    c.plumilla(parab, 0.03, 0.48, 0.992, 1.050)
    c.plumilla(luneta, 0.0, -0.34, 1.030, 1.056)

    c.manija(1.905, 0.842, chapa=True)
    c.manija(2.790, 0.858)
    c.espejos(1.285, 1.052)
    p, _ = lado.punto(0.930, 0.735)
    caja_bisel(c.adorno, (p[0] + 0.001, p[1], p[2]), (0.010, 0.022, 0.044), (0, 0, 0), 0.004, 2, DIRECCIONAL, '#e0861c', espejo=True)
    c.bajos(0.220, W)

    # Placa pública en trompa, cola, puertas y techo.
    c.placa(0.452, que='placa')
    c.placa(0.765, True, que='placa', sale=-0.022)
    c.calcomania(lambda z, y: c.g.lado(z, y, 1.0), 2.64, 2.16, 0.612, 0.812, 0.010, 7, 5)
    c.calcomania(lambda z, y: c.g.lado(z, y, -1.0), 2.16, 2.64, 0.612, 0.812, 0.010, 7, 5)
    c.calcomania(encima.punto, -0.34, 0.34, 2.44, 2.12, 0.014, 9, 6)

    salon(c, taxi=True, tela='#4a4842', borde_tela='#2f2e2d', techo=(0.455, 1.690, 2.960), retrovisor=(1.372, 1.510),
          parales=[([(1.130, 1.000), (1.330, 1.180), (1.520, 1.340), (1.700, 1.460)], 0.022, '#66635d'), ([(2.020, 0.460), (2.020, 0.980), (2.018, 1.250), (2.016, 1.470)], 0.030, '#45464a'),
                   ([(2.985, 1.060), (2.940, 1.210), (2.860, 1.390)], 0.040, '#66635d')])
    c.exportar('zapatico', rueda(R, 0.155, 0.172, 'lamina', borrador=BORRADOR))


construir()
