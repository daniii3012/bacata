"""Origen en el centro del frente, a nivel del acceso. Metros y grados.
Cada fila da la pieza, X hacia la derecha, salida hacia la plaza, altura y giro.
python3 piezas/hitos/montaje.py escribe los siete replanteos según el avance.
"""
from math import cos, sin, radians, pi
import json

SITES = {}


def lugar(nombre):
    def registrar(fn):
        SITES[nombre] = fn
        return fn
    return registrar


@lugar('catedral-primada')
def catedral():
    yield 'cat_portada', -5, 0, 0, 0
    yield 'cat_nave', -5, 0, 0, 0
    for x in (-14.5,4.5):
        yield 'cat_lateral',x,0,0,0
    for j in range(4):
        yield 'cat_alto',-5+6.5*(j-1.5),0,14,0
    for j in range(8):
        yield 'cat_santo',-5+(j-3.5)*3.25,.261,25,0
    yield 'cat_fronton',-5,.632,27,0
    for x in (-22.5,12.5):
        yield 'cat_torre',x,.493,0,0
        for i in range(4):
            a = radians(i*90)
            yield 'cat_campana',x+4.327*sin(a),-4.007+4.327*cos(a),30,i*90
        yield 'cat_reloj',x,-.053,41,0
        yield 'cat_cupula',x,-.053,48,0
    yield 'cat_sagrario',22,0,0,0
    for s in (-1,1):
        for j in range(8):
            yield 'cat_costado',s*27,-7.75*(j+.5),0,s*90
    for j in range(6):
        yield 'cat_testero',9*(2.5-j),-62,0,180
    yield 'cat_crucero',-5,-31,25,0


if __name__ == '__main__':
    print(json.dumps({k:list(fn()) for k,fn in SITES.items()}))
