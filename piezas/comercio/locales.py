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


def shoes(p):
    shell(p,'#aa9b88')
    for j in range(6):
        z = .222+.404*j
        box(p,M,0,-.917,z,2.719,.464,.05,'#d89559')
        for i in range(6):
            x = (i-2.5)*.412
            c = PALETTE[(i+j*3)%8]
            if p.sencilla:
                box(p,L,x,-.788,z+.097,.273,.126,.144,c)
                continue
            p.mover(x,-.77,z+.044,giro=17 if j%2 else -22)
            box(p,L,0,0,0,.309,.128,.037,MILK,.011)
            sweep(p,[[(u,-w,.016),(u,w,.016),(u,w*.82,h),(u,0,h+.017),(u,-w*.82,h)]
                  for u,w,h in [(-.143,.051,.046),(-.067,.061,.063),(.05,.049,.125),
                    (.114,.051,.118),(.152,.043,.115)]],c,(1,3),L)
            for k in range(3):
                box(p,L,-.034+k*.021,.004,.097+k*.012,.009,.091,.014,MILK,0)
            p.mover()
    box(p,M,0,-.227,.214,1.514,.468,.297,'#99572e')
    for i in range(4):
        box(p,L,(i-1.5)*.358,-.22,.438,.327,.221,.144,PALETTE[i])
        box(p,L,(i-1.5)*.358,-.22,.509,.341,.23,.038,MILK)


def rolls(p):
    shell(p,'#ffceae')
    for j in range(2):
        for i in range(8):
            x,f = (i-3.5)*.318,-.953+j*.351
            c,h = PALETTE[(i+3*j)%8],2.443+.19*sin(i*2.31)-.76*j
            turn(p,x,f,.083,[(.138,0),(.141,h)],c,18 if not p.sencilla else 10,FAB)
            if not p.sencilla:
                turn(p,x,f,h+.082,[(.055,0),(.053,.049)],'#98673b',16,M)
                turn(p,x,f,h+.125,[(.033,0),(.032,.012)],DARK,12)
                turn(p,x,f,h-.24,[(.143,0),(.144,.069)],'#e6d8aa',18,FAB)
                box(p,FAB,x+.104,f+.102,h*.514,.056,.046,h-.102,c,.006)
    box(p,M,0,-.163,.679,2.501,.533,.167,'#c08046')
    for s in S:
        box(p,M,s*1.126,-.163,.366,.117,.44,.643,'#c68642')
    turn(p,-1.222,-.19,.921,[(.152,0),(.153,2.444)],'#d7455e',24,FAB,ladeo=90)
    if p.sencilla:
        box(p,FAB,0,.125,.504,2.151,.057,.524,"#be304a")
        return
    p.moldura(FAB,(0,0,0),[(-.21,.773),(.111,.753),(.146,.679),(.12,.487),
                 (.167,.268),(.151,.264),(.102,.486),(.127,.675),(.095,.731),(-.21,.753)],
                 2.151,color='#be304a')
    for j in range(4):
        box(p,FAB,0,.153,.341+j*.028,2.138,.015,.012,GOLD,0)


def cafe(p):
    shell(p,'#ebb995',lights=False)
    box(p,'enchape',-.263,-.473,.572,2.166,.462,.994,'#daab7d')
    box(p,M,-.263,-.447,1.103,2.332,.646,.106,'#904427')
    box(p,L,0,-1.097,1.976,2.083,.072,1.216,'#2d463d')
    frame(p,M,0,-1.032,1.326,2.188,1.293,.076,.13,'#c08152')
    for j in range(3):
        x = -.989+j*.709
        turn(p,x,.083,.063,[(.171,0),(.052,.059),(.035,.631)],STEEL,14,I)
        turn(p,x,.083,.682,[(.173,0),(.182,.093)],ROSE,16,FAB)
        turn(p,x,-.333,1.16,[(.043,0),(.069,.119)],MILK,14)
        turn(p,x,-.333,2.571,[(.074,0),(.107,.056),(.076,.166)],'#ffd08b',16,GLOW)
        turn(p,x,-.333,2.684,[(.193,0),(.181,.039),(.048,.19)],'#963b21',14)
        if not p.sencilla:
            for i in range(3):
                disc(p,L,x+.265,-1.048,1.631+.312*i,.106,.021,PALETTE[(i+j)%8],20)
                strip(p,FAB,x+.428,1.655+.312*i,x+.726,1.645+.312*i,-1.041,.038,.016,MILK)
    jug(p,.588,-.522,1.161)


