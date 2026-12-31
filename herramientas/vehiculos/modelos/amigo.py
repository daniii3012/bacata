"""El "amigo fiel": el cuatro de lámina, del corte del Renault 4 colombiano de los ochenta.

Trompa corta con la parrilla enmarcada y las farolas adentro, capó de lomo, techo con canaleta, tres ventanas por lado y
portón con las bisagras a la vista. Medidas del real: 3,668 m de largo, 1,485 de ancho, 1,550 de alto; 2,425 entre ejes;
llanta 145 R13.
Uso: blender -b --factory-startup -P herramientas/vehiculos/modelos/amigo.py -- <salida.bmv> [--borrador]
"""
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from coche import BORRADOR, Coche, Piel, bombillo, clamp, contorno_2d, desgaste, filas, labio, mezcla, nervio, paso, plato, pliegues, suma
from piel import curva_en_piel, marco
from rines import rueda
from salon import salon
from taller_blender import (
    CAUCHO, DIRECCIONAL, FAROLA, LENTE, MATE, METAL, PLASTICO, PROPIA, STOP, caja_bisel, cordon, malla_cuadricula, perfil_cinta, torno, tubo,
)

L, W, EJES, R, R_ARCO = 3.668, 0.7425, (0.660, 3.085), 0.290, 0.335
ACERO = '#b4b8ba'


def techo(z):
    return 1.530 - (0.074 * ((2.25 - z) / 0.73) ** 2.3 if z < 2.25 else 0.080 * ((z - 2.25) / 0.99) ** 2.4)


COLA = [(0.640, 0.090), (0.490, 0.028), (0.255, 0.006), (0.0, 0.0)]
FICHA = {
    'ancho': W, 'ejes': EJES, 'techo': techo, 'cierra_frente': 0.830, 'lomo': 0.010, 'hunde': 0.028, 'pliegue': 4, 'hombro': 1.5, 'vuela': (0.085, 0.075),
    'z_lado': [0.285, 0.460, 0.660, 0.860, 1.030, 1.430, 1.950, 2.450, 2.760, 3.085, 3.330],
    'w_lado': [0.945, 0.972, 0.985, 0.992, 0.996, 1.000, 1.000, 1.000, 0.998, 0.985, 0.955],
    'capo': lambda x, z: 0.838 + 0.160 * clamp((z - 0.15) / 0.86) ** 0.78 - 0.026 * (x / 0.6) ** 2,
    'plantas': {
        'bomper': ([(0.0, 0.0), (0.140, 0.002), (0.280, 0.007), (0.420, 0.018), (0.545, 0.042), (0.650, 0.100)], COLA),
        'cara': ([(0.0, 0.0), (0.140, 0.002), (0.280, 0.007), (0.420, 0.018), (0.545, 0.044), (0.646, 0.108)], COLA),
    },
    'bajas': [
        (0.930, 0.190, 0.330, 0.290, 0.290, 3.470, 0.370, 'bomper', 0.0), (0.958, 0.150, 0.338, 0.300, 0.300, 3.512, 0.378, 'bomper', 0.0),
        (0.978, 0.130, 0.420, 0.385, 0.385, 3.546, 0.450, 'bomper', 0.0), (0.992, 0.122, 0.530, 0.515, 0.515, 3.562, 0.560, 'bomper', 0.0),
        (1.000, 0.118, 0.640, 0.640, 0.640, 3.560, 0.660, 'bomper', 0.0), (0.998, 0.122, 0.730, 0.750, 0.755, 3.542, 0.760, 'cara', 0.0),
        (0.990, 0.133, 0.800, 0.832, 0.850, 3.520, 0.860, 'cara', 0.0)],
    'filo': [(0.0, 0.838, 0.156), (0.140, 0.838, 0.158), (0.280, 0.837, 0.164), (0.420, 0.834, 0.177), (0.542, 0.830, 0.206), (0.640, 0.830, 0.275),
             (0.690, 0.846, 0.370), (0.710, 0.864, 0.500), (0.718, 0.884, 0.660), (0.723, 0.906, 0.860), (0.726, 0.926, 1.030), (0.728, 0.944, 1.430),
             (0.728, 0.950, 1.950), (0.726, 0.950, 2.450), (0.723, 0.948, 2.760), (0.713, 0.945, 3.070), (0.688, 0.942, 3.310),
             (0.616, 0.940, 3.420), (0.472, 0.938, 3.474), (0.250, 0.936, 3.492), (0.0, 0.936, 3.497)],
    'base': [(0.0, 0.997, 1.040), (0.180, 0.997, 1.044), (0.360, 0.997, 1.056), (0.500, 0.998, 1.080), (0.558, 0.999, 1.098), (0.602, 1.000, 1.120),
             (0.624, 1.001, 1.140), (0.639, 1.002, 1.160), (0.650, 1.003, 1.184), (0.659, 1.004, 1.212), (0.665, 1.005, 1.250), (0.675, 1.008, 1.500),
             (0.679, 1.010, 1.950), (0.675, 1.010, 2.450), (0.665, 1.008, 2.760), (0.651, 1.006, 3.020), (0.625, 1.004, 3.230),
             (0.553, 1.002, 3.358), (0.424, 1.000, 3.412), (0.226, 0.999, 3.434), (0.0, 0.999, 3.440)],
    'altas': [(1.115, 1.072, 1.074, 3.426, 1.075, 0.660), (1.245, 1.200, 1.202, 3.378, 1.200, 0.641), (1.375, 1.325, 1.324, 3.322, 1.322, 0.620),
              (1.458, 1.398, 1.392, 3.284, 1.392, 0.603), (1.520, 1.438, 1.430, 3.240, 1.428, 0.578)],
    'z_tope': [1.660, 1.800, 2.030, 2.340, 2.620, 2.860, 3.060],
}


