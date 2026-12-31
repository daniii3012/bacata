"""Interior de los carros. Los muebles se modelan una vez, en las medidas del zapatico, y se acomodan a cada cabina."""
import math

from taller_blender import (
    CAUCHO, LED, MATE, METAL, PINTURA, PLASTICO, STOP, Malla, caja_bisel, malla_cuadricula, mezcla, torno, tubo,
)


def _tablero_moderno(salon, adorno):
    """Consola, palanca al piso, tablero de bulto y timón de tres radios."""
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


def _tablero_clasico(salon, adorno):
    """Tablero plano de los ochenta: repisa, cuadro rectangular, timón delgado de dos radios y la palanca saliendo del centro."""
    caja_bisel(salon, (0.0, 0.875, 1.10), (1.24, 0.052, 0.31), (0.03, 0, 0), 0.018, 3, PLASTICO, '#1f2023')
    caja_bisel(salon, (0.0, 0.780, 1.215), (1.22, 0.150, 0.036), (-0.10, 0, 0), 0.010, 2, PLASTICO, '#292a2d')
    caja_bisel(salon, (0.0, 0.672, 1.215), (1.20, 0.016, 0.190), (0.05, 0, 0), 0.005, 1, PLASTICO, '#1b1c1f')
    caja_bisel(salon, (0.0, 0.690, 1.312), (1.20, 0.044, 0.014), (0, 0, 0), 0.005, 1, PLASTICO, '#232427')
    caja_bisel(salon, (-0.315, 0.938, 1.165), (0.350, 0.108, 0.200), (0.06, 0, 0), 0.020, 3, PLASTICO, '#1c1d20')
    caja_bisel(salon, (-0.315, 0.932, 1.262), (0.306, 0.074, 0.014), (-0.10, 0, 0), 0.004, 1, MATE, '#0a0b0c')
    for xr, rr in ((-0.385, 0.031), (-0.300, 0.031), (-0.225, 0.019)):
        torno(adorno, [(rr - 0.003, 0.0), (rr, 0.0), (rr, 0.006), (rr - 0.003, 0.006)], (xr, 0.932, 1.269), eje='z', giro=(-0.10, 0, 0), lados=20, fin=METAL, color='#9fa3a6', tapas=False)
        caja_bisel(adorno, (xr + rr * 0.18, 0.937, 1.272), (rr * 0.7, 0.003, 0.002), (0, 0, 0.6), 0.001, 1, PINTURA, '#e8e4d4')
    # Radio de perillas, calefacción y guantera.
    caja_bisel(adorno, (0.0, 0.790, 1.236), (0.182, 0.050, 0.010), (-0.10, 0, 0), 0.003, 1, METAL, '#8b8e90')
    caja_bisel(adorno, (0.0, 0.792, 1.242), (0.094, 0.026, 0.006), (-0.10, 0, 0), 0.002, 1, MATE, '#101113')
    for xk in (-0.070, 0.070):
        torno(adorno, [(0.001, 0.016), (0.011, 0.016), (0.012, 0.0)], (xk, 0.790, 1.240), eje='z', lados=14, fin=PLASTICO, color='#191a1c', tapas=False)
    caja_bisel(salon, (0.380, 0.785, 1.236), (0.380, 0.100, 0.008), (-0.10, 0, 0), 0.004, 1, PLASTICO, '#323337')
    torno(adorno, [(0.001, 0.010), (0.010, 0.010), (0.010, 0.0)], (0.380, 0.820, 1.238), eje='z', lados=12, fin=METAL, color='#b9bdc0', tapas=False)
    # La palanca que sale del tablero.
    torno(salon, [(0.026, 0.0), (0.020, 0.020), (0.013, 0.034)], (0.050, 0.742, 1.226), eje='z', lados=14, fin=CAUCHO, color='#141517', tapas=False)
    tubo(adorno, [(0.050, 0.742, 1.230), (0.048, 0.738, 1.350), (0.034, 0.752, 1.440), (0.024, 0.772, 1.478)], 0.0075, lados=8, fin=METAL, color='#a5a9ac')
    torno(adorno, [(0.001, -0.022), (0.014, -0.017), (0.021, 0.0), (0.014, 0.017), (0.001, 0.022)], (0.021, 0.780, 1.490), eje='z', lados=16, fin=PLASTICO, color='#141517', tapas=False)
    tubo(adorno, [(-0.090, 0.700, 1.300), (-0.090, 0.690, 1.380)], 0.008, lados=8, fin=PLASTICO, color='#1a1b1e')
    # Timón.
    vx, vy, vz, inc = -0.315, 0.880, 1.440, -0.52
    aro = [(vx + math.cos(i / 36 * math.tau) * 0.192, vy + math.sin(i / 36 * math.tau) * 0.192 * math.cos(inc), vz + math.sin(i / 36 * math.tau) * 0.192 * math.sin(inc)) for i in range(36)]
    tubo(salon, aro, 0.0115, lados=10, fin=PLASTICO, color='#17181a', cerrado=True)
    for signo in (-1.0, 1.0):
        x, y = signo * 0.182, -0.050
        tubo(salon, [(vx + signo * 0.020, vy - 0.006 * math.cos(inc), vz - 0.014), (vx + x * 0.6, vy + y * 0.5 * math.cos(inc), vz + y * 0.5 * math.sin(inc) - 0.010), (vx + x, vy + y * math.cos(inc), vz + y * math.sin(inc))],
             [0.016, 0.012, 0.009], lados=8, fin=PLASTICO, color='#1d1e21')
    torno(salon, [(0.001, 0.014), (0.030, 0.010), (0.038, -0.006), (0.030, -0.030)], (vx, vy, vz - 0.010), eje='z', giro=(inc * 0.8, 0, 0), lados=20, fin=PLASTICO, color='#222326', tapas=False)
    tubo(salon, [(vx, vy, vz - 0.02), (vx, vy - 0.105, vz - 0.24)], [0.026, 0.032], lados=12, fin=PLASTICO, color='#18191b')
    for signo in (-1.0, 1.0):
        tubo(adorno, [(vx + signo * 0.026, vy - 0.030, vz - 0.070), (vx + signo * 0.150, vy - 0.004, vz - 0.060)], [0.005, 0.007], lados=6, fin=PLASTICO, color='#151618')


