"""Comedor de plaza. El origen del plato está en la mesa y el de la butaca en el piso."""
from plaza import (puesto,disco,fruto,hoja,box,rail,disc,sin,cos,pi,Random,S,W,
                   L,M,I,P,V,E,G,FAB,LEAF,PEAR,CREAM,RED,YOLK,OX,FE,AL,WOOD,OLD)

CAL='#f6f3e1'
SALSA='#af3719'


def cocina(p):
    puesto(p,d=2.4,h=.873,fondo='#cfd9c6',mat=E)
    box(p,I,0,-.41,.881,2.974,.805,.043,AL)
    for i in range(3):
        x=-1.064+i*.779
        r=.298-.032*i
        disco(p,x,-.411,.912,r*.909,.062,FE,20,I)
        disco(p,x,-.411,.971,r*.759,.029,'#ff9429',20,G)
        p.torno(I,(x,-.411,.999),[(r*.887,0),(r,.038),(r,.421),(r*1.039,.459)],26,color=AL)
        disco(p,x,-.411,1.455,r,.019,('#cf8a28','#956f46','#d7ae5b')[i],24)
        if p.sencilla:
            continue
        for s in S:
            p.tubo(I,[(x+r*s,-.443,1.342),(x+(r+.048)*s,-.453,1.348),
                      (x+(r+.058)*s,-.386,1.397),(x+r*s,-.353,1.394)],.013,7,color=FE)
        for j in range(8):
            a=j*2.4
            fruto(p,x+.122*sin(a),-.411+.125*cos(a),1.478,.016,.019,.011,CREAM if j%2 else LEAF,6,1)
    box(p,I,1.095,-.382,.949,.486,.457,.063,FE)
    for k in range(6 if not p.sencilla else 3):
        p.torno(L,(.928+.062*k,-.396,1.065),[(.08,0),(.154,.026)],18,ladeo=84,color=CAL)
    box(p,M,.799,-2.183,1.827,1.128,.097,.766,WOOD)
    box(p,L,.799,-2.127,1.827,1.058,.019,.687,'#2e4640')
    if not p.sencilla:
        for j in range(4):
            disco(p,j*.299-1.168,-2.182,1.433,.128,.149,CREAM,14)
            disco(p,j*.299-1.168,-2.182,1.571,.129,.038,RED,12)
        rail(p,I,(-.57,-.363,1.463),(-.47,-.213,1.777),.019,FE)


def jugos(p):
    puesto(p,h=.867,fondo='#cedcca',mat=E)
    for i,c in enumerate(('#fab322','#9d2c49','#91af3e','#ff7951')):
        x=(i-1.5)*.584
        disco(p,x,-.393,.871,.167,.226,('#e1ddd2',RED)[i%2],18,L,.804)
        disco(p,x,-.393,1.094,.126,.045,FE,16)
        p.torno(L,(x,-.393,1.137),[(.081,0),(.129,.261),(.134,.338)],12,color=c)
        disco(p,x,-.393,1.471,.141,.048,FE,16,L,.899)
        if not p.sencilla:
            disc(p,L,x,-.265,.983,.046,.05,FE,14)
            p.tubo(I,[(x+.118,-.411,1.42),(x+.206,-.411,1.396),
                      (x+.168,-.411,1.218),(x+.091,-.411,1.206)],.013,7,color=AL)
            for j in range(3):
                box(p,L,x-.061+j*.026,-.511,1.383+.023*j,.018,.019,.089,CAL,0)
    for j in range(10):
        for k in range(1 if p.sencilla else 2):
            fruto(p,(j-4.5)*.278,-1.59,1.541+.371*k,.121,.125,.119,
                  ('#6d9c42','#eeb829','#d85a2c')[(j+2*k)%3],8,3,taper=.181)


def mesa(p):
    for s in S:
        for j in S:
            box(p,I,s*.988,j*.301,.389,.067,.066,.778,FE)
    box(p,M,0,0,.751,2.364,.778,.071,WOOD)
    box(p,FAB,0,0,.791,2.4,.8,.019,'#e0c19b',.005)
    for s in S:
        box(p,FAB,0,s*.395,.69,2.392,.011,.21,'#a64531',.003)
        if not p.sencilla:
            box(p,FAB,0,s*.397,.622,2.38,.014,.027,CREAM,0)
    box(p,I,0,-.147,.859,.166,.087,.117,AL)
    box(p,L,.003,-.141,.931,.144,.036,.116,CAL)
    disco(p,0,.087,.804,.064,.128,SALSA,20,L,.849)
    disco(p,0,.087,.932,.056,.022,RED,18)
    disco(p,0,.087,.954,.025,.044,RED,14,L,.224)


