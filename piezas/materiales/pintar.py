"""Pinta los materiales del mundo: color neutro y relieve, sin costuras.
Uso: blender -b -P piezas/materiales/pintar.py -- [nombre ...]
Cada material sale en dos imágenes: <n>_color y <n>_relieve (normal x, normal y, altura).
"""
import sys, os, time
import numpy as np
import bpy

N = 1024
AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, '..', '..', 'public', 'arte', 'materiales')
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / N


def suave(a, b, x):
    k = np.clip((x - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


def ruido(semilla, bajo, alto, caida=1.0, estira=(1, 1)):
    """Ruido sin costura: frecuencias entre `bajo` y `alto` ciclos por baldosa, en 0..1 con media .5."""
    r = np.random.default_rng(semilla)
    f = np.fft.rfft2(r.standard_normal((N, N)))
    fy = np.fft.fftfreq(N)[:, None] * N * estira[1]; fx = np.fft.rfftfreq(N)[None, :] * N * estira[0]
    k = np.hypot(fx, fy)
    peso = np.where((k >= bajo) & (k <= alto), 1 / np.maximum(k, 1) ** caida, 0)
    z = np.fft.irfft2(f * peso, s=(N, N)); z = (z - z.mean()) / (z.std() + 1e-9)
    return np.clip(.5 + z * .19, 0, 1).astype(np.float32)


def desenfoque(a, r):
    fy = np.fft.fftfreq(N)[:, None]; fx = np.fft.rfftfreq(N)[None, :]
    g = np.exp(-2 * (np.pi * r) ** 2 * (fx ** 2 + fy ** 2))
    if a.ndim == 2: return np.fft.irfft2(np.fft.rfft2(a) * g, s=(N, N)).astype(np.float32)
    return np.stack([desenfoque(a[..., i], r) for i in range(a.shape[2])], -1)


def muestrear(a, dx, dy):
    """Corre cada punto unos píxeles, dando la vuelta en los bordes."""
    x = xx * N + dx; y = yy * N + dy
    x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int); u = x - x0; v = y - y0
    if a.ndim == 3: u = u[..., None]; v = v[..., None]
    g = lambda i, j: a[j % N, i % N]
    return ((g(x0, y0) * (1 - u) + g(x0 + 1, y0) * u) * (1 - v) + (g(x0, y0 + 1) * (1 - u) + g(x0 + 1, y0 + 1) * u) * v).astype(np.float32)


def pincel(c, r=5, dureza=8):
    """Filtro de Kuwahara de ocho sectores: junta el color en pinceladas y conserva los bordes."""
    lum = c @ np.array([.3, .59, .11], np.float32)
    total = np.zeros_like(c); peso = np.zeros((N, N, 1), np.float32)
    m = desenfoque(c, r * .55); m2 = desenfoque(lum * lum, r * .55); ml = desenfoque(lum, r * .55); var = np.clip(m2 - ml * ml, 0, None)
    for i in range(8):
        a = i * np.pi / 4; dx, dy = int(round(np.cos(a) * r)), int(round(np.sin(a) * r))
        v = np.roll(var, (dy, dx), (0, 1)); w = (1 / (1e-5 + v * 400) ** (dureza / 4))[..., None]
        total += np.roll(m, (dy, dx), (0, 1)) * w; peso += w
    return total / peso


def losas(semilla, n, m, desorden=.36, estira=1.0):
    """Piedras por celdas: distancia al borde (F2-F1), identidad y centro de cada una."""
    r = np.random.default_rng(semilla); px = r.random((m, n)) * 2 - 1; py = r.random((m, n)) * 2 - 1; ident = r.random((m, n)).astype(np.float32)
    gx = xx * n; gy = yy * m; ci = np.floor(gx).astype(int); cj = np.floor(gy).astype(int)
    d1 = np.full((N, N), 9., np.float32); d2 = d1.copy(); who = np.zeros((N, N), np.float32); ox = np.zeros((N, N), np.float32); oy = ox.copy()
    for j in range(-2, 3):
        for i in range(-2, 3):
            a = (ci + i) % n; b = (cj + j) % m
            desfase = .5 * (b % 2)
            sx = ci + i + .5 + desfase - .25 + px[b, a] * desorden; sy = cj + j + .5 + py[b, a] * desorden
            dx = gx - sx; dy = (gy - sy) * estira; d = np.sqrt(dx * dx + dy * dy)
            nuevo = d < d1
            d2 = np.where(nuevo, d1, np.minimum(d2, d)); ox = np.where(nuevo, dx, ox); oy = np.where(nuevo, dy, oy); who = np.where(nuevo, ident[b, a], who); d1 = np.where(nuevo, d, d1)
    return d2 - d1, who, ox, oy, d1


def guardar(nombre, color, alto, fuerza, metros):
    """`alto` en metros; `metros` es el lado de la baldosa: de ahí sale la inclinación real."""
    paso = metros / N
    gx = (np.roll(alto, -1, 1) - np.roll(alto, 1, 1)) / (2 * paso) * fuerza; gy = (np.roll(alto, -1, 0) - np.roll(alto, 1, 0)) / (2 * paso) * fuerza
    largo = np.sqrt(gx * gx + gy * gy + 1); nx = -gx / largo; ny = -gy / largo
    lo, hi = np.percentile(alto, .5), np.percentile(alto, 99.5); h = np.clip((alto - lo) / (hi - lo + 1e-9), 0, 1)
    escribir(f'{nombre}_color', np.clip(color, 0, 1)); escribir(f'{nombre}_relieve', np.stack([nx * .5 + .5, ny * .5 + .5, h], -1))


def escribir(nombre, rgb):
    im = bpy.data.images.new(nombre, N, N, alpha=False, float_buffer=False); im.colorspace_settings.name = 'Non-Color'
    px = np.ones((N, N, 4), np.float32); px[..., :3] = rgb[::-1]; im.pixels.foreach_set(px.ravel()); im.update()
    s = bpy.context.scene; s.render.image_settings.file_format = 'WEBP'; s.render.image_settings.quality = 88; s.render.image_settings.color_mode = 'RGB'
    s.view_settings.view_transform = 'Raw' if 'Raw' in [v.name for v in s.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
    im.file_format = 'WEBP'; im.filepath_raw = os.path.join(SALIDA, nombre + '.webp'); im.save(quality=88); bpy.data.images.remove(im)


rgb = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
mezcla = lambda a, b, k: a + (b - a) * k[..., None]
plano = lambda c: np.broadcast_to(rgb(c), (N, N, 3)).astype(np.float32).copy()


# Materiales ------------------------------------------------------------------
def panete():
    """Cal sobre adobe: ondas de la llana, capas de pintura y huecos chicos. Neutro: el color lo pone la casa."""
    onda = ruido(1, 1, 6, 1.2); llana = ruido(2, 6, 60, 1.1, (1, 2.6)); llana2 = ruido(3, 6, 60, 1.1, (2.4, 1)); grano = ruido(4, 90, 420, .4)
    giro = suave(.42, .58, ruido(5, 2, 7)); pasada = llana * giro + llana2 * (1 - giro)
    capa = suave(.655, .675, ruido(6, 3, 60, 1.35)); poro = suave(.8, .9, ruido(7, 60, 200, .5))
    h = onda * .012 + pasada * .0042 + grano * .0006 - capa * .0016 - poro * .0022
    c = mezcla(plano('#d6d0c4'), plano('#fffaf0'), suave(.25, .75, pasada * .6 + onda * .4))
    c = mezcla(c, plano('#c9bda6'), capa * .55); c = mezcla(c, plano('#b7ad9b'), suave(.6, .85, ruido(8, 2, 14)) * .3); c *= (1 - poro * .25)[..., None]
    guardar('panete', pincel(c, 5), h, 1, 3)


def madera(nombre, claro, oscuro, veta_fuerte, metros, semilla, neutra):
    dob = (ruido(semilla, 1, 5) - .5) * 20; g = muestrear(ruido(semilla + 1, 2, 330, .75, (1, 26)), dob, 0); fino = muestrear(ruido(semilla + 2, 40, 480, .3, (1, 40)), dob, 0)
    nudo = np.zeros((N, N), np.float32)
    r = np.random.default_rng(semilla + 9)
    for _ in range(5):
        cx, cy = r.random(2); dx = np.abs(xx - cx); dx = np.minimum(dx, 1 - dx) * 13; dy = np.abs(yy - cy); dy = np.minimum(dy, 1 - dy) * 5; d = np.hypot(dx, dy); nudo = np.maximum(nudo, np.exp(-d * d * 5)); g = g + .22 * np.sin(d * 24) * np.exp(-d * 1.7)
    g = np.clip(g, 0, 1); raja = suave(.71, .78, muestrear(ruido(semilla + 3, 2, 150, 1, (1, 34)), dob, 0))
    h = g * .0016 * veta_fuerte + fino * .0004 - raja * .003 - nudo * .001
    c = mezcla(plano(oscuro), plano(claro), suave(.2, .8, g * .72 + fino * .28)); c = mezcla(c, plano(oscuro) * .62, np.clip(raja * .8 + nudo * .5, 0, 1))
    if neutra: # Pintura que se levanta y deja ver la madera
        pela = suave(.69, .72, ruido(semilla + 5, 3, 90, 1.2, (1, 3))); c = mezcla(c, plano('#8d7a62') * (.7 + .5 * g[..., None]), pela * .8); h -= pela * .0009
    guardar(nombre, pincel(c, 3), h, 1, metros)


def teja():
    barro = ruido(31, 2, 40, 1.1); quema = suave(.5, .72, ruido(32, 1, 8)); grano = ruido(33, 80, 400, .4); liquen = suave(.66, .7, ruido(34, 5, 120, 1.15)); musgo = suave(.6, .74, ruido(35, 2, 50, 1.2))
    c = mezcla(plano('#b0512f'), plano('#d98a5a'), suave(.25, .75, barro)); c = mezcla(c, plano('#6d3524'), quema * .6); c = mezcla(c, plano('#c9bfa2'), liquen * .3); c = mezcla(c, plano('#5a5a34'), musgo * .32)
    guardar('teja', pincel(c, 5), barro * .004 + grano * .0012 + liquen * .0008 + musgo * .003, 1, 1.2)


def piedra():
    """Arenisca de los cerros, labrada con cincel."""
    bulto = ruido(41, 2, 18, 1.2); golpe = ruido(42, 18, 90, .7, (1.8, 1)); grano = ruido(43, 100, 450, .3); veta = ruido(44, 1, 10, 1, (.35, 1.4)); hueco = suave(.74, .84, ruido(45, 24, 110, .6)); humedo = suave(.58, .8, ruido(46, 1, 12))
    c = mezcla(plano('#a3957d'), plano('#dccfb2'), suave(.2, .8, bulto * .45 + golpe * .55)); c = mezcla(c, plano('#c99f6c'), suave(.56, .8, veta) * .45); c = mezcla(c, plano('#6c675c'), humedo * .42); c *= (1 - hueco * .4)[..., None]
    guardar('piedra', pincel(c, 5), bulto * .009 + golpe * .0045 + grano * .0008 - hueco * .005, 1, 2)


def empedrado():
    """Canto rodado de río, asentado en tierra, con el centro pulido por los pasos."""
    dx = (ruido(51, 3, 18) - .5) * 26; dy = (ruido(52, 3, 18) - .5) * 26
    borde, quien, ox, oy, d = [muestrear(a, 0, 0) for a in losas(53, 17, 19, .3)]
    borde = muestrear(borde, dx, dy); quien2 = losas(53, 17, 19, .3)[1]; ix = np.clip((xx * N + dx).round().astype(int) % N, 0, N - 1); iy = np.clip((yy * N + dy).round().astype(int) % N, 0, N - 1); quien = quien2[iy, ix]
    domo = np.sqrt(np.clip(suave(.03, .62, borde), 0, 1)); junta = 1 - suave(.05, .17, borde); grano = ruido(54, 60, 400, .4); bulto = ruido(55, 10, 60, 1)
    paleta = np.stack([rgb(c) for c in ['#8b8478', '#a59a86', '#6f6d69', '#b09a7c', '#7c7f80', '#96826a', '#5f5c58', '#bdb09a']]); c = paleta[(quien * 7.99).astype(int)].copy()
    c *= (.78 + .4 * bulto + .16 * (quien * 37 % 1 - .5))[..., None]; c = mezcla(c, np.clip(c * 1.28, 0, 1), suave(.72, 1, domo) * .6); tierra = mezcla(plano('#3f352a'), plano('#5c5a3a'), suave(.5, .66, ruido(56, 2, 24)))
    c = mezcla(c, tierra * (.7 + .6 * grano[..., None]), junta); h = domo * .021 * (.75 + .5 * quien) + bulto * .003 + grano * .0007 + ruido(57, 1, 5) * .012
    guardar('empedrado', pincel(c, 4), h, 1, 2.6)


def laja():
    """Laja grande de arenisca, irregular, con juntas de pasto y esquinas gastadas."""
    dx = (ruido(61, 2, 40, 1.3) - .5) * 34; dy = (ruido(62, 2, 40, 1.3) - .5) * 34
    borde, quien, ox, oy, d = losas(63, 5, 7, .27, 1.0); ix = (xx * N + dx).round().astype(int) % N; iy = (yy * N + dy).round().astype(int) % N; borde = muestrear(borde, dx, dy); quien = quien[iy, ix]; ox = ox[iy, ix]; oy = oy[iy, ix]
    junta = 1 - suave(.022, .05, borde); canto = suave(.02, .13, borde); bulto = ruido(64, 3, 50, 1.1); golpe = ruido(65, 30, 160, .7); grano = ruido(66, 120, 460, .3)
    inclina = (quien * 13 % 1 - .5) * ox + (quien * 29 % 1 - .5) * oy
    paleta = np.stack([rgb(c) for c in ['#b9ab92', '#a89c88', '#c6b594', '#9c968a', '#b59f80', '#aaa598']]); c = paleta[(quien * 5.99).astype(int)].copy(); c *= (.8 + .32 * bulto + .1 * golpe)[..., None]; c = mezcla(c, c * .72, (1 - canto) * .7)
    musgo = suave(.46, .6, ruido(67, 3, 40)); c = mezcla(c, mezcla(plano('#4a4335'), plano('#66703c'), musgo) * (.7 + .6 * grano[..., None]), junta)
    guardar('laja', pincel(c, 5), canto * .013 + inclina * .02 + bulto * .005 + golpe * .0022 + grano * .0005, 1, 4)


def tablon():
    """Tablón de gres a soga, para patios y descansos."""
    n, m = 8, 16; fila = np.floor(yy * m); qx = xx * n + .5 * (fila % 2); col = np.floor(qx) % n; fx = qx - np.floor(qx); fy = yy * m - fila; r = np.random.default_rng(71).random((m, n)); quien = r[fila.astype(int) % m, col.astype(int)].astype(np.float32)
    b = np.minimum(np.minimum(fx, 1 - fx) * 2, np.minimum(fy, 1 - fy)) + (ruido(72, 10, 120, 1) - .5) * .05; junta = 1 - suave(.025, .06, b); canto = suave(.02, .2, b); bulto = ruido(73, 4, 60, 1.1)
    paleta = np.stack([rgb(c) for c in ['#a8553a', '#b9663f', '#8f4632', '#c07a50', '#a04c38']]); c = paleta[(quien * 4.99).astype(int)].copy(); c *= (.76 + .44 * bulto)[..., None]; c = mezcla(c, plano('#5b5044') * (.8 + .4 * bulto[..., None]), junta)
    guardar('tablon', pincel(c, 4), canto * .006 + quien * .004 + bulto * .003, 1, 2)


def adobe():
    """Lo que asoma cuando se cae el pañete: adobe, paja y barro."""
    n, m = 5, 15; fila = np.floor(yy * m); w = (ruido(81, 4, 40) - .5) * .1; qx = xx * n + .5 * (fila % 2) + w; col = np.floor(qx) % n; fx = qx - np.floor(qx); fy = yy * m - fila; quien = np.random.default_rng(82).random((m, n))[fila.astype(int) % m, col.astype(int)].astype(np.float32)
    b = np.minimum(np.minimum(fx, 1 - fx) * 2.4, np.minimum(fy, 1 - fy)) + (ruido(83, 6, 90, 1) - .5) * .12; canto = suave(.01, .2, b); paja = suave(.7, .78, ruido(84, 30, 300, .4, (.35, 2.4))); bulto = ruido(85, 3, 70, 1.1)
    c = mezcla(plano('#7c5a3c'), plano('#b8946a'), suave(.2, .8, bulto * .7 + quien * .3)); c = mezcla(c, plano('#d8bf8c'), paja * .5); c = mezcla(c, plano('#5d4a38'), (1 - canto) * .7)
    guardar('adobe', pincel(c, 4), canto * .016 + bulto * .008 + paja * .001, 1, 2.4)


def hierro():
    g = ruido(91, 20, 300, .6); oxido = suave(.58, .74, ruido(92, 2, 60, 1.1)); c = mezcla(plano('#3b3a39'), plano('#5a5755'), g); c = mezcla(c, plano('#7a4a2c') * (.7 + .5 * g[..., None]), oxido * .55)
    guardar('hierro', pincel(c, 3), g * .0009 + oxido * .0007, 1, .8)


def tela():
    trama = .5 + .25 * np.sin(xx * 2 * np.pi * 128) + .25 * np.sin(yy * 2 * np.pi * 128); pliegue = ruido(95, 1, 12, 1.1); c = mezcla(plano('#cfc8ba'), plano('#ffffff'), suave(.2, .8, pliegue * .7 + trama * .3)); c = mezcla(c, plano('#a99f8c'), suave(.62, .8, ruido(96, 2, 20)) * .4)
    guardar('tela', c, pliegue * .01 + trama * .0005, 1, 1)


def tierra():
    bulto = ruido(101, 2, 40, 1.1); grano = ruido(102, 40, 400, .5); hoja = suave(.72, .76, ruido(103, 26, 120, .5)); pasto = suave(.5, .62, ruido(104, 2, 60, 1.1)); c = mezcla(plano('#4b3a29'), plano('#7d6243'), suave(.2, .8, bulto * .5 + grano * .5)); c = mezcla(c, mezcla(plano('#4c5f2a'), plano('#8a9a45'), grano), pasto * .85); c = mezcla(c, plano('#a9793c'), hoja * .6)
    guardar('tierra', pincel(c, 3), bulto * .02 + grano * .006 + pasto * .006 + hoja * .004, 1, 2)


def hiladas(n, m, semilla, junta_x, junta_y, tuerce=.05):
    """Aparejo a soga: borde en metros relativos, quién es cada pieza y su posición dentro de ella."""
    dx = (ruido(semilla, 3, 40, 1) - .5) * tuerce; dy = (ruido(semilla + 1, 3, 40, 1) - .5) * tuerce; v = yy * m + dy; fila = np.floor(v); u = xx * n + .5 * (fila % 2) + dx; col = np.floor(u); fx = u - col; fy = v - fila
    r = np.random.default_rng(semilla + 2); f, c = fila.astype(int) % m, col.astype(int) % n; quien = r.random((m, n)).astype(np.float32)[f, c]; otro = r.random((m, n)).astype(np.float32)[f, c]
    b = np.minimum(np.minimum(fx, 1 - fx) / junta_x, np.minimum(fy, 1 - fy) / junta_y) + (ruido(semilla + 3, 14, 220, .8) - .5) * .9; return b, quien, otro, fx, fy


def ladrillo():
    """Tolete a la vista, a soga, con junta rehundida: el muro de Bogotá. Ocho por treinta en 2,04 m."""
    b, quien, otro, fx, fy = hiladas(8, 30, 201, .024, .085); junta = 1 - suave(.75, 1.25, b); canto = suave(.9, 2.6, b); bulto = ruido(206, 4, 60, 1.1); grano = ruido(207, 90, 460, .35); poro = suave(.76, .85, ruido(208, 50, 260, .5)); veta = ruido(209, 6, 160, .9, (.4, 2.2))
    paleta = np.stack([rgb(c) for c in ['#b2664a', '#c07a57', '#a2563f', '#b87050', '#c99069', '#8f4a37', '#ab6047', '#744035']]); c = paleta[(quien * 7.99).astype(int)].copy(); c *= (.74 + .34 * bulto + .2 * veta)[..., None]; c = mezcla(c, c * .66, (1 - canto) * .5); c = mezcla(c, plano('#5a3027'), suave(.62, .85, otro * .6 + fx * .3 + bulto * .2) * .4); c *= (1 - poro * .35)[..., None]
    sal = suave(.6, .74, ruido(210, 2, 26, 1.2)); c = mezcla(c, plano('#d9c4ab'), sal * .22); c = mezcla(c, plano('#a99b87') * (.72 + .5 * grano[..., None]), junta)
    guardar('ladrillo', pincel(c, 3), canto * .0062 + quien * .0022 + bulto * .0014 + grano * .0005 - poro * .0012 - junta * .002, 1, 2.04)


def bloque():
    """Bloque hueco estriado, sin pañetar, con la mezcla rebosada: la culata y la casa que sigue creciendo. Seis por ocho en 2,04 m."""
    b, quien, otro, fx, fy = hiladas(6, 8, 221, .03, .05, .035); rebose = ruido(226, 5, 70, .9); junta = 1 - suave(.55, 1.2, b - (rebose - .5) * 2.6); canto = suave(.9, 2, b); bulto = ruido(227, 3, 50, 1.1); grano = ruido(228, 80, 420, .4); estria = .5 + .5 * np.cos(fy * 2 * np.pi * 9); estria = suave(.2, .55, estria)
    paleta = np.stack([rgb(c) for c in ['#cc7a4c', '#c26c42', '#d68b5c', '#b9613c', '#cf8050', '#a95638']]); c = paleta[(quien * 5.99).astype(int)].copy(); c *= (.76 + .4 * bulto)[..., None]; c = mezcla(c * .7, c, estria); roto = suave(.9, .92, otro) * (1 - suave(.1, .2, np.minimum(np.abs(fx - .5) * 1.1, 1) + (ruido(229, 4, 40) - .5) * .5)) * suave(.12, .2, np.minimum(fy, 1 - fy)); c = mezcla(c, plano('#5b2d20'), roto * .75)
    mezcla_gris = mezcla(plano('#8c867a'), plano('#b8b1a2'), grano * .5 + rebose * .5); c = mezcla(c, mezcla_gris, junta); c = mezcla(c, plano('#6b6459'), suave(.58, .8, ruido(230, 1, 10)) * .3)
    guardar('bloque', pincel(c, 3), estria * canto * (1 - junta) * .0038 + quien * .003 * (1 - junta) + junta * rebose * .009 + bulto * .002 + grano * .0008 - roto * .012, 1, 2.04)


def concreto():
    """Concreto a la vista: huella de las tablas, poros de aire, remiendos y agua que baja."""
    t = 12; v = yy * t; fila = np.floor(v).astype(int) % t; fy = v - np.floor(v); r = np.random.default_rng(241); tono = r.random(t).astype(np.float32)[fila]; alza = r.random(t).astype(np.float32)[fila]; veta = ruido(242, 3, 300, .8, (.12, 2)); bulto = ruido(243, 2, 30, 1.2); grano = ruido(244, 90, 440, .35); poro = suave(.79, .86, ruido(245, 26, 120, .5)); llaga = 1 - suave(.012, .04, np.minimum(fy, 1 - fy)); agua = ruido(246, 1, 40, 1.1, (2.6, .14))
    c = mezcla(plano('#918b81'), plano('#c2bbad'), suave(.2, .8, bulto * .5 + veta * .3 + tono * .2)); c = mezcla(c, plano('#5e5a55'), suave(.56, .8, agua) * .5); c = mezcla(c, plano('#d8d0c0'), suave(.66, .72, ruido(247, 3, 24, 1.2)) * .3); c *= (1 - poro * .42 - llaga * .16)[..., None]
    guardar('concreto', pincel(c, 5), alza * .0028 + veta * .0012 + bulto * .004 + grano * .0006 - poro * .006 - llaga * .0024, 1, 3)


def enchape():
    """Tableta cerámica esmaltada de veinte centímetros. Neutra: el color lo pone la casa."""
    n = 8; u, v = xx * n, yy * n; f, k = np.floor(v).astype(int) % n, np.floor(u).astype(int) % n; fx, fy = u - np.floor(u), v - np.floor(v); r = np.random.default_rng(261); quien = r.random((n, n)).astype(np.float32)[f, k]; ix = (r.random((n, n)).astype(np.float32)[f, k] - .5) * (fx - .5); iy = (r.random((n, n)).astype(np.float32)[f, k] - .5) * (fy - .5)
    b = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)); junta = 1 - suave(.012, .024, b); canto = suave(.014, .07, b); nube = ruido(262, 6, 70, 1.1); grano = ruido(263, 60, 400, .4); raja = suave(.86, .9, quien) * (1 - suave(.0, .03, np.abs(ruido(264, 2, 26, 1.3) - .5)))
    c = mezcla(plano('#d9d4c9'), plano('#ffffff'), suave(.1, .9, nube * .22 + quien * .78)); c = mezcla(c, c * .8, 1 - canto); c = mezcla(c, plano('#6f665a'), raja * .7); c = mezcla(c, plano('#8d8376') * (.7 + .5 * grano[..., None]), junta); c = mezcla(c, plano('#a08d70'), suave(.6, .8, ruido(265, 2, 18)) * .16)
    guardar('enchape', pincel(c, 3), canto * .0026 + ix * .004 + iy * .004 + quien * .0008 + nube * .0003 - junta * .001, 1, 1.6)


