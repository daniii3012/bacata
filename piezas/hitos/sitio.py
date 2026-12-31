"""Perfiles, cantería, vanos y control del costo del edificio ya repetido."""
from math import radians, sin, cos, pi, hypot, atan2, sqrt, degrees, tan, acos
from obra import M, I, L, V, H, C, S, W, P, box, frame, disc, rail, strip, sweep, piece, bake
from oficio import arch, panel, handle
import montaje

K, U, B, T = 'canteria','panete','ladrillo','teja'
GOLD, CREAM, GRAY, DARK = '#e6ba7c','#ffe8c5','#afa99e','#292832'
OAK, COPPER, SOOT = '#733c20','#688779','#342c27'


def construir(site):
    pieces = [piece(site.PREFIX+n,fn,pared=False,piso=True) for n,fn in site.PARTS.items()]
    bake(site.NAME,pieces,lambda n:(8000,1200), columns=4, pitch=site.PITCH)


def wall(p,w,h,d=1,c=CREAM,m=K,x=0,z=0,f=0,b=.018):
    box(p,m,x,f-d/2,z+h/2,w,d,h,c,b)


def band(p,w,z,h=.4,c=CREAM,m=K,f=.24,x=0,bevel=.023):
    if p.sencilla:
        wall(p,w,h,f+.13,c,m,x,z,f)
        return
    for a,b,k,col in [(0,.22,.68,c),(.22,.67,.45,c),(.67,.8,.81,c),(.8,1,1,c)]:
        wall(p,w,h*(b-a),k*f+.13,col,m,x,z+a*h,k*f,min(bevel,.051*h))


def shaft(p,x,f,z,r,h,c=CREAM,m=K,n=24):
    """Basa ática de altura r, fuste con éntasis y ábaco de remate."""
    box(p,m,x,f,z+.106*r,2.46*r,2.46*r,.212*r,c,0)
    if p.sencilla:
        profile = [(1.2*r,.205*r),(r,r),(.937*r,h-1.28*r),(1.22*r,h-.15*r)]
        n = 14
    else:
        profile = [(k*r,t*r) for k,t in [(1.14,.209),(1.206,.256),(1.22,.355),
                   (1.167,.441),(1.075,.47),(.994,.59),(.984,.698),
                   (1.068,.743),(1.115,.81),(1.088,.916),(1,1)]]
        profile += [(r,.31*h),(.941*r,h-1.36*r),(1.061*r,h-1.28*r),
                    (.972*r,h-1.11*r),(1.243*r,h-.441*r),(1.264*r,h-.195*r)]
    p.torno(m,(x,f,z),profile,n,color=c,tapas=False)
    box(p,m,x,f,z-.103*r+h,2.56*r,2.56*r,.206*r,c,0)


def courses(p,w,h,f=0,c=CREAM,x=0,z=0,step=.5):
    """Junta de 1 cm sobre el paramento de fondo, llagas a media pieza."""
    if p.sencilla:
        return
    for i in range(round(h/step)):
        bottom = z+i*step
        left, right = x-w/2, x+w/2
        if bottom>=6:
            box(p,K,x,f+.001,bottom,w,.006,.02,'#a09683',0)
            continue
        count = max(1,round(w/1.156))
        a = left
        while a<right-.001:
            b = min(right,a+w/count*(.5 if i%2 and a==left else 1))
            box(p,K,(a+b)/2,f+.004,bottom+step/2,b-a-.017,.012,step-.016,c,0)
            a = b


def gable(p,half,base,rise,front,back,c,m=K):
    p.placa(m,(0,back,base-.076),[(-half,0),(half,0),(0,rise+.076)],front-back,
            color=c,bisel=0)


def cross(p,x,f,z,h,c=SOOT):
    box(p,I,x,f,z+h/2,h*.067,h*.068,h,c)
    box(p,I,x,f,z+h*.68,h*.586,h*.071,h*.079,c)