def estampado(p, n):
    """Dos costillas en el capó y tres canales a lo largo del techo."""
    x, y, z = p
    if n[1] < 0.75:
        return (0.0, 0.0, 0.0)
    if y > 1.40:
        k = max(paso(0.045, 0.0, abs(abs(x) - q)) for q in (0.0, 0.215, 0.430)) * paso(1.62, 1.85, z) * paso(3.16, 2.95, z)
        return (0.0, 0.0045 * k, 0.0)
    if z < 1.02:
        k = paso(0.050, 0.0, abs(abs(x) - mezcla(0.235, 0.330, (z - 0.15) / 0.85))) * paso(0.20, 0.42, z) * paso(1.00, 0.86, z)
        return (0.0, 0.0075 * k, 0.0)
    return (0.0, 0.0, 0.0)


def porton(p, n):
    """Cuna hundida donde va la placa de atrás."""
    x, y, z = p
    if n[2] < 0.6 or z < 3.2 or not 0.5 < y < 0.9:
        return (0.0, 0.0, 0.0)
    return (0.0, 0.0, -0.010 * paso(0.330, 0.285, abs(x)) * paso(0.545, 0.590, y) * paso(0.868, 0.823, y))


def bomper(c, y, z, sentido):
    """Bómper de lámina en una sola pieza, con dos topes de caucho y sus soportes. `sentido`: -1 adelante, 1 atrás."""
    puntos, normales = [], []
    for i in range(49):
        x = mezcla(-0.735, 0.735, i / 48)
        a = abs(x)
        atras_ = 0.030 * (a / 0.60) ** 2 + 0.150 * clamp((a - 0.56) / 0.175) ** 2.2
        pend = 0.060 * a / 0.36 + (0.150 * 2.2 / 0.175 * clamp((a - 0.56) / 0.175) ** 1.2 if a > 0.56 else 0.0)
        largo = math.hypot(pend, 1.0)
        puntos.append((x, y, z - sentido * atras_))
        normales.append((math.copysign(pend / largo, x), 0.0, sentido / largo))
    # Lámina abombada con un filo arriba y otro abajo.
    perfil = [(-0.052, -0.012), (0.052, -0.012), (0.053, 0.004), (0.047, 0.014), (0.037, 0.016), (0.030, 0.010), (0.018, 0.017), (0.0, 0.020), (-0.018, 0.017), (-0.030, 0.010), (-0.037, 0.016), (-0.047, 0.014), (-0.053, 0.004)]
    cordon(c.adorno, puntos, normales, perfil, METAL, ACERO, cerrado=False, espejo=False)
    caja_bisel(c.sobre, (0.345, y + 0.004, z + sentido * 0.012), (0.044, 0.150, 0.052), (0, 0, 0), 0.016, 4, CAUCHO, '#1a1b1d', espejo=True)
    caja_bisel(c.opaca, (0.345, y, z - sentido * 0.070), (0.050, 0.050, 0.130), (0, 0, 0), 0.006, 1, PLASTICO, '#17181a', espejo=True)


