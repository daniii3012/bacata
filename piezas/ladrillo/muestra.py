"""Doce metros de frente y cinco pisos. blender -b -P piezas/ladrillo/muestra.py"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from montar import Prueba

t = Prueba('ladrillo', '04-ladrillo', 'lad_')
t.gente = [(-1.85, 0, 1.569, 76)]
t.anden(18, 2.6)
t.arbol(-7, 0, 2.11, 1.55)
t.vista = (-.7, 7.85, 31.5, 19, 33, 3.42)
t.ojo = (3.63, 6.39, 10, 35, 8.32, 3.1)
t.noche = (.113, 6.5, 18, 9, 11.6, 2.01)
t.pintura = '#39464d'
c, pon = t.caja, t.poner
for i in range(5):
    z = 3*i
    holes = []

    def put(n, x, a, w, h):
        holes.append((x, z+a, w, h))
        pon(n, x, z+a)

    if i == 0:
        put('ventanal', -3.185, .061, 3, 2.2)
        put('ventana', 2.731, .89, 1.8, 1.5)
    else:
        if i in (2, 4):
            for u in (-4.5, -1.5):
                put('ventana_corrida', u, .84, 3, 1.4)
            pon('jardinera', -1.5, z+.436)
            put('ventana_bano', 1.09, 1.573, .6, .6)
        else:
            put('ventana', -4.44, .774, 1.8, 1.5)
            put('ventanal', -.43, .06, 3, 2.2)
            pon('balcon' if i == 1 else 'balcon_hierro', -.43, .02+z)
        holes.append((3.024, z, 1.5, 2.849))
        for a in (0, 1.5):
            pon('celosia', 3.024, z+a)
        holes.append((5.25, z+.768, 1.5, 1.5))
        pon('ventana_esquina', 6, z+.768)
    t.muro('ladrillo', 0, z, 0, 12, 2.849, holes)
    c('ladrillo', -5.82, z+1.4245, -.31, .36, 2.849, 8.5)
    c('ladrillo', 5.82, z+1.4245, -1.5, .36, 2.849, 7.31)
    for lo, hi in ([(0, .768), (2.268, 2.849)] if i else [(0, 2.849)]):
        c('ladrillo', 5.82, z+(lo+hi)/2, -.31, .36, hi-lo, 1.19)
    c('concreto', 0, z+2.9245, -.199, 12, .151, 8.611, '#eddbbc')
    for x in (-4.5, -1.5, 1.5, 4.5):
        pon('losa', x, z+3)
c('ladrillo', 0, 15.37, .004, 12, .74, .27)
c('concreto', 0, 15.76, .05, 12, .06, .34)
t.ver(sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'a')
