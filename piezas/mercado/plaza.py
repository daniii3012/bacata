"""Puestos con el borde de atención en f=0. Fondo hacia −f y altura desde el piso."""
from math import sin,cos,pi,sqrt,hypot,atan2,degrees
from random import Random
from obra import piece,bake,box,rail,frame,strip,disc,S,W,L,M,C,I,P,V
FAB,E,G,T='tela','enchape','luz','tierra'
OX,FE,AL,WOOD,OLD='#aa5632','#393333','#c5c6bf','#ba8045','#855238'
LEAF,PEAR,CREAM,RED,YOLK='#437844','#91aa39','#f7e6bf','#c32e1c','#ffb522'


def fruto(p,x,f,z,a,b,h,c,n=8,rings=3,m=L,taper=0,tilt=0,spot=False):
    """Dos polos, anillos de latitud y una posible mancha de maduración."""
    if p.sencilla:
        n,rings=5,1
    pts=[]
    for j in range(rings+2):
        t=-pi/2+j*pi/(rings+1)
        for i in range(1 if j in (0,rings+1) else n):
            rr=cos(t)*(1-taper*sin(t))
            u,v,up=a*rr*cos(2*pi*i/n),b*rr*sin(2*pi*i/n),h*sin(t)
            pts.append((x+u*cos(tilt)+up*sin(tilt),f+v,z+up*cos(tilt)-u*sin(tilt)))
    faces=[]
    for i in range(n):
        u,v=1+i,1+(i+1)%n
        faces.append((0,v,u))
        for j in range(rings-1):
            faces.append((u,v,v+n,u+n))
            u,v=u+n,v+n
        faces.append((u,v,len(pts)-1))
    p.malla(m,pts,faces,color=c,suave=88)
    if spot and not p.sencilla:
        me,mat,seed,col,wear,opt=p.partes[-1]
        propios=[col]*len(faces)
        for i in (2,5):
            propios[i]=tuple(x*k for x,k in zip(col,(.59,.38,.26)))
        p.partes[-1]=(me,mat,seed,propios,wear,opt)


def disco(p,x,f,z,r,h,c,n=18,m=L,top=1):
    p.torno(m,(x,f,z),[(r,0),(r*top,h)],n,color=c)


def hoja(p,u,v,w,c):
    x,f,z=u
    a,b,h=v
    d=hypot(a-x,b-f) or .001
    t,r=-(b-f)*w/d,(a-x)*w/d
    e,q,y=x*.55+a*.45,f*.55+b*.45,z*.55+h*.45+.24*w
    p.malla('hoja',[u,(e+t,q+r,y),(e,q,y+.49*w),(e-t,q-r,y),v],
            [(0,1,2),(0,2,3),(1,4,2),(2,4,3)],color=c,suave=28)


def lampara(p,x,f,h=2.5):
    rail(p,I,(x,f,h),(x,f,h-.263),.016,FE)
    disco(p,x,f,h-.322,.139,.104,FE,18,I,.31)
    fruto(p,x,f,h-.338,.064,.064,.082,'#ffdc92',12,4,G)


def puesto(p,w=3,d=1.8,h=.805,fondo=WOOD,mat=M):
    box(p,mat,0,-.449,h/2,w-.08,.811,h-.023,fondo,.022)
    box(p,M,0,-.413,h-.033,w,.826,.066,WOOD,.013)
    for s in S:
        box(p,P,s*(w/2-.045),-.762,1.259,.061,.065,2.518)
    box(p,P,0,-.762,2.479,w,.081,.081)
    box(p,M,0,-d+.182,.958,w-.027,.362,.116,OLD)
    box(p,M,0,-d+.044,.46,w-.031,.088,.92,OLD)
    lampara(p,0,-.737)
    if p.sencilla:
        for j in range(2):
            box(p,M,0,-d+.19,1.407+j*.375,w-.05,.357,.053,WOOD)
        return
    box(p,P,0,-.044,.133,w-.054,.053,.17)
    for j in range(2):
        box(p,M,0,-d+.19,1.407+j*.375,w-.05,.357,.053,WOOD)
    for s in S:
        box(p,M,s*(w/2-.051),-d+.045,1.045,.082,.09,2.09,WOOD)
        box(p,I,s*(w/2-.039),-d/2-.388,2.056,.044,d-.776,.045,FE)
    if mat==M:
        for j in range(round(w*6)):
            box(p,M,(j+.5)*w/round(w*6)-w/2,-.035,.427,.139,.031,.598,WOOD if j%4 else OLD)
    for s in S:
        disc(p,I,s*(w-.34)/2,-.011,.158,.013,.008,FE,10)


