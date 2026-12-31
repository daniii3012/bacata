"""El eje X sigue al bus. Las alturas se cuentan desde la calzada."""
from math import cos,sin,pi,atan2,hypot,degrees
from obra import box,rail,disc,frame,sweep,strip,C,H,I,P,V,W,S,L,M
from random import Random

LIGHT,Y,BLACK,CREAM='luz','#e3ae33','#292b30','#ffebc5'
STEEL,RUST,PALE='#93a4a9','#97432b','#c5c9c7'


def pane(p,x,f,z,w,h,trim=STEEL,mat=I):
    p.lamina(V,(x,f,z+h/2),w,h)
    frame(p,mat,x,f,z,w+.052,h+.052,.062,.106,trim)


def scar(p,x,f,z,w=.84):
    if p.sencilla:
        return
    rng=Random(x+f)
    for i in range(18):
        box(p,L,x+w*rng.uniform(-.4,.4),f+rng.uniform(-.256,.256),z+.0003*i,
            rng.uniform(.023,.185),.012,.003,'#9b978a' if i%3 else '#716d64',0,giro=rng.uniform(-53,53))


def lamp(p,x,f,z,w):
    box(p,I,x,f,z,w,.173,.107,STEEL)
    box(p,LIGHT,x,f,z-.062,w-.091,.131,.049,'#f5fbff',.012)


def car(p):
    box(p,C,0,0,.424,3.5,4.57,.848,'#aba292',0)
    box(p,H,0,0,.899,3.5,4.8,.102,PALE,0)
    lamp(p,0,0,4.26,2.381)
    for s in S:
        box(p,L,0,2.282*s,.954,3.494,.129,.008,Y,0)
        box(p,P,0,2.337*s,3.832,3.5,.124,.287,W,0)
        box(p,H,0,1.248*s,4.262,3.5,2.595,.127,CREAM,0,cabeceo=s*14)
        box(p,I,0,2.514*s,3.912,3.5,.174,.16,STEEL,0)
        box(p,I,-1.665,2.144*s,2.453,.144,.144,3.008,CREAM,.014)
        if p.sencilla:
            continue
        box(p,P,-1.665,2.144*s,1.036,.167,.181,.17)
        box(p,L,-1.663,2.241*s,1.018,.138,.009,.053,RUST,0)
        rail(p,I,(-1.665,2.144*s,3.411),(-1.665,1.326*s,4.179),.096,STEEL,10)
        for j in range(4):
            box(p,P,0,s*(2.491-.598*j),3.887+.149*j,3.5,.068,.082)
        for j in range(24):
            box(p,L,.143*(j-11.5),s*1.987,.953,.051,.144,.006,'#747676',0,giro=36*s)
        for j in range(7):
            box(p,I,(j-3)*.5,s*1.155,.952,.006,2.216,.004,'#53565a',0)
        scar(p,0,s*1.866,.958,2.1)
    box(p,P,0,0,4.594,3.5,.173,.147,W,0)
    if not p.sencilla:
        box(p,I,-1.659,0,3.794,.09,4.51,.122,CREAM)


def door(p):
    for s in S:
        p.mover(f=s*2.325,giro=90-s*90)
        box(p,I,0,0,3.538,3.466,.149,.198,STEEL)
        box(p,I,0,0,.964,3.481,.161,.028,BLACK,0)
        for k in S:
            x=k*.785
            pane(p,x,.018,.978,1.53,2.478)
            box(p,P,x,.086,1.953,1.519,.021,.144)
            if p.sencilla:
                continue
            box(p,L,x,.098,1.85,1.516,.013,.031,CREAM,0)
            box(p,I,x,.103,1.081,1.471,.033,.199,PALE)
            box(p,L,.027*k,.08,2.191,.036,.052,2.434,BLACK)
            for j in range(5):
                disc(p,L,k*(.193+j*.018),.035,2.324+.037*sin(.83*j),.009,.007,'#94a2a3',9)
            disc(p,L,k*.217,.038,2.25,.039,.008,'#839395',12)
            for j in range(3):
                box(p,I,k*(.129+.382*j),.107,3.562,.015,.015,.014)
        for k in S:
            box(p,I,k*1.642,.004,2.326,.142,.147,2.752,CREAM)
    p.mover()


def gates(p):
    for j in range(3):
        x=j-1.34
        box(p,I,x,0,.471,.244,.853,.942,STEEL,.051)
        box(p,I,x,0,.963,.271,.885,.115,BLACK,.042)
        box(p,P,x,.264,1.057,.199,.273,.119,W,.023,cabeceo=-12)
        box(p,LIGHT,x,.238,1.119,.132,.148,.018,'#62ef9b',.006,cabeceo=-12)
        if p.sencilla:
            box(p,I,x+.466,0,.812,.691,.041,.036,PALE)
            continue
        p.torno(I,(x+.118,0,.754),[(.091,0),(.124,.054),(.067,.148)],24,ladeo=90,color=STEEL)
        for k in range(3):
            a=k*2*pi/3
            rail(p,I,(x+.197,.061*sin(a),.754+.064*cos(a)),
                 (x+.812,.367*sin(a),.521+.321*cos(a)),.043,PALE,16)
        box(p,I,x,.434,.51,.162,.018,.442,'#727c7d')
        for k in S:
            disc(p,I,x+k*.046,.442,.661,.014,.01,STEEL,12)
    box(p,I,1.445,0,.482,.102,.817,.964,PALE)