def hardware(p):
    shell(p,'#a1917e')
    for x in (-1.197,0,1.197):
        box(p,I,x,-.991,1.51,.065,.114,2.686,STEEL)
    for z in (.987,1.83,2.656):
        box(p,I,0,-.896,z,2.621,.08,.078,STEEL)
    for i in range(8):
        x = (i-3.5)*.311
        box(p,M,x,-.82,2.285,.057,.053,.671,PALETTE[i],.013,ladeo=(-1)**i*6)
        box(p,I,x,-.82,2.573,.243,.095,.111,STEEL,.013)
        if not p.sencilla:
            rail(p,I,(x,-.93,2.64),(x,-.72,2.618),.022)
        for s in S:
            strip(p,L,x+.089*s,1.19,x-.036*s,1.622,-.758,.041,.052,ROSE if i%2 else GOLD)
            strip(p,I,x-.036*s,1.622,x-.071*s,1.811,-.759,.048,.045,STEEL)
        if not p.sencilla:
            disc(p,I,x,-.724,1.524,.039,.03,DARK,12)
    for j in range(4):
        x = (j-1.5)*.625
        n = 12 if p.sencilla else 38
        p.tubo(L,[(x+.231*cos(k*2*pi/n),-.71,.718+.231*sin(k*2*pi/n)) for k in range(n)],
               .053,8,color=(SEA,ROSE,DARK,GOLD)[j],cerrado=True)
        box(p,L,x,-.19,.246,.493,.424,.348,PALETTE[(j+3)%8])
        box(p,I,x,-.19,.432,.531,.438,.051,STEEL)
        if not p.sencilla:
            p.tubo(I,[(x-.11,-.241,.449),(x-.116,-.241,.581),(x+.11,-.241,.581),
                    (x+.113,-.241,.449)],.017,9,color=DARK)


def shutter(p,half):
    shell(p,'#797270',lights=half)
    z = 1.276 if half else .037
    for s in S:
        box(p,I,s*1.371,-.033,1.492,.103,.127,2.844)
    n = (6 if half else 11) if p.sencilla else (17 if half else 31)
    h = (2.914-z)/n
    for j in range(n):
        f = -.064+.008*sin(j)
        box(p,P,0,f,z+(j+.5)*h,2.672,.078,h,W,.009,cabeceo=3)
        if not p.sencilla:
            box(p,P,0,f+.043,z+(j+.28)*h,2.657,.026,.022,'#decbbb',.004)
    box(p,I,0,-.013,z+.067,2.679,.113,.116)
    for x in S:
        p.tubo(I,[(x*.733,.037,z+.111),(x*.733,.142,z+.111),(x*.531,.142,z+.111),(x*.531,.037,z+.111)],.021,10)
    box(p,L,0,.078,z+.058,.132,.078,.154,'#af8d47')
    if half:
        for i in range(4):
            box(p,'tela',-.904+i*.591,-.686,.315,.55,.498,.455,'#c4996e')


def passage(p):
    shell(p,'#c6d8c7',h=3.2)
    # Las jambas y el damero se estrechan hacia la última puerta.
    for j in range(4):
        f,z = -.284*j,j*.226
        w = 2.748-.477*j
        frame(p,I,0,f,z,w,3.097-z*2,.051,.058,STEEL)
        box(p,GLOW,0,f,z+2.919-2*z,.668-.139*j,.151,.064,'#e7d8af')
        for s in S:
            box(p,'enchape',s*(w/2-.232),f-.131,z+.414,.354,.254,.592)
            if not p.sencilla:
                hanger(p,s*(w/2-.297),f-.113,1.241,.489-.051*j,PALETTE[j],True)
    p.lamina(V,(0,-1.127,1.562),1.333,1.823)
    box(p,GLOW,0,-1.119,1.669,.624,.02,1.471,'#92704a')
    p.moldura('enchape',(0,0,0),[(0,.083),(-1.122,.726),(-1.122,.097)],1.37,bisel=0)


SHOPS.update(local_zapatos=shoes,local_telas=rolls,cafeteria=cafe,ferreteria=hardware,
             persiana=lambda p:shutter(p,False),persiana_media=lambda p:shutter(p,True),pasaje=passage)
