"""Quien va en la moto: chaqueta impermeable, chaleco con el número, jean, botas, guantes y casco cerrado."""
import math

import bmesh
from cuerpos import bola, bulto, coser, cuna, curva, pliegues, reflejar, tripa
from taller_blender import (CAUCHO, MATE, METAL, PINTURA, PLASTICO, V, caja_bisel, clamp, contorno_2d, cordon, letrero_cuadricula, malla_cuadricula, mezcla,
                            panel_2d_sobre_guia, paso, perfil_cinta, perfil_redondo, tubo)

HOMBRO, CODO, MUNECA = (0.180, 1.384, 1.092), (0.318, 1.172, 1.000), (0.338, 1.082, 0.812)
CADERA, RODILLA, TOBILLO = (0.090, 0.878, 1.165), (0.186, 0.768, 0.738), (0.176, 0.440, 0.985)
CABEZA = (0.0, 1.612, 1.020)
VESTIR = {
    'motociclista': dict(chaqueta='#2b3340', vivo='#7f8b95', chaleco='#23252a', jean='#3d4b63', bota='#1f1c19', casco='#c7cbcd', raya='#a8231c', raya2='#1c1d20'),
    'domicilio': dict(chaqueta='#2e3036', vivo='#d9672c', chaleco=None, jean='#2b2d33', bota='#d8d6cf', casco='#1b1c1f', raya='#d8602a', raya2='#e3e4e2', maleta='#d9622a'),
}


def tono(hexa, claro=1.0):
    return tuple(clamp(int(hexa[i:i + 2], 16) / 255 * claro) for i in (1, 3, 5))


def pantalon(o, c, grano):
    # Pliegues de sentarse: en la ingle, detrás de la rodilla y amontonados sobre la bota.
    pierna = pliegues((0.10, 0.6, 0.035, 1.2, 0.007), (0.19, 1.2, 0.030, 1.0, 0.005), (0.40, -1.6, 0.030, 0.9, 0.006), (0.46, -1.4, 0.026, 1.0, 0.008), (0.53, -1.5, 0.026, 1.0, 0.007), (0.62, -1.9, 0.030, 0.9, 0.005),
                      (0.80, 0.3, 0.022, 1.6, 0.004), (0.87, 2.4, 0.020, 1.8, 0.006), (0.93, 0.2, 0.018, 1.8, 0.007))
    eje = [(0.072, 0.888, 1.200), CADERA, (0.146, 0.834, 0.940), RODILLA, (0.190, 0.640, 0.800), (0.182, 0.520, 0.915), (0.176, 0.420, 1.000)]
    izq = tripa(eje, [(0.098, 0.098), (0.100, 0.098), (0.086, 0.084), (0.068, 0.070), (0.062, 0.066), (0.058, 0.066), (0.060, 0.068)], pierna, 30, 70)
    nalga = bola((0.0, 0.888, 1.190), (0.168, 0.092, 0.140))
    cintura = tripa([(0.0, 0.880, 1.190), (0.0, 0.960, 1.186), (0.0, 1.010, 1.180)], [(0.160, 0.128), (0.160, 0.122), (0.156, 0.116)], None, 30, 12)
    base = tono(c['jean'])

    def tela(x, y, z, nx, ny, nz):
        muslo = paso(0.45, 1.0, ny) * paso(1.08, 0.80, z) * paso(0.66, 0.78, y)
        suela = paso(0.56, 0.42, y)
        k = 1.0 + 0.24 * muslo - 0.20 * suela
        return tuple(clamp(b * k) for b in base)
    g = coser(o.opaca, [izq, reflejar(izq), nalga, cintura], MATE, tela, grano, 2)
    for s in (-1, 1):
        costura = [g.rayo((s * 0.6, y, z), (-s, 0, 0)) for z, y in curva([(1.13, 0.90), (1.00, 0.865), (0.86, 0.812), (0.762, 0.770)], 22)]
        costura = [q for q in costura if q]
        cordon(o.sobre, [p for p, _ in costura], [n for _, n in costura], perfil_redondo(0.0036, 0.0016), MATE, c['jean'], cerrado=False, espejo=False)


