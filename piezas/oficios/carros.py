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


def wafers(p):
    cart(p,.9,.6,'#d09c48')
    lathe(p,-.18,0,.889,'#c79456',[(.166,0),(.217,.171),(.209,.192)],20,M)
    for i in range(3 if p.sencilla else 6):
        z = 1.052+i*(.033 if p.sencilla else .016)
        lathe(p,-.18,0,z,'#f4b665' if i%2 else '#db9546',[(.163,0),(.164,.014)],30)
    if not p.sencilla:
        for j in range(6):
            z=.902+.028*j
            r=.169+j*.008
            lathe(p,-.18,0,z,'#deb271',[(r,0),(r+.007,.013),(r,.019)],18,M)
        for i in range(12):
            a=i*pi/6
            rail(p,M,(-.18+.168*sin(a),.168*cos(a),.892),(-.18+.217*sin(a),.217*cos(a),1.051),.011,'#80512e')
    for i,c in enumerate(('#b3642e','#621631','#fff1b5')):
        x,f = (.16 if i!=1 else .337),.174-i*.167
        lathe(p,x,f,.891,c,[(.074,0),(.079,.172),(.065,.189)],20)
        lathe(p,x,f,1.079,'#e5d095',[(.076,0),(.077,.032)],20)
        rail(p,I,(x,f,1.089),(x+.056,f,1.25),.014,STEEL)


def juice(p):
    cart(p,1.2,.7,'#f4861c')
    for i in range(3):
        box(p,M,-.197,.233-i*.176,.969,.723,.035,.151,'#e4af60')
    for j in range(3 if p.sencilla else 4):
        for i in range(4 if p.sencilla else 6):
            x = -.481+i*.112 if not p.sencilla else -.44+i*.16
            f = .149-j*.109 if j<3 else .044
            z = .995+.105*(j==3)+.012*sin(i+j)
            lathe(p,x,f,z,('#ffa908','#ef610d','#ff8211')[(i+j)%3],[(.022,0),(.064,.053),(.061,.08),
                  (.019,.122)] if not p.sencilla else [(.042,0),(.079,.06),(.042,.13)],10)
            if not p.sencilla:
                lathe(p,x,f,z+.117,G,[(.014,0),(.006,.014)],7)
    box(p,I,.336,0,.927,.319,.439,.08,STEEL)
    rail(p,I,(.346,-.135,.961),(.346,-.135,1.558),.051,STEEL,16)
    lathe(p,.337,.017,1.168,STEEL,[(.037,0),(.143,.064),(.133,.121),(.067,.117),(.028,.209)],26)
    lathe(p,.337,.017,1.405,'#ae2726',[(.132,0),(.109,.071),(.033,.111)],24)
    box(p,I,.337,-.052,1.525,.061,.284,.063,STEEL)
    rail(p,I,(.336,-.115,1.534),(.642,.126,1.803),.032,STEEL,14)
    rail(p,L,(.581,.084,1.757),(.705,.149,1.85),.057,DARK,14)
    cup(p,.337,.047,.966,MANGO)