def huevo(c, s0, y0, ds, dy):
    """Stop ovalado que sale de la lata: ámbar abajo, rojo arriba, sobre su base de caucho."""
    def ev(u, v, h):
        p, n = c.atras.punto(s0 + ds * u, y0 + dy * v)
        return tuple(p[k] + n[k] * h for k in range(3))

    def tapa(v0, v1, fin, tono, filas_):
        g = [[ev(u * math.sqrt(max(0.0, 1.0 - v * v)), v, 0.004 + 0.034 * math.sqrt(max(0.0, 1.0 - v * v)) * math.sqrt(max(0.0, 1.0 - u ** 4)))
              for u in [mezcla(-1.0, 1.0, k / 12) for k in range(13)]] for v in [math.sin(mezcla(math.asin(v0), math.asin(v1), i / filas_)) for i in range(filas_ + 1)]]
        nor = []
        for i, fila in enumerate(g):
            linea = []
            for k in range(len(fila)):
                a, b = fila[max(0, k - 1)], fila[min(12, k + 1)]
                d, e = g[max(0, i - 1)][k], g[min(filas_, i + 1)][k]
                t, w = [b[q] - a[q] for q in range(3)], [e[q] - d[q] for q in range(3)]
                m = [t[1] * w[2] - t[2] * w[1], t[2] * w[0] - t[0] * w[2], t[0] * w[1] - t[1] * w[0]]
                l = math.sqrt(sum(q * q for q in m))
                base = c.atras.punto(s0, y0)[1]
                if l < 1e-9:
                    m, l = list(base), 1.0
                elif sum(m[q] * base[q] for q in range(3)) < 0:
                    l = -l
                linea.append(tuple(q / l for q in m))
            nor.append(linea)
        malla_cuadricula(c.adorno, g, nor, fin, tono, espejo=True)

    tapa(-0.999, -0.30, DIRECCIONAL, '#cf6d12', 7)
    tapa(-0.26, 0.999, STOP, '#a8140d', 12)
    orilla = [(s0 + ds * 1.10 * math.cos(k / 36 * math.tau), y0 + dy * 1.06 * math.sin(k / 36 * math.tau)) for k in range(36)]
    c.borde(c.atras, orilla, 0.016, 0.012, 0.006, CAUCHO, '#141517')
    c.panel(c.sobre, c.atras, orilla, CAUCHO, '#141517', sube=0.003, paso_uv=0.03)


def manija(c, z, y):
    """Palanca cromada corta con su botón."""
    p, _ = c.lado.punto(z, y)
    torno(c.adorno, [(0.017, 0.0), (0.017, 0.010), (0.012, 0.016), (0.001, 0.017)], (p[0] - 0.001, y, z + 0.044), eje='x', lados=18, fin=METAL, color='#c9cdd0', espejo=True, tapas=False)
    tubo(c.adorno, [(p[0] + 0.012, y, z + 0.046), (p[0] + 0.024, y + 0.001, z + 0.020), (p[0] + 0.026, y, z - 0.030), (p[0] + 0.020, y - 0.004, z - 0.066)], [0.008, 0.009, 0.0085, 0.006],
         lados=10, fin=METAL, color='#c9cdd0', espejo=True)


