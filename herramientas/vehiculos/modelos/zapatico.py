"""Hyundai Atos Prime (2004-2008) en versión taxi bogotano ("zapatico").

Medidas de ficha técnica (Hyundai Atos Prime 1.1 MX facelift, 2004-2008):
  Largo: 3,565 m  |  Ancho (sin espejos): 1,525 m  |  Alto: 1,570 m
  Distancia entre ejes: 2,380 m (eje delantero z=0,680 m, eje trasero z=3,060 m)
  Trocha: 1,316 m adelante / 1,300 m atrás
  Llanta: 155/70 R13 (radio 0,274 m, ancho 0,155 m, rin 13" de acero con 4 pernos 4x100)

Uso: blender -b --factory-startup -P herramientas/vehiculos/modelos/zapatico.py -- <salida.bmv> [--borrador]
"""
import math
import os
import sys
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from taller_blender import (
    CAUCHO, DIRECCIONAL, FAROLA, LED, LENTE, MATE, METAL, PINTURA, PLASTICO,
    PROPIA, STOP, VIDRIO,
    Malla, caja_bisel, clamp, contorno_2d, exportar_binario, letrero_cuadricula,
    malla_cuadricula, mezcla, offset_poligono, panel_2d_sobre_guia, paso, perfil_cinta,
    recortar_poligono_y, subdividir_borde, torno, tubo,
)
from piel import Carta, Piel, cartas, curva_en_carta, curva_en_piel, junta, marco, pestana

L = 3.565
W_HALF = 0.7625
H_ROOF = 1.570
EJE_DEL = 0.680
EJE_TRAS = 3.060
R_LLANTA = 0.274
W_LLANTA = 0.155
R_RIN = 0.172
R_ARCO = 0.316

BORRADOR = '--borrador' in sys.argv
SALIDA = sys.argv[sys.argv.index('--') + 1]


def color_lata_taxi(x, y, z, nx, ny, nz):
    """Desgaste localizado sobre pintura PROPIA (1,1,1 = amarillo intacto).

    Sol suave en techo y capó; desgaste en esquinas del bómper, estribo, filo del capó y manijas.
    """
    r, g, b = 1.0, 1.0, 1.0
    sol = paso(0.75, 1.0, ny) * paso(0.74, 1.56, y)
    r += 0.025 * sol
    g += 0.030 * sol
    b += 0.048 * sol
    bajo = paso(0.32, 0.20, y)
    esq_del = paso(0.34, 0.04, z) * paso(0.46, 0.72, abs(x)) * paso(0.60, 0.25, y)
    esq_tras = paso(3.26, 3.52, z) * paso(0.46, 0.72, abs(x)) * paso(0.60, 0.28, y)
    filo_capo = paso(0.22, 0.10, z) * paso(0.69, 0.74, y) * paso(0.68, 0.0, abs(x))
    man1 = math.hypot(z - 1.845, y - 0.858)
    man2 = math.hypot(z - 2.715, y - 0.888)
    manija = (paso(0.10, 0.022, man1) + paso(0.10, 0.022, man2)) * paso(0.55, 0.85, abs(nx))
    gaste = clamp(bajo * 0.11 + esq_del * 0.09 + esq_tras * 0.08 + filo_capo * 0.08 + manija * 0.09, 0.0, 0.20)
    r *= 1.0 - gaste * 0.82
    g *= 1.0 - gaste * 0.92
    b *= 1.0 - gaste * 0.72
    return (clamp(r), clamp(g), clamp(b))


# ---------------------------------------------------------------------------------------------------------------
# Malla de control. Veintiuna columnas dan la vuelta desde la trompa (x = 0) hasta la cola (x = 0): 0–5 trompa,
# 6–16 costado, 17–20 cola. La columna 3 es el pliegue que baja del paral por el capó, al lado de la parrilla,
# y sigue por el bómper: es lo que le da la cara al zapatico.
# ---------------------------------------------------------------------------------------------------------------
PLIEGUE = 3
Z_BAJO = [0.300, 0.460, 0.680, 0.900, 1.080, 1.500, 2.000, 2.500, 2.800, 3.060, 3.290]
ANCHO_BAJO = [0.938, 0.976, 0.992, 0.997, 1.000, 1.000, 1.000, 0.998, 0.994, 0.986, 0.955]


def y_capo(z):
    """Lomo del capó sobre el eje del carro."""
    return 0.735 + 0.232 * clamp((z - 0.10) / 0.85) ** 0.80


def filas_de_control():
    filas = []

    def baja(xs, zf, yf, y0, y1, zr, yr, frente, corre=0.0):
        """Vuelta completa por debajo del hombro. `frente` son las (x, avance) de las columnas 0–5."""
        fila = [(x, yf + (y0 - yf) * paso(0.30, 0.72, x), zf + dz) for x, dz in frente]
        for z, w in zip(Z_BAJO, ANCHO_BAJO):
            t = clamp((z - 0.9) / 2.0)
            y = mezcla(y0, y1, t)
            if z > 3.0:
                y = mezcla(y1, yr, (z - 3.0) / 0.45)
            fila.append((W_HALF * xs * w, y, z + (corre if z < 0.35 else 0.0)))
        for x, dz, k in ((0.655, 0.098, 0.75), (0.500, 0.030, 0.9), (0.265, 0.007, 1.0), (0.0, 0.0, 1.0)):
            fila.append((x * min(1.0, xs + 0.01), mezcla(y1, yr, k), zr - dz))
        return fila

    bomper = [(0.0, 0.0), (0.120, 0.003), (0.240, 0.007), (0.345, 0.009), (0.462, 0.050), (0.612, 0.136)]
    cara = [(0.0, 0.0), (0.115, 0.006), (0.225, 0.017), (0.330, 0.026), (0.440, 0.088), (0.600, 0.180)]
    filas.append(baja(0.880, 0.120, 0.222, 0.212, 0.212, 3.470, 0.225, bomper))
    filas.append(baja(0.935, 0.048, 0.226, 0.224, 0.224, 3.522, 0.232, bomper))
    filas.append(baja(0.970, 0.014, 0.292, 0.300, 0.300, 3.552, 0.300, bomper))
    filas.append(baja(0.986, 0.000, 0.430, 0.450, 0.455, 3.565, 0.440, bomper))
    filas.append(baja(0.992, 0.010, 0.545, 0.575, 0.590, 3.556, 0.552, bomper))
    filas.append(baja(0.993, 0.048, 0.602, 0.655, 0.690, 3.497, 0.600, cara, 0.02))
    filas.append(baja(0.992, 0.068, 0.664, 0.745, 0.800, 3.478, 0.745, cara, 0.05))

    # Filo del capó adelante, línea de carácter al costado.
    filo = [(0.0, 0.736, 0.098), (0.112, 0.738, 0.103), (0.215, 0.742, 0.115), (0.324, 0.756, 0.132), (0.430, 0.752, 0.182),
            (0.600, 0.778, 0.272), (0.692, 0.804, 0.372), (0.738, 0.828, 0.505), (0.750, 0.848, 0.690), (0.753, 0.862, 0.900),
            (0.754, 0.872, 1.080), (0.754, 0.882, 1.500), (0.754, 0.892, 2.000), (0.752, 0.902, 2.500), (0.748, 0.908, 2.800),
            (0.740, 0.910, 3.060), (0.712, 0.910, 3.285), (0.640, 0.908, 3.372), (0.490, 0.906, 3.432), (0.258, 0.904, 3.452),
            (0.0, 0.904, 3.458)]
    # Base de los vidrios: corta con el parabrisas adelante, con las ventanas al costado y con la luneta atrás.
    base = [(0.0, 0.966, 0.945), (0.172, 0.966, 0.950), (0.342, 0.967, 0.964), (0.508, 0.972, 0.992), (0.558, 0.970, 1.006),
            (0.604, 0.975, 1.026), (0.628, 0.978, 1.044), (0.646, 0.981, 1.064), (0.660, 0.984, 1.088), (0.671, 0.986, 1.115),
            (0.680, 0.987, 1.150), (0.690, 0.992, 1.500), (0.692, 1.000, 2.000), (0.688, 1.008, 2.500), (0.678, 1.012, 2.800),
            (0.662, 1.014, 3.030), (0.634, 1.014, 3.230), (0.572, 1.012, 3.335), (0.440, 1.010, 3.388), (0.232, 1.008, 3.408),
            (0.0, 1.008, 3.413)]
    filas.append(filo)
    for f, alza in ((0.10, 0.52), (0.36, 0.90), (0.70, 0.985)):
        fila = []
        for j, (a, b) in enumerate(zip(filo, base)):
            x, z = mezcla(a[0], b[0], f), mezcla(a[2], b[2], f)
            if j <= 9:
                capo = y_capo(z) - 0.012 * (x / 0.6) ** 2 - (0.017 if j == PLIEGUE + 1 else 0.010 if j > PLIEGUE else 0.0) + (0.007 if j == PLIEGUE else 0.0)
                y = capo if j <= PLIEGUE else mezcla(a[1], max(a[1], capo), paso(0.0, 1.0, clamp(alza + (9 - j) * 0.06)))
            else:
                x = mezcla(a[0], b[0], f ** 1.7)
                y = mezcla(a[1], b[1], (0.30, 0.56, 0.80)[(0.10, 0.36, 0.70).index(f)])
            fila.append((x, y, z))
        filas.append(fila)
    filas.append(base)

    # Cabina: cada fila sube el vidrio. (z y altura adelante, costado, atrás; medio ancho).
    alto = [
        (1.082, 1.102, 1.105, 3.352, 1.120, 0.664),
        (1.232, 1.245, 1.248, 3.283, 1.248, 0.634),
        (1.392, 1.388, 1.386, 3.207, 1.374, 0.597),
        (1.512, 1.482, 1.472, 3.142, 1.466, 0.565),
        (1.590, 1.527, 1.515, 3.070, 1.508, 0.522),
    ]
    z_base = [p[2] for p in base[10:17]]
    z_tope = [1.690, 1.850, 2.080, 2.400, 2.650, 2.830, 2.960]
    for zf, yf, ys, zr, yr, xs in alto:
        t = (yf - 0.966) / (1.527 - 0.966)
        k = xs / 0.690
        fila = []
        for j in range(10):
            x0 = base[j][0]
            x = x0 * mezcla(1.0, 0.792, t)
            dz = (base[j][2] - 0.945) * mezcla(1.0, 0.66, t)
            fila.append((x, mezcla(yf, ys, paso(0.30, 0.66, x0)), zf + dz))
        for q in range(7):
            u = (z_base[q] - 1.15) / 2.08
            comba = 1.0 - 0.030 * max(0.0, u - 0.62) ** 2 / 0.14 - (0.018 if q == 0 else 0.0)
            fila.append((xs * comba, mezcla(ys, yr, max(0.0, u - 0.5) * 1.2), mezcla(z_base[q], z_tope[q], t)))
        for q, (x, dz) in enumerate(((0.572, 0.078), (0.440, 0.025), (0.232, 0.005), (0.0, 0.0))):
            fila.append((x * k * 1.0, yr, zr - dz * mezcla(1.0, 1.35, t)))
        filas.append(fila)
    riel = filas[-1]
    lomo = []
    for px, py, pz in riel:
        lomo.append((0.0, y_techo(pz), pz))
    filas.append([(px * 0.58, mezcla(py, y_techo(pz), 0.74), pz + (0.014 if pz < 1.7 else 0.0)) for px, py, pz in riel])
    filas.append(lomo)
    return filas


