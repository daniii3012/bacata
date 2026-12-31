"""Taller de la casa de barrio. blender -b -P piezas/barrio/barrio.py"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from obra import bake
from vanos_barrio import VANOS
from tienda import CALLE
from terraza import TERRAZA
from ladera import LOMA

PIEZAS = VANOS + CALLE + TERRAZA + LOMA


def limits(name):
    if name.startswith(('bar_ventana', 'bar_reja', 'bar_puerta', 'bar_garaje')):
        return 4000, 350
    return (12000, 1500) if name == 'bar_tienda' else (7500, 1500)


if __name__ == '__main__':
    bake('barrio', PIEZAS, limits)