def construir():
    lata = desgaste(EJES, L, W, [(1.850, 0.905), (2.545, 0.905)], sol=0.9)
    relieve = suma(labio(EJES, R, R_ARCO, sale=0.012, techo=0.80, piso=0.28), nervio(0.796, 0.004, 0.42, 3.48, 0.008, arriba=0.05, abajo=0.12), estampado, porton)
    c = Coche(Piel(filas(FICHA), *pliegues(4, capo=0.55, bomper=0.05, filo=0.35, repisa=0.40, hombro=0.25, cola_filo=0.12), nivel=2 if BORRADOR else 3, relieve=relieve),
              EJES, R, R_ARCO, lata, radio_carta=0.72, cintura=1.02)
    lado, frente, atras, parab, luneta, encima = c.lado, c.frente, c.atras, c.parab, c.luneta, c.encima

    s1 = c.s(0.572, 0.176)
    cara = contorno_2d([(-s1, 0.572, 0.055), (s1, 0.572, 0.055), (s1 + 0.006, 0.796, 0.055), (-s1 - 0.006, 0.796, 0.055)], 7)
    boca = contorno_2d([(-0.350, 0.486, 0.012), (0.350, 0.486, 0.012), (0.350, 0.536, 0.012), (-0.350, 0.536, 0.012)], 3)
    toma = contorno_2d([(1.012, 0.838, 0.016), (1.112, 0.838, 0.016), (1.112, 0.896, 0.016), (1.012, 0.896, 0.016)])
    v_del = contorno_2d([(1.330, 1.034, 0.030), (1.892, 1.036, 0.032), (1.892, 1.386, 0.050), (1.610, 1.380, 0.07), (1.520, 1.310, 0.10)])
    v_tras = contorno_2d([(2.026, 1.036, 0.034), (2.588, 1.036, 0.036), (2.578, 1.384, 0.052), (2.026, 1.388, 0.050)])
    v_cuarto = contorno_2d([(2.728, 1.036, 0.036), (3.080, 1.040, 0.050), (3.055, 1.200, 0.10), (2.965, 1.366, 0.060), (2.728, 1.382, 0.050)])
    v_parab = contorno_2d([(-0.578, 1.036, 0.070), (0.0, 1.028, 0.3), (0.578, 1.036, 0.070), (0.522, 1.394, 0.075), (0.0, 1.404, 0.3), (-0.522, 1.394, 0.075)], 7)
    v_lun = contorno_2d([(-0.486, 1.052, 0.075), (0.486, 1.052, 0.075), (0.440, 1.362, 0.080), (-0.440, 1.362, 0.080)], 7)

    c.paso_de_rueda(0.300)
    b = {k: c.hueco(carta, q) for k, carta, q in (('del', lado, v_del), ('tras', lado, v_tras), ('cuarto', lado, v_cuarto), ('parab', parab, v_parab), ('lun', luneta, v_lun),
                                                  ('cara', frente, cara), ('boca', frente, boca), ('toma', lado, toma))}
    c.cerrar_piel()

    # Vidrios con empaque de caucho grueso y las ventanas corredizas partidas por su paral.
    for q, borde in ((v_del, 'del'), (v_tras, 'tras'), (v_cuarto, 'cuarto')):
        c.poner_vidrio(lado, q, b[borde], cinta=0.018)
    c.poner_vidrio(parab, v_parab, b['parab'], False, cinta=0.028)
    c.poner_vidrio(luneta, v_lun, b['lun'], False, cinta=0.028)
    for z0, z1 in ((1.690, 1.700), (2.312, 2.312)):
        c.tira(lado, [(z0, 1.040), (mezcla(z0, z1, 0.5), 1.210), (z1, 1.380)], 0.016, 0.001, 0.008, fin=METAL, color='#8f9396')

    # Canaleta: nace en la base del parabrisas, corre por el techo y baja al portón.
    canal = [lado.punto(*q)[0] for q in ((1.206, 1.044), (1.300, 1.158), (1.420, 1.290), (1.530, 1.384), (1.640, 1.424))]
    canal += [(0.568, 1.430, 1.800), (0.578, 1.430, 2.030), (0.578, 1.430, 2.340), (0.575, 1.430, 2.620), (0.565, 1.430, 2.860), (0.548, 1.430, 3.060), (0.510, 1.430, 3.165), (0.430, 1.430, 3.208), (0.240, 1.430, 3.232), (0.0, 1.430, 3.238)]
    curva = curva_en_piel(c.g, canal, 0.03)
    marco(c.sobre, curva, perfil_cinta(0.012, 0.016, 0.004), PROPIA, '#ffffff', cerrado=False, clavar=0.010)
    marco(c.sobre, [((p[0], p[1] - 0.009, p[2]), n) for p, n in curva], perfil_cinta(0.007, 0.002, 0.004), MATE, '#1b1a18', cerrado=False)

    # Juntas: puertas, capó, portón.
    c.junta(lado, [(1.120, 0.312), (1.142, 0.480), (1.160, 0.700), (1.168, 0.900), (1.214, 0.996), (1.330, 1.140), (1.460, 1.275), (1.570, 1.372), (1.700, 1.412), (1.956, 1.420)])
    c.junta(lado, [(1.958, 0.312), (1.958, 0.70), (1.957, 1.10), (1.956, 1.420)])
    c.junta(lado, [(1.956, 1.420), (2.300, 1.420), (2.560, 1.416), (2.640, 1.392), (2.660, 1.280), (2.664, 1.000), (2.664, 0.830), (2.650, 0.700), (2.628, 0.560), (2.618, 0.420), (2.616, 0.312)])
    c.junta(lado, [(1.120, 0.312), (1.54, 0.312), (2.616, 0.312)])
    c.junta3([(0.0, 0.818, 0.140), (0.280, 0.818, 0.148), (0.450, 0.816, 0.166), (0.560, 0.818, 0.196), (0.620, 0.834, 0.262), (0.640, 0.864, 0.400), (0.646, 0.898, 0.620), (0.642, 0.930, 0.800), (0.628, 0.950, 0.895), (0.585, 0.962, 0.930), (0.400, 0.972, 0.928), (0.200, 0.976, 0.924), (0.0, 0.977, 0.923)])
    c.junta3([luneta.punto(*q)[0] for q in ((0.0, 0.490), (0.25, 0.490), (0.440, 0.494), (0.492, 0.530), (0.512, 0.700), (0.530, 0.880), (0.540, 1.010), (0.530, 1.150), (0.512, 1.290), (0.494, 1.368), (0.452, 1.398), (0.250, 1.408), (0.0, 1.410))])

    # Cara: marco negro con filo gris, láminas entre las dos farolas redondas.
    c.rejilla(cara, b['cara'], (), (), 0.078)
    c.borde(frente, cara, 0.024, 0.007, 0.010, PLASTICO, '#26282a', adentro=0.006, espejo=False)
    c.borde(frente, cara, 0.007, 0.0105, 0.004, METAL, '#9ea2a4', adentro=0.014, espejo=False)
    xf, yf, rf = 0.452, 0.684, 0.083
    pf, _ = frente.punto(c.s(xf, 0.142), yf)
    for y in [0.590 + 0.0212 * i for i in range(10)]:
        hasta = xf - (math.sqrt(max(0.0, (rf + 0.020) ** 2 - (y - yf) ** 2)) if abs(y - yf) < rf + 0.020 else -0.070)
        s = c.s(hasta, 0.128 + 0.030 * (hasta / 0.45) ** 2)
        c.tira(frente, [(-s, y), (-s / 2, y), (0.0, y), (s / 2, y), (s, y)], 0.0115, 0.004, 0.020, PLASTICO, '#2a2c2f', espejo=False, hundir=0.023)
    for x in (-0.21, 0.0, 0.21):
        c.tira(frente, [(x, 0.584), (x, 0.684), (x, 0.786)], 0.007, 0.001, 0.010, PLASTICO, '#1a1b1d', espejo=False, hundir=0.031)
    centro, eje = (pf[0], yf, pf[2] + 0.016), (0.0, 0.0, -1.0)
    torno(c.sobre, [(rf + 0.017, 0.012), (rf + 0.017, -0.014), (rf + 0.019, -0.018), (rf + 0.026, -0.018), (rf + 0.028, -0.014), (rf + 0.028, 0.050)], centro, eje='z', lados=40, fin=PLASTICO, color='#1c1d20', espejo=True, tapas=False)
    ce, no = plato(c.opaca, centro, eje, rf, 0.046, FAROLA, '#eef2f4', lados=30, aros=6)
    torno(c.adorno, [(rf - 0.002, 0.004), (rf, -0.008), (rf + 0.008, -0.012), (rf + 0.014, -0.006), (rf + 0.014, 0.010)], centro, eje='z', lados=40, fin=METAL, color='#d5dadd', espejo=True, tapas=False)
    bombillo(c.opaca, ce, no, 0.020, 0.010, FAROLA, '#eef2f4')
    # Vidrio abombado con estrías verticales.
    gp, gn = [], []
    for i in range(29):
        u = -math.cos(i / 28 * math.pi)
        fila, nor = [], []
        for k in range(11):
            v = mezcla(-1.0, 1.0, k / 10) * math.sqrt(max(0.0, 1.0 - u * u))
            q = u * u + v * v
            fila.append((centro[0] + u * (rf - 0.001), centro[1] + v * (rf - 0.001), centro[2] - 0.006 - 0.017 * (1.0 - q)))
            n = (u * 0.40 + (0.30 if i % 2 else -0.30), v * 0.40, -1.0)
            l = math.sqrt(sum(w * w for w in n))
            nor.append(tuple(w / l for w in n))
        gp.append(fila)
        gn.append(nor)
    malla_cuadricula(c.vidrio, gp, gn, LENTE, '#eef3f5', espejo=True)
    c.rejilla(boca, b['boca'], (0.500, 0.511, 0.522), (), 0.040, alto_lama=0.005, color='#232427')
    s0, s2 = c.s(0.556, 0.168), c.s(0.660, 0.232)
    dir_ = contorno_2d([(s0, 0.484, 0.010), (s2, 0.486, 0.010), (s2, 0.538, 0.010), (s0, 0.536, 0.010)])
    c.panel(c.sobre, frente, dir_, DIRECCIONAL, '#cf6d12', sube=0.014, canto=0.006, paso_uv=0.03)
    c.borde(frente, dir_, 0.010, 0.006, 0.006, CAUCHO, '#17181a', adentro=-0.004)

    # Costado: listón acanalado de plástico, respiradero de la aleta y tapa de la gasolina.
    for z0, z1 in ((1.018, 1.108), (1.140, 1.946), (1.970, 2.600)):
        c.panel(c.sobre, lado, contorno_2d([(z0, 0.352, 0.010), (z1, 0.352, 0.010), (z1, 0.446, 0.010), (z0, 0.446, 0.010)], 3), PLASTICO, '#75777a', sube=0.007, canto=0.004)
        for y in (0.371, 0.387, 0.403, 0.419, 0.433):
            c.tira(lado, [(z0 + 0.012, y), ((z0 + z1) / 2, y), (z1 - 0.012, y)], 0.0075, 0.0105, 0.002, PLASTICO, '#808285', clavar=0.004)
    c.rejilla(toma, b['toma'], (0.852, 0.864, 0.876, 0.888), (), 0.030, carta=lado, alto_lama=0.006, espejo=True, empaque=True, hundir=0.006, color='#26272a')
    p, _ = lado.punto(3.330, 0.800)
    torno(c.adorno, [(0.034, -0.006), (0.034, 0.008), (0.028, 0.012), (0.027, 0.030), (0.020, 0.034), (0.001, 0.034)], (p[0] - 0.002, p[1], p[2]), eje='x', giro=(0.0, -0.30, 0.0), lados=24, fin=PLASTICO,
          color='#1a1b1e', tapas=False)

    # Cola: stops de huevo, bisagras, chapa y luz de placa.
    s_huevo = c.s(0.652, 3.505, False)
    huevo(c, s_huevo, 0.655, 0.046, 0.098)
    p, _ = luneta.punto(0.33, 1.414)
    caja_bisel(c.sobre, (0.33, 1.417, p[2] + 0.008), (0.064, 0.036, 0.026), (-0.25, 0, 0), 0.006, 2, PROPIA, '#ffffff', espejo=True)
    torno(c.adorno, [(0.001, 0.0), (0.007, 0.0), (0.007, 0.074), (0.001, 0.074)], (0.293, 1.424, p[2] + 0.024), eje='x', lados=10, fin=METAL, color='#6f7173', espejo=True)
    z = luneta.punto(0.0, 0.900)[0][2]
    caja_bisel(c.adorno, (0.0, 0.900, z + 0.002), (0.074, 0.032, 0.010), (0, 0, 0), 0.0045, 3, METAL, '#c9cdd0')
    caja_bisel(c.adorno, (0.008, 0.898, z + 0.012), (0.046, 0.014, 0.018), (0, 0, 0), 0.005, 3, METAL, '#c9cdd0')
    torno(c.adorno, [(0.0055, 0.0), (0.0055, 0.004), (0.001, 0.004)], (-0.026, 0.900, z + 0.006), eje='z', lados=12, fin=METAL, color='#5e6062', tapas=False)
    z = luneta.punto(0.0, 0.796)[0][2]
    caja_bisel(c.sobre, (0.0, 0.798, z + 0.010), (0.120, 0.020, 0.026), (0.2, 0, 0), 0.006, 2, PLASTICO, '#17181a')

    bomper(c, 0.418, 0.030, -1)
    bomper(c, 0.430, L - 0.030, 1)
    c.panel(c.sobre, encima, contorno_2d([(-0.325, 0.952, 0.010), (0.325, 0.952, 0.010), (0.325, 1.006, 0.010), (-0.325, 1.006, 0.010)], 3), PLASTICO, '#141517', sube=0.004, espejo=False, canto=0.003)
    for i in range(25):
        x = mezcla(-0.305, 0.305, i / 24)
        c.tira(encima, [(x, 0.960), (x, 0.979), (x, 0.998)], 0.007, 0.0075, 0.002, PLASTICO, '#2a2b2e', espejo=False)
    c.plumilla(parab, -0.42, -0.03, 1.040, 1.150)
    c.plumilla(parab, 0.10, 0.46, 1.034, 1.140)
    c.antena(0.0, 1.640, 0.30, 0.34)
    manija(c, 1.850, 0.905)
    manija(c, 2.545, 0.905)
    c.espejos(1.300, 1.044, (0.150, 0.098, 0.058))
    c.bajos(0.300, W, guarda=False, escape=0.40)
    c.placa(0.418, sale=0.122)
    c.placa(0.706, True)

    salon(c, kx=1.0, y0=0.010, z0=0.075, kz=0.985, tela='#5b4634', borde_tela='#46362a', clasico=True, techo=(0.490, 1.660, 3.060), retrovisor=(1.350, 1.560),
          parales=[([(1.250, 1.030), (1.400, 1.180), (1.530, 1.310), (1.640, 1.400)], 0.018, '#c8c4b8'), ([(1.957, 0.480), (1.957, 1.000), (1.957, 1.240), (1.957, 1.410)], 0.026, '#b9b5aa'),
                   ([(2.660, 0.980), (2.660, 1.200), (2.656, 1.400)], 0.026, '#b9b5aa')])
    c.exportar('amigo', rueda(R, 0.142, 0.170, 'lamina', color='#c3c2bb', borrador=BORRADOR))


construir()
