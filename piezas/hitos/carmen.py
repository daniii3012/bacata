"""Santuario del Carmen. La franja da la vuelta al edificio."""
from sitio import *

NAME, PREFIX, PITCH = 'carmen','car_', (19,24)
RED, MILK = '#b73927','#fff4da'


def bands(p,w,h,d,x=0,z=0,f=0,step=.6):
    if p.sencilla and w<1.21:
        wall(p,w,h,d,MILK,K,x,z,f)
        return
    n = round(h/step)
    for i in range(n):
        wall(p,w,h/n,d,RED if i%2 else MILK,K,x,z+h*i/n,f,b=.008 if not p.sencilla else 0)


def entry(p):
    bands(p,11,12,6.43,f=-.12)
    archway(p,0,0,2.313,5.431,0,MILK,K,True,.743,.466,.629,44)
    for s in S:
        for j in range(3):
            x = s*(2.986+.421*j)
            shaft(p,x,.447+.152*j,.652,.223,4.886,MILK if j%2==0 else RED,n=16)
            wall(p,.47,.69,1.255,CREAM,x=x,f=.989)
        for k in range(1 if p.sencilla else 11):
            n = 1 if p.sencilla else 11
            path=[]
            for j in range(2 if p.sencilla else 5):
                a = (k+j/(1 if p.sencilla else 4))/n*acos(.743/1.743)
                path.append([(s*(r*cos(a)-1.719),f,5.431+r*sin(a)) for r,f in
                             [(4.47,.112),(4.47,.633),(5.041,.81),(5.041,.112)]])
            sweep(p,path,RED if k%2 else MILK,(0,1),K)
        strip(p,K,0,11.667,4.913*s,6.13,.42,.289,.791,MILK)
        if not p.sencilla:
            for j in range(8):
                disc(p,I,s*1.921,.107,.483+.626*j,.049,.084,'#95713b',18)
    band(p,11,11.65,.35,MILK,f=.874)


def rose(p):
    bands(p,11,13.2,7.346,f=-.119)
    roundel(p,0,.079,6.163,3.578,MILK,spokes=16)
    for s in S:
        bands(p,1.147,13.2,1.455,4.889*s,f=.577)
        strip(p,K,0,12.416,4.287*s,8.663,.321,.322,.521,MILK)
    band(p,11,12.605,.595,MILK,f=.783)


def flank(p):
    bands(p,7.75,18,.862)
    archway(p,0,4.311,1.654,7.422,.082,MILK,point=.83,width=.354,n=32)
    bands(p,.881,18,.993,-3.401,f=.737)
    band(p,7.75,17.42,.58,MILK,f=.675)
    if not p.sencilla:
        for s in S:
            rail(p,K,(s*.85,.274,4.482),(s*.85,.274,11.46),.143,MILK,10)
        for j in range(9):
            wall(p,.513,.548,.424,RED,x=(j-4)*.84,z=16.8,f=.347)


def spire(p):
    tent(p,7.943,7.943,0,10.714,'#724c44',L,f=3.971)
    for s in S:
        for k in S:
            rail(p,K,(3.934*s,3.934*k,0),(0,0,10.714),.218,MILK,10)
    cross(p,0,0,10.532,2.068)


def tower(p):
    bands(p,7.9,13.2,7.9,f=3.95)
    for i in range(4):
        a = i*pi/2
        p.mover(3.95*sin(a),3.95*cos(a),0,giro=i*90)
        for x in S:
            if p.sencilla:
                wall(p,1.931,6.681,.223,SOOT,L,x*1.384,1.3,.168)
            else:
                archway(p,1.384*x,1.276,.889,5.448,.126,MILK,point=.849,width=.208,n=24)
        wall(p,7.994,.442,.396,MILK,z=8.703,f=.327)
        disc(p,L,0,0,10.787,1.529,.192,SOOT,30 if not p.sencilla else 14)
        disc(p,K,0,.162,10.787,1.359,.159,MILK,26 if not p.sencilla else 12)
        strip(p,I,0,10.787,-.717,11.627,.339,.114,.109,SOOT)
        strip(p,I,0,10.787,.718,11.144,.356,.131,.097,SOOT)
        wall(p,8.388,.584,.759,MILK,z=12.616,f=.52)
    p.mover()


def pin(p):
    bands(p,1.284,3.6,1.284,f=.642)
    box(p,K,0,0,3.65,1.571,1.57,.236,MILK)
    tent(p,1.524,1.524,3.754,3.803,RED,K,f=.762)
    p.torno(K,(0,0,7.204),[(.087,0),(.203,.329),(.064,.631)],16,color=MILK)


def nave(p):
    bands(p,28.662,18,61.49,f=-.377)
    bands(p,11,6,55.09,z=18,f=-6.42)
    for s in S:
        box(p,T,9.899*s,-31.089,19.437,9.654,61.461,.352,'#b86954',ladeo=16*s)
        box(p,T,2.829*s,-34.138,25.623,6.832,55.787,.33,'#904435',ladeo=32*s)
        wall(p,1.152,6.174,.917,MILK,x=s*5.822,z=18,f=-.081)
        p.mover(s*5.512,-33.68,21.159,giro=90*s)
        for j in range(-4,5):
            wall(p,1.78,2.511,.154,DARK,L,x=j*5.648,f=.067)
        p.mover()


def end(p):
    bands(p,9,18,1.451)
    for x in S:
        archway(p,x*1.726,3.42,1.112,7.15,.042,MILK,point=.759,width=.223,n=28)
        bands(p,.799,18,1,x*4.085,f=.619)
        strip(p,K,0,17.933,3.897*x,13.725,.317,.316,.756,MILK)
    band(p,9,17.637,.443,MILK)


PARTS = dict(portal=entry,roseton=rose,costado=flank,aguja=spire,campanas=tower,
             pinaculo=pin,nave=nave,testero=end)
