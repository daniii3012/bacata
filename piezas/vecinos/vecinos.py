"""blender -b --factory-startup -P piezas/vecinos/vecinos.py"""
from pathlib import Path
import sys
import bpy
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'gente'),str(HERE.parent)]
from archivo import guardar,fuente
from costura import g,GENTE,perfil
from reparto import PALETA


def cocer(p,lod,animal=False):
    # Los botones, cejas y adornos muy pequeños no llegan a la vista de calle lejana.
    todo=p.partes
    umbral,objetivo={'a':(0,8380),'b':(109,1530),'c':(200,477)}[lod]
    if animal:
        umbral,objetivo={'a':(0,2870),'b':(200,462),'c':(1000,144)}[lod]
    p.partes=[f for f in todo if f[4]>=umbral]
    k=objetivo/sum(f[4] for f in p.partes)
    if lod=='c' and p.nombre in ('ejecutiva','roquero'):
        # Conservar la caída del pelo, que se lee aun desde la otra acera.
        p.partes=[(ob,pr,h,c,2220 if pr==g.PELO and n==950 else n,m,fn)
                  for ob,pr,h,c,n,m,fn in p.partes]
    xyz,norm,uv,c0,c1,bones,ind=p.cocer(min(k,1))
    p.partes=todo
    if animal:
        # La malla de un animal no usa el paso ni los tintes de una persona.
        xyz[:,(0,2)]*=-1
        xyz[:,1]-=xyz[:,1].min()
        xyz*=p.alto/xyz[:,1].max() if hasattr(p,'alto') else p.largo/np.ptp(xyz[:,2])
        c1[:,3]=255
    else:
        xyz=perfil(p,xyz)
    # Mantener la silueta de peinados y sombreros dentro del gálibo sin escalar las piernas.
    z=xyz[:,1]
    if z.max()>1.749:
        z-=np.clip((z-1.636)/(z.max()-1.636),0,1)*(z.max()-1.749)
    tri=ind.reshape(-1,3)
    a,b,c=xyz[tri].transpose(1,0,2)
    faces=np.cross(b-a,c-a)
    ok=np.linalg.norm(faces,axis=1)>1.e-10
    # Al reducir un rizo muy fino puede colapsar en dos triángulos opuestos.
    _,coord=np.unique((xyz*1e6).round().astype('i'),axis=0,return_inverse=True)
    _,ix,count=np.unique(np.sort(coord.ravel()[tri],axis=1),axis=0,return_inverse=True,return_counts=True)
    ok &= count[ix.ravel()]==1
    faces,tri=faces[ok],tri[ok]
    n=np.zeros_like(xyz)
    for i in range(3):
        np.add.at(n,tri[:,i],faces/np.linalg.norm(faces,axis=1)[:,None])
    length=np.linalg.norm(n,axis=1)
    n[length<1.e-12]=norm[length<1.e-12,:3]/127
    n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1.e-12)
    norm[:,:3]=(n*127).round().astype('i1')
    assert len(tri)<={'a':13500,'b':2300,'c':750}[lod]
    # Un pliegue casi cerrado no comparte normal con su reverso.
    malas=(np.sum(norm[tri,:3].astype('f'),1)*faces).sum(1)<=0
    if malas.any():
        otros=tri[malas].ravel()
        tri[malas]=np.arange(len(otros)).reshape(-1,3)+len(xyz)
        xyz,norm,uv,c0,c1,bones=[np.concatenate([a,a[otros]]) for a in (xyz,norm,uv,c0,c1,bones)]
        f=faces[malas]
        norm[-len(otros):,:3]=(f/np.linalg.norm(f,axis=1)[:,None]*127).round().repeat(3,axis=0)
    keep,index=np.unique(tri.ravel(),return_inverse=True)
    return xyz[keep],norm[keep],uv[keep],c0[keep],c1[keep],None if animal else bones[keep],index.ravel()


def reparto():
    partes={}
    for fn in GENTE:
        p=g.Persona(fn.__name__)
        fn(p)
        for lod in 'abc':
            key='vec_'+p.nombre+'_'+lod
            partes[key]=cocer(p,lod)
            h=np.ptp(partes[key][0][:,1])
            print(key,len(partes[key][-1])//3,round(float(h),4),flush=True)
        for ob,*_ in p.partes:
            bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.orphans_purge(do_recursive=True)
    return partes


if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    from companeros import sueltos
    piezas={}
    for nombre,datos in sueltos(cocer):
        tri=len(datos[-1])//3
        limites=(3000,500,150) if nombre.startswith(('vec_perro','vec_copeton','vec_mirla')) else (13500,2300,750)
        print(nombre,tri,flush=True)
        assert tri<=limites['abc'.index(nombre[-1])]
        piezas[nombre]=datos
    piezas={**reparto(),**piezas}
    guardar(piezas)
    fuente(piezas,PALETA)
