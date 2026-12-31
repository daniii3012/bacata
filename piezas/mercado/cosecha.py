"""Las otras siete mesas de venta."""
from plaza import (puesto,disco,fruto,hoja,box,rail,disc,sin,cos,pi,sqrt,Random,S,W,
                   L,M,I,V,E,T,FAB,LEAF,PEAR,CREAM,RED,YOLK,OX,FE,AL,WOOD,OLD)


def verduras(p):
    puesto(p,fondo='#6c7d4b',mat=E)
    rng=Random(51)
    for j in range(5):
        box(p,M,(j-2)*.579,-.412,.863,.564,.751,.113,OLD)
    for j in range(3):
        x=-1.271+.129*j
        fruto(p,x,-.348,1.048,.093,.206,.117,LEAF,9,3)
        if not p.sencilla:
            for k in range(7):
                a=k*2.4
                u=x+.113*cos(a)
                f=-.406+.166*sin(a)
                rail(p,L,(x,-.266,.957),(u,f,1.257),.009,PEAR,5)
                for i in range(5):
                    d=a+i*2.54
                    z=1.23-i*.036
                    hoja(p,(u,f,z),(u+.103*sin(d),f+.094*cos(d),z+.046),.036,LEAF if i%2 else '#72a73e')
            disco(p,x,-.302,1.045,.065,.022,'#bd572f',9,FAB)
    for j in range(3 if p.sencilla else 6):
        for k in range(4):
            u=(k-1.5)*.121
            f=-.132-.111*j
            z=.962+.063*sin(j*.667)*sin((k+.5)*pi/4)
            fruto(p,u-.581,f,z,.057,.059,.057,rng.choice((YOLK,'#eea01d','#dfb83b')),7,2,spot=k==1)
            fruto(p,u+.581,f,z,.04,.054,.09,rng.choice(('#ba4626','#dc7a2a','#ae4522')),7,2,
                  taper=.23,tilt=.421*sin(3*j+k),spot=True)
    for i in range(7):
        x,f=(i%3-1)*.146,-.192-(i//3)*.233
        fruto(p,x,f,1.061,.071,.076,.177,'#f4c75d',9,3,taper=.23,tilt=-.23)
        for s in S:
            hoja(p,(x,f,.924),(x+s*.114,f-.055,1.169),.05,PEAR)
        if not p.sencilla:
            for j in range(6):
                disco(p,x+.025-.009*j,f,.981+j*.035,.074-.0029*j,.015,'#e2a536',10)
    disc(p,L,1.142,-.54,1.141,.235,.376,'#49713d',24)
    disc(p,L,1.142,-.177,1.141,.216,.026,'#ff9121',24)
    disc(p,L,1.142,-.155,1.141,.131,.012,'#c65c16',22)
    if not p.sencilla:
        for j in range(14):
            a=j*2.4
            fruto(p,1.142+.082*cos(a),-.142,1.141+.101*sin(a),.012,.006,.025,CREAM,6,2,tilt=a)
    for j in range(6):
        fruto(p,(j-2.5)*.418,-1.62,1.532,.183,.158,.121,'#427437' if j%2 else '#a3bc55',10,3)


def rosa(p,x,f,z,c):
    # Cinco pétalos que se recogen hacia el centro. Dos lóbulos por pétalo.
    pts=[]
    for r,h in ((.017,-.023),(.047,.022),(.035,.051),(.013,.054)):
        for j in range(10):
            a=j*pi/5+6*h
            d=r*(1-.174*(j%2))
            pts.append((x+d*cos(a),f+d*sin(a),z+h-.013*(j%2)))
    caras=[(10*k+j,10*k+(j+1)%10,10*k+(j+1)%10+10,10*k+j+10)
           for k in range(3) for j in range(10)]
    p.malla(L,pts,caras+[tuple(range(9,-1,-1)),tuple(range(30,40))],color=c,suave=46)
    me,mat,seed,col,wear,opt=p.partes[-1]
    p.partes[-1]=(me,mat,seed,[tuple(t*(.61 if i in (31,22,27) else .83 if i%3==1 else 1)
                                    for t in col) for i in range(len(caras)+2)],wear,opt)


def flores(p):
    puesto(p,h=.537)
    rng=Random(47)
    for j in range(2):
        z=.551+.286*j
        f=-.196-.372*j
        box(p,M,0,f,.52+j*.142,2.911,.364,.054+j*.302,WOOD)
        for i in range(7):
            x=(i-3)*.391
            disco(p,x,f,z,.113,.321,AL if i%3 else '#427975',16,I,1.304)
            disco(p,x,f,z+.234,.108,.291,'#ce9957' if j else '#426a35',10,FAB,1.511)
            if p.sencilla:
                fruto(p,x,f,z+.547,.174,.158,.171,(RED,CREAM,'#c53e75',YOLK)[i%4])
                continue
            for k in range(5):
                a=2.4*k
                u,v=x+.111*cos(a),f+.106*sin(a)
                h=z+rng.uniform(.549,.698)
                rail(p,L,(x,f,z+.38),(u,v,h),.009,LEAF,5)
                hoja(p,(u,v,h-.11),(u+.071*cos(a),v+.065*sin(a),h+.014),.029,LEAF)
                rosa(p,u,v,h,(RED,CREAM,'#dc4474',YOLK)[(i+j)%4])


def carnes(p):
    puesto(p,h=.68,fondo='#e5e1c3',mat=E)
    box(p,I,0,-.371,.722,2.943,.736,.095,AL)
    for s in S:
        box(p,I,s*1.39,-.327,.98,.057,.602,.541,AL)
    box(p,V,0,-.24,1.174,2.758,.029,.472,'#c4dadd',.006,cabeceo=-49)
    box(p,I,0,-.437,1.306,2.849,.087,.089,AL)
    box(p,M,-.843,-1.578,1.097,.757,.309,.15,'#ce9760',.031)
    for j in range(6):
        x=(j-2.5)*.424
        box(p,L,x,-.274,.797,.396,.385,.066,CREAM,.015)
        fruto(p,x,-.26,.855,.171,.137,.067,('#ae5650','#d88163','#b65e4d')[j%3],10,3,taper=.183)
        if not p.sencilla:
            p.tubo(I,[(x,-.762,2.454),(x,-.762,2.211),(x-.023,-.756,2.16),
                      (x-.074,-.754,2.15),(x-.112,-.751,2.199)],.01,9,color=AL)
    # Balanza de mostrador junto al carnicero. La pesa de suspensión se queda en el carro.
    box(p,I,1.099,-.453,1.409,.438,.38,.155,AL,.018)
    box(p,L,1.099,-.249,1.421,.197,.024,.081,'#384f4a')
    disco(p,1.099,-.449,1.485,.154,.048,AL,20,I,1.275)


def pescado(p):
    puesto(p,h=.708,fondo='#8cbac4',mat=E)
    box(p,I,0,-.416,.781,2.928,.799,.157,AL)
    box(p,L,0,-.44,.862,2.859,.724,.074,'#cfdae4')
    rng=Random(211)
    if not p.sencilla:
        for _ in range(72):
            box(p,L,rng.uniform(-1.366,1.366),rng.uniform(-.722,-.084),.915,.086,.076,.093,
                rng.choice((W,'#b6e0e6','#d9ecf3')),0,giro=rng.randrange(90),cabeceo=rng.randrange(38))
    for j in range(8):
        x,f=(j%4-1.5)*.658,-.217-.383*(j//4)
        h=.996
        ancho=.124 if j>3 else .067
        tono='#677d78' if j>3 else '#96a5b0'
        fruto(p,x+.022,f,h,.236,ancho,.058,tono,11,4)
        p.placa(L,(x,f-.041,h),[(-.167,-.013),(-.318,-.062),(-.291,.012),(-.306,.072),(-.153,.025)],.083,
                color='#a96947' if j>3 else '#607881',bisel=0)
        if not p.sencilla:
            fruto(p,x+.174,f+.025,h+.041,.021,.018,.011,CREAM,7,2)
            fruto(p,x+.174,f+.023,h+.05,.013,.012,.008,FE,7,2)
            for k in range(4):
                rail(p,I,(x-.087+k*.049,f-.034,h+.047),(x-.112+k*.052,f+.041,h+.046),.009,'#586670',4)


def quesos(p):
    puesto(p,1.5,1.5,.815,'#eee6cb',E)
    for j in range(3):
        for k in range(2):
            x,f=(j-1)*.457,-.214-.377*k
            if j==2 and not k:
                box(p,FAB,x,f,.852,.442,.335,.073,'#b9ad94')
                for i in range(20):
                    fruto(p,x+(i%5-2)*.081,f+(i//5-1.5)*.072,.904,.03,.03,.044,
                          '#db9c65' if i%3 else '#fce6c1',8,3,taper=.12)
                continue
            for i in range(1+k):
                if j==0:
                    box(p,L,x,f,.887+.138*i,.339,.293,.14,'#fcf3ce',.027,segmentos=2)
                else:
                    disco(p,x,f,.817+.137*i,.163,.133,'#daa052' if j==1 else '#fff4e4',28,L,.977)
    for j in range(4):
        for k in range(2):
            disco(p,(j-1.5)*.322,-1.278,1.437+.374*k,.131,.161,'#f2ce79' if k else CREAM,18)


def granos(p):
    puesto(p,1.5,1.5,.423)
    for j in range(6):
        x=(j%3-1)*.453
        f=-.208-(j//3)*.389
        h=.931+.119*(j//3)
        p.torno(FAB,(x,f,.426),[(.148,0),(.186,.085),(.191,h-.499),(.198,h-.426),(.166,h-.417)],
                17,color='#ba9770' if j%2 else '#e1ca97')
        c=('#a14126','#f4dd98','#494036','#d4bf94','#9b833a','#c57237')[j]
        fruto(p,x,f,h,.172,.163,.082,c,13,3)
        if not p.sencilla:
            for i in range(18):
                r=.035*sqrt(i)
                fruto(p,x+r*sin(2.4*i),f+r*cos(2.4*i),h+.086-r*.259,.012,.01,.01,c,5,1)
        rail(p,I,(x,f,h+.072),(x-.114,f-.121,h+.316),.019,AL)
        fruto(p,x,f,h+.071,.059,.05,.02,AL,8,2,I)


def artesanias(p):
    puesto(p)
    for i in range(5):
        x=(i-2)*.538
        for j in range(2):
            f=-.209-.396*j
            if p.sencilla:
                fruto(p,x,f,.992,.17,.147,.206,OX if (i+j)%2 else WOOD)
                continue
            if (i+j)%2:
                p.torno(L,(x,f,.811),[(.088,0),(.162,.112),(.149,.23),(.084,.316),(.097,.353)],
                        21,color=OX)
                disco(p,x,f,1.161,.083,.007,'#622e1d',18)
                if not p.sencilla:
                    disco(p,x,f,.964,.168,.029,'#603222',20)
            else:
                disco(p,x,f,.808,.109,.261,'#bc8b52',17,FAB,1.555)
                p.tubo(M,[(x+.153*cos(a*pi/10),f,1.053+.196*sin(a*pi/10)) for a in range(11)],
                       .014,8,color='#92613e')
                if not p.sencilla:
                    for k in range(4):
                        disco(p,x,f,.836+k*.066,.123+k*.015,.019,OLD,14,M,1.026)
        rail(p,FAB,(x,-.762,2.47),(x,-.762,2.048),.009,WOOD)
        disc(p,FAB,x,-.783,1.941,.231,.041,'#e9c796',12 if p.sencilla else 22)
        disc(p,FAB,x,-.757,1.941,.126,.131,'#e3b673',12 if p.sencilla else 20)
        if not p.sencilla:
            disc(p,FAB,x,-.731,1.941,.133,.025,FE,18)


MAS=dict(verduras=verduras,flores=flores,carnes=carnes,pescado=pescado,quesos=quesos,
         granos=granos,artesanias=artesanias)
