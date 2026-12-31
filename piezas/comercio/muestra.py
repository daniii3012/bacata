"""Tres frentes de comercio, tres pisos. blender -b -P piezas/comercio/muestra.py"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from montar import Prueba

t=Prueba('comercio','08-comercio','com_')
c,put=t.caja,t.poner
t.reparto=['universitaria','oficinista','estudiante']
t.gente=[(-4.991,0,1.343,79),(-1.587,0,1.095,43),(4.621,0,1.339,-39)]
t.anden(16,3.991)
t.arbol(6.382,0,2.319,1.369)
t.vista=(0,4.766,19.01,16,21.06,2.41)
t.ojo=(-1.376,1.773,8.553,-5,6.867,1.671)
t.noche=(-.086,2.077,12.141,7,8.981,1.846)
t.cal='#f6d7b8'
names=["local_zapatos","local_telas","pasaje"]
for j,name in enumerate(names):
    x = (j-1)*3.51
    t.pintura = ('#087c83','#a94525','#a23143')[j]
    c('panete',x,1.8,-1.302,3.51,3.6,7.862,'#ffe0ab')
    t.muro('enchape',x,0,0,3.51,3.6,[(x,0,3,3.2 if name=='pasaje' else 3)],'#efd5a4')
    put(name,x,0)
    put('aviso_caja',x,3.141 if name=='pasaje' else 2.933,.047)
    for i in range(2):
        z = 3.6+3.2*i
        c('ladrillo',x,z+1.6,0,3.51,3.2,9.11,'#d3a490')
        c('concreto',x,z+3.11,.082,3.51,.18,.243)
t.ver(sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'muestra')
