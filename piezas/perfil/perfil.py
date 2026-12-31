"""blender -b -P piezas/perfil/perfil.py -- perfil"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from oficina import FACADE,STREET,piece,bake

parts=[piece('per_'+n,build,pared=False,piso=n=='vestibulo') for n,build in (FACADE|STREET).items()]
if __name__=='__main__':
    bake('perfil',parts,lambda n:(2500,60) if n[4:] in FACADE else (9000,900),pitch=(8,14))
