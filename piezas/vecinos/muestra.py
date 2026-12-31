"""Fila y retratos con el mismo GLB que lee el juego."""
from pathlib import Path
import sys
import json
from math import radians,ceil
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from reparto import PALETA

args=sys.argv[sys.argv.index('--')+1:]
tag=args[0]
todos=list(PALETA)
fila=todos[:3] if tag=='muestra' else todos[:7] if tag=='a' else todos[7:]
retratos=fila[3:] if tag=='a' else fila
w=max(3.91,.869*len(fila))
xs=[(j-(len(fila)-1)/2)*.777 for j in range(len(fila))]
t=dict(archivo='vecinos',suelo=[0,0],piezas=[],cajas=[],ojo=[0,.937,w,0,5.21,1.124],
       noche=[0,.948,w*1.055,-8,5.8,1.246],vecinos=[[k,x,PALETA[k]] for k,x in zip(fila,xs)])


if tag=='c':
    fila='perro_criollo perro_grande perro_chiquito copeton mirla paraguas paraguas_cerrado bolsa maletin coche'.split()
    t['vecinos']=[]
    t['cajas']=[['laja',0,.208,-.425,5,.416,.717,'#9f9582']]
    t['ojo']=[0,.582,5.615,8,5.6,1.238]
    t['noche']=[0,.637,5.91,-15,5.71,1.112]
    for nombre,x,z,f,ang in zip(fila,[-.99,-.243,.476,.652,1.014,-1.74,-1.17,-.412,-.831,1.658],
            [0,0,0,.416,.416,.416,.416,.416,.416,0],
            [.38,.14,.414,-.51,-.542,-.882,-.67,-.721,-.655,.167],
            [52,-32,67,63,-67,17,0,12,14,-23]):
        t['piezas'].append(('vec_'+nombre,x,z,f,ang,'#ffffff','#ffffff',(1,1,1)))


def fotos():
    import bpy
    sys.path.insert(0,str(here.parent/'republicana'))
    from laminas import clear,setup,publish,m
    scene=setup()
    scene.cycles.samples=3
    m.NOTES=here.parents[1]/'docs/encargos/notas/12-vecinos'
    m.NOTES.mkdir(parents=True,exist_ok=True)
    bpy.ops.import_scene.gltf(filepath=str(m.ART/'vecinos.glb'))
    meshes={}
    for o in list(scene.objects):
        if o.type=='MESH' and o.name.startswith('vec_'):
            name=o.name[4:-2]
            if name in fila:
                meshes[o.name[4:]]=o.data
                if tag!='c':
                    m.CLOTHES=PALETA[name]+['#ffffff']
                m.paint(o.data,tag!='c')
    clear()

    def pon(n,x=0,z=0,ang=0,lod='a'):
        ob=m.put(meshes[n+'_'+lod],x,z)
        ob.rotation_euler.z=radians(180+ang)
        return ob

    def tira(label):
        bpy.ops.render.render()
        publish(scene,bpy.data.images['Render Result'],tag+'-'+label)
        clear()

    if tag=='c':
        for label,camera in [('conjunto',(.053,.663,5.863,8,5.6,1.48)),('detalle',(.856,.529,.831,11,4.4,1.166))]:
            m.light(False)
            m.block(0,-.065,80,.13,m.surface('laja','#afa39a'),31,66)
            m.block(0,.208,5,.416,m.surface('laja','#a2937d'),-.425,.717)
            for n,x,z,f,a,*_ in t['piezas']:
                ob=m.put(meshes[n[4:]+'_a'],x,z,f)
                ob.rotation_euler.z=radians(a)
            x,z,ancho,ang,d,h=camera
            m.camera(1250,756,ancho,(x,.51 if label=='detalle' else 0,z),ang,h-z,d)
            tira(label)
        for label,ang in [('frente',0),('giro',45),('silueta',76)]:
            m.light(label=='silueta')
            for j,n in enumerate(fila):
                for k,lod in enumerate('abc' if label=='frente' else 'a'):
                    ob=m.put(meshes[n+'_'+lod],0,0)
                    pts=[v.co for v in ob.data.vertices]
                    scale=.779/max(max(v[l] for v in pts)-min(v[l] for v in pts) for l in range(3))
                    ob.scale=(scale,)*3
                    ob.location.x=(j%5-2)*1.075
                    ob.location.z=(1-j//5)*(3 if label=='frente' else 1)-k
                    ob.rotation_euler.z=radians(ang)
            m.camera(1240,1345 if label=='frente' else 536,5.68,(0,0,.834),rise=1.88)
            scene.camera.data.sensor_fit='HORIZONTAL'
            tira(label)
        return
    for k,ang in [('conjunto',0),('detalle',180),('giro',45),('silueta',-25)]:
        m.light(k=='silueta')
        m.block(0,-.081,80,.16,m.surface('laja','#afa39a'),31,66)
        for n,x in zip(fila,xs):
            pon(n,x,0,ang)
        span=max(2.705,.79*len(fila))
        m.camera(1464,round(1464*2.081/span),span,(0,0,.905),rise=.834)
        tira(k)

    m.light(False)
    for j,lod in enumerate('abc'):
        for n,x in zip(fila,xs):
            pon(n,x,1.927*(1-j),0,lod)
    m.camera(1430,round(1430*5.981/w),w,(0,0,.896))
    scene.camera.data.sensor_fit='HORIZONTAL'
    tira('frente')
    for j,n in enumerate(retratos):
        m.light(False)
        pon(n,ang=-17 if j%2==0 else 12)
        m.camera(650,732,.369,(0,-.025,1.585),0,.017,1.1)
        scene.camera.data.sensor_fit='HORIZONTAL'
        tira(n)


if 'bpy' in sys.modules:
    fotos()
else:
    print(json.dumps(t))
