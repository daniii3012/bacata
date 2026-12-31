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
