"""Buses de una sola piel: la caja con sus esquinas redondas, un costado con puerta y otro sin ella, y el salón de pasajeros."""
import copy
import math
from contextlib import contextmanager

import bmesh

from coche import Coche, NEGRO
from piel import Carta, curva_en_carta, junta, marco, pestana
from taller_blender import (
    CAUCHO, DIRECCIONAL, LED, MATE, METAL, PINTURA, PLASTICO, PROPIA, VIDRIO, Malla, V, caja_bisel, de_V, malla_cuadricula, mezcla, perfil_cinta, subdividir_borde, torno, tubo,
)


def filas_caja(f):
    """`planta`: seis pasos de la cara, del centro a la esquina, como (parte del ancho, cuánto se atrasa). `cola`: cuatro de la espalda, de la esquina al centro.
    `alturas`: (y, medio ancho, z de la cara, z de la espalda, cuánto redondea la planta); la última es el borde del techo. `zs`: estaciones del costado."""
    zs, salida = f['zs'], []
    hondo, corto = f['planta'][-1][1], f['cola'][0][1]
    for y, w, zf, zr, k in f['alturas']:
        a, b = max(zs[0], zf + hondo * k + 0.13), min(zs[-1], zr - corto - 0.13)
        fila = [(x * w, y, zf + dz * k) for x, dz in f['planta']]
        fila += [(w, y, a + (z - zs[0]) * (b - a) / (zs[-1] - zs[0])) for z in zs]
        fila += [(x * w, y, zr - dz) for x, dz in f['cola']]
        salida.append(fila)
    riel = salida[-1]
    for u, t in ((0.74, 0.74), (0.40, 0.95), (0.0, 1.0)):
        salida.append([(x * u, mezcla(y, f['techo'](z), t), z) for x, y, z in riel])
    return salida


class Una(Malla):
    """Malla de un solo costado: lo que se arma aquí no se repite del otro lado."""

    def agregar_tris(self, verts, normals, tris, fin, color='#ffffff', espejo=False):
        super().agregar_tris(verts, normals, tris, fin, color, False)

    def agregar_bmesh(self, bm, fin, color='#ffffff', espejo=False, angulo_suave=36.0, libre=True):
        super().agregar_bmesh(bm, fin, color, False, angulo_suave, libre)

    def volcar(self, malla, voltear):
        s, base = -1.0 if voltear else 1.0, len(malla.pos) // 3
        for i in range(0, len(self.pos), 3):
            malla.pos.extend((self.pos[i] * s, self.pos[i + 1], self.pos[i + 2]))
            malla.nor.extend((self.nor[i] * s, self.nor[i + 1], self.nor[i + 2]))
        malla.col.extend(self.col)
        malla.fin.extend(self.fin)
        for i in range(0, len(self.idx), 3):
            a, b, c = self.idx[i:i + 3]
            malla.idx.extend((base + a, base + c, base + b) if voltear else (base + a, base + b, base + c))