def chaqueta(o, c, grano):
    talle = pliegues((0.10, 0.4, 0.045, 1.5, 0.006), (0.17, 2.6, 0.040, 1.4, 0.007), (0.26, 0.9, 0.045, 1.2, 0.006), (0.36, -2.2, 0.050, 1.0, 0.005), (0.46, 2.0, 0.055, 0.9, 0.004), (0.55, -0.8, 0.05, 0.9, 0.004))
    tronco = tripa([(0.0, 0.885, 1.196), (0.0, 0.930, 1.194), (0.0, 1.060, 1.180), (0.0, 1.210, 1.146), (0.0, 1.330, 1.108), (0.0, 1.400, 1.080), (0.0, 1.448, 1.064)],
                   [(0.172, 0.134), (0.182, 0.142), (0.172, 0.134), (0.190, 0.136), (0.186, 0.118), (0.128, 0.092), (0.078, 0.074)], talle, 40, 56)
    manga = pliegues((0.12, 2.4, 0.040, 1.3, 0.005), (0.30, 1.8, 0.030, 1.2, 0.005), (0.40, 1.7, 0.026, 1.1, 0.008), (0.48, 1.6, 0.024, 1.2, 0.009), (0.56, 1.7, 0.026, 1.1, 0.007), (0.66, -1.0, 0.030, 1.1, 0.004), (0.80, 0.5, 0.024, 1.6, 0.005), (0.88, 2.6, 0.020, 1.6, 0.005))
    eje = [(0.120, 1.384, 1.092), HOMBRO, (0.266, 1.284, 1.052), CODO, (0.336, 1.128, 0.920), MUNECA]
    brazo = tripa(eje, [(0.074, 0.070), (0.078, 0.074), (0.067, 0.068), (0.062, 0.064), (0.057, 0.060), (0.045, 0.047)], manga, 26, 60, ref=(0.0, 0.0, 1.0))
    trapecio = tripa([(0.0, 1.408, 1.082), (0.090, 1.402, 1.090), (0.178, 1.390, 1.092)], [(0.070, 0.060), (0.066, 0.058), (0.066, 0.064)], None, 22, 14, ref=(0.0, 0.0, 1.0))
    base = tono(c['chaqueta'])
    tela = lambda x, y, z, nx, ny, nz: tuple(clamp(b * (1.0 + 0.10 * paso(0.3, 1.0, ny) - 0.12 * paso(1.02, 0.90, y))) for b in base)
    g = coser(o.opaca, [tronco, brazo, reflejar(brazo), trapecio, reflejar(trapecio)], PLASTICO, tela, grano, 2)
    # Cuello, resorte de la cintura, puños y cremallera.
    aro = lambda y, zc, rx, rz, n=36: [((math.cos(i / n * math.tau) * rx, y + 0.012 * math.sin(i / n * math.tau), zc + math.sin(i / n * math.tau) * rz), (math.cos(i / n * math.tau), 0.0, math.sin(i / n * math.tau))) for i in range(n)]
    for k in range(3):
        q = aro(1.448 + k * 0.014, 1.062 - k * 0.003, 0.077 - k * 0.001, 0.074 - k * 0.001)
        cordon(o.opaca, [p for p, _ in q], [n for _, n in q], perfil_redondo(0.018, 0.010), PLASTICO, c['chaqueta'], cerrado=True, espejo=False)
    for k in range(3):
        q = aro(0.886 + k * 0.012, 1.196, 0.178, 0.140, 44)
        cordon(o.opaca, [p for p, _ in q], [n for _, n in q], perfil_redondo(0.015, 0.008), MATE, '#1d1e21', cerrado=True, espejo=False)
    d = [b - a for a, b in zip(eje[-2], MUNECA)]
    tubo(o.opaca, [tuple(MUNECA[k] + d[k] * t for k in range(3)) for t in (-0.10, -0.08, 0.10, 0.14)], [0.044, 0.0475, 0.0465, 0.040], lados=18, fin=MATE, color='#1d1e21', espejo=True)
    frente = [g.rayo((0.0, y, 0.2), (0, 0, 1)) for y in [mezcla(0.93, 1.44, i / 30) for i in range(31)]]
    frente = [q for q in frente if q]
    cordon(o.sobre, [p for p, _ in frente], [n for _, n in frente], perfil_cinta(0.020, 0.0040), MATE, '#15161a', cerrado=False, espejo=False)
    cordon(o.sobre, [tuple(p[k] + n[k] * 0.003 for k in range(3)) for p, n in frente], [n for _, n in frente], perfil_redondo(0.0060, 0.0030), METAL, '#8b8f93', cerrado=False, espejo=False)
    # Vivo reflectivo en hombros y mangas.
    for x0, x1, y in ((0.022, 0.092, 1.326),):
        for s in (-1, 1):
            v = [g.rayo((s * mezcla(x0, x1, i / 12), y + 0.018 * i / 12, 0.2), (0, 0, 1)) for i in range(13)]
            v = [q for q in v if q]
            cordon(o.sobre, [p for p, _ in v], [n for _, n in v], perfil_cinta(0.016, 0.0024), METAL, c['vivo'], cerrado=False, espejo=False)
    return g