def _tablero_pantalla(salon, adorno):
    """Tablero de eléctrico: una repisa limpia de lado a lado, una pantalla en la mitad y nada de palancas."""
    caja_bisel(salon, (0.0, 0.836, 1.130), (1.24, 0.084, 0.290), (0.04, 0, 0), 0.034, 3, PLASTICO, '#232529')
    caja_bisel(salon, (0.0, 0.796, 1.268), (1.24, 0.062, 0.040), (-0.10, 0, 0), 0.012, 2, MATE, '#b9b4a8')
    caja_bisel(adorno, (0.0, 0.831, 1.280), (1.22, 0.006, 0.006), (0, 0, 0), 0.002, 1, LED, '#c9a878')
    caja_bisel(salon, (0.0, 0.732, 1.230), (1.24, 0.090, 0.090), (0.18, 0, 0), 0.022, 2, PLASTICO, '#2b2d32')
    caja_bisel(salon, (0.360, 0.690, 1.200), (0.50, 0.130, 0.160), (0.16, 0, 0), 0.022, 2, PLASTICO, '#26282c')
    # Pantalla: el mapa a la derecha y el carro a la izquierda.
    caja_bisel(salon, (0.0, 0.872, 1.300), (0.060, 0.080, 0.060), (0, 0, 0), 0.010, 2, PLASTICO, '#17181b')
    caja_bisel(adorno, (0.0, 0.930, 1.342), (0.315, 0.206, 0.012), (-0.14, 0, 0), 0.005, 2, PLASTICO, '#0b0c0e')
    en = lambda x, y: (x, 0.930 + y, 1.3495 + y * 0.14)
    caja_bisel(adorno, en(0.0, 0.0), (0.298, 0.188, 0.0012), (-0.14, 0, 0), 0.0005, 1, LED, '#20282d')
    caja_bisel(adorno, en(0.048, 0.006), (0.190, 0.160, 0.0022), (-0.14, 0, 0), 0.0005, 1, LED, '#3b4d50')
    for x, y, a, h, tono in ((0.020, 0.030, 0.010, 0.106, '#8b938c'), (0.074, -0.010, 0.128, 0.007, '#8b938c'), (0.090, 0.040, 0.090, 0.007, '#76807a'), (0.104, 0.006, 0.007, 0.140, '#76807a'), (0.052, -0.012, 0.070, 0.008, '#3f83c9'),
                             (-0.100, 0.020, 0.040, 0.086, '#8d9598'), (-0.100, 0.024, 0.026, 0.040, '#343c41'), (0.0, -0.084, 0.250, 0.008, '#59646a'), (-0.100, -0.050, 0.062, 0.006, '#4f9d62')):
        caja_bisel(adorno, en(x, y), (a, h, 0.0034), (-0.14, 0, 0), 0.0004, 1, LED, tono)
    # Consola baja: carga del celular, tapa corrediza y descansabrazos.
    caja_bisel(salon, (0.0, 0.440, 1.660), (0.215, 0.215, 0.900), (0, 0, 0), 0.030, 3, PLASTICO, '#33353a')
    caja_bisel(salon, (0.0, 0.566, 1.360), (0.200, 0.018, 0.250), (0.30, 0, 0), 0.008, 2, CAUCHO, '#17181a')
    caja_bisel(adorno, (-0.046, 0.580, 1.368), (0.070, 0.008, 0.150), (0.30, 0, 0), 0.004, 2, PLASTICO, '#0c0d0f')
    caja_bisel(salon, (0.0, 0.551, 1.640), (0.200, 0.014, 0.290), (0, 0, 0), 0.006, 2, PLASTICO, '#1b1c1f')
    for x in (-0.048, 0.048):
        torno(adorno, [(0.036, 0.0), (0.039, 0.003), (0.042, 0.0)], (x, 0.558, 1.690), eje='y', lados=24, fin=METAL, color='#8f9397', tapas=False)
    caja_bisel(salon, (0.0, 0.572, 1.900), (0.205, 0.062, 0.310), (0, 0, 0), 0.026, 3, MATE, '#c4bfb4')
    # Timón: aro achatado, tres brazos y dos ruedecitas.
    vx, vy, vz, inc = -0.315, 0.868, 1.440, -0.42
    aro = []
    for i in range(36):
        a = i / 36 * math.tau
        k = (abs(math.cos(a)) ** 2.5 + abs(math.sin(a)) ** 2.5) ** (-1 / 2.5)
        u, v = math.cos(a) * 0.176 * k, math.sin(a) * 0.166 * k
        aro.append((vx + u, vy + v * math.cos(inc), vz + v * math.sin(inc)))
    tubo(salon, aro, 0.0150, lados=10, fin=CAUCHO, color='#191a1d', cerrado=True)
    caja_bisel(salon, (vx, vy - 0.004, vz - 0.010), (0.128, 0.086, 0.040), (inc, 0, 0), 0.020, 3, PLASTICO, '#212327')
    for dx, dy, a, h in ((0.112, 0.0, 0.110, 0.032), (-0.112, 0.0, 0.110, 0.032), (0.0, -0.100, 0.040, 0.120)):
        caja_bisel(salon, (vx + dx, vy + dy * math.cos(inc), vz + dy * math.sin(inc) - 0.008), (a, h, 0.020), (inc, 0, 0), 0.007, 2, PLASTICO, '#26282c')
    for dx in (-0.096, 0.096):
        torno(adorno, [(0.001, -0.006), (0.009, -0.006), (0.010, 0.0), (0.009, 0.006), (0.001, 0.006)], (vx + dx, vy, vz + 0.006), eje='x', lados=14, fin=METAL, color='#9fa3a7', tapas=False)
    tubo(salon, [(vx, vy, vz - 0.02), (vx, vy - 0.092, vz - 0.25)], [0.036, 0.044], lados=12, fin=PLASTICO, color='#1a1b1f')


