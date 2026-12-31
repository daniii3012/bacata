"""Cada torre usa su propio juego de tramos. El vidrio se enciende por cuarto."""
from oficina import (box,strip,frame,disc,lite,glazing,lobby,plant,rain,rail,vents,
                     C,K,B,V,I,G,W,L,S,LIME,GRAY,INK,ALU)


def slab(w,d,h,mat=C,tint=GRAY):
    def build(p):
        box(p,mat,0,-d/2,h/2,w,d,h,tint,.021)
    return build


def arcade(p):
    box(p,K,0,-.237,.213,6,.476,.426,LIME)
    glazing(p,0,-.311,.41,6,5.939,5,ALU)
    box(p,K,-2.782,-.284,3.4,.436,.568,6.8,LIME,.023)
    box(p,C,0,-.284,6.413,6,.562,.774,GRAY)
    if not p.sencilla:
        box(p,I,0,-.211,3.21,6,.213,.118,INK)
        box(p,I,-2.742,.011,1.456,.201,.111,.548,INK)
        box(p,G,-2.742,.069,1.491,.122,.066,.279,'#ffe1ad')
        rain(p,6,0,.406)


def ribs(p):
    for x in (-1.5,1.5):
        box(p,K,x,-.279,1.7,.551,.558,3.4,LIME,.024)
        p.lamina(G,(x,.006,1.7),.189,3.355,color='#86b5ff' if x<0 else '#f7c37b')
        if not p.sencilla:
            box(p,I,x,0,1.7,.227,.01,3.4,ALU)
        lite(p,x,-.434,.986,3,2.414,'#a2b1b0' if x>0 else '#b0b4c0')
    if p.sencilla:
        p.lamina(I,(0,-.362,.495),6,.99,color=INK)
    else:
        box(p,I,0,-.399,.499,6,.172,.998,INK)
        for x in (-2.96,0):
            box(p,I,x,-.419,2.152,.097,.167,2.451,INK)
        box(p,I,0,-.376,3.36,6,.135,.08,ALU)
        rain(p,6,-.313,.905)


def lookout(p):
    glazing(p,0,-.68,.176,6,2.845,5,ALU)
    for z in (.112,3.062):
        box(p,K,0,-.341,z,6,.961,.224,LIME)
    for x in (-1.5,1.5):
        box(p,K,x,-.421,1.612,.319,.579,2.811,LIME)
        if not p.sencilla:
            box(p,I,x,.081,.599,.057,.053,1.035,ALU)
    if p.sencilla:
        p.lamina(I,(0,.112,1.107),6,.076,color=ALU)
    else:
        box(p,I,0,.074,1.107,6,.078,.076,ALU)
    if not p.sencilla:
        lite(p,0,.078,.236,6,.838,'#adc8cf')


PARTES={'colpatria':dict(entrada=lobby,zocalo=arcade,terraza=slab(43,43,.43,K,LIME),
                          fuste=ribs,retorno=slab(.4,.4,156.2,K,LIME),mirador=lookout,
                          cubierta=slab(36,36,.29,K,LIME))}

def avi_base(p):
    for z,h,w,c in ((.131,.262,4,GRAY),(.362,.2,3.88,LIME),(3.109,5.3,3.533,'#bba895'),
                    (5.927,.364,3.695,LIME),(6.436,.728,3.969,GRAY)):
        box(p,C,0,-2,z,w,w,h,c,.024)
    if not p.sencilla:
        for s in S:
            for j in range(4):
                x=(j+.2)*.459*s
                box(p,C,x,-.23,3.102,.047,.047,5.282,'#817668')
                box(p,C,1.766,x-2,3.103,.047,.047,5.278,'#817668')
        rain(p,3.597,-.232,5.725)


def avi_pillar(p):
    box(p,C,0,-2,62.9,4,4,125.8,'#bfaf99',.028)
    for j in range(2):
        p.mover(0 if not j else 2,0 if not j else -2,0,giro=j*90)
        box(p,I,0,.016,62.9,.185,.038,125.8,'#76695e')
        if not p.sencilla:
            for k in range(1,37):
                p.lamina(C,(0,.011,k*3.4),3.991,.045,color='#938376')
        p.mover()


