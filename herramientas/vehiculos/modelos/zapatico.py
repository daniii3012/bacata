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
    PROPIA, SALON, STOP, VIDRIO,
    Malla, caja_bisel, clamp, construir_guia_loft, contorno_2d, cordon,
    exportar_binario, letrero_cuadricula, malla_cuadricula, mezcla,
    offset_poligono, panel_2d_sobre_guia, paso, perfil_cinta,
    recortar_poligono_y, torno, tubo,
)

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


def y_cintura(z):
    if z < 0.85:
        return mezcla(0.725, 0.935, paso(0.10, 0.85, z))
    return mezcla(0.945, 1.015, paso(0.85, 3.38, z))


def y_techo_centro(z):
    pts = [
        (0.92, 0.955), (1.18, 1.215), (1.42, 1.435), (1.55, 1.524),
        (1.78, 1.560), (2.18, 1.570), (2.62, 1.562), (2.94, 1.535),
        (3.11, 1.482), (3.24, 1.265), (3.38, 0.990),
    ]
    if z <= pts[0][0]:
        return pts[0][1]
    if z >= pts[-1][0]:
        return pts[-1][1]
    for (z0, y0), (z1, y1) in zip(pts, pts[1:]):
        if z <= z1:
            return mezcla(y0, y1, (z - z0) / (z1 - z0))
    return pts[-1][1]


def y_capo_centro(z):
    """Perfil suave y tenso de la corona central del capó del Atos Prime (sin hoyuelos)."""
    t = clamp((z - 0.102) / (0.94 - 0.102))
    return 0.720 + 0.242 * (t ** 0.78)


def construir_guias():
    """Superficies maestras clase A en Subsurf: cuerpo bajo (con nervaduras y arcos) y cabina alta."""
    z_side = [0.28, 0.42, 0.56, 0.68, 0.82, 0.98, 1.25, 1.58, 1.92, 2.26, 2.60, 2.86, 3.06, 3.24, 3.38]
    w_side_rel = [0.918, 0.970, 0.989, 0.996, 0.996, 0.996, 0.998, 1.000, 1.000, 1.000, 0.998, 0.995, 0.994, 0.978, 0.942]

    filas_spec = [
        ('piso',      0.865, 0.105, 3.430, 0.198, 0.200, 0.208, 0.238, 0.54, 0.19, 0.56, 3.38),
        ('estribo_b', 0.922, 0.048, 3.515, 0.255, 0.238, 0.245, 0.295, 0.62, 0.14, 0.64, 3.44),
        ('estribo_a', 0.968, 0.015, 3.552, 0.355, 0.292, 0.298, 0.385, 0.67, 0.105, 0.68, 3.48),
        ('bomper',    0.988, 0.000, 3.565, 0.475, 0.440, 0.452, 0.480, 0.695, 0.095, 0.70, 3.505),
        ('bocel',     0.992, 0.014, 3.555, 0.542, 0.535, 0.550, 0.552, 0.700, 0.108, 0.700, 3.500),
        ('escalon',   0.992, 0.050, 3.478, 0.578, 0.615, 0.635, 0.592, 0.690, 0.148, 0.685, 3.445),
        ('media',     0.989, 0.072, 3.465, 0.652, 0.745, 0.785, 0.745, 0.688, 0.180, 0.685, 3.410),
        ('caracter',  0.984, 0.102, 3.440, 0.718, 0.848, 0.905, 0.895, 0.672, 0.218, 0.672, 3.385),
        ('hombro',    0.948, 0.125, 3.405, 0.742, 0.928, 0.982, 0.972, 0.632, 0.245, 0.635, 3.350),
        ('cintura',   0.918, 0.200, 3.360, 0.782, 0.948, 1.008, 0.992, 0.545, 0.300, 0.560, 3.310),
    ]

    estaciones_c = []
    for fi, (_, xs, zf, zr, yf, ydf, ydr, yr, fcx, fcz, rcx, rcz) in enumerate(filas_spec):
        fila = []
        for k in range(5):
            t = k / 4.0
            ang = t * (math.pi * 0.5)
            x = math.sin(ang) * fcx
            z = mezcla(zf, fcz, (1.0 - math.cos(ang)) ** 1.15)
            y = (y_capo_centro(z) - 0.010 * (t * t)) if fi >= 8 else (yf - 0.004 * (t * t))
            fila.append((x, y, z))
        for zs, wr in zip(z_side, w_side_rel):
            if zs < 0.98:
                u = paso(0.28, 0.98, zs)
                y = mezcla(yf + (0.014 if fi >= 6 else 0.0), ydf, u)
                if fi == 8:
                    y = y_capo_centro(zs) - 0.020
                elif fi == 9:
                    y = y_capo_centro(zs) - 0.010
            elif zs <= 3.10:
                u = (zs - 0.98) / (3.10 - 0.98)
                y = mezcla(ydf, ydr, u)
            else:
                u = (zs - 3.10) / (3.38 - 3.10)
                y = mezcla(ydr, yr, u)
            x = W_HALF * xs * wr
            if fi == 7:
                x += 0.005 * paso(0.32, 0.55, zs) * paso(3.40, 3.18, zs)
            fila.append((x, y, zs))
        for k in range(1, 5):
            t = k / 4.0
            ang = t * (math.pi * 0.5)
            x = math.cos(ang) * rcx
            z = mezcla(rcz, zr, math.sin(ang) ** 1.1)
            y = yr + (0.006 if fi >= 7 else 0.0) * (1.0 - math.cos(ang))
            fila.append((x, y, z))
        estaciones_c.append(fila)

    # Cierre superior monótono y sin pliegues en el frente del capó
    fila_mid_top = []
    fila_top = []
    for px, py, pz in estaciones_c[-1]:
        xm = px * 0.50
        zm = pz + (0.022 if pz < 0.30 else 0.0)
        zt = pz + (0.042 if pz < 0.30 else 0.0)
        if pz < 0.96:
            ym = y_capo_centro(zm) - 0.004 * ((xm / 0.65) ** 2)
            yt = y_capo_centro(zt) + 0.004
        else:
            ym = py + 0.008
            yt = py + 0.012
        fila_mid_top.append((xm, ym, zm))
        fila_top.append((0.0, yt, zt))
    estaciones_c.append(fila_mid_top)
    estaciones_c.append(fila_top)
    estaciones_c.insert(0, [(0.0, p[1] - 0.008, p[2]) for p in estaciones_c[0]])

    def relieve_arcos(x, y, z, nx, ny, nz):
        ax = abs(x)
        dx = 0.0
        if ax >= 0.58 and y <= 0.80:
            for ze in (EJE_DEL, EJE_TRAS):
                d = math.hypot(z - ze, y - R_LLANTA)
                if R_ARCO - 0.03 < d < R_ARCO + 0.068 and y > 0.21:
                    labio = paso(R_ARCO + 0.066, R_ARCO + 0.022, d) * paso(0.20, 0.29, y)
                    dx = max(dx, 0.015 * (labio ** 0.85))
        dy = 0.0
        if 0.14 < z < 0.84 and y > 0.72 and ny > 0.70:
            x_nerv = mezcla(0.30, 0.54, paso(0.14, 0.84, z))
            dn = abs(ax - x_nerv)
            if dn < 0.075:
                dy += 0.005 * (1.0 - paso(0.0, 0.075, dn)) * paso(0.14, 0.24, z) * paso(0.85, 0.74, z)
        return (math.copysign(dx, x) if dx else 0.0, dy, 0.0)

    guia_cuerpo = construir_guia_loft(
        estaciones_c,
        creases_v={1: 0.48, 3: 0.30, 6: 0.55, 8: 0.50, 9: 0.34},
        subsurf=2 if BORRADOR else 3,
        espejo=True,
        desplazamiento=relieve_arcos,
    )

    # Falda inferior extendida hasta y=0.82 para que Subsurf-3 no encoja el borde de la cintura ni el parabrisas!
    cab_spec = [
        (-0.18, 0.80, 3.455, 0.728, 0.820, 0.825, 0.880, 0.865, 0.660, 0.90, 0.665, 3.395),
        (0.00, 0.90, 3.405, 0.710, 0.942, 0.948, 1.006, 0.985, 0.638, 0.99, 0.642, 3.345),
        (0.22, 1.03, 3.340, 0.686, 1.072, 1.078, 1.120, 1.110, 0.610, 1.12, 0.615, 3.290),
        (0.46, 1.18, 3.270, 0.654, 1.215, 1.222, 1.245, 1.245, 0.580, 1.26, 0.582, 3.228),
        (0.72, 1.35, 3.195, 0.614, 1.368, 1.372, 1.382, 1.372, 0.544, 1.41, 0.546, 3.160),
        (0.92, 1.50, 3.128, 0.574, 1.490, 1.490, 1.488, 1.462, 0.506, 1.54, 0.510, 3.105),
        (1.00, 1.57, 3.095, 0.550, 1.522, 1.526, 1.520, 1.480, 0.478, 1.61, 0.482, 3.078),
    ]
    estaciones_cab = []
    for ci, (_, zf, zr, x_s, yf, ydf, ydr, yr, fxc, fzc, rxc, rzc) in enumerate(cab_spec):
        fila = []
        for k in range(5):
            t = k / 4.0
            ang = t * (math.pi * 0.5)
            x = math.sin(ang) * fxc
            z = mezcla(zf, fzc, (1.0 - math.cos(ang)) ** 1.15)
            y = yf - 0.010 * (t * t) * (1.0 if ci >= 5 else 0.4)
            fila.append((x, y, z))
        z0_s = fzc + 0.04
        z1_s = rzc - 0.04
        for isd in range(9):
            u = isd / 8.0
            zs = mezcla(z0_s, z1_s, u)
            bulge = 1.0 - 0.032 * ((u - 0.45) * 2.0) ** 2
            x = x_s * bulge
            y = mezcla(ydf, ydr, u) + (0.024 * math.sin(u * math.pi) if ci >= 5 else 0.0)
            fila.append((x, y, zs))
        for k in range(1, 5):
            t = k / 4.0
            ang = t * (math.pi * 0.5)
            x = math.cos(ang) * rxc
            z = mezcla(rzc, zr, math.sin(ang) ** 1.12)
            y = yr + 0.010 * (1.0 - math.cos(ang))
            fila.append((x, y, z))
        estaciones_cab.append(fila)

    fila_techo_m = []
    fila_techo_c = []
    for px, py, pz in estaciones_cab[-1]:
        yc = y_techo_centro(pz)
        fila_techo_m.append((px * 0.52, mezcla(py, yc, 0.72), pz))
        fila_techo_c.append((0.0, yc, pz))
    estaciones_cab.append(fila_techo_m)
    estaciones_cab.append(fila_techo_c)

    guia_cabina = construir_guia_loft(
        estaciones_cab,
        creases_v={6: 0.55},
        subsurf=2 if BORRADOR else 3,
        espejo=True,
    )
    return guia_cuerpo, guia_cabina


