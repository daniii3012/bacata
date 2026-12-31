"""Torres del Parque. Cada terraza es la cubierta de un gajo más bajo."""
from sitio import *

NAME, PREFIX, PITCH = 'torres','tor_', (22,7)
CLAY, BRICK = '#ffd0a9','#ddac91'
A = tan(radians(10))


def wedge(p,lo,hi,z,h,c=CLAY,m=B):
    sweep(p,[[(s*r*A,r-21,z+v) for s,v in [(-1,0),(1,0),(1,h),(-1,h)]] for r in (lo,hi)],
          c,(1,),m)


def module(p):
    wedge(p,7.626,21,0,.216,'#d4b397',C)
    wedge(p,7.648,19.309,.211,2.789,CLAY)
    wedge(p,20.684,21,.216,.918,BRICK)
    p.lamina(V,(0,-1.642,1.605),5.269,2.441)
    wall(p,.126,2.613,.176,SOOT,L,0,.248,-1.553)
    if p.sencilla:
        return
    frame(p,L,0,-1.602,.363,5.394,2.518,.11,.119,SOOT)
    for s in S:
        x = 1.568*s
        wall(p,.087,2.423,.156,SOOT,L,x,.38,-1.522)
        wall(p,1.109,.796,.182,CLAY,B,s*2.089,.307,-1.446)
        for i in range(3):
            wall(p,.268,2.764,.327,CLAY,B,s*(3.111+i*.192),.221,-1.412+.59*i)
    wedge(p,20.63,21.069,1.134,.081,'#d8b498',C)
    for j in range(6):
        wall(p,.131,.21,.282,BRICK,B,x=-.782+j*.313,z=1.198,f=-.074)


def core(p):
    p.torno(B,(0,0,0),[(8.11,0),(8.11,3)],18 if not p.sencilla else 16,color=BRICK,suave=8)
    if not p.sencilla:
        for j in range(18):
            a = j*pi/9
            p.mover(8.078*sin(a),8.078*cos(a),giro=j*20)
            wall(p,.837,1.842,.152,SOOT,L,z=.647,f=.11)
            wall(p,1.016,.143,.234,CLAY,z=.576,f=.216,m=B)
        p.mover()


def terrace(p):
    wedge(p,7.6,21,0,.19,'#b4734c','tablon')
    wedge(p,20.726,21,.188,.86,CLAY)
    for s in S:
        box(p,B,s*2.451,-6.657,.604,.227,13.392,.853,BRICK,giro=-10*s)
    if not p.sencilla:
        for k in range(4):
            x = (k-1.5)*.857
            wall(p,.846,.506,.754,BRICK,B,x,.19,-.466)
            p.mata((x,-.812,1.105),(.452,.398,.374),63,.261,['#415d31','#7b8a45','#314820'],
                   '#a04834',7,semilla=k)


def stairs(p):
    wall(p,4.482,3,4.514,BRICK,B)
    for s in S:
        wall(p,.624,3,.843,CLAY,B,1.957*s,0,.534)
    if p.sencilla:
        wall(p,2.88,2.814,.17,SOOT,L,z=.116,f=.104)
        return
    for j in range(10):
        w = 3.316
        wall(p,w,.122,.417,CLAY,B,z=.3*j,f=.412)
        for i in range(8-j%2):
            wall(p,.19,.169,.321,BRICK,B,(i-(7-j%2)/2)*.399,.3*j+.124,.359,b=0)
        for s in S:
            wall(p,.129,3/10,.481,CLAY,B,s*2.171,j*.3,.486+j*.031)
    wall(p,4.543,.143,.681,CLAY,B,z=2.857,f=.613)


def crown(p):
    p.torno(B,(0,0,0),[(8.155,0),(8.155,.921),(7.728,.943),(7.72,.37)],32,
            color=CLAY,suave=11,tapas=False)
    wall(p,6.577,3,7.167,BRICK,B,f=3.596)
    box(p,C,0,0,2.906,6.951,7.568,.188,'#c59779')
    for s in S:
        wall(p,.636,1.818,.234,SOOT,L,s*1.824,.54,3.737)


def entry(p):
    wall(p,7.356,4.201,3.806,BRICK,B)
    p.lamina(V,(0,.071,1.7),4.366,3.341)
    frame(p,I,0,.159,0,4.426,3.48,.136,.214)
    for j in range(-1,2):
        wall(p,.119,3.408,.197,SOOT,I,x=j*1.16,f=.242)
    for s in S:
        x = s*.15
        rail(p,I,(x,.317,.79),(x,.317,1.741),.061,'#9e8d69',14)
        for z in (.862,1.652):
            rail(p,I,(x,.07,z),(x,.336,z),.056)
        for i in range(8):
            wall(p,.566,.188,.838,CLAY,B,x=s*2.967,z=1.011+.218*i,f=.516-i*.058)
        for j in range(2):
            box(p,'luz',s*(.624+j*.963),.686,3.374,.157,.146,.064,'#ffe29b')
    wall(p,7.471,.482,2.484,CLAY,B,z=3.391,f=1.684)
    band(p,7.591,3.861,.329,'#ecbd93',C,f=1.714)


def hiladas(build):
    """Cada cara vertical mide su U sobre la tangente y su V desde la losa."""
    def aplicar(p):
        build(p)
        for me,mat,*_ in p.partes:
            if mat != B:
                continue
            uv=me.uv_layers.active.data
            for face in me.polygons:
                nx,ny,nz=face.normal
                if abs(nz)>.2:
                    continue
                length=hypot(nx,ny)
                for i in face.loop_indices:
                    x,y,z=me.vertices[me.loops[i].vertex_index].co
                    uv[i].uv=((-ny*x+nx*y)/length,z-.216)
    return aplicar


PARTS = dict(gajo=module,nucleo=core,terraza=terrace,escalera=stairs,cubierta=crown,acceso=entry)
PARTS = {k:hiladas(fn) for k,fn in PARTS.items()}