def lamina():
    """Lámina ondulada de zinc, traslapada, con óxido que baja de los amarres."""
    n = 20; onda = .5 + .5 * np.cos(xx * n * 2 * np.pi); v = yy * 2; fila = np.floor(v).astype(int); fy = v - np.floor(v); traslapo = 1 - suave(0, .02, fy); oxido = suave(.62, .78, ruido(281, 2, 60, 1.1)); chorro = suave(.6, .8, ruido(282, 2, 60, .9, (2.6, .2))); abolla = ruido(283, 1, 9, 1.2); grano = ruido(284, 60, 420, .5)
    c = mezcla(plano('#8f959a'), plano('#c4cacc'), suave(.2, .8, grano * .5 + abolla * .5)); c = mezcla(c * .72, c, onda); c = mezcla(c, mezcla(plano('#6a3a22'), plano('#a9643a'), grano), np.clip(oxido * .6 + chorro * .35, 0, .7)); c = mezcla(c, plano('#45403c'), traslapo * .6)
    guardar('lamina', pincel(c, 3), onda * .018 + abolla * .02 + oxido * .0006 - traslapo * .004, 1, 1.52)


TODOS = {'panete': panete, 'pintada': lambda: madera('pintada', '#f6f1e6', '#c4bba8', .8, 1.6, 11, True), 'madera': lambda: madera('madera', '#8a6440', '#3f2a1b', 1.5, 1.6, 21, False), 'teja': teja, 'piedra': piedra, 'empedrado': empedrado, 'laja': laja, 'tablon': tablon, 'adobe': adobe, 'hierro': hierro, 'tela': tela, 'tierra': tierra, 'ladrillo': ladrillo, 'bloque': bloque, 'concreto': concreto, 'enchape': enchape, 'lamina': lamina}
if __name__ == '__main__':
    os.makedirs(SALIDA, exist_ok=True); pedidos = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else list(TODOS)
    for n in pedidos or TODOS:
        t = time.time(); TODOS[n](); print(f'{n}: {time.time() - t:.1f} s', flush=True)
