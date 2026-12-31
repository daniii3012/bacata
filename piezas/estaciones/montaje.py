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
