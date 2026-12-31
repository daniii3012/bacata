"""Cerchas de doce metros. Cota de trabajo en la cara superior de la baldosa."""
from plaza import (box,disco,fruto,hoja,rail,disc,strip,sin,cos,pi,S,W,
                   L,M,I,P,E,G,C,FAB,LEAF,CREAM,RED,OX,FE,AL,WOOD,OLD)
from obra import sweep,frame

PA,K='panete','canteria'


def cercha(p):
    box(p,P,0,0,.004,12,.152,.163)
    for s in S:
        strip(p,P,5.98*s,.031,0,1.474,0,.14,.129)
        box(p,I,s*5.868,0,.033,.271,.331,.149,FE)
        for j in range(4):
            x=s*1.484*j
            if j or s>0:
                h=1.431-.351*j
                box(p,P,x,0,h*.5,.063,.067,h)
            strip(p,P,x,.045,x+1.484*s,1.066-.347*j,0,.055,.064)
            if p.sencilla:
                continue
            for z in (.062,1.339-.333*j):
                if not j and s<0:
                    continue
                box(p,I,x,0,z,.224,.184,.195,FE)
                for t in S:
                    disc(p,I,x+.063*t,.092,z,.022,.019,AL,10)
                    disco(p,x+.063*t,-.101,z-.018,.017,.036,AL,7,I)


def columna(p):
    disco(p,0,0,0,.244,.224,'#978872',20,C,.938)
    p.torno(P,(0,0,.218),[(.216,0),(.214,.169),(.164,.252),(.129,.308)],22)
    disco(p,0,0,.512,.125,4.136,W,24,P,.943)
    p.torno(P,(0,0,4.627),[(.124,0),(.143,.082),(.229,.206),(.231,.263)],22)
    box(p,I,0,0,4.943,.523,.493,.114,FE)
    if not p.sencilla:
        for z,r in ((.422,.191),(.521,.151),(4.597,.155),(4.684,.157),(4.832,.245)):
            disco(p,0,0,z,r,.029,'#b19a77',24,I)
        for j in range(14):
            a=j*2.399
            z=.598+j*.059
            p.torno(I,(0,0,z),[(.128,0),(.128,.051+.039*sin(a))],7,arco=(j*47,j*47+24),
                    color='#a36848',tapas=False)


def muro(p):
    box(p,E,0,-.147,.801,3,.293,1.602,'#cfdbc3',.009)
    box(p,PA,0,-.176,2.547,3,.243,1.892)
    box(p,K,0,-.141,1.591,3,.327,.093,CREAM)
    box(p,PA,0,-.173,4.79,3,.254,.42)
    if p.sencilla:
        for j in range(10):
            box(p,C,-1.406+.31*j,-.148,4.013,.148,.213,1.145,'#e2c589')
        return
    for j in range(10):
        x=(j-4.5)*.3
        for k in range(3):
            z=3.674+k*.359
            for s in S:
                strip(p,C,x-(.123 if j==0 else .153),z,x,z+.181*s,-.161,.066,.19,'#ecd8b5',0)
                strip(p,C,x,z+.181*s,x+(.123 if j==9 else .153),z,-.161,.066,.19,'#ecd8b5',0)
    for s in S:
        box(p,K,s*1.47,-.158,4.038,.06,.235,1.131,CREAM)
    for j in range(3):
        box(p,C,0,-.149,3.477+.54*j,3,.24,.074,'#ccb489')