def eval_cilindrico_frente(guia):
    cz = 0.62
    r_ref = 0.72

    def ev(s, y):
        ang = s / r_ref
        dx = math.sin(ang)
        dz = -math.cos(ang)
        r = guia.rayo((dx * 2.2, y, cz + dz * 2.2), (-dx, 0.0, -dz), 3.0)
        if r is not None:
            return r
        return guia.cerca((dx * 0.68, y, cz + dz * 0.68))
    return ev


def eval_cilindrico_atras(guia):
    cz = 2.98
    r_ref = 0.72

    def ev(s, y):
        ang = s / r_ref
        dx = math.sin(ang)
        dz = math.cos(ang)
        r = guia.rayo((dx * 2.2, y, cz + dz * 2.2), (-dx, 0.0, -dz), 3.0)
        if r is not None:
            return r
        return guia.cerca((dx * 0.68, y, cz + dz * 0.68))
    return ev


def eval_costado_combinado(gc, gcab):
    def ev(z, y):
        # Con la falda de gcab hasta y=0.82, ambos se traslapan limpiamente en y=0.92..0.97 sin ninguna ranura!
        yc = y_cintura(z) - 0.035
        if y < yc - 0.025:
            return gc.lado(z, y, 1.0)
        if y > yc + 0.025:
            return gcab.lado(z, y, 1.0)
        p1, n1 = gc.lado(z, y, 1.0)
        p2, n2 = gcab.lado(z, y, 1.0)
        t = paso(yc - 0.025, yc + 0.025, y)
        p = tuple(mezcla(p1[k], p2[k], t) for k in range(3))
        n = Vector(tuple(mezcla(n1[k], n2[k], t) for k in range(3))).normalized()
        return (p, tuple(n))
    return ev


def puente_superficie(malla, guia, curva_a, curva_b, fin=PROPIA, color=color_lata_taxi, espejo=True,
                      n_filas=5, offset_n=0.0):
    """Tiende una tira limpia de quads entre dos curvas 3D del mismo largo, pegada sobre `guia`."""
    gp, gn = [], []
    for pa, pb in zip(curva_a, curva_b):
        rp, rn = [], []
        for j in range(n_filas):
            t = j / (n_filas - 1)
            pm = (mezcla(pa[0], pb[0], t), mezcla(pa[1], pb[1], t), mezcla(pa[2], pb[2], t))
            ps, ns = guia.cerca(pm)
            if offset_n:
                ps = tuple(ps[k] + ns[k] * offset_n for k in range(3))
            rp.append(ps)
            rn.append(ns)
        gp.append(rp)
        gn.append(rn)
    malla_cuadricula(malla, gp, gn, fin, color, espejo=espejo)


def s_arco_delantero(y):
    """Coordenada cilíndrica `s` donde el arco delantero (r=R_ARCO) corta la altura `y`."""
    dy = y - R_LLANTA
    dx_z = math.sqrt(max(0.0, R_ARCO * R_ARCO - dy * dy))
    z_a = EJE_DEL - dx_z
    return math.atan2(0.735, max(0.04, 0.62 - z_a)) * 0.72


def s_arco_trasero(y):
    """Coordenada cilíndrica `s` donde el arco trasero (r=R_ARCO) corta la altura `y`."""
    dy = y - R_LLANTA
    dx_z = math.sqrt(max(0.0, R_ARCO * R_ARCO - dy * dy))
    z_a = EJE_TRAS + dx_z
    return math.atan2(0.735, max(0.04, z_a - 2.98)) * 0.72


