"""Cinco puestos y tres personas en la esquina. Los apoyos quedan fuera del archivo del juego."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from montar import Prueba

t = Prueba('oficios','07-oficios','ofi_')
c,put = t.caja,t.poner
t.reparto = ['universitaria','senora','estudiante']
t.gente = [(-2.48,0,-.695,159),(.276,0,-.941,193),(2.068,0,-.673,139)]
t.vista = (0,1.334,10.578,13,10.106,2.078)
t.ojo = (.361,1.236,5.976,16,4.173,1.664)
t.noche = (1.351,1.058,4.369,21,3.76,1.749)
for i in range(14):
    for j in range(7):
        c('laja',i-6.5,-.097,3.526-j,.992,.194,.993,'#d2c5b5')
for x in (-6,6):
    c('ladrillo',x,2.8,-3.286,7,5.6,5,'#c9a796')
    c('laja',x,.45,-3.201,7,.9,5)
t.arbol(-5.11,0,-1.398,.918)
put('tintos',-1.71,.006,.079,14)
put('frutas',0,0,0,-3)
put('arepas',1.95,0,0,-9)
put('tintos',3.547,0,-.486,-49)
put('arepas',-3.512,0,-.46,51)
t.ver(sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'muestra')
