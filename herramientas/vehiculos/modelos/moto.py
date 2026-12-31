"""La moto de trabajo: ciento veinticinco, tanque con hombros, rines de aleación, defensa y parrilla. Sola, con quien la maneja o con maleta de domicilios.

Medidas: 1,985 m de largo, 0,76 de ancho, 1,08 al manubrio; 1,300 entre ejes; llantas de 18 pulgadas.
Uso: blender -b --factory-startup -P herramientas/vehiculos/modelos/moto.py -- <salida.bmv> <moto|motociclista|domicilio> [--borrador]
"""
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cuerpos import bulto, cuna, curva
from taller_blender import (CAUCHO, DIRECCIONAL, FAROLA, LENTE, MATE, METAL, PINTURA, PLASTICO, PROPIA, STOP, VIDRIO, Malla, caja_bisel, clamp, contorno_2d, cordon,
                            exportar_binario, letrero_cuadricula, malla_cuadricula, mezcla, panel_2d_sobre_guia, perfil_cinta, perfil_redondo, torno, tubo)

ARGS = sys.argv[sys.argv.index('--') + 1:]
BORRADOR = '--borrador' in ARGS
QUIEN = next((a for a in ARGS[1:] if not a.startswith('--')), 'moto')
R, DEL, TRAS = 0.305, 0.305, 1.605
NEGRO, GRAFITO, CROMO, FUNDIDO = '#17181a', '#2b2c2f', '#d2d6d8', '#8c8e90'


class Obra:
    def __init__(self):
        self.opaca, self.sobre, self.salon, self.vidrio, self.adorno, self.letreros = Malla(), Malla(), Malla(), Malla(), Malla(), []