def sweets(p):
    cart(p,.8,.5,'#205588')
    for i in range(4):
        f,z = .196-i*.11,.924+i*.081
        box(p,L,0,f,z,.763,.117,.093,DARK)
        for j in range(4 if p.sencilla else 8):
            x = (j-1.5)*.174 if p.sencilla else (j-3.5)*.089
            box(p,L,x,f,z+.062,.163 if p.sencilla else .084,.093,.043,
                (Y,G,BLUE,MELON,'#912648')[j*(i+1)%5],.006)
    for s in S:
        rail(p,I,(s*.36,-.189,.88),(s*.36,-.189,1.784),.034)
    box(p,I,0,-.19,1.768,.763,.037,.037)
    for i in range(5):
        x=(i-2)*.14
        box(p,L,x,-.171,1.604,.132,.072,.238,(R,BLUE,Y,G,'#ff7623')[i],.026)
        if not p.sencilla:
            for s in S:
                box(p,L,x,-.179,1.599+.123*s,.137,.021,.028,'#ebce94')
            disc(p,L,x,-.132,1.61,.047,.014,'#fee5a3',14)
    box(p,L,.417,.069,1.071,.157,.219,.044,DARK)
    box(p,L,.411,.056,1.098,.127,.117,.014,'#4c9592')
    if not p.sencilla:
        p.tubo(I,[(.427,.171,1.078),(.49,.199,.979),(.496,.183,.797),(.414,.124,.758),
                     (.381,.057,.941)],.008,7)
        for i in range(9):
            box(p,L,.379+i%3*.031,.14+i//3*.017,1.097,.022,.012,.011,STEEL,.001)


def hotdog(p):
    cart(p,2,1,'#9f2c21')
    for s in S:
        rail(p,I,(s*.911,-.319,.9),(s*.911,-.319,2.114),.037,STEEL,12)
        box(p,FAB,0,s*.298,2.141,2.161,.681,.047,R if s>0 else Y,cabeceo=s*16)
    for j in range(9):
        box(p,FAB,.233*(j-4),.621,1.979,.233,.022,.156,Y if j%2 else R,.01)
    rail(p,I,(0,.172,2.096),(0,.172,1.866),.02)
    lathe(p,0,.172,1.686,'#ffde95',[(.041,0),(.089,.059),(.079,.12),(.034,.198)],16,GLOW)
    box(p,I,-.363,.041,.94,1.176,.787,.097,'#413e3d')
    for j in range(3):
        x=.394+.214*j
        lathe(p,x,.223,.889,(R,Y,'#fff2bc')[j],[(.068,0),(.07,.25),(.037,.271),(.012,.362)],16)
    for i in range(3):
        x=-.747+i*.309+.025*sin(i*4)
        lathe(p,x,-.112,.991,'#8a4020',[(.108,0),(.114,.029),(.109,.051)],18)
        if not p.sencilla:
            box(p,L,x,-.112,1.048,.194,.196,.011,Y,0,giro=17)
            lathe(p,x,-.112,1.057,'#e7983b',[(.119,0),(.109,.044),(.064,.083)],18)
    for i in range(5 if not p.sencilla else 2):
        rail(p,L,(-.822+.046*cos(i),.062+i*.067,1.012),(-.476+.052*cos(i),.062+i*.067+.051*sin(i),1.012),.045,'#b84521',12)
    if not p.sencilla:
        for s in S:
            box(p,I,.693,-.176+s*.112,.966,.516,.196,.134,STEEL)
            box(p,I,.693,-.176+s*.112,1.041,.15,.046,.046,DARK)

        # Aceite quemado y gotas sobre la plancha. La pala se apoya por la punta.
        for i in range(24):
            a=2.399*i
            x=-.398+.436*cos(a)
            f=.059+.269*sin(2.11*a)
            r=.008+.021*(.5+.5*cos(i*.312))**2
            lathe(p,x,f,.9881,'#966034' if i%4 else '#4d2b18',
                  [(r,0),(r*.85,.003+i*.00011)],8,I)
        p.mover(-.217,.119,.997,giro=19)
        box(p,I,0,.04,0,.15,.14,.006,STEEL,.002)
        rail(p,I,(0,.099,0),(0,.232,.068),.023,STEEL,10)
        rail(p,M,(0,.211,.058),(0,.412,.161),.041,'#643729',10)
        for j in range(3):
            box(p,L,.038*(j-1),.042,.0037,.012,.082,.0017,DARK,0)
        p.mover()
        for i in range(6):
            box(p,L,.838,.405,.893+.009*i,.135,.164,.009,'#fffae4',.001,giro=-8+13*sin(i))
        # Bolsa de papel abierta y doblada con tres panes asomando.
        p.mover(.463,.414,.889,giro=-6)
        for side in S:
            box(p,L,side*.142,0,.094,.009,.141,.18,'#cc955f',0)
            box(p,L,0,side*.069,.09,.284,.009,.18,'#e8bd82',0)
            box(p,L,0,side*.083,.174,.299,.009,.043,'#ffda9a',.002,cabeceo=-31*side)
        for i in range(3):
            lathe(p,.085*(i-1),0,.071,'#e9a35d',[(.038,0),(.042,.141),(.034,.169),(.013,.183)],
                  14,ladeo=8*(i-1))
        p.mover()


CARROS.update(obleas=wafers,jugos=juice,dulces=sweets,perros=hotdog)
