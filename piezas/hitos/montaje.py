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


if __name__ == '__main__':
    print(json.dumps({k:list(fn()) for k,fn in SITES.items()}))
