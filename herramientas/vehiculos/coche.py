"""Un carro completo a partir de su ficha: malla de control de una sola piel y todo lo que se le corta y se le pone encima.

La malla tiene veintiuna columnas que dan la vuelta desde la trompa (x = 0) hasta la cola (x = 0): 0–5 trompa,
6–16 costado y 17–20 cola. Las filas suben desde el estribo: siete por debajo del hombro, el filo del capó, tres
que recorren capó y baúl, la base de los vidrios y las de la cabina hasta el lomo del techo.
"""
import math
import sys

import bmesh
from mathutils import Vector

from piel import Carta, Piel, cartas, curva_en_carta, curva_en_piel, junta, marco, pestana
from taller_blender import (
    CAUCHO, DIRECCIONAL, FAROLA, LENTE, MATE, METAL, PINTURA, PLASTICO, PROPIA, STOP, VIDRIO,
    Malla, V, caja_bisel, clamp, contorno_2d, exportar_binario, letrero_cuadricula, malla_cuadricula, mezcla, offset_poligono,
    panel_2d_sobre_guia, paso, perfil_cinta, punto_en_poligono, recortar_poligono_y, subdividir_borde, torno, tubo,
)

BORRADOR = '--borrador' in sys.argv
NEGRO, GOMA, CROMO = '#17181b', '#111215', '#d5dadd'
TROMPA, COSTADO, COLA = range(0, 6), range(6, 17), range(17, 21)


# ---- Malla de control ----------------------------------------------------------------------------------------------

def tabla(pts, v):
    """Curva suave que pasa por los puntos [(x, y), ...]."""
    if v <= pts[0][0]:
        return pts[0][1]
    if v >= pts[-1][0]:
        return pts[-1][1]
    i = next(k for k in range(len(pts) - 1) if v <= pts[k + 1][0])
    (x0, y0), (x1, y1) = pts[i], pts[i + 1]
    pend = lambda k: 0.0 if k in (0, len(pts) - 1) else (pts[k + 1][1] - pts[k - 1][1]) / (pts[k + 1][0] - pts[k - 1][0])
    m0 = pend(i) if i else (y1 - y0) / (x1 - x0)
    m1 = pend(i + 1) if i + 1 < len(pts) - 1 else (y1 - y0) / (x1 - x0)
    h = x1 - x0
    t = (v - x0) / h
    return (2 * t ** 3 - 3 * t * t + 1) * y0 + (t ** 3 - 2 * t * t + t) * h * m0 + (3 * t * t - 2 * t ** 3) * y1 + (t ** 3 - t * t) * h * m1


def filas(f):
    """`f` trae: ancho (medio), z_lado, w_lado, planta de bómper/cara y cola, `bajas`, `filo`, `base`, `capo`, `baul`, `altas`, `techo` y, si se quiere, `vuela`: cuánto entra el lomo del techo adelante y atrás."""
    pliegue = f.get('pliegue', 3)
    salida = []
    for xs, zf, yf, y0, y1, zr, yr, forma, corre in f['bajas']:
        frente, cola = f['plantas'][forma]
        fila = [(x, yf + (y0 - yf) * paso(0.36 * f['ancho'] / 0.7625, 0.94 * f['ancho'], x), zf + dz) for x, dz in frente]
        z_eje, z_fin = f['ejes'][0] + 0.2, f['ejes'][1]
        for k, (z, w) in enumerate(zip(f['z_lado'], f['w_lado'])):
            y = mezcla(y0, y1, clamp((z - z_eje) / (z_fin - z_eje)))
            if z > z_fin:
                y = mezcla(y1, yr, (z - z_fin) / max(0.2, zr - z_fin))
            fila.append((f['ancho'] * xs * w, y, z + (corre if k == 0 else 0.0)))
        for (x, dz), k in zip(cola, (0.75, 0.9, 1.0, 1.0)):
            fila.append((x * min(1.0, xs + 0.01), mezcla(y1, yr, k), zr - dz))
        salida.append(fila)
    filo, base = f['filo'], f['base']
    salida.append(filo)
    baul = f.get('baul')
    for q, (t, alza) in enumerate(((0.10, 0.52), (0.36, 0.90), (0.70, 0.985))):
        fila = []
        for j, (a, b) in enumerate(zip(filo, base)):
            x, z = mezcla(a[0], b[0], t), mezcla(a[2], b[2], t)
            if j <= 9:
                capo = f['capo'](x, z) + (f.get('lomo', 0.007) if j == pliegue else -f.get('hunde', 0.017) if j == pliegue + 1 else -0.6 * f.get('hunde', 0.017) if j > pliegue else 0.0)
                y = capo if j <= pliegue else mezcla(a[1], max(a[1], capo), clamp(paso(0.0, 1.0, clamp(alza + (9 - j) * 0.06))))
            elif baul and j >= f.get('desde_baul', 14):
                y = mezcla(a[1], max(a[1], baul(x, z)), (0.55, 0.92, 1.0)[q])
            else:
                x = mezcla(a[0], b[0], t ** f.get('hombro', 1.7))
                y = mezcla(a[1], b[1], (0.30, 0.56, 0.80)[q])
            fila.append((x, y, z))
        salida.append(fila)
    salida.append(base)
    y0, y9 = base[0][1], f['altas'][-1][1]
    z0 = base[0][2]
    z_base = [p[2] for p in base[10:17]]
    xs0 = base[12][0]
    cola = [(base[j][0], base[20][2] - base[j][2]) for j in COLA]
    for zf, yf, ys, zr, yr, xs in f['altas']:
        t = (yf - y0) / (y9 - y0)
        fila = []
        for j in range(10):
            x0 = base[j][0]
            fila.append((x0 * mezcla(1.0, f['cierra_frente'], t), mezcla(yf, ys, paso(0.44 * xs0, 0.96 * xs0, x0)), zf + (base[j][2] - z0) * mezcla(1.0, f.get('recta', 0.66), t)))
        for q in range(7):
            u = q / 6.0
            comba = 1.0 - f.get('huso', 0.030) * max(0.0, u - 0.55) ** 2 / 0.20 - (0.018 if q == 0 else 0.0)
            fila.append((xs * comba, mezcla(ys, yr, max(0.0, u - 0.5) * 1.2), mezcla(z_base[q], f['z_tope'][q], t)))
        for x, dz in cola:
            fila.append((x * xs / xs0, yr, zr - dz * mezcla(1.0, f.get('recta_cola', 1.35), t)))
        # La lata nunca se devuelve sobre sí misma: ningún punto queda por delante del anterior.
        for j in range(1, len(fila)):
            if fila[j][2] < fila[j - 1][2] + 0.003:
                fila[j] = (fila[j][0], fila[j][1], fila[j - 1][2] + 0.003)
        salida.append(fila)
    riel = salida[-1]
    if 'vuela' in f:  # el techo arranca después del parabrisas y termina antes del portón, sin escalón
        a, b = f['vuela']
        z0, z1, z2, z3 = riel[0][2], riel[10][2], riel[16][2], riel[-1][2]
        donde = lambda j, k: mezcla(z0 + a * k, z1, j / 10) if j <= 10 else mezcla(z2, z3 - b * k, (j - 16) / 4) if j >= 16 else riel[j][2]
        for k, u in ((0.42, 0.58), (1.0, 0.0)):
            salida.append([(p[0] * u, mezcla(p[1], f['techo'](donde(j, k)), 0.74 if u else 1.0), donde(j, k)) for j, p in enumerate(riel)])
        return salida
    lomo = [(0.0, f['techo'](pz), pz) for _, _, pz in riel]
    salida.append([(px * 0.58, mezcla(py, f['techo'](pz), 0.74), pz + (0.014 if j < 8 else 0.0)) for j, (px, py, pz) in enumerate(riel)])
    salida.append(lomo)
    return salida


