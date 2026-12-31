from puesto import *


def coffee(p):
    cart(p,.9,.5,'#9b3121',.822)
    for i,c in enumerate(('#aa2324','#1a7471','#ebb33b')):
        x = (i-1)*.222
        h = .392-i*.036
        lathe(p,x,-.041,.821,c,[(.082,0),(.093,.028),(.091,h-.082),(.069,h-.038),(.064,h)],24)
        lathe(p,x,-.041,.821+h,DARK,[(.074,0),(.078,.048),(.052,.073)],20)
        if not p.sencilla:
            lathe(p,x,-.041,.876,STEEL,[(.093,0),(.094,.024)],22)
            p.tubo(L,[(x+.077,-.041,1.204-i*.036),(x+.12,-.041,1.173-i*.036),
                   (x+.117,-.041,1.013),(x+.084,-.041,.971)],.012,9,color=DARK)
            box(p,L,x,.046,.861+h,.052,.076,.036,DARK)
    cup(p,-.335,.155,.821,'#f7efdf')
    if not p.sencilla:
        for i in range(8):
            lathe(p,-.335,.155,.951+i*.011,W,[(.054,0),(.055,.01)],16)
        box(p,L,.264,.161,.848,.174,.118,.047,'#365974')
        for i in range(7):
            x = .194+.023*i
            rail(p,L,(x,.114,.878),(x,.187,.878),.009,'#f8efd4',8)
            rail(p,L,(x,.187,.878),(x,.207,.878),.009,'#b77035',8)
        box(p,L,-.085,.164,.861,.231,.113,.076,'#d79a62')
    x,f = .379,-.19
    rail(p,I,(x,f,.317),(x,f,1.916),.034,STEEL)
    lathe(p,x,f,1.029,BLUE,[(.124,0),(.079,.178),(.097,.315),(.03,.788)],12,FAB)
    for z in (.561,.751,1.285):
        lathe(p,x,f,z,'#b4905a',[(.108,0),(.108,.028)],12,FAB)
    if not p.sencilla:
        for i in range(6):
            a = i*pi/3
            rail(p,FAB,(x+.114*cos(a),f+.114*sin(a),1.029),(x,f,1.85),.024,'#ffd388')


def fruit(p):
    cart(p,1.8,.9,'#169b94')
    shade(p,.663,-.352,2.688,1.247)
    p.lamina(V,(0,-.253,1.17),1.666,.528)
    for s in S:
        for k in S:
            box(p,I,.826*s,.334*k,1.173,.027,.03,.565,STEEL)
        box(p,I,0,.335*s,1.462,1.721,.044,.052,STEEL)
        box(p,I,s*.828,0,1.463,.038,.696,.044,STEEL)
    box(p,I,0,-.092,1.061,1.638,.251,.036,STEEL)
    if p.sencilla:
        for j,c in enumerate((MANGO,PINE,MELON)):
            for k in range(2):
                box(p,L,(j-1)*.531,.189-k*.291,.963+.188*k,.491,.171,.167,c)
        return
    for j,c in enumerate((MANGO,PINE,MELON)):
        for k in range(6):
            x,f,z = (j-1)*.526+(k%3-1)*.149,.219-.331*(k//3),.891+.19*(k//3)
            lathe(p,x,f,z,c,[(.051,0),(.068,.136)],12)
            lathe(p,x,f,z+.131,'#d2f5e6',[(.071,0),(.072,.011)],12)
            for a in range(4):
                box(p,L,x+.028*(1-2*(a%2)),f+.025*(1-2*(a//2)),z+.155+.012*(a%3),.051,.058,
                    .063,c if a!=2 else ('#ffcc38','#ffdb42','#ff7852')[j],0,giro=k*33+a*21)
            rail(p,M,(x,f,z+.111),(x+.029,f,z+.251),.005,'#fad795',5)
        disc(p,L,(j-1)*.391,.459,.594,.145,.016,c,24)
    # Reflejos en los bordes de la vitrina. La vista frontal deja ver la fruta.
    for x in (-.777,.624,.751):
        strip(p,L,x,.966,x+.052,1.284,.347,.008,.008,'#d4e7e3',0)


def arepas(p):
    cart(p,1.2,.8,'#525254')
    for s in S:
        box(p,I,.571*s,0,.971,.046,.816,.168)
        box(p,I,0,s*.369,.937,1.107,.041,.108)
    for i in range(3):
        box(p,GLOW,0,(i-1)*.211,.928,1.035,.111,.043,'#e45217')
    if not p.sencilla:
        for i in range(39):
            box(p,L,.146*(i%7-3),.099*(i//7-2.6),.954,.091,.077,.067,
                ('#281e20','#72321d','#4b3430')[i%3],.014,giro=i*129)
    # Respiraderos de la carbonera, visibles desde la altura de los ojos.
    box(p,I,0,.41,.783,.83,.037,.102,DARK,.011)
    for j in range(7):
        box(p,GLOW,(j-3)*.111,.431,.788,.078,.009,.039,
            '#ff7428' if j%3 else '#ff4416',.005)
    for i in range(6 if p.sencilla else 18):
        x = (i/(5 if p.sencilla else 17)-.5)*1.063
        rail(p,I,(x,-.376,1),(x,.376,1),.02,DARK,8)
    for i in range(3 if p.sencilla else 6):
        x,f = -.402+.253*(i%3),-.152+.322*(i//3)
        lathe(p,x,f,1.01,'#b96522',[(.099,0),(.112,.014),(.109,.042),(.096,.056)],24)
        if not p.sencilla:
            lathe(p,x,f,1.058,'#ffdf93',[(.104,0),(.103,.012),(.071,.018)],24)
            for j in range(3):
                box(p,L,x+.037*(j-1),f,1.077,.009,.133,.004,'#b36d26',0,giro=-8)
    for i in range(2):
        x = .297+.142*i
        rail(p,M,(x,-.273,1.074),(x,.31,1.074),.017,'#f5b572',6)
        if p.sencilla:
            rail(p,L,(x,-.227,1.074),(x,.134,1.074),.109,Y,12)
        else:
            for j in range(12):
                r = .054-.004*max(0,j-8)
                lathe(p,x,-.234+.032*j,1.074,Y if j%3 else MANGO,[(r*.85,0),(r,.014),(r*.9,.031)],10,cabeceo=90)


CARROS = dict(tintos=coffee,frutas=fruit,arepas=arepas)
