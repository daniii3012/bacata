"""Ramillas, masas de copa y troncos. Ejes x, salida y altura, en metros."""
from math import sin,cos,pi,sqrt,atan2,degrees
from random import Random
from mathutils import Vector
from obra import M,L,box,rail,S
from taller import hexa

UP=Vector((0,0,1))
def vec(a,r=1,z=0):
    return Vector((r*cos(a),r*sin(a),z))


class Leaves:
    def __init__(self,p):
        self.r=Random(p.nombre)
        self.p=p
        self.far=p.sencilla
        self.vertices,self.faces,self.colors,self.normals=[],[],[],[]

    def add(self,pts,n,c):
        i=len(self.vertices)
        self.vertices.extend(pts)
        self.faces.append(tuple(range(i,i+len(pts))))
        self.colors.append(hexa(c))
        self.normals.append((self.p.marco.to_3x3()@Vector((n.x,-n.y,n.z))).normalized())

    def finish(self):
        if not self.faces:
            return
        p=self.p
        p.malla('hoja',self.vertices,self.faces,corrido=False)
        me,m,tint,_,marks,_=p.partes[-1]
        p.partes[-1]=(me,m,tint,self.colors,marks,self.normals)

    def blade(self,start,end,width,n,c,droop=.13):
        d=end-start
        side=d.cross(n).normalized()*width
        if side.length<.00001:
            side=d.cross(Vector((.52,.73,.379))).normalized()*width
        middle=start+d*.436+UP*(droop*d.length)
        self.add([start,middle+side,end,middle-side] if self.far or self.r.random()<.78 else
                 [start,middle+side,start+.81*d+side*.64+UP*(droop*.8*d.length),end,
                  start+.38*d-side*.93+UP*(droop*.41*d.length)],n,c)

    def twig(self,root,tip,rad,pal,slope=0,thin=.34,flower=None,count=5):
        """Pecíolos alternos sobre una misma ramita. La luz sigue la masa."""
        r=self.r
        d=tip-root
        level=d.cross(UP).normalized()
        if level.length==0:
            level=vec(.0)
        side=level*d.length*.023
        self.add([root-side,root+side,tip],UP,pal[0])
        for j in range(count):
            t=(j+1)/count
            pt=root+d*t
            n=(pt-rad+UP*(.05*d.length)).normalized()
            hue=pal[2] if j==count-1 and n.z>0 and r.random()<.39 else pal[int(n.z>.0 or t>.74)]
            v=d*(.283 if j==count-1 else .156)+level*((-1)**j*.295*d.length)
            v+=UP*(r.uniform(-.14,.175)-slope)*d.length
            self.blade(pt,pt+v,thin*v.length,n,r.choice(flower) if flower and j>=3 else hue,.056)
        if flower:
            n=(tip-rad+UP*.01).normalized()
            for k in range(5):
                a=k*2*pi/5
                v=(vec(a)+n*.52+UP*sin(a*2+.54)*.67)*d.length*.259
                self.blade(tip,tip+v,v.length*.46,n,r.choice(flower),.22)

    def mass(self,center,radius,palette,num,slim=.329,fall=0,bloom=None,cover=.38):
        r=self.r
        cx,cy,cz=radius
        # Racimos abiertos alrededor de los extremos de las ramas. La versión
        # lejana agrupa las hojas de cada ramilla en dos siluetas cruzadas.
        for i in range(9 if self.far else num):
            a=i*2.399+r.uniform(-.32,.32)
            z=r.uniform(-.963,.995)
            d=vec(a,sqrt(1-z*z),z)
            ray=Vector((cx*d.x,cy*d.y,cz*z))
            tip=center+ray*r.uniform(.65,1.03)
            flower=bloom and r.random()<cover
            if self.far:
                root=center-.125*ray
                for k in range(2):
                    q=tip+ray*(.11*k)-UP*(fall*cz)
                    dim=vec(a+1.49+.34*k,(.198 if slim<.22 else .307)*cx,-.086*cz) if k else UP*((.29 if slim<.22 else .417)*cz)+vec(1.23+a,.173*cy)
                    mid=root.lerp(q,.653)
                    self.add([root,mid+dim,q+ray*.397,mid-dim*.81],
                             d,r.choice(bloom) if flower and k else palette[int(d.z>-.2)])
            else:
                self.twig(center+ray*.093,tip,center,palette,fall,slim,bloom if flower else None)


def bark(p,base,h,r,colors,lean,peel=False):
    def trunk(t):
        return base+lean*t+vec(4*t,.103*r*sin(11*t),h*t)
    zs=[-.4/h,0,.16,.535,1] if p.sencilla else [-.4/h,0,.076,.16,.35,.53,.74,.88,1]
    def size(t):
        return r*(1-.708*max(t,0)+.437*max(0,1-abs(t)*10))
    p.tubo(M,[trunk(t) for t in zs],[size(t) for t in zs],14,color=colors[0])
    if not p.sencilla:
        for i in range(11):
            a=2.399*i
            t=.042+(i%4)*.084
            start=trunk(t)+vec(a,.914*size(t))
            end=trunk(t+.226)+vec(a+.17,size(t+.226)*1.025)
            mid=(start+end)*.5+vec(a,.117*r)
            w=vec(a+1.571,r*(.172 if peel else .064))
            pts=[end-w,end+w,mid+w*.74,mid-w*.92]
            if peel:
                start+=vec(a,.344*r,-.22*r)
            p.malla(M,pts+[start],[(0,1,2,3),(3,2,4)],color=colors[1+i%2])
        for a in (.709,3.913):
            q=trunk(.382)
            u=q+vec(a,r*1.29,r*.784)
            p.tubo(M,[q,u,u+vec(a,.047*r,.038*r)],[r*.383,r*.273,r*.219],12,color=colors[2])
    return trunk