# ---- Reflectores ---------------------------------------------------------------------------------------------------

def hundido(p, n, h):
    return tuple(p[k] - n[k] * h for k in range(3))


def plato(malla, centro, eje, r, hondo, fin, color, lados=18, aros=5, espejo=True, facetas=True, aro=None):
    """Reflector redondo: paraboloide que mira hacia `eje`, tallado en facetas, con su aro."""
    n = Vector(eje).normalized()
    u = Vector((0.0, 1.0, 0.0)).cross(n).normalized()
    v = n.cross(u)
    c = Vector(centro)

    def vuelta(perfil, cuantos, f, tono, angulo):
        bm = bmesh.new()
        filas_ = []
        for q, a in perfil:
            filas_.append([bm.verts.new(V(*(c + (u * math.cos(k / cuantos * math.tau) + v * math.sin(k / cuantos * math.tau)) * q + n * a))) for k in range(cuantos)])
        for p, s in zip(filas_, filas_[1:]):
            for k in range(cuantos):
                bm.faces.new((p[k], p[(k + 1) % cuantos], s[(k + 1) % cuantos], s[k]))
        malla.agregar_bmesh(bm, f, tono, espejo=espejo, angulo_suave=angulo)

    vuelta([(r * k, -hondo * (1.0 - k * k)) for k in [mezcla(0.14, 1.0, i / aros) for i in range(aros + 1)]], lados, fin, color, 4.0 if facetas else 50.0)
    if aro:
        vuelta([(r * 1.00, -0.004), (r * 1.00, 0.0025), (r * 1.09, 0.0025), (r * 1.10, -0.002)], 28, METAL, aro, 30.0)
    return c - n * hondo * 0.94, n


def bombillo(malla, centro, frente, r, sale, fin, color, espejo=True):
    """Casquete redondo que mira para donde mira la farola."""
    signo = -1.0 if frente.z < 0 else 1.0
    rumbo = math.atan2(signo * frente.x, signo * frente.z)
    torno(malla, [(r, 0.0), (r * 0.94, signo * sale * 0.45), (r * 0.66, signo * sale * 0.82), (0.001, signo * sale)], tuple(centro), eje='z',
          giro=(0.0, rumbo, 0.0), lados=18, fin=fin, color=color, espejo=espejo, tapas=False)


def cruces(contorno, v):
    """Dónde corta la altura `v` a un contorno cerrado, de menor a mayor."""
    return sorted(a[0] + (b[0] - a[0]) * (v - a[1]) / (b[1] - a[1]) for a, b in zip(contorno, contorno[1:] + contorno[:1]) if (a[1] - v) * (b[1] - v) < 0)


