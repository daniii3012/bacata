

from puesto import *

INK = (BLUE,'#772447',Y,'#255248',R,'#693b25','#f0deac','#243965')


def table(p,w,d,h=.817):
    box(p,M,0,0,h-.037,w,d,.074,'#d69c67')
    for s in S:
        for k in S:
            box(p,I,s*(w*.5-.09),k*(d*.5-.06),h/2,.051,.052,h-.041)
        box(p,I,0,s*(d*.5-.06),.489,w-.138,.047,.051)
    if not p.sencilla:
        for s in S:
            strip(p,I,s*w*.417,.188,0,h-.046,d*.424,.047,.049)


def flowers(p):
    for j,c in enumerate((R,'#fff3dc',Y,'#ce599f')):
        x=(j-1.5)*.46
        h=.214 if j%2 else .066
        f=-.186 if j%2 else .238
        box(p,M,x,f,h/2,.44,.523,h,'#a97c4e')
        lathe(p,x,f,h,('#277979','#144c37',BLUE,'#498551')[j],
              [(.148,0),(.207,.326),(.224,.343),(.218,.377)],18)
        for branch in range(3 if p.sencilla else 18):
            angle=branch*2.4+.741*j
            a,b=cos(angle),sin(angle)
            reach=.187+.067*sin(3.793*branch)
            rise=.247+.097*cos(5.313*branch)
            def stem(t):
                return x+reach*t*a, f+reach*t*b, h+.278+rise*t
            if not p.sencilla:
                rail(p,L,stem(0),stem(1.04),.006,'#37552c',4)
            for k in range(4 if p.sencilla else 6):
                u,v,w=stem(.27+.129*k)
                theta=angle+(.84 if k%2 else -.84)
                dx,dy=cos(theta),sin(theta)
                length=.108 if p.sencilla else .066+.015*sin(.35*branch+k)
                pts=[(u+length*(t*dx-r*dy),v+length*(t*dy+r*dx),w+length*z)
                     for t,r,z in [(0,0,0),(.33,.216,.184),(.7,.193,.23),
                                   (1,0,.092),(.67,-.166,.17),(.324,-.2,.157)]]
                if p.sencilla:
                    pts=[pts[i] for i in (0,1,3,4)]
                p.malla('hoja',pts,[tuple(range(len(pts)))],color='#305637' if k<3 else '#63893c')
        for i in range(3 if p.sencilla else 8):
            a=i*2.399
            u,v=x+.196*cos(a),f+.173*sin(a)
            z=h+.681+.241*j/4+.181*sin(i*5.34)
            if p.sencilla:
                rail(p,L,(x,f,h+.318),(u,v,z+.027),.025,G,4)
                lathe(p,u,v,z,c,[(.051,0),(.086,.072),(.025,.137)],10)
                continue
            rail(p,L,(x,f,h+.279),(u,v,z+.019),.011,G,5)
            if j==0:
                lathe(p,u,v,z,c,[(.031,0),(.062,.063),(.041,.111)],11)
                p.mata((u,v,z+.09),(.051,.048,.02),9,.039,['#fb5c50','#b82443'],semilla=i)
            elif j==1:
                lathe(p,u,v,z,c,[(.012,0),(.031,.078),(.073,.144)],12,tapas=False,ladeo=12)
                rail(p,L,(u,v,z+.049),(u+.026,v,z+.183),.023,Y)
            elif j==2:
                disc(p,L,u,v,z,.061,.053,'#6d3b18',14)
                for k in range(10):
                    t = k*pi/5
                    p.malla(FAB,[(u+.041*sin(t),v+.031,z+.041*cos(t)),
                        (u+.091*sin(t-.281),v+.02,z+.091*cos(t-.281)),
                        (u+.119*sin(t),v+.04,z+.119*cos(t)),
                        (u+.091*sin(t+.281),v+.02,z+.091*cos(t+.281))],[(0,1,2,3)],color=Y)
            else:
                p.mata((u,v,z),(.062,.071,.062),26,.062,[c,'#ef9eb2','#ece4ab'],semilla=i)