def y_techo(z):
    """Lomo del techo: sube suave desde el parabrisas y cae apenas hacia la cola."""
    if z < 2.15:
        return 1.570 - 0.032 * ((2.15 - z) / 0.60) ** 2
    return 1.570 - 0.046 * ((z - 2.15) / 0.94) ** 2


def relieve(p, n):
    """Labio de los pasos de rueda y pliegue de la puerta."""
    x, y, z = p
    if abs(x) < 0.56 or y > 0.82 or y < 0.2:
        return (0.0, 0.0, 0.0)
    sale = 0.0
    for ze in (EJE_DEL, EJE_TRAS):
        d = math.hypot(z - ze, y - R_LLANTA)
        if R_ARCO - 0.05 < d < R_ARCO + 0.085:
            sale = max(sale, 0.013 * paso(R_ARCO + 0.085, R_ARCO + 0.018, d) * paso(0.20, 0.30, y))
    return (math.copysign(sale * abs(n[0]), x), 0.0, 0.0)


def construir_piel():
    def por_fila(i, j):
        if i == 4 and (j < 6 or j > 16):  # repisa del bómper
            return 0.45
        if i == 5 and (j < 6 or j > 16):
            return 0.35
        if i == 7:  # filo del capó y línea de carácter
            return 0.42 if j < 6 else 0.30
        if i == 11:
            return 0.30
        return 0.0

    def por_columna(i, j):
        if j == PLIEGUE and 6 <= i <= 10:
            return 0.72
        if j == PLIEGUE and 2 <= i < 6:
            return 0.55
        return 0.0

    return Piel(filas_de_control(), por_fila, por_columna, nivel=2 if BORRADOR else 3, relieve=relieve)


def s_arco(y, delante):
    """Dónde corta el paso de rueda la altura `y`, medido en la carta de la esquina."""
    dz = math.sqrt(max(0.0, R_ARCO * R_ARCO - (y - R_LLANTA) ** 2))
    if delante:
        return math.atan2(0.745, max(0.04, 0.62 - (EJE_DEL - dz))) * 0.72
    return math.atan2(0.740, max(0.04, EJE_TRAS + dz - 2.98)) * 0.72


def hundido(p, n, h):
    return tuple(p[k] - n[k] * h for k in range(3))


def cuenco(malla, carta, contorno, foco, radio, hondo, color, fin=METAL, vueltas=7, facetas=0, marca=0.0030, espejo=True, adentro=0.0, prende=None):
    """Reflector: nace en el contorno de la farola y se va volviendo un plato redondo alrededor del foco. `prende` es el acabado del plato."""
    borde = subdividir_borde(offset_poligono(contorno, adentro) if adentro else list(contorno), 0.012)
    m = len(borde)
    aros = []
    for i in range(vueltas + 1):
        t = i / vueltas
        cierra, redondo = t ** 0.9, paso(0.0, 0.85, t)
        aro = []
        for u, v in borde:
            du, dv = u - foco[0], v - foco[1]
            d = math.hypot(du, dv) or 1e-6
            plato = radio * mezcla(1.9, 0.30, t)
            k = mezcla(1.0 - 0.80 * cierra, min(plato / d, 1.0 - 0.10 * t), redondo)
            a, b = foco[0] + du * k, foco[1] + dv * k
            p, n = carta.punto(a, b)
            h = 0.007 + hondo * (1.0 - (1.0 - t) ** 1.9)
            if facetas:
                h += marca * abs(((a * facetas) % 1.0) - 0.5) * 2.0 * (1.0 - t) ** 0.5
            aro.append(Vector(hundido(p, n, h)))
        aros.append(aro)
    frente = Vector(carta.punto(*foco)[1])
    gp, gn = [], []
    for i in range(vueltas + 1):
        fp, fn = [], []
        for k in range(m + 1):
            q = k % m
            nr = (aros[i][(q + 1) % m] - aros[i][(q - 1) % m]).cross(aros[min(i + 1, vueltas)][q] - aros[max(i - 1, 0)][q])
            nr = nr.normalized() if nr.length > 1e-9 else frente.copy()
            fp.append(tuple(aros[i][q]))
            fn.append(tuple(nr if nr.dot(frente) >= 0 else -nr))
        gp.append(fp)
        gn.append(fn)
    luz = 2 if prende is not None else vueltas
    malla_cuadricula(malla, gp[:luz + 1], gn[:luz + 1], fin, color, espejo=espejo)
    if prende is not None:
        malla_cuadricula(malla, gp[luz:], gn[luz:], prende, color, espejo=espejo)
    c = sum(aros[-1], Vector((0, 0, 0))) / m
    malla_cuadricula(malla, [gp[-1], [tuple(c)] * (m + 1)], [[tuple(frente)] * (m + 1)] * 2, fin if prende is None else prende, color, espejo=espejo)
    return c, frente


def bombillo(malla, centro, frente, r, sale, fin, color, espejo=True):
    """Casquete redondo que mira para donde mira la farola."""
    rumbo = math.atan2(-frente.x, -frente.z)
    torno(malla, [(r, 0.0), (r * 0.94, -sale * 0.45), (r * 0.66, -sale * 0.82), (0.001, -sale)], tuple(centro), eje='z',
          giro=(0.0, rumbo, 0.0), lados=18, fin=fin, color=color, espejo=espejo, tapas=False)


