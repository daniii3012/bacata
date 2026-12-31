"""blender -b --factory-startup -P piezas/mercado/mercado.py"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plaza import PUESTOS,EDIFICIO,piece,bake


from cosecha import MAS
from comedor import COMEDOR
from nave import NAVE
EDIFICIO.update(NAVE)
PUESTOS.update(MAS|COMEDOR)

if __name__=='__main__':
    modelos=[piece('mer_'+n,fn,pared=False,piso=True) for n,fn in (PUESTOS|EDIFICIO).items()]
    bake('mercado',modelos,lambda k:(5000,400) if k[4:] in EDIFICIO else (12000,1200),
         columns=4,pitch=(14,9))