def chaleco(o, c, chaq, grano):
    """Chaleco con cintas y el número de la placa en la espalda, como se usó durante años."""
    talle = pliegues((0.22, 1.2, 0.05, 1.2, 0.004), (0.40, -1.9, 0.05, 1.0, 0.004))
    eje = [(0.0, 1.010, 1.184), (0.0, 1.060, 1.180), (0.0, 1.210, 1.146), (0.0, 1.330, 1.108), (0.0, 1.396, 1.086)]
    cuerpo = tripa(eje, [(0.186, 0.148), (0.186, 0.148), (0.202, 0.150), (0.192, 0.134), (0.132, 0.106)], talle, 40, 44, romo=False)
    tira = tripa([(0.098, 1.330, 0.990), (0.106, 1.420, 1.030), (0.110, 1.446, 1.094), (0.106, 1.410, 1.160), (0.100, 1.330, 1.210)], [(0.040, 0.016)] * 5, None, 18, 26)
    g = coser(o.opaca, [cuerpo, tira, reflejar(tira)], MATE, c['chaleco'], grano, 2)
    for y in (1.090, 1.180):
        q = [g.rayo((math.sin(a) * 0.9, y, 1.165 - math.cos(a) * 0.9), (-math.sin(a), 0, math.cos(a)), 2.0) for a in [i / 56 * math.tau for i in range(56)]]
        q = [w for w in q if w]
        cordon(o.sobre, [p for p, _ in q], [n for _, n in q], perfil_cinta(0.030, 0.0026), METAL, '#cfd4d2', cerrado=True, espejo=False)
    return g


def letras_atras(o, g, x, y0, y1, v0=0.0, v1=1.0, u0=0.0, sale=0.004):
    n, m = 9, 4
    pos, nor = [], []
    for i in range(n):
        q = [g.atras(mezcla(x, -x, i / (n - 1)), mezcla(y0, y1, j / (m - 1)), 3.0) for j in range(m)]
        pos.append([tuple(p[k] + w[k] * sale for k in range(3)) for p, w in q])
        nor.append([w for _, w in q])
    letrero_cuadricula(o.letreros, 'particular', pos[::-1], nor[::-1])
    v = o.letreros[-1]['v']
    for i in range(0, len(v), 8):
        v[i + 6], v[i + 7] = mezcla(u0, 1 - u0, v[i + 6]), mezcla(v0, v1, v[i + 7])


def manos(o):
    """Guante cerrado sobre el puño: cuatro dedos que dan la vuelta y el pulgar por debajo."""
    eje = lambda t: (mezcla(0.262, 0.378, t), mezcla(1.0535, 1.045, t), mezcla(0.7085, 0.768, t))
    partes = [tripa([MUNECA, (0.336, 1.080, 0.784), (0.330, 1.076, 0.762)], [(0.034, 0.028), (0.040, 0.026), (0.040, 0.020)], None, 18, 12, ref=(0.9, 0.0, 0.45))]
    lado = (0.0, 0.0, -1.0)
    for k, t in enumerate((0.26, 0.44, 0.62, 0.79)):
        c = eje(t)
        r = 0.0275
        ruta = [(c[0], c[1] + math.sin(a) * r, c[2] - math.cos(a) * r) for a in [math.radians(q) for q in (128, 92, 50, 8, -40, -86)]]
        ruta = [(c[0] + 0.004, c[1] + 0.024, c[2] + 0.036)] + ruta
        g = (0.0115, 0.0122, 0.0118, 0.0105)[k]
        partes.append(tripa(ruta, [(g * 1.12, g * 1.1)] * 3 + [(g, g)] * 3 + [(g * 0.9, g * 0.9)], None, 12, 26))
    a, b = eje(0.20), eje(0.02)
    partes.append(tripa([(0.316, 1.070, 0.768), (a[0] - 0.004, a[1] - 0.006, a[2] + 0.032), (b[0] + 0.008, b[1] - 0.026, b[2] + 0.014), (b[0] + 0.012, b[1] - 0.028, b[2] - 0.010)], [(0.015, 0.014), (0.0135, 0.013), (0.012, 0.012), (0.011, 0.011)], None, 12, 20))
    coser(o.opaca, partes, MATE, '#1c1d1f', 0.0042, 2, espejo=True)