def screen(p):
    for x in (-1.5,1.5):
        lite(p,x,-.257,1.188,3,2.212,'#63727a' if x<0 else '#656566')
        box(p,I,x-1.439,-.189,2.294,.122,.234,2.212,INK)
    box(p,I,0,-.146,.597,6,.292,1.194,'#29292b')
    if not p.sencilla:
        box(p,I,0,-.162,3.341,6,.25,.118,INK)
        box(p,I,0,.01,1.102,6,.059,.056,'#786b60')
        for x in (-1.5,1.5):
            box(p,I,x,-.201,2.29,.049,.194,2.205,INK)
        rain(p,6,0,1.022)


def avi_cap(p):
    box(p,I,0,-19,.652,37.98,37.98,1.304,INK)
    box(p,C,0,-19,1.317,38,38,.166,GRAY)
    if not p.sencilla:
        for i in range(4):
            p.mover(0,-19,0,giro=i*90)
            for j in range(6):
                box(p,I,0,19,.156+j*.196,35.914,.096,.062,'#645c55')
        p.mover()


PARTES['avianca']=dict(entrada=lobby,fondo=arcade,pie=avi_base,columna=avi_pillar,pantalla=screen,
                       transferencia=slab(38,38,.637,C,'#72685e'),corona=avi_cap)

def stair(p):
    box(p,C,0,-2.5,5.103,4.5,5,10.206,'#9e8e7b')
    for s in S:
        box(p,I,0,-2.5+s*2.498,5.133,.49,.146,10.204,INK)
        if not p.sencilla:
            for i in range(7):
                box(p,K,0,-2.5+s*2.513,1.313+i*1.356,4.506,.082,.08,LIME)


def blue(p):
    for x in (-1.5,1.5):
        lite(p,x,-.186,.14,3,3.26,'#85b3b8' if x>0 else '#aac6cb')
    box(p,I,0,-.107,.211,6,.214,.422,'#506673')
    if p.sencilla:
        for x in (-2.95,0):
            p.lamina(I,(x,-.14,1.895),.099,2.982,color=INK)
        return
    for j in range(6):
        box(p,I,j-2.96,-.138,1.864,.081,.147,3.072,ALU)
    box(p,I,0,-.129,2.574,6,.124,.061,ALU)
    rain(p,6,0,.414)


def balcony(used):
    def build(p):
        lite(p,0,-.184,.137,6,3.263,'#acc3cb')
        box(p,C,0,.452,.097,6,1.492,.194,LIME)
        box(p,I,0,1.147,1.251,6,.079,.065,INK)
        lite(p,0,1.141,.25,6,.982,'#96b1bc')
        if not p.sencilla:
            for j in range(6):
                box(p,I,j-2.96,1.157,.74,.053,.064,1.097,ALU)
                box(p,I,j-2.97,-.14,1.789,.067,.152,3.222,INK)
            for s in S:
                box(p,I,2.967*s,.512,.738,.066,1.273,1.1,'#60777b')
            rain(p,6,1.198,.191)
            if used:
                plant(p,1.785,.428)
                box(p,'tela',-.941,1.163,.956,1.311,.11,.726,'#ac785d',.028)
                for j in range(6):
                    box(p,'tela',-1.531+j*.219,1.21,.936,.09,.061,.596,'#d8b080',.016)
    return build


def shop(p):
    arcade(p)
    box(p,I,0,.34,3.68,6,1.516,.172,'#425666')
    if not p.sencilla:
        for u in (-2,0,2):
            box(p,G,u,.618,3.582,.937,.196,.041,'#fff0c6')
            box(p,I,u,.811,4.232,.043,.049,1.632,ALU,cabeceo=37)


def gallery(p):
    blue(p)
    box(p,I,0,-.117,3.465,6,.294,.27,INK)


PARTES['bacata']=dict(entrada=lobby,local=shop,nucleo=stair,galeria=gallery,placa=slab(51,46,.416),
                      vidrio=blue,balcon=balcony(False),habitado=balcony(True),
                      techo_alto=slab(24,24,.215),techo_bajo=slab(18,24,.215))

def landing(p):
    box(p,K,0,-8,.117,46,16,.234,'#cbbaa5')
    for s in S:
        box(p,C,s*19,-31,1.308,8,30,2.618,GRAY)


def step(p):
    box(p,K,0,-.18,.075,15,.36,.15,'#cbbaa5',.01)
    if not p.sencilla:
        box(p,I,0,-.337,.147,14.99,.037,.01,ALU)
        for s in S:
            box(p,G,6.644*s,-.364,.074,.977,.015,.057,'#ffefc9')


