"""Casas inglesas de Bogotá. blender -b -P piezas/inglesa/inglesa.py"""
from pathlib import Path
import sys
from math import atan2, degrees, hypot, tan, radians, sin, cos, pi
sys.path.insert(0, str(Path(__file__).resolve().parent))
from obra import I, P, L, V, H, C, W, S, M, box, strip, rail, disc, frame, piece, bake, sweep

D, B, T, K, U = 'pintada', 'ladrillo', 'teja', 'canteria', 'panete'
CREAM, RUST, WOOD = '#ffe8bc', '#c89376', '#683822'
RISE = tan(radians(50))


def diamond(p, w, h, pitch=.218):
    p.lamina(V, (0,-.056,h*.5), w, h)
    frame(p, D, 0, -.026, 0, w, h, .056, .118)
    box(p, D, 0, .018, h*.754, w-.083, .06, .043)
    if p.sencilla:
        return
    frame(p, M, 0, -.019, .058, w-.111, h-.114, .017, .063, '#ca9a68', .003)
    # Rectas recortadas al galce de cada hoja.
    for s in S:
        for j in range(-20, 21):
            a = h/2+j*pitch*1.54
            x, y = max(.048-w/2,(.043-a)/1.54), min(w/2-.048,(h-.045-a)/1.54)
            if y-x>.022:
                strip(p, I, x*s, a+1.54*x, y*s, a+1.54*y, -.04+.005*s,
                      .012, .012, '#666464', 0)


def casement(p, w, n):
    for i in range(n):
        p.mover((i-(n-1)/2)*w/n,-.047)
        diamond(p, w/n, 1.5)
    p.mover()
    for s in S:
        for j in range(1 if p.sencilla else 7):
            h = 1.5 if p.sencilla else 1.5/7
            a = .152 if j%2 else .261
            box(p, K, s*(w+a)/2, -.012, (j+.5)*h, a, .186, h-.003, CREAM)
        box(p, K, 0, .002, .75+s*.826, w+.462, .248, .152, CREAM, .014)
    box(p, K, 0, .061, -.046, w+.514, .242, .083, '#ecceab', cabeceo=8)
    for i in range(1,n):
        box(p, K, (i/n-.5)*w, -.017, .75, .113, .166, 1.5, CREAM)


def bay(p):
    path = [(-1.35,0),(-1.061,.523),(-.473,.8),(.473,.8),(1.061,.523),(1.35,0)]
    for (x,f),(u,v) in zip(path, path[1:]):
        w = hypot(u-x,v-f)
        p.mover((x+u)/2,(f+v)/2,.817,giro=degrees(atan2(f-v,u-x)))
        diamond(p, w+.014, 1.682, .242)
        for z, a, b in [(-.446,.744,.146), (-.083,.114,.24), (1.742,.137,.214)]:
            box(p, B if z<-.3 else K, 0, -.041, z, w+.068, b, a, RUST if z<-.3 else CREAM)
        box(p, K, -w/2, -.016, .84, .105, .174, 1.691, CREAM)
        if u>1.34:
            box(p, K, w/2, -.016, .84, .105, .174, 1.691, CREAM)
    p.mover()
    # La falda se recoge al subir, con las cinco limatesas sobre las juntas.
    for (x,f),(u,v) in zip(path,path[1:]):
        a,b,c,d = (x*1.046,f*1.155,2.619),(u*1.046,v*1.155,2.619),(u*.858,v*.54,3.096),(x*.858,f*.54,3.096)
        p.malla(T,[a,b,c,d],[(0,1,2,3)], color='#c88766')
        rail(p,T,a,d,.071,'#e3a482',12)
        rail(p,D,a,b,.089,sides=8)
    rail(p,T,b,c,.071,'#e3a482',12)
    for z, factor, depth in [(3.092,.858,.54),(.007,1,1)]:
        p.malla(D,[(x*factor,f*depth,z) for x,f in path],[tuple(range(6))])


