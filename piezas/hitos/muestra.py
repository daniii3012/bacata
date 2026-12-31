"""Láminas por lugar. blender -b -P piezas/hitos/muestra.py -- muestra catedral"""
from pathlib import Path
import sys, json
sys.path.insert(0, str(Path(__file__).resolve().parent))
from montar import Prueba
import montaje

args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['muestra','catedral']
tag = args[0].removeprefix('ajuste-')
name = tag if tag != 'muestra' else 'catedral'
# Ancho de lámina, cota de encuadre, distancia, eje de la puerta, salida, detalle y cota de la plaza.
views = {
    'lourdes':(89,21.47,127,0,.488,15.529,0),
    'justicia':(147,15,204,0,-7.813,19,0),
    'torres':(191,46,207,-37,-10.42,16.159,0),
    'santamaria':(98,9.7,124,0,0,13.06,0),
    'monserrate':(76,14.6,112,0,-6.7,13.71,0),
    'carmen':(94,23,142,0,.639,12.868,0),
    'muestra':(25,6.83,36,-5,0,15.61,0),
    'catedral':(107,26,133,-5,0,13.6,0),
}
width,mid,dist,x,f,detail,z = views[tag]
rows = list(getattr(montaje,name)())
if tag=='muestra':
    rows = rows[:1]
t = Prueba(name, '06-hitos', rows[0][0][:4])
data = (Path(__file__).resolve().parents[2]/'public/arte/piezas'/(name+'.glb')).read_bytes()
doc = json.loads(data[20:20+int.from_bytes(data[12:16],'little')])
counts = {m['name']:doc['accessors'][m['primitives'][0]['indices']]['count']//3 for m in doc['meshes']}
near,far = [sum(counts[row[0]+suffix] for row in rows) for suffix in ('_a','_b')]
assert far<60000 and all(n <= (8000 if k.endswith('_a') else 1200) for k,n in counts.items())
t.coste = [len(rows),near,far]
for key,u,v,h,angle in rows:
    t.poner(key[4:],u,h,v,angle,pintura='#403728',cal='#ffffff' if name=='monserrate' else '#fffaf0')
cx = x if tag=='muestra' else 0
t.suelo = (z,0)
t.gente = [(x+1.025,z,f+2.156,32)]
t.vista = (cx,mid,width,27,dist,mid*.94)
t.ojo = (x,z+detail*.228,detail,13,detail*.98+f,z+1.72)
t.noche = (cx,mid,width*1.19,5,dist,mid*.267)
if name=="monserrate":
    t.gente = [(1.3,3.06,-6.721,28)]
    t.ojo = (0,6.6,17,8,10.5,1.81)
if name=="santamaria":
    t.vista = (0,9.7,111,21,156,64)
    t.noche = (0,10,96,0,118,6)
if name=="torres":
    t.ojo = (-37,4.85,19.292,1,8.776,1.76)
    if args[0].startswith('ajuste-'):
        t.ojo = (-37,6.43,11.32,12,9.273,4.911)
    t.vista = (0,38,237,-15,273,172)
    t.noche = (0,43,182,6,161,17)
if name=="justicia":
    t.gente = [(1.184,1.2,-4.91,34)]
    t.ojo = (0,4.8,18.37,2,11.92,1.83)
    t.noche = (0,16,157,1,165,8)
if name=="lourdes":
    t.vista = (0,23.2,111,27,148,22)
t.ver(args[0])
