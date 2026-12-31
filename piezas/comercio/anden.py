"""Herrajes, lonas, luces y exhibición en el andén."""
from vitrina import *


def blade(p):
    for z in (.24,1.36):
        box(p,I,0,.107,z,.081,.273,.077)
        box(p,I,0,.014,z,.198,.042,.241)
        if not p.sencilla:
            for s in S:
                disc(p,I,.069*s,.043,z,.018,.023,STEEL,12)
    box(p,P,0,.581,.8,.219,.8,1.6)
    for s in S:
        box(p,GLOW,.112*s,.581,.8,.016,.694,1.481,'#9b5732')
    box(p,P,0,.971,.8,.249,.069,1.614)


def neon(p):
    box(p,L,0,.056,.4,1.498,.116,.794,'#20272c',.043)
    frame(p,I,0,.113,0,1.5,.8,.032,.061,DARK)
    if p.sencilla:
        p.tubo(GLOW,[(-.417,.146,.514),(-.311,.146,.192),(.167,.146,.192),(.283,.146,.514)],
               .026,6,color='#f68736',cerrado=True)
        rail(p,GLOW,(-.472,.144,.118),(.346,.144,.118),.041,'#27b7cc')
        return
    def tube(pts,c):
        p.tubo(GLOW,[(x,.157,z) for x,z in pts],.013,8,color=c)
    # Pocillo de tinto con plato, asa y dos hilos de vapor.
    cup = [(-.405+.327*(1-cos(i*pi/32)),.491-.302*sin(i*pi/32)) for i in range(33)]
    tube(cup,'#fa6133')
    tube([(-.399,.517),(.242,.517)],'#fab234')
    tube([(.214+.211*cos(j*pi/24),.397+.097*sin(j*pi/24)) for j in range(-12,13)],'#ef6634')
    tube([(x,.121+.143*x*x) for x in [i*.047 for i in range(-11,10)]],'#2bc6d1')
    for k in S:
        tube([(-.087+k*.101+.018*sin(j*.46),.562+.009*j) for j in range(19)],'#75c5be')
        box(p,I,k*.53,.129,.242,.036,.074,.411)


def banner(p):
    n=12 if p.sencilla else 40
    def position(i,v):
        u=i/n
        return (u*5.482-2.741, (.054+.013*sin(u*37))*sin(u*pi)+v*.038,
                v+.251*(2*u-1)**2+.012*sin(u*pi*8)*v)
    for lo,hi,c in [(0,.084,ROSE),(.084,.671,'#efb52c'),(.671,.755,SEA)]:
        pts = [position(i,v) for i in range(n+1) for v in (lo,hi)]
        p.malla(FAB,pts,[(i,i+2,i+3,i+1) for i in range(0,2*n,2)],color=c)
    for s in S:
        for z in (.021,.737):
            rail(p,I,(s*2.73,z*.038,z+.251),(s*3,.022,z+.329),.023,STEEL,8)
            if not p.sencilla:
                disc(p,I,s*2.676,.047,z+.228,.026,.016,'#c6a874',14)


def rack(p):
    for s in S:
        x=s*.704
        rail(p,I,(x,0,.056),(x,0,1.529),.037,STEEL,12)
        box(p,I,x,0,.068,.055,.607,.045,STEEL)
        if not p.sencilla:
            for k in S:
                p.mover(x,k*.236,.033,giro=90)
                disc(p,L,0,-.021,0,.037,.043,DARK,16)
                p.mover()
    rail(p,I,(-.744,0,1.527),(.744,0,1.527),.048,STEEL,14)
    rail(p,I,(-.711,0,.191),(.711,0,.191),.028,STEEL)
    for j in range(8):
        p.mover((j-3.5)*.161,0,.655,giro=69)
        hanger(p,0,0,0,.603,PALETTE[j] if j%2 else W,j%2)
    p.mover()


def awning(p):
    for s in S:
        x=1.273*s
        box(p,I,x,.032,.257,.103,.094,.536,STEEL)
        rail(p,I,(x,.04,.061),(x,1.116,.146),.041,STEEL,10)
        rail(p,I,(x,.044,.511),(x,.666,.111),.04,STEEL,10)
    rail(p,I,(-1.5,1.198,.166),(1.5,1.198,.166),.054,STEEL,12)
    for i in range(10):
        c = '#e8b753' if i%2 else '#c04929'
        x = (i-4.5)*.3
        box(p,FAB,x,.616,.436,.3,1.369,.047,c,.007,cabeceo=24)
        if p.sencilla:
            p.malla(FAB,[(x+u,1.24,v) for u,v in [(-.15,-.016),(.15,-.016),(.15,.167),(-.15,.167)]],
                    [(0,1,2,3)],color=c)
        else:
            arc = [(.15*cos(j*pi/14),.049-.075*sin(j*pi/14)) for j in range(15)]
            p.placa(FAB,(x,1.223,0),arc+[(-.15,.177),(.15,.177)],.029,color=c,bisel=.003)


CALLE = dict(aviso_bandera=blade,aviso_neon=neon,pasacalle=banner,maniqui=dummy,
             maniqui_pose=lambda p:dummy(p,pose=True),maniqui_media=lambda p:dummy(p,True),perchero=rack,toldo=awning)