class Coche:
    """Junta las mallas de un carro. Primero se corta todo (`paso_de_rueda`, `hueco`), luego `cerrar_piel` y después se viste."""

    def __init__(self, piel, ejes, r_llanta, r_arco, lata, radio_carta=0.72, eje_frente=None, eje_atras=None, cintura=1.02):
        self.piel, self.g = piel, piel.guia
        self.opaca, self.sobre, self.salon, self.vidrio, self.adorno, self.letreros = Malla(), Malla(), Malla(), Malla(), Malla(), []
        self.ejes, self.r_llanta, self.r_arco, self.lata = ejes, r_llanta, r_arco, lata
        self.cf, self.ca, self.rc = eje_frente or ejes[0] - 0.06, eje_atras or ejes[1] - 0.08, radio_carta
        c = cartas(self.g, eje_frente=self.cf, eje_atras=self.ca, radio=radio_carta, cintura=cintura)
        self.lado, self.frente, self.atras, self.parab, self.luneta, self.encima = (c[k] for k in ('lado', 'frente', 'atras', 'parabrisas', 'luneta', 'encima'))
        self.pasos, self.zonas = {}, []

    # -- Cortes --

    def paso_de_rueda(self, piso):
        arco = Carta(self.lado.punto, self.lado.plano, lambda p, n: p[0] > 0.40)
        R = self.r_arco
        for ze in self.ejes:
            vuelta = [(ze + math.cos(a) * R, self.r_llanta + math.sin(a) * R) for a in [mezcla(-0.30, math.pi + 0.30, i / 44) for i in range(45)]]
            self.piel.recortar(arco, vuelta + [(ze - R * 0.9, 0.0), (ze + R * 0.9, 0.0)])
            self.pasos[ze] = [self.lado.punto(z, y) for z, y in vuelta if y > piso]

    def s_arco(self, y, delante, x=None):
        """Dónde corta el paso de rueda la altura `y`, medido en la carta de la esquina."""
        dz = math.sqrt(max(0.0, self.r_arco ** 2 - (y - self.r_llanta) ** 2))
        x = x or self.lado.punto(self.ejes[0] if delante else self.ejes[1], y)[0][0]
        lejos = self.cf - (self.ejes[0] - dz) if delante else self.ejes[1] + dz - self.ca
        return math.atan2(x, max(0.04, lejos)) * self.rc

    def s(self, x, z, delante=True):
        """Pasa un punto (x, z) de la planta a la carta de la esquina."""
        return math.atan2(x, (self.cf - z) if delante else (z - self.ca)) * self.rc

    def hueco(self, carta, contorno):
        return self.piel.recortar(carta, contorno)

    def forro(self, carta, contornos, fin=PLASTICO, color='#212326'):
        """Parte de la lata que viene en otro material, como los bajos negros de un campero."""
        self.zonas.append((fin, color))
        for forma in contornos:
            self.piel.recortar(carta, forma, zona=len(self.zonas))

    def cerrar_piel(self, color=None, arcos=None):
        """`arcos`: (acabado, color) del filo de los pasos de rueda cuando llevan moldura."""
        fin, tono = arcos or (PROPIA, self.lata)
        self.piel.exportar(self.opaca, color or self.lata, zonas=self.zonas)
        for borde in self.pasos.values():
            pestana(self.opaca, borde, 0.030, fin, tono, cerrado=False)
            marco(self.sobre, borde, perfil_cinta(0.007, 0.0022, 0.012), fin, tono, cerrado=False)

    # -- Vidrios --

    def panel(self, malla, carta, contorno, fin, color, sube=0.0, espejo=True, paso_uv=0.05, canto=0.0, mete=0.0):
        panel_2d_sobre_guia(malla, carta.punto, contorno, paso_uv=paso_uv, fin=fin, color=color, espejo=espejo, hem_inset=mete, hem_rad=canto,
                            flange_hondo=0.0, offset_n=sube, volver_borde=canto > 0)

    def poner_vidrio(self, carta, contorno, borde, espejo=True, color='#12191c', cinta=0.016, serigrafia=0.0, hundir=0.007, goma=GOMA, fin_marco=CAUCHO):
        pestana(self.opaca, borde, 0.014, PROPIA, self.lata, espejo=espejo)
        self.panel(self.vidrio, carta, contorno, VIDRIO, color, sube=-hundir, espejo=espejo, paso_uv=0.055)
        if serigrafia:
            dentro = [carta.punto(u, v) for u, v in subdividir_borde(offset_poligono(contorno, serigrafia * 0.5 + 0.004), self.piel.tramo)]
            marco(self.sobre, dentro, perfil_cinta(serigrafia, 0.0008, 0.002), PINTURA, '#0a0b0d', hundir=hundir + 0.0015, espejo=espejo)
        marco(self.sobre, borde, perfil_cinta(cinta, 0.0028, 0.010), fin_marco, goma, espejo=espejo)

    def tira(self, carta, puntos, ancho, alto=0.004, fondo=0.008, fin=PLASTICO, color=NEGRO, espejo=True, tramo=0.04, clavar=0.0, hundir=0.0, malla=None):
        marco(malla or self.sobre, curva_en_carta(carta, puntos, tramo=tramo), perfil_cinta(ancho, alto, fondo), fin, color, cerrado=False, espejo=espejo,
              clavar=clavar, hundir=hundir)

    def bocel(self, carta, puntos, ancho=0.040, alto=0.009, espejo=True, color='#1a1b1e', fin=PLASTICO):
        self.tira(carta, puntos, ancho, alto, 0.004, fin, color, espejo, 0.03, clavar=0.010)

    def borde(self, carta, contorno, ancho, alto, fondo=0.008, fin=METAL, color=CROMO, adentro=0.0, espejo=True, hundir=0.0, malla=None):
        q = offset_poligono(contorno, adentro) if adentro else contorno
        marco(malla or self.sobre, [carta.punto(*p) for p in subdividir_borde(q, self.piel.tramo)], perfil_cinta(ancho, alto, fondo), fin, color, espejo=espejo, hundir=hundir)

    # -- Juntas --

    def junta(self, carta, puntos, **k):
        junta(self.sobre, curva_en_carta(carta, puntos), self.lata, **k)

    def junta3(self, puntos, **k):
        junta(self.sobre, curva_en_piel(self.g, puntos), self.lata, **k)

    def tapa(self, carta, contorno, ancho=0.0036, espejo=False):
        junta(self.sobre, [carta.punto(*q) for q in subdividir_borde(contorno, 0.02)], self.lata, ancho=ancho, cerrada=True, espejo=espejo)

    # -- Luces --

    def _camara(self, carta, contorno, platos, hondo, fin, color, espejo, aro=None, facetas=True):
        """Fondo de una luz con sus platos redondos. `platos`: (u, v, radio, hondo, acabado, color). Devuelve el centro y el eje de cada uno."""
        redondel = lambda s, y, r: [(s + math.cos(k / 28 * math.tau) * r, y + math.sin(k / 28 * math.tau) * r) for k in range(28)]
        panel_2d_sobre_guia(self.opaca, carta.punto, contorno, huecos=[redondel(q[0], q[1], q[2]) for q in platos], paso_uv=0.03, fin=fin, color=color, espejo=espejo,
                            hem_inset=0.0, hem_rad=0.0, flange_hondo=0.004, offset_n=-hondo, volver_borde=False)
        salida = []
        for s, y, r, h, f, tono in platos:
            p, n = carta.punto(s, y)
            salida.append(plato(self.opaca, hundido(p, n, hondo), n, r, h, f, tono, espejo=espejo, aro=aro, facetas=facetas))
        return salida

    def farola(self, contorno, borde, platos, hondo=0.026, divisores=(), fondo='#a9b0b4', lente='#eef3f5', carta=None, empaque=0.0042, espejo=True):
        """`platos`: (s, y, radio, hondo, 'baja' | 'alta' | 'dir')."""
        c = carta or self.frente
        pestana(self.opaca, borde, hondo + 0.004, PLASTICO, '#1b1c1f', espejo=espejo)
        marco(self.sobre, borde, perfil_cinta(empaque, 0.0010, 0.010), CAUCHO, '#0d0e10', espejo=espejo)
        dentro = offset_poligono(contorno, 0.002)
        ejes = self._camara(c, dentro, [(s, y, r, h, DIRECCIONAL if que == 'dir' else FAROLA, '#dfe3e5' if que == 'dir' else '#eef2f4') for s, y, r, h, que in platos], hondo, FAROLA, fondo, espejo)
        self.borde(c, contorno, 0.006, 0.001, 0.010, METAL, '#d5dadd', adentro=0.007, espejo=espejo, hundir=hondo - 0.004, malla=self.adorno)
        for (ce, no), (_, _, r, h, que) in zip(ejes, platos):
            if que == 'dir':
                bombillo(self.adorno, ce, no, min(0.012, r * 0.42), h * 0.62, DIRECCIONAL, '#e0861c', espejo)
            else:  # ampolla y su tapa cromada
                bombillo(self.adorno, ce, no, r * 0.13, h * 0.60, FAROLA, '#f3ead6', espejo)
                bombillo(self.adorno, ce + no * h * 0.50, no, r * 0.15, h * 0.22, METAL, '#7d8286', espejo)
        for a, b in divisores:
            marco(self.adorno, [(hundido(p, n, 0.006), n) for p, n in curva_en_carta(c, [a, b], False)], perfil_cinta(0.006, 0.001, hondo - 0.004), METAL, '#c9ced2', cerrado=False, espejo=espejo)
        self.panel(self.vidrio, c, contorno, LENTE, lente, sube=0.0010, espejo=espejo, paso_uv=0.035, mete=0.002)

    def rejilla(self, contorno, borde, lamas=(), parales=(), hondo=0.045, filete=None, color='#1c1d21', carta=None, alto_lama=0.0085, espejo=False, empaque=False, hundir=0.016):
        c = carta or self.frente
        pestana(self.opaca, borde, hondo, PLASTICO, '#101114', espejo=espejo)
        self.panel(self.opaca, c, contorno, MATE, '#060607', sube=-hondo, espejo=espejo, paso_uv=0.06)
        if filete:
            self.borde(c, contorno, filete[0], filete[1], color=filete[2] if len(filete) > 2 else CROMO, adentro=filete[0] * 0.65, espejo=espejo, malla=self.adorno)
        if empaque:
            marco(self.sobre, borde, perfil_cinta(0.010, 0.0022, 0.010), PLASTICO, '#1d1e22', espejo=espejo)
        for y in lamas:
            q = cruces(contorno, y)
            if len(q) < 2:
                continue
            a, b = q[0] + 0.004, q[-1] - 0.004
            curva = [c.punto(mezcla(a, b, i / 22), y) for i in range(23)]
            marco(self.sobre, curva, perfil_cinta(alto_lama, 0.004, 0.016), PLASTICO, color, hundir=hundir, espejo=espejo, cerrado=False)
        vs = [q[1] for q in contorno]
        for s in parales:
            marco(self.sobre, [c.punto(s, mezcla(min(vs), max(vs), 0.04 + 0.92 * i / 4)) for i in range(5)], perfil_cinta(0.005, 0.001, 0.010), PLASTICO, '#131417',
                  hundir=hundir + 0.010, espejo=espejo, cerrado=False)

    def panal(self, carta, contorno, celda=0.034, hundir=0.016, color='#1b1c20', espejo=False):
        """Malla de rombos en una toma de aire."""
        us, vs = [q[0] for q in contorno], [q[1] for q in contorno]
        u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)
        alto = v1 - v0
        for sesgo in (1.0, -1.0):
            u = u0 - alto
            while u < u1 + alto:
                tramo = [q for q in ((u + (0.0 if sesgo > 0 else alto) + sesgo * alto * i / 10, v0 + alto * i / 10) for i in range(11)) if punto_en_poligono(q[0], q[1], contorno)]
                if len(tramo) > 1:
                    marco(self.sobre, [carta.punto(*q) for q in tramo], perfil_cinta(0.0045, 0.002, 0.008), PLASTICO, color, hundir=hundir, espejo=espejo, cerrado=False)
                u += celda

    def exploradora(self, s, y, r=0.044, hundir=0.024, gira=0.55):
        p, n = self.frente.punto(s, y)
        giro, donde, k = (0.0, math.atan2(-n[0], -n[2]) * gira, 0.0), hundido(p, n, hundir), r / 0.046
        torno(self.adorno, [(0.046 * k, -0.004), (0.044 * k, -0.012), (0.037 * k, -0.012), (0.034 * k, 0.010), (0.012 * k, 0.026), (0.001, 0.027)], donde, eje='z', giro=giro,
              lados=28, fin=METAL, color='#dfe5e8', espejo=True, tapas=False)
        torno(self.adorno, [(0.011, 0.016), (0.009, 0.0), (0.001, -0.002)], donde, eje='z', giro=giro, lados=12, fin=FAROLA, color='#efe6d2', espejo=True, tapas=False)
        torno(self.vidrio, [(0.037 * k, -0.010), (0.022 * k, -0.016), (0.001, -0.018)], donde, eje='z', giro=giro, lados=24, fin=LENTE, color='#eef3f5', espejo=True, tapas=False)

    COLORES_STOP = {'freno': (STOP, '#b3170f', '#b81410'), 'dir': (DIRECCIONAL, '#d77a14', '#e07c12'), 'reversa': (METAL, '#c4cacd', '#eef4f6'), 'reflejo': (STOP, '#8f120c', '#a3120e'),
                    'dir_clara': (DIRECCIONAL, '#c9cfd2', '#eef4f6')}

    def stop(self, contorno, borde, bandas, carta=None, hondo=0.020, espejo=True, empaque=0.0042, plato_r=0.36):
        """`bandas`: (y0, y1, tipo) de abajo hacia arriba, o ((contorno), tipo) para cámaras con forma propia."""
        c = carta or self.atras
        pestana(self.opaca, borde, hondo + 0.004, PLASTICO, '#1b1c1f', espejo=espejo)
        marco(self.sobre, borde, perfil_cinta(empaque, 0.0010, 0.010), CAUCHO, '#0d0e10', espejo=espejo)
        dentro = offset_poligono(contorno, 0.0025)
        for b in bandas:
            forma, tipo = (recortar_poligono_y(dentro, b[0], b[1]), b[2]) if len(b) == 3 else b
            fin, fondo, lente = self.COLORES_STOP[tipo]
            us, vs = [q[0] for q in forma], [q[1] for q in forma]
            r = min(0.046, (max(vs) - min(vs)) * plato_r, (max(us) - min(us)) * plato_r)
            platos = [] if tipo == 'reflejo' or r < 0.012 else [((min(us) + max(us)) / 2, (min(vs) + max(vs)) / 2, r, r * 0.42, fin, fondo)]
            self._camara(c, forma, platos, hondo, fin, fondo, espejo)
            self.panel(self.vidrio, c, forma, LENTE, lente, sube=0.0012, espejo=espejo, paso_uv=0.03)
        for b in bandas[1:]:
            if len(b) == 3:
                q = cruces(dentro, b[0] - 0.002)
                marco(self.adorno, [c.punto(mezcla(q[0], q[-1], i / 8), b[0] - 0.002) for i in range(9)], perfil_cinta(0.0040, 0.0016, 0.018), PLASTICO, '#151619', cerrado=False, espejo=espejo)

    def tercer_stop(self, y, ancho=0.24, inclina=-0.30, dentro=0.0):
        z = self.luneta.punto(0.0, y)[0][2] - dentro
        caja_bisel(self.salon if dentro else self.sobre, (0.0, y, z + 0.004), (ancho, 0.024, 0.022), (inclina, 0, 0), 0.004, 2, PLASTICO, '#121316')
        caja_bisel(self.adorno, (0.0, y, z + 0.013), (ancho - 0.03, 0.014, 0.009), (inclina, 0, 0), 0.002, 1, STOP, '#c81812')

    # -- Herrajes --

    def manija(self, z, y, tipo='cubeta', color=None, chapa=False, sube=0.0):
        fin, tono = (PROPIA, '#ffffff') if color == 'lata' else (PLASTICO, color or '#1b1c20')
        p, n = self.lado.punto(z, y)
        w = 0.068 if tipo == 'cubeta' else 0.076
        forma = contorno_2d([(z - w, y - 0.026, 0.024), (z + w, y - 0.026, 0.024), (z + w, y + 0.026, 0.024), (z - w, y + 0.026, 0.024)], segs_esq=5)
        if tipo == 'cubeta':
            self.panel(self.sobre, self.lado, forma, PLASTICO, '#101114', sube=0.0016, paso_uv=0.03, canto=0.0015)
            caja_bisel(self.sobre, (p[0] + 0.012, y + 0.007, z), (0.014, 0.024, 0.118), (sube, 0, 0), 0.0065, 3, fin, tono, espejo=True)
        else:  # de agarre: barra sobre una cuna hundida
            self.panel(self.sobre, self.lado, forma, MATE, '#0c0d0f', sube=0.0010, paso_uv=0.03)
            tubo(self.sobre, [(p[0] + 0.004, y, z - 0.092), (p[0] + 0.024, y + 0.002, z - 0.070), (p[0] + 0.029, y + 0.003, z), (p[0] + 0.024, y + 0.002, z + 0.070), (p[0] + 0.004, y, z + 0.092)],
                 [0.011, 0.0125, 0.0125, 0.0125, 0.011], lados=10, fin=fin, color=tono, espejo=True)
        if chapa:
            torno(self.adorno, [(0.001, 0.0), (0.0075, 0.0), (0.0075, 0.004), (0.001, 0.004)], (p[0] + 0.003, y - 0.045, z + 0.040), eje='x', lados=12, fin=METAL, color='#969a9f', espejo=True)

    def espejos(self, z, y, tam=(0.158, 0.112, 0.084), color=None, luz=False):
        """`color='lata'` pinta la concha del color del carro."""
        p, _ = self.lado.punto(z, y)
        ax, ay, az = tam
        fin, tono = (PROPIA, '#ffffff') if color == 'lata' else (PLASTICO, '#1a1b1f')
        caja_bisel(self.opaca, (p[0] + 0.036, p[1] - 0.012, p[2] - 0.006), (0.090, 0.030, 0.050), (0, 0.18, -0.15), 0.009, 3, PLASTICO, '#16171a', espejo=True)
        cx = p[0] + 0.043 + ax * 0.5
        caja_bisel(self.opaca, (cx, p[1] + 0.016, p[2] + 0.004), tam, (0, 0.22, 0.04), min(ay, az) * 0.42, 5, fin, tono, espejo=True)
        caja_bisel(self.adorno, (cx + 0.004, p[1] + 0.016, p[2] + 0.002 + az * 0.5), (ax * 0.81, ay * 0.75, 0.006), (0, 0.22, 0.04), 0.0028, 1, METAL, '#c4d0d8', espejo=True)
        if luz:
            caja_bisel(self.adorno, (cx + ax * 0.16, p[1] + 0.020, p[2] - az * 0.47), (ax * 0.5, 0.012, 0.012), (0, 0.22, 0.04), 0.004, 2, DIRECCIONAL, '#d9862a', espejo=True)

    def cuello(self, y, z, comba, medio, ancho=0.052):
        """Rejilla de plástico entre el capó y el parabrisas."""
        linea = lambda a, b, n: [self.g.cerca((x, y, z + comba * x * x)) for x in [mezcla(a, b, i / n) for i in range(n + 1)]]
        marco(self.sobre, linea(-medio, medio, 24), perfil_cinta(ancho, 0.0035, 0.006), PLASTICO, '#151619', cerrado=False, espejo=False)
        for a, b in ((-medio * 0.82, -medio * 0.18), (medio * 0.18, medio * 0.82)):
            for d in (-0.012, 0.0, 0.012):
                marco(self.sobre, [((q[0], q[1] + 0.0036, q[2] + d), n) for q, n in linea(a, b, 8)], perfil_cinta(0.005, 0.0012, 0.002), MATE, '#050506', cerrado=False, espejo=False)

    def plumilla(self, carta, x0, x1, y0, y1):
        d = -1.0 if carta is self.parab else 1.0
        p, _ = carta.punto(x0, y0)
        caja_bisel(self.adorno, (p[0], p[1] - 0.004, p[2] + d * 0.010), (0.026, 0.020, 0.028), (0.4, 0, 0), 0.004, 1, PLASTICO, '#121316')
        brazo, goma = [], []
        for i in range(8):
            t = i / 7.0
            p, n = carta.punto(mezcla(x0, x1, t), mezcla(y0, y1, t))
            brazo.append(tuple(p[q] + n[q] * (0.010 if i < 6 else 0.004) for q in range(3)))
            p, n = carta.punto(mezcla(x0, x1, 0.22 + 0.78 * t), mezcla(y0 + 0.016, y1 + 0.012, 0.22 + 0.78 * t))
            goma.append(tuple(p[q] - n[q] * 0.003 for q in range(3)))
        tubo(self.adorno, brazo, [0.005, 0.0044, 0.004, 0.0037, 0.0034, 0.0032, 0.003, 0.0026], lados=6, fin=PLASTICO, color='#111215')
        tubo(self.adorno, goma, 0.0038, lados=5, fin=CAUCHO, color='#141518')

    def rieles(self, x, z0, z1, alto=0.066, r=0.019, color='#1c1d20', barra=None):
        """Portaequipajes: dos barras con patas anchas que nacen del techo."""
        en = lambda z, k: (self.encima.punto(x, z)[0][0], self.encima.punto(x, z)[0][1] + k, z)
        zs = [(0.32 * q, mezcla(-0.014, alto + 0.002, paso(0.0, 0.86, q) ** 0.72), mezcla(1.0, 1.42, math.sin(math.pi * min(1.0, q * 1.05)) ** 0.8) if q else 0.7) for q in [i / 9 for i in range(10)]]
        tubo(self.sobre, [en(z0 + d, k) for d, k, _ in zs], [r * q for _, _, q in zs], lados=12, fin=PLASTICO, color=color, espejo=True)
        tubo(self.sobre, [en(z1 - d, k) for d, k, _ in zs], [r * q for _, _, q in zs], lados=12, fin=PLASTICO, color=color, espejo=True)
        fin, tono = barra or (PLASTICO, color)
        tubo(self.sobre, [en(mezcla(z0 + 0.31, z1 - 0.31, i / 6), alto + 0.002) for i in range(7)], r * 0.98, lados=12, fin=fin, color=tono, espejo=True)

    def antena(self, x, z, alto=0.37, cae=0.42):
        p, _ = self.encima.punto(x, z)
        caja_bisel(self.adorno, (p[0], p[1] + 0.006, p[2]), (0.018, 0.016, 0.036), (0.25, 0, 0), 0.003, 1, PLASTICO, '#151618')
        tubo(self.adorno, [(p[0], p[1] + 0.012, p[2] + 0.005), (p[0] - 0.006, p[1] + alto * 0.57, p[2] + cae * 0.52), (p[0] - 0.011, p[1] + alto, p[2] + cae)], [0.0038, 0.0024, 0.0018],
             lados=6, fin=PLASTICO, color='#151618')

    def bajos(self, piso, medio, guarda=True, escape=0.42):
        """Guardapolvos, piso, ejes y exhosto. `escape=None`: eléctrico, con la batería plana de eje a eje y sin exhosto."""
        R, r = self.r_arco, self.r_llanta
        (z0, z1), W = self.ejes, medio
        for ze in self.ejes:
            borde = self.lado.punto(ze, r + R)[0][0] - 0.016
            gp, gn = [], []
            for xv in (W * 0.63, borde):
                rp, rn = [], []
                for ia in range(29):
                    ang = mezcla(math.pi + 0.15, -0.15, ia / 28)
                    rp.append((xv, r + math.sin(ang) * (R + 0.004), ze + math.cos(ang) * (R + 0.004)))
                    rn.append((0.0, -math.sin(ang), -math.cos(ang)))
                gp.append(rp)
                gn.append(rn)
            malla_cuadricula(self.opaca, gp, gn, PLASTICO, '#111214', espejo=True)
            caja_bisel(self.opaca, (W * 0.63, (r + R + piso + 0.02) * 0.5, ze), (0.016, r + R - piso - 0.02, R * 2.05), (0, 0, 0), 0.004, 1, PLASTICO, '#0e0f11', espejo=True)
            if guarda:
                caja_bisel(self.opaca, (borde - 0.080, piso - 0.002, ze + R + 0.006), (0.165, 0.110, 0.008), (-0.10, 0.0, 0.0), 0.003, 1, CAUCHO, '#151618', espejo=True)
            tubo(self.opaca, [(-W * 0.73, r - 0.02, ze), (W * 0.73, r - 0.02, ze)], 0.022, lados=8, fin=METAL, color='#2b2c2f')
        medio_z = (z0 + z1) * 0.5
        caja_bisel(self.opaca, (0.0, piso - 0.008, medio_z), (W * 1.78, 0.024, z1 - z0 - R * 2 - 0.03), (0, 0, 0), 0.006, 1, MATE, '#101113')
        caja_bisel(self.opaca, (0.0, piso + 0.050, medio_z), (W * 1.20, 0.024, z1 - z0 + 0.80), (0, 0, 0), 0.006, 1, MATE, '#101113')
        if escape is None:
            caja_bisel(self.opaca, (0.0, piso + 0.012, medio_z), (W * 1.50, 0.070, z1 - z0 - R * 1.7), (0, 0, 0), 0.012, 2, METAL, '#26282b')
            return
        torno(self.opaca, [(0.001, 0.0), (0.062, 0.01), (0.062, 0.26), (0.001, 0.27)], (escape - 0.01, piso - 0.008, z1 + 0.02), eje='z', lados=14, fin=METAL, color='#4e4d4b', tapas=False)
        fin_cola = self.luneta.punto(escape, piso + 0.06)[0][2]
        torno(self.opaca, [(0.021, 0.0), (0.021, 0.20), (0.018, 0.202), (0.018, 0.12)], (escape, piso - 0.020, fin_cola - 0.185), eje='z', giro=(-0.05, 0.0, 0.0), lados=16, fin=METAL,
              color='#8f9296', tapas=False)

    # -- Placas --

    def placa(self, y, detras=False, que='particular', sale=0.0):
        """Chapa de 33 × 15 cm sobre su marco."""
        d = 1.0 if detras else -1.0
        p, _ = (self.luneta if detras else self.frente).punto(0.0, y)
        z = p[2] + d * (sale + 0.008)
        caja_bisel(self.adorno, (0.0, y, z), (0.352, 0.170, 0.011), (0, 0, 0), 0.003, 1, PLASTICO, '#151618')
        zl, x = z + d * 0.0070, -0.165 * d
        letrero_cuadricula(self.letreros, que, [[(x, y - 0.075, zl), (x, y + 0.075, zl)], [(-x, y - 0.075, zl), (-x, y + 0.075, zl)]], [[(0.0, 0.0, d)] * 2] * 2)

    def calcomania(self, evalua, u0, u1, v0, v1, margen, nu, nv, que='placa', fondo='#eeece4'):
        """Rectángulo pintado con letras, pegado a la lata."""
        gb, nb, gl, nl = [], [], [], []
        du, dv = margen * math.copysign(1, u1 - u0), margen * math.copysign(1, v1 - v0)
        for i in range(nu):
            fb, mb, fl, ml = [], [], [], []
            for k in range(nv):
                tu, tv = i / (nu - 1), k / (nv - 1)
                p, n = evalua(mezcla(u0, u1, tu), mezcla(v0, v1, tv))
                fb.append(tuple(p[q] + n[q] * 0.0014 for q in range(3)))
                mb.append(n)
                p, n = evalua(mezcla(u0 + du, u1 - du, tu), mezcla(v0 + dv, v1 - dv, tv))
                fl.append(tuple(p[q] + n[q] * 0.0026 for q in range(3)))
                ml.append(n)
            gb.append(fb)
            nb.append(mb)
            gl.append(fl)
            nl.append(ml)
        if fondo:
            malla_cuadricula(self.adorno, gb, nb, PINTURA, fondo, espejo=False)
        letrero_cuadricula(self.letreros, que, gl, nl)

    def exportar(self, id, rueda):
        exportar_binario(sys.argv[sys.argv.index('--') + 1], self.opaca, self.salon, self.vidrio, self.adorno, rueda, self.letreros, self.sobre)
        print(id, *(f'{k}={len(getattr(self, k).idx) // 3}' for k in ('opaca', 'sobre', 'salon', 'vidrio', 'adorno')), f'rueda={len(rueda.idx) // 3}', f'letreros={len(self.letreros)}')


