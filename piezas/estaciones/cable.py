"""Terminal del cable. El eje de entrada de las cabinas es la salida local."""
from bus import *


def panel(p,x,f,z,w,h,trim=STEEL):
    p.lamina(V,(x,f,z+h/2),w,h)
    frame(p,I,x,f,z,w+.043,h+.035,.055,.096,trim,0)


def shell(p):
    n=10 if p.sencilla else 32
    def top(x):
        return 10.11-3.173*(x/17.5)**2
    for i in range(n):
        x=-17.5+35*i/n
        u=x+35/n
        p.placa(H,(0,-14,0),[(x,top(x)),(u,top(u)),(u,top(u)+.212),(x,top(x)+.212)],
                28,bisel=0,color=CREAM)
    for s in S:
        box(p,P,s*17.419,0,6.974,.167,28,.416)
        for j in range(4):
            f=(j-1.5)*8.426
            rail(p,I,(s*13,f,0),(s*15.814,f,top(15.814)),.394,PALE,18)
            rail(p,I,(s*13.983,f,2.611),(s*8.738,f,top(8.738)),.273,PALE,16)
            box(p,C,s*13,f,.346,.953,.938,.692,'#9d9287')
            if not p.sencilla:
                lamp(p,s*7.633,f,top(9)-.413,5.231)
        if not p.sencilla:
            for j in range(6):
                x=s*(4.652+2.312*j)
                panel(p,x,13.616,.267,2.261,top(x)-.712,STEEL)
                box(p,P,x,13.633,.146,2.313,.231,.292)
        else:
            panel(p,s*10.49,13.616,.295,13.574,6.144,STEEL)
    if not p.sencilla:
        for f in (-13.867,-4.213,4.213,13.867):
            p.tubo(P,[(x,f,top(x)-.139) for x in range(-17,18)],.165,10)
        for j in range(-6,7):
            panel(p,j*2.585,-13.779,.21,2.523,top(j*2.585)-.734)
    else:
        for j in (-1,0,1):
            p.lamina(V,(j*11.3,-13.779,3.464),11.29,6.562,giro=180)
    box(p,C,0,-13.779,.103,34.13,.139,.228,PALE,0)
    for s in S:
        box(p,I,s*16.914,-13.779,3.523,.111,.119,7.043,STEEL,0)
        if not p.sencilla:
            for j in range(6):
                f=(j-2.5)*4.34
                box(p,I,17.112*s,f,6.694,.121,.136,.761,STEEL,0)
    box(p,P,0,13.721,8.914,7.283,.471,1.089)
    lamp(p,0,13.681,8.287,5.941)


def wheel(p):
    n=64 if not p.sencilla else 36
    p.torno(P,(0,0,0),[(2.176,-.245),(2.5,-.245),(2.5,-.121),(2.392,-.083),
            (2.392,.083),(2.5,.121),(2.5,.245),(2.176,.245),(2.176,-.245)]
            if not p.sencilla else [(2.176,-.241),(2.5,-.241),(2.5,.241),(2.176,.241),(2.176,-.241)],
            n,tapas=False)
    p.torno(I,(0,0,-.462),[(.529,0),(.53,.872),(.347,.986),(.347,1.616)],n//2,color=STEEL)
    for j in range(10):
        a=j*36
        p.mover(giro=a)
        box(p,P,0,1.313,0,.194,1.832,.227)
        if not p.sencilla:
            p.torno(I,(0,.392,-.519),[(.048,0),(.048,.095)],6,color=BLACK)
            box(p,I,0,1.313,-.124,.068,1.733,.043,STEEL)
    p.mover()
    box(p,I,0,0,1.234,1.883,1.261,.537,BLACK)
    p.torno(I,(.526,0,1.491),[(.498,0),(.498,.842),(.379,.951)],n//2,color='#526a73')
    for s in S:
        box(p,I,s*.815,0,1.076,.259,6.611,.34,STEEL)
        for j in S:
            box(p,P,s*.815,3.152*j,2.58,.269,.276,3.29)
    if not p.sencilla:
        for j in range(21):
            box(p,I,.526+.503*sin(.2992*j),.503*cos(.2992*j),1.993,.043,.067,.68,STEEL,giro=17.143*j)


def mast(p):
    p.torno(C,(0,0,0),[(1.126,0),(1.126,1.174),(.955,1.407)],20,color='#afa594')
    p.torno(I,(0,0,1.307),[(.846,0),(.81,.46),(.434,18.927)],20,color=PALE)
    box(p,I,0,0,20.173,7.949,.819,.782,STEEL)
    box(p,LIGHT,0,0,21.873,.258,.241,.254,'#ff4831')
    rail(p,I,(0,0,20.32),(0,0,21.854),.088,STEEL,10)
    for s in S:
        rail(p,I,(0,0,17.811),(3.427*s,0,20.093),.241,PALE,14)
        box(p,I,2.436*s,0,19.452,.362,4.112,.261,BLACK)
        for i in range(4):
            p.torno(L,(2.436*s,(i-1.5)*1.04,19.092),[(.389,-.117),(.394,.117)],
                    24 if not p.sencilla else 12,ladeo=90,color=BLACK)
        rail(p,I,(s*.279,.981,1.184),(s*.279,.702,21.043),.052,STEEL,10)
    if not p.sencilla:
        for i in range(62):
            box(p,I,0,.977-.0045*i,1.427+.316*i,.598,.061,.041,PALE,0)
        for i in range(3):
            p.torno(I,(0,0,1.416+7*i),[(.891-.143*i,0),(.891-.143*i,.136)],24,color=RUST)
        for s in S:
            for i in range(4):
                p.torno(I,(2.545*s,(i-1.5)*1.04,19.092),[(.237,0),(.237,.11)],18,
                        ladeo=90*s,color=PALE)


CABLE=dict(cable_techo=shell,cable_rueda=wheel,cable_pilona=mast)