BUS=dict(vagon=car,vagon_puerta=door,torniquetes=gates)

def glass(p):
    for side in S:
        p.mover(f=side*2.327,giro=90-side*90)
        box(p,H,0,0,1.29,3.49,.087,.67,STEEL,0)
        box(p,P,0,0,1.631,3.5,.137,.107)
        box(p,I,0,0,3.587,3.499,.151,.242,CREAM)
        for j in S:
            pane(p,.786*j,.014,1.685,1.519,1.798)
            if not p.sencilla:
                box(p,L,j*.262,.058,2.216,.233,.005,.098,CREAM,0)
                disc(p,P,j*.262,.062,2.215,.031,.007,W,16)
                for k in range(6):
                    strip(p,L,j*.689+.07*k,2.19+.02*k,j*.483+.057*k,
                          2.329+.043*k,.045+.0007*k,.004,.001,'#97abb2',0)
        for j in S:
            box(p,I,j*1.646,.022,2.289,.176,.152,2.665,PALE)
        lamp(p,0,-.113,3.689,1.821)
    p.mover()


def end(p):
    # Paso libre al centro. Las dos hojas extremas cierran bajo el faldón.
    for side in S:
        x=1.986*side
        pane(p,x,0,.985,.738,2.561)
        box(p,P,x,.079,1.831,.791,.026,.173)
        box(p,I,2.329*side,0,2.389,.132,.223,2.893,STEEL)
    box(p,P,0,0,3.739,4.783,.184,.363)
    p.placa(H,(0,-.096,3.903),[(-2.379,0),(2.379,0),(0,.61)],.185,color=CREAM)
    lamp(p,0,0,3.515,2.719)


def booth(p):
    box(p,H,0,0,.551,2.4,2.2,1.102,PALE)
    box(p,P,0,0,2.452,2.4,2.2,.292)
    box(p,L,0,0,2.632,2.472,2.271,.075,CREAM)
    for i in range(4):
        p.mover(giro=i*90)
        f,w=(1.043,2.324) if i%2==0 else (1.141,2.116)
        if i:
            pane(p,0,f,1.1,w,1.188)
        else:
            for s in S:
                pane(p,.911*s,f,1.1,.463,1.188)
                box(p,I,s*.684,f,1.706,.051,.11,1.22,PALE)
            lamp(p,0,f-.242,2.292,1.249)
            box(p,I,0,f,1.132,2.4,.61,.079,STEEL)
            box(p,I,-.307,f-.069,1.357,.41,.079,.312,BLACK,.019,cabeceo=-7)
            if not p.sencilla:
                for k in range(11):
                    a=k*2.399
                    p.torno(I,(.294+.109*cos(a),f+.127+.119*sin(a),1.173+k*.001),
                            [(.022,0),(.022,.006)],16,color='#be9547')
    p.mover()
    p.torno(L,(.18,.611,1.122),[(.214,0),(.249,.288),(.169,.397),(.081,.418)],16,color='#28353d')
    p.torno(L,(.18,.637,1.518),[(.061,0),(.093,.082),(.104,.192),(.068,.239)],14,color='#50372c')
    for s in S:
        rail(p,L,(.179+.177*s,.636,1.472),(.16+.311*s,.981,1.186),.102,'#263540',9)


def hand(p,s,x0,x1,f,z0,z1,m=P):
    for z in (.706,1.034):
        rail(p,m,(x0,s*f,z0+z),(x1,s*f,z1+z),.061,W,14)
    for j in range(3):
        x=x0+(x1-x0)*j/3
        z=z0+(z1-z0)*j/3
        box(p,I,x,s*f,z+.513,.064,.074,1.026,STEEL)
        if not p.sencilla:
            box(p,I,x,s*f,z+.034,.148,.129,.068,RUST)


def link(p):
    box(p,I,0,0,-.139,6,3.671,.278,STEEL)
    for s in S:
        hand(p,s,-3,3,1.747,0,0)
        box(p,L,0,s*1.581,.004,5.993,.153,.008,Y,0)
    if not p.sencilla:
        for j in range(9):
            box(p,H,(j-4)*.666,0,.001,.651,3.01,.006,'#99a2a5',0)


def ramp(p):
    rise=.2375
    p.placa(C,(0,-1.58,-.009),[(0,-.161),(3,rise-.161),(3,rise+.009),(0,.009)],3.16,bisel=0)
    for s in S:
        hand(p,s,0,3,1.502,0,rise)
        if not p.sencilla:
            box(p,L,1.5,s*1.338,rise/2+.006,3.009,.134,.011,Y,0,ladeo=-4.526)
    if not p.sencilla:
        for j in range(21):
            x=3*(j+.5)/21
            box(p,L,x,0,x*rise/3,.026,2.531,.007,'#68675e',0)


def marker(p):
    box(p,I,0,0,.147,.535,.422,.294,RUST)
    box(p,P,0,0,2.543,.5,.261,4.91,W,.026)
    for s in S:
        box(p,L,0,s*.132,3.248,.392,.017,1.973,CREAM)
        box(p,LIGHT,0,s*.137,4.622,.351,.018,.318,'#ffedbf')
    if not p.sencilla:
        for j in range(4):
            disc(p,I,(j-1.5)*.107,.201,.178,.017,.02,PALE)


BUS.update(vagon_vidrio=glass,vagon_cabo=end,taquilla=booth,puente_vagon=link,rampa=ramp,totem=marker)