def butaca(p):
    disco(p,0,0,.435,.175,.058,W,32,P,1)
    for s in S:
        for j in S:
            rail(p,P,(s*.107,j*.107,.022),(s*.081,j*.081,.445),.041,W,12)
        rail(p,P,(s*.099,-.096,.154),(s*.099,.096,.154),.023,W,10)
    if not p.sencilla:
        disco(p,0,0,.49,.136,.006,'#d8c2b4',28,P)


def plato(tipo):
    def servir(p):
        sopa=tipo in ('ajiaco','caldo')
        p.torno(L,(0,0,0),[(.129,0),(.183,.013),(.199,.03),(.186,.038),(.105,.018)],32,color=CAL)
        if sopa:
            p.torno(L,(0,0,.022),[(.081,0),(.146,.046),(.16,.106),(.15,.114),(.131,.083)],
                    28,color='#69331e')
            disco(p,0,0,.119,.147,.008,'#d6b577' if tipo=='ajiaco' else '#b67736',26)
            for s in S:
                fruto(p,s*.158,0,.105,.036,.031,.019,OX,10,2)
            if tipo=='ajiaco':
                disco(p,-.061,.013,.123,.047,.051,YOLK,19,L,.937)
                if not p.sencilla:
                    for j in range(13):
                        a=2*pi*j/13
                        for k in range(3):
                            fruto(p,-.061+.042*sin(a),.013+.042*cos(a),.138+.017*k,
                                  .011,.012,.011,'#f2a524' if (j+k)%2 else '#ffcd3c',5,2)
                    disco(p,-.061,.013,.172,.027,.007,'#f6d592',14)
                for j in range(5):
                    a=2.399*j
                    fruto(p,.063+.034*cos(a),.011+.055*sin(a),.139,.012,.043,.014,CREAM,7,2,tilt=a*.048)
                fruto(p,.016,.078,.143,.041,.031,.017,CAL,10,2)
            else:
                for j in range(3):
                    fruto(p,.065*cos(2.19*j),.062*sin(2.19*j),.136,.045,.041,.028,
                          '#ebc981' if j else '#7a4330',10,3)
                disco(p,.069,.004,.159,.018,.008,CREAM,14,L,.88)
            if not p.sencilla:
                for j in range(14):
                    a=j*2.399
                    r=.031+.0064*j
                    hoja(p,(r*cos(a),r*sin(a),.129),(r*cos(a)+.014,r*sin(a)+.013,.137),.008,LEAF)
        elif tipo=='bandeja':
            fruto(p,-.074,-.03,.051,.091,.084,.064,CAL,12,4)
            fruto(p,-.044,-.02,.107,.079,.064,.015,W,12,2)
            fruto(p,-.044,-.02,.124,.034,.032,.019,'#ffae18',10,3)
            fruto(p,.087,.073,.064,.078,.056,.026,LEAF,10,3)
            fruto(p,.087,.073,.081,.071,.045,.022,'#dfe466',10,2)
            for j in range(7):
                box(p,L,-.131+.029*j,.092,.056,.028,.044,.049,'#bc6928' if j%2 else '#f18a3f',.006)
            for j in range(11 if p.sencilla else 21):
                a=2.4*j
                r=.053 if j<11 else .028
                fruto(p,.084+r*sin(a),-.064+r*cos(a),.041+.012*(j>10),.019,.013,.014,SALSA,7,2)
        else:
            fruto(p,-.029,0,.068,.138,.121,.064,'#d2853e',13,4)
            if not p.sencilla:
                rng=Random(967)
                for j in range(22):
                    a=j*2.4
                    r=.109*rng.random()
                    fruto(p,-.039+r*cos(a),r*sin(a),.123-.247*r,.019,.022,.014,
                          (CREAM,'#ba6629','#8f8439')[j%3],6,2)
            for j in range(3):
                box(p,L,-.062+j*.044,-.032,.141,.042,.092,.022,'#af5526',.007,giro=6)
                if not p.sencilla:
                    for k in range(4):
                        fruto(p,-.061+j*.044,-.065+.019*k,.154,.018,.012,.006,'#cf6d2b',7,2)
            disco(p,.111,.076,.031,.063,.021,CREAM,20)
        if not p.sencilla:
            if tipo!='bandeja':
                for j in range(4):
                    a=2.4*j
                    fruto(p,.013+.027*cos(a),-.047+.029*sin(a),.142 if sopa else .136,
                          .007,.013,.004,LEAF,6,1)
            if sopa:
                rail(p,I,(.096,.065,.131),(.181,.079,.188),.011,AL)
                fruto(p,.085,.062,.127,.034,.017,.009,AL,9,2,I,tilt=-.46)
    return servir


COMEDOR=dict(cocina=cocina,jugos=jugos,mesa_larga=mesa,butaca=butaca)
for comida in ('ajiaco','bandeja','caldo','lechona'):
    COMEDOR['plato_'+comida]=plato(comida)
