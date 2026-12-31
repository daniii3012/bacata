"""Metropolitana. Frente sobre el atrio de Bolívar."""
from sitio import *

NAME, PREFIX, PITCH = 'catedral','cat_', (18,20)


def portada(p):
    wall(p,12,14,1.873,GOLD,f=-.384)
    archway(p,0,0,2.826,6.975,0,GOLD,K,True,width=.598,depth=.651,n=42)
    for s in S:
        wall(p,2.538,11.422,.799,GOLD,x=s*4.726,f=.201)
        wall(p,2.492,1.73,1.496,'#cb985a',x=s*4.733,f=1.037)
        for u in (4.1,5.38):
            x = s*u
            shaft(p,x,.746,1.663,.494,9.377,GOLD,n=18)
            wall(p,1.315,.57,1.209,CREAM,K,x,10.874,1.338)
            if not p.sencilla:
                for j in range(5):
                    a = pi*(j-2)/5
                    p.torno(K,(x+.487*sin(a),.746+.487*cos(a),9.827),
                        [(.066,0),(.118,.385),(.024,.657)],6,color=CREAM,ladeo=18*sin(a),cabeceo=17*cos(a))
        if not p.sencilla:
            for j in range(5):
                disc(p,I,s*2.417,.135,.705+1.341*j,.071,.096,'#96723b',12)
            p.tubo(I,[(s*.457+.154*cos(i*pi/22),.277,1.835+.172*sin(i*pi/22))
                   for i in range(44)],.026,6,color='#a48346',cerrado=True)
            disc(p,I,s*.457,.108,2.001,.094,.188,'#a48346',28)
    if not p.sencilla:
        for i in range(13):
            a = (i+.5)*pi/13
            arch(p,0,6.975,[(2.911,.568),(2.911,.69),(3.37,.69),(3.37,.568)],GOLD,3,
                 a-.111,a+.111,K)
        for i in range(19):
            wall(p,.356,.389,.571,CREAM,x=.621*(i-9),z=12.881,f=1.074,b=0)
    wall(p,12,2.563,1.228,GOLD,z=11.437,f=.671)
    band(p,12,11.372,.693,CREAM,f=1.491)
    band(p,12,13.114,.886,GOLD,f=1.624)
    wall(p,1.261,1.802,1.102,CREAM,z=9.872,f=.861)
    disc(p,K,0,.815,10.566,.506,.162,GOLD,32)


PARTS = dict(portada=portada)
