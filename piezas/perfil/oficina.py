"""Fachadas en metros. El cero de salida es la línea exterior del muro."""
from math import sin,cos,pi,atan2,degrees,hypot,radians
from obra import piece,bake,box,rail,frame,disc,sweep,strip,P,I,L,C,V,M,S,W,H
from random import Random

K,B,G='canteria','ladrillo','luz'
LIME,GRAY,INK,ALU,SEA='#ecdfc7','#b3b0aa','#262831','#9fa8ad','#3c595a'


def lite(p,x,f,z,w,h,tint=W):
    p.lamina(V,(x,f,z+h/2),w,h,color=tint)


def rain(p,w,f,z):
    if p.sencilla:
        return
    rng=Random(p.nombre)
    for i in range(6):
        h=rng.uniform(.038,.183)
        x=(-1 if i<3 else 1)*(w/2-rng.uniform(.112,.27))
        box(p,C,x,f+.001,z-h/2,.013+.011*(i%3),.005,h,'#968f84',0,afina=(1.77,1))


def glazing(p,x,f,z,w,h,n=3,al=INK):
    if p.sencilla:
        lite(p,x,f,z,w,h)
        return
    for j in range(n):
        u=x-w/2+w*(j+.5)/n
        lite(p,u,f,z,w/n,h,'#b1c5c9' if j==1 else W)
        box(p,I,u-w/n*.5,f,z+h/2,.061,.12,h,al)
        box(p,L,u-w/n*.5+.034,f+.009,z+h/2,.014,.018,h,'#473934',0)
    box(p,I,x+w*.5-.017,f,z+h/2,.05,.098,h,al)
    for t in (.031,h-.031):
        box(p,I,x,f,z+t,w,.097,.062,al)


def band(p):
    box(p,C,0,-.276,.589,3,.552,1.178,GRAY,.012)
    box(p,C,0,-.385,3.31,3,.644,.18,GRAY)
    glazing(p,0,-.189,1.164,3,2.066)
    if p.sencilla:
        box(p,I,0,-.17,2.279,.076,.092,2.053,INK)
        return
    box(p,K,0,-.031,1.124,3,.346,.093,LIME)
    rain(p,3,0,1.074)
    box(p,I,0,-.171,2.827,3,.136,.083,INK)


def grid(p):
    for s in S:
        box(p,C,1.372*s,-.322,1.7,.256,.644,3.4,'#cec5b5',.017)
        box(p,C,0,-.317,1.7+s*1.541,2.508,.634,.318,'#cec5b5',.015)
    glazing(p,0,-.6,.311,2.524,2.778,2)
    if not p.sencilla:
        rain(p,2.478,0,.31)
        box(p,I,0,-.55,2.31,2.511,.107,.077,INK)


def plant(p,x,f):
    p.torno(K,(x,f,0),[(.235,0),(.307,.512),(.317,.592)],18,color=LIME)
    for j in range(4 if p.sencilla else 11):
        a=2.399*j
        start=(x,f,.542)
        tip=(x+.298*cos(a),f+.289*sin(a),1.113+.357*sin(5.31*j))
        if not p.sencilla:
            rail(p,L,start,tip,.017,'#385138',6)
        for i in range(1 if p.sencilla else 5):
            u,v,z=tip[0],tip[1],tip[2]-i*.072
            d=.195*cos(a+1.19*i)
            e=.203*sin(a+1.19*i)
            p.malla('hoja',[(u,v,z),(u+.43*d-.33*e,v+.43*e+.33*d,z+.067),
                    (u+d,v+e,z+.037),(u+.49*d+.31*e,v+.49*e-.31*d,z+.052)],[(0,1,2,3)],
                    color='#416c48' if j%2 else '#729155')


def revolving(p):
    for z in (.021,3.115):
        p.torno(I,(0,-.932,z),[(1.413,0),(1.413,.091 if z<1 else .271)],
                48 if not p.sencilla else 18,color=ALU)
    rail(p,I,(0,-.932,.1),(0,-.932,3.19),.129,ALU,18)
    for j in range(3):
        p.mover(0,-.932,0,giro=120*j-17)
        lite(p,.692,0,.134,1.22,2.954,'#b1cbda')
        frame(p,I,.692,0,.111,1.276,3.003,.048,.094,ALU)
        if not p.sencilla:
            box(p,I,.681,.074,1.067,1.216,.047,.069,'#ba9259')
            for k in range(4):
                disc(p,L,1.041-.026*k,.014,1.302+.052*sin(k),.011,.005,'#81959e',10)
            for k in (.178,2.914):
                disc(p,I,1.31,.049,k,.014,.006,INK,12)
        p.mover()
    for s in S:
        p.torno(I,(0,-.932,.109),[(1.339,0),(1.387,0),(1.387,3.008),(1.339,3.008),(1.339,0)],
                24 if not p.sencilla else 10,arco=(90*s+54,90*s+126),color=ALU,tapas=False)


