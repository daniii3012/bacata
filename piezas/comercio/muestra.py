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
t.ojo=(-1.154,2.142,10.672,-13,8.272,1.683)
t.noche=(.03,2.951,13.982,13,10.716,1.975)
t.cal='#f6d7b8'
names=["local_ropa","panaderia","local_zapatos"]
for j,name in enumerate(names):
    x = (j-1)*3.51
    t.pintura = ('#087c83','#a94525','#a23143')[j]
    c('panete',x,1.8,-1.302,3.51,3.6,7.862,'#ffe0ab')
    t.muro('enchape',x,0,0,3.51,3.6,[(x,0,3,3.2 if name=='pasaje' else 3)],'#efd5a4')
    put(name,x,0)
    put('aviso_caja',x,3.141 if name=='pasaje' else 2.933,.047)
    for i in range(2):
        z = 3.6+3.2*i
        c('ladrillo',x,z+1.6,-.649,3.51,3.2,8.461,'#d3a490')
        if j==2:
            c('ladrillo',x,z+1.6,0,3.51,3.2,.649,'#cc967b')
            put('vidrio_espejo',x,z,.023)
            continue
        warehouse = ((i+j)%2==0)
        w,h,key = (2.4,1.6,'ventana_bodega') if warehouse else (1.5,1.5,'ventana_oficina')
        t.muro('ladrillo',x,z,0,3.51,3.2,[(x,z+.941,w,h)],'#cf9f82',.649)
        put(key,x,z+.941)
        put('losa',x,z+2.944,escala=(1.17,1,1))
        if not warehouse:
            put('aire',x+1.206,z+.614)
put('toldo',3.51,2.239)
put('maniqui',-4.262,0,1.452,18,'#d83944')
put('maniqui_media',-3.539,0,1.357,-12,'#ebae24')
put('perchero',-2.196,0,1.836,-13,'#279b92')
put('aviso_bandera',-1.74,2.616)
put('aviso_bandera',5.057,2.807)
put('aviso_neon',.213,2.083,.149)
t.gente=[(-5.061,0,2.014,94),(-.947,0,1.487,12),(3.931,0,1.277,-26)]
# Sale de la esquina hacia la acera de enfrente.
c('hierro',-5.162,3.271,6.129,.082,6.542,.082)
put('pasacalle',-5.162,4.986,3.071,-90)
t.vista=(-.47,4.766,19.697,-22,21.46,2.431)
if 'poses' in sys.argv:
    put('maniqui_pose',-5.043,0,1.538,11,'#367787')
    t.gente=t.gente[1:]
    t.ojo=(-4.28,1.031,3.64,3,4.487,1.266)
    t.noche=(-4.031,1.45,6.012,4,5.226,1.61)
    t.vista=(-3.5,1.631,6.528,-17,7.33,1.52)
t.ver(sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'c')