def construir_carroceria(opaca, vidrio, adorno, letreros, gc, gcab):
    ev_frente = eval_cilindrico_frente(gc)
    ev_atras = eval_cilindrico_atras(gc)
    ev_lado = eval_costado_combinado(gc, gcab)
    ev_cuerpo_lado = lambda z, y: gc.lado(z, y, 1.0)
    ev_cab_lado = lambda z, y: gcab.lado(z, y, 1.0)
    paso_p = 0.052 if BORRADOR else 0.030

    def tira_respaldo(eval_fn, curva_uv, ancho=0.024, hondo=-0.011, espejo=True):
        pts, nors = [], []
        for u, v in curva_uv:
            p, n = eval_fn(u, v)
            pts.append(tuple(p[k] + n[k] * hondo for k in range(3)))
            nors.append(n)
        cordon(opaca, pts, nors, perfil_cinta(ancho, 0.002, 0.003), MATE, '#08080a', cerrado=False, espejo=espejo, tapas=False)

    # ------------------------------------------------------------------
    # A. CAPÓ (panel separado con nervaduras, corona limpia y junta de 4,5 mm)
    # ------------------------------------------------------------------
    borde_capo = contorno_2d([
        (-0.30, 0.115, 0.025), (0.30, 0.115, 0.025),
        (0.555, 0.170, 0.055), (0.635, 0.34, 0.045), (0.645, 0.835, 0.018),
        (0.0, 0.855, 0.0),
        (-0.645, 0.835, 0.018), (-0.635, 0.34, 0.045), (-0.555, 0.170, 0.055),
    ], segs_esq=5)
    ev_capo = lambda x, z: gc.arriba(x, z)
    panel_2d_sobre_guia(
        opaca, ev_capo, borde_capo, paso_uv=paso_p, fin=PROPIA, color=color_lata_taxi,
        espejo=False, hem_inset=0.0023, hem_rad=0.0022, flange_hondo=0.011,
    )
    tira_respaldo(ev_capo, borde_capo + [borde_capo[0]], ancho=0.028, hondo=-0.012, espejo=False)

    borde_torpedo = contorno_2d([
        (-0.650, 0.835, 0.015), (0.650, 0.835, 0.015),
        (0.640, 0.955, 0.02), (-0.640, 0.955, 0.02),
    ], segs_esq=4)
    panel_2d_sobre_guia(
        opaca, lambda x, z: gc.arriba(x, min(z, 0.93)), borde_torpedo, paso_uv=0.042,
        fin=PLASTICO, color='#17181b', espejo=False, hem_inset=0.001, hem_rad=0.0015, flange_hondo=0.006, offset_n=-0.004,
    )
    for kx in (-0.36, -0.20, -0.04, 0.12, 0.28, 0.42):
        p, _ = gc.arriba(kx, 0.885)
        caja_bisel(adorno, (p[0], p[1] - 0.002, p[2]), (0.11, 0.005, 0.032), (0.12, 0, 0), 0.0015, 1, MATE, '#0a0b0d')

    # ------------------------------------------------------------------
    # B. BÓMPER DELANTERO (recortado EXACTAMENTE contra el arco de rueda delantero!)
    # ------------------------------------------------------------------
    ys_bd = [0.220, 0.290, 0.370, 0.455, 0.520, 0.562]
    der_arco_f = [(s_arco_delantero(y) - 0.005, y) for y in ys_bd]
    izq_arco_f = [(-s, y) for s, y in reversed(der_arco_f)]
    borde_bomper_del = (
        [(-0.62, 0.202), (0.0, 0.198), (0.62, 0.202)]
        + der_arco_f
        + [(0.64, 0.578), (0.312, 0.588), (0.342, 0.720), (-0.342, 0.720), (-0.312, 0.588), (-0.64, 0.578)]
        + izq_arco_f
    )
    hueco_parrilla = contorno_2d([
        (-0.235, 0.596, 0.016), (0.235, 0.596, 0.016),
        (0.288, 0.705, 0.018), (-0.288, 0.705, 0.018),
    ], segs_esq=5)
    hueco_boca_baja = contorno_2d([
        (-0.385, 0.242, 0.018), (0.385, 0.242, 0.018),
        (0.415, 0.346, 0.020), (-0.415, 0.346, 0.020),
    ], segs_esq=5)
    hueco_exp_der = contorno_2d([
        (0.465, 0.252, 0.022), (0.625, 0.258, 0.026),
        (0.638, 0.348, 0.024), (0.478, 0.348, 0.022),
    ], segs_esq=5)
    hueco_exp_izq = [(-u, v) for u, v in reversed(hueco_exp_der)]

    panel_2d_sobre_guia(
        opaca, ev_frente, borde_bomper_del,
        huecos=[hueco_parrilla, hueco_boca_baja, hueco_exp_der, hueco_exp_izq],
        paso_uv=0.046 if BORRADOR else 0.028, fin=PROPIA, color=color_lata_taxi,
        espejo=False, hem_inset=0.0020, hem_rad=0.0020, flange_hondo=0.012,
    )

    # Parrilla superior + marco cromado + lamas (sin marca ni emblema)
    panel_2d_sobre_guia(
        opaca, ev_frente, hueco_parrilla, paso_uv=0.038, fin=MATE, color='#090a0c',
        espejo=False, hem_inset=0.0, hem_rad=0.0, flange_hondo=0.0, offset_n=-0.042, volver_borde=False,
    )
    pts_par, nors_par = zip(*(ev_frente(u, v) for u, v in hueco_parrilla))
    cordon(opaca, pts_par, nors_par, perfil_cinta(0.011, 0.0045, 0.008), METAL, '#dfe4e8', cerrado=True, espejo=False)
    for y_lama in (0.622, 0.651, 0.680):
        u_max = mezcla(0.228, 0.278, (y_lama - 0.596) / (0.705 - 0.596))
        fila_l = [ev_frente(mezcla(-u_max, u_max, i / 16), y_lama) for i in range(17)]
        cordon(adorno, [tuple(p[k] - n[k] * 0.014 for k in range(3)) for p, n in fila_l], [n for _, n in fila_l],
               perfil_cinta(0.0075, 0.004, 0.018), PLASTICO, '#1b1d21', cerrado=False, espejo=False)
    for x_v in (-0.18, -0.09, 0.0, 0.09, 0.18):
        col_l = [ev_frente(x_v, mezcla(0.600, 0.701, i / 6)) for i in range(7)]
        cordon(adorno, [tuple(p[k] - n[k] * 0.024 for k in range(3)) for p, n in col_l], [n for _, n in col_l],
               perfil_cinta(0.005, 0.003, 0.014), PLASTICO, '#141619', cerrado=False, espejo=False)

    # Boca inferior + lamas
    panel_2d_sobre_guia(
        opaca, ev_frente, hueco_boca_baja, paso_uv=0.042, fin=MATE, color='#08090b',
        espejo=False, hem_inset=0.0, hem_rad=0.0, flange_hondo=0.0, offset_n=-0.044, volver_borde=False,
    )
    pts_bb, nors_bb = zip(*(ev_frente(u, v) for u, v in hueco_boca_baja))
    cordon(opaca, pts_bb, nors_bb, perfil_cinta(0.009, 0.002, 0.038), PLASTICO, '#151619', cerrado=True, espejo=False)
    for y_lama in (0.268, 0.295, 0.322):
        u_max = mezcla(0.378, 0.408, (y_lama - 0.242) / (0.346 - 0.242))
        fila_l = [ev_frente(mezcla(-u_max, u_max, i / 18), y_lama) for i in range(19)]
        cordon(adorno, [tuple(p[k] - n[k] * 0.015 for k in range(3)) for p, n in fila_l], [n for _, n in fila_l],
               perfil_cinta(0.007, 0.004, 0.020), PLASTICO, '#191a1d', cerrado=False, espejo=False)
    for x_v in (-0.26, -0.13, 0.0, 0.13, 0.26):
        col_l = [ev_frente(x_v, mezcla(0.246, 0.342, i / 5)) for i in range(6)]
        cordon(adorno, [tuple(p[k] - n[k] * 0.025 for k in range(3)) for p, n in col_l], [n for _, n in col_l],
               perfil_cinta(0.0055, 0.003, 0.014), PLASTICO, '#131417', cerrado=False, espejo=False)

    # Exploradoras redondas
    for signo in (1.0, -1.0):
        h_exp = hueco_exp_der if signo > 0 else hueco_exp_izq
        panel_2d_sobre_guia(
            opaca, ev_frente, h_exp, paso_uv=0.03, fin=PLASTICO, color='#141518',
            espejo=False, hem_inset=0.0, hem_rad=0.0, flange_hondo=0.0, offset_n=-0.032, volver_borde=False,
        )
        pts_e, nors_e = zip(*(ev_frente(u, v) for u, v in h_exp))
        cordon(opaca, pts_e, nors_e, perfil_cinta(0.009, 0.0025, 0.030), PLASTICO, '#16171a', cerrado=True, espejo=False)
        pf, nf = ev_frente(signo * 0.545, 0.300)
        rumbo_f = math.atan2(-nf[0], -nf[2]) * 0.45
        centro_f = (pf[0] - nf[0] * 0.030, pf[1] - nf[1] * 0.030, pf[2] - nf[2] * 0.030)
        torno(adorno, [(0.002, 0.0), (0.018, -0.003), (0.032, -0.014), (0.038, -0.024), (0.041, -0.022)],
              centro_f, eje='z', giro=(0.0, rumbo_f, 0.0), lados=20, fin=METAL, color='#e8edf0', tapas=False)
        torno(adorno, [(0.037, -0.023), (0.043, -0.023), (0.043, -0.016), (0.038, -0.016)],
              centro_f, eje='z', giro=(0.0, rumbo_f, 0.0), lados=20, fin=PLASTICO, color='#121316', tapas=False)
        torno(adorno, [(0.001, -0.004), (0.012, -0.007), (0.014, -0.014), (0.008, -0.019), (0.001, -0.020)],
              centro_f, eje='z', giro=(0.0, rumbo_f, 0.0), lados=14, fin=FAROLA, color='#ffefd0', tapas=False)
        torno(vidrio, [(0.001, -0.026), (0.022, -0.025), (0.038, -0.022)],
              centro_f, eje='z', giro=(0.0, rumbo_f, 0.0), lados=18, fin=LENTE, color='#e8eff2', tapas=False)

    # Boceles protectores negros en esquinas del bómper delantero (terminan antes del arco)
    for signo in (1.0, -1.0):
        s_fin = s_arco_delantero(0.495) - 0.05
        pts_b = [ev_frente(signo * mezcla(0.41, s_fin, i / 14), mezcla(0.486, 0.495, i / 14)) for i in range(15)]
        cordon(opaca, [p for p, _ in pts_b], [n for _, n in pts_b],
               perfil_cinta(0.042, 0.009, 0.004), PLASTICO, '#191a1d', cerrado=False, espejo=False, tapas=True)

    # Labio inferior negro solo en el frente central (libre de las llantas incluso a timón completo!)
    pts_chin = [ev_frente(mezcla(-0.62, 0.62, i / 18), 0.206) for i in range(19)]
    cordon(opaca, [tuple(p[k] - n[k] * 0.016 for k in range(3)) for p, n in pts_chin], [n for _, n in pts_chin],
           perfil_cinta(0.018, 0.002, 0.014), PLASTICO, '#141518', cerrado=False, espejo=False, tapas=True)

    # ------------------------------------------------------------------
    # C. FAROLAS DELANTERAS 3D MULTIRREFLECTOR + ESQUINA DEL GUARDABARROS SIN COSTURA FANTASMA
    # ------------------------------------------------------------------
    contorno_farola = contorno_2d([
        (0.320, 0.594, 0.024), (0.585, 0.584, 0.040), (0.775, 0.606, 0.042),
        (0.822, 0.665, 0.046), (0.758, 0.740, 0.046), (0.558, 0.748, 0.058),
        (0.352, 0.714, 0.024),
    ], segs_esq=5)

    # Envolvente pintado alrededor de la farola (cierra limpio hasta el guardabarros sin cruzar el arco!)
    s_ar_f56 = s_arco_delantero(0.562)
    marco_esquina_del = [
        (0.312, 0.578), (s_ar_f56 + 0.01, 0.562),
        (0.905, 0.765), (0.580, 0.785), (0.342, 0.732),
    ]
    panel_2d_sobre_guia(
        opaca, ev_frente, marco_esquina_del, huecos=[contorno_farola],
        paso_uv=0.036 if BORRADOR else 0.025, fin=PROPIA, color=color_lata_taxi,
        espejo=True, hem_inset=0.0, hem_rad=0.0, flange_hondo=0.0, volver_borde=False,
    )

    panel_2d_sobre_guia(
        opaca, ev_frente, contorno_farola, paso_uv=0.032, fin=PLASTICO, color='#121418',
        espejo=True, hem_inset=0.004, hem_rad=0.0, flange_hondo=0.0, offset_n=-0.068, volver_borde=False,
    )
    pts_far, nors_far = zip(*(ev_frente(u, v) for u, v in contorno_farola))
    cordon(opaca, pts_far, nors_far, perfil_cinta(0.010, 0.003, 0.068), CAUCHO, '#111215', cerrado=True, espejo=True)
    far_in = offset_poligono(contorno_farola, 0.012)
    pts_fi, nors_fi = zip(*(ev_frente(u, v) for u, v in far_in))
    cordon(opaca, [tuple(p[k] - n[k] * 0.014 for k in range(3)) for p, n in zip(pts_fi, nors_fi)], nors_fi,
           perfil_cinta(0.014, 0.006, 0.030), METAL, '#dfe5ea', cerrado=True, espejo=True)

    p_h4, n_h4 = ev_frente(0.515, 0.664)
    rumbo_h4 = -0.18
    c_h4 = (p_h4[0] - n_h4[0] * 0.060, p_h4[1] - n_h4[1] * 0.060, p_h4[2] - n_h4[2] * 0.060)
    torno(adorno, [
        (0.002, 0.0), (0.022, -0.003), (0.042, -0.013), (0.056, -0.028),
        (0.064, -0.043), (0.067, -0.046), (0.070, -0.042),
    ], c_h4, eje='z', giro=(0.0, rumbo_h4, 0.0), lados=24, fin=METAL, color='#f0f5f8', espejo=True, tapas=False)
    torno(adorno, [(0.062, -0.045), (0.070, -0.045), (0.070, -0.036), (0.063, -0.036)],
          c_h4, eje='z', giro=(0.0, rumbo_h4, 0.0), lados=24, fin=METAL, color='#cfd6dc', espejo=True, tapas=False)
    torno(adorno, [
        (0.001, -0.006), (0.030, -0.010), (0.036, -0.018), (0.022, -0.026),
        (0.015, -0.033), (0.001, -0.036),
    ], c_h4, eje='z', giro=(0.0, rumbo_h4, 0.0), lados=18, fin=FAROLA, color='#fff5d6', espejo=True, tapas=False)
    torno(adorno, [(0.001, -0.040), (0.009, -0.039), (0.011, -0.035), (0.008, -0.033)],
          c_h4, eje='z', giro=(0.0, rumbo_h4, 0.0), lados=12, fin=METAL, color='#b8bfc5', espejo=True, tapas=False)

    p_pos, n_pos = ev_frente(0.382, 0.654)
    c_pos = (p_pos[0] - n_pos[0] * 0.048, p_pos[1] - n_pos[1] * 0.048, p_pos[2] - n_pos[2] * 0.048)
    torno(adorno, [(0.002, 0.0), (0.014, -0.005), (0.024, -0.018), (0.027, -0.026)],
          c_pos, eje='z', giro=(0.0, -0.08, 0.0), lados=16, fin=METAL, color='#eaeff3', espejo=True, tapas=False)
    torno(adorno, [(0.001, -0.005), (0.013, -0.010), (0.011, -0.020), (0.001, -0.022)],
          c_pos, eje='z', giro=(0.0, -0.08, 0.0), lados=12, fin=FAROLA, color='#ffe8b8', espejo=True, tapas=False)

    p_dir, n_dir = ev_frente(0.700, 0.664)
    rumbo_dir = -0.58
    c_dir = (p_dir[0] - n_dir[0] * 0.048, p_dir[1] - n_dir[1] * 0.048, p_dir[2] - n_dir[2] * 0.048)
    torno(adorno, [(0.002, 0.0), (0.018, -0.005), (0.032, -0.018), (0.040, -0.030)],
          c_dir, eje='z', giro=(0.0, rumbo_dir, 0.0), lados=18, fin=METAL, color='#e4c890', espejo=True, tapas=False)
    torno(adorno, [(0.001, -0.006), (0.015, -0.010), (0.018, -0.020), (0.012, -0.027), (0.001, -0.029)],
          c_dir, eje='z', giro=(0.0, rumbo_dir, 0.0), lados=14, fin=DIRECCIONAL, color='#f29218', espejo=True, tapas=False)

    div_far = [ev_frente(0.612, mezcla(0.600, 0.735, i / 8)) for i in range(9)]
    cordon(adorno, [tuple(p[k] - n[k] * 0.018 for k in range(3)) for p, n in div_far], [n for _, n in div_far],
           perfil_cinta(0.006, 0.004, 0.038), METAL, '#d4dbe0', cerrado=False, espejo=True)

    panel_2d_sobre_guia(
        vidrio, ev_frente, contorno_farola, paso_uv=0.028, fin=LENTE, color='#edf4f7',
        espejo=True, hem_inset=0.002, hem_rad=0.0, flange_hondo=0.0, offset_n=0.001, volver_borde=False,
    )

    # ------------------------------------------------------------------
    # D. GUARDABARROS DELANTERO + HOMBRO SUPERIOR HASTA LA JUNTA DEL CAPÓ
    # ------------------------------------------------------------------
    arco_del = [
        (EJE_DEL + math.cos(a) * R_ARCO, R_LLANTA + math.sin(a) * R_ARCO)
        for a in [mezcla(math.pi - 0.06, 0.14, i / 30) for i in range(31)]
    ]
    z_f56 = EJE_DEL - math.sqrt(max(0.0, R_ARCO * R_ARCO - (0.562 - R_LLANTA) ** 2))
    # Sube limpiamente desde el frente del arco hacia la costura horizontal del bómper (sin diagonales sueltas!)
    borde_guarda_del = (
        [(0.365, 0.562), (0.365, 0.742), (0.48, 0.785), (0.70, 0.858), (0.955, 0.940)]
        + [(0.968, 0.82), (0.980, 0.60), (0.992, 0.34), (0.995, 0.285)]
        + list(reversed(arco_del))
    )
    panel_2d_sobre_guia(
        opaca, ev_cuerpo_lado, borde_guarda_del, paso_uv=paso_p, fin=PROPIA, color=color_lata_taxi,
        espejo=True, hem_inset=0.0015, hem_rad=0.0018, flange_hondo=0.010,
    )
    curva_capo_der = []
    curva_guarda_sup = []
    for i in range(20):
        t = i / 19.0
        z_c = mezcla(0.175, 0.94, t)
        x_c = mezcla(0.555, 0.650, paso(0.175, 0.42, z_c))
        p_in, _ = gc.arriba(x_c + 0.004, z_c)
        p_out, _ = gc.lado(mezcla(0.320, 0.955, t), mezcla(0.735, 0.940, t), 1.0)
        curva_capo_der.append(p_in)
        curva_guarda_sup.append(p_out)
    puente_superficie(opaca, gc, curva_capo_der, curva_guarda_sup, PROPIA, color_lata_taxi, espejo=True, n_filas=6)

    pts_ad, nors_ad = zip(*(gc.lado(z, y, 1.0) for z, y in arco_del))
    cordon(opaca, pts_ad, nors_ad, perfil_cinta(0.010, 0.001, 0.022), PLASTICO, '#151618', cerrado=False, espejo=True)

    p_rep, _ = gc.lado(0.875, 0.675, 1.0)
    caja_bisel(adorno, (p_rep[0] + 0.003, p_rep[1], p_rep[2]), (0.010, 0.020, 0.052), (0, 0, 0), 0.004, 2, PLASTICO, '#141517', espejo=True)
    caja_bisel(adorno, (p_rep[0] + 0.006, p_rep[1], p_rep[2]), (0.008, 0.015, 0.044), (0, 0, 0), 0.004, 2, DIRECCIONAL, '#eb9220', espejo=True)

    # ------------------------------------------------------------------
    # E. PUERTA DELANTERA
    # ------------------------------------------------------------------
    borde_puerta_del = [
        (0.995, 0.285), (2.015, 0.285), (2.015, 1.505),
        (1.78, 1.502), (1.585, 1.482),
        (1.38, 1.335), (1.18, 1.155), (0.988, 0.968),
        (0.968, 0.82), (0.980, 0.60),
    ]
    ventana_del = contorno_2d([
        (1.045, 0.972, 0.018), (1.958, 0.994, 0.020),
        (1.958, 1.452, 0.024), (1.605, 1.442, 0.055),
        (1.22, 1.140, 0.04),
    ], segs_esq=5)

    panel_2d_sobre_guia(
        opaca, ev_lado, borde_puerta_del, huecos=[ventana_del], paso_uv=paso_p,
        fin=PROPIA, color=color_lata_taxi, espejo=True, hem_inset=0.0022, hem_rad=0.0020, flange_hondo=0.010,
    )
    tira_respaldo(ev_lado, [(0.992, 0.28), (0.980, 0.60), (0.968, 0.82), (0.988, 0.968), (1.28, 1.24), (1.585, 1.482)], ancho=0.028, hondo=-0.011)
    tira_respaldo(ev_lado, [(2.015, mezcla(0.28, 1.505, i / 12)) for i in range(13)], ancho=0.028, hondo=-0.011)

    tri_espejo = contorno_2d([(1.045, 0.972, 0.010), (1.185, 0.976, 0.010), (1.185, 1.105, 0.012)], segs_esq=3)
    panel_2d_sobre_guia(
        opaca, ev_cab_lado, tri_espejo, paso_uv=0.03, fin=PLASTICO, color='#17181b',
        espejo=True, hem_inset=0.0, hem_rad=0.002, flange_hondo=0.006, offset_n=-0.002,
    )
    vidrio_del = contorno_2d([
        (1.185, 0.976, 0.010), (1.958, 0.994, 0.016),
        (1.958, 1.452, 0.022), (1.605, 1.442, 0.052),
        (1.185, 1.105, 0.015),
    ], segs_esq=5)
    panel_2d_sobre_guia(
        vidrio, ev_cab_lado, vidrio_del, paso_uv=0.055, fin=VIDRIO, color='#12191c',
        espejo=True, hem_inset=0.0, hem_rad=0.0, flange_hondo=0.0, offset_n=-0.007, volver_borde=False,
    )
    pts_vd, nors_vd = zip(*(ev_cab_lado(z, y) for z, y in ventana_del))
    cordon(opaca, pts_vd, nors_vd, perfil_cinta(0.014, 0.003, 0.012), CAUCHO, '#131417', cerrado=True, espejo=True)
    pts_lame_d = [ev_cab_lado(mezcla(1.045, 1.965, i / 16), mezcla(0.968, 0.990, i / 16)) for i in range(17)]
    cordon(opaca, [p for p, _ in pts_lame_d], [n for _, n in pts_lame_d],
           perfil_cinta(0.018, 0.005, 0.008), CAUCHO, '#121316', cerrado=False, espejo=True)

    # ------------------------------------------------------------------
    # F. PUERTA TRASERA (esquina C-pilar suave, sin oreja negra!)
    # ------------------------------------------------------------------
    arco_puerta_tras = [
        (EJE_TRAS + math.cos(a) * (R_ARCO + 0.032), R_LLANTA + math.sin(a) * (R_ARCO + 0.032))
        for a in [mezcla(math.pi - 0.08, math.pi * 0.64, i / 10) for i in range(11)]
    ]
    borde_puerta_tras = (
        [(2.015, 0.285)]
        + arco_puerta_tras
        + [(2.915, 0.84), (2.925, 1.030), (2.78, 1.380), (2.63, 1.482), (2.34, 1.505), (2.015, 1.505)]
    )
    ventana_tras = contorno_2d([
        (2.072, 0.996, 0.020), (2.835, 1.028, 0.032),
        (2.855, 1.100, 0.035), (2.720, 1.362, 0.055),
        (2.58, 1.445, 0.055), (2.072, 1.452, 0.024),
    ], segs_esq=5)

    panel_2d_sobre_guia(
        opaca, ev_lado, borde_puerta_tras, huecos=[ventana_tras], paso_uv=paso_p,
        fin=PROPIA, color=color_lata_taxi, espejo=True, hem_inset=0.0022, hem_rad=0.0020, flange_hondo=0.010,
    )
    tira_respaldo(ev_lado, [(2.71, 0.285)] + arco_puerta_tras + [(2.915, 0.84), (2.925, 1.030), (2.78, 1.380), (2.63, 1.482)], ancho=0.026, hondo=-0.011)

    panel_2d_sobre_guia(
        vidrio, ev_cab_lado, ventana_tras, paso_uv=0.055, fin=VIDRIO, color='#12191c',
        espejo=True, hem_inset=0.0, hem_rad=0.0, flange_hondo=0.0, offset_n=-0.007, volver_borde=False,
    )
    pts_vt, nors_vt = zip(*(ev_cab_lado(z, y) for z, y in ventana_tras))
    cordon(opaca, pts_vt, nors_vt, perfil_cinta(0.014, 0.003, 0.012), CAUCHO, '#131417', cerrado=True, espejo=True)
    pts_lame_t = [ev_cab_lado(mezcla(2.065, 2.845, i / 16), mezcla(0.992, 1.024, i / 16)) for i in range(17)]
    cordon(opaca, [p for p, _ in pts_lame_t], [n for _, n in pts_lame_t],
           perfil_cinta(0.018, 0.005, 0.008), CAUCHO, '#121316', cerrado=False, espejo=True)
    pts_div = [ev_cab_lado(2.650, mezcla(1.018, 1.412, i / 10)) for i in range(11)]
    cordon(opaca, [tuple(p[k] - n[k] * 0.003 for k in range(3)) for p, n in pts_div], [n for _, n in pts_div],
           perfil_cinta(0.016, 0.004, 0.012), PLASTICO, '#141518', cerrado=False, espejo=True)

    # ------------------------------------------------------------------
    # G. ESTRIBO CONTINUO BAJO LAS PUERTAS
    # ------------------------------------------------------------------
    borde_estribo = [(0.990, 0.200), (2.748, 0.208), (2.725, 0.285), (0.995, 0.285)]
    panel_2d_sobre_guia(
        opaca, ev_cuerpo_lado, borde_estribo, paso_uv=0.048, fin=PROPIA, color=color_lata_taxi,
        espejo=True, hem_inset=0.0020, hem_rad=0.0020, flange_hondo=0.008,
    )
    tira_respaldo(ev_cuerpo_lado, [(mezcla(0.99, 2.74, i / 14), 0.285) for i in range(15)], ancho=0.024, hondo=-0.011)
    pts_est = [gc.lado(mezcla(0.995, 2.745, i / 20), 0.215, 1.0) for i in range(21)]
    cordon(opaca, [p for p, _ in pts_est], [n for _, n in pts_est],
           perfil_cinta(0.036, 0.003, 0.016), PLASTICO, '#151618', cerrado=False, espejo=True)

    # ------------------------------------------------------------------
    # H. MONOCASCO LATERAL: PARAL A + LARGUERO + PARAL C/D + GUARDABARROS TRASERO
    # (Se mantiene estrictamente detrás del filo delantero del paral A para no tocar jamás el parabrisas!)
    # ------------------------------------------------------------------
    borde_paral_a = [
        (0.992, 0.968), (1.185, 1.155), (1.385, 1.335), (1.588, 1.482),
        (1.78, 1.502), (2.015, 1.505), (2.34, 1.505), (2.63, 1.482),
        (2.65, 1.526), (2.34, 1.540), (2.015, 1.542), (1.76, 1.535),
        (1.605, 1.515), (1.415, 1.360), (1.210, 1.175), (1.005, 0.982),
    ]
    panel_2d_sobre_guia(
        opaca, ev_cab_lado, borde_paral_a, paso_uv=0.040, fin=PROPIA, color=color_lata_taxi,
        espejo=True, hem_inset=0.0012, hem_rad=0.0016, flange_hondo=0.006,
    )

    arco_tras = [
        (EJE_TRAS + math.cos(a) * R_ARCO, R_LLANTA + math.sin(a) * R_ARCO)
        for a in [mezcla(math.pi - 0.14, 0.14, i / 28) for i in range(29)]
    ]
    z_r58 = EJE_TRAS + math.sqrt(max(0.0, R_ARCO * R_ARCO - (0.580 - R_LLANTA) ** 2))
    borde_tras_lado = (
        [(2.725, 0.285)]
        + arco_puerta_tras
        + [(2.915, 0.84), (2.925, 1.030), (2.78, 1.380), (2.63, 1.482), (2.65, 1.526)]
        + [(2.92, 1.515), (3.08, 1.472), (3.19, 1.29), (3.27, 1.01), (3.26, 0.580), (z_r58, 0.580)]
        + list(reversed(arco_tras))
    )
    panel_2d_sobre_guia(
        opaca, ev_lado, borde_tras_lado, paso_uv=paso_p, fin=PROPIA, color=color_lata_taxi,
        espejo=True, hem_inset=0.0015, hem_rad=0.0018, flange_hondo=0.009,
    )
    pts_at, nors_at = zip(*(gc.lado(z, y, 1.0) for z, y in arco_tras))
    cordon(opaca, pts_at, nors_at, perfil_cinta(0.010, 0.001, 0.022), PLASTICO, '#151618', cerrado=False, espejo=True)

    # Tapa de gasolina solo en el costado derecho (+X)
    tapa_gas = contorno_2d([
        (2.96, 0.725, 0.018), (3.115, 0.725, 0.018),
        (3.115, 0.860, 0.018), (2.96, 0.860, 0.018),
    ], segs_esq=4)
    pts_tg, nors_tg = zip(*(gc.lado(z, y, 1.0) for z, y in tapa_gas))
    cordon(opaca, pts_tg, nors_tg, perfil_cinta(0.0038, 0.0012, 0.005), MATE, '#09090b', cerrado=True, espejo=False)

    # ------------------------------------------------------------------
    # I. TECHO + PUENTES DE LARGUERO, PARAL A Y PARAL D + GOTEROS + ANTENA
    # ------------------------------------------------------------------
    borde_techo = contorno_2d([
        (-0.515, 1.530, 0.04), (0.515, 1.530, 0.04),
        (0.552, 1.95, 0.05), (0.548, 2.65, 0.05),
        (0.512, 3.095, 0.04), (-0.512, 3.095, 0.04),
        (-0.548, 2.65, 0.05), (-0.552, 1.95, 0.05),
    ], segs_esq=4)
    panel_2d_sobre_guia(
        opaca, lambda x, z: gcab.arriba(x, z), borde_techo, paso_uv=0.050, fin=PROPIA, color=color_lata_taxi,
        espejo=False, hem_inset=0.0020, hem_rad=0.0020, flange_hondo=0.008,
    )
    # Puente techo -> larguero sobre puertas
    curva_gotero = [gcab.arriba(mezcla(0.512, 0.550, math.sin(i / 20 * math.pi) ** 0.5), mezcla(1.535, 3.090, i / 20))[0] for i in range(21)]
    curva_cant = [gcab.lado(mezcla(1.56, 3.08, i / 20), mezcla(1.505, 1.482, (i / 20) ** 1.6) + 0.028 * math.sin(i / 20 * math.pi), 1.0)[0] for i in range(21)]
    puente_superficie(opaca, gcab, curva_gotero, curva_cant, PROPIA, color_lata_taxi, espejo=True, n_filas=4)

    pts_got = [gcab.arriba(mezcla(0.512, 0.550, math.sin(i / 20 * math.pi) ** 0.5), mezcla(1.535, 3.090, i / 20)) for i in range(21)]
    cordon(opaca, [p for p, _ in pts_got], [n for _, n in pts_got],
           perfil_cinta(0.015, 0.003, 0.007), CAUCHO, '#141518', cerrado=False, espejo=True)

    pa_ant, _ = gcab.arriba(-0.46, 1.59)
    caja_bisel(adorno, (pa_ant[0], pa_ant[1] + 0.006, pa_ant[2]), (0.018, 0.016, 0.036), (0.25, 0, 0), 0.003, 1, PLASTICO, '#151618')
    tubo(adorno, [
        (pa_ant[0], pa_ant[1] + 0.012, pa_ant[2] + 0.005),
        (pa_ant[0] - 0.012, pa_ant[1] + 0.21, pa_ant[2] + 0.22),
        (pa_ant[0] - 0.022, pa_ant[1] + 0.37, pa_ant[2] + 0.42),
    ], [0.0038, 0.0024, 0.0018], lados=6, fin=PLASTICO, color='#151618')

    # ------------------------------------------------------------------
    # J. PARABRISAS DELANTERO + MARCO PINTADO HERMÉTICO (¡CERO triángulos en las esquinas!)
    # ------------------------------------------------------------------
    def ev_panoramico(x, y):
        # Con la falda hasta y=0.82 y alcance limitado a z<=1.75, el rayo SIEMPRE pega en el frente real de gcab!
        r = gcab.rayo((x, y, -0.4), (0.0, 0.0, 1.0), 2.15)
        if r is not None and r[0][2] < 1.72:
            return r
        z_est = mezcla(0.92, 1.56, clamp((y - 0.94) / 0.58))
        return gcab.cerca((x, y, z_est))

    # Contorno del marco ajustado exactamente a la altura real del arco del parabrisas en cada x
    marco_parab_ext = contorno_2d([
        (-0.595, 0.948, 0.020), (0.595, 0.948, 0.020),
        (0.478, 1.488, 0.028), (0.0, 1.512, 0.0), (-0.478, 1.488, 0.028),
    ], segs_esq=5)
    contorno_parab = contorno_2d([
        (-0.558, 0.966, 0.034), (0.558, 0.966, 0.034),
        (0.448, 1.464, 0.040), (-0.448, 1.464, 0.040),
    ], segs_esq=6)

    # Comprueba que ningún punto del marco o del parabrisas salte hacia atrás
    for x, y in marco_parab_ext + contorno_parab:
        p_chk, _ = ev_panoramico(x, y)
        assert p_chk[2] < 1.66, f'Punto de parabrisas desviado: ({x:.3f},{y:.3f}) -> {p_chk}'

    panel_2d_sobre_guia(
        opaca, ev_panoramico, marco_parab_ext, huecos=[contorno_parab], paso_uv=0.038,
        fin=PROPIA, color=color_lata_taxi, espejo=False, hem_inset=0.0, hem_rad=0.0018, flange_hondo=0.008,
    )
    # Puente curvo hermético del paral A entre marco_parab_ext (frente) y borde_paral_a (costado)!
    curva_pa_frente = [ev_panoramico(mezcla(0.590, 0.475, i / 14), mezcla(0.955, 1.485, i / 14))[0] for i in range(15)]
    curva_pa_lado = [gcab.lado(mezcla(1.005, 1.605, i / 14), mezcla(0.982, 1.515, i / 14), 1.0)[0] for i in range(15)]
    puente_superficie(opaca, gcab, curva_pa_frente, curva_pa_lado, PROPIA, color_lata_taxi, espejo=True, n_filas=4)

    # Puente curvo superior entre el borde superior del marco del parabrisas y el borde delantero del techo!
    curva_cab_frente = [ev_panoramico(mezcla(-0.475, 0.475, i / 16), 1.486 + 0.022 * (1.0 - (mezcla(-1, 1, i / 16) ** 2)))[0] for i in range(17)]
    curva_cab_techo = [gcab.arriba(mezcla(-0.475, 0.475, i / 16), 1.535)[0] for i in range(17)]
    puente_superficie(opaca, gcab, curva_cab_frente, curva_cab_techo, PROPIA, color_lata_taxi, espejo=False, n_filas=4)

    def color_parab(x, y, z, nx, ny, nz):
        banda = paso(1.365, 1.448, y)
        return (mezcla(0.07, 0.04, banda), mezcla(0.10, 0.28, banda), mezcla(0.11, 0.14, banda))

    panel_2d_sobre_guia(
        vidrio, ev_panoramico, contorno_parab, paso_uv=0.050, fin=VIDRIO, color=color_parab,
        espejo=False, hem_inset=0.0, hem_rad=0.0, flange_hondo=0.0, offset_n=-0.006, volver_borde=False,
    )
    pts_pb, nors_pb = zip(*(ev_panoramico(x, y) for x, y in contorno_parab))
    cordon(opaca, [tuple(p[k] - n[k] * 0.009 for k in range(3)) for p, n in zip(pts_pb, nors_pb)], nors_pb,
           perfil_cinta(0.036, 0.001, 0.004), PINTURA, '#0a0b0d', cerrado=True, espejo=False)
    cordon(opaca, pts_pb, nors_pb, perfil_cinta(0.020, 0.0045, 0.012), CAUCHO, '#111215', cerrado=True, espejo=False)

    # Plumillas limpiabrisas delanteras apoyadas limpiamente sobre el cristal
    def plumilla_del(x_piv, x_punta, y_base, y_punta):
        p0, _ = ev_panoramico(x_piv, y_base)
        caja_bisel(adorno, (p0[0], p0[1] - 0.005, p0[2] - 0.012), (0.024, 0.018, 0.026), (0.4, 0, 0), 0.004, 1, PLASTICO, '#121316')
        pts_brazo = []
        for i in range(7):
            t = i / 6.0
            p, n = ev_panoramico(mezcla(x_piv, x_punta, t), mezcla(y_base, y_punta, t))
            pts_brazo.append(tuple(p[k] + n[k] * (0.009 if i < 5 else 0.003) for k in range(3)))
        tubo(adorno, pts_brazo, [0.005, 0.0042, 0.0038, 0.0035, 0.0032, 0.0028, 0.0025], lados=6, fin=PLASTICO, color='#111215')
        pts_goma = []
        for i in range(7):
            t = 0.22 + 0.78 * (i / 6.0)
            p, n = ev_panoramico(mezcla(x_piv, x_punta, t), mezcla(y_base + 0.015, y_punta + 0.011, t))
            pts_goma.append(tuple(p[k] - n[k] * 0.002 for k in range(3)))
        tubo(adorno, pts_goma, 0.0036, lados=5, fin=CAUCHO, color='#141518')

    plumilla_del(-0.44, 0.02, 0.974, 1.032)
    plumilla_del(0.03, 0.47, 0.974, 1.022)

    # ------------------------------------------------------------------
    # K. BÓMPER TRASERO (recortado EXACTAMENTE contra el arco trasero -> ¡CERO solape sobre la llanta!)
    # ------------------------------------------------------------------
    ys_bt = [0.255, 0.310, 0.380, 0.455, 0.520, 0.580]
    der_arco_r = [(s_arco_trasero(y) - 0.008, y) for y in ys_bt]
    izq_arco_r = [(-s, y) for s, y in reversed(der_arco_r)]
    borde_bomper_tras = (
        [(-0.55, 0.240), (0.0, 0.236), (0.55, 0.240)]
        + der_arco_r
        + [(0.56, 0.592), (0.0, 0.594), (-0.56, 0.592)]
        + izq_arco_r
    )
    panel_2d_sobre_guia(
        opaca, ev_atras, borde_bomper_tras, paso_uv=0.044 if BORRADOR else 0.030,
        fin=PROPIA, color=color_lata_taxi, espejo=False, hem_inset=0.0020, hem_rad=0.0020, flange_hondo=0.012,
    )
    grid_esc_p, grid_esc_n = [], []
    for iu in range(15):
        u = mezcla(-0.58, 0.58, iu / 14)
        p_out, _ = ev_atras(u, 0.588)
        row_p, row_n = [], []
        for iv in range(3):
            t = iv / 2.0
            row_p.append((p_out[0], p_out[1] + 0.004 * (1.0 - t), p_out[2] - 0.068 * (1.0 - t)))
            row_n.append((0.0, 0.99, 0.14))
        grid_esc_p.append(row_p)
        grid_esc_n.append(row_n)
    malla_cuadricula(opaca, grid_esc_p, grid_esc_n, PROPIA, color_lata_taxi, espejo=False)

    # Bocel negro del bómper trasero (termina limpiamente antes del arco trasero!)
    s_bt_max = s_arco_trasero(0.515) - 0.035
    pts_bt = [ev_atras(mezcla(-s_bt_max, s_bt_max, i / 28), 0.515) for i in range(29)]
    cordon(opaca, [p for p, _ in pts_bt], [n for _, n in pts_bt],
           perfil_cinta(0.044, 0.009, 0.004), PLASTICO, '#191a1d', cerrado=False, espejo=False, tapas=True)

    # Faldón inferior negro metido bajo el bómper trasero (en caja limpia bajo la carrocería, sin sobresalir atrás)
    caja_bisel(opaca, (0.0, 0.240, 3.410), (1.16, 0.024, 0.075), (0, 0, 0), 0.005, 1, PLASTICO, '#141518')

    torno(opaca, [(0.001, 0.0), (0.062, 0.01), (0.062, 0.26), (0.001, 0.27)],
          (0.41, 0.220, 3.08), eje='z', lados=14, fin=METAL, color='#4e4d4b', tapas=False)
    torno(opaca, [(0.021, 0.0), (0.021, 0.16), (0.018, 0.162), (0.018, 0.11)],
          (0.42, 0.222, 3.34), eje='z', giro=(-0.05, 0.0, 0.0), lados=16, fin=METAL, color='#8f9296', tapas=False)

    # ------------------------------------------------------------------
    # L. STOPS TRASEROS VERTICALES DE 4 CÁMARAS + ESQUINA TRASERA + PUENTE PARAL D
    # ------------------------------------------------------------------
    contorno_stop = contorno_2d([
        (0.515, 0.628, 0.026), (0.750, 0.622, 0.036),
        (0.818, 0.682, 0.040), (0.768, 0.892, 0.046),
        (0.665, 0.968, 0.044), (0.540, 0.936, 0.030),
    ], segs_esq=5)

    # Esquina trasera del guardabarros alrededor del stop (sin costura fantasma lateral!)
    borde_esquina_tras = [
        (0.505, 0.594), (s_arco_trasero(0.580) + 0.02, 0.580),
        (0.915, 0.992), (0.610, 1.005), (0.535, 0.955),
    ]
    panel_2d_sobre_guia(
        opaca, ev_atras, borde_esquina_tras, huecos=[contorno_stop], paso_uv=0.036 if BORRADOR else 0.026,
        fin=PROPIA, color=color_lata_taxi, espejo=True, hem_inset=0.0, hem_rad=0.0, flange_hondo=0.0, volver_borde=False,
    )

    # Puente hermético del PARAL D entre la parte trasera del costado y el borde del portón!
    curva_dp_lado = [gcab.lado(mezcla(3.26, 3.08, i / 12), mezcla(1.01, 1.472, i / 12), 1.0)[0] for i in range(13)]
    curva_dp_atras = [gcab.atras(mezcla(0.618, 0.518, i / 12), mezcla(1.005, 1.468, i / 12))[0] for i in range(13)]
    puente_superficie(opaca, gcab, curva_dp_lado, curva_dp_atras, PROPIA, color_lata_taxi, espejo=True, n_filas=4)

    panel_2d_sobre_guia(
        opaca, ev_atras, contorno_stop, paso_uv=0.030, fin=PLASTICO, color='#141518',
        espejo=True, hem_inset=0.003, hem_rad=0.0, flange_hondo=0.0, offset_n=-0.044, volver_borde=False,
    )
    pts_st, nors_st = zip(*(ev_atras(u, v) for u, v in contorno_stop))
    cordon(opaca, pts_st, nors_st, perfil_cinta(0.010, 0.003, 0.044), CAUCHO, '#111214', cerrado=True, espejo=True)

    stop_in = offset_poligono(contorno_stop, 0.007)
    camaras_stop = [
        (0.858, 0.975, STOP,        '#d41e16', '#bf1812', -0.018),
        (0.782, 0.852, DIRECCIONAL, '#ee921a', '#e28216', -0.020),
        (0.708, 0.776, METAL,       '#eaf0f3', '#eef4f6', -0.022),
        (0.618, 0.702, STOP,        '#a61510', '#9f130e', -0.018),
    ]
    for y0, y1, fin_c, col_c, col_l, hondo_c in camaras_stop:
        banda = recortar_poligono_y(stop_in, y0, y1)
        if len(banda) < 3:
            continue
        panel_2d_sobre_guia(
            opaca, ev_atras, banda, paso_uv=0.025, fin=fin_c, color=col_c,
            espejo=True, hem_inset=0.0, hem_rad=0.0, flange_hondo=0.0, offset_n=hondo_c, volver_borde=False,
        )
        cs = sum(p[0] for p in banda) / len(banda)
        cy = sum(p[1] for p in banda) / len(banda)
        pm, nm = ev_atras(cs, cy)
        rumbo_s = math.atan2(nm[0], nm[2]) * 0.45
        cm = (pm[0] - nm[0] * 0.032, pm[1] - nm[1] * 0.032, pm[2] - nm[2] * 0.032)
        torno(adorno, [(0.002, 0.0), (0.016, 0.004), (0.026, 0.014)],
              cm, eje='z', giro=(0.0, rumbo_s, 0.0), lados=14, fin=METAL, color='#e6ecef', espejo=True, tapas=False)
        if fin_c in (STOP, DIRECCIONAL):
            torno(adorno, [(0.001, 0.003), (0.011, 0.008), (0.009, 0.015), (0.001, 0.017)],
                  cm, eje='z', giro=(0.0, rumbo_s, 0.0), lados=10, fin=fin_c, color=col_c, espejo=True, tapas=False)
        else:
            torno(adorno, [(0.001, 0.003), (0.010, 0.007), (0.008, 0.014), (0.001, 0.016)],
                  cm, eje='z', giro=(0.0, rumbo_s, 0.0), lados=10, fin=METAL, color='#f4f7f8', espejo=True, tapas=False)
        panel_2d_sobre_guia(
            vidrio, ev_atras, banda, paso_uv=0.026, fin=LENTE, color=col_l,
            espejo=True, hem_inset=0.0, hem_rad=0.0, flange_hondo=0.0, offset_n=0.001, volver_borde=False,
        )

    for y_div in (0.705, 0.779, 0.855):
        xs_cruce = []
        n_s = len(stop_in)
        for i in range(n_s):
            a, b = stop_in[i], stop_in[(i + 1) % n_s]
            if (a[1] <= y_div <= b[1]) or (b[1] <= y_div <= a[1]):
                if abs(b[1] - a[1]) > 1e-6:
                    t = (y_div - a[1]) / (b[1] - a[1])
                    xs_cruce.append(a[0] + (b[0] - a[0]) * t)
        if len(xs_cruce) >= 2:
            s0, s1 = min(xs_cruce) + 0.002, max(xs_cruce) - 0.002
            pts_d = [ev_atras(mezcla(s0, s1, i / 8), y_div) for i in range(9)]
            cordon(adorno, [tuple(p[k] - n[k] * 0.005 for k in range(3)) for p, n in pts_d], [n for _, n in pts_d],
                   perfil_cinta(0.005, 0.003, 0.020), PLASTICO, '#151619', cerrado=False, espejo=True)

    # ------------------------------------------------------------------
    # M. PORTÓN TRASERO + LUNETA + TERCER STOP + NICHO DE PLACA + MANIJA
    # ------------------------------------------------------------------
    def ev_porton(x, y):
        return gc.atras(x, y) if y < 0.975 else gcab.atras(x, y)

    borde_porton = contorno_2d([
        (-0.502, 0.602, 0.018), (0.502, 0.602, 0.018),
        (0.532, 0.955, 0.022), (0.618, 1.005, 0.022),
        (0.578, 1.320, 0.032), (0.518, 1.468, 0.038),
        (-0.518, 1.468, 0.038), (-0.578, 1.320, 0.032),
        (-0.618, 1.005, 0.022), (-0.532, 0.955, 0.022),
    ], segs_esq=4)
    hueco_luneta = contorno_2d([
        (-0.545, 1.015, 0.038), (0.545, 1.015, 0.038),
        (0.510, 1.300, 0.042), (0.468, 1.412, 0.042),
        (-0.468, 1.412, 0.042), (-0.510, 1.300, 0.042),
    ], segs_esq=5)
    hueco_nicho_placa = contorno_2d([
        (-0.225, 0.685, 0.018), (0.225, 0.685, 0.018),
        (0.255, 0.875, 0.020), (-0.255, 0.875, 0.020),
    ], segs_esq=4)

    panel_2d_sobre_guia(
        opaca, ev_porton, borde_porton, huecos=[hueco_luneta, hueco_nicho_placa],
        paso_uv=0.046 if BORRADOR else 0.030, fin=PROPIA, color=color_lata_taxi,
        espejo=False, hem_inset=0.0023, hem_rad=0.0022, flange_hondo=0.011,
    )
    tira_respaldo(ev_porton, borde_porton + [borde_porton[0]], ancho=0.028, hondo=-0.011, espejo=False)

    panel_2d_sobre_guia(
        opaca, ev_porton, hueco_nicho_placa, paso_uv=0.038, fin=PROPIA, color=color_lata_taxi,
        espejo=False, hem_inset=0.0, hem_rad=0.0, flange_hondo=0.0, offset_n=-0.022, volver_borde=False,
    )
    pts_np, nors_np = zip(*(ev_porton(x, y) for x, y in hueco_nicho_placa))
    cordon(opaca, [tuple(p[k] - n[k] * 0.011 for k in range(3)) for p, n in zip(pts_np, nors_np)], nors_np,
           perfil_cinta(0.008, 0.011, 0.013), PROPIA, color_lata_taxi, cerrado=True, espejo=False)

    p_man_p, _ = ev_porton(0.0, 0.888)
    caja_bisel(opaca, (0.0, 0.888, p_man_p[2] + 0.006), (0.43, 0.036, 0.032), (0.08, 0, 0), 0.006, 2, PLASTICO, '#16171a')
    torno(adorno, [(0.001, 0.0), (0.009, 0.0), (0.009, 0.008), (0.007, 0.009), (0.001, 0.009)],
          (0.145, 0.888, p_man_p[2] + 0.018), eje='z', lados=12, fin=METAL, color='#8f9397')

    panel_2d_sobre_guia(
        vidrio, ev_porton, hueco_luneta, paso_uv=0.050, fin=VIDRIO, color='#12191c',
        espejo=False, hem_inset=0.001, hem_rad=0.0, flange_hondo=0.0, offset_n=-0.006, volver_borde=False,
    )
    pts_ln, nors_ln = zip(*(ev_porton(x, y) for x, y in hueco_luneta))
    cordon(opaca, [tuple(p[k] - n[k] * 0.008 for k in range(3)) for p, n in zip(pts_ln, nors_ln)], nors_ln,
           perfil_cinta(0.032, 0.001, 0.004), PINTURA, '#0a0b0d', cerrado=True, espejo=False)
    cordon(opaca, pts_ln, nors_ln, perfil_cinta(0.018, 0.004, 0.011), CAUCHO, '#111215', cerrado=True, espejo=False)

    p_3s, _ = ev_porton(0.0, 1.438)
    caja_bisel(opaca, (0.0, 1.438, p_3s[2] + 0.004), (0.24, 0.028, 0.022), (-0.22, 0, 0), 0.004, 2, PLASTICO, '#121316')
    caja_bisel(adorno, (0.0, 1.438, p_3s[2] + 0.013), (0.21, 0.017, 0.009), (-0.22, 0, 0), 0.002, 1, STOP, '#c81812')

    p_lt, _ = ev_porton(0.0, 1.005)
    torno(adorno, [(0.001, 0.0), (0.014, 0.0), (0.012, 0.016), (0.001, 0.016)],
          (0.0, 1.005, p_lt[2]), eje='z', lados=12, fin=PLASTICO, color='#141517')
    pts_lt = [tuple(ev_porton(mezcla(0.0, -0.32, i / 6), mezcla(1.005, 1.045, i / 6))[0][k] +
                    ev_porton(mezcla(0.0, -0.32, i / 6), mezcla(1.005, 1.045, i / 6))[1][k] * 0.012 for k in range(3)) for i in range(7)]
    tubo(adorno, pts_lt, [0.005, 0.0042, 0.0038, 0.0035, 0.0032, 0.003, 0.0028], lados=5, fin=PLASTICO, color='#131417')
    tubo(adorno, [tuple(q[k] + (0.0, 0.010, -0.007)[k] for k in range(3)) for q in pts_lt[1:]],
         0.0038, lados=5, fin=CAUCHO, color='#141517')

    # ------------------------------------------------------------------
    # N. BOCELES LATERALES SEGMENTADOS, MANIJAS, ESPEJOS, PASOS DE RUEDA, GUARDAPOLVOS Y PISO
    # ------------------------------------------------------------------
    for z0, z1 in ((0.90, 0.985), (1.015, 1.995), (2.035, 2.755)):
        pts_m = [gc.lado(mezcla(z0, z1, i / 12), mezcla(0.495, 0.515, (mezcla(z0, z1, i / 12) - 0.9) / 2.0), 1.0) for i in range(13)]
        cordon(opaca, [p for p, _ in pts_m], [n for _, n in pts_m],
               perfil_cinta(0.040, 0.009, 0.004), PLASTICO, '#191a1d', cerrado=False, espejo=True, tapas=True)

    for zm, ym in ((1.845, 0.858), (2.715, 0.888)):
        pm, _ = gc.lado(zm, ym, 1.0)
        caja_bisel(opaca, (pm[0] - 0.001, pm[1], pm[2]), (0.012, 0.056, 0.148), (0, 0, 0), 0.005, 2, PLASTICO, '#141518', espejo=True)
        caja_bisel(opaca, (pm[0] + 0.013, pm[1] + 0.006, pm[2]), (0.012, 0.022, 0.118), (0, 0, 0), 0.005, 2, PLASTICO, '#1b1c20', espejo=True)
        if zm < 2.0:
            torno(adorno, [(0.001, 0.0), (0.007, 0.0), (0.007, 0.004), (0.001, 0.004)],
                  (pm[0] + 0.004, pm[1] - 0.014, pm[2] + 0.048), eje='x', lados=10, fin=METAL, color='#969a9f', espejo=True)

    p_es, _ = ev_cab_lado(1.135, 1.020)
    caja_bisel(opaca, (p_es[0] + 0.042, p_es[1] - 0.015, p_es[2] + 0.006), (0.088, 0.032, 0.052), (0, 0.18, -0.15), 0.008, 2, PLASTICO, '#16171a', espejo=True)
    caja_bisel(opaca, (p_es[0] + 0.128, p_es[1] + 0.010, p_es[2] + 0.018), (0.145, 0.106, 0.082), (0, 0.24, 0.04), 0.026, 3, PLASTICO, '#191a1e', espejo=True)
    caja_bisel(opaca, (p_es[0] + 0.130, p_es[1] + 0.010, p_es[2] + 0.055), (0.132, 0.092, 0.012), (0, 0.24, 0.04), 0.010, 2, PLASTICO, '#101113', espejo=True)
    caja_bisel(adorno, (p_es[0] + 0.130, p_es[1] + 0.010, p_es[2] + 0.060), (0.120, 0.080, 0.004), (0, 0.24, 0.04), 0.004, 1, METAL, '#c4d0d8', espejo=True)

    for ze, x_lim, y_gp in ((EJE_DEL, 0.48, 0.215), (EJE_TRAS, 0.49, 0.228)):
        n_arc = 24
        grid_p, grid_n = [], []
        for xv in (x_lim, 0.745):
            rp, rn = [], []
            for ia in range(n_arc + 1):
                ang = mezcla(math.pi + 0.15, -0.15, ia / n_arc)
                rp.append((xv, R_LLANTA + math.sin(ang) * (R_ARCO + 0.008), ze + math.cos(ang) * (R_ARCO + 0.008)))
                rn.append((0.0, -math.sin(ang), -math.cos(ang)))
            grid_p.append(rp)
            grid_n.append(rn)
        malla_cuadricula(opaca, grid_p, grid_n, PLASTICO, '#111214', espejo=True)
        caja_bisel(opaca, (x_lim, R_LLANTA + 0.08, ze), (0.016, R_ARCO * 1.45, R_ARCO * 2.05), (0, 0, 0), 0.004, 1, PLASTICO, '#0e0f11', espejo=True)
        z_gp = ze + R_ARCO + 0.010
        caja_bisel(opaca, (0.648, y_gp, z_gp), (0.165, 0.095, 0.010), (-0.10, 0.0, 0.0), 0.004, 1, CAUCHO, '#151618', espejo=True)

    # Piso bajo dividido en cabina (entre pasos de rueda) y túnel central (siempre dentro de los arcos, sin chocar con llantas giradas!)
    caja_bisel(opaca, (0.0, 0.204, 1.87), (1.30, 0.024, 1.70), (0, 0, 0), 0.006, 1, MATE, '#101113')
    caja_bisel(opaca, (0.0, 0.208, 1.85), (0.86, 0.024, 2.92), (0, 0, 0), 0.006, 1, MATE, '#101113')
    tubo(opaca, [(-0.56, 0.255, EJE_TRAS), (0.56, 0.255, EJE_TRAS)], 0.022, lados=8, fin=METAL, color='#2b2c2f')
    tubo(opaca, [(-0.54, 0.255, EJE_DEL), (0.54, 0.255, EJE_DEL)], 0.020, lados=8, fin=METAL, color='#2b2c2f')

    # ------------------------------------------------------------------
    # O. PLACAS DE SERVICIO PÚBLICO (chapas adelante/atrás + pintadas curvas en puertas y techo)
    # ------------------------------------------------------------------
    pf_pl, _ = ev_frente(0.0, 0.435)
    z_pl_f = pf_pl[2] - 0.008
    caja_bisel(adorno, (0.0, 0.435, z_pl_f), (0.352, 0.176, 0.012), (0, 0, 0), 0.003, 1, PLASTICO, '#151618')
    for sx in (-0.115, 0.115):
        torno(adorno, [(0.001, 0.0), (0.0045, 0.0), (0.0045, -0.003), (0.001, -0.003)],
              (sx, 0.488, z_pl_f - 0.007), eje='z', lados=8, fin=METAL, color='#a8adb2')
    letrero_cuadricula(
        letreros, 'placa',
        [[(0.165, 0.360, z_pl_f - 0.0075), (0.165, 0.510, z_pl_f - 0.0075)],
         [(-0.165, 0.360, z_pl_f - 0.0075), (-0.165, 0.510, z_pl_f - 0.0075)]],
        [[(0.0, 0.0, -1.0)] * 2] * 2,
    )

    pt_pl, _ = ev_porton(0.0, 0.775)
    z_pl_t = pt_pl[2] - 0.016
    caja_bisel(adorno, (0.0, 0.775, z_pl_t), (0.352, 0.176, 0.010), (0, 0, 0), 0.003, 1, PLASTICO, '#151618')
    letrero_cuadricula(
        letreros, 'placa',
        [[(-0.165, 0.700, z_pl_t + 0.0065), (-0.165, 0.850, z_pl_t + 0.0065)],
         [(0.165, 0.700, z_pl_t + 0.0065), (0.165, 0.850, z_pl_t + 0.0065)]],
        [[(0.0, 0.0, 1.0)] * 2] * 2,
    )

    for signo in (-1.0, 1.0):
        gp_b, gn_b, gp_l, gn_l = [], [], [], []
        for iu in range(7):
            t_u = iu / 6.0
            z_b = mezcla(2.65, 2.17, t_u) if signo > 0 else mezcla(2.17, 2.65, t_u)
            z_l = mezcla(2.63, 2.19, t_u) if signo > 0 else mezcla(2.19, 2.63, t_u)
            row_bp, row_bn, row_lp, row_ln = [], [], [], []
            for iv in range(4):
                t_v = iv / 3.0
                pb, nb = gc.lado(z_b, mezcla(0.618, 0.822, t_v), signo)
                pl, nl = gc.lado(z_l, mezcla(0.628, 0.812, t_v), signo)
                row_bp.append(tuple(pb[k] + nb[k] * 0.0022 for k in range(3)))
                row_bn.append(nb)
                row_lp.append(tuple(pl[k] + nl[k] * 0.0038 for k in range(3)))
                row_ln.append(nl)
            gp_b.append(row_bp)
            gn_b.append(row_bn)
            gp_l.append(row_lp)
            gn_l.append(row_ln)
        malla_cuadricula(adorno, gp_b, gn_b, PINTURA, '#eeece4', espejo=False)
        letrero_cuadricula(letreros, 'placa', gp_l, gn_l)

    gp_tb, gn_tb, gp_tl, gn_tl = [], [], [], []
    for iu in range(9):
        t_u = iu / 8.0
        xb, xl = mezcla(-0.34, 0.34, t_u), mezcla(-0.32, 0.32, t_u)
        row_bp, row_bn, row_lp, row_ln = [], [], [], []
        for iv in range(5):
            t_v = iv / 4.0
            pb, nb = gcab.arriba(xb, mezcla(2.42, 2.12, t_v))
            pl, nl = gcab.arriba(xl, mezcla(2.405, 2.135, t_v))
            row_bp.append(tuple(pb[k] + nb[k] * 0.0024 for k in range(3)))
            row_bn.append(nb)
            row_lp.append(tuple(pl[k] + nl[k] * 0.0040 for k in range(3)))
            row_ln.append(nl)
        gp_tb.append(row_bp)
        gn_tb.append(row_bn)
        gp_tl.append(row_lp)
        gn_tl.append(row_ln)
    malla_cuadricula(adorno, gp_tb, gn_tb, PINTURA, '#eeece4', espejo=False)
    letrero_cuadricula(letreros, 'placa', gp_tl, gn_tl)


