"""Metropolitana. Frente sobre el atrio de Bolívar."""
from sitio import *

NAME, PREFIX, PITCH = 'catedral','cat_', (18,20)


HONEY = "#e3cfa6"


def portada(p):
    wall(p,12,14,1.873,HONEY,f=-.384,b=0)
    for s in S:
        courses(p,2.538,9.5,.201,HONEY,s*4.726,1.663)
    archway(p,0,0,2.826,6.975,0,GOLD,K,True,width=.598,depth=.651,n=36)
    for s in S:
        wall(p,2.538,11.422,.799,HONEY,x=s*4.726,f=.201,b=0)
        wall(p,2.588,1.663,1.53,HONEY,x=s*4.74,f=1.392,b=0)
        for u in (4.1,5.38):
            x = s*u
            shaft(p,x,.746,1.663,.484,9.219,GOLD,n=16)
            wall(p,1.266,.57,1.239,CREAM,K,x,10.874,1.365,0)
            if not p.sencilla:
                for j in range(3):
                    a = pi*(j-1)/3
                    p.torno(K,(x+.487*sin(a),.746+.487*cos(a),9.827),
                        [(.066,0),(.118,.385),(.024,.657)],6,color=CREAM,ladeo=18*sin(a),cabeceo=17*cos(a))
        if not p.sencilla:
            for j in range(5):
                disc(p,I,s*2.417,.135,.705+1.341*j,.071,.096,'#96723b',8)
            p.tubo(I,[(s*.457+.154*cos(i*pi/22),.277,1.835+.172*sin(i*pi/22))
                   for i in range(44)],.026,6,color='#a48346',cerrado=True)
            disc(p,I,s*.457,.108,2.001,.094,.188,'#a48346',28)
    if not p.sencilla:
        for i in range(13):
            a = (i+.5)*pi/13
            arch(p,0,6.975,[(2.911,.568),(2.911,.69),(3.37,.69),(3.37,.568)],GOLD,3,
                 a-.111,a+.111,K)
        for i in range(19):
            wall(p,.356,.389,.571,CREAM,x=.621*(i-9),z=12.881,f=1.074,b=0)
    wall(p,12,2.563,1.228,HONEY,z=11.437,f=.671,b=0)
    band(p,12,11.372,.693,CREAM,f=1.491,bevel=0)
    band(p,12,13.114,.886,GOLD,f=1.624,bevel=0)
    wall(p,1.261,1.802,1.102,CREAM,z=9.872,f=.861)
    disc(p,K,0,.815,10.566,.506,.162,GOLD,32)


PARTS = dict(portada=portada)


def lateral(p):
    wall(p,7,14,2,HONEY,f=-.166)
    courses(p,7,14,-.166,HONEY)
    archway(p,0,0,1.81,5.33,0,GOLD,K,True,width=.411,depth=.438,n=44)
    for s in S:
        shaft(p,s*2.825,.377,1.232,.409,9.85,GOLD)
        wall(p,1.193,1.232,1.137,HONEY,x=s*2.825,f=.98)
    for z in (7.861,10.844,13.223):
        band(p,7,z,.601,f=.713)
    roundel(p,0,0,9.603,.927,GOLD,spokes=8)


def alto(p):
    wall(p,6.5,11,2.233,HONEY,f=-.186)
    archway(p,0,1.2,1.39,5.228,0,CREAM,width=.29)
    for s in S:
        shaft(p,s*2.593,.177,0,.37,10,GOLD,n=18)
    band(p,6.5,9.845,1.155,GOLD,f=1.054)
    band(p,6.5,.767,.418,CREAM)


def fronton(p):
    p.placa(K,(0,-1.423,0),[(-8.45,0),(8.45,0),(0,6.896)],1.633,color=GOLD)
    for s in S:
        for j in range(2):
            strip(p,K,s*(8.662-j*.86),.22,0,7.12-j*.782,.518,.373,.681,CREAM)
    band(p,17.16,0,.776,f=1.125)
    roundel(p,0,.238,3.047,1.441,GOLD,spokes=8)
    cross(p,0,.038,7,2.001)