def tree(p,h,w,pal,wood,form='round',bloom=None):
    b=Leaves(p)
    r=Random(p.nombre+"ramas")
    tall=form.startswith('gum')
    origin=Vector()
    lean=vec(r.random()*6,.056*h if tall else .037*h)
    if form=='fan':
        lean*=.15
    if form=='lean':
        lean=vec(.095,1.938)
    trunk=bark(p,origin,h*(.863 if tall else .782),.044*h if form=='rubber' else .022*h if tall else .024*h,
               wood,lean,tall or form=='purple')
    normal=form in ('round','purple','gum')
    count=10 if normal else 8
    if form=='rubber':
        for i in range(5):
            a=i*2.399
            p.tubo(M,[trunk(.114),vec(a,.49,.268),vec(a+.24,.911,.142),vec(a+.11,1.673,-.058)],
                   [.193,.178,.101,.039],7 if not b.far else 5,color=wood[0])
    if form=='yellow' and not b.far:
        for i in range(73):
            start=vec(2.399*i,r.uniform(.332,2.131),r.uniform(.009,.018))
            b.blade(start,start+vec(i,.058),.025,UP,r.choice(bloom))
    for j in range(count):
        a=2.399*j+.295
        t=j/(count-1)
        spread=(1-t**3)**.5
        width=w*r.uniform(.275,.397)
        height=h*(.576+.379*t if tall else .408+.514*t**.61)
        center=vec(a,w*.699*spread,height)+lean*.731
        if form=='lean':
            center.x+=w*(.193+t*.285)
            center.z-=abs(center.y)*.396
        if form=='rubber':
            center.z=h*(.423+.343*t)
            width*=1.35
        if form=='fan':
            center.z=h*(.469+.453*t)
            center.x*=.82
        if form=='cherry':
            center.z=h*(.442+.417*t)
            width*=1.17
        if form=='pepper':
            center.z=h*(.593+.304*t)
        if form=='yellow':
            center.x*=1.14
            center.z=h*(.529+.357*t)
        if form=='gum2':
            center.x+=w*(.54*t-.159)
        if form=='willow':
            center.z=h*(.634+.268*t)
        if form=='layers':
            center.z=h*(.511+.193*(j//3))
            width*=1.163
        q=trunk((.468 if tall else .31)+t*.486)
        knee=q.lerp(center,.503)+vec(a+.91,w*.066,-.025*h)
        p.tubo(M,[q,knee,center],[h*.0116,h*.007,h*.0028],7,color=wood[0])
        if not b.far:
            p.tubo(M,[knee,knee.lerp(center,.683)+vec(a+1.5,.169*w),
                     center+vec(a+1.489,.29*w,.023*h)],[.005*h,.003*h,.001*h],5,color=wood[2])
        amount = (18 if tall else 23) if normal else {'pepper':10,'willow':9,'layers':13,'yellow':15,'rubber':21}.get(form,17)
        narrow = {'pepper':.17,'fan':.222,'rubber':.398}.get(form,.169 if tall else .274)
        b.mass(center,(width,width*.899,h*(.068 if tall or form=="layers" else .116)),pal,
               amount,narrow,.373 if tall else .044,bloom,.664)
        if form=='pepper':
            curtain(b,center,width,pal,1.36,True)
        if form=="willow":
            curtain(b,center,width,pal,4.263)
    b.finish()
    fit(p,h)


def curtain(b,center,width,pal,fall,berries=False):
    for k in range(3 if b.far else 7):
        a=2.399*k+center.x
        delta=vec(a,.81*width,-fall*b.r.uniform(.65,1.26))
        top=center+vec(a,width*.63)
        end=center+delta
        n=(vec(a)+UP*.245).normalized()
        if b.far:
            b.add([center,top+vec(a+1.57,width*.23),end,top-vec(a+1.57,width*.19)],n,pal[1])
        else:
            if berries:
                b.twig(top,end,center,pal,.08,.146,count=7)
            else:
                mid=top.lerp(end,.467)+vec(a,.247)
                for u,v in [(top,mid),(mid,end)]:
                    b.twig(u,v,center,pal,.037,.131,count=5)
            if berries and k%2:
                for i in range(6):
                    start=top.lerp(end,.64+.028*i)
                    b.blade(start,start+vec(i,.056,-.046),.023,n,'#bf4229')


def fit(p,h,buried=.4):
    verts=[v for me,*_ in p.partes for v in me.vertices]
    high=max(v.co.z for v in verts)
    low=min(v.co.z for v in verts)
    for v in verts:
        v.co.z*= h/high if v.co.z>=0 else buried/-low
    for me,*_ in p.partes:
        me.update()
