"""Los tres niveles comparten archivo. Solo las personas llevan pesos de animación."""
import json
import struct
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector

HERE=Path(__file__).resolve().parent
GLB=HERE.parents[1]/'public/arte/piezas/vecinos.glb'


def guardar(partes):
    vistas,accesos,mallas,nodos=[],[],[],[]
    blob=bytearray()

    def guardar_canal(a,tipo,norma=False):
        vista=dict(buffer=0,byteOffset=len(blob),byteLength=a.nbytes,target=34962 if a.ndim>1 else 34963)
        if a.ndim>1:
            vista.update(byteStride=a.itemsize*a.shape[1])
        blob.extend(a.tobytes())
        blob.extend(bytes(-len(blob)%4))
        ref=dict(bufferView=len(vistas),componentType={'f4':5126,'i1':5120,'u1':5121,'u2':5123}[a.dtype.str[1:]],
                 count=len(a),type=tipo)
        if norma:
            ref.update(normalized=True)
        if tipo=='VEC3' and a.dtype==np.float32:
            ref.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        vistas.append(vista)
        accesos.append(ref)
        return len(accesos)-1

    for key,(pos,nor,uv,c0,c1,h,ix) in partes.items():
        assert len(pos)<65536 and ix.max()<len(pos)
        attrs=dict(POSITION=guardar_canal(pos,'VEC3'),NORMAL=guardar_canal(nor,'VEC3',True),
                   TEXCOORD_0=guardar_canal(uv,'VEC2'),COLOR_0=guardar_canal(c0,'VEC4',True),
                   COLOR_1=guardar_canal(c1,'VEC4',True))
        if h is not None:
            attrs['_HUESO']=guardar_canal(h,'VEC4',True)
        nodos.append(dict(name=key,mesh=len(mallas)))
        mallas.append(dict(name=key,primitives=[dict(attributes=attrs,indices=guardar_canal(ix.astype('u2'),'SCALAR'))]))
    ext=['KHR_mesh_quantization']
    doc=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(nodos))))],
             extensionsUsed=ext,extensionsRequired=ext,nodes=nodos,meshes=mallas,accessors=accesos,
             bufferViews=vistas,buffers=[dict(byteLength=len(blob))])
    data=json.dumps(doc,separators=(',',':')).encode()
    data+=b' '*(-len(data)%4)
    pack=struct.pack
    whole=pack('<4sII',b'glTF',2,28+len(data)+len(blob))+pack('<I4s',len(data),b'JSON')+data+pack('<I4s',len(blob),b'BIN\0')+blob
    print(len(whole),'bytes',flush=True)
    assert len(whole)<=5000000
    GLB.write_bytes(whole)


def fuente(partes,paletas):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.unit_settings.system='METRIC'
    scene.render.filepath='//'
    for screen in bpy.data.screens:
        for area in screen.areas:
            for sp in area.spaces:
                if sp.type=='FILE_BROWSER' and sp.params:
                    sp.params.directory=b' '*768
                    sp.params.directory=b'//'
    filas={}
    for key,(pos,nor,uv,c0,c1,h,ix) in partes.items():
        nombre,lod=key.rsplit('_',1)
        if nombre not in filas:
            grupo=bpy.data.collections.new(nombre)
            scene.collection.children.link(grupo)
            filas[nombre]=grupo,len(filas)
        grupo,i=filas[nombre]
        m=bpy.data.meshes.new(key)
        m.from_pydata(np.stack((pos[:,0],-pos[:,2],pos[:,1]),1).tolist(),[],ix.reshape(-1,3).tolist())
        m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),bool))
        vi=np.empty(len(m.loops),np.int32)
        m.loops.foreach_get('vertex_index',vi)
        m.uv_layers.new(name='uv').data.foreach_set('uv',uv[vi].ravel())
        for label,a in [('datos',c0),('prenda',c1)]:
            m.color_attributes.new(label,'FLOAT_COLOR','POINT').data.foreach_set('color',a.astype('f').ravel()/255)
        rgb=(c1[:,:3]/255)**2.2
        if h is not None:
            for col,k in enumerate(('clase','lado','proximal','distal')):
                m.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',h[:,col].astype('f')/127)
            tonos=paletas[nombre[4:]]+['#ffffff']
            rgb*=np.array([[int(t[j:j+2],16)/255 for j in (1,3,5)] for t in tonos])[c1[:,3]]**2.2
        m.color_attributes.new('Vista','FLOAT_COLOR','POINT').data.foreach_set('color',
                np.column_stack([rgb,np.ones(len(pos))]).astype('f').ravel())
        m.color_attributes.active_color_index=2
        ob=bpy.data.objects.new(key,m)
        grupo.objects.link(ob)
        ob.location=((i%8-3.5)*1.42,'abc'.index(lod)*2.8,-(i//8)*2.1)
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active
            v.overlay.show_overlays=False
            v.shading.color_type='VERTEX'
            v.shading.show_cavity=True
            v.region_3d.view_rotation=Vector((.14,-1,-.14)).to_track_quat('-Z','Y')
            v.region_3d.view_location=(min(0,(len(filas)-8)*.71),2.8,.83-((len(filas)-1)//8)*1.05)
            v.region_3d.view_distance=min(13,5+len(filas))
            v.region_3d.view_perspective='ORTHO'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'vecinos.blend'),compress=True)
