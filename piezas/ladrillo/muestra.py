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
t.ojo = (-.46, 4.631, 10.24, -17, 8.32, 2.16)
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
        x = -.748 if i%2 else .748
        put('ventanal', x, .06, 3, 2.2)
        pon('balcon', x, .02+z)
        for u in (-4.287, 4.287):
            put('ventana', u, .799, 1.8, 1.5)
    t.muro('ladrillo', 0, z, 0, 12, 2.851, holes)
    for s in (-1, 1):
        c('ladrillo', s*5.82, z+1.4255, -.311, .36, 2.851, 8.5)
    c('concreto', 0, z+2.9255, .061, 12, .149, 8.9, '#eddbbc')
c('ladrillo', 0, 15.37, .004, 12, .74, .27)
c('concreto', 0, 15.76, .05, 12, .06, .34)
t.ver(sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'muestra')