def santo(p):
    band(p,3.25,0,.283,GOLD)
    wall(p,3.25,.238,.636,CREAM,z=1.478,f=.372)
    for j in range(5):
        x = (j-2)*.604
        p.torno(K,(x,.063,.277),[(.207,0),(.196,.194),(.105,.371),(.208,.747),(.107,1.037),
                (.194,1.217)],12,color=GOLD)
    wall(p,.787,.29,.743,GOLD,z=1.704,f=.453)
    p.torno(K,(0,.092,1.951),[(.381,0),(.421,.267),(.297,1.059),(.329,1.443),
              (.277,1.672),(.173,1.778),(.153,1.883),(.218,1.981),(.178,2.207),
              (.059,2.281)],18,color=CREAM)
    for s in S:
        rail(p,K,(.25*s,.116,3.45),(.396*s,.248,3.082),.191,CREAM,12)
        rail(p,K,(.396*s,.248,3.082),(.08*s,.416,3.163+.169*s),.164,CREAM,12)
        if not p.sencilla:
            for j in range(1,4):
                rail(p,K,(s*.076*j,.312,3.039),(s*.115*j,.417,2.097),.081,GOLD,11)


def tower(p):
    wall(p,8.942,30,9,HONEY)
    courses(p,8.94,30,0,HONEY)
    for z in (1.378,11.36,13.186,23.9,28.954):
        band(p,9.375,z,.79,CREAM,f=.861)
    for s in S:
        for k in range(2):
            x = s*(2.677+k*1.143)
            wall(p,1.064,27.99,.69,GOLD,x=x,f=.437)
            for z in (1.117,10.631,22.931,27.914):
                wall(p,1.155,.723,.9,CREAM,x=x,z=z,f=.603)
    for z in (3.2,15.063):
        archway(p,0,z,1.271,4.617,.072,CREAM,width=.36,n=30)
    box(p,K,0,-4.5,29.51,9.673,9.796,.98,CREAM,.066)


def bells(p):
    # Se repite alrededor de la torre. El ojo de la campana queda abierto.
    for s in S:
        wall(p,2.445,10,1.361,HONEY,x=s*3.1)
        shaft(p,s*2.668,.367,1.114,.421,7.758,CREAM,n=18)
        wall(p,1.276,1.114,1.702,CREAM,x=s*2.668,f=.929)
    wall(p,8.658,1.8,1.45,GOLD,z=8.201)
    arch(p,0,6.337,[(1.833,-1.314),(1.833,.438),(2.279,.438),(2.279,-1.314)],CREAM,36,mat=K)
    band(p,9.123,9.694,1.306,GOLD,f=.914)
    box(p,M,0,-.668,6.633,3.861,.437,.465,OAK)
    p.torno(I,(0,-.702,3.537),[(1.186,0),(1.182,.195),(.961,.548),(.733,1.797),
            (.605,2.216),(.217,2.633),(.175,3.094)],24,color='#c18a43')
    rail(p,I,(0,-.697,3.656),(0,-.697,3.218),.319,sides=14)


def clock(p):
    wall(p,7.907,7,7.907,HONEY)
    box(p,K,0,-3.954,6.552,8.614,8.614,.896,CREAM)
    for s in S:
        wall(p,.782,6.32,.782,CREAM,x=s*3.413,f=.311)
    disc(p,I,0,.011,3.094,2.419,.34,SOOT,48)
    disc(p,K,0,.344,3.094,2.002,.104,CREAM,48)
    for i in range(12):
        a = pi*i/6
        box(p,L,1.718*sin(a),.469,3.094+1.718*cos(a),.137,.046,.31,SOOT,0,ladeo=i*30)
    strip(p,L,0,3.094,-.91,3.81,.513,.19,.083,SOOT)
    strip(p,L,0,3.094,.806,4.385,.565,.123,.095,SOOT)


