"""Replanteos locales. Origen en el centro del frente de la planta a cota de calle.
Cada fila es (nombre, x, salida, altura, giro en grados). Aplicar el giro del lugar al conjunto.
"""
from pathlib import Path
import json

DATOS={'colpatria':('col_',43,43,163,20)}


def linea(i,u,w,d):
    return ((u,0),(w/2,-d/2-u),(-u,-d),(-w/2,-d/2+u))[i]


def vuelta(nombre,nx,nd,w,d,z,x=0,f=0,entrada=False,selector=None):
    for i,n in enumerate((nx,nd,nx,nd)):
        for j in range(n):
            a,b=linea(i,((j+.5)/n-.5)*(d if i%2 else w),w,d)
            key=nombre if selector is None else selector(i,j)
            if entrada and i==0 and 2*j+1==n:
                key='entrada'
            yield key,x+a,f+b,z,i*90


def colpatria():
    yield from vuelta('zocalo',7,7,42,42,0,f=-.5,entrada=True)
    yield 'terraza',0,0,6.37,0
    for k in range(45):
        yield from vuelta('fuste',6,6,36,36,6.8+3.4*k,f=-3.5)
    for i in range(4):
        x,f=linea(i,17.8,36,36)
        yield 'retorno',x,f-3.5,6.8,90*i
    yield from vuelta('mirador',6,6,36,36,159.8,f=-3.5)
    yield 'cubierta',0,-3.5,162.71,0


PLANES={'colpatria':colpatria}


DATOS['avianca']=('avi_',38,38,134,20)


def avianca():
    yield from vuelta('fondo',3,3,18,18,0,f=-10,entrada=True)
    yield 'transferencia',0,0,6.163,0
    for i in range(4):
        x,f=linea(i,17,38,38)
        yield 'pie',x,f,0,90*i
        yield 'columna',x,f,6.8,90*i
    for k in range(37):
        for i in range(4):
            for u in range(-12,13,6):
                x,f=linea(i,u,38,38)
                yield 'pantalla',x,f,6.8+k*3.4,90*i
    yield 'corona',0,0,132.6,0


PLANES['avianca']=avianca


DATOS['bacata']=('bac_',51,46,177,20)


def bacata():
    for i in range(4):
        n=6 if i%2 else 7
        for j in range(n):
            x,f=linea(i,6*(j-(n-1)/2),51,46)
            yield 'entrada' if not i and j==3 else 'local',x,f,0,i*90
            yield 'galeria',x,f,6.8,i*90
    for x in (-23.25,23.25):
        for f in (0,-41):
            yield 'nucleo',x,f,0,0
    yield 'placa',0,0,9.984,0
    for x,f,n,start,stop in [(-11.4,-3,4,0,42),(-14.4,-3,3,42,49),(13.2,-19,3,0,34)]:
        def tipo(i,j):
            if i%2 or (j==0 and i==2) or k%11==8:
                return 'vidrio'
            return 'habitado' if (k*7+j*3+i)%9 in (3,4) else 'balcon'
        for k in range(start,stop):
            yield from vuelta('vidrio',n,4,n*6,24,10.4+k*3.4,x,f,selector=tipo)
        yield 'techo_alto' if n==4 else 'techo_bajo',x,f,10.4+stop*3.4-.215,0


PLANES['bacata']=bacata


DATOS['atrio']=('atr_',46,46,166,20)


def atrio():
    yield 'atrio',0,0,-2.634,0
    for j in range(16):
        yield 'grada',0,-j*.36,-.15*(j+1),0
    for x in (-15.5,15.5):
        yield 'jardin',x,0,-2.4,0
    yield from vuelta('pasaje',5,5,30,30,-2.4,f=-16,entrada=True)
    for i in range(4):
        x,f=linea(i,14.72,30,30)
        yield 'nudo',x,f-16,-2.4,90*i
        for j in range(6):
            x,f=linea(i,0,30,30)
            yield 'cruz',x,f-16,27.2*j,90*i
    for k in range(47):
        yield from vuelta('piel',5,5,30,30,4.4+3.4*k,f=-16)
    yield 'remate',0,-16,163.2,0


PLANES['atrio']=atrio


DATOS['chile']=('chi_',54,54,74,10)


def chile():
    yield from vuelta('vitrina',9,9,54,54,0,entrada=True)
    yield 'losa',0,0,6.414,0
    for u,v,n in [(-13,-4,19),(13,-25,16)]:
        for k in range(n):
            z=6.8+k*3.4
            for i in range(4):
                count=3 if i%2 else 2
                for j in range(count):
                    x,f=linea(i,6*(j-(count-1)/2),18,24)
                    yield 'machon' if j==0 else 'cinta',u+x,v+f,z,i*90
                x,f=linea(i,6 if not i%2 else 9,18,24)
                dx,df=[(1.5,-1.5),(-1.5,-1.5),(-1.5,1.5),(1.5,1.5)][i]
                yield 'ochava',u+x+dx,v+f+df,z,i*90+45
        h=6.8+n*3.4
        yield 'corona',u,v,h,0
        yield 'cuarto',u,v-6,h+.4,0


PLANES['chile']=chile


def replanteo(torre):
    for k,x,f,z,a in PLANES[torre]():
        yield DATOS[torre][0]+k,round(x,6),round(f,6),round(z,6),a


def revisar(torre):
    data=(Path(__file__).resolve().parents[2]/'public/arte/piezas'/(torre+'.glb')).read_bytes()
    doc=json.loads(data[20:20+int.from_bytes(data[12:16],'little')])
    counts={m['name']:doc['accessors'][m['primitives'][0]['indices']]['count']//3 for m in doc['meshes']}
    piezas=list(replanteo(torre))
    assert len(set(piezas))==len(piezas)
    assert set(counts)=={k+s for k,*_ in piezas for s in ('_a','_b')}
    near,far=[sum(counts[k+s] for k,*_ in piezas) for s in ('_a','_b')]
    assert far<45000,far
    world=json.loads((Path(__file__).resolve().parents[2]/'datos/lugares.json').read_text())
    lugar=next(r for r in world if r['id']==('avenida-chile' if torre=='chile' else torre))
    assert DATOS[torre][1:]==(*lugar['planta'],lugar['alto'],lugar['giro'])
    top={m['name']:doc['accessors'][m['primitives'][0]['attributes']['POSITION']]['max'][1]
         for m in doc['meshes']}
    for lod in ('_a','_b'):
        h=max(z+top[k+lod] for k,x,f,z,a in piezas)
        assert abs(h-lugar['alto'])<.005,(torre,lod,h)
    return len(piezas),near,far


if __name__=='__main__':
    for nombre in PLANES:
        print(nombre,*revisar(nombre))
