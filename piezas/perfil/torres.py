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