def construir_carroceria(opaca, sobre, vidrio, adorno, letreros, piel):
    g = piel.guia
    c = cartas(g)
    lado, frente, atras, parab, luneta, encima = (c[k] for k in ('lado', 'frente', 'atras', 'parabrisas', 'luneta', 'encima'))
    lata = color_lata_taxi
    NEGRO, GOMA = '#17181b', '#111215'

    # ---- Contornos ----------------------------------------------------------------------------------------------
    farola = contorno_2d([(0.462, 0.616, 0.022), (0.720, 0.646, 0.05), (0.905, 0.712, 0.034), (0.925, 0.790, 0.022),
                          (0.740, 0.764, 0.08), (0.560, 0.744, 0.05), (0.408, 0.733, 0.016)], segs_esq=5)
    parrilla = contorno_2d([(-0.262, 0.622, 0.030), (0.0, 0.616, 0.2), (0.262, 0.622, 0.030), (0.366, 0.722, 0.014),
                            (0.0, 0.713, 0.2), (-0.366, 0.722, 0.014)], segs_esq=5)
    boca = contorno_2d([(-0.600, 0.272, 0.03), (0.0, 0.262, 0.2), (0.600, 0.272, 0.03), (0.700, 0.368, 0.03),
                        (0.40, 0.362, 0.03), (0.0, 0.358, 0.1), (-0.40, 0.362, 0.03), (-0.700, 0.368, 0.03)], segs_esq=4)
    stop = contorno_2d([(0.606, 0.628, 0.018), (0.785, 0.624, 0.030), (0.850, 0.690, 0.040), (0.826, 0.880, 0.05),
                        (0.752, 0.978, 0.030), (0.652, 0.966, 0.020)], segs_esq=5)
    nicho = contorno_2d([(-0.215, 0.672, 0.016), (0.215, 0.672, 0.016), (0.240, 0.862, 0.018), (-0.240, 0.862, 0.018)], segs_esq=4)
    ventana_del = contorno_2d([(1.300, 1.012, 0.020), (1.958, 1.020, 0.022), (1.985, 1.442, 0.030), (1.720, 1.436, 0.06),
                               (1.545, 1.310, 0.05)], segs_esq=5)
    ventana_tras = contorno_2d([(2.062, 1.022, 0.022), (2.848, 1.034, 0.040), (2.770, 1.300, 0.08), (2.610, 1.428, 0.06),
                                (2.085, 1.443, 0.026)], segs_esq=5)
    parabrisas = contorno_2d([(-0.556, 0.998, 0.030), (0.0, 0.984, 0.3), (0.556, 0.998, 0.030), (0.448, 1.456, 0.040),
                              (0.0, 1.474, 0.3), (-0.448, 1.456, 0.040)], segs_esq=6)
    vidrio_tras = contorno_2d([(-0.520, 1.034, 0.036), (0.0, 1.028, 0.3), (0.520, 1.034, 0.036), (0.448, 1.420, 0.045),
                               (0.0, 1.432, 0.3), (-0.448, 1.420, 0.045)], segs_esq=6)

    # ---- Recortes -----------------------------------------------------------------------------------------------
    arco = Carta(lado.punto, lado.plano, lambda p, n: p[0] > 0.40)
    pasos = {}
    for ze in (EJE_DEL, EJE_TRAS):
        vuelta = [(ze + math.cos(a) * R_ARCO, R_LLANTA + math.sin(a) * R_ARCO) for a in [mezcla(-0.28, math.pi + 0.28, i / 44) for i in range(45)]]
        piel.recortar(arco, vuelta + [(ze - R_ARCO * 0.9, 0.05), (ze + R_ARCO * 0.9, 0.05)])
        pasos[ze] = [lado.punto(z, y) for z, y in vuelta if y > 0.222]
    b_vd, b_vt = piel.recortar(lado, ventana_del), piel.recortar(lado, ventana_tras)
    b_pb, b_ln = piel.recortar(parab, parabrisas), piel.recortar(luneta, vidrio_tras)
    b_fa, b_pa, b_bo = piel.recortar(frente, farola), piel.recortar(frente, parrilla), piel.recortar(frente, boca)
    b_st, b_ni = piel.recortar(atras, stop), piel.recortar(luneta, nicho)
    piel.exportar(opaca, lata)

    # ---- Pasos de rueda -----------------------------------------------------------------------------------------
    for borde in pasos.values():
        pestana(opaca, borde, 0.030, PROPIA, lata, cerrado=False)
        marco(sobre, borde, perfil_cinta(0.007, 0.0022, 0.012), PROPIA, lata, cerrado=False)

    # ---- Vidrios ------------------------------------------------------------------------------------------------
    def poner_vidrio(carta, contorno, borde, espejo, color='#12191c', cinta=0.020, serigrafia=0.0, hundir=0.007):
        pestana(opaca, borde, 0.014, PROPIA, lata, espejo=espejo)
        panel_2d_sobre_guia(vidrio, carta.punto, contorno, paso_uv=0.055, fin=VIDRIO, color=color, espejo=espejo,
                            hem_inset=0.0, hem_rad=0.0, flange_hondo=0.0, offset_n=-hundir, volver_borde=False)
        if serigrafia:
            dentro = [carta.punto(u, v) for u, v in subdividir_borde(offset_poligono(contorno, serigrafia * 0.5 + 0.004), 0.03)]
            marco(sobre, dentro, perfil_cinta(serigrafia, 0.0008, 0.002), PINTURA, '#0a0b0d', hundir=hundir + 0.0015, espejo=espejo)
        marco(sobre, borde, perfil_cinta(cinta, 0.0028, 0.010), CAUCHO, GOMA, hundir=0.0, espejo=espejo)

    def color_parab(x, y, z, nx, ny, nz):
        banda = paso(1.365, 1.448, y)
        return (mezcla(0.07, 0.04, banda), mezcla(0.10, 0.28, banda), mezcla(0.11, 0.14, banda))

    poner_vidrio(lado, ventana_del, b_vd, True, cinta=0.015)
    poner_vidrio(lado, ventana_tras, b_vt, True, cinta=0.015)
    poner_vidrio(parab, parabrisas, b_pb, False, color=color_parab, cinta=0.022, serigrafia=0.034)
    poner_vidrio(luneta, vidrio_tras, b_ln, False, cinta=0.020, serigrafia=0.026)

    # Rasqueta de las ventanas y divisor de la ventana de atrás.
    for z0, z1, y0, y1 in ((1.285, 1.972, 1.006, 1.014), (2.050, 2.856, 1.016, 1.028)):
        marco(sobre, curva_en_carta(lado, [(z0, y0), (mezcla(z0, z1, 0.5), mezcla(y0, y1, 0.5)), (z1, y1)], tramo=0.05),
              perfil_cinta(0.020, 0.005, 0.006), CAUCHO, NEGRO, cerrado=False)
    marco(sobre, curva_en_carta(lado, [(2.640, 1.026), (2.632, 1.22), (2.618, 1.424)], tramo=0.04),
          perfil_cinta(0.018, 0.004, 0.012), PLASTICO, NEGRO, cerrado=False)
    # Triángulo negro donde se para el espejo.
    vela = contorno_2d([(1.190, 1.006, 0.010), (1.292, 1.008, 0.006), (1.500, 1.268, 0.012), (1.478, 1.272, 0.010)], segs_esq=3)
    panel_2d_sobre_guia(sobre, lado.punto, vela, paso_uv=0.04, fin=PLASTICO, color=NEGRO, espejo=True, hem_inset=0.0,
                        hem_rad=0.002, flange_hondo=0.0, offset_n=0.0026)

    # ---- Juntas -------------------------------------------------------------------------------------------------
    def j(curva, **k):
        junta(sobre, curva, lata, **k)

    puerta_del = [(1.030, 0.292), (1.024, 0.520), (1.030, 0.760), (1.046, 0.930), (1.120, 1.010), (1.290, 1.150),
                  (1.470, 1.310), (1.640, 1.435), (1.800, 1.484), (2.018, 1.490)]
    j(curva_en_carta(lado, puerta_del))
    j(curva_en_carta(lado, [(2.022, 0.296), (2.022, 0.70), (2.024, 1.10), (2.018, 1.490)]))
    puerta_tras = [(2.018, 1.490), (2.330, 1.488), (2.560, 1.474), (2.720, 1.402), (2.850, 1.240), (2.922, 1.060), (2.930, 0.930),
                   (2.880, 0.790), (2.795, 0.680), (2.722, 0.540), (2.698, 0.420), (2.690, 0.300)]
    j(curva_en_carta(lado, puerta_tras))
    j(curva_en_carta(lado, [(1.030, 0.292), (1.50, 0.292), (2.10, 0.296), (2.690, 0.300)]))
    # Capó: cruza sobre la parrilla y las farolas, dobla en la esquina y sube por el hombro hasta el paral.
    medio_capo = [(0.0, 0.740, 0.100), (0.215, 0.746, 0.117), (0.330, 0.756, 0.142), (0.470, 0.766, 0.200), (0.585, 0.786, 0.274),
                  (0.655, 0.820, 0.372), (0.676, 0.865, 0.520), (0.672, 0.915, 0.720), (0.648, 0.956, 0.930), (0.600, 0.974, 1.010)]
    j(curva_en_piel(g, medio_capo))
    # Bómper delantero: de la farola al paso de rueda.
    j(curva_en_carta(frente, [(0.905, 0.706), (0.960, 0.640), (s_arco(0.590, True) - 0.02, 0.588)]))
    j(curva_en_carta(frente, [(0.268, 0.618), (0.360, 0.610), (0.462, 0.612)]))
    # Portón: baja por el paral, bordea el stop y cierra sobre el bómper.
    porton = [luneta.punto(*q)[0] for q in ((0.0, 0.612), (0.20, 0.612), (0.380, 0.613))]
    porton += [atras.punto(*q)[0] for q in ((0.560, 0.616), (0.588, 0.650), (0.594, 0.780), (0.622, 0.920), (0.640, 0.978), (0.688, 1.008))]
    porton += [luneta.punto(*q)[0] for q in ((0.570, 1.080), (0.540, 1.250), (0.498, 1.410), (0.440, 1.478), (0.30, 1.490), (0.0, 1.494))]
    j(curva_en_piel(g, porton))
    # Bómper trasero.
    j(curva_en_carta(atras, [(0.560, 0.614), (0.780, 0.606), (0.900, 0.606), (s_arco(0.600, False) - 0.02, 0.602)]))
    # Tapa de la gasolina.
    tapa = contorno_2d([(3.130, 0.735, 0.03), (3.255, 0.735, 0.03), (3.250, 0.860, 0.03), (3.128, 0.860, 0.03)], segs_esq=5)
    junta(sobre, [lado.punto(*q) for q in subdividir_borde(tapa, 0.02)], lata, ancho=0.0036, cerrada=True, espejo=False)

    # ---- Farolas ------------------------------------------------------------------------------------------------
    pestana(opaca, b_fa, 0.050, PLASTICO, '#1b1c1f')
    marco(sobre, b_fa, perfil_cinta(0.0075, 0.0018, 0.010), CAUCHO, '#0d0e10')
    corte = 0.742
    principal = [q for q in farola if q[0] <= corte]
    k = max(range(len(principal)), key=lambda i: math.dist(principal[i], principal[(i + 1) % len(principal)]) if principal[i][0] > 0.65 and principal[(i + 1) % len(principal)][0] > 0.65 else 0.0)
    principal = principal[:k + 1] + [(corte - 0.018, 0.654), (corte + 0.004, 0.758)] + principal[k + 1:]
    esquina = [(corte - 0.006, 0.656)] + [q for q in farola if q[0] > corte] + [(corte + 0.016, 0.760)]
    panel_2d_sobre_guia(opaca, frente.punto, farola, paso_uv=0.05, fin=METAL, color='#aeb4b8', espejo=True, hem_inset=0.0,
                        hem_rad=0.0, flange_hondo=0.0, offset_n=-0.050, volver_borde=False)
    ce, no = cuenco(opaca, frente, principal, (0.598, 0.688), 0.040, 0.050, '#e6ebee', facetas=36, adentro=0.005, prende=FAROLA)
    bombillo(adorno, ce, no, 0.0165, 0.016, FAROLA, '#f3ead6')
    bombillo(adorno, ce + no * 0.017, no, 0.0125, 0.007, METAL, '#d8dde0')
    ce, no = cuenco(opaca, frente, esquina, (0.826, 0.716), 0.026, 0.034, '#e2e7ea', facetas=50, adentro=0.005, prende=DIRECCIONAL)
    bombillo(adorno, ce, no, 0.013, 0.020, DIRECCIONAL, '#e0861c')
    # Pared que separa la direccional.
    marco(adorno, [(hundido(p, n, 0.004), n) for p, n in curva_en_carta(frente, [(corte - 0.014, 0.654), (corte + 0.010, 0.759)], False)],
          perfil_cinta(0.007, 0.001, 0.030), METAL, '#c9ced2', cerrado=False)
    panel_2d_sobre_guia(vidrio, frente.punto, farola, paso_uv=0.035, fin=LENTE, color='#eef3f5', espejo=True, hem_inset=0.002,
                        hem_rad=0.0, flange_hondo=0.0, offset_n=0.0010, volver_borde=False)

    # ---- Parrilla -----------------------------------------------------------------------------------------------
    pestana(opaca, b_pa, 0.045, PLASTICO, '#101114', espejo=False)
    panel_2d_sobre_guia(opaca, frente.punto, parrilla, paso_uv=0.06, fin=MATE, color='#050506', espejo=False, hem_inset=0.0,
                        hem_rad=0.0, flange_hondo=0.0, offset_n=-0.045, volver_borde=False)
    marco(adorno, [frente.punto(*q) for q in subdividir_borde(offset_poligono(parrilla, 0.006), 0.03)], perfil_cinta(0.009, 0.0035, 0.008),
          METAL, '#d5dadd', espejo=False)

    def lama(contorno, y, hundir, alto_l, fin, color, malla):
        cruces = []
        for a, b in zip(contorno, contorno[1:] + contorno[:1]):
            if (a[1] - y) * (b[1] - y) < 0:
                cruces.append(a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]))
        if len(cruces) < 2:
            return
        s0, s1 = min(cruces) + 0.004, max(cruces) - 0.004
        curva = [frente.punto(mezcla(s0, s1, i / 22), y) for i in range(23)]
        marco(malla, curva, perfil_cinta(alto_l, 0.004, 0.016), fin, color, hundir=hundir, espejo=False, cerrado=False)

    for y in (0.640, 0.658, 0.676, 0.694):
        lama(parrilla, y, 0.016, 0.0085, PLASTICO, '#1c1d21', sobre)
    for s in [mezcla(-0.30, 0.30, i / 10) for i in range(11)]:
        marco(sobre, [frente.punto(s, y) for y in (0.622, 0.650, 0.680, 0.712)], perfil_cinta(0.005, 0.001, 0.010), PLASTICO, '#131417',
              hundir=0.026, espejo=False, cerrado=False)

    # ---- Boca del bómper con exploradoras -----------------------------------------------------------------------
    pestana(opaca, b_bo, 0.055, PLASTICO, '#1a1b1e', espejo=False)
    marco(sobre, b_bo, perfil_cinta(0.010, 0.0022, 0.010), PLASTICO, '#1d1e22', espejo=False)
    panel_2d_sobre_guia(opaca, frente.punto, boca, paso_uv=0.07, fin=MATE, color='#08080a', espejo=False, hem_inset=0.0,
                        hem_rad=0.0, flange_hondo=0.0, offset_n=-0.055, volver_borde=False)
    for y in (0.286, 0.306, 0.326, 0.346):
        lama(contorno_2d([(-0.45, 0.255), (0.45, 0.255), (0.47, 0.372), (-0.47, 0.372)]), y, 0.022, 0.008, PLASTICO, '#1b1c20', sobre)
    for s in (0.470,):
        marco(sobre, [frente.punto(s, y) for y in (0.268, 0.300, 0.340, 0.366)], perfil_cinta(0.016, 0.004, 0.040), PLASTICO, '#1a1b1f',
              hundir=0.008, cerrado=False)
    p, n = frente.punto(0.565, 0.320)
    rumbo = math.atan2(-n[0], -n[2])
    torno(adorno, [(0.046, -0.004), (0.044, -0.012), (0.037, -0.012), (0.034, 0.010), (0.012, 0.026), (0.001, 0.027)],
          hundido(p, n, 0.024), eje='z', giro=(0.0, rumbo * 0.55, 0.0), lados=28, fin=METAL, color='#dfe5e8', espejo=True, tapas=False)
    torno(adorno, [(0.011, 0.016), (0.009, 0.000), (0.001, -0.002)], hundido(p, n, 0.024), eje='z', giro=(0.0, rumbo * 0.55, 0.0), lados=12,
          fin=FAROLA, color='#efe6d2', espejo=True, tapas=False)
    torno(vidrio, [(0.037, -0.010), (0.022, -0.016), (0.001, -0.018)], hundido(p, n, 0.024), eje='z', giro=(0.0, rumbo * 0.55, 0.0), lados=24,
          fin=LENTE, color='#eef3f5', espejo=True, tapas=False)

    # Boceles negros de los bómperes.
    marco(sobre, curva_en_carta(frente, [(0.520, 0.512), (0.70, 0.516), (0.86, 0.522), (s_arco(0.525, True) - 0.03, 0.526)], tramo=0.03),
          perfil_cinta(0.040, 0.009, 0.004), PLASTICO, '#1a1b1e', cerrado=False, clavar=0.010)
    sb = s_arco(0.510, False) - 0.03
    marco(sobre, curva_en_carta(atras, [(-sb, 0.508), (-0.5, 0.504), (0.0, 0.502), (0.5, 0.504), (sb, 0.508)], tramo=0.03),
          perfil_cinta(0.040, 0.009, 0.004), PLASTICO, '#1a1b1e', cerrado=False, clavar=0.010, espejo=False)
    # Faldón negro bajo la trompa.
    marco(sobre, curva_en_piel(g, [(-0.60, 0.232, 0.20), (-0.34, 0.232, 0.08), (0.0, 0.230, 0.05), (0.34, 0.232, 0.08), (0.60, 0.232, 0.20)], 0.04),
          perfil_cinta(0.026, 0.004, 0.030), PLASTICO, '#141518', cerrado=False, espejo=False)

    # ---- Stops --------------------------------------------------------------------------------------------------
    pestana(opaca, b_st, 0.040, PLASTICO, '#1b1c1f')
    marco(sobre, b_st, perfil_cinta(0.0075, 0.0018, 0.010), CAUCHO, '#0d0e10')
    dentro = offset_poligono(stop, 0.005)
    for y0, y1, fin_c, fondo, lente in ((0.862, 0.985, STOP, '#c81c14', '#b81410'), (0.786, 0.858, DIRECCIONAL, '#e88a18', '#e07c12'),
                                        (0.712, 0.782, METAL, '#e8eef1', '#eef4f6'), (0.610, 0.708, STOP, '#a81510', '#a3120e')):
        banda = recortar_poligono_y(dentro, y0, y1)
        cx, cy = sum(q[0] for q in banda) / len(banda), sum(q[1] for q in banda) / len(banda)
        cuenco(opaca, atras, banda, (cx, cy), 0.024, 0.020, fondo, fin=fin_c, vueltas=5, facetas=70, marca=0.0022, adentro=0.001)
        panel_2d_sobre_guia(vidrio, atras.punto, banda, paso_uv=0.030, fin=LENTE, color=lente, espejo=True, hem_inset=0.0, hem_rad=0.0,
                            flange_hondo=0.0, offset_n=0.0012, volver_borde=False)
    for y in (0.710, 0.784, 0.860):
        cr = sorted(a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) for a, b in zip(dentro, dentro[1:] + dentro[:1]) if (a[1] - y) * (b[1] - y) < 0)
        marco(adorno, [atras.punto(mezcla(cr[0], cr[-1], i / 8), y) for i in range(9)], perfil_cinta(0.0045, 0.002, 0.018), PLASTICO, '#151619',
              cerrado=False)

    # ---- Portón: nicho de la placa, manija, tercer stop y limpiabrisas --------------------------------------------
    pestana(opaca, b_ni, 0.022, PROPIA, lata, espejo=False)
    panel_2d_sobre_guia(opaca, luneta.punto, nicho, paso_uv=0.05, fin=PROPIA, color=lata, espejo=False, hem_inset=0.0, hem_rad=0.0,
                        flange_hondo=0.0, offset_n=-0.022, volver_borde=False)
    p, n = luneta.punto(0.0, 0.884)
    caja_bisel(opaca, (0.0, 0.880, p[2] + 0.008), (0.46, 0.034, 0.034), (0.08, 0, 0), 0.007, 2, PLASTICO, '#16171a')
    torno(adorno, [(0.001, 0.0), (0.009, 0.0), (0.009, 0.008), (0.007, 0.009), (0.001, 0.009)], (0.165, 0.880, p[2] + 0.022), eje='z', lados=12,
          fin=METAL, color='#8f9397')
    p, n = luneta.punto(0.0, 1.462)
    caja_bisel(opaca, (0.0, 1.462, p[2] + 0.004), (0.24, 0.024, 0.022), (-0.30, 0, 0), 0.004, 2, PLASTICO, '#121316')
    caja_bisel(adorno, (0.0, 1.462, p[2] + 0.013), (0.21, 0.014, 0.009), (-0.30, 0, 0), 0.002, 1, STOP, '#c81812')
    p, n = luneta.punto(0.0, 1.030)
    torno(adorno, [(0.001, 0.0), (0.015, 0.0), (0.013, 0.018), (0.001, 0.018)], (0.0, 1.022, p[2]), eje='z', lados=12, fin=PLASTICO, color='#141517')
    brazo = [luneta.punto(mezcla(0.0, -0.34, i / 6), mezcla(1.026, 1.062, i / 6)) for i in range(7)]
    tubo(adorno, [tuple(p[q] + n[q] * 0.012 for q in range(3)) for p, n in brazo], [0.005, 0.0042, 0.0038, 0.0035, 0.0032, 0.003, 0.0028], lados=5,
         fin=PLASTICO, color='#131417')
    tubo(adorno, [tuple(p[q] + n[q] * 0.002 + (0.012 if q == 1 else 0.0) for q in range(3)) for p, n in brazo[1:]], 0.0038, lados=5, fin=CAUCHO, color='#141517')

    # ---- Techo: goteros, antena; cuello del capó: rejilla y plumillas ----------------------------------------------
    marco(sobre, curva_en_carta(encima, [(0.470, 1.600), (0.502, 1.740), (0.522, 2.050), (0.520, 2.450), (0.502, 2.800), (0.470, 3.040)], tramo=0.05),
          perfil_cinta(0.013, 0.0032, 0.006), CAUCHO, '#141518', cerrado=False)
    p, _ = encima.punto(-0.40, 1.640)
    caja_bisel(adorno, (p[0], p[1] + 0.006, p[2]), (0.018, 0.016, 0.036), (0.25, 0, 0), 0.003, 1, PLASTICO, '#151618')
    tubo(adorno, [(p[0], p[1] + 0.012, p[2] + 0.005), (p[0] - 0.012, p[1] + 0.21, p[2] + 0.22), (p[0] - 0.022, p[1] + 0.37, p[2] + 0.42)],
         [0.0038, 0.0024, 0.0018], lados=6, fin=PLASTICO, color='#151618')
    cuello = [g.cerca((x, 0.978, 0.955 + 0.16 * x * x)) for x in [mezcla(-0.560, 0.560, i / 24) for i in range(25)]]
    marco(sobre, cuello, perfil_cinta(0.052, 0.0035, 0.006), PLASTICO, '#151619', cerrado=False, espejo=False)
    for x0, x1 in ((-0.46, -0.10), (0.10, 0.46)):
        for d in (-0.012, 0.0, 0.012):
            marco(sobre, [(tuple(q[k_] + (0.0, 0.0036, d)[k_] for k_ in range(3)), n) for q, n in
                          [g.cerca((x, 0.978, 0.955 + 0.16 * x * x)) for x in [mezcla(x0, x1, i / 8) for i in range(9)]]],
                  perfil_cinta(0.005, 0.0012, 0.002), MATE, '#050506', cerrado=False, espejo=False)

    def plumilla(x0, x1, y0, y1):
        caja_bisel(adorno, tuple(a + b for a, b in zip(parab.punto(x0, y0)[0], (0.0, -0.004, -0.010))), (0.026, 0.020, 0.028), (0.4, 0, 0), 0.004, 1, PLASTICO, '#121316')
        brazo, goma = [], []
        for i in range(8):
            t = i / 7.0
            p, n = parab.punto(mezcla(x0, x1, t), mezcla(y0, y1, t))
            brazo.append(tuple(p[q] + n[q] * (0.010 if i < 6 else 0.004) for q in range(3)))
            p, n = parab.punto(mezcla(x0, x1, 0.22 + 0.78 * t), mezcla(y0 + 0.016, y1 + 0.012, 0.22 + 0.78 * t))
            goma.append(tuple(p[q] - n[q] * 0.003 for q in range(3)))
        tubo(adorno, brazo, [0.005, 0.0044, 0.004, 0.0037, 0.0034, 0.0032, 0.003, 0.0026], lados=6, fin=PLASTICO, color='#111215')
        tubo(adorno, goma, 0.0038, lados=5, fin=CAUCHO, color='#141518')

    plumilla(-0.45, 0.02, 1.000, 1.056)
    plumilla(0.03, 0.48, 0.992, 1.050)

    # ---- Costado: boceles, manijas, espejos y direccional ----------------------------------------------------------
    for z0, z1 in ((1.046, 2.006), (2.040, 2.700)):
        marco(sobre, curva_en_carta(lado, [(z0, 0.520), (mezcla(z0, z1, 0.5), 0.526), (z1, 0.532)], tramo=0.05), perfil_cinta(0.042, 0.009, 0.004),
              PLASTICO, '#1a1b1e', cerrado=False, clavar=0.010)
    for zm, ym in ((1.905, 0.842), (2.790, 0.858)):
        p, n = lado.punto(zm, ym)
        cubeta = contorno_2d([(zm - 0.068, ym - 0.026, 0.024), (zm + 0.068, ym - 0.026, 0.024), (zm + 0.068, ym + 0.026, 0.024), (zm - 0.068, ym + 0.026, 0.024)], segs_esq=5)
        panel_2d_sobre_guia(sobre, lado.punto, cubeta, paso_uv=0.03, fin=PLASTICO, color='#101114', espejo=True, hem_inset=0.0, hem_rad=0.0015,
                            flange_hondo=0.0, offset_n=0.0016)
        caja_bisel(sobre, (p[0] + 0.012, ym + 0.007, zm), (0.014, 0.024, 0.118), (0, 0, 0), 0.0065, 3, PLASTICO, '#1b1c20', espejo=True)
        if zm < 2.0:
            torno(adorno, [(0.001, 0.0), (0.0075, 0.0), (0.0075, 0.004), (0.001, 0.004)], (p[0] + 0.003, ym - 0.045, zm + 0.040), eje='x', lados=12,
                  fin=METAL, color='#969a9f', espejo=True)
    p, n = lado.punto(0.930, 0.735)
    caja_bisel(adorno, (p[0] + 0.001, p[1], p[2]), (0.010, 0.022, 0.044), (0, 0, 0), 0.004, 2, DIRECCIONAL, '#e0861c', espejo=True)
    p, _ = lado.punto(1.285, 1.052)
    caja_bisel(opaca, (p[0] + 0.036, p[1] - 0.012, p[2] - 0.006), (0.090, 0.030, 0.050), (0, 0.18, -0.15), 0.009, 3, PLASTICO, '#16171a', espejo=True)
    caja_bisel(opaca, (p[0] + 0.122, p[1] + 0.016, p[2] + 0.004), (0.158, 0.112, 0.084), (0, 0.22, 0.04), 0.036, 5, PLASTICO, '#1a1b1f', espejo=True)
    caja_bisel(adorno, (p[0] + 0.126, p[1] + 0.016, p[2] + 0.044), (0.128, 0.084, 0.006), (0, 0.22, 0.04), 0.0028, 1, METAL, '#c4d0d8', espejo=True)

    # ---- Por debajo ---------------------------------------------------------------------------------------------
    for ze, x_lim, y_gp in ((EJE_DEL, 0.48, 0.215), (EJE_TRAS, 0.49, 0.228)):
        gp, gn = [], []
        for xv in (x_lim, 0.742):
            rp, rn = [], []
            for ia in range(29):
                ang = mezcla(math.pi + 0.15, -0.15, ia / 28)
                rp.append((xv, R_LLANTA + math.sin(ang) * (R_ARCO + 0.004), ze + math.cos(ang) * (R_ARCO + 0.004)))
                rn.append((0.0, -math.sin(ang), -math.cos(ang)))
            gp.append(rp)
            gn.append(rn)
        malla_cuadricula(opaca, gp, gn, PLASTICO, '#111214', espejo=True)
        caja_bisel(opaca, (x_lim, R_LLANTA + 0.08, ze), (0.016, R_ARCO * 1.45, R_ARCO * 2.05), (0, 0, 0), 0.004, 1, PLASTICO, '#0e0f11', espejo=True)
        caja_bisel(opaca, (0.650, y_gp, ze + R_ARCO + 0.006), (0.165, 0.110, 0.008), (-0.10, 0.0, 0.0), 0.003, 1, CAUCHO, '#151618', espejo=True)
    caja_bisel(opaca, (0.0, 0.212, 1.87), (1.36, 0.024, 1.70), (0, 0, 0), 0.006, 1, MATE, '#101113')
    caja_bisel(opaca, (0.0, 0.218, 1.80), (0.92, 0.024, 3.24), (0, 0, 0), 0.006, 1, MATE, '#101113')
    tubo(opaca, [(-0.56, 0.255, EJE_TRAS), (0.56, 0.255, EJE_TRAS)], 0.022, lados=8, fin=METAL, color='#2b2c2f')
    tubo(opaca, [(-0.54, 0.255, EJE_DEL), (0.54, 0.255, EJE_DEL)], 0.020, lados=8, fin=METAL, color='#2b2c2f')
    torno(opaca, [(0.001, 0.0), (0.062, 0.01), (0.062, 0.26), (0.001, 0.27)], (0.41, 0.212, 3.08), eje='z', lados=14, fin=METAL, color='#4e4d4b', tapas=False)
    torno(opaca, [(0.021, 0.0), (0.021, 0.20), (0.018, 0.202), (0.018, 0.12)], (0.42, 0.200, 3.34), eje='z', giro=(-0.05, 0.0, 0.0), lados=16,
          fin=METAL, color='#8f9296', tapas=False)

    # ---- Placas -------------------------------------------------------------------------------------------------
    p, _ = frente.punto(0.0, 0.450)
    zp = p[2] - 0.010
    caja_bisel(adorno, (0.0, 0.452, zp), (0.352, 0.176, 0.012), (0, 0, 0), 0.003, 1, PLASTICO, '#151618')
    letrero_cuadricula(letreros, 'placa', [[(0.165, 0.377, zp - 0.0075), (0.165, 0.527, zp - 0.0075)], [(-0.165, 0.377, zp - 0.0075), (-0.165, 0.527, zp - 0.0075)]],
                       [[(0.0, 0.0, -1.0)] * 2] * 2)
    p, _ = luneta.punto(0.0, 0.765)
    zp = p[2] - 0.014
    caja_bisel(adorno, (0.0, 0.765, zp), (0.352, 0.166, 0.010), (0, 0, 0), 0.003, 1, PLASTICO, '#151618')
    letrero_cuadricula(letreros, 'placa', [[(-0.165, 0.690, zp + 0.0065), (-0.165, 0.840, zp + 0.0065)], [(0.165, 0.690, zp + 0.0065), (0.165, 0.840, zp + 0.0065)]],
                       [[(0.0, 0.0, 1.0)] * 2] * 2)

    def calcomania(evalua, u0, u1, v0, v1, margen, nu, nv):
        """Rectángulo blanco con la placa pintada, pegado a la lata."""
        gb, nb, gl, nl = [], [], [], []
        for i in range(nu):
            fb, mb, fl, ml = [], [], [], []
            for k_ in range(nv):
                tu, tv = i / (nu - 1), k_ / (nv - 1)
                p, n = evalua(mezcla(u0, u1, tu), mezcla(v0, v1, tv))
                fb.append(tuple(p[q] + n[q] * 0.0014 for q in range(3)))
                mb.append(n)
                p, n = evalua(mezcla(u0 + margen * math.copysign(1, u1 - u0), u1 - margen * math.copysign(1, u1 - u0), tu),
                              mezcla(v0 + margen * math.copysign(1, v1 - v0), v1 - margen * math.copysign(1, v1 - v0), tv))
                fl.append(tuple(p[q] + n[q] * 0.0026 for q in range(3)))
                ml.append(n)
            gb.append(fb)
            nb.append(mb)
            gl.append(fl)
            nl.append(ml)
        malla_cuadricula(adorno, gb, nb, PINTURA, '#eeece4', espejo=False)
        letrero_cuadricula(letreros, 'placa', gl, nl)

    calcomania(lambda z, y: g.lado(z, y, 1.0), 2.64, 2.16, 0.612, 0.812, 0.010, 7, 5)
    calcomania(lambda z, y: g.lado(z, y, -1.0), 2.16, 2.64, 0.612, 0.812, 0.010, 7, 5)
    calcomania(encima.punto, -0.34, 0.34, 2.44, 2.12, 0.014, 9, 6)


