"""Replanteo desde el centro del borde a la calle. Coordenadas (clave, x, salida, z, giro).
La planta ocupa [-ancho/2, ancho/2] y [-fondo, 0]. Para centrarla en la ficha
sumar fondo/2 a la salida antes de aplicar el giro del lugar. Todo en metros y grados.
"""
from pathlib import Path
from itertools import combinations
import json

# Ancho de predio, fondo, naves de 12, fondo cubierto, pórtico frontal, giro.
PLANTAS={'restrepo':(90,70,7,63,1,14),'la-perseverancia':(48,38,4,30,2,20)}
MEZCLAS=[
    ('frutas','hierbas granos','artesanias'),
    ('flores','pescado','verduras'),
    ('quesos granos','cocina','mesa_larga'),
    ('carnes','jugos','hierbas quesos'),
    ('frutas','verduras','persiana')]
PLATOS=('ajiaco','bandeja','caldo','lechona')


def replanteo(lugar):
    w,d,n,prof,inicio,giro=PLANTAS[lugar]
    mitad=n*6
    ejes=[-mitad+6+12*i for i in range(n)]
    puertas=[x for x in ejes if abs(x) in (0,6,24)]
    # Profundidades de cada travesía. Hay al menos tres metros sin puesto.
    calles=list(range(3,prof-1,12))
    if calles[-1]<prof-3:
        calles.append(prof-3)
    apoyos=list(range(0,prof+1,6))
    if apoyos[-1]!=prof:
        apoyos[-1:]=[prof-6,prof]
    lote=[]
    obstaculos=[]
    def pon(k,x,y,z=0,a=0):
        clave=k if k.startswith('ofi_') else 'mer_'+k
        fila=(clave,round(x,5),round(-inicio-y,5),z,a)
        lote.append(fila)
        return fila

    for j in range(prof//3):
        for i in range(w//3):
            pon('piso',-w/2+3*i+1.5,j*3)
        for x in ejes:
            pon('techo',x,j*3,5)
        for s in (-1,1):
            pon('muro',s*mitad,j*3+1.5,0,s*90)
    for y in apoyos:
        for x in ejes:
            pon('cercha',x,y,5)
        for i in range(n+1):
            obstaculos.append(pon('columna',-mitad+i*12,y))
    for y,a in ((0,0),(prof,180)):
        for x in puertas:
            pon('portada',x,y+(.388 if a else -.388),0,a)
        for i in range(n*4):
            x=-mitad+1.5+i*3
            if all(abs(x-u)>3 for u in puertas):
                pon('muro',x,y,0,a)
    pon('altar',puertas[0]+4.5,.314,1.119,180)
    for i,x in enumerate(ejes):
        for j,(a,b) in enumerate(zip(calles,calles[1:])):
            for s in (-1,1):
                fila=MEZCLAS[(i*2+j+(s>0))%len(MEZCLAS)]
                if x==0 and j==0:
                    fila=('frutas','verduras','artesanias') if s<0 else ('flores','cocina','pescado')
                for k in range((b-a-3)//3):
                    par=fila[k].split()
                    for l,key in enumerate(par):
                        y=a+1.5+3*k+(l+.5)*3/len(par)
                        if key=='mesa_larga':
                            obstaculos.append(pon(key,x+s*1.61,y,0,-90*s))
                            for h,comida in enumerate(PLATOS):
                                u=(-.9,-.34,.34,.9)[h]
                                pon('plato_'+comida,x+s*1.61,y+u,.801,-90*s)
                                obstaculos.append(pon('butaca',x+s*2.36,y+u))
                        else:
                            salida=1.332 if key=='persiana' else 1.2
                            obstaculos.append(pon(key,x+s*salida,y,0,-90*s))
    # Detrás del testero ciego, a un lado del acceso de servicio.
    x=-mitad+3
    obstaculos.append(pon('descargue',x,prof+3.13,0,180))
    pon('ofi_guacales',x+.755,prof+1.38,.568)
    pon('ofi_bultos',x-.714,prof+2.002,.568)
    return dict(planta=(w,d),naves=ejes,puertas=puertas,travesias=calles,
                piezas=lote,obstaculos=obstaculos,giro=giro,fondo=prof,inicio=inicio)


def limites():
    # Extensión conjunta de ambas versiones del archivo de juego.
    ruta=Path(__file__).resolve().parents[2]/'public/arte/piezas/mercado.glb'
    buf=ruta.read_bytes()
    doc=json.loads(buf[20:20+int.from_bytes(buf[12:16],'little')])
    cajas={}
    for m in doc['meshes']:
        k=m['name'][:-2]
        v=doc['accessors'][m['primitives'][0]['attributes']['POSITION']]
        for x in (v['min'][0],v['max'][0]):
            for f in (v['min'][2],v['max'][2]):
                cajas.setdefault(k,[]).append((x,f))
    return cajas


def revisar(lugar):
    t=replanteo(lugar)
    medidas=limites()
    assert len(t['piezas'])==len(set(t['piezas']))
    w,d=t['planta']
    fr=t['inicio']
    fin=fr+t['fondo']
    def bordes(fila):
        k,x,f,z,a=fila
        puntos=[[(u,v),(v,-u),(-u,-v),(-v,u)][(a//90)%4] for u,v in medidas[k]]
        return (x+min(q[0] for q in puntos),x+max(q[0] for q in puntos),
                -f-max(q[1] for q in puntos),-f-min(q[1] for q in puntos))
    def cruce(a,b):
        return min(a[1],b[1])-max(a[0],b[0])>.001 and min(a[3],b[3])-max(a[2],b[2])>.001
    pasillos=[(x-1.2,x+1.2,fr+.52,fin-.52) for x in t['naves']]
    pasillos+=[(-6*len(t['naves'])+.32,6*len(t['naves'])-.32,y+fr-1.2,y+fr+1.2) for y in t['travesias']]
    for x in t['puertas']:
        pasillos.extend([(x-2.08,x+2.08,0,fr+4.2),(x-2.08,x+2.08,fin-4.2,d)])
    objetos=[(fila,bordes(fila)) for fila in t['obstaculos']]
    for fila,r in objetos:
        assert all(not cruce(r,p) for p in pasillos),(fila,r)
    for (a,r),(b,q) in combinations(objetos,2):
        assert not cruce(r,q),(a,b,r,q)
    print(lugar,t['planta'],len(t['piezas']),'apoyos,',len(pasillos),'pasos despejados')


if __name__=='__main__':
    for lugar in PLANTAS:
        revisar(lugar)
