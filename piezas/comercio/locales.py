from vitrina import *


def clothes(p):
    shell(p,'#c2b5aa')
    for j in range(3):
        z = .416+j*.837
        rail(p,I,(-1.398,-.946,z+.698),(1.398,-.946,z+.698),.027,STEEL)
        for i in range(5):
            hanger(p,(i-2)*.53,-.939+.064*(i%2),z,.47,PALETTE[(2*i+j)%8] if i%2 else W,i%2)
    for s in S:
        p.mover(s*.925,-.042,.084,giro=-s*13)
        dummy(p,s==1)
        p.mover()
        box(p,I,1.255*s,-.463,1.355,.053,.055,2.551,STEEL)
        for j in range(4):
            box(p,M,1.171*s,-.493,.541+j*.601,.423,.545,.043,'#bf8457')
            if not p.sencilla:
                for k in range(4):
                    box(p,FAB,s*1.171,-.471,.601+j*.601+k*.057,.353,.33,.059,
                        PALETTE[(j+3*k)%8],.018,giro=4*k-5)


def jug(p,x,f,z):
    turn(p,x,f,z,[(.166,0),(.163,.074),(.14,.091),(.151,.552),(.173,.582),
         (.163,.624),(.072,.671)],STEEL,24,I)
    if p.sencilla:
        return
    turn(p,x,f,z+.668,[(.035,0),(.041,.043)],DARK,20)
    for s in S:
        box(p,L,x+s*.191,f,z+.508,.117,.043,.041,DARK)
    p.tubo(I,[(x,f+.14,z+.19),(x,f+.247,z+.187),(x,f+.247,z+.133)],.016,12,color='#a97e45')
    box(p,L,x,f+.229,z+.224,.087,.027,.022,DARK)


def bistro(p,x,f,z=0):
    turn(p,x,f,z,[(.211,0),(.192,.025),(.043,.083),(.044,.721)],STEEL,16,I)
    turn(p,x,f,z+.711,[(.28,0),(.282,.055)],'#bd8059',20,M)
    if not p.sencilla:
        for s in S:
            turn(p,x+s*.138,f,z+.768,[(.073,0),(.081,.017),(.042,.02),(.053,.12)],MILK,16)


def bakery(p):
    shell(p,'#ffc885',lights=False)
    box(p,M,.477,-.259,.353,1.744,.701,.603,'#b87e4f')
    box(p,I,.477,-.28,.673,1.768,.757,.054,STEEL)
    box(p,M,.47,-.923,1.009,1.862,.357,1.911,'#925732')
    jug(p,.922,-.798,1.971)
    for s in S:
        f = -.292
        turn(p,s*.68,f,2.698,[(.051,0),(.113,.031),(.111,.138)],'#ffe0a8',18,GLOW)
        turn(p,s*.68,f,2.786,[(.171,0),(.183,.043),(.06,.148)],'#98442e',22)
        # El marco describe el cuarto de círculo de la vitrina, con vidrio de fondo.
        n = 6 if p.sencilla else 26
        path = [(.477+s*.862,.116,.678)]+[(.477+s*.862,-.46+.576*cos(k*pi/(2*n)),.917+.576*sin(k*pi/(2*n)))
                for k in range(n+1)]+[(.477+s*.862,-.639,1.493)]
        p.tubo(I,path,.025,9,color=STEEL)
    p.lamina(V,(.477,-.638,1.077),1.684,.756)
    for z,f in [(.923,.105),(1.234,.006),(1.489,-.449)]:
        rail(p,I,(-.388,f,z),(1.344,f,z),.029,STEEL)
    for j in range(3):
        z=.711+.236*j
        f=-.111-.113*j
        box(p,I,.472,f,z,1.682,.311,.027,STEEL)
        for i in range(5):
            x=(i-2)*.321+.471
            c=('#c7742b','#f2b553','#e3933b')[j]
            if p.sencilla:
                box(p,L,x,f,z+.074,.271,.194,.132,c)
                continue
            turn(p,x,f,z+.014,[(.105,0),(.126,.043),(.101,.087),(.065,.116)],c,14)
            for k in range(3):
                box(p,L,x+.046*(k-1),f,z+.133,.018,.09,.011,'#ffe29b',0,giro=26)
    for j in range(2):
        bistro(p,-.904,-.745+j*.671,.076)
    if not p.sencilla:
        for i in range(5):
            x = -.09+i*.208
            turn(p,x,-.914,1.966,[(.064,0),(.065,.318),(.04,.403)],'#eda449',12,ladeo=8)


SHOPS = dict(local_ropa=clothes,panaderia=bakery)
