"""Edificios y conjuntos de ladrillo. blender -b -P piezas/ladrillo/ladrillo.py"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from obra import bake
from frentes import FRENTE

from accesos import BAJOS

from cubierta import ALTOS

PIEZAS = FRENTE + BAJOS + ALTOS

if __name__ == '__main__':
    bake('ladrillo', PIEZAS, lambda n: (3500, 300) if n.startswith('lad_ventan') else (7500, 1500),
         columns=4, pitch=(5.7, 5))
