"""Doce metros de frente y cinco pisos. blender -b -P piezas/ladrillo/muestra.py"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from montar import Prueba

t = Prueba('ladrillo', '04-ladrillo', 'lad_')
t.gente = [(-1.85, 0, 1.569, 76)]
t.anden(28, 2.6)
t.arbol(-7, 0, 2.11, 1.55)
t.vista = (1.5, 9.34, 35.5, 21, 40, 4.38)
t.ojo = (.11, 14.63, 16.41, 20, 11.55, 20.3)
t.noche = (.3, 9.71, 21.8, 9, 11.58, 6.71)
t.pintura = '#39464d'
c, pon = t.caja, t.poner
pon('muro_bajo', -4.979, 0, 1.281)
pon('caseta', 7.421, 0)
pon('reja', 13.921, 0)
pon('reja_portal', 10.621, 0, -.458)
for i in range(5):
    z = 3*i
    holes = []

    def put(n, x, a, w, h):
        holes.append((x, z+a, w, h))
        pon(n, x, z+a)

    if i == 4:
        for x in (-4.5, -1.5):
            pon("escalonado", x, z)
        c("ladrillo", -5.82, z+1.4245, -2.354, .36, 2.849, 6.456)
        c("ladrillo", .121, z+1.4245, 0, .242, 2.849, 8.81)
        put("ventana", 2.101, .821, 1.8, 1.5)
        put("ventana", 4.607, .821, 1.8, 1.5)
        t.muro("ladrillo", 3, z, 0, 6, 2.849, holes)
        c("ladrillo", 5.82, z+1.4245, -.31, .36, 2.849, 8.5)
        c("concreto", 3, z+2.9245, .089, 6, .151, 8.899)
        c("concreto", -3, z+2.9245, -2.459, 6, .151, 6.351)
        continue
    if i == 0:
        put('porteria', -1.611, 0, 3.6, 2.6)
        put('garaje', 3.123, 0, 5, 2.3)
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
for x in (1.5, 4.5):
    pon('remate', x, 15)
pon('chimenea', -5.015, 15, -3.36)
pon('cuarto', 2.394, 15, -3.18)
pon('claraboya', -2.69, 15, -4.42)
pon('ductos', .928, 15, -1.414)
for i in range(5):
    pon('torre_escalera', 7.5, i*2.8, -3.051)
c('concreto', 7.5, 14.076, -2.929, 3.274, .152, 2.471)
t.ver(sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'c')
