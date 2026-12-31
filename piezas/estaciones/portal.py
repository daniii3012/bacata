"""Nave de 24 metros de luz. El arco se subdivide en cada nudo de cercha."""
from bus import *


def level(f):
    return 9.914-2.967*(f/12)**2


def truss(p,x):
    n=8 if p.sencilla else 24
    for drop in (.146,.94):
        line=[(x,f,level(f)-drop) for f in (24*i/n-12 for i in range(n+1))]
        if p.sencilla:
            for a,b in zip(line,line[1:]):
                rail(p,I,a,b,.127,CREAM,4)
        else:
            p.tubo(I,line,.071,10,color=CREAM)
    if not p.sencilla:
        for i in range(24):
            f=i-12
            u=level(f)-(.941 if i%2 else .151)
            z=level(f+1)-(.151 if i%2 else .941)
            rail(p,I,(x,f,u),(x,f+1,z),.084,STEEL,7)
            if i%4==0:
                box(p,I,x,f,u,.181,.227,.219,BLACK)


def vault(p):
    truss(p,-5.851)
    n=8 if p.sencilla else 24
    for i in range(n):
        f=i*24/n-12
        a,b=f,f+24/n
        for x,w,mat,co in [(0,12,H,PALE)] if p.sencilla else [
            (-3.427,5.146,H,PALE),(0,1.708,L,'#ceecee'),(3.427,5.146,H,PALE)]:
            p.moldura(mat,(x,0,0),[(a,level(a)),(b,level(b)),
                      (b,level(b)+.086),(a,level(a)+.086)],w,color=co)
    for f in (-12,12):
        box(p,P,0,f,6.899,12,.245,.241,W,0)
    for f in (-7.28,0,7.28):
        box(p,I,0,f,level(f)-.107,12,.117,.206,STEEL)
        lamp(p,0,f,level(f)-.326,4.993)
        if not p.sencilla:
            for x in (-3.51,3.51):
                lamp(p,x,f,level(f)-.326,1.764)
    if not p.sencilla:
        for x in (-.85,.85):
            p.tubo(I,[(x,j,level(j)+.087) for j in range(-12,13)],.046,8,color=STEEL)


def end(p):
    p.mover(giro=90)
    truss(p,0)
    p.mover()
    box(p,P,0,0,5.967,24,.174,.291)
    for i in range(-5,6):
        x=2*i
        box(p,I,x,0,(level(x)+5.036)/2,.107,.168,level(x)-6.842,PALE)


def trunk(p):
    p.torno(C,(0,0,0),[(.423,0),(.423,.643),(.348,.793)],20,color='#bfbbb3')
    p.torno(P,(0,0,.664),[(.287,0),(.254,.398),(.231,5.336)],20)
    for s in S:
        f=7.28+3.26*s
        rail(p,I,(0,0,4.236),(0,s*3.26,level(f)-1.886),.257,CREAM,16)
        if not p.sencilla:
            box(p,I,0,s*3.26,level(f)-1.903,.39,.52,.135,STEEL)
    if not p.sencilla:
        p.torno(I,(0,0,.729),[(.364,0),(.364,.09)],24,color=RUST)
        for i in range(8):
            p.torno(I,(.308*sin(i*pi/4),.308*cos(i*pi/4),.813),[(.029,0),(.029,.059)],8,color=BLACK)


def island(p):
    box(p,C,0,0,.452,6,3.6,.904,'#b9af9d')
    box(p,L,0,0,.927,6,3.6,.046,PALE,0)
    for s in S:
        box(p,L,0,s*1.576,.952,6,.216,.008,Y,0)
        rail(p,I,(-2.53,.663*s,1.928),(1.852,.663*s,1.928),.053,STEEL,12)
        for j in (-2.53,-.341,1.852):
            rail(p,I,(j,.663*s,.94),(j,.663*s,1.928),.053,STEEL,12)
    scar(p,-.372,1.107,.952,2.126)


def clock(p):
    for x in (-.571,.571):
        rail(p,I,(x,0,.683),(x,0,2.876),.053,STEEL,12)
    box(p,L,0,0,0,1.6,.184,1.412,BLACK)
    disc(p,I,0,.091,.247,.416,.111,STEEL,36)
    disc(p,LIGHT,0,.207,.247,.379,.017,'#fff2cc',36)
    strip(p,L,0,.247,-.192,.407,.242,.035,.031,BLACK)
    strip(p,L,0,.247,.281,.236,.244,.028,.031,BLACK)
    if not p.sencilla:
        for j in range(12):
            a=pi*j/6
            box(p,L,.327*sin(a),.232,.247+.327*cos(a),.021,.019,.061,BLACK,0,ladeo=j*30)
    for i in range(3):
        box(p,LIGHT,0,.106,-.302-i*.144,1.331,.017,.071,'#e0a347',0)


PORTAL=dict(nave=vault,nave_cabo=end,columna=trunk,anden_portal=island,reloj=clock)
