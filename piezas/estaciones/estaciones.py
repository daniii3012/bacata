"""blender -b -P piezas/estaciones/estaciones.py"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from obra import piece,bake
from bus import BUS

from portal import PORTAL

from metro import METRO

from cable import CABLE

PARTS=BUS | PORTAL | METRO | CABLE

if __name__=='__main__':
    bake('estaciones',[piece('est_'+key,fn,pared=False,piso=False) for key,fn in PARTS.items()],
         lambda name:(7500,700),columns=4,pitch=(37,25))