def dome(p, scale=1):
    p.mover(0,-3.956*scale,0,escala=scale)
    p.torno(K,(0,0,0),[(3.811,0),(3.787,.814),(3.545,1.061)],32,color=HONEY)
    p.torno(L,(0,0,1),[(3.551,0),(3.62,.226),(3.415,1.333),(2.721,2.68),
            (1.493,3.813),(.747,4.665),(.576,5.319)],38,color='#726759')
    if not p.sencilla:
        for i in range(12):
            a=pi*i/6
            p.tubo(K,[(r*sin(a),r*cos(a),z) for r,z in [(3.61,1.219),(3.414,2.338),
                   (2.706,3.682),(1.517,4.818),(.705,5.759)]],.068,6,color=GOLD)
    p.torno(K,(0,0,6.21),[(.673,0),(.64,1.236),(.786,1.394),(.697,1.646),(.212,2.135)],22,color=GOLD)
    cross(p,0,0,8.261,2.739)
    p.mover()


def chapel(p):
    wall(p,9.75,16.347,61.55,HONEY,B,x=-.125,f=-.2)
    archway(p,0,0,1.894,5.501,0,'#a87950',K,True,width=.477,n=40)
    for s in S:
        for j in range(2):
            shaft(p,s*(2.746+j*.934),.259,1.42,.36,7.012,GOLD,n=18)
        wall(p,2.083,1.42,1.225,HONEY,x=s*3.224,f=.831)
        wall(p,1.57,2.12,1.18,GOLD,x=s*4.01,z=16.344,f=.571)
        tent(p,1.715,1.49,18.419,1.912,SOOT,x=s*4.01,f=.723)
    band(p,9.71,8.412,.821,'#b4855c',f=1.133)
    archway(p,0,10.241,1.155,2.6,.013,GOLD,width=.422,n=30)
    band(p,10,15.617,.79,GOLD,f=.941)
    cross(p,0,.064,16.331,2.631)


def side(p):
    wall(p,7.75,16.313,.661,HONEY,B)
    archway(p,0,6.314,1.053,5.237,.068,CREAM,n=26)
    wall(p,.881,15.916,.964,GOLD,x=-3.409,f=.55)
    band(p,7.75,15.812,.66,GOLD)
    band(p,7.75,1.214,.591)


def end(p):
    wall(p,9,16.4,1,HONEY)
    courses(p,9,16.4,0,HONEY)
    for x in S:
        archway(p,2.069*x,5.143,1.134,5.475,.071,CREAM,n=26)
    band(p,9,15.886,.711,f=.44)


def nave(p):
    wall(p,43.884,16.318,61.44,HONEY,K,f=-.35)
    wall(p,19.112,8.54,58.776,HONEY,B,z=16.298,f=-2.166)
    gable(p,9.607,24.838,3.814,-2.112,-60.992,HONEY)
    box(p,T,0,-31.143,16.544,44.015,61.02,.484,'#9d6647')
    for s in S:
        p.mover()
        box(p,T,s*4.9,-31.53,26.764,10.903,59.28,.411,'#916348',ladeo=22*s)
        p.mover(s*9.606,-32,16.32,giro=s*90)
        for j in range(-3,4):
            wall(p,2.125,4.651,.21,DARK,L,7.51*j,2.45,.114)
    p.mover()


def crossing(p):
    p.torno(K,(0,-7.913,0),[(7.29,0),(7.19,7.182),(7.922,7.816)],32,color=HONEY)
    for j in range(12):
        a = j*pi/6
        box(p,L,7.23*sin(a),-7.913+7.23*cos(a),4.326,1.199,.297,3.784,SOOT,giro=30*j)
    p.mover(z=7.77)
    p.torno(L,(0,-7.913,0),[(7.917,0),(7.452,2.219),(6.437,4.274),(4.208,6.577),
            (1.579,7.501),(1.269,9.84),(.541,11.361)],42,color='#746b60')
    cross(p,0,-7.913,11.286,2.514)


PARTS.update(lateral=lateral,alto=alto,fronton=fronton,santo=santo,torre=tower,campana=bells,
             reloj=clock,cupula=dome,sagrario=chapel,costado=side,testero=end,nave=nave,crucero=crossing)