def construir_interior(salon, adorno, gc, gcab):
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
    tubo(salon, [(0.605, 0.96, 1.00), (0.565, 1.21, 1.24), (0.495, 1.47, 1.54)], 0.026, lados=8, fin=PLASTICO, color='#66635d', espejo=True)
    tubo(salon, [(0.635, 0.45, 2.015), (0.610, 0.98, 2.015), (0.525, 1.48, 2.015)], 0.030, lados=8, fin=PLASTICO, color='#45464a', espejo=True)
    tubo(salon, [(0.595, 0.98, 3.04), (0.505, 1.44, 2.98)], 0.045, lados=8, fin=PLASTICO, color='#66635d', espejo=True)
    caja_bisel(salon, (0.0, 1.505, 2.30), (1.02, 0.024, 1.42), (0, 0, 0), 0.012, 2, MATE, '#8e8b82')
    for xs in (-0.27, 0.27):
        caja_bisel(salon, (xs, 1.462, 1.555), (0.36, 0.016, 0.145), (0.32, 0, 0), 0.006, 2, MATE, '#807d75')
    caja_bisel(salon, (0.0, 1.486, 2.02), (0.11, 0.018, 0.075), (0, 0, 0), 0.005, 1, PLASTICO, '#6e6c66')
    caja_bisel(adorno, (0.0, 1.478, 2.02), (0.075, 0.008, 0.048), (0, 0, 0), 0.002, 1, SALON, '#f4ebd4')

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
    opaca, salon, vidrio, adorno = Malla(), Malla(), Malla(), Malla()
    letreros = []
    gc, gcab = construir_guias()
    construir_carroceria(opaca, vidrio, adorno, letreros, gc, gcab)
    construir_interior(salon, adorno, gc, gcab)
    gc.liberar()
    gcab.liberar()
    rueda = construir_rueda()
    exportar_binario(SALIDA, opaca, salon, vidrio, adorno, rueda, letreros)
    print(
        f'zapatico.py: opaca={len(opaca.idx)//3} salon={len(salon.idx)//3} '
        f'vidrio={len(vidrio.idx)//3} adorno={len(adorno.idx)//3} '
        f'rueda={len(rueda.idx)//3} letreros={len(letreros)}'
    )


if __name__ == '__main__':
    construir()