class Colectivo(Coche):
    """Un coche con forma de caja. El conductor va a la izquierda (x < 0) y la puerta a la derecha."""

    MALLAS = ('opaca', 'sobre', 'salon', 'vidrio', 'adorno')

    def __init__(self, piel, ejes, r_llanta, r_arco, lata, largo, medio, alto):
        super().__init__(piel, ejes, r_llanta, r_arco, lata, radio_carta=0.80, eje_frente=0.62, eje_atras=largo - 1.0, cintura=1.0)
        self.L, self.W, self.H, self.izq = largo, medio, alto, None
        piel.tramo = 0.075
        # La cara y la espalda son casi planas: se dibujan en metros vistas de frente.
        self.frente = Carta(self.parab.punto, self.parab.plano, lambda p, n: p[2] < 1.25 and n[2] < -0.12)
        self.parab = self.frente
        self.atras = self.luneta = Carta(self.luneta.punto, self.luneta.plano, lambda p, n: p[2] > largo - 0.7 and n[2] > 0.25)

    # -- Pintura --

    def faja(self, y0, y1, color, donde=lambda p, n: True, fin=PINTURA, hasta=None):
        """Franja a nivel que da la vuelta al bus por donde diga `donde`."""
        bm = self.piel.bm
        for y in (y0, y1):
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=2e-5, plane_co=V(0, y, 0), plane_no=V(0, 1, 0))
        if hasta:
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=2e-5, plane_co=V(0, 0, hasta), plane_no=V(0, 0, 1))
        self.zonas.append((fin, color))
        for f in bm.faces:
            p, n = de_V(f.calc_center_median()), de_V(f.normal)
            if y0 < p[1] < y1 and donde(p, n):
                f.material_index = len(self.zonas)

    # -- Trazos largos: un costado recto no pide pasos cortos --

    def tira(self, carta, puntos, ancho, alto=0.004, fondo=0.008, fin=PLASTICO, color=NEGRO, espejo=True, tramo=0.13, clavar=0.0, hundir=0.0, malla=None):
        super().tira(carta, puntos, ancho, alto, fondo, fin, color, espejo, max(0.09, tramo), clavar, hundir, malla)

    def junta(self, carta, puntos, **k):
        junta(self.sobre, curva_en_carta(carta, puntos, tramo=0.06), self.lata, **k)

    def tapa(self, carta, contorno, ancho=0.0036, espejo=False):
        junta(self.sobre, [carta.punto(*q) for q in subdividir_borde(contorno, 0.07)], self.lata, ancho=ancho, cerrada=True, espejo=espejo)

    # -- Costados distintos --

    def partir(self):
        """Desde aquí `self.piel` es el costado derecho y `self.izq` el izquierdo, dibujado como si fuera el derecho."""
        self.izq = copy.copy(self.piel)
        self.izq.bm = self.piel.bm.copy()

    @contextmanager
    def mano(self, derecha):
        """Lo que se arme adentro queda en un solo costado; siempre se dibuja con x positiva."""
        casa = {k: getattr(self, k) for k in self.MALLAS}
        for k in casa:
            setattr(self, k, Una())
        try:
            yield
        finally:
            for k, malla in casa.items():
                getattr(self, k).volcar(malla, not derecha)
                setattr(self, k, malla)

    def cerrar_piel(self, color=None):
        for derecha, piel in ((True, self.piel), (False, self.izq)):
            with self.mano(derecha):
                piel.exportar(self.opaca, color or self.lata, zonas=self.zonas)
        for borde in self.pasos.values():
            pestana(self.opaca, borde, 0.040, PROPIA, self.lata, cerrado=False)
            marco(self.sobre, borde, perfil_cinta(0.012, 0.0050, 0.014), CAUCHO, '#17181a', cerrado=False)

    # -- Ventanas y luces --

    def ventana(self, contorno, borde, corredera=None, tono='#10171a'):
        """Ventana de aluminio. `corredera`: altura del travesaño; arriba se corre un vidrio sobre el otro."""
        self.poner_vidrio(self.lado, contorno, borde, color=tono, cinta=0.026, hundir=0.012, goma='#141517')
        self.borde(self.lado, contorno, 0.017, 0.0010, 0.012, METAL, '#9da2a5', adentro=0.018, hundir=0.004)
        if not corredera:
            return
        us, vs = [q[0] for q in contorno], [q[1] for q in contorno]
        a, b, arriba = min(us) + 0.012, max(us) - 0.012, max(vs) - 0.012
        self.tira(self.lado, [(a, corredera), ((a + b) / 2, corredera), (b, corredera)], 0.024, 0.0020, 0.014, METAL, '#a3a8ab', hundir=0.004)
        for z, h in ((mezcla(a, b, 0.485), 0.004), (mezcla(a, b, 0.515), 0.010)):
            self.tira(self.lado, [(z, corredera), (z, (corredera + arriba) / 2), (z, arriba)], 0.016, 0.0015, 0.010, METAL, '#8d9295', hundir=h)
        p, _ = self.lado.punto(mezcla(a, b, 0.43), mezcla(corredera, arriba, 0.42))
        caja_bisel(self.adorno, (p[0] - 0.004, p[1], p[2]), (0.012, 0.050, 0.016), (0, 0, 0), 0.004, 2, PLASTICO, '#101113', espejo=True)

    def cocuyo(self, p, n, tam=(0.085, 0.030, 0.034), color='#e08a1c', fin=DIRECCIONAL, espejo=True):
        """Lucecita de gálibo sobre su base."""
        rumbo = math.atan2(-n[0], -n[2]) if abs(n[2]) > abs(n[0]) else math.copysign(math.pi / 2, -n[0])
        caja_bisel(self.sobre, tuple(p[k] + n[k] * 0.004 for k in range(3)), (tam[0] + 0.022, tam[1] + 0.018, 0.012), (0, rumbo, 0), 0.004, 1, PLASTICO, '#17181a', espejo=espejo)
        caja_bisel(self.adorno, tuple(p[k] + n[k] * 0.014 for k in range(3)), tam, (0, rumbo, 0), 0.010, 3, fin, color, espejo=espejo)

    def oreja(self, y, z, sale=0.20, caja=(0.185, 0.360, 0.075)):
        """Espejo grande colgado de un brazo de tubo."""
        p, _ = self.lado.punto(z, y)
        x = p[0] + sale
        tubo(self.sobre, [(p[0] - 0.02, y, z), (p[0] + 0.08, y + 0.035, z - 0.10), (x - 0.02, y + 0.020, z - 0.22), (x, y - 0.07, z - 0.25), (x, y - 0.52, z - 0.25), (x - 0.05, y - 0.58, z - 0.22), (p[0] - 0.01, y - 0.60, z - 0.06)],
             0.0115, lados=9, fin=PLASTICO, color=NEGRO, espejo=True)
        for h, alto, tono in ((0.23, caja[1], '#c3ced5'), (0.485, 0.135, '#b7c4cc')):
            caja_bisel(self.opaca, (x, y - h, z - 0.262), (caja[0], alto, caja[2]), (0, 0.16, 0), 0.030, 4, PLASTICO, '#1a1b1e', espejo=True)
            caja_bisel(self.adorno, (x + 0.004, y - h, z - 0.223), (caja[0] * 0.84, alto * 0.86, 0.006), (0, 0.16, 0), 0.0028, 1, METAL, tono, espejo=True)