def gable(p):
    z = RISE*2.5
    p.placa(U, (0,-.182,0), [(-2.5,0),(2.5,0),(0,z)], .182)
    box(p,D,0,.055,.105,5,.11,.21)
    for s in S:
        strip(p,D,0,z-.077,s*2.483,-.048,.083,.212,.149)
        strip(p,D,0,z+.041,s*2.602,-.079,.189,.136,.13)
        for x in (.522,1.114,1.741):
            h = (2.49-x)*RISE
            box(p,D,s*x,.059,h*.5,.121,.125,h)
        strip(p,D,s*.573,.24,s*1.475,1.074,.055,.116,.106)
        strip(p,D,s*.48,1.914,s*.015,2.442,.056,.105,.119)
        if not p.sencilla:
            for j in range(12):
                u = .1+j*.208
                disc(p,M,s*u,.243,(2.55-u)*RISE-.061,.041,.036,'#b17e50',16)
                box(p,D,s*u,.127,(2.5-u)*RISE-.222,.102,.103,.14, W, .027, ladeo=s*40)
    box(p,D,0,.055,2.294,.126,.138,1.039)
    for j in S:
        box(p,D,0,.062,1.169+j*.536,1.922,.135,.135)
        p.mover(j*.23,.144,.69)
        diamond(p,.461,.949,.149)
    p.mover()
    box(p,K,0,.158,.631,1.212,.232,.091,CREAM)


PIEZAS = [piece('ing_ventana',lambda p: casement(p,1.2,2),(1.2,1.5)),
          piece('ing_mirador',bay),piece('ing_hastial',gable)]

def eye(p):
    n = 20 if p.sencilla else 56
    pts = [(.403*cos(i*2*pi/n),-.059,.4+.403*sin(i*2*pi/n)) for i in range(n)]
    p.malla(V, pts, [tuple(range(n))])
    me = p.partes[-1][0]
    for i, v in enumerate(me.loops):
        x, y, z = me.vertices[v.vertex_index].co
        me.uv_layers[0].data[i].uv = (.5+x/.81,z/.81)
    profile = [(.393,0),(.517,0),(.517,.174),(.393,.174),(.393,0)]
    p.torno(K,(0,-.117,.4),profile,36 if p.sencilla else n,cabeceo=90,tapas=False,color=CREAM)
    if not p.sencilla:
        p.torno(D,(0,-.069,.4),[(.348,0),(.408,0),(.408,.098),(.348,.098),(.348,0)],
                n,cabeceo=90,tapas=False)
        for j in range(12):
            a = pi*j/6
            rail(p,K,(.409*sin(a),.059,.4+.409*cos(a)),(.508*sin(a),.059,.4+.508*cos(a)),.015,'#b6a282')
    for j in range(2):
        box(p,D,0,-.012,.4,.057,.081,.806,ladeo=90*j)


def door(p):
    def head(x):
        return 2.396-.881*x*x

    n = 10 if p.sencilla else 40
    xs = [1.1*(j/n-.5) for j in range(n+1)]
    p.placa(M,(0,-.182,0),[(-.55,0),(.55,0)]+[(x,head(x)) for x in xs[::-1]],.105,color=WOOD)
    p.placa(B,(0,-.162,0),[(x,head(x)) for x in xs]+[(.55,2.4),(-.55,2.4)],.163,color=RUST,bisel=0)
    for s in S:
        box(p,K,s*.628,-.022,1.073,.156,.231,2.146,CREAM)
        box(p,K,s*.628,.018,.155,.209,.273,.31,'#e6cfab')
    sweep(p,[[(x*k,f,head(x)+h) for k,f,h in [(1,-.093,0),(1,.104,0),(1.036,.126,.05),
          (1.286,.096,.168),(1.286,-.092,.168)]] for x in xs],CREAM,(1,2),K)
    box(p,K,0,.056,2.451,.202,.204,.266,CREAM,.014)
    if not p.sencilla:
        for j in range(9):
            x = (j-4)*.12
            h = head(abs(x)+.059)
            box(p,M,x,-.066,h/2,.119,.035,h,['#985533','#a2613d','#8e5033'][j%3],.005)
        for z in (.343,1.919):
            box(p,I,-.26,-.026,z,.564,.049,.061)
            for j in range(4):
                disc(p,I,-.455+.128*j,0,z,.016,.013,'#695543',12)
    frame(p,I,0,-.022,1.449,.267,.236,.032,.088)
    box(p,L,0,-.046,1.563,.228,.04,.193,'#1a1615')
    for k in (-1,0,1):
        rail(p,I,(k*.056,0,1.469),(k*.056,0,1.657),.015)
    disc(p,I,.371,-.042,1.003,.082,.103,'#a48453',32)
    disc(p,I,0,-.045,1.251,.049,.11,'#ad8454',28)
    n = 12 if p.sencilla else 44
    p.tubo(I,[(.092*cos(i*2*pi/n),.054,1.155+.102*sin(i*2*pi/n)) for i in range(n)],
           .014,8,cerrado=True,color='#b19150')
    box(p,I,0,-.025,.723,.308,.049,.069,'#978762')
    box(p,K,0,.102,.026,1.205,.404,.052,CREAM)


