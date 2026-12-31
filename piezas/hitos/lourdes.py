"""Lourdes de Chapinero. Cantería gris con agujas y contrafuertes."""
from sitio import *

NAME, PREFIX, PITCH = 'lourdes','lou_', (37,28)
ASH, FOG, LEAD = '#99999b','#dedbd3','#464448'


def needle(p):
    wall(p,.932,1.426,.932,ASH,f=.466)
    box(p,K,0,0,1.372,1.213,1.213,.268,FOG)
    tent(p,1.126,1.126,1.504,3.848,GRAY,K,f=.563)
    for s in S:
        for k in S:
            rail(p,K,(.561*s,.561*k,1.526),(0,0,5.376),.092,FOG,8)
        if not p.sencilla:
            for j in range(5):
                x=s*(.557-j*.093)
                rail(p,K,(.87*x,.87*x*s,1.744+j*.625),(x+.181*s,x*s+.058,2.029+j*.625),.136,FOG,9)
    p.torno(K,(0,0,5.116),[(.093,0),(.191,.229),(.083,.461)],18,color=FOG)


def entry(p):
    wall(p,12,11,3.35,ASH,f=-.18)
    for s in S:
        courses(p,3,10.5,-.18,ASH,4.5*s)
    archway(p,0,0,2.629,4.985,0,FOG,K,True,.812,.713,.801,n=38)
    for s in S:
        for j in range(3):
            shaft(p,s*(3.132+.427*j),.662+.245*j,1.01,.161,3.829,
                  GRAY if j%2 else FOG,n=14)
            wall(p,.421,1.01,1.651,GRAY,x=s*(3.132+.427*j),f=1.503,b=0)
        wall(p,1.416,.165,1.64,FOG,x=s*3.58,z=4.831,f=1.549,b=0)
        strip(p,K,0,11.651,s*4.061,4.962,1.17,.361,.829,FOG,0)
        strip(p,K,0,10.916,s*3.551,4.97,.842,.194,.427,GRAY,0)
        wall(p,1.096,11,1.14,GRAY,x=s*5.328,f=.616)
        if not p.sencilla:
            for j in range(8):
                t = (j+.63)/8.6
                x,z = s*4.061*(1-t),4.962+6.689*t
                p.tubo(K,[(x,1.352,z),(x+s*.259,1.369,z+.188),
                          (x+s*.272,1.414,z+.397)],[.093,.14,.037],6,color=FOG)
            for j in range(3):
                box(p,I,1.946*s,.187,.684+1.636*j,1.188,.109,.124,SOOT)
            disc(p,I,.59*s,.116,1.744,.171,.164,'#a38e59',24)
    wall(p,12,.387,1.373,GRAY,z=10.614,f=1.219)


def lancet(p):
    wall(p,10,16.466,1.675,ASH)
    courses(p,10,16,0,ASH)
    archway(p,0,0,1.692,4.055,.156,GRAY,K,True,.744,.436,.436,n=38)
    for s in S:
        wall(p,.534,4.01,.951,GRAY,x=s*2.366,f=.779)
        wall(p,.772,.238,1.11,FOG,x=s*2.366,z=3.983,f=.946)
        strip(p,K,0,8.883,s*2.45,4.154,.569,.282,.67,FOG)
        archway(p,1.288*s,9.024,.842,3.626,.104,FOG,point=.86,width=.232,n=28)
        wall(p,.592,15.976,.821,GRAY,x=s*4.431,f=.616)
    band(p,10,15.971,.495,FOG,f=.526)


def rose(p):
    wall(p,12,12,4.719,ASH)
    roundel(p,0,.174,5.3,4.142,FOG,spokes=18)
    if not p.sencilla:
        for j in range(18):
            a = pi*(j+.5)/9
            p.torno(K,(sin(a)*3.145,.516,5.3+cos(a)*3.145),[(.442,0),(.537,0),(.537,.171),(.442,.171),(.442,0)],
                    18,cabeceo=90,tapas=False,color=GRAY)
    for s in S:
        wall(p,.848,12,.876,GRAY,x=s*5.294,f=.713)
        strip(p,K,0,12.117,s*5.284,6.707,.547,.235,.447,FOG)
    band(p,12,11.334,.666,FOG,f=.761)