def botas(o, c):
    pie = tripa([(0.176, 0.366, 1.032), (0.177, 0.372, 0.985), (0.180, 0.372, 0.920), (0.186, 0.358, 0.840), (0.190, 0.350, 0.770)], [(0.034, 0.036), (0.040, 0.048), (0.040, 0.046), (0.047, 0.032), (0.038, 0.024)], pliegues((0.62, 1.6, 0.05, 1.1, 0.004), (0.72, 1.6, 0.04, 1.1, 0.003)), 24, 40)
    cana = tripa([(0.177, 0.372, 0.995), (0.176, 0.440, 0.992), (0.177, 0.500, 0.950)], [(0.046, 0.050), (0.046, 0.050), (0.048, 0.054)], None, 22, 16)
    coser(o.opaca, [pie, cana], PLASTICO, c['bota'], 0.006, 3, espejo=True)
    planta = [(0.176, 1.070, 0.030), (0.176, 1.050, 0.037), (0.178, 0.985, 0.040), (0.181, 0.910, 0.038), (0.186, 0.840, 0.048), (0.190, 0.775, 0.043), (0.191, 0.738, 0.022)]
    alto = lambda z: 0.329 - 0.10 * max(0.0, 0.0) + 0.012 * clamp((0.80 - z) / 0.06)
    filas = [[(x - w, alto(z) + 0.016, z), (x - w * 1.06, alto(z), z), (x - w, alto(z) - 0.010, z), (x + w, alto(z) - 0.010, z), (x + w * 1.06, alto(z), z), (x + w, alto(z) + 0.016, z)] for x, z, w in planta]
    bulto(o.opaca, filas, CAUCHO, '#191a1b' if c['bota'] != '#d8d6cf' else '#e6e4dc', 1, lambda i, j: 0.5, lambda i, j: 0.6, entero=True, espejo=True)
    for k in range(5):
        z = 0.862 + k * 0.021
        y = 0.396 + k * 0.0065
        tubo(o.sobre, curva([(0.160 + k * 0.001, y - 0.008, z), (0.182, y + 0.004, z - 0.006), (0.206 - k * 0.001, y - 0.008, z)], 8), 0.0030, lados=6, fin=MATE, color='#e6e4dc' if c['bota'] == '#d8d6cf' else '#3a342e', espejo=True)