# ---- Salón ---------------------------------------------------------------------------------------------------------

def silla(malla, adorno, x, z, piso, ancho=0.76, puestos=2, tela='#7a2620', vivo='#d9c9a8', tubos='#b9bdc0'):
    """Banca de vinilo con armazón de tubo y agarradera para el que va de pie."""
    w = ancho / puestos
    for k in range(puestos):
        cx = x - ancho / 2 + w * (k + 0.5)
        caja_bisel(malla, (cx, piso + 0.420, z), (w - 0.008, 0.105, 0.410), (-0.05, 0, 0), 0.040, 3, MATE, tela)
        caja_bisel(malla, (cx, piso + 0.735, z + 0.225), (w - 0.008, 0.560, 0.085), (0.17, 0, 0), 0.036, 3, MATE, tela)
        caja_bisel(malla, (cx, piso + 0.905, z + 0.207), (w - 0.060, 0.012, 0.010), (0.17, 0, 0), 0.003, 1, MATE, vivo)
    a, b = x - ancho / 2 + 0.03, x + ancho / 2 - 0.03
    tubo(malla, [(a, piso + 0.36, z + 0.21), (a, piso + 0.96, z + 0.315), (a + 0.05, piso + 1.045, z + 0.330), (b - 0.05, piso + 1.045, z + 0.330), (b, piso + 0.96, z + 0.315), (b, piso + 0.36, z + 0.21)], 0.0125, lados=8, fin=METAL, color=tubos)
    for q in (a, b):
        tubo(malla, [(q, piso, z - 0.15), (q, piso + 0.36, z - 0.17), (q, piso + 0.36, z + 0.20), (q, piso, z + 0.20)], 0.0115, lados=6, fin=METAL, color=tubos)


