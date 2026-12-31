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
