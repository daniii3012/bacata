"""Tramos propios de los tres lugares. blender -b -P piezas/republicana/centro.py -- fuente"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fachada import bake
from lievano import PALACE
from capitolio import CAPITOL
from teatro import THEATRE

CENTRE = PALACE + CAPITOL + THEATRE


if __name__ == '__main__':
    bake('centro', CENTRE, columns=5, pitch=(26, 27))