def lobby(p):
    box(p,K,0,-2.513,3.4,6,.162,6.8,'#bcac99')
    for z in (.029,6.733):
        box(p,K,0,-1.031,z,6,3.033,.124,LIME)
    for s in S:
        box(p,K,s*2.872,-1.236,3.4,.256,2.64,6.8,LIME)
        box(p,I,s*1.516,-.172,1.736,.131,.21,3.465,ALU)
        plant(p,s*2.138,-.432)
        lite(p,s*2.17,-1.311,1.284,1.158,2.166)
    box(p,I,0,-.321,3.491,5.673,.733,.316,ALU)
    glazing(p,0,-.354,3.647,5.636,3.02,6,ALU)
    box(p,K,0,-2.185,.578,4.1,.472,1.156,'#856952')
    box(p,K,0,-2.089,1.146,4.32,.699,.113,LIME)
    for s in S:
        rail(p,I,(s*1.671,-.944,5.331),(s*1.671,-.944,6.73),.026,ALU)
    box(p,G,0,-.944,5.31,3.647,.257,.107,'#ffe8b7')
    if not p.sencilla:
        for s in S:
            box(p,G,1.983*s,-.441,3.318,.903,.135,.074,'#fff5d4')
            box(p,I,s*1.546,-2.161,1.378,.585,.087,.34,INK)
    revolving(p)


FACADE=dict(franja=band,reticula=grid)
STREET=dict(vestibulo=lobby)

def curtain(p):
    box(p,C,0,-.327,.147,3,.553,.294,GRAY)
    for i in range(3):
        u=i-1
        box(p,I,u-.46,-.073,1.7,.08,.144,3.4,ALU)
        if p.sencilla:
            lite(p,u,-.102,.286,1,3.114)
            continue
        lite(p,u,-.102,.282,1,2.161,'#cbdcdf' if i==1 else W)
        box(p,I,u,-.079,2.411,1,.088,.059,ALU)
        p.mover(u,-.1,3.365,cabeceo=-13 if i==2 else 0)
        lite(p,.023,0,-.938,.937,.937)
        frame(p,I,.027,.018,-.935,.928,.932,.041,.067,ALU)
        box(p,L,.02,.019,-.887,.881,.042,.013,'#564d46')
        p.mover()
    rain(p,3,-.05,.268)


def shade(p):
    glazing(p,0,-.273,.15,3,3.25,4,ALU)
    box(p,C,0,-.27,.084,3,.544,.168,GRAY)
    for x in (-1,0,1):
        box(p,I,x,.014,1.732,.089,.688,3.335,LIME,.01,giro=-27)
        if not p.sencilla:
            for z in (.413,3.021):
                box(p,I,x,-.23,z,.17,.286,.066,ALU)
                disc(p,I,x+.024,-.081,z,.018,.016,INK)
    rain(p,3,.002,.155)


def pier(p):
    box(p,B,-1.185,-.271,1.7,.63,.542,3.4,'#d7ab92')
    box(p,B,.315,-.297,.34,2.37,.488,.68,'#e6c4ad')
    box(p,C,.315,-.338,3.298,2.37,.448,.204,GRAY)
    glazing(p,.315,-.316,.661,2.37,2.545,2)
    box(p,I,.296,-.25,1.923,.068,.14,2.51,INK)
    if not p.sencilla:
        box(p,K,.311,-.149,.686,2.371,.462,.051,LIME)
        rain(p,2.32,-.053,.637)


def corner(kind):
    def build(p):
        if kind=='reticula':
            box(p,C,0,-.3,1.7,.6,.6,3.4,'#cec5b5',.024)
            if not p.sencilla:
                for z in (.278,3.104):
                    box(p,K,0,-.3,z,.625,.625,.07,LIME)
                rain(p,.6,0,.23)
            return
        z=1.178 if kind=='franja' else .294
        box(p,C,0,-.301,z/2,.6,.598,z,GRAY)
        box(p,I,.214,-.082,1.7,.159,.164,3.4,INK if kind=='franja' else ALU)
        for j in range(2):
            p.mover(.3 if j else 0,-.3 if j else 0,0,giro=j*90)
            lite(p,0,-.092,z,.6,3.4-z)
            box(p,I,-.263,-.075,1.7,.074,.136,3.4,ALU)
            if not p.sencilla:
                box(p,I,0,-.089,3.34,.57,.155,.102,ALU)
                rain(p,.57,-.002,z-.012)
            p.mover()
    return build