def frutas(p):
    puesto(p)
    rng=Random(317)
    cultivos=[
        (.061,.052,.078,('#ffad1e','#ef7325','#ec4730','#f4be28')),
        (.045,.045,.043,('#f7920b','#fddd3e','#e96b10')),
        (.043,.044,.058,('#ec7e1c','#eea534','#ffbd39')),
        (.026,.026,.027,('#ffce36','#e5910a','#f59410')),
        (.031,.035,.082,('#c5c653','#e4c86b','#dddb72')),
        (.099,.086,.142,('#769444','#73a146','#a2b84d'))]
    for i,(a,b,h,pal) in enumerate(cultivos):
        x=(i-2.5)*.48
        box(p,M,x,-.432,.94,.467,.714,.169,OLD,.006,cabeceo=12)
        if not p.sencilla:
            for s in S:
                box(p,M,x+s*.226,-.443,1.011,.02,.723,.157,WOOD,.003,cabeceo=12)
            box(p,M,x,-.054,.898,.462,.03,.181,WOOD)
        if p.sencilla:
            box(p,L,x,-.471,1.097,.437,.62,.279,pal[0],0,afina=(.52,.67))
            for j in range(6):
                u=x+.112*(j%3-1)
                fruto(p,u,-.149-.271*(j//3),1.084+.151*(j//3),.084,.095,.089,pal[j%len(pal)])
            continue
        nx=(3,4,4,7,5,2)[i]
        nf=(5,5,5,8,6,3)[i]
        for j in range(nf):
            for k in range(nx):
                r=rng.uniform(1.015,1.141) * (1.05,1.2,1.21,1.23,1.143,1)[i]
                u=x+(.42 if i!=3 else .38)*((k+.5)/nx-.5)
                f=-.072-.665*(j+.5)/nf
                z=1.026+h*r*.692-.21255*(f+.432)+.038*min(k,nx-1-k,j,nf-1-j)
                if i==5 and not k and not j:
                    continue
                fruto(p,u,f,z,a*r,b*r,h*r,rng.choice(pal),(10,8,8,7,8,11)[i],
                      (4,3,3,2,3,4)[i],L,(.118,0,.053,.013,.12,.222)[i],
                      rng.uniform(-.36,.36),rng.random()<.17)
                if i==5:
                    for k0 in range(8):
                        ang=k0*2.4
                        y=h*r*(k0-3.5)/5
                        d=sqrt(1-(y/(h*r))**2)
                        disco(p,u+a*r*d*cos(ang),f+b*r*d*sin(ang),z+y,.009,.024,'#72853c',5,L,.116)
    # Media guanábana. Corte de pulpa con las semillas orientado al pasillo.
    disc(p,L,1.081,-.19,1.126,.125,.137,'#719846',28)
    disc(p,L,1.081,-.064,1.126,.111,.02,'#fff4cf',26)
    if not p.sencilla:
        for j in range(10):
            a=j*2.399
            r=.028+.0058*j
            fruto(p,1.081+r*cos(a),-.044,1.126+r*sin(a),.008,.005,.014,'#352823',6,2,tilt=a)
    for j in range(2):
        for i in range(6):
            x=(i-2.5)*.438
            z=1.434+.375*j
            fruto(p,x,-1.577,z+.135,.157,.143,.15,'#779c38' if (i+j)%2 else '#e6ac20',12,4,taper=.174)


def hierbas(p):
    puesto(p,1.5,1.5,.783,OLD)
    rng=Random(911)
    for i in range(6):
        x=(i-2.5)*.243
        f=-.778 if i%2 else -.697
        z=2.21+.104*sin(2.317*i)
        rail(p,FAB,(x,f,z),(x,f,2.49),.012,'#caab82')
        pal=('#43622f','#869438','#749a4f','#365e42','#929c3b','#628753')
        if p.sencilla:
            fruto(p,x,f,z-.244,.125,.116,.248,pal[i],taper=.26)
            continue
        for j in range(9):
            a=2.399*j
            u,v=x+.107*cos(a),f+.113*sin(a)
            h=rng.uniform(.304,.624)
            rail(p,'hoja',(x,f,z),(u,v,z-h),.008,PEAR,5)
            for k in range(8):
                d=(k+1)/9
                t=a+k*2.55
                r=.062+.048*sin(d*pi)
                b=(x+(u-x)*d,f+(v-f)*d,z-h*d)
                hoja(p,b,(b[0]+r*cos(t),b[1]+r*sin(t),b[2]-.064),.021,pal[(i+k//4)%6])
        disco(p,x,f,z-.094,.042,.028,'#a37f4d',16,FAB)
    for i in range(7):
        x=(i-3)*.165
        for j in range(2 if not p.sencilla else 1):
            f=-.137-.143*j
            h=.143+.122*rng.random()
            disco(p,x,f,.789,.054,h,('#c83626','#ffaf30','#87395a','#4b9087')[(i+j)%4],20)
            if not p.sencilla:
                rail(p,M,(x,f,.784+h),(x,f,.802+h),.008,FE)
    for i in range(3):
        x=(i-1)*.35
        disco(p,x,-.511,.782,.118,.187,OX,20,L,1.174)
        for j in range(5 if p.sencilla else 21):
            a=j*2.399
            r=.057+.136*j/21
            hoja(p,(x,-.511,.937),(x+r*cos(a),-.511+r*sin(a),1.481-.014*j),.041,
                 ('#699741','#84ab57','#42673c')[j%3])
        disco(p,x,-.511,1.088,.093,.047,RED,18,FAB)
    if not p.sencilla:
        for i in range(9):
            disco(p,(i-4)*.146,-1.284,1.434,.049,.197,'#7e5124',14)
            disco(p,(i-4)*.146,-1.284,1.624,.05,.04,CREAM,12)


def techo(p):
    """Tramo sobre los ejes de columna en x=±6, de f=0 a f=−3."""
    for s in S:
        box(p,'teja',3.612*s,-1.5,.621,4.958,3,.102,'#b8937a',.01,ladeo=14.036*s)
        box(p,I,1.242*s,-1.5,1.334,.096,3,.42,FE)
        box(p,V,.76*s,-1.5,1.621,1.241,3,.034,'#b6d4da',.002,ladeo=11*s)
        for f in (-.047,-1.5,-2.953):
            box(p,P,3.616*s,f,.493,4.966,.088,.141,ladeo=14.036*s)
        for j in range(3):
            box(p,M,(1.813+j*1.746)*s,-1.5,.918-j*.437,.092,3,.124,OLD)
        if not p.sencilla:
            for j in range(12):
                f=-(j+.5)*.25
                box(p,'teja',3.611*s,f,.676,4.949,.058,.061,'#c18c68',.013,ladeo=14.036*s)
            for j in range(5):
                box(p,I,.737*s,-.027-.733*j,1.594,1.418,.043,.06,AL,.006,ladeo=11*s)
    box(p,I,0,-1.5,1.811,.43,3,.041,AL)
    for s in S:
        for f in (-.1,-2.9):
            strip(p,I,s*1.21,1.432,0,1.794,f,.061,.058,FE)


PUESTOS=dict(frutas=frutas,hierbas=hierbas)
EDIFICIO=dict(techo=techo)
