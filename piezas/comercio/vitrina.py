"""Mercancía y soportes comunes a los locales y el andén."""
from math import sin,cos,pi
from obra import I,L,C,H,P,V,M,S,W,box,strip,frame,disc,rail,sweep

GLOW,DRESS,FAB='luz','pintada','tela'
MILK, DARK, STEEL = '#efe7d7','#322f35','#a3b5b9'
OCHRE, ROSE, SEA, GOLD = '#c36f34','#e84758','#218a8d','#ffbe34'
PALETTE = [MILK,ROSE,GOLD,'#673449','#214161','#954822',SEA,'#a9b876']


def turn(p,x,f,z,pts,c,n=16,m=L,**kw):
    p.torno(m,(x,f,z),pts,n,color=c,**kw)


def shell(p,c='#dcb78b',h=3,depth=1.2,lights=True):
    box(p,'panete',0,-depth+.024,h/2,2.899,.048,h-.098,c)
    box(p,'enchape',0,-depth/2,.038,3,depth,.076,'#c9bfb1')
    box(p,L,0,-depth/2,h-.053,3,depth,.106,MILK)
    for s in S:
        box(p,'panete',s*1.471,-depth/2,h/2,.058,depth,h-.104,c)
        box(p,I,s*1.438,-.03,h/2,.124,.149,h,STEEL)
        if lights:
            box(p,GLOW,s*.671,-.417,h-.144,1.049,.132,.061,'#d6f5ff')
    box(p,I,0,-.068,h-.085,2.866,.197,.17,STEEL)


def hanger(p,x,f,z,w,c=W,accent=False):
    # Prenda colgada del cuello. La línea del hombro continúa en la manga.
    silhouette=[(-.347,0),(.347,0),(.331,.832),(.551,.679),(.716,1.013),(.342,1.204),
                (.151,1.243),(0,1.154),(-.151,1.243),(-.342,1.204),(-.716,1.013),
                (-.551,.679),(-.331,.832)]
    m = FAB if accent else DRESS
    if p.sencilla:
        box(p,m,x,f,z+.57*w,.9*w,.081,w*1.141,c)
        return
    p.placa(m,(x,f-.041,z),[(x*w,z*w) for x,z in silhouette],.085,color=c,bisel=.004)
    p.tubo(I,[(x-w*.36,f,z+1.194*w),(x,f,z+w*1.344),(x+w*.36,f,z+1.194*w)],
           .007,5,color=STEEL)
    rail(p,I,(x,f,z+w*1.332),(x,f,z+w*1.464),.014,STEEL,6)
    box(p,FAB,x,f+.046,z+.231*w,.696*w,.012,.068*w,MILK,0)


def dummy(p,short=False):
    turn(p,0,0,0,[(.211,0),(.213,.026)],STEEL,18 if not p.sencilla else 10,I)
    if short:
        rail(p,I,(0,0,.018),(0,0,.865),.037,STEEL)
    for s in S:
        if not short:
            p.tubo(L,[(s*.115,.006,.082),(s*.114,-.012,.268),(s*.104,.021,.49),
                     (s*.079,0,.829)], [.039,.061,.052,.09],10,color=MILK)
            box(p,L,s*.114,.054,.063,.099,.214,.072,MILK,.032)
        if not p.sencilla:
            p.tubo(L,[(s*.174,.004,1.329),(s*.222,0,1.149),(s*.239,.043,.972),
                     (s*.201,.077,.841)],[.062,.049,.035,.024],12,color=MILK)
            turn(p,s*.207,.077,.752,[(.019,0),(.039,.058),(.021,.125)],MILK,12)
        else:
            rail(p,L,(s*.182,0,1.322),(s*.224,.051,.78),.081,MILK)
    turn(p,0,0,.807,[(.147,0),(.16,.073),(.119,.244),(.172,.454),(.18,.522),
         (.093,.579),(.059,.611)],W,20 if not p.sencilla else 10,DRESS)
    turn(p,0,0,1.397,[(.057,0),(.049,.091),(.083,.112),(.107,.196),(.093,.271),
         (.049,.303)],MILK,20 if not p.sencilla else 10)
    if not short:
        turn(p,0,0,.563,[(.225,0),(.173,.186),(.147,.371)],'#273b58',14 if not p.sencilla else 10,FAB)
    if not p.sencilla:
        turn(p,0,0,.919,[(.154,0),(.152,.041)],'#603824',18)
        box(p,I,0,.152,.938,.069,.019,.043,'#b38753')


def lightbox(p):
    box(p,I,0,.132,.4,3,.244,.8,DARK,.022)
    box(p,GLOW,0,.257,.4,2.901,.018,.7,'#ac9b83',.006)
    frame(p,P,0,.232,0,3,.8,.053,.095)
    if not p.sencilla:
        for s in S:
            for j in (1.077,1.366):
                box(p,I,s*j,-.011,.41,.078,.106,.614,STEEL)
            for k in range(4):
                disc(p,I,s*1.472,.282,.108+.191*k,.012,.008,STEEL,12)
