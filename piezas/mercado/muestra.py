"""Pasillo de prueba sobre el eje central de la marquesina."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from montar import Prueba

tag=sys.argv[sys.argv.index('--')+1]
t=Prueba('mercado','13-plaza-de-mercado','mer_')
t.reparto=['senora','estudiante']
t.gente=[(-.781,0,-2.512,102),(.579,0,-.774,190)]
t.pintura='#3d665d'
t.cal='#ebcd87'
t.vista=(0,2.003,8.84,-5,5.3,1.473)
t.ojo=(-1.405,1.171,4.34,38,2.223,1.479)
t.noche=(0,1.76,7.631,6,5.1,1.68)
t.suelo=(-.092,0)
t.luces=[]
lados=[['frutas','hierbas','frutas'],['hierbas','frutas','hierbas']]
if tag=='a':
    lados=[['verduras','quesos','artesanias'],['flores','granos','pescado']]
    t.ojo=(1.352,1.13,4.73,-38,2.311,1.66)
    t.gente=[(-.681,0,-.774,115),(.765,0,-2.512,243)]
if tag=='b':
    lados=[['cocina','granos','quesos'],['jugos','frutas','hierbas']]
    t.ojo=(0,.83,2.684,-12,2.433,2.576)
    t.vista=(-.164,1.437,7.133,-6,4,1.612)
    t.gente=[(-.763,0,-2.73,93),(.737,0,-3.115,251)]
    t.poner('mesa_larga')
    for j,n in enumerate(('ajiaco','bandeja','caldo','lechona')):
        x=(-.903,-.366,.366,.903)[j]
        t.poner('plato_'+n,x,.801,.077)
        t.poner('butaca',x,0,-.648,0,('#aa3a2b','#4d867a')[j%2])
    t.luces.append((0,2.87,0))
anchos={'hierbas':1.5,'granos':1.5,'quesos':1.5}
for s,lado in zip((-1,1),lados):
    inicio=-1.017 if tag=='b' else 1.5
    for j,n in enumerate(lado):
        ancho=anchos.get(n,3)
        f=inicio-ancho/2
        t.poner(n,s*1.2,0,f,-s*90,['#406451','#83372a','#365661'][j])
        t.luces.append((s*1.932,2.081,f))
        inicio-=ancho
    for i in range(4):
        t.caja('hierro',s*5.938,2.51,3.04-i*3,.11,5.02,.112,'#354945')
    t.caja('panete',s*6,2.105,3,.127,4.21,12,'#ddc498')
    t.caja('hierro',s*5.903,4.988,3,.21,.235,12,'#455344')
for j in range(4):
    t.poner('techo',0,5,3-j*3)
for s in (-1,1):
    t.caja('panete',s*3.687,2.421,-8.942,4.68,4.842,.168,'#decaab')
for i in range(4):
    for j in range(4):
        t.caja('enchape',(i-1.5)*3,-.043,3-j*3,2.998,.086,2.998,'#afaa96')
if tag=='c':
    # Recorte de los primeros 15 m de la nave de entrada del Restrepo.
    from montaje import replanteo
    t.piezas,t.cajas,t.luces=[],[],[]
    t.suelo=(-.131,0)
    t.gente=[(-.743,0,-2.183,91),(.838,0,-4.97,261)]
    obra=replanteo('restrepo')
    for n,x,f,z,a in obra['piezas']:
        if abs(x)>6 or f< -16 or n in ('mer_piso','mer_techo') and f<=-16:
            continue
        if n=='mer_altar':
            continue
        t.poner(n[4:],x,z,7+f,a,'#355d53','#e2c692')
        if n[4:] in ('frutas','verduras','artesanias','flores','cocina','pescado'):
            t.luces.append((x*1.61,2.081,7+f))
    for s in (-1,1):
        for j in range(5):
            t.poner('muro',s*6,0,4.5-3*j,s*90)
        t.poner('muro',s*4.5,0,-9,180)
    t.poner('portada',0,0,-9.388,180)
    t.poner('altar',4.5,1.122,-8.653)
    t.poner('persiana',-4.427,0,-8.574)
    t.luces.append((4.54,2.441,-7.939))
    t.vista=(0,1.936,8.231,-4,5.57,1.571)
    t.ojo=(-1.414,1.144,4.63,41,2.411,1.596)
    t.noche=(0,1.84,7.18,2,4.971,1.684)
t.ver(tag)