def tower(p):
    wall(p,9.37,10,9.37,ASH,f=4.685)
    for j in range(4):
        a = pi*j/2
        p.mover(4.685*sin(a),4.685*cos(a),giro=90*j)
        if p.sencilla:
            for x in (-1.504,1.504):
                wall(p,2.087,6.338,.253,SOOT,L,x,.925,.154)
        else:
            for x in (-1.504,1.504):
                archway(p,x,1.129,1.064,4.211,.079,FOG,point=.868,width=.268,n=26)
                for k in range(4):
                    wall(p,2.087,.233,.275,LEAD,I,x,1.541+.691*k,.246)
        for s in S:
            wall(p,.921,9.895,.993,GRAY,x=s*3.989,f=.375)
        strip(p,K,0,10.406,3.823,7.172,.317,.286,.642,FOG)
        strip(p,K,0,10.406,-3.823,7.172,.317,.286,.642,FOG)
        wall(p,9.772,.422,.762,FOG,z=9.419,f=.527)
    p.mover()


def spire(p):
    p.torno(L,(0,0,0),[(4.552,0),(4.125,1.691),(.261,12.877)],8,color=LEAD,suave=17)
    for j in range(8):
        a = j*pi/4
        rail(p,K,(4.632*sin(a),4.632*cos(a),0),(.236*sin(a),.236*cos(a),12.898),.176,GRAY,10)
    cross(p,0,0,12.721,2.279)


def nave(p):
    wall(p,31.764,15.871,58.522,ASH,K,f=-.32)
    wall(p,12,4.612,58.439,GRAY,K,z=15.831,f=-.352)
    gable(p,6.061,20.396,3.464,-.414,-58.633,ASH)
    for s in S:
        for f in (-.767,-58.961):
            p.placa(K,(0,f,16.015),[(5.8*s,0),(15.807*s,0),(5.8*s,2.796)],
                    .743,color=ASH,bisel=0)
        box(p,T,s*10.982,-29.623,17.384,10.744,58.691,.24,'#794d3e',ladeo=16*s)
        box(p,L,s*3.014,-29.634,22.118,7.939,58.73,.337,LEAD,ladeo=31*s)
        p.mover(6.017*s,-29.608,18.944,giro=s*90)
        for i in range(8):
            wall(p,2.224,1.39,.239,SOOT,L,7.375*(i-3.5),0,.16)
        p.mover()


def chapel(p):
    wall(p,7.375,16.191,1.123,ASH)
    courses(p,7.375,16,0,ASH)
    for s in S:
        archway(p,s*1.33,4.741,1.128,6.436,.104,FOG,point=.762,width=.184,n=30)
    band(p,7.375,.071,1.11,GRAY,f=.667)
    band(p,7.375,14.966,.76,FOG,f=.499)


def buttress(p):
    for z,h,w,d in [(0,2.127,1.775,2.141),(2.127,4.928,1.512,1.926),
                  (7.055,5.317,1.262,1.437),(12.372,4.429,1.121,1.031)]:
        wall(p,w,h,d+.256,GRAY,z=z,f=d)
        wall(p,w+.179,.209,d+.381,FOG,z=z+h-.209,f=d+.107)
    tent(p,1.497,1.513,16.8,2.567,GRAY,K,f=1.313)


def apse(p):
    wall(p,12,20.771,1.21,ASH)
    courses(p,12,20.5,0,ASH)
    for j in range(-1,2):
        archway(p,j*3.127,4.251,1.126,8.077,.096,GRAY,point=.898,width=.259,n=26)
    band(p,12,19.611,1.038,FOG)
    p.placa(K,(0,-.427,20.619),[(-6.121,0),(6.121,0),(0,3.576)],.511,color=ASH)
    roundel(p,0,.162,17.023,1.631,FOG,spokes=8)


PARTS = dict(puerta=entry,ojiva=lancet,roseton=rose,aguja=spire,torre=tower,nave=nave,
             capilla=chapel,estribo=buttress,pinaculo=needle,abside=apse)