def flecos(malla, a, b, n, largo=0.075, colores=('#a51f1a', '#d9a52b'), espejo=False):
    """Fleco de borlas entre dos puntos: el adorno infaltable del parabrisas."""
    tubo(malla, [a, tuple((a[k] + b[k]) / 2 for k in range(3)), b], 0.008, lados=6, fin=MATE, color=colores[1], espejo=espejo)
    for i in range(n):
        p = tuple(mezcla(a[k], b[k], (i + 0.5) / n) for k in range(3))
        torno(malla, [(0.004, 0.0), (0.010, -0.012), (0.008, -0.022), (0.013, -largo), (0.001, -largo - 0.002)], p, eje='y', lados=7, fin=MATE, color=colores[i % len(colores)], espejo=espejo, tapas=False)


def timon(malla, x, y, z, r=0.225, inclina=-1.02):
    """Timón grande y casi acostado, con su columna."""
    c, s = math.cos(inclina), math.sin(inclina)
    en = lambda u, v, h=0.0: (x + u, y + v * c - h * s, z + v * s + h * c)
    tubo(malla, [en(math.cos(i / 36 * math.tau) * r, math.sin(i / 36 * math.tau) * r) for i in range(36)], 0.0150, lados=10, fin=CAUCHO, color='#17181b', cerrado=True)
    for a in (0.35, math.pi - 0.35, -math.pi / 2):
        tubo(malla, [en(0.0, 0.0, -0.03), en(math.cos(a) * r * 0.5, math.sin(a) * r * 0.5, -0.022), en(math.cos(a) * r, math.sin(a) * r)], [0.016, 0.012, 0.010], lados=8, fin=PLASTICO, color='#25272b')
    caja_bisel(malla, en(0.0, 0.0, -0.02), (0.12, 0.10, 0.045), (inclina, 0, 0), 0.018, 3, PLASTICO, '#1d1f23')
    tubo(malla, [en(0.0, 0.0, -0.03), en(0.0, 0.0, -0.52)], [0.036, 0.046], lados=12, fin=PLASTICO, color='#1a1b1f')


def lamina(malla, puntos, fin, color, n):
    """Cuadrilátero suelto: cuatro esquinas en orden y hacia dónde mira."""
    a, b, c, d = puntos
    malla_cuadricula(malla, [[a, d], [b, c]], [[n, n], [n, n]], fin, color)


def tablero(malla, adorno, x, y, z, ancho):
    """Cuadro de relojes con su visera."""
    caja_bisel(malla, (x, y, z), (ancho, 0.150, 0.180), (-0.35, 0, 0), 0.030, 3, PLASTICO, '#1e2024')
    for dx, r in ((-0.105, 0.045), (0.0, 0.045), (0.095, 0.030), (0.165, 0.022)):
        centro = (x + dx, y + 0.026, z + 0.098)
        torno(adorno, [(r - 0.004, 0.0), (r, 0.0), (r, 0.008), (r - 0.004, 0.008)], centro, eje='z', giro=(-0.35, 0, 0), lados=20, fin=METAL, color='#a9aeb2', tapas=False)
        torno(adorno, [(0.001, 0.002), (r - 0.004, 0.002)], centro, eje='z', giro=(-0.35, 0, 0), lados=16, fin=LED, color='#3b7a5a', tapas=False)


__all__ = ['Colectivo', 'Una', 'VIDRIO', 'filas_caja', 'flecos', 'lamina', 'silla', 'tablero', 'timon']
