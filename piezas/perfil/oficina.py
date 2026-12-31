"""Fachadas en metros. El cero de salida es la línea exterior del muro."""
from math import sin,cos,pi,atan2,degrees,hypot,radians
from obra import piece,bake,box,rail,frame,disc,sweep,strip,P,I,L,C,V,M,S,W,H
from random import Random

K,B,G='canteria','ladrillo','luz'
LIME,GRAY,INK,ALU,SEA='#ecdfc7','#b3b0aa','#262831','#9fa8ad','#3c595a'


def lite(p,x,f,z,w,h,tint=W):
    p.lamina(V,(x,f,z+h/2),w,h,color=tint)


def rain(p,w,f,z):
    if p.sencilla:
        return
    rng=Random(p.nombre)
    for i in range(6):
        h=rng.uniform(.038,.183)
        x=(-1 if i<3 else 1)*(w/2-rng.uniform(.112,.27))
        box(p,C,x,f+.001,z-h/2,.013+.011*(i%3),.005,h,'#968f84',0,afina=(1.77,1))


def glazing(p,x,f,z,w,h,n=3,al=INK):
    if p.sencilla:
        lite(p,x,f,z,w,h)
        return
    for j in range(n):
        u=x-w/2+w*(j+.5)/n
        lite(p,u,f,z,w/n,h,'#b1c5c9' if j==1 else W)
        box(p,I,u-w/n*.5,f,z+h/2,.061,.12,h,al)
        box(p,L,u-w/n*.5+.034,f+.009,z+h/2,.014,.018,h,'#473934',0)
    box(p,I,x+w*.5-.017,f,z+h/2,.05,.098,h,al)
    for t in (.031,h-.031):
        box(p,I,x,f,z+t,w,.097,.062,al)


def band(p):
    box(p,C,0,-.276,.589,3,.552,1.178,GRAY,.012)
    box(p,C,0,-.385,3.31,3,.644,.18,GRAY)
    glazing(p,0,-.189,1.164,3,2.066)
    if p.sencilla:
        box(p,I,0,-.17,2.279,.076,.092,2.053,INK)
        return
    box(p,K,0,-.031,1.124,3,.346,.093,LIME)
    rain(p,3,0,1.074)
    box(p,I,0,-.171,2.827,3,.136,.083,INK)


def grid(p):
    for s in S:
        box(p,C,1.372*s,-.322,1.7,.256,.644,3.4,'#cec5b5',.017)
        box(p,C,0,-.317,1.7+s*1.541,2.508,.634,.318,'#cec5b5',.015)
    glazing(p,0,-.6,.311,2.524,2.778,2)
    if not p.sencilla:
        rain(p,2.478,0,.31)
        box(p,I,0,-.55,2.31,2.511,.107,.077,INK)


def plant(p,x,f):
    p.torno(K,(x,f,0),[(.235,0),(.307,.512),(.317,.592)],18,color=LIME)
    for j in range(4 if p.sencilla else 11):
        a=2.399*j
        start=(x,f,.542)
        tip=(x+.298*cos(a),f+.289*sin(a),1.113+.357*sin(5.31*j))
        if not p.sencilla:
            rail(p,L,start,tip,.017,'#385138',6)
        for i in range(1 if p.sencilla else 5):
            u,v,z=tip[0],tip[1],tip[2]-i*.072
            d=.195*cos(a+1.19*i)
            e=.203*sin(a+1.19*i)
            p.malla('hoja',[(u,v,z),(u+.43*d-.33*e,v+.43*e+.33*d,z+.067),
                    (u+d,v+e,z+.037),(u+.49*d+.31*e,v+.49*e-.31*d,z+.052)],[(0,1,2,3)],
                    color='#416c48' if j%2 else '#729155')


def revolving(p):
    for z in (.021,3.115):
        p.torno(I,(0,-.932,z),[(1.413,0),(1.413,.091 if z<1 else .271)],
                48 if not p.sencilla else 18,color=ALU)
    rail(p,I,(0,-.932,.1),(0,-.932,3.19),.129,ALU,18)
    for j in range(3):
        p.mover(0,-.932,0,giro=120*j-17)
        lite(p,.692,0,.134,1.22,2.954,'#b1cbda')
        frame(p,I,.692,0,.111,1.276,3.003,.048,.094,ALU)
        if not p.sencilla:
            box(p,I,.681,.074,1.067,1.216,.047,.069,'#ba9259')
            for k in range(4):
                disc(p,L,1.041-.026*k,.014,1.302+.052*sin(k),.011,.005,'#81959e',10)
            for k in (.178,2.914):
                disc(p,I,1.31,.049,k,.014,.006,INK,12)
        p.mover()
    for s in S:
        p.torno(I,(0,-.932,.109),[(1.339,0),(1.387,0),(1.387,3.008),(1.339,3.008),(1.339,0)],
                24 if not p.sencilla else 10,arco=(90*s+54,90*s+126),color=ALU,tapas=False)


def lobby(p):
    box(p,K,0,-2.513,3.4,6,.162,6.8,'#bcac99')
    for z in (.029,6.733):
        box(p,K,0,-1.031,z,6,3.033,.124,LIME)
    for s in S:
        box(p,K,s*2.872,-1.236,3.4,.256,2.64,6.8,LIME)
        box(p,I,s*1.516,-.172,1.736,.131,.21,3.465,ALU)
        plant(p,s*2.138,-.432)
        lite(p,s*2.17,-1.311,1.284,1.158,2.166)
    box(p,I,0,-.321,3.491,5.673,.733,.316,ALU)
    glazing(p,0,-.354,3.647,5.636,3.02,6,ALU)
    box(p,K,0,-2.185,.578,4.1,.472,1.156,'#856952')
    box(p,K,0,-2.089,1.146,4.32,.699,.113,LIME)
    for s in S:
        rail(p,I,(s*1.671,-.944,5.331),(s*1.671,-.944,6.73),.026,ALU)
    box(p,G,0,-.944,5.31,3.647,.257,.107,'#ffe8b7')
    if not p.sencilla:
        for s in S:
            box(p,G,1.983*s,-.441,3.318,.903,.135,.074,'#fff5d4')
            box(p,I,s*1.546,-2.161,1.378,.585,.087,.34,INK)
    revolving(p)


FACADE=dict(franja=band,reticula=grid)
STREET=dict(vestibulo=lobby)
