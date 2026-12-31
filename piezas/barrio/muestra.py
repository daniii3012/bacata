"""Tres frentes de seis metros. blender -b -P piezas/barrio/muestra.py"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from montar import Prueba

t = Prueba('barrio', '03-casa-de-barrio', 'bar_')
c, pon = t.caja, t.poner
t.vista = (0, 3.83, 22.9, 14, 28, 1.76)
t.ojo = (7.21, 1.41, 4.64, 13, 3.69, 1.62)
t.noche = (6.28, 1.5, 6.84, -14, 5.17, 1.64)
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
                ventana(u, ('sol' if u<0 else 'volada') if index == 1 and i == 1 else None)
        t.muro(mat, x, z, f, 6, 2.648, huecos, color)
        for s in (-1, 1):
            c(mat, x+2.9*s, z+1.324, f-.312, .2, 2.648, 6, color)
        c('concreto', x, z+2.724, .62, 6, .152, 7, '#ddd2bc')
        if index == 0:
            c('panete', x, z+2.381, f+.043, 6, .106, .048, '#367776')
        if index == 2:
            c('concreto', x+2.916, z+1.324, f+.02, .168, 2.648, .435, '#edd6af')
    c(pisos[-1][0], x, len(pisos)*2.8+.21, .57, 6, .42, .2, pisos[-1][1])
    c('concreto', x, len(pisos)*2.8+.444, .607, 6, .048, .266)


casa(-6, 0, '#286b68', [('enchape', '#bfd9cd'), ('panete', '#f2d993')])
casa(0, 1, '#863c32', [('ladrillo', '#f8eadf'), ('panete', '#aad1dc'), ('bloque', '#fef5eb')])
casa(6, 2, '#253d59', [('panete', '#d98845'), ('ladrillo', '#fcefd6')])
t.ver(sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'muestra')