def rueda():
    """Rin de aleación de seis aspas con cinta reflectiva en el filo, y llanta de moto: angosta y redonda."""
    m, n = Malla(), 56 if BORRADOR else 84
    medio = [(0.237, 0.028), (0.250, 0.0395), (0.268, 0.0445), (0.285, 0.0415), (0.2965, 0.0310), (0.3030, 0.0165), (0.3035, 0.0085), (0.2990, 0.0065), (0.2990, 0.0040), (0.3050, 0.0020)]
    torno(m, [(r, -x) for r, x in medio] + [(r, x) for r, x in medio[::-1]], (0, 0, 0), eje='x', lados=n, fin=CAUCHO, color='#1a1b1d', tapas=False, angulo_suave=50.0)
    tacos = 34 if BORRADOR else 46
    for i in range(tacos):
        for s in (-1, 1):
            a = (i + (0.25 if s > 0 else -0.25)) / tacos * math.tau
            for x, r, w, inclina in ((0.0205, 0.2990, 0.014, 0.36), (0.0335, 0.2902, 0.009, 0.92)):
                caja_bisel(m, (s * x, math.cos(a) * r, math.sin(a) * r), (w, 0.0050, 0.0150), (a, 0.0, -s * inclina), 0.0, 1, CAUCHO, '#1c1d1f')
    aro = [(0.239, 0.0280), (0.2465, 0.0300), (0.2465, 0.0325), (0.2360, 0.0325), (0.2260, 0.0270), (0.2190, 0.0150), (0.2165, 0.0)]
    torno(m, [(r, -x) for r, x in aro] + [(r, x) for r, x in aro[-2::-1]], (0, 0, 0), eje='x', lados=n, fin=METAL, color=GRAFITO, tapas=False, angulo_suave=38.0)
    for s in (-1, 1):
        torno(m, [(0.2455, s * 0.0330), (0.2375, s * 0.0330)], (0, 0, 0), eje='x', lados=n, fin=METAL, color='#c9ced0', tapas=False)
        torno(m, [(0.058, s * 0.020), (0.058, s * 0.034), (0.052, s * 0.040), (0.030, s * 0.041), (0.024, s * 0.047), (0.001, s * 0.047)], (0, 0, 0), eje='x', lados=32, fin=METAL, color='#5b5d60', tapas=False, angulo_suave=34.0)
    torno(m, [(0.060, -0.022), (0.060, 0.022)], (0, 0, 0), eje='x', lados=32, fin=METAL, color=GRAFITO, tapas=False)
    for i in range(6):
        a = i / 6 * math.tau
        u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        def esquina(r, w, h, gira):
            return [(s * h, u[0] * r + v[0] * (t * w + gira), u[1] * r + v[1] * (t * w + gira)) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        cuna(m, esquina(0.050, 0.0165, 0.021, 0.0), esquina(0.140, 0.0105, 0.0155, 0.010), METAL, GRAFITO, 0.004)
        cuna(m, esquina(0.138, 0.0106, 0.0156, 0.010), esquina(0.222, 0.0150, 0.0175, 0.0), METAL, GRAFITO, 0.004)
    torno(m, [(0.001, 0.0), (0.0045, 0.0), (0.0038, 0.022), (0.001, 0.023)], (0.012, 0.212, 0.0), eje='y', giro=(math.pi, 0, 0), lados=8, fin=CAUCHO, color='#121214')
    return m


def seccion(z, w, yt, ym, yl, yb, tira=0.0, romo=0.45):
    """Media sección de un cuerpo con hombro, cintura y panza."""
    return [(x, y, z - tira * (yt - y)) for x, y in ((0.0, yt), (w * romo, yt - 0.006), (w * 0.84, mezcla(yt, ym, 0.45)), (w, ym), (w * 0.965, yl), (w * 0.80, yb), (0.0, yb))]


def guardabarros(o, ze, r, a0, a1, w, cae, fin, color, sale=0.0):
    """Lámina curva que sigue la llanta; a0 = adelante, 90° = arriba."""
    n = 30
    for capa, dr, tinte, f in (('fuera', 0.0, color, fin), ('dentro', -0.004, '#0e0f10', MATE)):
        pos, nor = [], []
        for i in range(n + 1):
            t = i / n
            a = math.radians(mezcla(a0, a1, t))
            k = 1.0 - 0.32 * abs(2 * t - 1) ** 3
            fp, fn = [], []
            for j in range(13):
                q = -1 + 2 * j / 12
                b = q * 1.18
                x, d = w * k * math.sin(b) / math.sin(1.18), cae * (1 - math.cos(b)) / (1 - math.cos(1.18))
                rr = r + dr - d + sale * max(0.0, 2 * t - 1.5)
                fp.append((x, R + math.sin(a) * rr, ze - math.cos(a) * rr))
                m = math.sin(b) * 0.9
                c = math.sqrt(1 - m * m) * (1 if capa == 'fuera' else -1)
                fn.append((m * (1 if capa == 'fuera' else -1), math.sin(a) * c, -math.cos(a) * c))
            pos.append(fp)
            nor.append(fn)
        malla_cuadricula(o.opaca, pos, nor, f, tinte)
        if capa == 'fuera':
            borde = [f[0] for f in pos] + pos[-1][1:] + [f[-1] for f in pos[-2::-1]] + pos[0][-2:0:-1]
            tubo(o.opaca, borde, 0.0028, lados=6, fin=fin, color=color, cerrado=True)


HU = (0.0, 0.895, 0.446)


def horquilla(s, x=0.0, atras=0.0):
    """Punto a `s` metros del eje delantero, subiendo por la horquilla."""
    return (x, R + HU[1] * s - HU[2] * atras, 0.322 + HU[2] * s + HU[1] * atras)


def trompa(o):
    d, a = o.opaca, o.adorno
    for s in (-1, 1):
        x = s * 0.086
        tubo(d, [horquilla(q, x) for q in (-0.030, -0.018, 0.05, 0.12, 0.30, 0.335)], [0.020, 0.0255, 0.0255, 0.0245, 0.0245, 0.0275], lados=16, fin=METAL, color='#46484b')
        tubo(d, [horquilla(q, x) for q in (0.332, 0.352, 0.356)], [0.0275, 0.0275, 0.020], lados=16, fin=CAUCHO, color=NEGRO)
        tubo(d, [horquilla(q, x) for q in (0.350, 0.725)], 0.0160, lados=16, fin=METAL, color=CROMO)
        torno(d, [(0.001, 0.0), (0.018, 0.0), (0.018, 0.010), (0.012, 0.016), (0.001, 0.016)], horquilla(0.722, x), eje='y', giro=(0.462, 0, 0), lados=14, fin=METAL, color='#a9adb0')
        for q in (0.475, 0.700):
            caja_bisel(d, horquilla(q, x), (0.056, 0.034, 0.056), (0.462, 0, 0), 0.010, 2, METAL, '#3a3c3f')
        # Reflector de la botella.
        p = horquilla(0.285, x + s * 0.026)
        caja_bisel(a, p, (0.006, 0.040, 0.018), (0.462, 0, 0), 0.003, 1, DIRECCIONAL, '#d98429')
    for q in (0.475, 0.700):
        caja_bisel(d, horquilla(q, 0.0, 0.018), (0.150, 0.026, 0.060), (0.462, 0, 0), 0.008, 2, METAL, '#3a3c3f')
    tubo(d, [horquilla(0.45, 0.0, 0.040), horquilla(0.72, 0.0, 0.040)], 0.026, lados=16, fin=PLASTICO, color=NEGRO)
    tubo(d, [(-0.112, R, DEL + 0.012), (0.112, R, DEL + 0.012)], 0.0085, lados=12, fin=METAL, color='#9b9ea1')
    for s in (-1, 1):
        torno(d, [(0.001, 0.0), (0.0135, 0.0), (0.0135, s * 0.012), (0.001, s * 0.012)], (s * 0.108, R, DEL + 0.012), eje='x', lados=6, fin=METAL, color='#a9acae', angulo_suave=20.0)
    # Freno de disco con sus huecos y la mordaza detrás de la botella derecha.
    n = 60
    ext = [(math.cos(i / n * math.tau) * 0.119, math.sin(i / n * math.tau) * 0.119) for i in range(n)]
    huecos = [[(math.cos(i / 40 * math.tau) * 0.072, math.sin(i / 40 * math.tau) * 0.072) for i in range(40)]]
    for i in range(18):
        t, r = i / 18 * math.tau, (0.086, 0.096, 0.106)[i % 3]
        huecos.append([(math.cos(t) * r + math.cos(k / 8 * math.tau) * 0.0042, math.sin(t) * r + math.sin(k / 8 * math.tau) * 0.0042) for k in range(8)])
    for cara in (1, -1):
        panel_2d_sobre_guia(d, lambda u, v, c=cara: ((0.0585 + c * 0.0018, R + v, DEL + u), (c, 0.0, 0.0)), ext, huecos=huecos, paso_uv=0.03, fin=METAL, color='#a7a9aa', espejo=False, hem_inset=0.0, hem_rad=0.0006, flange_hondo=0.003, flange_color='#77797b', flange_fin=METAL)
    for i in range(5):
        t = i / 5 * math.tau
        cuna(d, [(0.0585 + e, R + math.cos(t + f) * 0.040, DEL + math.sin(t + f) * 0.040) for e, f in ((-0.002, -0.22), (0.002, -0.22), (0.002, 0.22), (-0.002, 0.22))],
             [(0.0585 + e, R + math.cos(t + f) * 0.076, DEL + math.sin(t + f) * 0.076) for e, f in ((-0.002, -0.10), (0.002, -0.10), (0.002, 0.10), (-0.002, 0.10))], METAL, '#54565a', 0.0008, segs=1)
    caja_bisel(d, (0.0600, R + 0.078, DEL + 0.098), (0.046, 0.088, 0.046), (-0.78, 0, 0), 0.010, 3, METAL, '#33353a')
    caja_bisel(d, (0.0840, R + 0.078, DEL + 0.098), (0.012, 0.062, 0.030), (-0.78, 0, 0), 0.004, 2, METAL, '#8f9194')
    guardabarros(o, DEL, 0.330, 40, 170, 0.064, 0.046, PROPIA, '#ffffff', 0.012)
    for s in (-1, 1):
        cuna(d, [(s * 0.060, 0.600, 0.420), (s * 0.066, 0.600, 0.420), (s * 0.066, 0.575, 0.450), (s * 0.060, 0.575, 0.450)], [(s * 0.066, 0.540, 0.420), (s * 0.074, 0.540, 0.420), (s * 0.074, 0.520, 0.446), (s * 0.066, 0.520, 0.446)], PLASTICO, NEGRO, 0.002)


def farola(o):
    """Máscara corta con farola en escudo, visera ahumada, tablero de dos relojes."""
    d = o.opaca

    def cara(x, y):
        z = 0.448 + 4.6 * x * x + 0.26 * (y - 0.78) + 1.9 * max(0.0, y - 0.90) ** 2
        nx, ny = 9.2 * x, 0.26 + 3.8 * max(0.0, y - 0.90)
        l = math.sqrt(nx * nx + ny * ny + 1)
        return ((x, y, z), (nx / l, ny / l, -1 / l))
    borde = contorno_2d([(-0.050, 0.738, 0.020), (0.050, 0.738, 0.020), (0.108, 0.806, 0.040), (0.126, 0.892, 0.036), (0.098, 0.976, 0.040), (0.0, 0.988, 0.3), (-0.098, 0.976, 0.040), (-0.126, 0.892, 0.036), (-0.108, 0.806, 0.040)], 6)
    luz = contorno_2d([(-0.040, 0.764, 0.022), (0.040, 0.764, 0.022), (0.088, 0.816, 0.034), (0.103, 0.902, 0.020), (0.050, 0.922, 0.050), (0.0, 0.914, 0.2), (-0.050, 0.922, 0.050), (-0.103, 0.902, 0.020), (-0.088, 0.816, 0.034)], 6)
    panel_2d_sobre_guia(d, cara, borde, huecos=[luz], paso_uv=0.02, fin=PROPIA, color='#ffffff', espejo=False, hem_inset=0.0, hem_rad=0.004, flange_hondo=0.060, flange_color='#0f1012', flange_fin=PLASTICO)
    # Pozo reflector, bombillo y vidrio.
    aros = []
    for k, (e, h) in enumerate(((0.985, 0.002), (0.93, 0.024), (0.74, 0.050), (0.42, 0.066), (0.12, 0.070))):
        aros.append([(x * e, 0.842 + (y - 0.842) * e, cara(x, y)[0][2] * (1 - k / 4) + k / 4 * 0.470 + h) for x, y in luz])
    nor = [[(-x * 4, -(y - 0.842) * 4, -1.0) for x, y in luz] for _ in aros]
    malla_cuadricula(o.adorno, [f + f[:1] for f in aros], [f + f[:1] for f in nor], METAL, '#d3d8db')
    torno(o.adorno, [(0.001, 0.0), (0.020, 0.002), (0.024, 0.014), (0.016, 0.030)], (0.0, 0.842, 0.500), eje='z', lados=20, fin=FAROLA, color='#e9ebe6', tapas=False)
    for s in (-1, 1):
        torno(o.adorno, [(0.001, 0.0), (0.008, 0.001), (0.009, 0.010)], (s * 0.066, 0.880, 0.492), eje='z', lados=12, fin=FAROLA, color='#dfe3e2', tapas=False)
    panel_2d_sobre_guia(o.vidrio, lambda x, y: (lambda p, n: ((p[0], p[1], p[2] - 0.001), n))(*cara(x, y)), luz, paso_uv=0.02, fin=LENTE, color='#eef2f3', espejo=False, hem_inset=0.001, hem_rad=0.002, flange_hondo=0.004, flange_color='#cfd3d5', flange_fin=LENTE)
    visera = contorno_2d([(-0.088, 0.952, 0.020), (0.0, 0.944, 0.2), (0.088, 0.952, 0.020), (0.076, 1.052, 0.030), (0.0, 1.074, 0.1), (-0.076, 1.052, 0.030)], 6)
    for lado in (1, -1):
        panel_2d_sobre_guia(d, lambda x, y, s=lado: (lambda p, n: (tuple(p[k] + n[k] * (0.005 + s * 0.0014) for k in range(3)), tuple(q * s for q in n)))(*cara(x, y)), visera, paso_uv=0.02, fin=PINTURA, color='#121417', espejo=False, hem_inset=0.0, hem_rad=0.0008, flange_hondo=0.0014, flange_color='#0c0d0f', flange_fin=PLASTICO)
    bulto(d, [seccion(z, w, yt, ym, yl, yb) for z, w, yt, ym, yl, yb in ((0.548, 0.098, 0.950, 0.880, 0.810, 0.756), (0.572, 0.090, 0.945, 0.880, 0.812, 0.766), (0.600, 0.060, 0.925, 0.872, 0.826, 0.796))], PLASTICO, NEGRO, 2, lambda i, j: 0.6 if i == 0 else 0.0)
    # Tablero.
    bulto(d, [[(0.0, y + 0.020, z + 0.010), (0.070, y + 0.020, z + 0.010), (0.104, y + 0.006, z + 0.003), (0.104, y - 0.018, z - 0.010), (0.060, y - 0.036, z - 0.020), (0.0, y - 0.036, z - 0.020)] for y, z in ((0.994, 0.532), (1.016, 0.552), (1.004, 0.602), (0.974, 0.640))], PLASTICO, NEGRO, 2, lambda i, j: 0.5)
    for s in (-1, 1):
        c, g = (s * 0.052, 1.029, 0.594), (0.52, 0, 0)
        torno(o.adorno, [(0.046, -0.014), (0.047, 0.006), (0.044, 0.009), (0.0415, 0.004)], c, eje='y', giro=g, lados=34, fin=PLASTICO, color='#3c3e42', tapas=False)
        torno(o.adorno, [(0.0415, 0.0035), (0.001, 0.0035)], c, eje='y', giro=g, lados=34, fin=MATE, color='#101113', tapas=False)
        u, v = (0.0, math.cos(0.52), math.sin(0.52)), (0.0, -math.sin(0.52), math.cos(0.52))
        for i in range(11):
            t = mezcla(-2.3, 2.3, i / 10)
            q = [c[k] + (math.sin(t) * 0.035 if k == 0 else 0) + v[k] * -math.cos(t) * 0.035 + u[k] * 0.0045 for k in range(3)]
            caja_bisel(o.adorno, q, (0.0016, 0.0010, 0.007 if i % 2 == 0 else 0.004), (0.52, 0, 0), 0.0, 1, MATE, '#ece9df')
        t = -1.7 if s < 0 else -2.2
        tubo(o.adorno, [tuple(c[k] + u[k] * 0.0055 for k in range(3)), tuple(c[k] + (math.sin(t) * 0.030 if k == 0 else 0) + v[k] * -math.cos(t) * 0.030 + u[k] * 0.0055 for k in range(3))], [0.0018, 0.0008], lados=5, fin=MATE, color='#d9512a')


def manubrio(o):
    d, a = o.opaca, o.adorno
    medio = curva([(0.0, 0.982, 0.655), (0.060, 0.984, 0.655), (0.112, 1.000, 0.655), (0.165, 1.044, 0.660), (0.215, 1.056, 0.684), (0.300, 1.051, 0.728), (0.378, 1.045, 0.768)], 30)
    tubo(d, [(-x, y, z) for x, y, z in medio[:0:-1]] + medio, 0.0112, lados=12, fin=METAL, color='#26272a')
    for s in (-1, 1):
        caja_bisel(d, (s * 0.036, 0.972, 0.655), (0.030, 0.044, 0.040), (0.30, 0, 0), 0.007, 2, METAL, '#4a4c50')
    eje = lambda t: (mezcla(0.262, 0.378, t), mezcla(1.0535, 1.045, t), mezcla(0.7085, 0.768, t))
    puno = []
    for i in range(23):
        t = i / 22
        puno.append((eje(t), 0.0182 if t > 0.96 or t < 0.05 else 0.0166 if i % 2 else 0.0156))
    tubo(d, [p for p, _ in puno], [r for _, r in puno], lados=14, fin=CAUCHO, color='#151517', espejo=True)
    tubo(d, [eje(1.0), eje(1.055), eje(1.13)], [0.0140, 0.0150, 0.0125], lados=14, fin=METAL, color='#8d9093', espejo=True)
    caja_bisel(d, (0.232, 1.056, 0.692), (0.044, 0.044, 0.040), (0, -0.46, 0), 0.010, 2, PLASTICO, '#1b1c1e', espejo=True)
    for k, tinte in enumerate(('#c23a22', '#d8d8d2', '#d0a323')):
        caja_bisel(a, (-0.232, 1.064 - k * 0.012, 0.7145), (0.012, 0.007, 0.006), (0, 0.46, 0), 0.002, 1, PLASTICO, tinte)
    caja_bisel(a, (0.232, 1.060, 0.7145), (0.014, 0.018, 0.006), (0, -0.46, 0), 0.003, 1, PLASTICO, '#b8261a')
    # Manijas, espejos, bomba del freno y guayas.
    tubo(d, curva([(0.212, 1.054, 0.660), (0.240, 1.052, 0.652), (0.290, 1.044, 0.664), (0.345, 1.034, 0.694), (0.384, 1.028, 0.718)], 12), [0.0070] * 5 + [0.0062] * 5 + [0.0072, 0.0060], lados=8, fin=METAL, color='#2b2c2f', espejo=True)
    caja_bisel(d, (0.196, 1.084, 0.664), (0.052, 0.032, 0.036), (0, -0.40, 0), 0.007, 2, PLASTICO, '#1b1c1e')
    caja_bisel(a, (0.196, 1.102, 0.664), (0.050, 0.006, 0.034), (0, -0.40, 0), 0.002, 1, METAL, '#6d7073')
    vara = curva([(0.206, 1.066, 0.676), (0.212, 1.110, 0.668), (0.234, 1.168, 0.662), (0.276, 1.208, 0.670)], 12)
    tubo(d, vara, 0.0052, lados=8, fin=PLASTICO, color=NEGRO, espejo=True)
    tubo(d, curva([(0.206, 1.062, 0.676), (0.207, 1.076, 0.674), (0.209, 1.090, 0.672)], 4), 0.0085, lados=6, fin=METAL, color='#55575a', espejo=True)
    oval = contorno_2d([(-0.058, -0.022, 0.020), (0.020, -0.040, 0.030), (0.064, -0.018, 0.024), (0.060, 0.030, 0.026), (-0.030, 0.034, 0.026)], 6)
    cx, cy, cz = 0.306, 1.226, 0.672
    filas = [[(cx + x * e, cy + y * e, cz + z) for x, y in oval[::2]] for e, z in ((0.10, -0.026), (0.62, -0.023), (0.94, -0.010), (1.0, 0.004), (0.97, 0.008))]
    bulto(d, filas, PLASTICO, NEGRO, 1, entero=True, espejo=True)
    panel_2d_sobre_guia(a, lambda x, y: ((cx + x, cy + y, cz + 0.0092), (0.0, 0.0, 1.0)), [(x * 0.92, y * 0.90) for x, y in oval], paso_uv=0.03, fin=METAL, color='#aeb9c0', espejo=True, hem_inset=0.0, hem_rad=0.0006, flange_hondo=0.002)
    for ruta in ([(-0.214, 1.046, 0.656), (-0.150, 1.040, 0.560), (-0.090, 0.900, 0.560), (-0.050, 0.760, 0.640), (-0.055, 0.640, 0.760)], [(0.214, 1.050, 0.660), (0.170, 1.030, 0.560), (0.110, 0.880, 0.540), (0.104, 0.660, 0.430), (0.098, 0.520, 0.420), (0.090, 0.400, 0.405)],
                 [(0.240, 1.034, 0.690), (0.140, 0.985, 0.600), (0.060, 0.900, 0.620), (0.040, 0.780, 0.700)], [(-0.236, 1.034, 0.694), (-0.130, 0.975, 0.590), (-0.070, 0.880, 0.600), (-0.040, 0.780, 0.690)]):
        tubo(d, curva(ruta, 22), 0.0036, lados=6, fin=CAUCHO, color='#131315')


def direccionales(o):
    for z, y, x0, x1, gira in ((0.545, 0.905, 0.095, 0.182, 0.0), (1.735, 0.722, 0.050, 0.135, 0.0)):
        tubo(o.opaca, [(x0, y, z), (x1 - 0.020, y, z)], [0.0085, 0.0065], lados=8, fin=CAUCHO, color=NEGRO, espejo=True)
        bulto(o.opaca, [[(x1 + x * e, y + v * e, z + s) for x, v in ((-0.036, 0.0), (-0.020, 0.018), (0.020, 0.018), (0.040, 0.004), (0.026, -0.018), (-0.020, -0.016))] for e, s in ((0.55, -0.014 if z > 1 else 0.018), (1.0, 0.004 if z > 1 else 0.0))], PLASTICO, NEGRO, 2, entero=True, espejo=True)
        c = -1 if z < 1 else 1
        bulto(o.adorno, [[(x1 + x * e, y + v * e, z + c * s) for x, v in ((-0.034, 0.0), (-0.019, 0.0165), (0.019, 0.0165), (0.038, 0.004), (0.025, -0.0165), (-0.019, -0.015))] for e, s in ((0.98, 0.0), (0.94, 0.012), (0.55, 0.020))], DIRECCIONAL, '#d98429', 2, entero=True, espejo=True)


def chasis(o):
    d = o.opaca
    barra = lambda *p, r=0.0135, n=14, **k: tubo(d, curva(list(p), n), r, lados=10, fin=PLASTICO, color=NEGRO, **k)
    barra((0.0, 0.800, 0.640), (0.0, 0.640, 0.700), (0.0, 0.440, 0.745), (0.0, 0.350, 0.765), r=0.019)
    barra((0.030, 0.360, 0.762), (0.062, 0.262, 0.800), (0.072, 0.236, 0.900), (0.072, 0.236, 1.060), (0.076, 0.300, 1.120), (0.078, 0.420, 1.130), espejo=True)
    barra((0.076, 0.420, 1.130), (0.080, 0.600, 1.150), (0.082, 0.735, 1.180), espejo=True)
    barra((0.060, 0.750, 1.020), (0.086, 0.735, 1.180), (0.094, 0.742, 1.420), (0.080, 0.775, 1.680), espejo=True, r=0.012)
    barra((0.078, 0.470, 1.135), (0.088, 0.600, 1.280), (0.094, 0.730, 1.420), espejo=True, r=0.0115)
    cuna(d, [(0.066, 0.345, 1.075), (0.086, 0.345, 1.075), (0.086, 0.345, 1.150), (0.066, 0.345, 1.150)], [(0.066, 0.450, 1.095), (0.086, 0.450, 1.095), (0.086, 0.450, 1.150), (0.066, 0.450, 1.150)], METAL, '#34363a', 0.005, espejo=True)
    # Tijera de aluminio pintado, tensores y tuerca del eje.
    for s in (-1, 1):
        x = s * 0.092
        cuna(d, [(x - 0.012, 0.348, 1.090), (x + 0.012, 0.348, 1.090), (x + 0.012, 0.402, 1.100), (x - 0.012, 0.402, 1.100)], [(x - 0.011, 0.288, 1.640), (x + 0.011, 0.288, 1.640), (x + 0.011, 0.324, 1.644), (x - 0.011, 0.324, 1.644)], METAL, '#3c3e42', 0.005)
        torno(d, [(0.001, 0.0), (0.024, 0.0), (0.024, s * 0.006), (0.014, s * 0.008), (0.014, s * 0.016), (0.001, s * 0.016)], (x + s * 0.011, 0.376, 1.098), eje='x', lados=18, fin=METAL, color='#85888b', angulo_suave=25.0)
        torno(d, [(0.001, 0.0), (0.0155, 0.0), (0.0155, s * 0.013), (0.001, s * 0.013)], (x + s * 0.010, R, TRAS), eje='x', lados=6, fin=METAL, color='#a4a7a9', angulo_suave=20.0)
        tubo(d, [(x, R, 1.625), (x, R - 0.002, 1.672)], 0.005, lados=8, fin=METAL, color='#8d9093')
    tubo(d, [(-0.090, R, TRAS), (0.090, R, TRAS)], 0.0095, lados=10, fin=METAL, color='#8d9093')
    # Amortiguadores con su resorte de verdad.
    p0, p1 = (0.118, 0.352, 1.560), (0.116, 0.708, 1.432)
    en = lambda t: tuple(mezcla(u, v, t) for u, v in zip(p0, p1))
    tubo(d, [en(0.02), en(0.42)], 0.0165, lados=14, fin=METAL, color='#54565a', espejo=True)
    tubo(d, [en(0.40), en(0.96)], 0.0085, lados=10, fin=METAL, color=CROMO, espejo=True)
    tubo(d, [en(0.12), en(0.15), en(0.17)], [0.030, 0.031, 0.022], lados=16, fin=METAL, color='#2b2c2f', espejo=True)
    tubo(d, [en(0.74), en(0.77), en(0.94), en(0.97)], [0.020, 0.031, 0.029, 0.018], lados=16, fin=METAL, color='#2b2c2f', espejo=True)
    vueltas, n = 8, 8 * (10 if BORRADOR else 14)
    dz, dy = p1[2] - p0[2], p1[1] - p0[1]
    l = math.hypot(dz, dy)
    v = (0.0, -dz / l, dy / l)
    espiral = []
    for i in range(n + 1):
        t, g = i / n, i / n * vueltas * math.tau
        c = en(mezcla(0.16, 0.755, t))
        espiral.append((c[0] + math.cos(g) * 0.0245, c[1] + v[1] * math.sin(g) * 0.0245, c[2] + v[2] * math.sin(g) * 0.0245))
    tubo(d, espiral, 0.0042, lados=6, fin=METAL, color='#b7302a', espejo=True)
    for c in (p0, p1):
        for s in (-1, 1):
            torno(d, [(0.001, s * -0.012), (0.016, s * -0.012), (0.016, s * 0.012), (0.009, s * 0.013), (0.009, s * 0.020), (0.001, s * 0.020)], (s * c[0], c[1], c[2]), eje='x', lados=14, fin=METAL, color='#77797c', angulo_suave=25.0)
    # Cadena, piñón y guardacadena por la izquierda; tambor y varilla por la derecha.
    x = -0.066
    torno(d, [(0.040, -0.0025), (0.076, -0.0025), (0.076, 0.0025), (0.040, 0.0025)], (x, R, TRAS), eje='x', lados=42, fin=METAL, color='#6d6860', tapas=False, angulo_suave=20.0)
    for y0, y1 in ((0.402, 0.382), (0.340, 0.228)):
        for i in range(44):
            t = i / 43
            z = mezcla(1.075, TRAS, t)
            y = mezcla(y0, y1, t) - (0.012 * math.sin(t * math.pi) if y0 < 0.38 else 0.0)
            caja_bisel(d, (x + (0.002 if i % 2 else -0.002), y, z), (0.0075, 0.0105, 0.0112), (0, 0, 0), 0.0, 1, METAL, '#3d3a35' if i % 2 else '#57534b')
    cuna(d, [(-0.082, 0.392, 1.170), (-0.058, 0.392, 1.170), (-0.058, 0.428, 1.170), (-0.082, 0.428, 1.170)], [(-0.082, 0.366, 1.640), (-0.058, 0.366, 1.640), (-0.058, 0.402, 1.600), (-0.082, 0.402, 1.600)], PLASTICO, NEGRO, 0.006)
    torno(d, [(0.066, 0.040), (0.070, 0.044), (0.070, 0.056), (0.060, 0.060), (0.001, 0.060)], (0, R, TRAS), eje='x', lados=34, fin=METAL, color='#6a6c6f', tapas=False, angulo_suave=30.0)
    tubo(d, curva([(0.074, 0.250, 1.600), (0.078, 0.248, 1.400), (0.082, 0.262, 1.140)], 8), 0.0036, lados=6, fin=METAL, color='#9b9ea1')
    # Posapiés, palancas y gatos.
    for z, x0, x1, y in ((0.975, 0.080, 0.232, 0.318), (1.262, 0.100, 0.205, 0.372)):
        tubo(d, [(x0, y, z), (x1, y, z)], 0.0085, lados=8, fin=METAL, color='#54565a', espejo=True)
        caja_bisel(d, (x1 - 0.036, y + 0.003, z), (0.082, 0.026, 0.034), (0, 0, 0), 0.007, 2, CAUCHO, '#161618', espejo=True)
        for k in range(5):
            caja_bisel(d, (x1 - 0.066 + k * 0.015, y + 0.0165, z), (0.005, 0.004, 0.028), (0, 0, 0), 0.0, 1, CAUCHO, '#1b1b1d', espejo=True)
    tubo(d, curva([(0.098, 0.300, 1.020), (0.124, 0.262, 0.960), (0.150, 0.270, 0.860), (0.165, 0.296, 0.812)], 12), 0.0065, lados=8, fin=METAL, color='#4c4e52')
    caja_bisel(d, (0.176, 0.300, 0.802), (0.050, 0.010, 0.034), (0.1, 0, 0), 0.003, 1, METAL, '#77797c')
    tubo(d, curva([(-0.100, 0.330, 0.905), (-0.124, 0.322, 0.850), (-0.128, 0.324, 0.800)], 8), 0.006, lados=8, fin=METAL, color='#4c4e52')
    tubo(d, [(-0.126, 0.324, 0.802), (-0.182, 0.326, 0.798)], 0.0095, lados=10, fin=CAUCHO, color='#161618')
    if QUIEN == 'moto':
        tubo(d, curva([(-0.080, 0.262, 1.060), (-0.135, 0.150, 1.000), (-0.192, 0.012, 0.940)], 8), [0.0105] * 7 + [0.0095], lados=10, fin=METAL, color='#3b3c3f')
        caja_bisel(d, (-0.196, 0.007, 0.935), (0.050, 0.010, 0.044), (0, 0, 0.35), 0.003, 1, METAL, '#4c4e52')
    else:
        tubo(d, curva([(-0.086, 0.250, 1.060), (-0.098, 0.232, 1.180), (-0.104, 0.226, 1.310)], 8), 0.0100, lados=10, fin=METAL, color='#3b3c3f')
    tubo(d, curva([(0.072, 0.246, 1.090), (0.088, 0.196, 1.180), (0.094, 0.186, 1.300)], 8), 0.0100, lados=10, fin=METAL, color='#2c2d30', espejo=True)
    # Defensa de tubo: casi ninguna sale sin ella.
    lado = curva([(0.016, 0.640, 0.706), (0.110, 0.640, 0.700), (0.196, 0.612, 0.706), (0.238, 0.530, 0.716), (0.236, 0.440, 0.730), (0.190, 0.350, 0.752), (0.100, 0.308, 0.780), (0.030, 0.300, 0.792)], 34)
    tubo(d, lado, 0.0112, lados=10, fin=METAL, color='#2e2f33', espejo=True)
    tubo(d, lado[13:19], [0.0135, 0.0165, 0.0165, 0.0165, 0.0165, 0.0135], lados=12, fin=CAUCHO, color='#161618', espejo=True)


def motor(o):
    d = o.opaca
    base = [seccion(z, w, yt, ym, yl, yb, 0.0, 0.62) for z, w, yt, ym, yl, yb in ((0.780, 0.050, 0.440, 0.385, 0.320, 0.285), (0.815, 0.082, 0.490, 0.400, 0.300, 0.256), (0.930, 0.092, 0.510, 0.410, 0.295, 0.246), (1.040, 0.088, 0.505, 0.410, 0.305, 0.256), (1.112, 0.066, 0.465, 0.400, 0.330, 0.295))]
    bulto(d, base, METAL, '#77797b', 2, lambda i, j: 0.35, lambda i, j: 0.35 if j in (2, 5) else 0.0)
    for s in (-1, 1):
        for y, z, r, h, tinte in (((0.374, 0.905, 0.104, 0.042, '#93969a'), (0.356, 1.036, 0.066, 0.030, '#86888a')) if s > 0 else ((0.374, 0.910, 0.092, 0.050, '#93969a'), (0.384, 1.054, 0.068, 0.036, '#86888a'))):
            torno(d, [(r + 0.006, 0.0), (r + 0.006, s * h * 0.42), (r, s * h * 0.62), (r * 0.93, s * h * 0.92), (r * 0.80, s * h), (r * 0.70, s * h * 0.965), (r * 0.30, s * h * 0.965), (0.001, s * h * 0.99)], (s * 0.076, y, z), eje='x', lados=40, fin=METAL, color=tinte, tapas=False, angulo_suave=32.0)
            for i in range(7):
                a = i / 7 * math.tau + 0.3
                torno(d, [(0.001, 0.0), (0.0068, 0.0), (0.0068, s * 0.007), (0.001, s * 0.007)], (s * (0.076 + h * 0.42), y + math.cos(a) * (r + 0.002), z + math.sin(a) * (r + 0.002)), eje='x', lados=6, fin=METAL, color='#b4b7b9', angulo_suave=20.0)
    # Cilindro acostado hacia adelante, con sus aletas y la culata.
    g = -0.20
    c = lambda s, atras=0.0: (0.0, 0.500 + math.cos(g) * s - math.sin(g) * atras, 0.905 + math.sin(g) * s + math.cos(g) * atras)
    caja_bisel(d, c(0.085), (0.100, 0.200, 0.104), (g, 0, 0), 0.024, 2, METAL, '#55575a')
    for i in range(9):
        caja_bisel(d, c(0.012 + i * 0.0108), (0.140, 0.0042, 0.140), (g, 0, 0), 0.0019, 1, METAL, '#8d8f92')
    caja_bisel(d, c(0.118), (0.132, 0.012, 0.132), (g, 0, 0), 0.004, 2, METAL, '#a3a5a7')
    for i in range(5):
        caja_bisel(d, c(0.132 + i * 0.0108), (0.158 - 0.004 * i, 0.0042, 0.150 - 0.003 * i), (g, 0, 0), 0.0019, 1, METAL, '#a6a8aa')
    caja_bisel(d, c(0.202), (0.112, 0.036, 0.116), (g, 0, 0), 0.014, 3, METAL, '#9a9da0')
    for x in (-1, 1):
        q = c(0.186, 0.006)
        torno(d, [(0.040, 0.0), (0.040, x * 0.012), (0.034, x * 0.018), (0.001, x * 0.020)], (x * 0.056, q[1], q[2]), eje='x', lados=26, fin=METAL, color='#a9acae', tapas=False, angulo_suave=30.0)
    for x in (-0.044, 0.044):
        for z in (-0.040, 0.040):
            q = c(0.219, z)
            torno(d, [(0.001, 0.0), (0.008, 0.0), (0.008, 0.007), (0.001, 0.007)], (x, q[1], q[2]), eje='y', giro=(g, 0, 0), lados=6, fin=METAL, color='#c0c3c5', angulo_suave=20.0)
    q = c(0.150, -0.010)
    tubo(d, [(-0.066, q[1], q[2]), (-0.100, q[1] + 0.006, q[2])], [0.0090, 0.0075], lados=10, fin=CAUCHO, color='#1a1a1c')
    tubo(d, curva([(-0.098, q[1] + 0.006, q[2]), (-0.116, q[1] + 0.034, q[2] + 0.030), (-0.070, 0.720, 0.930), (-0.030, 0.740, 0.960)], 12), 0.0038, lados=6, fin=CAUCHO, color='#151517')
    # Carburador, filtro y mangueras.
    torno(d, [(0.020, -0.050), (0.026, -0.030), (0.026, 0.010), (0.032, 0.014), (0.032, 0.040), (0.026, 0.044), (0.026, 0.072)], (0.0, 0.598, 1.010), eje='z', lados=20, fin=METAL, color='#75777a', tapas=False, angulo_suave=30.0)
    caja_bisel(d, (0.0, 0.556, 1.012), (0.056, 0.052, 0.054), (0, 0, 0), 0.010, 2, METAL, '#898b8e')
    torno(d, [(0.030, 0.0), (0.030, 0.030), (0.022, 0.036), (0.001, 0.036)], (0.0, 0.622, 1.012), eje='y', lados=18, fin=METAL, color='#6a6c6f', tapas=False, angulo_suave=30.0)
    tubo(d, curva([(0.030, 0.548, 1.020), (0.056, 0.480, 1.050), (0.070, 0.380, 1.075), (0.070, 0.250, 1.090)], 12), 0.0034, lados=6, fin=CAUCHO, color='#1b1b1d')
    # Exosto cromado con protector.
    cano = curva([(0.022, 0.640, 0.800), (0.036, 0.628, 0.748), (0.064, 0.560, 0.712), (0.092, 0.440, 0.706), (0.108, 0.318, 0.748), (0.112, 0.246, 0.840), (0.116, 0.226, 0.980), (0.128, 0.236, 1.140), (0.146, 0.262, 1.250)], 40)
    tubo(d, cano, 0.0165, lados=16, fin=METAL, color=lambda x, y, z, *n: tuple(mezcla(p, q, clamp((y - 0.42) / 0.20)) for p, q in zip((0.62, 0.61, 0.60), (0.46, 0.37, 0.30))))
    torno(d, [(0.026, 0.0), (0.026, 0.012), (0.018, 0.016)], (0.022, 0.640, 0.792), eje='z', lados=16, fin=METAL, color='#6a6c6f', tapas=False)
    eje = [(0.146, 0.262, 1.250), (0.154, 0.284, 1.330), (0.166, 0.322, 1.480), (0.180, 0.372, 1.680), (0.186, 0.394, 1.770), (0.187, 0.397, 1.784)]
    tubo(d, curva(eje, 18), [mezcla(0.018, 0.047, clamp(i / 5)) if i < 6 else 0.047 if i < 16 else (0.043, 0.034)[i - 16] for i in range(18)], lados=26, fin=METAL, color='#b9bbbc', tapas=True)
    tubo(d, [(0.187, 0.396, 1.778), (0.189, 0.402, 1.802)], 0.015, lados=14, fin=MATE, color='#1a1816')
    for t in (0.36, 0.86):
        p = curva(eje, 60)
        i = int(t * 59)
        tubo(d, [p[i], p[i + 1]], 0.0492, lados=26, fin=METAL, color='#8a8c8e')
    pos, nor = [], []
    p = curva(eje[1:5], 20)
    for i, q in enumerate(p):
        k = 0.70 + 0.30 * math.sin(clamp(i / 19) * math.pi) ** 0.5
        pos.append([(q[0] + math.cos(b * k) * 0.0555, q[1] + math.sin(b * k) * 0.0555, q[2]) for b in [mezcla(-0.55, 0.95, j / 8) for j in range(9)]])
        nor.append([(math.cos(b * k), math.sin(b * k), 0.0) for b in [mezcla(-0.55, 0.95, j / 8) for j in range(9)]])
    malla_cuadricula(d, pos, nor, METAL, CROMO)
    malla_cuadricula(d, [[tuple(v[k] - m[k] * 0.003 for k in range(3)) for v, m in zip(f, g2)] for f, g2 in zip(pos, nor)], [[tuple(-k for k in m) for m in f] for f in nor], METAL, '#55585b')
    for i in (4, 14):
        torno(o.adorno, [(0.001, 0.0), (0.0065, 0.0), (0.0055, 0.004), (0.001, 0.005)], pos[i][4], eje='x', giro=(0, 0, 0.2), lados=12, fin=METAL, color='#5d6063')


def carroceria(o):
    d = o.opaca
    tanque = bulto(d, [seccion(z, w, yt, ym, yl, yb, 0.16 * clamp((0.80 - z) / 0.14), 0.46) for z, w, yt, ym, yl, yb in (
        (0.668, 0.070, 0.915, 0.872, 0.815, 0.782), (0.700, 0.112, 0.948, 0.880, 0.806, 0.762), (0.780, 0.146, 0.972, 0.892, 0.800, 0.746), (0.870, 0.149, 0.968, 0.886, 0.796, 0.744),
        (0.950, 0.118, 0.944, 0.862, 0.794, 0.746), (1.020, 0.098, 0.900, 0.834, 0.790, 0.750), (1.078, 0.088, 0.852, 0.815, 0.786, 0.760))], PROPIA, '#ffffff', 2 if BORRADOR else 3, None, lambda i, j: 0.55 if j == 5 else 0.18 if j == 2 else 0.0)
    pegar = lambda g, corre=0.0010: lambda z, y: (lambda p, n: (tuple(p[k] + n[k] * corre for k in range(3)), n))(*g.lado(z, y))
    calca = lambda g, puntos, tinte, fin=PINTURA, corre=0.0022: panel_2d_sobre_guia(o.sobre, pegar(g, corre), contorno_2d(puntos, 4), paso_uv=0.010, fin=fin, color=tinte, espejo=True, hem_inset=0.0, hem_rad=0.0003, flange_hondo=0.001, volver_borde=False)
    calca(tanque, [(0.688, 0.884, 0.004), (0.760, 0.914, 0.05), (0.870, 0.908, 0.08), (0.965, 0.862, 0.003), (0.860, 0.880, 0.08), (0.770, 0.880, 0.05), (0.700, 0.856, 0.004)], '#d9dcdd')
    calca(tanque, [(0.700, 0.846, 0.004), (0.770, 0.869, 0.05), (0.860, 0.868, 0.08), (0.990, 0.832, 0.003), (0.860, 0.850, 0.08), (0.780, 0.846, 0.05), (0.712, 0.824, 0.004)], '#1d1e21')
    calca(tanque, [(0.930, 0.900, 0.020), (0.985, 0.880, 0.016), (1.036, 0.820, 0.014), (1.010, 0.784, 0.016), (0.960, 0.796, 0.024), (0.924, 0.836, 0.030)], '#131416', MATE, 0.0030)
    torno(o.adorno, [(0.040, -0.004), (0.040, 0.004), (0.036, 0.008), (0.028, 0.0085), (0.026, 0.006), (0.001, 0.006)], (0.0, 0.972, 0.826), eje='y', giro=(-0.04, 0, 0), lados=30, fin=METAL, color='#b9bdc0', tapas=False, angulo_suave=30.0)
    caja_bisel(o.adorno, (0.0, 0.981, 0.838), (0.014, 0.005, 0.022), (0, 0, 0), 0.002, 1, METAL, '#6d7073')
    # Caja del filtro por dentro; tapas laterales del color de la moto con rejillas.
    caja = bulto(d, [seccion(z, w, yt, ym, yl, yb, 0.0, 0.7) for z, w, yt, ym, yl, yb in ((1.050, 0.070, 0.780, 0.730, 0.640, 0.590), (1.080, 0.104, 0.785, 0.728, 0.630, 0.570), (1.180, 0.112, 0.785, 0.728, 0.630, 0.560), (1.300, 0.108, 0.785, 0.735, 0.660, 0.610), (1.390, 0.092, 0.785, 0.745, 0.700, 0.680))], PLASTICO, NEGRO, 2, None, lambda i, j: 0.35 if j in (2, 4) else 0.0)
    panel_2d_sobre_guia(d, pegar(caja, 0.007), contorno_2d([(1.064, 0.764, 0.020), (1.380, 0.768, 0.014), (1.330, 0.712, 0.030), (1.200, 0.634, 0.020), (1.092, 0.626, 0.024), (1.058, 0.690, 0.030)], 6), paso_uv=0.02, fin=PROPIA, color='#ffffff', espejo=True, hem_inset=0.0, hem_rad=0.004, flange_hondo=0.007, flange_color='#0f1012')
    for k in range(5):
        cuna(o.sobre, *[[tuple(p[q] + n[q] * h for q in range(3)) for h, (p, n) in ((0.0066, g), (0.0086, g), (0.0086, f), (0.0066, f))] for g, f in ((caja.lado(z0, y0), caja.lado(z0 + 0.0065, y0)) for z0, y0 in ((1.092 + k * 0.016, 0.655), (1.106 + k * 0.016, 0.700)))], PLASTICO, '#101113', 0.0, espejo=True)
    panel_2d_sobre_guia(o.sobre, pegar(caja, 0.0082), contorno_2d([(1.196, 0.742, 0.004), (1.350, 0.754, 0.003), (1.318, 0.734, 0.004), (1.200, 0.716, 0.004)], 3), paso_uv=0.02, fin=PINTURA, color='#d9dcdd', espejo=True, hem_inset=0.0, hem_rad=0.0003, flange_hondo=0.001, volver_borde=False)
    # Silla de dos puestos con costuras y vivo.
    silla = bulto(d, [seccion(z, w, yt, ym, yl, yb, 0.0, 0.55) for z, w, yt, ym, yl, yb in (
        (1.018, 0.060, 0.846, 0.818, 0.796, 0.780), (1.060, 0.090, 0.826, 0.806, 0.786, 0.770), (1.150, 0.124, 0.814, 0.800, 0.780, 0.766), (1.270, 0.140, 0.824, 0.806, 0.782, 0.768), (1.340, 0.136, 0.858, 0.828, 0.792, 0.774),
        (1.400, 0.130, 0.884, 0.848, 0.804, 0.784), (1.520, 0.120, 0.890, 0.858, 0.820, 0.800), (1.640, 0.102, 0.886, 0.858, 0.832, 0.816), (1.716, 0.072, 0.872, 0.852, 0.838, 0.828))], MATE, '#202022', 2 if BORRADOR else 3, None, lambda i, j: 0.75 if j == 4 else 0.0)
    for z0 in (1.335, 1.640):
        ruta = [silla.arriba(x, z0 + abs(x) * 0.25) for x in [mezcla(-0.105, 0.105, i / 18) for i in range(19)]]
        cordon(o.sobre, [p for p, _ in ruta], [n for _, n in ruta], perfil_redondo(0.0045, 0.0030), MATE, '#38383b', cerrado=False, espejo=False)
    vivo = [silla.lado(z, mezcla(0.788, 0.832, clamp((z - 1.05) / 0.62) ** 1.4)) for z in [mezcla(1.040, 1.690, i / 34) for i in range(35)]]
    cordon(o.sobre, [p for p, _ in vivo], [n for _, n in vivo], perfil_redondo(0.0050, 0.0036), MATE, '#8c8f92', cerrado=False, espejo=True)
    # Cola del color de la moto, stop y agarradera con parrilla.
    cola = bulto(d, [seccion(z, w, yt, ym, yl, yb, 0.0, 0.7) for z, w, yt, ym, yl, yb in ((1.310, 0.100, 0.782, 0.762, 0.738, 0.722), (1.400, 0.124, 0.800, 0.772, 0.742, 0.724), (1.540, 0.118, 0.822, 0.792, 0.758, 0.742), (1.680, 0.094, 0.848, 0.818, 0.786, 0.770), (1.782, 0.066, 0.862, 0.838, 0.808, 0.794))], PROPIA, '#ffffff', 2, lambda i, j: 0.6 if i == 4 else 0.0, lambda i, j: 0.35 if j == 3 else 0.0)
    calca(cola, [(1.420, 0.782, 0.004), (1.560, 0.803, 0.05), (1.740, 0.838, 0.004), (1.560, 0.790, 0.05)], '#d9dcdd')
    bulto(o.adorno, [[(0.0, y1, z), (w * 0.72, y1, z), (w, (y0 + y1) / 2, z - 0.008), (w * 0.72, y0, z), (0.0, y0, z)] for z, w, y0, y1 in ((1.770, 0.060, 0.798, 0.856), (1.798, 0.060, 0.796, 0.856), (1.822, 0.048, 0.802, 0.846))], STOP, '#b3150f', 2, lambda i, j: 0.5)
    parrilla = curva([(0.106, 0.782, 1.470), (0.140, 0.842, 1.500), (0.136, 0.900, 1.600), (0.118, 0.918, 1.740), (0.090, 0.922, 1.860), (0.0, 0.922, 1.886)], 26)
    tubo(d, parrilla + [(-x, y, z) for x, y, z in parrilla[-2::-1]], 0.0095, lados=10, fin=METAL, color='#3a3c3f')
    tubo(d, curva([(0.090, 0.790, 1.640), (0.108, 0.850, 1.690), (0.112, 0.918, 1.752)], 8), 0.0075, lados=8, fin=METAL, color='#3a3c3f', espejo=True)
    for x in (-0.045, 0.0, 0.045):
        tubo(d, [(x, 0.924, 1.700), (x, 0.924, 1.884)], 0.0055, lados=8, fin=METAL, color='#3a3c3f')
    tubo(d, [(-0.122, 0.918, 1.700), (0.122, 0.918, 1.700)], 0.0065, lados=8, fin=METAL, color='#3a3c3f')
    # Guardabarros trasero con la placa colgada.
    guardabarros(o, TRAS, 0.352, 64, 128, 0.068, 0.030, PLASTICO, NEGRO)
    cola2 = [[(0.0, y + 0.006, z), (w, y + 0.004, z), (w + 0.006, y - 0.010, z - 0.006), (w - 0.004, y - 0.014, z - 0.010), (0.0, y - 0.010, z - 0.010)] for y, z, w in ((0.780, 1.690, 0.060), (0.740, 1.785, 0.064), (0.660, 1.850, 0.064), (0.560, 1.912, 0.070), (0.500, 1.950, 0.060))]
    bulto(d, cola2, PLASTICO, NEGRO, 2, lambda i, j: 0.5)
    n = (0.0, 0.42, 0.9075)
    base = lambda x, v, h: (x, 0.622 + v * n[2] + n[1] * h, 1.900 - v * n[1] + n[2] * h)
    caja_bisel(o.adorno, base(0.0, 0.0, 0.0), (0.226, 0.112, 0.008), (-0.4335, 0, 0), 0.003, 1, PLASTICO, '#151618')
    letrero_cuadricula(o.letreros, 'particular', [[base(x, v, 0.0052) for v in (-0.0485, 0.0485)] for x in (-0.1033, 0.1033)], [[n] * 2] * 2)


def exportar(o, r):
    exportar_binario(ARGS[0], o.opaca, o.salon, o.vidrio, o.adorno, r, o.letreros, o.sobre)
    print(QUIEN, *(f'{k}={len(getattr(o, k).idx) // 3}' for k in ('opaca', 'sobre', 'vidrio', 'adorno')), f'rueda={len(r.idx) // 3}')


def construir():
    o = Obra()
    for f in (trompa, farola, manubrio, direccionales, chasis, motor, carroceria):
        f(o)
    if QUIEN != 'moto':
        from quien import vestir
        vestir(o, QUIEN, BORRADOR)
    exportar(o, rueda())


construir()