def papers(p):
    box(p,P,0,-.329,1.024,1.571,.091,2.048)
    for s in S:
        box(p,P,s*.766,0,1.032,.068,.778,2.064)
        box(p,I,s*.653,0,.061,.261,.796,.116)
    box(p,P,0,.016,.442,1.528,.741,.884)
    box(p,H,0,.074,.89,1.622,.819,.057,STEEL)
    box(p,P,0,.126,2.06,1.783,1.102,.134,cabeceo=6)
    for i in range(3):
        for j in range(6):
            x,f,z = (j-2.5)*.232,-.147+i*.133,1.103+i*.308
            box(p,L,x,f,z,.219,.042,.304,INK[(i+j*3)%8],.003,cabeceo=-9)
            if not p.sencilla:
                box(p,L,x,f+.012,z+.111,.189,.017,.035,'#f9e6c7',0)
                disc(p,L,x,f+.036,z-.033,.062,.009,INK[(i+2*j+2)%8],12)
        rail(p,I,(-.738,f+.023,z+.159),(.738,f+.023,z+.159),.012)
        box(p,L,.436*(i-1),.267,.957,.399,.247,.092,'#d4cdbd',giro=5-i*3)


def sidewalk(p):
    box(p,FAB,0,0,.017,1.799,1.2,.026,'#265579')
    for i in range(4):
        x = (i-1.5)*.421
        lathe(p,x,-.378,.034,INK[i],[(.134,0),(.131,.063),(.096,.117),(.041,.151)],18,FAB)
        box(p,FAB,x,-.238,.045,.191,.174,.025,INK[i],.011)
        for s in S:
            box(p,FAB,x+s*.073,.371,.061,.132,.338,.056,INK[i+3])
            box(p,FAB,x+s*.073,.503,.071,.132,.066,.063,'#e9e2c5')
            if not p.sencilla:
                box(p,FAB,x+.041+s*.073,.211,.06,.163,.099,.051,INK[i+3],.016)
        for j in range(1 if p.sencilla else 2):
            f = j*.151-.071
            for s in S:
                lathe(p,x+s*.056,f,.052,DARK,[(.048,0),(.048,.017)],20)
                if not p.sencilla:
                    rail(p,L,(x+s*.102,f,.064),(x+s*.093,f-.091,.087),.01,DARK)
            rail(p,L,(x-.046,f,.062),(x+.046,f,.062),.012,'#c99a6d')


def books(p):
    table(p,2.4,.8)
    for j in range(10):
        x=(j-4.5)*.219
        n = 1 if p.sencilla else 3+(j%4)
        for i in range(n):
            h = .173 if p.sencilla else .037
            a = 7*cos(j+i)
            box(p,L,x,.155,.817+h*(i+.5),.218,.304,h,INK[(j+i)%8],.003,giro=a)
            if not p.sencilla:
                box(p,L,x,.159,.817+h*(i+.5),.206,.311,h*.718,'#e9d9aa',0,giro=a)
    n = 17 if p.sencilla else 43
    for j in range(n):
        x = (2.233/n)*(j-(n-1)/2)
        h = .188+.123*(.5+.5*cos(2.331*j))
        box(p,L,x,-.191,.817+h/2,2.21/n,.201,h,INK[(3*j)%8],.004)
        if not p.sencilla:
            box(p,L,x,-.087,.817+h*.811,2.046/n,.009,.022,'#ecc76e',0)


