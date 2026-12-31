"""Origen en el centro del frente, a nivel del acceso. Metros y grados.
Cada fila da la pieza, X hacia la derecha, salida hacia la plaza, altura y giro.
python3 piezas/hitos/montaje.py escribe los siete replanteos según el avance.
"""
from math import cos, sin, radians, pi
import json

SITES = {}


def lugar(nombre):
    def registrar(fn):
        SITES[nombre] = fn
        return fn
    return registrar


@lugar('catedral-primada')
def catedral():
    yield 'cat_portada', -5, 0, 0, 0
    yield 'cat_nave', -5, 0, 0, 0
    for x in (-14.5,4.5):
        yield 'cat_lateral',x,0,0,0
    for j in range(4):
        yield 'cat_alto',-5+6.5*(j-1.5),0,14,0
    for j in range(8):
        yield 'cat_santo',-5+(j-3.5)*3.25,.261,25,0
    yield 'cat_fronton',-5,.632,27,0
    for x in (-22.5,12.5):
        yield 'cat_torre',x,.493,0,0
        for i in range(4):
            a = radians(i*90)
            yield 'cat_campana',x+4.327*sin(a),-4.007+4.327*cos(a),30,i*90
        yield 'cat_reloj',x,-.053,41,0
        yield 'cat_cupula',x,-.053,48,0
    yield 'cat_sagrario',22,0,0,0
    for s in (-1,1):
        for j in range(8):
            yield 'cat_costado',s*27,-7.75*(j+.5),0,s*90
    for j in range(6):
        yield 'cat_testero',9*(2.5-j),-62,0,180
    yield 'cat_crucero',-5,-31,25,0


@lugar('santuario-carmen')
def carmen():
    yield 'car_portal',0,.639,0,0
    yield 'car_roseton',0,.639,12,0
    yield 'car_campanas',0,-3.316,25.2,0
    yield 'car_aguja',0,-3.316,38.4,0
    yield 'car_nave',0,0,0,0
    for s in (-1,1):
        yield 'car_testero',s*10,0,0,0
        yield 'car_testero',s*10,-62,0,180
        yield 'car_pinaculo',s*13.981,.092,17.85,0
        yield 'car_pinaculo',s*5.1,.12,24.817,0
        for k in (-1,1):
            yield 'car_pinaculo',s*3.561,-3.316+3.561*k,35.473,0
        for j in range(8):
            yield 'car_costado',s*14.5,-7.75*(j+.5),0,s*90
    yield 'car_roseton',0,-62,10.8,180
    yield 'car_portal',0,-62,0,180


@lugar('monserrate')
def monserrate():
    yield 'mon_gradas',0,0,0,0
    yield 'mon_iglesia',0,-9,3.06,0
    yield 'mon_portada',0,-9,3.06,0
    yield 'mon_torre',0,-10.641,18.06,0
    for s in (-1,1):
        yield 'mon_mirador',s*14,0,0,0
        for j in range(4):
            yield 'mon_costado',s*9.5,-11.5-5*j,3.06,90*s
        for j in range(4):
            yield 'mon_baranda',s*(7.25+4.5*j),-.102,3.06,0
            if j:
                yield 'mon_jardin',s*(7.25+4.5*j),-4.412,3.06,0
        for j in range(6):
            yield 'mon_baranda',22.81*s,-2.25-4.5*j,3.06,s*90
    for x in (-7.5,-2.5,2.5,7.5):
        yield 'mon_costado',x,-29,3.06,180


@lugar('plaza-toros')
def santamaria():
    radius = 46*cos(radians(5))
    for j in range(36):
        a = radians(10*j)
        x,f = radius*sin(a), radius*cos(a)-46
        yield 'san_gajo' if j not in (0,18) else 'san_portada',x,f,0,10*j
        yield 'san_tendido',x,f,0,10*j
        if j in (0,18):
            for s in (-1,1):
                yield 'san_torreon',x+s*4.424*cos(a),f-s*4.424*sin(a),0,10*j
    yield 'san_ruedo',0,-46,0,0


@lugar('torres-parque')
def torres():
    for x,f,floors,az in [(-37,-34,25,0),(0,-79,33,25),(37,-35,21,-24)]:
        for j in range(floors):
            yield 'tor_nucleo',x,f,j*3,0
            a = radians(az+180)
            yield 'tor_escalera',x+10*sin(a),f+10*cos(a),j*3,az+180
        for i in range(-5,6):
            top = max(4,floors-4*abs(i)-int(i>0)*2)
            angle = az+20*i
            u,v = x+21*sin(radians(angle)),f+21*cos(radians(angle))
            for j in range(top):
                yield 'tor_gajo',u,v,j*3,angle
            yield 'tor_terraza',u,v,top*3,angle
        yield 'tor_cubierta',x,f,floors*3,0
        yield 'tor_acceso',x+23.58*sin(radians(az)),f+23.58*cos(radians(az)),0,az


@lugar('palacio-justicia')
def justicia():
    for i in range(-7,8):
        x = i*8.6
        yield 'jus_cornisa',x,0,20.4,0
        yield 'jus_cornisa',x,-62,20.4,180
        yield 'jus_fondo',x,-62,0,180
        if abs(i)<5:
            yield 'jus_galeria',x,-8.61,1.2,0
            yield 'jus_gradas',x,0,0,0
            if abs(i)<2:
                yield 'jus_puerta',x,-7.813,1.2,0
        else:
            yield 'jus_ala',x,0,0,0
    for i in range(10):
        yield 'jus_pilar',8.6*(i-4.5),-1.965,1.2,0
    for s in (-1,1):
        yield 'jus_esquina',64.5*s,0,20.4,0 if s>0 else -90
        yield 'jus_esquina',64.5*s,-62,20.4,90 if s>0 else 180
        for j in range(8):
            yield 'jus_costado',s*64.5,-7.75*(j+.5),0,90*s
        for j in range(7):
            yield 'jus_cornisa',s*64.5,-(5.2+8.6*j),20.4,90*s
    yield 'jus_cobre',0,0,24,0
    yield 'jus_lucerna',0,-23,28.8,0


@lugar('lourdes')
def lourdes():
    yield 'lou_nave',0,0,0,0
    yield 'lou_puerta',0,.488,0,0
    yield 'lou_roseton',0,.256,11,0
    yield 'lou_torre',0,-4.201,23,0
    yield 'lou_aguja',0,-4.201,33,0
    yield 'lou_abside',0,-59,0,180
    for s in (-1,1):
        for k in (-1,1):
            yield 'lou_pinaculo',s*4.317,-4.201+k*4.317,32.661,0
        yield 'lou_ojiva',11*s,0,0,0
        yield 'lou_ojiva',11*s,-59,0,180
        for x,z in [(5.653,22.728),(8.267,16.327),(15.194,16.173)]:
            yield 'lou_pinaculo',s*x,.362,z,0
        for j in range(8):
            yield 'lou_capilla',s*16,-7.375*(j+.5),0,s*90
        for j in range(9):
            yield 'lou_estribo',s*16,-7.375*j,0,s*90


if __name__ == '__main__':
    print(json.dumps({k:list(fn()) for k,fn in SITES.items()}))