def portada(p):
    r=2.122
    h=2.794
    n=16 if p.sencilla else 44
    arco=[(r*cos(i*pi/n),h+r*sin(i*pi/n)) for i in range(n+1)]
    borde=[(-3,0),(-3,5.27),(-2.63,5.27),(-2.63,6.229),(-1.72,6.229),(-1.72,7.1),
           (-.922,7.1),(-.922,7.842),(.922,7.842),(.922,7.1),(1.72,7.1),(1.72,6.229),
           (2.63,6.229),(2.63,5.27),(3,5.27),(3,0),(r,0)]+arco+[(-r,0)]
    p.placa(PA,(0,-.461,0),borde,.46,bisel=0,color='#efd1a3')
    box(p,K,0,-.121,5.823,5.268,.371,.756,'#f8e5be')
    box(p,K,0,-.191,7.912,2.065,.631,.176,CREAM)
    for s in S:
        box(p,E,2.562*s,-.159,.645,.872,.611,1.29,'#47625a')
        box(p,K,2.211*s,-.137,1.394,.206,.614,2.788,CREAM)
        box(p,K,2.314*s,-.166,h,.507,.737,.193,CREAM)
        if not p.sencilla:
            for j in range(3):
                box(p,K,s*(2.682-.82*j),-.193,5.285+.896*j,.601+.141*j,.598,.106,CREAM)
            if s==1:
                frame(p,K,0,.103,5.44,5.187,.751,.068,.139,OLD)
            for j in range(7):
                box(p,K,s*2.193,.177,.183+j*.375,.197,.039,.347,CREAM)
    for j in range(1 if p.sencilla else 23):
        a0,d=(0,pi) if p.sencilla else (pi*j/23,pi/23)
        rings=[]
        for k in range(15 if p.sencilla else 3):
            a=a0+d*k/(14 if p.sencilla else 2)
            extra=.111 if j==11 else 0
            rings.append([(R*cos(a),f,h+R*sin(a)) for R,f in
                          [(r-.023,-.444),(r+.248+extra,-.444),(r+.248+extra,.171+extra),(r-.023,.171+extra)]])
        sweep(p,rings,CREAM if j%2 or p.sencilla else '#e7cfab',mat=K)


def persiana(p):
    box(p,P,0,-.081,1.489,2.88,.077,2.978)
    for s in S:
        box(p,I,s*1.442,-.078,1.5,.116,.159,3,FE)
    box(p,I,0,-.06,2.898,2.857,.211,.204,FE)
    box(p,I,0,-.05,.081,2.962,.128,.162,FE)
    if not p.sencilla:
        for j in range(29):
            box(p,P,0,-.039,.19+.091*j,2.793,.053,.045,W,.006,cabeceo=23)
        p.tubo(I,[(-.047,.049,.145),(-.047,.049,.231),(0,.048,.262),(.047,.049,.231),(.047,.049,.145)],
               .012,10,color=AL)
        box(p,I,0,.056,.134,.136,.071,.106,'#b38743',.013)
        disc(p,L,0,.093,.151,.014,.008,FE,14)


def descargue(p):
    box(p,C,0,-1.381,.284,6,2.762,.568,'#b8ada1',.028)
    box(p,I,0,-.026,.523,5.986,.089,.109,FE)
    for s in S:
        x=s*1.707
        for u in S:
            p.torno(L,(x+.377*u-.041,-1.256,.824),[(.253,0),(.253,.081)],24,ladeo=90,color=FE)
            rail(p,I,(x+.319*u,-.892,.913),(x+.319*u,-2.305,1.289),.047,AL)
            if not p.sencilla:
                p.torno(I,(x+.377*u-.048,-1.256,.824),[(.151,0),(.151,.096)],20,ladeo=90,color=AL)
        box(p,M,x,-1.273,.951,.69,1.021,.101,WOOD)
        box(p,L,x,-1.254,1.179,.593,.784,.366,'#aa4124' if s<0 else '#b99134',.02)
        if not p.sencilla:
            box(p,L,x,-1.25,1.36,.497,.684,.018,FE)
            for j in range(8):
                box(p,L,x+(j-3.5)*.069,-.854,1.178,.036,.026,.319,'#dbc196',0)
            rail(p,I,(x-.448,-1.256,.824),(x+.448,-1.256,.824),.061,AL)
    for i in range(3):
        box(p,C,0,.722-i*.282,.071*(i+1),1.168,.289,.142*(i+1),'#d2c1a7')


def piso(p):
    box(p,E,0,-1.5,-.061,3,3,.116,'#b6a28b',0)
    for j in range(5):
        for k in range(5):
            if (j+k)%2:
                p.lamina(E,((j-2)*.6,-.3-.6*k,-.002),.599,.599,cabeceo=-90,
                         color='#808b7f' if j!=2 else '#9a9988')
    box(p,I,0,-1.5,-.002,.311,.311,.009,FE,0)
    if not p.sencilla:
        for j in range(8):
            box(p,I,0,-1.5+.036*(j-3.5),.004,.303,.016,.007,AL,.002)
        for j in range(5):
            p.lamina(E,(.19*sin(j*3.4),-.338-.591*j,-.0004),.182,.23,
                     cabeceo=-90,color='#acaa99' if j%2 else '#c2b4a3')