def shine(p):
    box(p,M,0,-.148,.382,.62,.489,.764,'#b27346')
    box(p,'tela',0,-.148,.798,.638,.526,.087,'#39262a',.035)
    box(p,'tela',0,-.383,1.147,.644,.111,.639,'#472d27',.036,cabeceo=-9)
    box(p,M,0,.239,.133,.77,.417,.266,'#b7662f')
    for s in S:
        rail(p,I,(s*.17,.268,.233),(s*.17,.316,.421),.049)
        box(p,I,s*.17,.31,.424,.135,.223,.046,'#706048',.018,cabeceo=-9)
        rail(p,I,(s*.346,-.378,0),(s*.346,-.378,1.982),.037)
        box(p,M,s*.333,-.095,.996,.075,.48,.07,'#8c532a')
        lathe(p,s*.314,.156,.269,DARK,[(.056,0),(.056,.034),(.058,.041)],22)
        box(p,M,s*.295,.382,.292,.177,.069,.046,'#be8b55',.019)
        for i in range(2 if p.sencilla else 10):
            box(p,FAB,s*.295+.015*(i-4),.382,.329,.014,.066,.046,SOFT,0)
    box(p,FAB,0,.024,2.019,1.051,1.118,.065,'#1b625d',cabeceo=10)
    for j in range(7):
        box(p,FAB,(j-3)*.15,.56,1.881,.149,.025,.128,'#d6b060' if j%2 else '#1b625d')


SOFT = '#4b3623'


def produce(p):
    cart(p,2.2,1.1,'#80502c',.724)
    for i in range(3):
        box(p,M,0,.559,.417+.121*i,2.169,.045,.109,'#c48a50')
    for j,c in enumerate(('#b58147','#e9c13e','#3d652d')):
        x = (j-1)*.667
        box(p,M,x,.387,.811,.657,.053,.18,'#e4ab68')
        for i in range(4 if p.sencilla else 17):
            u = x+(i%4-1.5)*.148
            f = .257-.153*(i//4)
            if j==1:
                p.tubo(L,[(u-.056,f,.771),(u-.027,f,.901),(u+.052,f,.973)],.046,8,color=c)
            else:
                lathe(p,u,f,.728,c,[(.041,0),(.086,.069),(.039,.132 if j==0 else .193)],10,ladeo=9*i%36)
    rail(p,I,(.945,-.337,.716),(.945,-.337,1.897),.044)
    rail(p,I,(.945,-.337,1.891),(.793,.154,1.891),.04)
    disc(p,I,.794,.073,1.679,.154,.102,STEEL,28)
    disc(p,L,.794,.176,1.679,.129,.012,'#f2e7ce',26)
    strip(p,L,.794,1.679,.853,1.763,.193,.012,.008,R)
    for s in S:
        rail(p,I,(.793,.124,1.552),(.793+.172*s,.124,1.172),.012)
    lathe(p,.793,.124,1.062,STEEL,[(.074,0),(.205,.088),(.213,.117)],22,I)


def tent(p):
    table(p,2.531,.893)
    for s in S:
        for k in S:
            rail(p,I,(1.437*s,1.437*k,0),(1.437*s,1.437*k,2.064),.041,STEEL)
            rail(p,I,(1.437*s,1.437*k,2.062),(0,0,2.809),.04,STEEL)
    for j in range(4):
        p.mover(giro=90*j)
        p.malla(FAB,[(-1.5,1.5,2.09),(1.5,1.5,2.09),(0,0,2.826)],[(0,1,2)],color='#eee0b3' if j%2 else G)
        box(p,FAB,0,1.489,1.991,3,.039,.198,'#39724c')
    p.mover()
    for j in range(3):
        x = (j-1)*.741
        box(p,M,x,0,.926,.682,.511,.218,'#ae703f')
        if not p.sencilla:
            for i in range(12):
                lathe(p,x+(i%4-1.5)*.145,.134-(i//4)*.136,1.009,(R,Y,G)[j],
                      [(.042,0),(.077,.051),(.044,.112)],9)


PUESTOS = dict(flores=flowers,periodicos=papers,plastico=sidewalk,libros=books,lustrabotas=shine,verdulero=produce,carpa=tent)
