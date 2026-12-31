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

if __name__ == '__main__':
    bake('inglesa', PIEZAS, lambda n: (7500,400 if n.startswith('ing_ventana') else 1500),
         columns=4, pitch=(5.75,4.2))