def casco(o, c, placa):
    cx, cy, cz = CABEZA

    def forma(az, el):
        """`az` = 0 hacia adelante; devuelve punto y normal de la calota con su mentonera."""
        def p(a, e):
            ce, se = math.cos(e), math.sin(e)
            dx, dy, dz = math.sin(a) * ce, se, -math.cos(a) * ce
            k = (abs(dx / 0.127) ** 2.25 + abs(dy / (0.140 if dy > 0 else 0.156)) ** 2.25 + abs(dz / 0.152) ** 2.25) ** (-1 / 2.25)
            q = [dx * k, dy * k, dz * k]
            q[2] -= 0.030 * math.exp(-((e + 0.56) / 0.36) ** 2) * max(0.0, math.cos(a)) ** 2.2
            q[2] += 0.010 * math.exp(-((e - 0.16) / 0.30) ** 2) * max(0.0, math.cos(a)) ** 3
            q[2] += 0.016 * math.exp(-((e - 0.35) / 0.40) ** 2) * max(0.0, -math.cos(a)) ** 6
            return (cx + q[0], cy + q[1], cz + q[2])
        a, b = p(az, el), None
        h = 0.012
        u = [m - n for m, n in zip(p(az + h, el), p(az - h, el))]
        v = [m - n for m, n in zip(p(az, el + h), p(az, el - h))]
        n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
        l = math.sqrt(sum(k * k for k in n)) or 1.0
        n = [k / l for k in n]
        if sum(n[k] * (a[k] - (cx, cy, cz)[k]) for k in range(3)) < 0:
            n = [-k for k in n]
        return a, tuple(n)

    def piso(az):
        return -0.86 + 0.10 * math.cos(az)
    na, ne = 72, 40
    pos, nor = [], []
    for i in range(na + 1):
        az = i / na * math.tau
        f = [forma(az, mezcla(piso(az), 1.5607, (j / ne) ** 0.92)) for j in range(ne + 1)]
        pos.append([p for p, _ in f])
        nor.append([n for _, n in f])
    malla_cuadricula(o.opaca, pos, nor, PINTURA, c['casco'])
    borde = [f[0] for f in pos[:-1]]
    tubo(o.opaca, borde, 0.0065, lados=8, fin=CAUCHO, color='#131416', cerrado=True)
    dentro = [[p, (cx + (p[0] - cx) * 0.80, p[1] + 0.012, cz + (p[2] - cz) * 0.80), (cx + (p[0] - cx) * 0.52, p[1] + 0.035, cz + (p[2] - cz) * 0.52), (cx, p[1] + 0.040, cz)] for p in borde + borde[:1]]
    malla_cuadricula(o.opaca, dentro, [[(0, -1, 0)] * 4 for _ in dentro], MATE, '#1f2023')
    K = 0.145
    ev = lambda corre: lambda u, v: (lambda p, n: (tuple(p[k] + n[k] * corre for k in range(3)), n))(*forma(u / K, v / K))
    visor = contorno_2d([(-0.156, -0.034, 0.030), (0.0, -0.050, 0.3), (0.156, -0.034, 0.030), (0.150, 0.050, 0.036), (0.0, 0.070, 0.3), (-0.150, 0.050, 0.036)], 7)
    panel_2d_sobre_guia(o.opaca, ev(0.0042), visor, paso_uv=0.014, fin=PINTURA, color='#0c0f12', espejo=False, hem_inset=0.0, hem_rad=0.0024, flange_hondo=0.005, flange_color='#0a0a0b')
    b = [ev(0.0014)(u * 1.022, v * 1.05) for u, v in visor]
    cordon(o.sobre, [p for p, _ in b], [n for _, n in b], perfil_redondo(0.0060, 0.0034), CAUCHO, '#101113', cerrado=True, espejo=False)
    for s in (-1, 1):
        q = [(s * 0.158 + math.cos(i / 22 * math.tau) * 0.019, 0.010 + math.sin(i / 22 * math.tau) * 0.021) for i in range(22)]
        panel_2d_sobre_guia(o.opaca, ev(0.0068), q, paso_uv=0.012, fin=PLASTICO, color='#1a1b1d', espejo=False, hem_inset=0.0, hem_rad=0.003, flange_hondo=0.006)
    pinta = lambda pts, tinte, corre=0.0012, fin=PINTURA: panel_2d_sobre_guia(o.sobre, ev(corre), contorno_2d(pts, 4), paso_uv=0.012, fin=fin, color=tinte, espejo=False, hem_inset=0.0, hem_rad=0.0002, flange_hondo=0.001, volver_borde=False)
    for s in (-1, 1):
        pinta([(s * 0.180, 0.052, 0.006), (s * 0.300, 0.078, 0.04), (s * 0.410, 0.050, 0.004), (s * 0.300, 0.040, 0.04), (s * 0.186, 0.014, 0.006)], c['raya'])
        pinta([(s * 0.186, 0.002, 0.006), (s * 0.300, 0.026, 0.04), (s * 0.400, 0.036, 0.004), (s * 0.296, 0.002, 0.04), (s * 0.176, -0.034, 0.006)], c['raya2'])
    pinta([(-0.040, -0.096, 0.008), (0.040, -0.096, 0.008), (0.032, -0.076, 0.008), (-0.032, -0.076, 0.008)], '#101113', 0.0016, MATE)
    for s in (-1, 1):
        pinta([(s * 0.030, 0.100, 0.005), (s * 0.062, 0.096, 0.005), (s * 0.058, 0.110, 0.005), (s * 0.032, 0.114, 0.005)], '#101113', 0.0016, MATE)
    if placa:
        n, m = 9, 4
        q = [[ev(0.0024)(math.pi * K + mezcla(0.062, -0.062, i / (n - 1)), mezcla(-0.052, -0.008, j / (m - 1))) for j in range(m)] for i in range(n)]
        letrero_cuadricula(o.letreros, 'particular', [[p for p, _ in f] for f in q], [[w for _, w in f] for f in q])
        v = o.letreros[-1]['v']
        p0, p1 = v[0], v[(n - 1) * m * 8]
        for i in range(0, len(v), 8):
            u = v[i + 6] if p0 < p1 else 1 - v[i + 6]
            v[i + 6], v[i + 7] = mezcla(0.05, 0.95, u), mezcla(0.20, 0.96, v[i + 7])


