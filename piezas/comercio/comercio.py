"""San Victorino, Restrepo y Venecia. blender -b -P piezas/comercio/comercio.py"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from obra import piece,bake
from locales import SHOPS
from vitrina import lightbox
from altos import ALTA
from anden import CALLE

OTROS = dict(aviso_caja=lightbox) | ALTA | CALLE
VANOS = dict(ventana_bodega=(2.4,1.6),ventana_oficina=(1.5,1.5))
PIEZAS = [piece('com_'+n,fn,(3,3.2 if n=='pasaje' else 3)) for n,fn in SHOPS.items()]
PIEZAS += [piece('com_'+n,fn,VANOS.get(n), **({"pared":False,"piso":True} if n in ("perchero","maniqui","maniqui_media","maniqui_pose") else {})) for n,fn in OTROS.items()]

if __name__=='__main__':
    bake('comercio',PIEZAS,lambda n:(12000,1200) if n[4:] in SHOPS else (3000,300),
         columns=5,pitch=(4.1,4.05))
