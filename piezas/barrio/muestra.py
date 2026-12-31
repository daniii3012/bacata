"""Tres frentes de seis metros. blender -b -P piezas/barrio/muestra.py"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from montar import Prueba

t = Prueba('barrio', '03-casa-de-barrio', 'bar_')
c, pon = t.caja, t.poner
t.vista = (0, 5.02, 23.7, 12, 27, 3.27)
t.ojo = (-2.11, 1.45, 6.58, -16, 6.69, 1.69)
t.noche = (3.7, 3.65, 14.78, 12, 10.41, 1.73)
t.gente = [(5.53, 0, 1.42, 126)]
t.anden(21.6)


def casa(x, index, pintura, pisos):
    t.pintura = pintura
    for i, (mat, color) in enumerate(pisos):
        z, f = 2.8*i, .57 if i else 0
        huecos = []

        def vano(key, u, a, w, h):
            huecos.append((x+u, z+a, w, h))
            pon(key, x+u, z+a, f)

        def ventana(u, reja=None, modelo='ventana'):
            vano(modelo, u, .933, 1.5, 1.2)
            if reja:
                pon('reja_'+reja, x+u, z+.933, f)

        if not i:
            if index == 2:
                vano('puerta', -2.12, .025, .95, 2.35)
                ventana(-.529, 'sol')
                vano('tienda', 1.607, .004, 2.4, 2.5)
                pon('toldo', x+1.607, 2.568)
                pon('zocalo', x-.53, 0)
            elif index == 1:
                vano('persiana', -1.63, 0, 2.4, 2.5)
                pon('contadores', x+.23, .24)
                vano('puerta', 2.071, .307, .95, 2.35)
                pon('umbral', x+2.071, 0)
            else:
                vano('puerta_reja', .766, .025, .95, 2.35)
                vano('garaje', -1.372, .025, 2.7, 2.35)
                ventana(2.051, 'rombos')
        elif index == 0:
            for u in (-1.37, 1.37):
                vano('ventana_larga', u, .908, 2.4, 1.2)
                pon('reja_larga', x+u, z+.908, f)
        else:
            for u in ((-1.22, 1.22) if index != 2 else (-1.934, 0, 1.934)):
                reja = ('sol' if u<0 else 'volada') if index == 1 and i == 1 else None
                ventana(u, reja, 'ventana_corrediza' if index == 1 and i == 2 else 'ventana')
        t.muro(mat, x, z, f, 6, 2.648, huecos, color)
        for s in (-1, 1):
            c(mat, x+2.9*s, z+1.324, f-.312, .2, 2.648, 6, color)
        c('concreto', x, z+2.724, -.16, 6, .152, 6.22, '#ddd2bc')
        for u in (-2.25, -.75, .75, 2.25):
            pon('losa', x+u, z+2.648)
        if index == 0:
            c('panete', x, z+2.381, f+.043, 6, .106, .048, '#367776')
        if index == 2:
            c('concreto', x+2.916, z+1.324, f+.02, .168, 2.648, .435, '#edd6af')
    top = len(pisos)*2.8
    for k in range(4):
        if not (index == 2 and k == 3):
            pon('calado' if index == 0 else 'antepecho', x-2.25+1.5*k, top, .57)
    for i in range(len(pisos)):
        pon('bajante', x-2.845, i*2.8, .642)
    if index == 0:
        pon('ropa', x+.959, top, -.264)
        pon('cubierta', x-1.41, top, -1.494)
        pon('lavadero', x-1.487, top, -.65)
        pon('tanque', x+2, top, -1.62)
        pon('antena', x+.562, top, -1.616, 37)
    if index == 1:
        for u in (-2.842, 0, 2.842):
            pon('varillas', x+u, top, .367)
        pon('acometida', x-2.239, top, .323)
        pon('balcon', x-1.22, 2.805, .57)
    if index == 2:
        pon('tanque', x-.135, top, -.366)
        pon('caracol', x+3.827, 2.8, -.286, 180)
        c('concreto', x+3.887, 2.712, .598, 1.793, .176, 1.87)
        c('bloque', x+3.965, 1.312, -.37, .26, 2.624, .28)
        pon('antena', x+2.16, top, -.77, 23)


casa(-6, 0, '#286b68', [('enchape', '#bfd9cd'), ('panete', '#f2d993')])
casa(0, 1, '#863c32', [('ladrillo', '#f8eadf'), ('panete', '#aad1dc'), ('bloque', '#fef5eb')])
casa(6, 2, '#253d59', [('panete', '#d98845'), ('ladrillo', '#fcefd6')])
# El tramo de ladera es independiente del frente de las tres casas.
if '--' in sys.argv and ('d' in sys.argv or 'matas' in sys.argv):
    t.cajas.clear()
    t.piezas.clear()
    t.gente = [(-.145, .51, -.819, 19)]
    t.vista = (0, 2.23, 10.43, 29, 14, 3.1)
    t.noche = (-.78, 1.97, 9.18, 8, 7.65, 1.71)
    t.pintura = '#e19b33'
    for i in range(3):
        pon('peldanos', 0, .85*i, -1.5*i)
        for s in (-1, 1):
            pon('pasamanos', .686*s, .85*i, -1.5*i)
            pon('llantas', s*2.25, .85*i, -1.5*i)
            c('tierra', s*2.25, .85*i/2+.5, -1.5*i-.681, 3, .85*i+1, .82, '#a5856e')
            for j in (1.5, 3):
                pon('muro_zinc' if s*i<=0 else 'muro_tabla', j*s, 1.0+.85*i, -1.5*i-1.204)
    c('laja', 0, 2.437, -4.50, 7.51, .223, 2.5)
    c('concreto', 0, -.103, 4.102, 8.8, .2, 4.102)
if 'matas' in sys.argv:
    t.ojo = (2.26, .526, 2.38, -12, 1.82, .912)
    t.noche = (1.235, .923, 5.64, -8, 4.658, 1.522)
if 'esmalte' in sys.argv:
    t.ojo = (7.56, 1.56, 2.776, 7, 1.125, 1.61)
    t.noche = (7.238, 1.61, 4.267, -21, 3.33, 1.66)
t.ver(sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'muestra')