def construir_interior(salon, adorno, g):
    """Salón completo del taxi Atos Prime: tablero perfilado, relojes visibles por el timón,
    consola, sillas, carteras de puerta con manivela, taxímetro digital, aviso LIBRE, rosario y tarjetón."""
    caja_bisel(salon, (0.0, 0.315, 1.98), (1.28, 0.030, 1.92), (0, 0, 0), 0.005, 1, MATE, '#18181a')
    caja_bisel(salon, (-0.31, 0.334, 1.38), (0.44, 0.008, 0.52), (0, 0, 0), 0.003, 1, CAUCHO, '#111214')
    caja_bisel(salon, (0.31, 0.334, 1.38), (0.44, 0.008, 0.52), (0, 0, 0), 0.003, 1, CAUCHO, '#111214')
    caja_bisel(salon, (0.0, 0.62, 1.00), (1.28, 0.62, 0.03), (0.15, 0, 0), 0.006, 1, MATE, '#131416')
    caja_bisel(salon, (0.0, 0.62, 3.24), (1.16, 0.62, 0.03), (-0.12, 0, 0), 0.006, 1, MATE, '#16171a')
    caja_bisel(salon, (0.0, 0.945, 3.04), (1.14, 0.024, 0.36), (0.04, 0, 0), 0.008, 1, MATE, '#26262a')

    # Túnel central, palanca de cambios de 5 vel. y freno de mano
    caja_bisel(salon, (0.0, 0.42, 1.72), (0.185, 0.19, 1.18), (0, 0, 0), 0.024, 2, PLASTICO, '#1e2024')
    torno(salon, [(0.056, 0.0), (0.046, 0.035), (0.036, 0.075), (0.022, 0.115), (0.012, 0.140)],
          (0.0, 0.51, 1.48), eje='y', giro=(0.12, 0, 0), lados=12, fin=CAUCHO, color='#151619')
    tubo(salon, [(0.0, 0.63, 1.495), (0.0, 0.745, 1.518)], 0.008, lados=8, fin=METAL, color='#82868c')
    torno(salon, [(0.001, 0.0), (0.020, 0.008), (0.025, 0.024), (0.023, 0.044), (0.015, 0.056), (0.001, 0.059)],
          (0.0, 0.735, 1.515), eje='y', giro=(0.12, 0, 0), lados=14, fin=PLASTICO, color='#1a1b1e')
    caja_bisel(salon, (0.0, 0.545, 1.84), (0.032, 0.034, 0.24), (0.28, 0, 0), 0.010, 2, PLASTICO, '#18191c')
    torno(adorno, [(0.001, 0.0), (0.007, 0.0), (0.007, 0.014), (0.001, 0.014)],
          (0.0, 0.578, 1.725), eje='z', giro=(-0.28, 0, 0), lados=10, fin=METAL, color='#a4a8ad')

    for xp, hp in ((-0.41, 0.055), (-0.31, 0.055), (-0.21, 0.075)):
        tubo(salon, [(xp, 0.58, 1.13), (xp, 0.43, 1.18)], 0.006, lados=6, fin=METAL, color='#3a3c40')
        caja_bisel(salon, (xp, 0.425, 1.185), (0.046, hp, 0.014), (-0.35, 0, 0), 0.003, 1, CAUCHO, '#151618')

    # Tablero estilizado (con cuadro de relojes nítido visible por el arco del timón)
    caja_bisel(salon, (0.0, 0.835, 1.13), (1.26, 0.185, 0.34), (0.08, 0, 0), 0.045, 3, PLASTICO, '#2a2d33')
    caja_bisel(salon, (0.34, 0.690, 1.21), (0.52, 0.165, 0.22), (0.14, 0, 0), 0.018, 2, PLASTICO, '#32353b')
    caja_bisel(adorno, (0.34, 0.742, 1.322), (0.095, 0.022, 0.014), (0, 0, 0), 0.004, 1, PLASTICO, '#151619')
    # Visera curva + 3 relojes analógicos visibles
    caja_bisel(salon, (-0.315, 0.935, 1.175), (0.36, 0.088, 0.22), (0.10, 0, 0), 0.036, 3, PLASTICO, '#23262b')
    caja_bisel(salon, (-0.315, 0.902, 1.258), (0.31, 0.088, 0.020), (-0.22, 0, 0), 0.008, 1, MATE, '#0a0b0d')
    for x_r, r_r in ((-0.315, 0.039), (-0.402, 0.025), (-0.228, 0.025)):
        torno(adorno, [(r_r - 0.004, 0.0), (r_r, 0.0), (r_r, 0.012), (r_r - 0.004, 0.012)],
              (x_r, 0.902, 1.267), eje='z', giro=(-0.22, 0, 0), lados=18, fin=METAL, color='#b6bcc4', tapas=False)
        torno(adorno, [(0.001, 0.003), (r_r - 0.005, 0.003)],
              (x_r, 0.902, 1.267), eje='z', giro=(-0.22, 0, 0), lados=16, fin=LED, color='#3a7554', tapas=False)
        caja_bisel(adorno, (x_r + r_r * 0.16, 0.905, 1.273), (r_r * 0.65, 0.004, 0.003), (-0.22, 0, 0.65), 0.001, 1, LED, '#ff5422')

    # Consola central: salidas de aire, radio estéreo y 3 perillas
    caja_bisel(salon, (0.0, 0.768, 1.295), (0.255, 0.245, 0.045), (-0.18, 0, 0), 0.012, 2, PLASTICO, '#1d1f23')
    for xa, ya, za in ((-0.062, 0.855, 1.312), (0.062, 0.855, 1.312), (-0.54, 0.855, 1.265), (0.54, 0.855, 1.265)):
        caja_bisel(adorno, (xa, ya, za), (0.095, 0.050, 0.018), (-0.16, 0, 0), 0.004, 1, PLASTICO, '#121316')
        for dy in (-0.014, 0.0, 0.014):
            caja_bisel(adorno, (xa, ya + dy, za + 0.008), (0.082, 0.005, 0.008), (-0.16, 0, 0), 0.001, 1, PLASTICO, '#34373d')
    caja_bisel(adorno, (0.0, 0.780, 1.320), (0.182, 0.052, 0.014), (-0.18, 0, 0), 0.003, 1, PLASTICO, '#111215')
    caja_bisel(adorno, (0.008, 0.783, 1.327), (0.088, 0.022, 0.004), (-0.18, 0, 0), 0.001, 1, LED, '#2e7ac4')
    for xk in (-0.068, 0.0, 0.068):
        torno(adorno, [(0.001, 0.0), (0.017, 0.0), (0.015, 0.016), (0.001, 0.016)],
              (xk, 0.706, 1.318), eje='z', giro=(-0.18, 0, 0), lados=14, fin=PLASTICO, color='#3a3d44')
    caja_bisel(adorno, (0.0, 0.822, 1.322), (0.026, 0.016, 0.010), (-0.18, 0, 0), 0.002, 1, STOP, '#c41e18')

    # Timón de 3 radios + columna + palancas
    vx, vy, vz = -0.315, 0.875, 1.445
    inc = -0.40
    pts_aro = [
        (vx + math.cos(i / 32 * math.tau) * 0.178,
         vy + math.sin(i / 32 * math.tau) * 0.178 * math.cos(inc),
         vz + math.sin(i / 32 * math.tau) * 0.178 * math.sin(inc))
        for i in range(32)
    ]
    tubo(salon, pts_aro, 0.0155, lados=10, fin=CAUCHO, color='#18191d', cerrado=True)
    caja_bisel(salon, (vx, vy - 0.006, vz - 0.008), (0.125, 0.095, 0.044), (inc, 0, 0), 0.016, 2, PLASTICO, '#25272c')
    for ang_r, largo_r in ((0.18, 0.15), (math.pi - 0.18, 0.15), (-math.pi / 2, 0.145)):
        dx, dy = math.cos(ang_r) * largo_r, math.sin(ang_r) * largo_r
        p_mid = (vx + dx * 0.5, vy + dy * 0.5 * math.cos(inc), vz + dy * 0.5 * math.sin(inc) - 0.008)
        caja_bisel(salon, p_mid, (0.042 if abs(dx) < 0.05 else 0.125, 0.115 if abs(dx) < 0.05 else 0.036, 0.022),
                   (inc, 0, 0), 0.006, 2, PLASTICO, '#2b2e34')
    tubo(salon, [(vx, vy, vz - 0.02), (vx, vy - 0.095, vz - 0.25)], [0.042, 0.048], lados=12, fin=PLASTICO, color='#1a1b1f')
    tubo(adorno, [(vx - 0.038, vy - 0.022, vz - 0.065), (vx - 0.145, vy + 0.008, vz - 0.060)], [0.006, 0.008], lados=6, fin=PLASTICO, color='#151618')
    tubo(adorno, [(vx + 0.038, vy - 0.022, vz - 0.065), (vx + 0.145, vy + 0.008, vz - 0.060)], [0.006, 0.008], lados=6, fin=PLASTICO, color='#151618')

    # Sillas delanteras + banca trasera
    def silla_delantera(sx):
        caja_bisel(salon, (sx, 0.555, 1.72), (0.44, 0.115, 0.48), (0.08, 0, 0), 0.036, 3, MATE, '#4a4842')
        for b_s in (-1.0, 1.0):
            caja_bisel(salon, (sx + b_s * 0.205, 0.595, 1.74), (0.095, 0.095, 0.44), (0.08, 0, 0), 0.032, 2, MATE, '#2f2e2d')
        caja_bisel(salon, (sx, 0.895, 1.985), (0.42, 0.56, 0.105), (-0.22, 0, 0), 0.038, 3, MATE, '#4a4842')
        for b_s in (-1.0, 1.0):
            caja_bisel(salon, (sx + b_s * 0.195, 0.875, 1.960), (0.090, 0.44, 0.115), (-0.22, 0, 0), 0.032, 2, MATE, '#2f2e2d')
        for b_s in (-0.068, 0.068):
            tubo(salon, [(sx + b_s, 1.15, 2.04), (sx + b_s, 1.255, 2.062)], 0.006, lados=8, fin=METAL, color='#a6aab0')
        caja_bisel(salon, (sx, 1.295, 2.070), (0.235, 0.155, 0.095), (-0.16, 0, 0), 0.034, 3, MATE, '#3a3836')
        for b_s in (-0.15, 0.15):
            caja_bisel(salon, (sx + b_s, 0.415, 1.74), (0.028, 0.17, 0.36), (0, 0, 0), 0.005, 1, METAL, '#252629')

    silla_delantera(-0.315)
    silla_delantera(0.315)

    caja_bisel(salon, (0.0, 0.585, 2.55), (1.16, 0.135, 0.48), (0.06, 0, 0), 0.042, 3, MATE, '#44423e')
    caja_bisel(salon, (0.0, 0.910, 2.835), (1.14, 0.56, 0.115), (-0.20, 0, 0), 0.042, 3, MATE, '#44423e')
    for xh in (-0.34, 0.34):
        for b_s in (-0.06, 0.06):
            tubo(salon, [(xh + b_s, 1.16, 2.885), (xh + b_s, 1.245, 2.905)], 0.006, lados=8, fin=METAL, color='#a6aab0')
        caja_bisel(salon, (xh, 1.285, 2.912), (0.225, 0.145, 0.088), (-0.16, 0, 0), 0.032, 3, MATE, '#383634')

    # Carteras interiores de puertas (inserto claro en tela, apoyabrazos, manija plateada y manivela)
    for z_p, l_p in ((1.51, 0.88), (2.42, 0.72)):
        caja_bisel(salon, (0.655, 0.675, z_p), (0.048, 0.56, l_p), (0, 0, 0), 0.014, 2, PLASTICO, '#303339', espejo=True)
        caja_bisel(salon, (0.633, 0.755, z_p), (0.016, 0.24, l_p * 0.78), (0, 0, 0), 0.006, 1, MATE, '#595750', espejo=True)
        caja_bisel(salon, (0.616, 0.685, z_p + 0.04), (0.062, 0.055, l_p * 0.44), (0, 0, 0), 0.015, 2, PLASTICO, '#202227', espejo=True)
        caja_bisel(adorno, (0.623, 0.840, z_p - l_p * 0.24), (0.018, 0.036, 0.095), (0, 0, 0), 0.004, 1, METAL, '#9ca0a7', espejo=True)
        zm_v = z_p - l_p * 0.12
        caja_bisel(adorno, (0.613, 0.635, zm_v), (0.018, 0.020, 0.078), (0.5, 0, 0), 0.005, 1, PLASTICO, '#1c1d21', espejo=True)
        torno(adorno, [(0.001, 0.0), (0.011, 0.0), (0.011, -0.024), (0.001, -0.024)],
              (0.608, 0.618, zm_v - 0.030), eje='x', lados=10, fin=PLASTICO, color='#141517', espejo=True)
        caja_bisel(salon, (0.622, 0.495, z_p - 0.04), (0.042, 0.11, l_p * 0.56), (0, 0, 0), 0.008, 1, PLASTICO, '#24262b', espejo=True)

    # Parales interiores, cielorraso, parasoles, luz de techo y espejo retrovisor
    def adentro(z, y, h):
        p, n = g.lado(z, y, 1.0)
        return hundido(p, n, h)

    for ruta, r, tono in (([(1.130, 1.000), (1.330, 1.180), (1.520, 1.340), (1.700, 1.460)], 0.022, '#66635d'),
                          ([(2.020, 0.460), (2.020, 0.980), (2.018, 1.250), (2.016, 1.470)], 0.030, '#45464a'),
                          ([(2.985, 1.060), (2.940, 1.210), (2.860, 1.390)], 0.040, '#66635d')):
        tubo(salon, [adentro(z, y, r + 0.030) for z, y in ruta], r, lados=8, fin=PLASTICO, color=tono, espejo=True)
    # Cielorraso: la misma curva del techo, dos dedos más abajo.
    gp, gn = [], []
    for i in range(9):
        fila = [g.arriba(mezcla(-0.455, 0.455, i / 8), mezcla(1.690, 2.960, k / 10)) for k in range(11)]
        gp.append([hundido(p, n, 0.030) for p, n in fila])
        gn.append([tuple(-q for q in n) for _, n in fila])
    malla_cuadricula(salon, gp, gn, MATE, '#8e8b82')
    for xs in (-0.25, 0.25):
        caja_bisel(salon, (xs, 1.480, 1.690), (0.34, 0.014, 0.130), (-0.16, 0, 0), 0.006, 2, MATE, '#807d75')
    caja_bisel(salon, (0.0, 1.486, 2.02), (0.11, 0.018, 0.075), (0, 0, 0), 0.005, 1, PLASTICO, '#6e6c66')
    caja_bisel(adorno, (0.0, 1.478, 2.02), (0.075, 0.008, 0.048), (0, 0, 0), 0.002, 1, PLASTICO, '#d9d1bd')

    tubo(adorno, [(0.0, 1.445, 1.485), (0.0, 1.385, 1.495)], 0.007, lados=6, fin=PLASTICO, color='#151618')
    caja_bisel(adorno, (0.0, 1.372, 1.510), (0.215, 0.056, 0.022), (0, 0, 0), 0.008, 2, PLASTICO, '#18191c')
    caja_bisel(adorno, (0.0, 1.372, 1.521), (0.198, 0.044, 0.003), (0, 0, 0), 0.002, 1, METAL, '#bcc7ce')

    # Taxímetro digital orientado hacia el conductor + 3 botoncitos, aviso "LIBRE", rosario y tarjetón
    caja_bisel(adorno, (0.045, 0.962, 1.165), (0.142, 0.058, 0.068), (-0.12, 0.36, 0), 0.007, 2, PLASTICO, '#121316')
    caja_bisel(adorno, (0.033, 0.968, 1.198), (0.104, 0.026, 0.005), (-0.12, 0.36, 0), 0.001, 1, LED, '#ff3a18')
    for xb, cb in ((-0.025, '#2fa84f'), (0.0, '#eab61a'), (0.025, '#d63024')):
        caja_bisel(adorno, (0.033 + xb * math.cos(0.36), 0.946, 1.198 - xb * math.sin(0.36)),
                   (0.014, 0.008, 0.006), (-0.12, 0.36, 0), 0.001, 1, PINTURA, cb)
    caja_bisel(adorno, (0.435, 1.005, 1.045), (0.155, 0.056, 0.028), (-0.15, -0.10, 0), 0.006, 2, PLASTICO, '#141518')
    caja_bisel(adorno, (0.436, 1.006, 1.030), (0.134, 0.036, 0.005), (-0.15, -0.10, 0), 0.002, 1, LED, '#ff4518')
    tubo(adorno, [
        (0.0, 1.385, 1.495), (-0.015, 1.30, 1.500), (-0.009, 1.225, 1.502),
        (0.0, 1.195, 1.502), (0.009, 1.225, 1.502), (0.015, 1.30, 1.500), (0.0, 1.385, 1.495),
    ], 0.0032, lados=6, fin=PLASTICO, color='#5c2818')
    caja_bisel(adorno, (0.0, 1.168, 1.502), (0.005, 0.032, 0.004), (0, 0, 0), 0.001, 1, METAL, '#c5a24a')
    caja_bisel(adorno, (0.0, 1.174, 1.502), (0.020, 0.005, 0.004), (0, 0, 0), 0.001, 1, METAL, '#c5a24a')
    caja_bisel(adorno, (0.315, 0.945, 2.048), (0.215, 0.285, 0.006), (-0.22, 0, 0), 0.002, 1, PINTURA, '#f0e9d2')
    caja_bisel(adorno, (0.315, 1.055, 2.072), (0.195, 0.038, 0.007), (-0.22, 0, 0), 0.001, 1, PINTURA, '#e6b214')