def porch(p):
    for s in S:
        x = .946*s
        box(p,K,x,.996,.334,.263,.267,.668,CREAM)
        box(p,K,x,.996,.668,.319,.322,.094,CREAM)
        box(p,D,x,.996,1.637,.158,.166,1.918)
        box(p,D,x,.55,2.528,.161,1.304,.161)
        strip(p,D,x,1.987,s*.486,2.525,.996,.111,.116)
        strip(p,D,0,3.327,s*1.188,2.364,1.109,.142,.11)
        box(p,T,.607*s,.553,2.921,1.61,1.383,.129,'#ab674d',.017,ladeo=s*39)
        if not p.sencilla:
            for z in (.745,2.383):
                box(p,D,x,.996,z,.194,.197,.077)
            for j in range(6):
                box(p,T,s*(j+.5)*.204,.553,3.388-j*.165,.251,1.407,.042,
                    '#c08d72',ladeo=s*39)
    p.placa(U,(0,.896,2.469),[(-1.011,0),(1.011,0),(0,.837)],.121)
    box(p,D,0,1.069,2.517,2.152,.16,.164)
    box(p,D,0,1.047,2.929,.105,.088,.808)
    rail(p,T,(0,-.116,3.463),(0,1.267,3.463),.139,'#b77b59',18)


def garage(p):
    for s in S:
        x = s*.65
        box(p,M,x,-.158,.793,1.299,.169,1.583,WOOD)
        p.mover(x,-.124,1.556)
        diamond(p,1.281,.73)
        p.mover()
        frame(p,D,x,-.037,0,1.293,2.3,.116,.097)
        for z in (.218,1.494):
            box(p,M,x,-.019,z,1.122,.092,.148,'#874325')
        strip(p,M,x-s*.518,.269,x+s*.518,1.473,-.028,.107,.074,'#a25933')
        for j in range(1 if p.sencilla else 7):
            box(p,M,x+.151*(j-3),-.056,.855,.146,.041,1.206,'#a06441')
        for j in (-1,0,1):
            box(p,D,x+j*.281,.012,1.9,.043,.077,.631)
        rail(p,I,(s*.081,.078,.838),(s*.081,.078,1.107),.043,'#776242',12)
        for z in (.867,1.078):
            disc(p,I,s*.081,.008,z,.042,.071,'#8e7546',14)
    box(p,K,0,.044,2.392,2.995,.215,.184,CREAM)


def timber(p, cross):
    box(p,U,0,-.052,1.55,1.5,.106,3.1)
    for s in S:
        box(p,D,s*.69,.051,1.55,.12,.122,3.1)
        box(p,D,0,.052,1.55+s*1.47,1.287,.137,.16)
        for j in range(2):
            z = .154+1.396*j
            strip(p,D,.611*s,z,(-.611 if cross else 0)*s,z+1.388,.056+.006*s,.117,.112)
            if not p.sencilla:
                disc(p,M,.54*s,.116,z+.094,.028,.016,WOOD)
    box(p,D,0,.072,1.55,1.283,.137,.136)
    if not cross:
        box(p,D,0,.058,1.55,.113,.126,2.796)


PIEZAS += [piece('ing_ventana_triple',lambda p: casement(p,2.4,3),(2.4,1.5)),
           piece('ing_ventana_redonda',eye,(.8,.8)), piece('ing_puerta',door,(1.1,2.4)),
           piece('ing_porche',porch), piece('ing_garaje',garage,(2.6,2.3)),
           piece('ing_entramado',lambda p: timber(p,False)),piece('ing_entramado_aspa',lambda p: timber(p,True))]


if __name__ == '__main__':
    bake('inglesa', PIEZAS, lambda n: (7500,400 if n.startswith('ing_ventana') else 1500),
         columns=4, pitch=(5.75,4.2))
