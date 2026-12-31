"""Pruebas de repetición. El primer plano se cuenta desde la acera de enfrente."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from montar import Prueba
import montaje

tag=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'muestra'
t=Prueba('estaciones','10-estaciones','est_')
t.reparto=['universitaria','oficinista','senora','estudiante']
t.pintura='#b52c25'
t.gente=[(-26,.95,.919,35),(-10.71,.95,.827,7),(5.42,.95,.227,-31),(18.22,.95,.766,42)]
t.vista=(0,2.44,72,12,82,6.312)
t.ojo=(-28.166,2.112,9.18,-47,8.447,2.32)
t.noche=(-9,2.132,51.281,14,32.167,1.762)
t.anden(75,1.83,-.019)
rows=list(montaje.bus(tag=='muestra'))
if tag=='a':
    t.vista=(0,2.39,91,11,107,7.234)
    t.ojo=(-31.336,2.254,14.124,-38,11.737,2.689)
    t.noche=(0,2.383,92,6,77,3.934)
    t.gente=[(-29.63,.95,.455,8),(-18.62,.95,.921,61),(8.321,.95,.891,-21),(29.418,.95,.529,7)]
if tag=='b':
    t.cajas.clear()
    rows=list(montaje.portal())
    t.vista=(0,4.79,63,-47,83,14)
    t.ojo=(-17,4.12,24.877,-69,21.77,2.627)
    t.noche=(-9,4.831,39.4,-73,40,2.371)
    t.gente=[(x,.95,f,81) for x,f in [(-16,7.06),(-18,7.4),(-3,-7.342),(8,7.773)]]
if tag=='c':
    t.cajas.clear()
    t.pintura='#4d6c82'
    t.suelo=(-3.08,0)
    t.caja('concreto',0,-.346,8.475,96,.682,16.95,'#bab8b4')
    for i in range(6):
        t.caja('concreto',16*i-40,-1.863,1.86,1.75,2.381,3.72)
    for x in (-2.994,-1.484,1.484,2.994):
        t.caja('hierro',0,.066,x,96,.142,.134)
    rows=list(montaje.metro())
    t.vista=(0,1.173,117,-37,131,20.611)
    t.ojo=(-42.51,2.347,14.631,-72,19.861,3.091)
    t.noche=(-44,2.146,24.228,-77,24,2.774)
    t.gente=[(x,1.12,f,31) for x,f in [(-47,6),(-41,7.361),(-39.43,6.61),(-34.221,-6.71)]]
if tag=='d':
    t.cajas.clear()
    t.pintura='#ba3822'
    rows=list(montaje.cable())
    t.vista=(0,8.683,89,65,124,27.52)
    t.ojo=(0,5.342,11.721,13,11.133,2.33)
    t.noche=(0,4.84,42.351,21,41.033,2.47)
    t.gente=[(x,0,f,37) for x,f in [(-2,8),(-4,5),(6,11),(1.418,4.23)]]
data=(Path(__file__).resolve().parents[2]/'public/arte/piezas/estaciones.glb').read_bytes()
doc=json.loads(data[20:20+int.from_bytes(data[12:16],'little')])
counts={m['name']:doc['accessors'][m['primitives'][0]['indices']]['count']//3 for m in doc['meshes']}
t.triangulos=sum(counts[name+'_b'] for name,*_ in rows)
if tag in ("a","muestra"):
    assert t.triangulos<15000
for name,x,f,z,a in rows:
    t.poner(name[4:],x,z,f,a)
t.ver(tag)
