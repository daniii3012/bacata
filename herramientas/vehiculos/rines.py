"""Ruedas de calle: llanta con canales y tacos, rin de lámina, copa plástica o aleación, disco y mordaza."""
import math

from taller_blender import CAUCHO, MATE, METAL, PLASTICO, Malla, caja_bisel, clamp, contorno_2d, mezcla, panel_2d_sobre_guia, paso, torno


def _cara(m, rin, h, estilo, color, borrador, aspas=5, grueso=0.034, centro=0.30, ye=False, tuerce=0.0, fondo='#1d1e20', tapa='#2a2c2f'):
    """Copa o rin de aleación: un disco abombado con ventanas entre aspa y aspa."""
    r0, r1 = rin * centro, rin - (0.020 if estilo == 'aleacion' else 0.016)
    fuera = h * (0.80 if estilo == 'aleacion' else 0.90)
    color = color or ('#a9adb1' if estilo == 'aleacion' else '#9da1a5')

    def perfil(q):
        t = clamp(q / rin)
        return fuera - 0.020 * math.sin(clamp((t - 0.12) / 0.88) * math.pi) ** 1.4 - 0.006 * paso(0.25, 0.0, t)

    def ev(u, v):
        q = math.hypot(u, v)
        d = (perfil(q + 0.002) - perfil(max(0.0, q - 0.002))) / 0.004
        n = (1.0, -d * u / q, -d * v / q) if q > 1e-5 else (1.0, 0.0, 0.0)
        l = math.sqrt(sum(x * x for x in n))
        return ((perfil(q), u, v), tuple(x / l for x in n))

    n = aspas * (2 if ye else 1)
    huecos = []
    for i in range(n):
        a0, a1 = i / n * math.tau, (i + 1) / n * math.tau
        def orilla(a, signo, q):
            w = grueso * mezcla(1.15, 0.80, clamp((q - r0) / (r1 - r0))) * 0.5
            corre = tuerce * (q - r0) / (r1 - r0)
            if ye:  # cada pareja de aspas nace junta y se separa hacia el aro
                par = round(a / (math.tau / n))
                corre += (1 if par % 2 == 0 else -1) * mezcla(0.27, 0.0, clamp((q - r0) / (r1 - r0)) ** 0.8) * (math.tau / n)
            return a + corre + signo * w / q
        lados = 7
        ida = [(q, orilla(a0, 1, q)) for q in [mezcla(r0, r1, k / (lados - 1)) for k in range(lados)]]
        vuelta = [(q, orilla(a1, -1, q)) for q in [mezcla(r1, r0, k / (lados - 1)) for k in range(lados)]]
        if vuelta[-1][1] - ida[0][1] < 0.05:  # la ventana chica de las aspas en ye arranca más afuera
            ida, vuelta = [p for p in ida if orilla(a1, -1, p[0]) - p[1] > 0.06], [p for p in vuelta if p[1] - orilla(a0, 1, p[0]) > 0.06]
        borde = [(ida[-1][0], mezcla(ida[-1][1], vuelta[0][1], k / 6)) for k in range(1, 6)]
        poli = [(math.cos(a) * q, math.sin(a) * q) for q, a in ida + borde + vuelta]
        huecos.append(contorno_2d([(u, v, 0.010) for u, v in poli[::1]], segs_esq=1))
    ext = [(math.cos(i / 72 * math.tau) * (rin - 0.008), math.sin(i / 72 * math.tau) * (rin - 0.008)) for i in range(72)]
    panel_2d_sobre_guia(m, ev, ext, huecos=huecos, paso_uv=0.034 if borrador else 0.024, fin=METAL, color=color, espejo=False, hem_inset=0.0, hem_rad=0.0032,
                        flange_hondo=0.030 if estilo == 'aleacion' else 0.012, flange_color=color if estilo == 'aleacion' else fondo, flange_fin=METAL)
    if estilo == 'tapa':
        torno(m, [(0.001, 0.0), (rin - 0.02, 0.0)], (fuera - 0.045, 0.0, 0.0), eje='x', lados=28, fin=MATE, color='#0c0d0e', tapas=False)
    else:
        for i in range(5):
            a = (i / 5.0 + 0.1) * math.tau
            torno(m, [(0.001, 0.0), (0.0085, 0.0), (0.0085, 0.010), (0.001, 0.012)], (perfil(0.052) - 0.004, math.cos(a) * 0.052, math.sin(a) * 0.052), eje='x', lados=6, fin=METAL,
                  color='#7c8084', angulo_suave=20.0)
    torno(m, [(0.001, 0.008), (0.024, 0.007), (0.030, 0.002), (0.031, -0.006)], (perfil(0.0), 0.0, 0.0), eje='x', lados=22, fin=PLASTICO if tapa else METAL, color=tapa or color, tapas=False)


def rueda(r, ancho, rin, estilo='lamina', color=None, borrador=False, **k):
    """Rueda de calle. `estilo`: 'lamina' (rin de acero con ventanas redondas), 'tapa' (copa plástica) o 'aleacion' (aspas).

    Para las dos últimas, `aspas` dice cuántas, `grueso` el ancho de cada una en el borde y `ye` si se abren en dos.
    """
    m = Malla()
    h = ancho * 0.5
    lados_llanta = 48 if borrador else 72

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

    n_tacos = 36 if borrador else 52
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

    if estilo == 'lamina':
        r_plato = rin - 0.011
        n_borde = 60
        ext_rin = [(math.cos(i / n_borde * math.tau) * r_plato, math.sin(i / n_borde * math.tau) * r_plato) for i in range(n_borde)]
        huecos_rin = []
        for k in range(12):
            ang0 = (k / 12.0) * math.tau
            ca, sa = math.cos(ang0), math.sin(ang0)
            huecos_rin.append([
                (ca * (rin * 0.686 + math.cos(j / 12 * math.tau) * 0.0135) - sa * math.sin(j / 12 * math.tau) * 0.0165,
                 sa * (rin * 0.686 + math.cos(j / 12 * math.tau) * 0.0135) + ca * math.sin(j / 12 * math.tau) * 0.0165)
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
            m, ev_plato, ext_rin, huecos=huecos_rin, paso_uv=0.022 if not borrador else 0.032,
            fin=METAL, color=color or '#94989c', espejo=False, hem_inset=0.0, hem_rad=0.0025, flange_hondo=0.014,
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

    else:
        _cara(m, rin, h, estilo, color, borrador, **k)

    r_disco = min(0.150, rin * 0.69)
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
