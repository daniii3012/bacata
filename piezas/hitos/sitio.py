"""Perfiles, cantería, vanos y control del costo del edificio ya repetido."""
from math import radians, sin, cos, pi, hypot, atan2, sqrt, degrees, tan, acos
from obra import M, I, L, V, H, C, S, W, P, box, frame, disc, rail, strip, sweep, piece, bake
from oficio import arch, panel, handle
import montaje

K, U, B, T = 'canteria','panete','ladrillo','teja'
GOLD, CREAM, GRAY, DARK = '#e6ba7c','#ffe8c5','#afa99e','#292832'
OAK, COPPER, SOOT = '#733c20','#688779','#342c27'


def construir(site):
    # Los hitos grandes (los que fijan PESO) no guardan su .blend: se levanta de nuevo desde el .py en menos de un minuto.
    # Un lugar único puede traer sus propios topes y decir cuáles de sus piezas se apoyan en el piso.
    topes, sueltas = getattr(site,'LIMITES',{}), getattr(site,'SIN_PISO',())
    pieces = [piece(site.PREFIX+n,fn,pared=False,piso=n not in sueltas,alcance=getattr(site,'ALCANCE',{}).get(n,.55)) for n,fn in site.PARTS.items()]
    bake(site.NAME,pieces,lambda n:topes.get(n[len(site.PREFIX):],(8000,1200)), columns=4, pitch=site.PITCH, tope=getattr(site,'PESO',5_000_000), fuente=not hasattr(site,'PESO'))


def wall(p,w,h,d=1,c=CREAM,m=K,x=0,z=0,f=0,b=.018):
    box(p,m,x,f-d/2,z+h/2,w,d,h,c,b)


def band(p,w,z,h=.4,c=CREAM,m=K,f=.24,x=0):
    if p.sencilla:
        wall(p,w,h,f+.13,c,m,x,z,f)
        return
    for a,b,k,col in [(0,.22,.68,c),(.22,.67,.45,c),(.67,.8,.81,c),(.8,1,1,c)]:
        wall(p,w,h*(b-a),k*f+.13,col,m,x,z+a*h,k*f,min(.023,.051*h))


def shaft(p,x,f,z,r,h,c=CREAM,m=K,n=24):
    if p.sencilla:
        profile = [(1.31*r,0),(r,.088*h),(.9*r,.838*h),(1.26*r,h)]
        n = 14
    else:
        profile = [(1.31*r,0),(1.3*r,.046*h),(1.2*r,.08*h),(r,.11*h),
               (.857*r,.809*h),(.95*r,.835*h),(.89*r,.852*h),
               (1.166*r,.927*h),(1.325*r,h)]
    p.torno(m,(x,f,z),profile,n,color=c)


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
