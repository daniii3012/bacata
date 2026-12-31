"""blender -b -P piezas/hitos/hitos.py -- catedral"""
import sys
from pathlib import Path
from importlib import import_module
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sitio import construir

if __name__ == '__main__':
    construir(import_module(sys.argv[sys.argv.index('--')+1]))
