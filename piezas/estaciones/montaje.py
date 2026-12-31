"""El punto cero está en la calle o sobre la losa. X, salida, altura, giro."""
def bus(sample=False):
    for s in (-1,1):
        for i in range(8):
            x=s*(4.75+3.5*i)
            yield 'est_vagon',x,0,0,0
            if i in (1,3,5,6):
                yield 'est_vagon_puerta',x,0,0,0
        yield 'est_torniquetes',s*28.62,0,.95,s*90
        if not sample:
            for i in (0,2,4,7):
                yield 'est_vagon_vidrio',s*(4.75+3.5*i),0,0,0
            for x,a in [(3,-90),(31,90)]:
                yield 'est_vagon_cabo',s*x,0,0,s*a
            yield 'est_taquilla',s*26.047,-1.012,.95,0
            yield 'est_totem',s*33.16,2.011,0,0
            for i in range(4):
                yield 'est_rampa',s*(43-3*i),0,i*.2375,90+s*90
    if not sample:
        yield 'est_puente_vagon',0,0,.95,0


def portal():
    for j in range(4):
        x=-18+j*12
        yield 'est_nave',x,0,0,0
        for s in (-1,1):
            for k in (-3,3):
                yield 'est_anden_portal',x+k,7.28*s,0,0
    for j in range(5):
        for s in (-1,1):
            yield 'est_columna',-23.851+12*j if j<4 else 24,7.28*s,.95,0 if s>0 else 180
    yield 'est_nave_cabo',24,0,0,90
    for s in (-1,1):
        yield 'est_reloj',3,7.28*s,5.718,-90


def metro():
    for j in range(8):
        x=(j-3.5)*12
        yield 'est_metro_cubierta',x,0,0,0
        for s in (-1,1):
            for key in ('anden','puertas','fachada'):
                yield 'est_metro_'+key,x,s*6.6,0,0 if s>0 else 180
    for s in (-1,1):
        yield 'est_metro_cabo',48*s,0,0,90*s
        for k in (-1,1):
            yield 'est_metro_escalera',56.4*s,6.6*k,-3.08,0 if s<0 else 180


def cable():
    yield 'est_cable_techo',0,0,0,0
    yield 'est_cable_rueda',0,-1,5.968,0
    yield 'est_cable_pilona',0,54,0,0
