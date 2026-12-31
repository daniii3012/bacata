"""Andén de veinte metros y comparación de la silueta a dos distancias."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from montar import Prueba

tag=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'muestra'
t=Prueba('flora','09-arboles','flo_')
t.anden(20,2.6)
t.gente=[(-1.442,0,.913,54)]
t.reparto=['universitaria']
t.vista=(0,9.56,35.6,-11,41,3.37)
t.noche=(0,8.52,35.7,5,37,2.24)
t.ojo=(0,3.04,9.47,9,9.32,1.762)
names=['urapan_1','sietecueros','eucalipto_1']
for i,name in enumerate(names):
    t.poner(name,(i-1)*6.47,0,.036,12*i)
t.ver(tag)