def maleta(o, c, chaq):
    """Maleta térmica de domicilios: lona gruesa con vivos, cremallera, bolsillo y correas."""
    d, x, y0, y1, z0, z1 = o.opaca, 0.215, 1.010, 1.475, 1.335, 1.735
    r = 0.040
    filas = []
    for z, e in ((z0, 0.965), (z0 + 0.030, 1.0), ((z0 + z1) / 2, 1.022), (z1 - 0.030, 1.0), (z1, 0.965)):
        cy = (y0 + y1) / 2
        filas.append([(a * e, cy + (b - cy) * e, z) for a, b in ((-x + r, y1), (0.0, y1 + 0.006), (x - r, y1), (x, y1 - r), (x + 0.006, cy), (x, y0 + r), (x - r, y0), (0.0, y0 - 0.004), (-x + r, y0), (-x, y0 + r), (-x - 0.006, cy), (-x, y1 - r))])
    g = bulto(d, filas, MATE, c['maleta'], 3, lambda i, j: 0.5 if i in (0, 4) else 0.0, lambda i, j: 0.25, entero=True)
    centro = ((y0 + y1) / 2, (z0 + z1) / 2)
    for z in (z0 + 0.012, z1 - 0.012):
        q = [g.rayo((math.cos(a) * 1.0, centro[0] + math.sin(a) * 1.0, z), (-math.cos(a), -math.sin(a), 0), 2.0) for a in [i / 72 * math.tau for i in range(72)]]
        q = [w for w in q if w]
        cordon(o.sobre, [p for p, _ in q], [n for _, n in q], perfil_redondo(0.0090, 0.0055), MATE, '#1a1b1d', cerrado=True, espejo=False)
    # Tapa: cremallera alrededor y cinta reflectiva arriba y abajo.
    for y, w, h, fin, tinte in ((1.400, 0.013, 0.0030, MATE, '#17181a'), (1.400, 0.0045, 0.0052, METAL, '#8d9194'), (1.362, 0.026, 0.0024, METAL, '#d9dedc'), (1.080, 0.026, 0.0024, METAL, '#d9dedc')):
        q = [g.rayo((sx, y, sz), dr, 2.0) for sx, sz, dr in [(-1.0, z, (1, 0, 0)) for z in (z0 + 0.03, 1.45, 1.55, 1.65, z1 - 0.03)] + [(u, 2.6, (0, 0, -1)) for u in (-0.19, -0.1, 0.0, 0.1, 0.19)] + [(1.0, z, (-1, 0, 0)) for z in (z1 - 0.03, 1.65, 1.55, 1.45, z0 + 0.03)]]
        q = [k for k in q if k]
        fina = curva([p + n for p, n in q], 60)
        cordon(o.sobre, [k[:3] for k in fina], [k[3:] for k in fina], perfil_cinta(w, h), fin, tinte, cerrado=False, espejo=False)
    atras = lambda corre: lambda u, v: (lambda p, n: (tuple(p[k] + n[k] * corre for k in range(3)), n))(*g.atras(u, v, 2.6))
    panel_2d_sobre_guia(o.sobre, atras(0.0035), contorno_2d([(-0.120, 1.120, 0.014), (0.120, 1.120, 0.014), (0.120, 1.325, 0.014), (-0.120, 1.325, 0.014)], 4), paso_uv=0.02, fin=MATE, color='#ece6d8', espejo=False, hem_inset=0.0, hem_rad=0.002, flange_hondo=0.003)
    # Un sancocho humeante en vez de marca.
    for pts, tinte in (([(-0.066, 1.215, 0.010), (0.066, 1.215, 0.010), (0.044, 1.156, 0.030), (-0.044, 1.156, 0.030)], c['maleta']), ([(-0.078, 1.222, 0.003), (0.078, 1.222, 0.003), (0.078, 1.231, 0.003), (-0.078, 1.231, 0.003)], '#23252a')):
        panel_2d_sobre_guia(o.sobre, atras(0.0050), contorno_2d(pts, 5), paso_uv=0.02, fin=MATE, color=tinte, espejo=False, hem_inset=0.0, hem_rad=0.0004, flange_hondo=0.001, volver_borde=False)
    for u in (-0.032, 0.0, 0.032):
        q = [atras(0.0050)(u + 0.007 * math.sin(i / 14 * math.tau), 1.246 + i / 14 * 0.050) for i in range(15)]
        cordon(o.sobre, [p for p, _ in q], [n for _, n in q], perfil_redondo(0.0070, 0.0014), MATE, '#23252a', cerrado=False, espejo=False)
    tubo(d, curva([(-0.050, 1.474, 1.372), (-0.046, 1.506, 1.368), (0.046, 1.506, 1.368), (0.050, 1.474, 1.372)], 14), 0.0075, lados=8, fin=MATE, color='#1a1b1d')
    for s in (-1, 1):
        r = [chaq.rayo(a, b, 2.0) for a, b in [((s * 0.150, 1.120, 0.2), (0, 0, 1)), ((s * 0.140, 1.200, 0.2), (0, 0, 1)), ((s * 0.124, 1.290, 0.2), (0, 0, 1)), ((s * 0.112, 1.360, 0.2), (0, 0, 1)), ((s * 0.106, 2.0, 1.060), (0, -1, 0)), ((s * 0.106, 2.0, 1.110), (0, -1, 0)), ((s * 0.108, 2.0, 1.150), (0, -1, 0))]]
        r = [k for k in r if k]
        ruta = curva([p + n for p, n in r] + [(s * 0.115, 1.392, 1.300, 0.0, 1.0, 0.0), (s * 0.118, 1.400, 1.350, 0.0, 1.0, 0.0)], 46)
        cordon(o.sobre, [k[:3] for k in ruta], [k[3:] for k in ruta], perfil_cinta(0.050, 0.0110), MATE, '#1b1c1f', cerrado=False, espejo=False)
        baja = [chaq.rayo((math.cos(a) * 0.9 * s, mezcla(1.120, 1.060, q), 1.17 - math.sin(a) * 0.9), (-math.cos(a) * s, 0, math.sin(a)), 2.0) for q, a in [(i / 12, mezcla(1.02, -0.95, i / 12)) for i in range(13)]]
        baja = [k for k in baja if k and abs(k[0][0]) < 0.24]
        if len(baja) > 3:
            cordon(o.sobre, [p for p, _ in baja], [n for _, n in baja], perfil_cinta(0.022, 0.0050), MATE, '#1b1c1f', cerrado=False, espejo=False)
        p, n = r[1]
        caja_bisel(o.sobre, tuple(p[k] + n[k] * 0.012 for k in range(3)), (0.056, 0.018, 0.010), (0, 0, 0), 0.003, 1, PLASTICO, '#2b2c2f')


def vestir(o, quien, borrador):
    c, grano = VESTIR[quien], 0.0095 if borrador else 0.0068
    pantalon(o, c, grano)
    g = chaqueta(o, c, grano)
    if c['chaleco']:
        v = chaleco(o, c, g, grano)
        letras_atras(o, v, 0.126, 1.222, 1.338, 0.20, 0.97, 0.03)
    manos(o)
    botas(o, c)
    casco(o, c, True)
    if 'maleta' in c:
        maleta(o, c, g)