def altar(p):
    box(p,M,0,-.112,.727,1.198,.163,1.455,OLD)
    frame(p,M,0,-.024,.038,1.138,1.383,.061,.127,WOOD)
    box(p,L,0,-.015,.797,.927,.051,1.135,'#293f54')
    box(p,M,0,.081,.147,1.2,.451,.083,WOOD)
    # Relieve del Sagrado Corazón. Fondo azul, nimbo, manto y corazón en bronce.
    disc(p,L,0,.024,1.038,.292,.033,'#d4a24c',36)
    p.placa(FAB,(0,.035,.247),[(-.446,0),(-.323,.546),(-.092,.68),(.11,.68),(.321,.541),(.446,0)],
            .042,bisel=0,color=CREAM)
    fruto(p,0,.096,1.034,.133,.052,.192,'#c9916a',13,4)
    for s in S:
        fruto(p,s*.124,.089,1.067,.056,.049,.183,'#633927',9,3,tilt=-.177*s)
        strip(p,FAB,s*.307,.345,s*.167,.822,.118,.174,.065,'#b73424')
        fruto(p,s*.056,.192,.637,.066,.035,.093,RED,10,3,tilt=s*.507)
    p.placa(L,(0,.172,.608),[(-.099,.014),(0,-.109),(.099,.014),(.055,.042),(-.055,.042)],
            .034,color='#c12d19',bisel=.006)
    fruto(p,0,.106,.948,.107,.057,.083,'#5d3727',10,3,taper=-.134)
    if not p.sencilla:
        # El pelo y las cejas enmarcan la talla de la cara.
        for s in S:
            rail(p,L,(s*.022,.147,1.112),(s*.084,.138,1.102),.011,'#623621',7)
            fruto(p,.084*s,.115,1.17,.079,.044,.052,'#693522',10,3,tilt=.517*s)
            fruto(p,s*.136,.14,.534,.072,.042,.047,'#db9b6c',9,3,tilt=-.48*s)
            strip(p,FAB,s*.375,.361,s*.19,.531,.138,.139,.123,'#9c2819')
            strip(p,FAB,s*.148,.312,s*.073,.467,.1,.024,.023,'#bc975c')
        fruto(p,0,.15,1.038,.016,.019,.038,'#b47a4f',9,3)
        fruto(p,0,.157,.986,.041,.014,.018,'#a5674b',9,3)
        strip(p,L,-.028,.985,.028,.985,.172,.006,.005,'#643324')
        for j in range(3):
            x=(j-1)*.032
            fruto(p,x,.181,.741,.022,.02,.057 if j!=1 else .084,'#f8b72e',8,2,taper=.31,tilt=.19)
        for j in range(17):
            a=2*pi*j/17
            fruto(p,.517*cos(a),.059,.742+.646*sin(a),.028,.027,.028,'#ffe499',9,3,G)
        for s in S:
            fruto(p,s*.054,.146,1.073,.018,.008,.011,FE,6,2)
            disco(p,s*.411,.189,.193,.067,.159,'#5e8278',14,L,1.176)
            for j in range(5):
                x=s*(.411+.063*cos(j*2.4))
                z=.492+.059*sin(j*2.4)
                rail(p,L,(s*.411,.194,.338),(x,.212,z),.01,LEAF,5)
                fruto(p,x,.213,z,.045,.037,.047,RED if j%2 else CREAM,8,2)
        for j in range(8):
            a=j*pi/4
            rail(p,I,(.134*cos(a),.164,.615+.134*sin(a)),
                 (.186*cos(a),.164,.615+.186*sin(a)),.014,'#efbf65',6)
    else:
        for s in S:
            disco(p,s*.418,.19,.189,.069,.251,LEAF,10)


NAVE=dict(cercha=cercha,columna=columna,muro=muro,portada=portada,persiana=persiana,
          descargue=descargue,piso=piso,altar=altar)
