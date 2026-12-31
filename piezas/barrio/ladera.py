"""Cierres y subida de la ladera. La escalera crece hacia el fondo."""
from math import cos, pi, sin
from obra import C, I, P, M, H, L, S, box, piece, rail, disc, sweep

RUST = '#bf7650'


def boards(p):
    for h in (.263, 1.192, 2.086):
        box(p, M, 0, -.078, h, 1.5, .066, .109, '#957351')
    colors = ['#c99276', '#ece0b5', '#95ada8', '#b68d69']
    for i in range(10):
        x = (i-4.5)*.15
        h = 2.4-.059*(i%4)/3
        f = .012*sin(5*i)
        box(p, M, x, f-.021, h/2, .149, .067, h, colors[i%4], .006)
        if not p.sencilla:
            for z in (.263, 2.083):
                disc(p, I, x-.032, f+.011, z, .009, .005, RUST, 7)
    box(p, M, -.215, .056, .829, .962, .053, .181, '#a48a75', .007, ladeo=-8)


def zinc(p):
    n = 16 if p.sencilla else 48
    for i in range(2):
        x = -.75+i*.724
        v = []
        for z in (0, .33, 1.48, 2.4):
            for k in range(n+1):
                y = .021*(-1)**k+.047*i
                if not p.sencilla and z == .33:
                    y -= .047*max(0, 1-abs(k-18)/4)
                v.append((x+.776*k/n, y, z))
        p.malla(H, v, [(k, k+1, k+n+2, k+n+1) for k in range(3*(n+1)) if k%(n+1)!=n],
                color=('#bf9277', '#b1c0bc')[i], suave=33)
        for k in (2, 8, 14):
            if not p.sencilla:
                x1 = x+k*.048
                disc(p, I, x1, .047*i+.017, 2.158, .018, .012, RUST, 10)
                p.placa(L, (x1, .047*i+.022, 2.156), [(-.008, 0), (.001, -.09-.006*k), (.008, 0)],
                        .003, color='#854129', bisel=0)
    for h in (.233, 2.154):
        box(p, M, 0, -.067, h, 1.5, .095, .119)


def tires(p):
    box(p, 'tierra', 0, -.518, .471, 3, .41, .942, '#a98b79', .012)
    for j in range(2):
        for i in range(6):
            x, z = (i-2.5)*.5, .235+j*.476
            # La cara de la llanta queda abierta. En el fondo se ve la tierra.
            profile = [(.124, 0), (.232, 0), (.247, .103), (.237, .169), (.143, .184), (.124, .147)]
            if p.sencilla:
                profile = [(.118, 0), (.244, 0), (.244, .152), (.15, .179)]
            f = -.288-.039*j
            p.torno(L, (x, f, z), profile, 16 if not p.sencilla else 12, cabeceo=90,
                    color='#363437' if (i+j)%3 else '#484040', suave=49, tapas=False)
            if (i+j)%3 == 1:
                p.mata((x, f+.134, z), (.086, .075, .073), 14, .191,
                       ['#42653e', '#79903c', '#a5ad52'], semilla=10*i+j)
    if not p.sencilla:
        for i in range(4):
            p.mata((-.92+i*.556, -.469, .955), (.115, .07, .069), 14, .187,
                   ['#58783d', '#427232', '#9ca452'], '#ed9c36', 2, semilla=i)


def stairs(p):
    contour = [(-1.5, -.122), (0, -.122)]
    for i in range(5):
        z, f = .17*(i+1), -.3*i
        contour += [(f, z-.016), (f-.018, z), (f-.30, z)]
    sweep(p, [[(s*.75, f, z) for f, z in contour] for s in S], '#d8cdb7', (2, 5, 8, 11, 14), C)


def handrail(p):
    for f in (-.15, -1.05):
        h = .17*(.5-f/.3)
        rail(p, P, (0, f, h-.019), (0, f, h+.891), .06, sides=12)
        p.torno(I, (0, f, h), [(.068, 0), (.068, .018), (.04, .036)], 12, color=RUST)
    for h in (.533, .975):
        rail(p, P, (0, 0, h), (0, -1.5, h+.85), .064 if h>.9 else .042, sides=14)


LOMA = [piece('bar_'+name, fn, pared=False, piso=True) for name, fn in [
    ('muro_tabla', boards), ('muro_zinc', zinc), ('llantas', tires), ('peldanos', stairs), ('pasamanos', handrail)]]
