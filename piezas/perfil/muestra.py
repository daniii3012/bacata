"""Pruebas con los módulos repetidos y con las sencillas a 300 m."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from montar import Prueba

tag=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'muestra'
t=Prueba('perfil','11-perfil','per_')
t.reparto=['oficinista','universitaria']
t.gente=[(-1.714,0,2.440,15),(2.873,0,1.617,72)]
t.vista=(0,12.84,54,27,65,5.41)
t.ojo=(0,2.973,11.631,13,9.58,1.736)
t.noche=(0,11.773,51,8,52,1.831)
t.lejos=(0,13.6,53,-17,300,2)
t.anden(30,5)
t.poner('vestibulo')
for side in range(4):
    for i in range(8):
        for j in range(6):
            if side==0 and i<2 and j in (2,3):
                continue
            x=(j-2.5)*3
            u,f=[(x,0),(9,-9-x),(-x,-18),(-9,-9+x)][side]
            key='franja' if side%2 or i<2 else 'reticula'
            t.poner(key,u,3.4*i,f,side*90)
t.caja('concreto',0,27.107,0,18,.186,18)
t.ver(tag)
