"""Casas pareadas. Los paños inclinados de teja son del soporte de prueba."""
from pathlib import Path
from math import radians, tan, cos
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from montar import Prueba

t = Prueba('inglesa', '05-casa-inglesa', 'ing_')
c, put = t.caja, t.poner
t.panos = []
t.anden(22,4.83)
t.arbol(8.964,0,3.08,1.32)
t.gente = [(-1.534,0,3.346,49)]
t.vista = (-.057,4.46,21.5,14,28,1.71)
t.ojo = (-.637,2.324,7.312,18,6.182,1.66)
t.noche = (0,4.698,19.812,3,11.319,2.092)
a = radians(50)
for s in (-1, 1):
    t.pintura, t.cal = ('#422c29','#fff0cc') if s<0 else ('#203b3b','#ffedd6')
    x, y = s*5.5, s*1.5
    color = '#bd907e' if s<0 else '#d7a794'
    holes = []
    for i in range(2):
        z = 3.1*i
        if not i:
            put('puerta',y,0)
            holes.append((y,0,1.1,2.4))
            put('porche',y,0)
            if s>0:
                put('garaje',x,0)
                holes.append((x,0,2.6,2.3))
            else:
                put('mirador',x,0)
        elif s<0:
            put('ventana_triple',y,z+.866)
            holes.append((y,z+.866,2.4,1.5))
            put('mirador',x,z)
        else:
            put('ventana_redonda',y,z+1.266,.071)
            put('ventana',x,z+.861)
            holes.append((x,z+.861,1.2,1.5))
            for j in (-1,1):
                put('entramado' if j<0 else 'entramado_aspa',x+1.62*j,z,.012)
    t.muro('ladrillo',s*4,0,0,8,6.2,holes,color)
    c('ladrillo',s*7.86,3.1,-.31,.28,6.2,7.787,color)
    put('hastial',x,6.2)
    for k in (-1,1):
        t.panos.append((x+1.28*k,6.2+1.22*tan(a),-3.772,2.592/cos(a),.126,8.133,50*k,0))
        t.panos.append((y,6.2+1.22*tan(a),-2.518+1.28*k,3.03,.126,2.593/cos(a),0,50*k))
t.ver(sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'muestra')
