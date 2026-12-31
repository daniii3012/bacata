"""Palacio de Justicia. Galería a la plaza y cubierta de junta alzada."""
from sitio import *

NAME, PREFIX, PITCH = 'justicia','jus_', (138,32)
STONE, BEIGE, SEAM = '#f6e5bd','#dbc8a5','#527465'


def pier(p):
    # Fuste de sección ochavada, con tendeles finos en las juntas del aplacado.
    for h,z,w,d in [(1.136,0,2.974,3.47),(.213,1.127,2.764,3.16),(.627,18.55,3.17,3.437)]:
        wall(p,w,h,d,BEIGE,z=z,f=d*.5,b=.035)
    n = 1 if p.sencilla else 13
    for j in range(n):
        box(p,K,0,0,1.311+17.286*(j+.5)/n,2.467,2.898,17.286/n,STONE,.041)
    for s in S:
        box(p,K,s*.982,1.463,9.89,.156,.139,17.128,BEIGE,.023)
        if not p.sencilla:
            for j in range(3):
                wall(p,.749,.376,.162,GRAY,K,s*.447,.142+j*.186,1.789)


def glass(p,x,z,w,h,f=0):
    p.lamina(V,(x,f+.08,z+h/2),w,h)
    frame(p,I,x,f+.169,z,w,h,.114,.181,'#403b38')
    for k in (-1,0,1):
        box(p,I,x+k*w*.25,f+.214,z+h/2,.128,.143,h,'#463d39')
    if not p.sencilla:
        wall(p,w,.132,.18,SOOT,I,x,z+h*.713,f+.283)


def lobby(p):
    wall(p,8.6,19.2,2,BEIGE)
    courses(p,8.6,19.2,0,BEIGE)
    for j in range(4):
        glass(p,0,1.314+j*4.61,7.839,3.192)
        wall(p,8.6,.971,1.134,STONE,z=.302+4.61*j,f=.674)
    wall(p,8.6,1.2,10.613,BEIGE,z=-1.2,f=8.616)
    wall(p,8.6,.169,9.414,STONE,z=18.99,f=8.622)
    for s in S:
        box(p,'luz',s*1.443,4.962,18.963,.514,.512,.061,'#ffe8bb')


def entry(p):
    wall(p,8.6,6.829,1.226,STONE)
    courses(p,8.6,6.829,0,STONE)
    glass(p,0,.087,7.436,5.741)
    for s in S:
        x = s*1.873
        for k in S:
            rail(p,I,(x+.171*k,.498,.946),(x+.171*k,.498,2.092),.079,'#c3a169',16)
            for z in (1.033,2.018):
                rail(p,I,(x+.171*k,.272,z),(x+.171*k,.523,z),.073,'#ae9264',10)
        wall(p,.62,6.31,.916,BEIGE,x=3.971*s,f=.621)
        box(p,L,2.276*s,1.008,5.944,.438,1.773,.207,SEAM)
        box(p,'luz',2.276*s,1.162,5.847,.341,1.051,.062,'#ffe9cd')
    wall(p,8.6,.41,2.122,BEIGE,z=6.033,f=1.992)
    band(p,8.6,6.37,.438,SEAM,L,f=2.097)


def bay(p,w,small=False):
    # Los extremos de las alas tienen 1,142 m de machón hasta el primer vano.
    side = w==7.75
    width = w-.078 if side else w
    wall(p,width,20.4,.937 if side else 1.136,STONE,b=0)
    courses(p,width,20.4,0,STONE)
    for z in (0,1.861,18.927):
        band(p,width,z,.846,BEIGE,f=.468)
    for i in range(4):
        z = 3.067+i*4.103
        if small:
            glass(p,0,z,w*.686,2.261)
        else:
            for s in S:
                glass(p,w*.186*s,z,w*.266,2.671)
        wall(p,w*.787,.29,1.041,BEIGE,z=z-.288,f=.618)
    for s in S:
        x = (w/2-.587)*s
        wall(p,1.142,19.113,1.46,STONE,x=x,f=.998)
        if not p.sencilla:
            for j in range(9):
                wall(p,1.131,.065,.34,BEIGE,x=x,z=1.937*(j+1),f=1.022)


def cornice(p):
    wall(p,8.6,3.6,11.84,STONE,f=.997)
    for z,h,c in [(0,.472,BEIGE),(2.552,.17,BEIGE),(2.836,.764,STONE)]:
        band(p,8.6,z,h,c,f=1.423)
    for j in range(4):
        wall(p,2.12,1.933,.213,STONE,x=(j-1.5)*2.15,z=.534,f=1.072)


def corner(p):
    """El eje es el vértice de la planta. Dos alas de 90 cm a inglete."""
    def turn(profile,tint):
        rows = [[(-.9,d,z) for d,z in profile],
                [(d,d,z) for d,z in profile],[(d,-.9,z) for d,z in profile]]
        sweep(p,rows,tint,(1,),K)
    turn([(-.06,.004),(1.09,.004),(1.09,3.592),(-.06,3.592)],STONE)
    for z,h,tint in [(0,.472,BEIGE),(2.552,.17,BEIGE),(2.836,.764,STONE)]:
        profile=[(.541,z),(1.458,z),(1.458,z+h),(.541,z+h)]
        if not p.sencilla:
            profile=[(.541,z),(1.16,z),(1.16,z+.22*h),(1.099,z+.22*h),
                     (1.099,z+.67*h),(1.187,z+.67*h),(1.187,z+.8*h),
                     (1.458,z+.8*h),(1.458,z+h),(.541,z+h)]
        turn(profile,tint)


def roof(p):
    wall(p,129,.567,62,BEIGE)
    sweep(p,[[(-w/2,-31+d/2,z),(w/2,-31+d/2,z),(w/2,-31-d/2,z),(-w/2,-31-d/2,z)]
          for w,d,z in [(129.661,62.667,.498),(109.119,42.133,4.835)]],COPPER,(0,1),L)
    if not p.sencilla:
        for s in S:
            for j in range(-33,34):
                rail(p,L,(1.936*j,-31+31.337*s,.498),(1.639*j,-31+21.066*s,4.841),.118,SEAM,4)
            for j in range(-15,16):
                rail(p,L,(64.807*s,-31+j*2.02,.488),(54.553*s,-31+1.356*j,4.85),.13,SEAM,4)
    for s in S:
        for k in S:
            rail(p,L,(s*64.82,-31+31.33*k,.481),(s*54.562,-31+21.055*k,4.845),.298,SEAM,8)


def sky(p):
    wall(p,72,1.842,16,SEAM,L)
    for s in S:
        for i in range(17):
            box(p,L,(i-8)*4.166,-8+s*8,1.013,3.679,.227,1.306,'#303c40')
    box(p,L,0,-8,2.073,74,17,.583,COPPER)
    box(p,L,0,-8,2.753,67,13,.894,SEAM)


def steps(p):
    for i in range(8):
        wall(p,8.6,(8-i)*.15,.417,'#d3c4ac','laja',f=.413+i*.416)
        if not p.sencilla:
            wall(p,8.599,.042,.091,BEIGE,z=(8-i)*.15-.061,f=.434+i*.416)


PARTS = dict(pilar=pier,galeria=lobby,puerta=entry,ala=lambda p:bay(p,8.6),
             costado=lambda p:bay(p,7.75,True),fondo=lambda p:bay(p,8.6,True),
             cornisa=cornice,cobre=roof,lucerna=sky,gradas=steps,esquina=corner)
