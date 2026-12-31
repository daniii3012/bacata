"""Rodadura, plegado de lona y menaje."""
from math import cos, sin, pi, radians
from obra import P,I,L,H,M,C,V,S,W,box,strip,disc,frame,rail,piece,bake

FAB, GLOW, DARK, STEEL = 'tela','luz','#24242c','#a5b1ae'
MANGO, PINE, MELON = '#ff9b13','#ffe684','#f24836'
G, Y, R, BLUE = '#438743','#ffbf2b','#d8382b','#178ba7'


def lathe(p,x,f,z,c,points,n=16,m=L,**kw):
    p.torno(m,(x,f,z),points,n,color=c,**kw)


def wheel(p,x,f,r,s):
    p.mover(x,f,r,giro=90*s)
    if p.sencilla:
        disc(p,L,0,-.028,0,r,.065,DARK,18)
    else:
        p.torno(L,(0,-.038,0),[(r*.734,0),(r*.954,.007),(r,.022),(r,.059),(r*.941,.073),
                (r*.739,.072),(r*.734,0)],32,cabeceo=90,tapas=False,color=DARK)
        for j in range(6):
            box(p,I,0,0,0,.012,.017,r*1.539,STEEL,0,ladeo=30*j)
        disc(p,L,0,-.041,0,r*.189,.137,STEEL,20)
        disc(p,I,0,.096,0,r*.079,.028,'#726052',12)
    p.mover()


def cart(p,w,d,tint,h=.889):
    r = min(.209,w*.197)
    for s in S:
        wheel(p,s*(w/2-.041),-.11*d,r,s)
        box(p,I,s*w*.33,d*.362,.181,.038,.041,.361,STEEL)
        rail(p,I,(s*w*.367,-d*.473,h-.246),(s*w*.367,-d*.791,h+.044),.031,STEEL)
    box(p,L,0,0,(h+.307)/2,w-.151,d,h-.307,tint,.016)
    box(p,I,0,0,h-.027,w,d+.022,.054,STEEL)
    rail(p,I,(-w*.44,-d*.795,h+.044),(w*.44,-d*.795,h+.044),.042,DARK,14)
    if p.sencilla:
        return
    rail(p,I,(-w/2,-.11*d,r),(w/2,-.11*d,r),.054,STEEL,14)
    for s in S:
        box(p,I,s*(w/2-.086),d*.5,(h+.304)/2,.044,.039,h-.304,STEEL)
        for z in (.378,h-.131):
            disc(p,I,s*(w/2-.143),d/2,z,.014,.011,'#807d68',12)
        box(p,I,0,d/2,.567+s*.227,w-.128,.041,.034,STEEL)
    for i in range(4):
        box(p,H,-w*.239,.5*d+.001,.439+i*.029,w*.187,.009,.015,'#686b6b',.002)


def shade(p,x,f,z,r,colors=(R,Y,G,BLUE)):
    rail(p,I,(x,f,.01),(x,f,z+.045),.044,STEEL,12)
    n = 8
    for i in range(n):
        a,b = i*pi/4,(i+1)*pi/4
        def point(t,k,h):
            return x+k*r*sin(t),f+k*r*cos(t),z-h*r
        u,v = point(a,1,.382),point(b,1,.382)
        mid = point((a+b)/2,.892,.434)
        if p.sencilla:
            p.malla(FAB,[(x,f,z),u,v,point(a,.99,.511),point(b,.99,.511)],[(0,1,2),(1,3,4,2)],
                    color=colors[i%len(colors)])
            continue
        pts = [(x,f,z),point(a,.562,.12),point(b,.562,.12),u,mid,v,point(a,1,.49),
               point((a+b)/2,.91,.581),point(b,1,.49)]
        p.malla(FAB,pts,[(0,1,2),(1,3,4,2),(2,4,5),(3,6,7,4),(4,7,8,5)],color=colors[i%len(colors)])
        p.tubo(I,[(x,f,z-r*.508),point(a,.562,.142),u],.009,6,color=STEEL)
    if not p.sencilla:
        lathe(p,x,f,z-.061,DARK,[(.071,0),(.042,.085),(.016,.116)])


def cup(p,x,f,z,c,n=16):
    lathe(p,x,f,z,c,[(.036,0),(.052,.116),(.055,.129)],n)
    if not p.sencilla:
        lathe(p,x,f,z+.119,'#f9ead1',[(.056,0),(.056,.01)],n)
        lathe(p,x,f,z+.126,c,[(.05,0),(.044,.016)],n)