def construir_rueda():
    """Rueda 155/70 R13 de calle del Hyundai Atos Prime:
    - Llanta circular lisa con hombro redondeado, 4 canales de lluvia y bloques de labrado a ras
    - Rin de lámina estampada de 13" con 12 ventanas circulares biseladas, 4 pernos (4x100), copa y válvula
    - Disco ventilado, mordaza detallada y lámina guardapolvo interior."""
    m = Malla()
    r = R_LLANTA
    h = W_LLANTA * 0.5
    rin = R_RIN
    lados_llanta = 48 if BORRADOR else 72

    perfil_llanta = [
        (rin + 0.002, -h * 0.84), (rin + 0.015, -h * 0.96), (rin + 0.050, -h * 1.032),
        (r - 0.036, -h * 0.985), (r - 0.013, -h * 0.87), (r - 0.004, -h * 0.76),
    ]
    for g in (-0.50, -0.17, 0.17, 0.50):
        perfil_llanta.extend([
            (r - 0.0025, h * (g - 0.052)), (r - 0.0095, h * (g - 0.038)),
            (r - 0.0095, h * (g + 0.038)), (r - 0.0025, h * (g + 0.052)),
        ])
    perfil_llanta.extend([
        (r - 0.004, h * 0.76), (r - 0.013, h * 0.87), (r - 0.036, h * 0.985),
        (r - 0.050, h * 1.012), (rin + 0.052, h * 1.036), (rin + 0.022, h * 0.998),
        (rin + 0.012, h * 0.955), (rin + 0.002, h * 0.84),
    ])
    torno(m, perfil_llanta, (0, 0, 0), eje='x', lados=lados_llanta, fin=CAUCHO, color='#1b1c1f', tapas=False, angulo_suave=55.0)

    n_tacos = 36 if BORRADOR else 52
    for i in range(n_tacos):
        a = (i / n_tacos) * math.tau
        for lado_h, desf in ((-1.0, 0.0), (1.0, math.pi / n_tacos)):
            ah = a + desf
            r_b = r - 0.0052
            caja_bisel(m, (lado_h * h * 0.67, math.cos(ah) * r_b, math.sin(ah) * r_b),
                       (h * 0.30, 0.006, 0.022), (ah, 0.0, 0.0), 0.0015, 1, CAUCHO, '#1a1b1e', angulo_suave=32.0)
        r_c = r - 0.0032
        caja_bisel(m, (0.0, math.cos(a) * r_c, math.sin(a) * r_c),
                   (h * 0.24, 0.0045, 0.021), (a, 0.0, 0.0), 0.0012, 1, CAUCHO, '#1b1c1f', angulo_suave=32.0)

    perfil_barril = [
        (rin + 0.004, h * 0.85), (rin + 0.009, h * 0.90), (rin + 0.005, h * 0.935),
        (rin - 0.008, h * 0.935), (rin - 0.014, h * 0.84), (rin - 0.018, h * 0.45),
        (rin - 0.024, -h * 0.15), (rin - 0.020, -h * 0.82), (rin + 0.004, -h * 0.85),
    ]
    torno(m, perfil_barril, (0, 0, 0), eje='x', lados=lados_llanta, fin=METAL, color='#8f9397', tapas=False, angulo_suave=42.0)

    def plato_x(q):
        t = clamp(q / rin)
        bajada = -0.026 * math.sin(clamp((t - 0.25) / 0.72) * math.pi)
        centro = 0.014 * paso(0.45, 0.22, t)
        return h * 0.76 + bajada + centro

    r_plato = rin - 0.011
    n_borde = 60
    ext_rin = [(math.cos(i / n_borde * math.tau) * r_plato, math.sin(i / n_borde * math.tau) * r_plato) for i in range(n_borde)]
    huecos_rin = []
    for k in range(12):
        ang0 = (k / 12.0) * math.tau
        ca, sa = math.cos(ang0), math.sin(ang0)
        huecos_rin.append([
            (ca * (0.118 + math.cos(j / 12 * math.tau) * 0.0135) - sa * math.sin(j / 12 * math.tau) * 0.0165,
             sa * (0.118 + math.cos(j / 12 * math.tau) * 0.0135) + ca * math.sin(j / 12 * math.tau) * 0.0165)
            for j in range(12)
        ])

    def ev_plato(u, v):
        q = math.hypot(u, v)
        xq = plato_x(q)
        dq = (plato_x(q + 0.002) - plato_x(max(0.0, q - 0.002))) / 0.004
        nx, ny, nz = (1.0, -dq * (u / q), -dq * (v / q)) if q > 1e-5 else (1.0, 0.0, 0.0)
        l = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        return ((xq, u, v), (nx / l, ny / l, nz / l))

    panel_2d_sobre_guia(
        m, ev_plato, ext_rin, huecos=huecos_rin, paso_uv=0.022 if not BORRADOR else 0.032,
        fin=METAL, color='#94989c', espejo=False, hem_inset=0.0, hem_rad=0.0025, flange_hondo=0.014,
        flange_color='#3b3d40', flange_fin=METAL,
    )

    for k in range(4):
        a = (k / 4.0) * math.tau + math.pi * 0.25
        cy, cz = math.cos(a) * 0.050, math.sin(a) * 0.050
        xb = plato_x(0.050)
        torno(m, [(0.008, 0.0), (0.0135, 0.0), (0.0135, 0.004), (0.009, 0.004)],
              (xb - 0.001, cy, cz), eje='x', lados=12, fin=METAL, color='#45474a', tapas=False)
        torno(m, [(0.001, 0.0), (0.0095, 0.0), (0.0095, 0.013), (0.0075, 0.016), (0.001, 0.016)],
              (xb + 0.001, cy, cz), eje='x', lados=6, fin=METAL, color='#bec3c8', angulo_suave=20.0)

    torno(m, [(0.001, 0.016), (0.021, 0.015), (0.027, 0.010), (0.028, -0.004)],
          (plato_x(0.0), 0.0, 0.0), eje='x', lados=20, fin=PLASTICO, color='#1b1c20', tapas=False)
    torno(m, [(0.001, 0.0), (0.005, 0.0), (0.004, 0.020), (0.0048, 0.021), (0.0048, 0.029), (0.001, 0.029)],
          (h * 0.65, rin - 0.024, 0.0), eje='x', giro=(0.0, 0.0, -0.35), lados=8, fin=CAUCHO, color='#16171a')

    r_disco = 0.118
    torno(m, [(0.020, h * 0.25), (0.064, h * 0.25), (0.066, h * 0.05), (0.066, -h * 0.06)],
          (0, 0, 0), eje='x', lados=24, fin=METAL, color='#52504c', tapas=False)
    torno(m, [
        (0.065, h * 0.06), (r_disco, h * 0.06), (r_disco, h * 0.02),
        (r_disco - 0.006, h * 0.02), (r_disco - 0.006, -h * 0.02),
        (r_disco, -h * 0.02), (r_disco, -h * 0.06), (0.065, -h * 0.06),
    ], (0, 0, 0), eje='x', lados=32, fin=METAL, color='#9a9894', tapas=False, angulo_suave=25.0)
    torno(m, [(0.025, -h * 0.22), (r_disco + 0.016, -h * 0.26), (r_disco + 0.016, -h * 0.30), (0.025, -h * 0.26)],
          (0, 0, 0), eje='x', lados=24, fin=MATE, color='#131416', tapas=False)
    caja_bisel(m, (h * 0.04, 0.028, r_disco - 0.014), (0.068, 0.112, 0.064), (0.24, 0, 0), 0.009, 2, METAL, '#5c5852')
    caja_bisel(m, (h * 0.18, 0.028, r_disco - 0.010), (0.022, 0.088, 0.048), (0.24, 0, 0), 0.005, 2, METAL, '#736e66')
    for dy_c in (-0.032, 0.032):
        torno(m, [(0.001, 0.0), (0.006, 0.0), (0.006, 0.010), (0.001, 0.010)],
              (h * 0.26, 0.028 + dy_c, r_disco - 0.010), eje='x', lados=8, fin=METAL, color='#9ea2a6')
    return m


def construir():
    opaca, sobre, salon, vidrio, adorno = Malla(), Malla(), Malla(), Malla(), Malla()
    letreros = []
    piel = construir_piel()
    construir_carroceria(opaca, sobre, vidrio, adorno, letreros, piel)
    construir_interior(salon, adorno, piel.guia)
    rueda = construir_rueda()
    exportar_binario(SALIDA, opaca, salon, vidrio, adorno, rueda, letreros, sobre)
    print(
        f'zapatico.py: opaca={len(opaca.idx)//3} sobre={len(sobre.idx)//3} salon={len(salon.idx)//3} '
        f'vidrio={len(vidrio.idx)//3} adorno={len(adorno.idx)//3} '
        f'rueda={len(rueda.idx)//3} letreros={len(letreros)}'
    )


if __name__ == '__main__':
    construir()