def canopy(p):
    box(p,C,0,1.2,.205,6,2.4,.196,LIME,.027)
    box(p,I,0,2.396,.16,6,.044,.206,ALU)
    for x in (-2.653,-1.61,-.56,.56,1.61,2.653):
        box(p,I,x,1.195,.101,.142,2.38,.152,ALU)
        for f in (.533,1.881):
            if not p.sencilla:
                p.torno(I,(x,f,.018),[(.097,0),(.097,.021)],24,color=INK)
            p.torno(G,(x,f,.011),[(.077,0),(.077,.018)],6 if p.sencilla else 24,color='#fff3d8')
    for s in S:
        rail(p,I,(s*2.61,2.027,.284),(s*2.61,0,1.428),.043,ALU,10)


def carpark(p):
    box(p,C,-.726,-2.978,-.54,4.55,6.066,.187,GRAY,cabeceo=12)
    for x in (-2.905,1.443):
        box(p,K,x,-2.984,-.391,.188,6.116,.214,LIME,cabeceo=12)
    box(p,K,2.274,-2.95,.197,1.452,5.9,.394,GRAY)
    box(p,B,2.266,-1.338,.851,1.387,1.9,.919)
    box(p,C,2.249,-1.342,3.287,1.5,2.223,.226,LIME)
    box(p,V,2.265,-1.344,2.221,1.28,1.806,1.931,'#a6bfcb')
    for s in S:
        for a in S:
            box(p,I,2.255+s*.632,-1.34+a*.901,2.233,.114,.092,1.865,INK)
    box(p,P,1.179,-.432,.57,.382,.431,1.14)
    box(p,I,-.724,-.195,1.054,4.016,.097,.149,'#eac260')
    disc(p,I,1.189,-.161,1.051,.138,.092,INK,10 if p.sencilla else 24)
    for i in range(8):
        box(p,I,-2.561+i*.466,-.195,1.054,.208,.099,.151,INK,0)
    if not p.sencilla:
        for j in range(16):
            box(p,I,-.691,-.66-j*.321,-.049-j*.0681,4.063,.086,.029,INK,cabeceo=12)
        for z in (1.311,2.922):
            box(p,I,2.256,-1.344,z,1.366,1.955,.092,INK)
        box(p,G,2.26,-.399,3.112,.827,.187,.082,'#ffe7c2')


def square(p):
    box(p,C,0,1.971,.308,6,1.782,.616,'#d5c8ba',.045)
    box(p,'tierra',0,1.972,.61,5.69,1.476,.121,'#604533')
    for s in S:
        box(p,I,s*1.62,2.712,.243,.104,.575,.486,INK)
    for j in range(5):
        box(p,'tablon',0,2.539+.101*j,.49,4.513,.094,.081,'#ac7650')
    for i in range(-3,4):
        p.mover(i*.777,1.816,.128,giro=48*i)
        plant(p,0,0)
    p.mover()
    rain(p,6,2.862,.582)


FACADE.update(cortina=curtain,parasol=shade,ladrillo=pier)
for style in ('cortina','franja','reticula'):
    FACADE['esquina_'+style]=corner(style)
STREET.update(marquesina=canopy,parqueadero=carpark,plazoleta=square)

def parapet(p):
    box(p,C,0,-.14,.378,3,.28,.756,GRAY)
    box(p,K,0,-.143,.752,3,.342,.093,LIME)
    for x in S:
        box(p,I,x,-.11,.894,.047,.047,.216,ALU)
    box(p,I,0,-.11,1.014,3,.071,.074,INK)
    rain(p,3,0,.686)


def vents(p,x,f,z,w,h,n):
    box(p,I,x,f,z,w,.099,h,INK)
    if not p.sencilla:
        frame(p,I,x,f+.039,z-h/2,w,h,.051,.123,ALU)
        for i in range(n):
            box(p,I,x,f+.068,z-h/2+(i+.5)*h/n,w-.066,.119,.039,ALU,cabeceo=32)


