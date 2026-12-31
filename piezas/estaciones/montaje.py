"""El punto cero está en la calle o sobre la losa. X, salida, altura, giro."""
def bus(sample=False):
    for s in (-1,1):
        for i in range(8):
            x=s*(4.75+3.5*i)
            yield 'est_vagon',x,0,0,0
            if i in (1,3,5,6):
                yield 'est_vagon_puerta',x,0,0,0
        yield 'est_torniquetes',s*28.62,0,.95,s*90