def _muebles(salon, adorno, banca, taxi, tela, borde_tela, clasico=False, pantalla=False):
    """Tablero, sillas, carteras y pedales en las medidas del zapatico; `salon` los lleva a las de cada carro."""
    caja_bisel(salon, (0.0, 0.315, 1.98), (1.28, 0.030, 1.92), (0, 0, 0), 0.005, 1, MATE, '#18181a')
    caja_bisel(salon, (-0.31, 0.334, 1.38), (0.44, 0.008, 0.52), (0, 0, 0), 0.003, 1, CAUCHO, '#111214')
    caja_bisel(salon, (0.31, 0.334, 1.38), (0.44, 0.008, 0.52), (0, 0, 0), 0.003, 1, CAUCHO, '#111214')
    caja_bisel(salon, (0.0, 0.555, 1.05) if pantalla else (0.0, 0.62, 1.00), (1.18, 0.48, 0.03) if pantalla else (1.28, 0.62, 0.03), (0.15, 0, 0), 0.006, 1, MATE, '#131416')
    caja_bisel(salon, (0.0, 0.62, 3.24), (1.16, 0.62, 0.03), (-0.12, 0, 0), 0.006, 1, MATE, '#16171a')
    caja_bisel(salon, (0.0, 0.945, 3.04), (1.14, 0.024, 0.36), (0.04, 0, 0), 0.008, 1, MATE, '#26262a')

    for xp, hp in ((-0.32, 0.055), (-0.21, 0.085)) if pantalla else ((-0.41, 0.055), (-0.31, 0.055), (-0.21, 0.075)):
        tubo(salon, [(xp, 0.58, 1.13), (xp, 0.43, 1.18)], 0.006, lados=6, fin=METAL, color='#3a3c40')
        caja_bisel(salon, (xp, 0.425, 1.185), (0.046, hp, 0.014), (-0.35, 0, 0), 0.003, 1, CAUCHO, '#151618')

    (_tablero_pantalla if pantalla else _tablero_clasico if clasico else _tablero_moderno)(salon, adorno)

    # Sillas delanteras + banca trasera
    def silla_delantera(sx):
        caja_bisel(salon, (sx, 0.555, 1.72), (0.44, 0.115, 0.48), (0.08, 0, 0), 0.036, 3, MATE, tela)
        for b_s in (-1.0, 1.0):
            caja_bisel(salon, (sx + b_s * 0.205, 0.595, 1.74), (0.095, 0.095, 0.44), (0.08, 0, 0), 0.032, 2, MATE, borde_tela)
        caja_bisel(salon, (sx, 0.895, 1.985), (0.42, 0.56, 0.105), (-0.22, 0, 0), 0.038, 3, MATE, tela)
        for b_s in (-1.0, 1.0):
            caja_bisel(salon, (sx + b_s * 0.195, 0.875, 1.960), (0.090, 0.44, 0.115), (-0.22, 0, 0), 0.032, 2, MATE, borde_tela)
        for b_s in () if clasico else (-0.068, 0.068):
            tubo(salon, [(sx + b_s, 1.15, 2.04), (sx + b_s, 1.255, 2.062)], 0.006, lados=8, fin=METAL, color='#a6aab0')
        if not clasico:
            caja_bisel(salon, (sx, 1.295, 2.070), (0.235, 0.155, 0.095), (-0.16, 0, 0), 0.034, 3, MATE, borde_tela)
        for b_s in (-0.15, 0.15):
            caja_bisel(salon, (sx + b_s, 0.415, 1.74), (0.028, 0.17, 0.36), (0, 0, 0), 0.005, 1, METAL, '#252629')

    silla_delantera(-0.315)
    silla_delantera(0.315)

    caja_bisel(banca, (0.0, 0.585, 2.55), (1.16, 0.135, 0.48), (0.06, 0, 0), 0.042, 3, MATE, tela)
    caja_bisel(banca, (0.0, 0.910, 2.835), (1.14, 0.56, 0.115), (-0.20, 0, 0), 0.042, 3, MATE, tela)
    for xh in () if clasico else (-0.34, 0.34):
        for b_s in (-0.06, 0.06):
            tubo(banca, [(xh + b_s, 1.16, 2.885), (xh + b_s, 1.245, 2.905)], 0.006, lados=8, fin=METAL, color='#a6aab0')
        caja_bisel(banca, (xh, 1.285, 2.912), (0.225, 0.145, 0.088), (-0.16, 0, 0), 0.032, 3, MATE, borde_tela)

    # Carteras interiores de puertas (inserto claro en tela, apoyabrazos, manija plateada y manivela)
    for z_p, l_p in ((1.51, 0.88), (2.42, 0.72)):
        caja_bisel(salon, (0.655, 0.675 if not pantalla else 0.630, z_p), (0.048, 0.56 if not pantalla else 0.47, l_p), (0, 0, 0), 0.014, 2, PLASTICO, '#303339', espejo=True)
        caja_bisel(salon, (0.633, 0.755, z_p), (0.016, 0.24, l_p * 0.78), (0, 0, 0), 0.006, 1, MATE, tela if pantalla else '#595750', espejo=True)
        caja_bisel(salon, (0.616, 0.685, z_p + 0.04), (0.062, 0.055, l_p * 0.44), (0, 0, 0), 0.015, 2, PLASTICO, '#202227', espejo=True)
        caja_bisel(adorno, (0.623, 0.840, z_p - l_p * 0.24), (0.018, 0.036, 0.095), (0, 0, 0), 0.004, 1, METAL, '#9ca0a7', espejo=True)
        if pantalla:
            continue
        zm_v = z_p - l_p * 0.12
        caja_bisel(adorno, (0.613, 0.635, zm_v), (0.018, 0.020, 0.078), (0.5, 0, 0), 0.005, 1, PLASTICO, '#1c1d21', espejo=True)
        torno(adorno, [(0.001, 0.0), (0.011, 0.0), (0.011, -0.024), (0.001, -0.024)],
              (0.608, 0.618, zm_v - 0.030), eje='x', lados=10, fin=PLASTICO, color='#141517', espejo=True)
        caja_bisel(salon, (0.622, 0.495, z_p - 0.04), (0.042, 0.11, l_p * 0.56), (0, 0, 0), 0.008, 1, PLASTICO, '#24262b', espejo=True)

    if not taxi:
        return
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


