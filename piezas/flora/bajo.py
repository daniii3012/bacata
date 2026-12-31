"""Vegetación a ras del sendero, del agua o del antejardín."""
from ramas import *
from obra import C

def rosette(p,h):
    b=Leaves(p)
    q=UP*max(.184,h-.452)
    p.tubo(M,[(0,0,-.102),q],[.114,.132],12,color='#62483d')
    for i in range(16 if b.far else 116):
        a=i*2.399
        z=b.r.uniform(.043,q.z)
        t=vec(a,.086,z)
        b.blade(t,t+vec(a,.136,-.208),.057,vec(a),b.r.choice(['#845e42','#563d28','#897057']),.182)
    for i in range(36 if b.far else 115):
        a=2.399*i
        t=b.r.uniform(.137,1.43)
        v=vec(a,cos(t)*.431,sin(t)*.438)
        b.blade(q,q+v,.068 if b.far else .041,(v+UP*.191).normalized(),
                b.r.choice(['#92a486','#c7cba4','#b6bf99','#d9dbbe']),.085)
    if h>1 and not b.far:
        for i in range(3):
            end=q+vec(i*2.399,.244,.587)
            rail(p,M,q,end,.016,'#887849',6)
            for a in range(11):
                b.blade(end,end+vec(a*.571,.053,.037*sin(a)),.019,UP,'#e3a42b')
    b.finish()
    fit(p,h,.087)


def stream(p,kind):
    b=Leaves(p)
    for j in range(5 if b.far else 17):
        a=2.399*j
        root=vec(a,.164*b.r.random(),-.024)
        if kind=='chusque':
            top=vec(a,.713,2.114+b.r.random()*.887)+Vector((.94,0,0))
            knee=root.lerp(top,.586)-Vector((.367,0,-.417))
            p.tubo(L,[root,knee,top],[.022,.019,.011],5,color='#8a924e')
            if not b.far:
                for i in range(3):
                    start=root.lerp(knee,.271+i*.261)
                    p.torno(M,start,[(.024,0),(.024,.026)],6,color='#615742')
            for i in range(2 if b.far else 4):
                start=knee.lerp(top,i*.25)
                b.twig(start,start+vec(a+2.27*i,.524,.191),knee,('#2f5438','#518843','#86a94b'),
                       .357,.177,count=4)
        else:
            axis=vec(a,.786,.886+.303*sin(6.813*j))
            for i in range(4 if b.far else 15):
                t=(i+1)/(4 if b.far else 15)
                v=root+axis*t+UP*(sin(pi*t)*.338)
                if i==0:
                    last=root
                b.add([last,last+vec(a+1.57,.012),v],UP,'#487340')
                last=v
                for s in S:
                    d=vec(a+s*.964,.207*(1.24-t),.077-.11*t)
                    b.blade(v,v+d,.049 if b.far else .023,(axis+UP).normalized(),
                            '#478347' if i%2 else '#739e49')
    b.finish()
    fit(p,3 if kind=='chusque' else 1.2,.024)


def water(p,reed):
    b=Leaves(p)
    n=(3 if b.far else 6) if reed else (3 if b.far else 5)
    for j in range(n*n):
        x,y=divmod(j,n)
        pos=Vector(((x+.5)*1.5/n-.75,(y+.5)*1.5/n-.75,0))
        for k in range((6 if b.far else 11) if reed else (6 if b.far else 14)):
            a=k*2.399+j
            norm=vec(a,.362,.811).normalized()
            if reed:
                end=pos+vec(a,.147*b.r.random(),b.r.uniform(.991,2.012))
                b.blade(pos,end,.034 if b.far else .017,norm,b.r.choice(['#466539','#6a7e41','#9a964d']),.013)
            else:
                end=pos+vec(a,.159*b.r.uniform(.55,1),b.r.uniform(.017,.107))
                b.blade(pos,end,.062,norm,b.r.choice(['#35673c','#548035','#709945']))
        if not b.far and not reed and j%4==1:
            q=pos+UP*.136
            rail(p,L,pos,q,.014,'#568247',4)
            for i in range(7):
                b.blade(q,q+vec(i*.897,.05,.058),.025,UP,'#be96e2')
    b.finish()
    if reed:
        fit(p,2,0)


def garden(p,kind,h,pal,flower=None):
    b=Leaves(p)
    if kind=='seto':
        for i in range(4):
            x=(i-1.5)*.375
            rail(p,M,(x,0,-.025),(x,0,.51),.064,'#61412b',5)
            b.mass(Vector((x,0,.416)),(.236,.264,.461),pal,29)
            if not b.far:
                for j in range(19):
                    a=j*2.399
                    base=Vector((x,0,.16+.418*b.r.random()))
                    end=base+vec(a,.246,.226)
                    b.twig(base,end,Vector((x,0,.368)),pal,.036,.369,count=4)
    else:
        for i in range(4 if b.far else 16):
            a=i*2.399
            start=vec(a,.078,0)
            end=vec(a,.25,.459+.169*sin(a*3))
            if kind=='agapanto':
                b.blade(start,end,.046,vec(a,.711,.661).normalized(),pal[i%2],.417)
            else:
                b.twig(start,end,Vector(),pal,.107,.412,count=6)
        for j in range(3 if b.far else 5):
            a=j*2.399
            q=vec(a,.192,h*(.741+.189*sin(a)))
            rail(p,L,(0,0,0),q,.014,'#456533',5)
            for j in range(6 if b.far else 32):
                v=vec(j*2.399,b.r.uniform(.33,1),b.r.uniform(-.277,1)).normalized()
                b.blade(q,q+v*(.125 if kind=='hortensia' else .088),.047 if kind!='agapanto' else .021,
                        (v+UP*.25).normalized(),b.r.choice(flower))
    b.finish()
    fit(p,h,.012)


def roots(p):
    for j in range(3):
        for k in range(3):
            a=0 if j!=1 else [9,-12,4][k]
            box(p,C,(j-1)*.6,(k-1)*.6,.025+.009*abs(a),.591,.591,.102,
                '#b3aea3' if k!=j else '#cbc4b1',.009,ladeo=a)
    for i in range(2 if p.sencilla else 7):
        x=.09*sin(i*3)
        p.tubo(M,[(x,-.9,.014),(x-.221,-.322,.093),(x+.046,.019,.152),
                  (x+.233,.576,.137),(.336*sin(i),.9,-.003)],
               [.045,.074,.081,.067,.021],6,color='#755542')


LOW={f'frailejon_{i+1}':lambda p,h=h:rosette(p,h) for i,h in enumerate((.6,1.4,2.4))}
LOW.update(chusque=lambda p:stream(p,'chusque'),helecho=lambda p:stream(p,'helecho'),
           junco=lambda p:water(p,True),buchon=lambda p:water(p,False),
           seto=lambda p:garden(p,'seto',.792,('#244038','#437752','#729653')),
           hortensia=lambda p:garden(p,'hortensia',.884,('#20533f','#497657','#8e9751'),('#94a3d9','#6b7ac3','#c196ce')),
           agapanto=lambda p:garden(p,'agapanto',.971,('#2d5543','#446348','#878c54'),('#575fa9','#9675e4')),
           novio=lambda p:garden(p,'novio',.677,('#22512f','#437d37','#619844'),('#cb1728','#f75140')),
           raices=roots)