def desgaste(ejes, largo, medio, manijas=(), sol=1.0):
    """Tono de la lata (1 = pintura intacta): sol en lo que mira al cielo y roce en esquinas, estribo y manijas."""
    def tono(x, y, z, nx, ny, nz):
        s = sol * paso(0.75, 1.0, ny) * paso(0.74, 1.56, y)
        bajo = paso(0.32, 0.20, y)
        lejos = paso(medio * 0.60, medio * 0.95, abs(x)) * paso(0.62, 0.26, y)
        esquina = max(paso(0.34, 0.04, z), paso(largo - 0.30, largo - 0.04, z)) * lejos
        mano = 0.0
        for zm, ym in manijas:
            mano = max(mano, paso(0.10, 0.022, math.hypot(z - zm, y - ym)))
        gaste = clamp(sol * (bajo * 0.11 + esquina * 0.09 + mano * paso(0.55, 0.85, abs(nx)) * 0.09), 0.0, 0.20)
        return (clamp((1.0 + 0.025 * s) * (1.0 - gaste * 0.82)), clamp((1.0 + 0.030 * s) * (1.0 - gaste * 0.92)), clamp((1.0 + 0.048 * s) * (1.0 - gaste * 0.72)))
    return tono


def labio(ejes, r_llanta, r_arco, sale=0.013, techo=0.82, piso=0.2):
    """Relieve de los pasos de rueda para `Piel(relieve=...)`."""
    def relieve(p, n):
        x, y, z = p
        if abs(x) < 0.5 or y > techo or y < piso:
            return (0.0, 0.0, 0.0)
        d = min(math.hypot(z - ze, y - r_llanta) for ze in ejes)
        k = sale * paso(r_arco + 0.085, r_arco + 0.018, d) * paso(piso, piso + 0.10, y) if d > r_arco - 0.06 else 0.0
        return (math.copysign(k * abs(n[0]), x), 0.0, 0.0)
    return relieve


