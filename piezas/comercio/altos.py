"""Segundo y tercer piso. Las ventanas se apoyan sobre la alfajía."""
from vitrina import *


def base(p,w,h):
    frame(p,P,0,-.041,0,w,h,.074,.149)
    p.lamina(V,(0,-.536,h*.5),w-.04,h-.04)
    box(p,C,0,-.169,-.049,w+.16,.799,.098,'#d7c9af',.014)
    for s in S:
        box(p,C,(w-.049)*.5*s,-.283,h/2,.049,.529,h,'#d1af96')


def storage(p):
    base(p,2.4,1.6)
    for j in range(5):
        x=(j-2)*.383
        h=.336+.052*(j%3)
        box(p,FAB,x,-.338,h*.5+.024,.376,.323,h,'#ba8a54',.011,giro=4*sin(j))
        if not p.sencilla:
            box(p,FAB,x,-.167,h*.5+.024,.059,.032,h,'#e3c28d')
            box(p,L,x+.108,-.159,.188,.103,.026,.059,MILK,0)
        if j in (1,2,3):
            box(p,FAB,x-.043,-.333,h+.184,.37,.317,.317,'#ae7947',giro=-3)
            if not p.sencilla:
                box(p,FAB,x-.056,-.166,h+.184,.074,.019,.317,'#d9b16d')
    for i in range(-2,3):
        box(p,P,i*.38,-.016,.801,.037,.092,1.456)
    for j in range(3):
        box(p,P,0,-.029,.439+.36*j,2.252,.095,.038)
    if not p.sencilla:
        for x in (-.949,.946):
            frame(p,P,x,.024,1.147,.38,.391,.027,.049,STEEL)
            box(p,I,x,.064,1.218,.102,.041,.041)


def fan(p,x,f,z,r):
    n = 40 if not p.sencilla else 14
    disc(p,L,x,f,z,r,.026,DARK,n)
    if p.sencilla:
        for j in range(3):
            box(p,I,x,f+.04,z,.041,.024,1.867*r,STEEL,0,ladeo=60*j)
        return
    for i in range(4):
        a=i*pi/2
        box(p,I,x+.509*r*sin(a),f+.041,z+.509*r*cos(a),r*.407,.036,r*.825,STEEL,.013,
            ladeo=i*90+25)
    disc(p,I,x,f+.067,z,r*.167,.043,STEEL,20)
    for j in range(8):
        box(p,I,x,f+.117,z,.007,.008,r*1.952,'#686768',0,ladeo=j*22.5)
    for d in (.54,.93):
        p.tubo(I,[(x+d*r*sin(k*pi/20),f+.115,z+d*r*cos(k*pi/20)) for k in range(40)],
               .007,5,color='#989e9b',cerrado=True)


def office(p):
    base(p,1.5,1.5)
    box(p,P,0,-.059,.753,.047,.139,1.369)
    fan(p,-.285,-.241,.481,.326)
    box(p,I,-.285,-.199,.218,.04,.065,.365,STEEL)
    box(p,L,-.285,-.193,.052,.376,.303,.081,'#837459')
    for j in range(6 if p.sencilla else 12):
        box(p,L,0,-.166,1.383-j*(.118 if p.sencilla else .059),1.294,.07,
            .09 if p.sencilla else .05,'#d5c6a2',.004,cabeceo=-25,ladeo=1+j*.413)
    if not p.sencilla:
        for s in S:
            rail(p,L,(.491*s,-.139,.631-.061*s),(.491*s,-.139,1.406),.009,MILK,6)
        p.tubo(L,[(.611,-.118,1.424),(.61,-.114,.509),(.616,-.114,.484),(.637,-.114,.481),(.658,-.114,.503),(.659,-.117,1.348)],
               .005,5,color='#dba260')


def glass(p):
    frame(p,I,0,.101,0,3,3.2,.061,.189,'#334756')
    for j in range(3):
        x = j-1
        p.lamina(V,(x,.081,1.82),.993,2.518)
        box(p,L,x,.115,.314,.982,.111,.546,'#1b4c56')
        if j:
            box(p,I,x*.5,.111,1.61,.044,.147,3.102,'#365461')
    for z in (.571,2.463,3.102):
        box(p,I,0,.125,z,2.962,.169,.061,'#334856')
    if not p.sencilla:
        for j in range(7):
            for z in (.164,2.353):
                disc(p,I,(j-3)*.456,.192,z,.018,.017,STEEL,14)


def ledge(p):
    profile=[(-.169,0),(.114,0),(.124,.039),(.148,.039),(.152,0),(.237,0),(.251,.022),
             (.251,.241),(.223,.257),(.194,.245),(.182,.183),(.034,.183),(.013,.257),(-.169,.257)]
    sweep(p,[[(s*1.5,f,z) for f,z in profile] for s in S],'#ccc0a7',(0,1,4,5,7),C)
    if not p.sencilla:
        for j in range(8):
            box(p,C,-.981+.117*j,.249,.141+.031*sin(j),.083,.009,.142-.063*sin(3*j),'#998574',.004)


def cooler(p):
    box(p,L,0,.233,.309,.899,.332,.572,'#c8c1a7',.031)
    fan(p,-.119,.391,.327,.226)
    for s in S:
        box(p,I,.322*s,.217,.032,.058,.482,.064)
        strip(p,I,.294*s,.028,.294*s,-.121,.058,.048,.052)
    for j in range(5 if p.sencilla else 13):
        box(p,I,.268,.406,.123+(j*.086 if p.sencilla else j*.033),.208,.024,.016,STEEL,0)
    p.tubo(L,[(.371,.164,.148),(.482,.139,.125),(.481,.129,-.079),(.377,.127,-.175)],
           .022,9,color='#c8b68a')
    if not p.sencilla:
        for j in range(3):
            turn(p,.377,.127,-.298-j*.217,[(.007,0),(.013,.014),(.004,.061)],'#78b8ce',10)
        box(p,L,.269,.406,.529,.112,.031,.047,'#316973')


ALTA = dict(ventana_bodega=storage,ventana_oficina=office,vidrio_espejo=glass,losa=ledge,aire=cooler)