def motor(p):
    box(p,C,0,-2.248,1.669,5.82,4.327,3.338,GRAY,.029)
    box(p,K,0,-2.25,3.379,6,4.5,.242,LIME)
    for i in (-.282,1.682):
        vents(p,i,-.082,1.8,1.733,1.81,13)
    box(p,P,-2.066,-.061,1.147,1.27,.13,2.294)
    if not p.sencilla:
        frame(p,I,-2.066,.011,0,1.316,2.324,.072,.121,ALU)
        box(p,I,-1.65,.117,1.087,.213,.09,.057,INK)
        rain(p,5.77,-.084,3.2)


def cooler(p):
    for s in S:
        box(p,I,.87*s,-1.2,.232,.181,2.226,.464,INK)
    box(p,H,0,-1.2,1.121,2.4,2.377,1.38,'#bad2d1',.035)
    vents(p,0,-.043,1.13,2.068,1.066,13)
    p.torno(I,(0,-1.2,1.803),[(1.119,0),(.993,.326),(.911,.319),(.901,0)],10 if p.sencilla else 36,
            color=ALU,tapas=False)
    p.torno(I,(0,-1.2,1.814),[(.918,0),(.916,.022)],12 if p.sencilla else 32,color=INK)
    p.torno(I,(0,-1.2,1.881),[(.158,0),(.14,.208)],16,color=ALU)
    for j in range(7):
        p.mover(0,-1.2,1.971,giro=360*j/7)
        box(p,I,.463,.056,0,.746,.184,.042,GRAY,giro=8,cabeceo=-19)
    p.mover()
    if not p.sencilla:
        for i in range(-8,9):
            x=i*.101
            d=(.91**2-x*x)**.5
            rail(p,I,(x,-1.2-d,2.12),(x,d-1.2,2.12),.012,INK)


def mast(p):
    box(p,C,0,0,.207,1.55,1.55,.414,GRAY)
    p.torno(I,(0,0,.303),[(.46,0),(.46,.26),(.231,.27),(.088,11.398)],12,color=ALU)
    p.torno(G,(0,0,11.691),[(.155,0),(.148,.218),(.081,.309)],14,color='#f02626')
    for z,a in [(5.01,18),(7.64,143),(9.86,-64)]:
        p.mover(0,0,z,giro=a)
        box(p,I,0,.366,0,.115,.761,.128,ALU)
        p.torno(I,(0,.683,0),[(.119,0),(.642,.18),(.753,.267),(.758,.312),(.641,.228),(.071,.065)],
                10 if p.sencilla else 32,cabeceo=105,color=LIME)
        rail(p,I,(0,.71,.026),(0,1.274,-.15),.031,INK)
        p.mover()
    if not p.sencilla:
        for j in range(23):
            box(p,I,0,-.188,.645+j*.44,.594,.069,.071,ALU)


def cradle(p):
    for s in S:
        x=s*1.236
        box(p,I,x,-1.112,.252,.552,1.326,.504,INK)
        box(p,I,x,-.96,.971,.182,.233,1.571,ALU)
        box(p,I,x,.021,1.699,.163,2.653,.17,'#da942d')
        rail(p,I,(x,-.96,.85),(x,.172,1.691),.087,ALU)
        rail(p,I,(x,1.193,1.681),(x,1.193,-2.741),.027,INK)
        box(p,P,x,1.21,-2.883,.254,.344,.497)
    box(p,H,0,1.204,-3.232,3,.799,.196,ALU)
    for f in (.823,1.586):
        for z in (-2.25,-2.725):
            box(p,I,0,f,z,3,.046,.049,'#da942d')
        for j in range(5):
            box(p,I,.734*(j-2),f,-2.707,.05,.047,.967,ALU)
    for s in S:
        box(p,I,s*1.474,1.206,-2.253,.054,.774,.05,INK)


def sign(p):
    box(p,L,0,-.064,2.714,9,.128,4,'#dfd7bf')
    for x in (-4,-2,0,2,4):
        box(p,I,x,-.249,2.377,.138,.211,4.754,INK)
        rail(p,I,(x,-1.942,.044),(x,-.25,3.38),.099,ALU)
        box(p,I,x,-1.037,.074,.163,2.071,.148,INK)
        if not p.sencilla:
            box(p,I,x,.318,.723,.082,.772,.09,INK)
            box(p,I,x,.726,.786,.432,.21,.166,ALU,cabeceo=-21)
    for z in (.723,2.715,4.698):
        box(p,I,0,-.176,z,9,.109,.125,ALU)


STREET.update(antepecho=parapet,maquinas=motor,enfriador=cooler,antena=mast,gondola=cradle,valla=sign)
