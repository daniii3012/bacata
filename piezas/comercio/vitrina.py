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


def dummy(p,short=False,pose=False):
    """Secciones ovaladas independientes para el molde, la tela y los cortes."""
    def form(sections,material=L,c=MILK,n=12,pleat=0):
        if p.sencilla:
            n=5
        rings=[]
        for x,f,z,rx,ry in sections:
            rings.append([(x+rx*cos(a)*(1+pleat*cos(7*a)),f+ry*sin(a)*(1+pleat*cos(7*a)),z)
                          for a in [i*2*pi/n for i in range(n)]])
        sweep(p,rings,c,(),material,56)
    turn(p,0,0,0,[(.209,0),(.209,.023)],STEEL,24 if not p.sencilla else 10,I)
    if short:
        rail(p,I,(0,0,.017),(0,0,.935),.031,STEEL,10)
    neck=[(0,0,1.375,.059,.056),(0,0,1.448,.054,.052),(.002,.063,1.474,.035,.051),
          (0,.021,1.512,.073,.092),(0,.007,1.594,.091,.107),(0,-.009,1.659,.082,.088),
          (0,-.01,1.692,.053,.061),(0,-.01,1.7,.022,.024)]
    form([neck[i] for i in (0,1,3,4,5,7)] if p.sencilla else neck,n=16)
    if not p.sencilla:
        form([(0,0,.807,.152,.094),(0,0,.874,.163,.108),(0,0,.999,.104,.079),
              (0,0,1.189,.122,.085),(0,0,1.332,.173,.076),(0,0,1.372,.088,.06)])
    # Tirantes anchos y borde inferior vuelto con aire por debajo.
    blouse=[(0,0,.869,.172,.117),(0,0,.857,.187,.13),(0,0,.875,.188,.131),
            (0,0,1.022,.132,.099),(0,.002,1.118,.137,.102),(0,.021,1.224,.161,.131),
            (0,.011,1.274,.161,.118),(0,0,1.334,.168,.091),(0,0,1.363,.147,.077),
            (0,0,1.394,.083,.069),(0,0,1.386,.059,.055)]
    form(([blouse[i] for i in (1,3,5,7,10)]
         if p.sencilla else blouse),FAB,GOLD if short else SEA if pose else ROSE,20)
    if not p.sencilla:
        form([(0,0,.998,.142,.108),(0,0,1.037,.139,.107)],FAB,'#6c3931',14)
        box(p,I,0,.11,1.016,.051,.012,.029,'#af8953',.003)
    if not short:
        skirt=[(0,0,.551,.213,.149),(0,0,.542,.23,.163),(0,0,.561,.23,.163),
               (0,0,.724,.187,.13),(0,0,.844,.173,.115),(0,0,.931,.151,.102)]
        form(skirt[1::2] if p.sencilla else skirt,FAB,'#254655' if pose else '#28364c',24,.045)
    for s in S:
        reach=pose and s>0
        if not short:
            x = s*(.163 if reach else .092)
            f = .081 if reach else -.018
            leg=[(x,.069+f,.023,.045,.098),(x,.063+f,.052,.046,.107),
                 (x,f,.102,.034,.045),(x*.97,f,.179,.036,.037),
                 (x*.93,f-.027,.309,.057,.068),(.091*s,f+.006,.467,.051,.051),
                 (.086*s,f,.523,.06,.056),(.078*s,.007,.68,.073,.078),
                 (.073*s,0,.846,.083,.09)]
            form([leg[i] for i in (0,2,5,8)] if p.sencilla else leg,n=12)
        wrist=.175 if reach else .241
        elbow=.33 if reach else .242
        wz=.962 if reach else .887
        ef=.029 if reach else -.012
        arm=[(s*wrist,.089,wz,.024,.026),(s*(wrist*.66+elbow*.34),.087,wz+.041,.031,.031),
             (s*elbow,ef,1.103 if reach else 1.069,.041,.041),(s*(elbow*.83+.034),ef,1.149 if reach else 1.102,.043,.046),
             (s*(elbow*.42+.119),.006,1.212,.046,.052),(s*.19,0,1.286,.047,.054),
             (s*.176,0,1.326,.037,.045),(s*.158,0,1.349,.018,.029)]
        if reach:
            # Cortes oblicuos para mantener el grueso perpendicular al antebrazo.
            arm[:3]=[(.164,.103,wz,.034,.024),(.194,.084,wz+.041,.046,.031),
                     (.264,.044,1.047,.058,.038),(.306,.031,1.086,.052,.039),
                     (.326,ef,1.113,.036,.041)]
            if p.sencilla:
                arm=arm[:1]+arm[3:]
        form([arm[i] for i in (0,2,-1)] if p.sencilla else arm,n=11)
        if not p.sencilla:
            form([(s*wrist,.089,wz-.007,.023,.025),(s*wrist,.089,wz+.001,.023,.025)],I,STEEL,9)
            form([(s*(wrist-.021),.116,wz-.142,.014,.021),(s*wrist,.106,wz-.071,.025,.044),
                  (s*wrist,.091,wz-.006,.022,.026)],n=10)
            form([(s*.152,0,1.28,.019,.051),(s*.149,0,1.337,.013,.039)],I,STEEL,9)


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