def acomodar(origen, destino, kx, y0, ky, z0, kz):
    """Pasa una malla a otras medidas: x·kx, y·ky + y0, z·kz + z0."""
    base = len(destino.pos) // 3
    p = origen.pos
    for k in range(0, len(p), 3):
        destino.pos.extend((p[k] * kx, p[k + 1] * ky + y0, p[k + 2] * kz + z0))
    destino.nor.extend(origen.nor)
    destino.col.extend(origen.col)
    destino.fin.extend(origen.fin)
    destino.idx.extend(q + base for q in origen.idx)


def salon(c, *, kx=1.0, y0=0.0, ky=1.0, z0=0.0, kz=1.0, taxi=False, tela='#3b3c40', borde_tela='#2a2b2f', parales=(), techo=None, retrovisor=None, banca=(0.0, 0.0), clasico=False, pantalla=False):
    """`c` es el Coche. `parales`: listas de (z, y) sobre el costado con su radio; `techo`: (medio ancho, z0, z1); `banca`: cuánto baja y se corre la de atrás; `clasico`: tablero plano y sillas sin cabecera; `pantalla`: tablero de eléctrico, sin palancas ni manivelas."""
    s, a, b = Malla(), Malla(), Malla()
    _muebles(s, a, b, taxi, tela, borde_tela, clasico, pantalla)
    acomodar(s, c.salon, kx, y0, ky, z0, kz)
    acomodar(a, c.adorno, kx, y0, ky, z0, kz)
    acomodar(b, c.salon, kx, y0 + banca[0], ky, z0 + banca[1], kz)
    dentro = lambda p, n, h: tuple(p[k] - n[k] * h for k in range(3))
    for ruta, r, tono in parales:
        tubo(c.salon, [dentro(*c.lado.punto(z, y), r + 0.030) for z, y in ruta], r, lados=8, fin=PLASTICO, color=tono, espejo=True)
    if techo:
        w, t0, t1 = techo
        gp, gn = [], []
        for i in range(9):
            fila = [c.g.arriba(mezcla(-w, w, i / 8), mezcla(t0, t1, k / 10)) for k in range(11)]
            gp.append([dentro(p, n, 0.030) for p, n in fila])
            gn.append([tuple(-q for q in n) for _, n in fila])
        malla_cuadricula(c.salon, gp, gn, MATE, '#8e8b82')
        p, _ = c.g.arriba(0.0, mezcla(t0, t1, 0.26))
        caja_bisel(c.salon, (0.0, p[1] - 0.040, p[2]), (0.11, 0.018, 0.075), (0, 0, 0), 0.005, 1, PLASTICO, '#6e6c66')
        for xs in (-0.55 * w, 0.55 * w):
            p, _ = c.g.arriba(xs, t0 + 0.02)
            caja_bisel(c.salon, (xs, p[1] - 0.046, p[2]), (w * 0.75, 0.014, 0.130), (-0.16, 0, 0), 0.006, 2, MATE, '#807d75')
    if retrovisor:
        y, z = retrovisor
        tubo(c.adorno, [(0.0, y + 0.066, z - 0.022), (0.0, y + 0.010, z - 0.012)], 0.007, lados=6, fin=PLASTICO, color='#151618')
        caja_bisel(c.adorno, (0.0, y, z), (0.215, 0.056, 0.022), (0, 0, 0), 0.008, 2, PLASTICO, '#18191c')
        caja_bisel(c.adorno, (0.0, y, z + 0.011), (0.198, 0.044, 0.003), (0, 0, 0), 0.002, 1, METAL, '#bcc7ce')
