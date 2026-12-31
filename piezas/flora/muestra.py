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
if tag=='a':
    names=['caucho','chicala','falso_pimiento']
    t.vista=(0,4.383,22.5,12,23.16,2.82)
    t.noche=(0,4.355,22,7,22,1.72)
    t.ojo=(.364,2.671,10.28,-21,8.45,1.628)
if tag=='b':
    names=['pino','palma_cera','sauce']
    t.vista=(0,8.58,31.77,-5,30.64,3.548)
    t.ojo=(0,7.726,29.114,11,27.383,1.811)
if tag=='c':
    names=['cerezo','sietecueros','palma_yuca']
    for i,key in enumerate(['frailejon_3','frailejon_2','frailejon_1','helecho','novio','agapanto','hortensia','seto']):
        t.poner(key,(i-3.5)*1.071,0,1.39)
    t.gente=[(-1.995,0,2.163,79)]
    t.vista=(0,2.33,18.721,-4,19.56,2.11)
    t.ojo=(1.81,.835,4.374,7,4.229,1.348)
    t.noche=(.194,1.351,14.922,8,13.014,1.682)
for i,name in enumerate(names):
    t.poner(name,(i-1)*6.47,0,.036,12*i)
t.ver(tag)
