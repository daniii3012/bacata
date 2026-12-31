"""Módulos del viaducto. La cara exterior mira a salida positiva."""
from bus import *

SNOW='#e5ecf0'


def platform(p):
    box(p,C,0,0,.511,12,3.8,1.022,PALE,0)
    box(p,L,0,0,1.071,12,3.8,.098,SNOW,0)
    box(p,L,0,-1.631,1.124,12,.342,.009,Y,0)
    for j in (-1,1):
        box(p,I,j*1.133,1.207,1.341,.138,.457,.442,STEEL)
        box(p,I,j*1.133,1.427,1.687,.087,.086,.746,STEEL)
    for z,f in [(1.571,1.191),(1.839,1.411)]:
        if p.sencilla:
            box(p,P,0,f,z,3,.475,.057,cabeceo=78 if z>1.7 else 0)
        else:
            for j in range(5):
                k=(j-2)*.095
                box(p,P,0,f+(.09*k if z>1.7 else k),z+(k if z>1.7 else 0),
                    3,.082,.048,cabeceo=78 if z>1.7 else 0)
    if not p.sencilla:
        for i in range(24):
            box(p,L,i*.5-5.75,0,1.121,.009,3.779,.004,'#a7b2b5',0)
        for i in range(84):
            box(p,L,(i-41.5)*.142,-1.624,1.132,.058,.188,.009,'#eac44b',0)
        for x in (-3,3):
            scar(p,x,-1.316,1.133,1.72)


def doors(p):
    p.mover(f=-1.839,z=1.128,giro=180)
    for j in range(8):
        x=(j-3.5)*1.5
        pane(p,x,0,0,1.432,1.269,SNOW)
        box(p,P,x,0,.107,1.483,.136,.209)
        box(p,P,x,0,1.239,1.494,.149,.117)
        if not p.sencilla:
            box(p,L,x,0,.874,1.435,.046,.058,SNOW,0)
            if j%4 in (1,2):
                box(p,LIGHT,x,.081,1.241,.133,.018,.042,'#63dfae',0)
                box(p,L,x,-.075,.142,1.301,.027,.067,STEEL)
    p.mover()


def screen(p):
    box(p,C,0,1.774,1.601,12,.25,.966,SNOW,0)
    for j in range(6):
        x=(j-2.5)*2
        pane(p,x,1.743,2.096,1.918,2.534,SNOW)
        if not p.sencilla:
            for k in range(3):
                box(p,P,x+(k-1)*.638,1.972,3.378,.052,.419,2.664,W,.007,giro=29)
    for j in (-3,3):
        box(p,P,j,1.677,2.999,.214,.278,3.776)
        rail(p,I,(j,1.643,4.123),(j,-.646,5.316),.092,SNOW,12)
    box(p,P,0,1.742,4.696,12,.291,.201,W,0)


def canopy(p):
    for side in S:
        slope=7*side
        box(p,H,0,4.985*side,5.217,12,7.702,.166,SNOW,0,cabeceo=slope)
        box(p,P,0,side*8.793,4.773,12,.151,.357,W,0)
        box(p,I,0,side*1.182,5.649,12,.101,.294,STEEL)
        for k in (-3,3):
            box(p,I,k,side*4.982,5.041,.163,7.67,.231,SNOW,cabeceo=slope)
            lamp(p,k,side*6.023,4.699,5.841)
        if not p.sencilla:
            for i in range(9):
                box(p,I,(i-4)*1.359,side*4.992,5.316,.041,7.636,.049,PALE,0,cabeceo=slope)


def rise(p):
    # La huella superior acaba en x=8,40.
    for s in S:
        f=s*.763
        p.placa(C if s<0 else I,(0,f-.734,0),[(0,-.233),(8.4,3.967),(8.4,4.025),(0,-.175)],
                1.468,color=STEEL)
        if p.sencilla:
            p.placa(H,(0,f-.723,0),[(0,-.178),(8.4,4.022),(8.4,4.207),(0,.007)],1.446,color=PALE)
        else:
            for i in range(28):
                box(p,L if s<0 else I,(i+.5)*.3,f,i*.15+.034,.302,1.423,.232,PALE,.003)
                box(p,L,i*.3+.024,f,i*.15+.151,.043,1.407,.007,Y if s>0 else STEEL,0)
        for t in S:
            y=f+.699*t
            rail(p,L if s>0 else I,(0,y,1.076),(8.4,y,5.276),.084,BLACK,14)
            if s>0:
                p.placa(V,(0,y-.018,0),[(0,.048),(8.4,4.248),(8.4,5.256),(0,1.056)],.036)
            else:
                for j in range(7):
                    box(p,I,1.39*j,y,.542+.695*j,.067,.047,1.096,STEEL)


def cap(p):
    for s in S:
        for x in (4.938,8.242):
            box(p,I,x*s,0,2.967,.281,.257,3.824,SNOW)
        box(p,P,6.59*s,0,4.543,3.812,.317,.472)
        lamp(p,6.59*s,0,4.27,2.515)
        box(p,I,s*4.993,0,5.024,7.626,.146,.271,SNOW,ladeo=7*s)
        for i in range(6):
            box(p,P,(1.346+i*.597)*s,0,5.223-.073*i,.38,.174,.51)


METRO=dict(metro_anden=platform,metro_puertas=doors,metro_fachada=screen,
           metro_cubierta=canopy,metro_escalera=rise,metro_cabo=cap)
