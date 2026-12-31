

from puesto import *
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'calle'))
from menudo import guacal


def recycling(p):
    for s in S:
        wheel(p,1.134*s,0,.337,s)
        rail(p,I,(s*.683,-.361,.377),(s*.683,-1.081,.811),.054)
        rail(p,L,(s*.683,-1.081,.813),(s*.683,-1.213,.852),.061,DARK)
        for k in S:
            box(p,I,s*1.039,k*.548,.768,.051,.05,.79)
        for j in range(4):
            box(p,M,0,.563*s,.58+.143*j,2.118,.056,.125,'#976738',.008)
            box(p,M,s*1.034,0,.58+.143*j,.054,1.143,.119,'#ae7d48')
    box(p,M,0,0,.44,2.124,1.158,.132,'#895334')
    rail(p,I,(-1.118,0,.337),(1.118,0,.337),.079)
    for i in range(3 if p.sencilla else 13):
        box(p,'tela',-.439,.1,.77+i*(.24 if p.sencilla else .068),1.096,.779,
            .241 if p.sencilla else .065,('#ad754a','#c08c58','#e7b571')[i%3],.009,giro=8*sin(i))
    for s in S:
        p.tubo(I,[(-.491+s*.276,-.334,.816),(-.491+s*.276,-.35,1.645),(-.491+s*.276,.548,1.645),
                  (-.491+s*.276,.567,.852)],.014,6,color='#755631')
        lathe(p,.517,.183*s+.066,.789,'#ccd1be',[(.201,0),(.249,.253),(.184,.547),(.053,.623),(.082,.669)],18,FAB)
    if not p.sencilla:
        for i in range(9):
            lathe(p,.084+.106*i,-.237,1.031,(G,'#aad9d1',BLUE)[i%3],[(.042,0),(.055,.138),
                  (.018,.22),(.019,.271)],11,ladeo=21+i)
        for i in range(4):
            rail(p,I,(.611,i*.078,1.021),(1.162,i*.078,1.893-.114*i),.052,STEEL)
        p.tubo(I,[(.571+.24*cos(i*pi/19),.334,1.611+.241*sin(i*pi/19)) for i in range(38)],
               .017,8,cerrado=True,color=STEEL)


def bags(p,trash=False):
    for j in range(3):
        x,f = ((j-1)*(.383 if trash else .467),.101 if j%2 else -.072)
        h = (.494 if trash else .749)+.1*sin(j*4)
        c = ('#20222a','#1e2a26','#34353d')[j] if trash else ('#ceb78d','#9f4921','#d9c9a2')[j]
        r = .209 if trash else .263
        lathe(p,x,f,0,c,[(r*.67,0),(r,h*.214),(r*.878,h*.734),(.029,h*.937),(.068,h)],
              12,L if trash else FAB,ladeo=(j-1)*7)
        if p.sencilla:
            continue
        lathe(p,x+.116*(j-1)*h,f,h*.913,'#99754c',[(.051,0),(.048,.028)],10)
        for i in range(8):
            a = i*pi/4
            u,v=x+.117*(j-1)*h,f
            if trash:
                rail(p,L,(u+r*.83*sin(a),v+r*.83*cos(a),h*.671),(u,v,h*.946),.026,c,5)
            else:
                lathe(p,u+.077*sin(a),v+.062*cos(a),h*.859,
                      '#af7b44' if j!=1 else '#bf5a45',[(.032,0),(.057,.047),(.031,.093)],7)
        if trash:
            for s in S:
                rail(p,L,(u,f,h*.917),(u+.071*s,f+.023*s,h+.029),.047,c,6)


def crates(p):
    # El cajón de madera es el del Chorro. El resto son retornables de plaza.
    if not p.sencilla:
        p.marco = guacal(p,-.253,.211,0,w=.476,d=.447,h=.313)
    for j in range(4):
        x,f = .249*(1 if j%2 else -1),.221*(1 if j<2 else -1)
        for i in range((5,4,3,4)[j]):
            if i==0 and j==0 and not p.sencilla:
                continue
            c=(R,G,BLUE,'#d28d23')[(j+i)%4]
            box(p,L,x,f,.313*(i+.5),.474,.433,.304,c,.009 if i==3 else 0)
            if not p.sencilla and j<2:
                box(p,L,x,f+.218,.313*i+.241,.177,.014,.047,DARK,.005)
                for k in range(4):
                    box(p,L,x+(k-1.5)*.103,f+.22,.313*i+.119,.019,.021,.179,c,0)


def chair(p):
    box(p,P,0,0,.437,.461,.462,.054,W,.016)
    for s in S:
        for k in S:
            box(p,P,s*.201,k*.187,.212,.041,.054,.444,W,.009,ladeo=-5*s,cabeceo=-6*k)
        box(p,P,.201*s,-.23,.657,.055,.06,.461,W,.013,cabeceo=-9)
        box(p,P,.219*s,-.033,.622,.05,.454,.047)
        box(p,P,.215*s,.144,.531,.04,.051,.19)
    box(p,P,0,-.263,.857,.451,.045,.096,W,.016,cabeceo=-9)
    for j in ([-2,0,2] if p.sencilla else range(-2,3)):
        box(p,P,j*.069,-.23,.631,.043,.034,.386,cabeceo=-9)
    if not p.sencilla:
        for j in range(7):
            box(p,P,.051*(j-3),0,.462,.028,.383,.007,W,.002)


def bottles(p):
    box(p,L,0,0,.761,.8,.8,.064,'#d3c9b3',.023)
    for k in S:
        for j in S:
            box(p,L,.327*k,.332*j,.37,.054,.058,.74,'#d4c3a2',.014)
    for i in range(2 if p.sencilla else 4):
        x,f = (.173*sin(4*i),.133*cos(4*i))
        lathe(p,x,f,.793,('#266740','#983e1f','#876e34','#3f6954')[i],
               [(.034,0),(.041,.013),(.04,.136),(.033,.166),(.016,.197),(.013,.25),(.018,.271)],16)
        if not p.sencilla:
            lathe(p,x,f,.851,Y if i%2 else '#ecdfbd',[(.042,0),(.042,.069)],16)
            lathe(p,x,f,1.059,R,[(.019,0),(.019,.016)],16)


def umbrella(p):
    shade(p,0,0,2.514,1.2)
    lathe(p,0,0,0,GRAY,[(.186,0),(.172,.041),(.069,.131)],12)


GRAY = '#908980'


def folded(p):
    rail(p,I,(0,0,0),(0,0,2.558),.041,STEEL,12)
    lathe(p,0,0,0,GRAY,[(.182,0),(.166,.041),(.071,.131)],12)
    lathe(p,0,0,1.041,BLUE,[(.196,0),(.103,.489),(.137,.831),(.031,1.463)],12,FAB)
    for j in range(4 if p.sencilla else 12):
        a = 2*pi*j/(4 if p.sencilla else 12)
        path=[(r*sin(a),r*cos(a),z) for r,z in [(.186,1.053),(.106,1.531),(.128,1.842),(.019,2.517)]]
        p.tubo(FAB,path,.027,6,color=(R,Y,G,BLUE)[j%4])
    if not p.sencilla:
        lathe(p,0,0,1.518,Y,[(.148,0),(.151,.065)],22,FAB)


CARGAS = dict(reciclaje=recycling,bultos=bags,basura=lambda p: bags(p,True),guacales=crates,silla=chair,mesa=bottles,sombrilla=umbrella,sombrilla_cerrada=folded)
