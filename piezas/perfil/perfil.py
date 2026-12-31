"""blender -b -P piezas/perfil/perfil.py -- perfil"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from montaje import DATOS,revisar
from oficina import FACADE,STREET,piece,bake

parts=[piece('per_'+n,build,pared=False,piso=n=='vestibulo') for n,build in (FACADE|STREET).items()]
if __name__=='__main__':
    key=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'perfil'
    if key=='perfil':
        bake(key,parts,lambda n:(2500,60) if n[4:] in FACADE else (9000,900),pitch=(8,14))
    else:
        from torres import PARTES
        pref=DATOS[key][0]
        parts=[piece(pref+n,fn,pared=False) for n,fn in PARTES[key].items()]
        bake(key,parts,lambda n:(9000,900) if n.endswith('entrada') else (2500,60),columns=3,pitch=(62,172))
        print('Apoyos, cerca y lejos',*revisar(key))
