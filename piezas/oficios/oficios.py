"""La calle bogotana. blender -b -P piezas/oficios/oficios.py"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from puesto import piece, bake
from carros import CARROS

from puestos import PUESTOS
from cargas import CARGAS
TODO = CARROS | PUESTOS | CARGAS
SUELTOS = {'silla','mesa','sombrilla','sombrilla_cerrada','guacales','basura','bultos'}

if __name__=='__main__':
    bake('oficios',[piece('ofi_'+name,fn,pared=False,piso=True) for name,fn in TODO.items()],
         lambda n:(2000,200) if n[4:] in SUELTOS else (9000,900), pitch=(3.54,3.52))