def archway(p,x,z,r,h,f=0,c=CREAM,m=K,wood=False,point=.0,width=.182,depth=.248,n=36):
    """h llega al arranque. El centro de cada mitad se aparta r*point del eje."""
    theta = acos(point/(1+point))
    count = max(4,n//6) if p.sencilla else n//2
    def pt(j,t,side):
        a = j/count*theta
        return x+side*((r*(1+point)+t)*cos(a)-point*r), z+h+(r*(1+point)+t)*sin(a)
    outline = [(x-r,z),(x+r,z)]+[pt(j,0,1) for j in range(count+1)]+[pt(j,0,-1) for j in range(count-1,-1,-1)]
    if wood:
        p.placa(M,(0,f-.181,0),outline,.131,bisel=0,color=OAK)
    else:
        p.malla(V,[(u,f-.041,v) for u,v in outline],[tuple(range(len(outline)))])
        me = p.partes[-1][0]
        for idx,loop in enumerate(me.loops):
            u,_,v = me.vertices[loop.vertex_index].co
            me.uv_layers[0].data[idx].uv = (.5+(u-x)/(2*r),(v-z)/(h+r*sqrt(1+2*point)))
    section = [(0,-.083),(0,depth), (width,depth),(width,-.083)]
    if not p.sencilla:
        section = [(0,-.083),(0,depth*.75),(.22*width,depth),(.34*width,depth),
                   (.44*width,depth*.81),(.81*width,depth*.81),(width,depth),(width,-.083)]
    for side in S:
        rows = []
        for j in range(-1,count+1):
            row = []
            for t,d in section:
                u,v = pt(max(0,j),t,side)
                if j==count:
                    u,v = x,z+h+sqrt((r*(1+point)+t)**2-(r*point)**2)
                row.append((u,f+d,z if j==-1 else v))
            rows.append(row)
        if side<0:
            left = rows
        else:
            sweep(p,left+rows[::-1][1:],c,(0,2),m)
    if wood:
        for s in S:
            box(p,M,x+s*r*.494,f-.028,z+h*.498,r*.968,.088,h*.996,OAK)
            if not p.sencilla:
                for k in range(3):
                    panel(p,M,x+s*r*.5,f+.015,z+h*(k+.5)/3,r*.871,h*.29,.094,'#8e4f2e')
                handle(p,x+s*r*.123,f+.115,z+1.42,1.65,'#8c723e')
        box(p,M,x,f+.053,z+h*.512,.081,.095,h*1.022,'#562912')
    else:
        box(p,m,x,f+.021,z+h*.5,r*.093,.132,h,c)
        box(p,m,x,f+.022,z+h*.963,2*r,.151,r*.095,c)


def tent(p,w,d,z,h,c=COPPER,m=L,x=0,f=0,top=.015):
    sweep(p,[[(x+s*w*a/2,f-d/2+k*d*a/2,v) for s,k in ((-1,1),(1,1),(1,-1),(-1,-1))]
             for a,v in [(1,z),(top,z+h)]],c,(0,),m)


def roundel(p,x,f,z,r,c=CREAM,m=K,spokes=12):
    disc(p,L,x,f,z,r,.108,'#314154',40)
    a = 6 if p.sencilla else spokes
    for j in range(a):
        t = 2*pi*j/a
        box(p,m,x+.568*r*sin(t),f+.144,z+.568*r*cos(t),r*.057,.117,r*.807,c,
            0 if p.sencilla else .014,ladeo=degrees(t))
        if not p.sencilla:
            disc(p,'luz',x+.687*r*sin(t+pi/a),f+.115,z+.687*r*cos(t+pi/a),.089*r,.022,
                 ('#d2b264','#986659','#6186a4')[j%3],14)
    for radius, width in [(r,.129*r),(.201*r,.068*r)]:
        p.torno(m,(x,f+.176,z),[(radius-width/2,-.152),(radius+width/2,-.152),
                (radius+width/2,.122),(radius-width/2,.122),(radius-width/2,-.152)],
                24 if p.sencilla else 52,cabeceo=90,tapas=False,color=c)