def nervio(y0, sube, z0, z1, alto=0.008, arriba=0.05, abajo=0.10, difumina=0.35):
    """Línea de carácter del costado: un lomo que nace en `z0`, sube con pendiente `sube` y muere en `z1`."""
    def relieve(p, n):
        x, y, z = p
        if abs(x) < 0.5 or abs(n[0]) < 0.4:
            return (0.0, 0.0, 0.0)
        d = y - y0 - (z - z0) * sube
        k = alto * (paso(-abajo, 0.0, d) if d < 0 else paso(arriba, 0.0, d)) * paso(z0, z0 + difumina, z) * paso(z1, z1 - difumina, z)
        return (math.copysign(k, x), 0.0, 0.0)
    return relieve


def suma(*relieves):
    return lambda p, n: tuple(sum(v) for v in zip(*(r(p, n) for r in relieves)))


def pliegues(pliegue=3, capo=0.72, bomper=0.55, filo=0.42, hombro=0.30, repisa=0.45, base=0.30, cola_filo=0.30):
    """Filos de la malla: devuelve las dos funciones que pide `Piel`."""
    def por_fila(i, j):
        punta = j < 6 or j > 16
        if i == 4 and punta:
            return repisa
        if i == 5 and punta:
            return repisa * 0.78
        if i == 7:
            return filo if j < 6 else cola_filo if j > 15 else hombro
        if i == 11:
            return base
        return 0.0

    def por_columna(i, j):
        if j == pliegue and 6 <= i <= 10:
            return capo
        if j == pliegue and 2 <= i < 6:
            return bomper
        return 0.0
    return por_fila, por_columna
