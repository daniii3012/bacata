"""Monserrate. El mirador reparte el ancho disponible a ambos lados del templo."""
from sitio import *

NAME, PREFIX, PITCH = 'monserrate','mon_', (26,24)
CAL, LIN, ROOF = '#f4efe4','#efe5cf','#af512e'


def nave(p):
    wall(p,18.974,8.94,19.777,CAL,U,f=-.12)
    for s in S:
        box(p,T,s*4.834,-9.984,11.159,10.909,20.327,.419,ROOF,ladeo=24*s)
        wall(p,1.116,9.275,1.302,CAL,x=s*8.972,f=.384)
    for f in (0,-19.769):
        p.placa(U,(0,f-.196,8.89),[(-9.57,0),(9.57,0),(0,4.458)],.214,color=CAL)
        for s in S:
            strip(p,U,0,13.215,s*9.686,8.866,f+.12,.261,.54,CAL)
    rail(p,T,(0,.183,13.396),(0,-20.087,13.396),.377,ROOF,16)


def facade(p):
    wall(p,6.213,14.996,5.846,CAL,U,f=1.283)
    for s in S:
        wall(p,6.481,.673,.38,LIN,x=s*6.257,f=.183)
        courses(p,6.481,.6,.183,LIN,x=s*6.257,step=.595)
    archway(p,0,0,1.954,3.573,1.474,LIN,K,True,width=.426,depth=.496,n=44)
    for s in S:
        x=s*2.799
        wall(p,.792,7.126,.921,CAL,U,x=x,f=1.939)
        shaft(p,x,2.011,.624,.286,5.889,LIN,n=18)
        wall(p,.819,.624,.842,LIN,x=x,f=2.443)
        wall(p,.827,7.441,.671,LIN,x=x,z=7.42,f=1.474)
    band(p,6.766,6.492,.641,LIN,f=2.52)
    roundel(p,0,1.436,10.692,1.652,LIN,spokes=8)
    box(p,K,0,-1.641,14.704,6.941,6.416,.592,LIN)


def steeple(p):
    for i in range(4):
        a = pi*i/2
        p.mover(2.7*sin(a),2.7*cos(a),giro=90*i)
        for s in S:
            wall(p,1.541,5.691,1.128,CAL,U,x=s*1.939)
            wall(p,.449,6.134,.562,LIN,x=s*2.462,f=.169)
        arch(p,0,3.741,[(1.175,-1.021),(1.175,.176),(1.454,.176),(1.454,-1.021)],CAL,26,mat=U)
        wall(p,5.495,.871,1.272,CAL,U,z=4.883)
        wall(p,5.791,.427,1.681,CAL,U,z=5.728,f=.296)
    p.mover()
    p.torno(I,(0,0,1.857),[(1.381,0),(1.21,.299),(.808,.976),(.566,1.994),(.29,3.053)],20,
            color='#b68950')
    tent(p,6.106,6.106,6.119,5.766,ROOF,T,f=3.053)
    cross(p,0,0,11.787,2.153)


def side(p):
    wall(p,5,8.917,.874,CAL,U)
    archway(p,0,2.431,1.084,3.689,.114,CAL,U,width=.213,n=32)
    wall(p,.578,8.873,.888,LIN,x=-2.217,f=.41)
    band(p,5,0,.793,'#bbae94',f=.29)
    band(p,5,8.383,.544,CAL,U,f=.592)
    if not p.sencilla:
        for s in S:
            rail(p,I,(.58*s,.221,2.45),(.58*s,.221,6.91),.049)


def steps(p):
    wall(p,10,3.06,20,GRAY,"piedra",f=-9)
    for j in range(18):
        wall(p,10,(j+1)*.17,.367,'#c4b6a6','laja',f=-j*.366)
        if not p.sencilla:
            wall(p,10,.046,.148,LIN,z=(j+1)*.17-.041,f=.022-j*.366)
    for s in S:
        p.moldura(K,(s*5.109,0,0),[(.14,0),(.14,.364),(-6.573,3.43),(-6.573,0)],.287,color=CAL)
        for j in range(7):
            z = .357+j*.509
            p.torno(K,(s*5.103,-j*1.087,z-.053),
                    [(.12,0),(.077,.18),(.113,.36),(.06,.649),(.121,.974)],12,color=LIN)
        rail(p,K,(s*5.103,.071,1.221),(s*5.103,-6.635,4.368),.163,CAL,12)
    wall(p,10,3.06,2.418,CAL,f=-6.587)


def terrace(p):
    wall(p,18,2.769,28.973,'#ac9880','piedra')
    courses(p,18,2.765,0,'#c4b7a2',step=.553)
    wall(p,18,.291,29,LIN,'laja',z=2.769)
    for i in range(6):
        wall(p,.673,2.653,.367,GRAY,x=(i-2.5)*3,f=.196)
    band(p,18,2.637,.359,LIN)


def rails(p):
    for z in (.091,1.063):
        box(p,K,0,0,z,4.5,.389,.182,CAL)
    for i in range(11):
        p.torno(K,((i-5)*.403,0,.18),[(.122,0),(.101,.161),(.064,.293),(.116,.499),(.058,.718),(.123,.821)],
                12,color=LIN)
    box(p,K,-2.116,0,.571,.268,.401,1.142,CAL)


def bed(p):
    wall(p,3.461,.583,1.661,GRAY,'piedra')
    for i in range(5):
        p.mata(((i-2)*.616,-.727,.928),(.358,.379,.347),102,.219 if not p.sencilla else .105,
               ['#285131','#385f2b','#638643'],'#d6483c',21,semilla=i)


PARTS = dict(iglesia=nave,portada=facade,torre=steeple,costado=side,gradas=steps,
             mirador=terrace,baranda=rails,jardin=bed)
