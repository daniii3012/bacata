"""Gajos radiales de La Santamaría. Las dos testas de cada gajo apuntan al centro."""
from sitio import *

NAME, PREFIX, PITCH = 'santamaria','san_', (55,28)
A, R, UMBER, RED = radians(5), 46*cos(radians(5)), '#bf815b','#d09067'
WIDE = 2*R*tan(A)


def wedge(p,lo,hi,z,h,mat,c):
    pts = lambda r: [(s*r*tan(A),r-R,v) for s,v in [(-1,z),(1,z),(1,z+h),(-1,z+h)]]
    sweep(p,[pts(lo),pts(hi)],c,(1,2),mat)


def horse(p,x,f,z,w,h,entry=False):
    # El intradós rebasa la media circunferencia. Las jambas se acercan bajo el diámetro.
    a = -.356
    r = w/2
    n = 10 if p.sencilla else 44
    curve = [(x+r*cos(a+i*(pi-2*a)/n),z+h+r*sin(a+i*(pi-2*a)/n)) for i in range(n+1)]
    k = r*cos(a)
    p.placa(M if entry else L,(0,f-.069,0),[(x-k,z),(x+k,z)]+curve,
            .09,color=OAK if entry else DARK,bisel=0)
    arch(p,x,z+h,[(r,f),(r,f+.32),(1.224*r,f+.32),(1.224*r,f)],RED,24 if p.sencilla else 48,
         a,pi-a,B)
    for s in S:
        wall(p,.196*r,h+r*sin(a),.349,UMBER,B,x+s*(k+.092*r),z,f+.31)
        wall(p,.346*r,.147*r,.479,CREAM,K,x+s*(k+.088*r),z+h+r*sin(a)-.081*r,f+.426)
    if not p.sencilla:
        for j in range(15 if w>2 else 9):
            delta = (pi-2*a)/(15 if w>2 else 9)
            t = a+(j+.5)*delta
            arch(p,x,z+h,[(r,f+.309),(r,f+.358),(1.224*r,f+.358),(1.224*r,f+.309)],
                 CREAM if j%2 else UMBER,3,t-.48*delta,t+.48*delta,K if j%2 else B)
        for j in range(-4,5):
            u = x+j*k/5
            height = h+sqrt(r*r-(u-x)**2)
            box(p,I,u,f+.071,z+height/2,.042,.052,height)
        if entry:
            for s in S:
                panel(p,M,x+.468*r*s,f+.034,z+h*.454,.848*r,h*.806,.1,'#924929')
                handle(p,x+.162*s,f+.145,z+1.589,1.74)
            wall(p,r*1.901,.159,.128,SOOT,I,x,z+h*.895,f+.177)


def merlon(p,x,f,z,w):
    wall(p,w,.677,.733,RED,B,x,z,f)
    wall(p,w*.774,.278,.681,UMBER,B,x,z+.676,f-.026)
    wall(p,w*.522,.249,.659,RED,B,x,z+.953,f-.041)


def bay(p):
    wedge(p,R-2.364,R,0,13.8,B,UMBER)
    for z in (.44,6.876,13.29):
        wedge(p,R-.184,R+.241,z,.338,K,CREAM)
    horse(p,0,.049,.11,3.271,4.081)
    for i in (-1,0,1):
        horse(p,i*2.229,.048,8.249,1.491,2.419)
        if not p.sencilla:
            for j in range(3):
                box(p,B,i*2.229+(j-1)*.587,.14,12.582,.324,.263,.324,RED,giro=0,ladeo=45)
    for s in S:
        wall(p,.541,13.821,.568,RED,B,s*3.682,0,.356)
    for j in range(5):
        merlon(p,(j-2)*WIDE/5,.262,13.798,.908)


def seating(p):
    n = 9 if p.sencilla else 24
    for j in range(n):
        wedge(p,24+18*j/n,24+18*(j+1)/n,.042,1.716+10.481*(j+1)/n,
              'laja','#b28b6c' if j%3 else '#bfa38e')
    wedge(p,23.864,24.038,0,1.78,M,'#a03720')
    wedge(p,41.925,44.136,0,12.22,B,UMBER)
    rail(p,I,(-3.61,41.735-R,13.083),(3.61,41.735-R,13.083),.083)
    for x in range(-3,4):
        box(p,I,x,41.735-R,12.637,.048,.056,.88)


def gate(p):
    wall(p,WIDE,18.04,1.852,RED,B,f=.728)
    horse(p,0,.776,.055,5.252,6.877,True)
    for z in (10.867,16.381,17.045):
        band(p,WIDE,z,.417,CREAM,K,f=1.143)
    for j in range(3):
        horse(p,(j-1)*2.324,.776,11.961,1.489,2.706)
    for j in range(5):
        merlon(p,(j-2)*1.641,.766,17.591,.961)
    if not p.sencilla:
        for i in range(15):
            box(p,K,(i-7)*.509,.781,10.379,.237,.214,.237,CREAM,0,ladeo=45)


def turret(p):
    wall(p,2.287,19.741,2.754,UMBER,B,f=1.491)
    for z in (.031,6.976,10.843,16.527,18.947):
        band(p,2.376,z,.426,CREAM,f=1.562)
    for z in (1.143,7.822,11.898):
        horse(p,0,1.517,z,1.291,3.942 if z<4 else 1.918)
    for j in range(2):
        merlon(p,(j-.5)*1.369,1.522,19.798,.963)


def arena(p):
    p.torno('tierra',(0,0,0),[(24,0),(24,.092)],72,color='#e6bd81')
    p.torno('laja',(0,0,.093),[(17.759,0),(18.078,0),(18.078,.015),(17.759,.015),(17.759,0)],
            72,tapas=False,color=CREAM)


PARTS = dict(gajo=bay,tendido=seating,portada=gate,torreon=turret,ruedo=arena)