def garden(p):
    box(p,C,0,-7.967,1.194,16,15.934,2.388,GRAY)
    box(p,K,0,-7.926,2.377,16,15.852,.121,LIME)
    box(p,'tierra',0,-11,2.442,14.117,6.937,.088,'#554638')
    if not p.sencilla:
        for j in range(5):
            p.mover(2.722*(j-2),-8.44,1.953,giro=j*62)
            plant(p,0,0)
        p.mover()


def braces(p):
    for s in S:
        strip(p,K,0,0,s*14.69,13.6,.483,.766,.811,'#fff9ee',.024)
        strip(p,K,s*14.69,13.6,0,27.2,.483,.766,.811,'#fff9ee',.024)
    box(p,I,0,.177,13.601,30,.244,.313,LIME)
    if not p.sencilla:
        for j in range(1,8):
            for s in S:
                box(p,I,s*14.69*min(j,8-j)/4,.121,j*3.4,.535,1.189,.356,ALU)
        for x,z in ((-14.667,13.6),(14.667,13.6),(0,.535),(0,26.665)):
            box(p,I,x,.461,z,.754,.943,1.04,LIME,.018)
            for v in S:
                disc(p,I,x+.196*v,.943,z,.075,.049,GRAY)


def atr_top(p):
    box(p,I,0,-15,1.123,29.411,29.411,2.246,'#62808a')
    box(p,K,0,-15,2.511,30,30,.578,'#f5f5ea')
    if not p.sencilla:
        for j in range(4):
            p.mover(0,-15,0,giro=90*j)
            for i in range(22):
                box(p,I,1.35*(i-10.5),14.783,1.11,.157,.316,2.22,LIME,0,giro=-15)
        p.mover()


PARTES['atrio']=dict(entrada=lobby,pasaje=arcade,atrio=landing,grada=step,jardin=garden,piel=blue,
                     cruz=braces,nudo=slab(.56,.56,165.6,K,LIME),remate=atr_top)

BRONZE='#7c5b43'


def display(p):
    for z,h in [(.258,.516),(3.488,.661)]:
        box(p,B,0,-.208,z,6,.416,h,'#ca9d82')
    box(p,B,-2.671,-.211,3.4,.658,.602,6.8,'#ddaf96')
    for z,h in [(.491,2.732),(3.761,2.805)]:
        glazing(p,.316,-.343,z,5.367,h,4,BRONZE)
    box(p,I,0,.624,3.149,6,1.94,.211,BRONZE)
    if not p.sencilla:
        box(p,I,0,1.534,3.064,6,.162,.203,INK)
        for s in S:
            x=.328+s*.173
            rail(p,I,(x,-.265,1.004),(x,-.265,1.578),.035,LIME,10)
            for z in (1.061,1.523):
                rail(p,I,(x,-.263,z),(x,-.366,z),.025,BRONZE,10)
            for j in range(3):
                box(p,G,s*(j+.511),.962,3.024,.632,.14,.066,'#ffe4b7')
        rain(p,6,0,.431)


def ribbon(w,p,pier=False):
    box(p,B,0,-.313,.492,w,.626,.984,'#d9a98b')
    box(p,K,0,-.29,.944,w,.721,.094,'#cca77a')
    for s in S:
        lite(p,s*w/4,-.242,.975,w/2,2.425,'#b9aba4' if s<0 else '#a1968f')
    box(p,I,0,-.188,3.299,w,.233,.202,BRONZE)
    if pier:
        box(p,B,0,-.134,1.7,1.208,.68,3.4,'#e4b49c',.015,veta='z')
    if not p.sencilla:
        for j in range(4):
            if pier and j==2:
                continue
            box(p,I,(j-2)*w/4+.044,-.214,2.096,.087,.169,2.271,BRONZE)
        rain(p,w,0,.891)


def penthouse(p):
    box(p,B,0,-6,1.043,11,12,2.086,'#bc907a')
    box(p,K,0,-6,2.109,11.244,12.244,.182,'#c5ab90')
    if not p.sencilla:
        for j in (-3.214,0,3.214):
            vents(p,j,0,1.204,2.831,1.256,8)


PARTES['chile']=dict(entrada=lobby,vitrina=display,losa=slab(54,54,.386,K,'#dcba95'),
                     machon=lambda p:ribbon(6,p,True),cinta=lambda p:ribbon(6,p),
                     ochava=lambda p:ribbon(3*2**.5,p,True),
                     corona=slab(18,24,.4,K,'#debfa5'),cuarto=penthouse)
