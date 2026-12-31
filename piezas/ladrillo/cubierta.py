"""Último piso, escalera y remate contra el cielo."""
from obra import C, H, I, L, P, S, V, W, box, frame, rail, piece, sweep
from frentes import brick, leaves, glass, BLACK, SAND, BR, align


def parapet(p):
    brick(p, 0, -.126, .434, 3, .252, .868)
    box(p, C, 0, -.117, .867, 3, .288, .028, SAND)
    n = 1 if p.sencilla else 44
    for j in range(n):
        x = 3*((j+.5)/n-.5)
        box(p, BR, x, -.111, .957, (3/n-.005 if n>1 else 3), .327, .119,
            (W,'#eed5b8','#ffd9af')[j%3], .004, cabeceo=27)
        if n>1:
            align(p, True)


def terrace(p):
    brick(p, 0, -.191, .407, 3, .382, .814)
    box(p, C, 0, -.19, .846, 3, .45, .064, SAND)
    box(p, 'tierra', 0, -.507, .371, 3, .276, .721)
    for j in range(5):
        leaves(p, -.83+.38*j, -.493, 1.07-.055*j, j+3)
    for i in range(4):
        brick(p, -1.377, -.624-.421*i, .534+.234*i, .246, .421, 1.068+i*.468)
    p.mover(f=-2.095)
    glass(p, 3, 2.287, 3)
    brick(p, 0, -.124, 2.544, 3, .248, .514)
    box(p, C, 0, -.143, 2.9, 3, .453, .2, SAND)
    p.mover()


def chimney(p):
    brick(p, 0, -.316, .946, 1.2, .632, 1.892)
    for z in (1.924, 2.347):
        box(p, C, 0, -.316, z, 1.273, .752, .106, '#b7a596')
    for x in (-.524, 0, .524):
        brick(p, x, -.316, 2.135, .15, .588, .323, '#bca496')
    for x in (-.292,.292):
        p.torno(I, (x,-.316,1.977), [(.161,0),(.151,.072),(.121,.081),(.127,.034)], 24)


def plant(p):
    brick(p, 0, -2, 1.412, 4, 4, 2.824)
    box(p, C, 0, -2, 2.912, 4.153, 4.153, .176, SAND)
    box(p, P, -.896, .043, 1.107, 1.097, .095, 2.214)
    frame(p, I, -.896, .103, 0, 1.186, 2.294, .063, .081)
    box(p, I, -.503, .124, 1.114, .059, .092, .243)
    for j in range(2 if p.sencilla else 7):
        box(p, I, -.896, .124, .263+j*.076, .81, .114, .065, cabeceo=-24)
    for k in range(2):
        x = -.866+k*1.771
        p.torno(L, (x,-2.091,3), [(.611,0),(.752,.104),(.764,1.187),(.701,1.272),
                (.337,1.422),(.319,1.466),(.35,1.492),(.341,1.551)], 30, color='#393e40')
        if not p.sencilla:
            for z in (.301,.753,1.154):
                p.torno(L, (x,-2.091,3+z), [(.753,0),(.78,.016),(.78,.056),(.753,.077)],
                        30, color='#505355')
        p.tubo(I, [(x,-1.39,3.263),(x,-1.094,3.264),(x,-1.021,3.194),(x,-1.021,2.963)], .059, 14)


def sky(p):
    brick(p, 0, -.753, .192, 2.07, 1.505, .384)
    for s in S:
        p.mover(0, -.753, .828, giro=90*s, cabeceo=22)
        p.lamina(V, (0,.553,0), 1.5, 1.092, cabeceo=-90)
        # Plano de la vertiente en y local. La cumbrera une ambos faldones.
        for j in range(-2, 3):
            box(p, I, j*.377, .553, 0, .048, 1.143, .053)
        p.mover()
    for f in (0,-1.505):
        p.placa(H, (0,f,.373), [(-1.063,0),(1.063,0),(0,.469)], .047)
    box(p, I, 0, -.753, .859, .087, 1.611, .113)


def vents(p):
    box(p, C, 0, -.312, .098, 1.624, .624, .196)
    for j, h in enumerate((.827, 1.147, .661)):
        x = .534*(j-1)
        p.torno(H, (x,-.312,.192), [(.212,0),(.212,.068),(.153,.09),(.153,h),
                (.186,h+.013),(.181,h+.045)], 28)
        for s in S:
            box(p, I, x+.138*s, -.312, h+.322, .036,.033,.233)
        p.torno(H, (x,-.312,h+.402), [(.233,0),(.231,.052),(.079,.141)], 28)


def stairs(p):
    for s in S:
        brick(p, s*1.271, -.866, 1.4, .458, 1.732, 2.8)
    box(p, C, 0, -.814, .074, 2.089, 1.636, .148)
    for i in range(8):
        for s in S:
            box(p, C, s*.502, -.369-.173*(i if s<0 else 7-i), .224+.175*i+(1.4 if s>0 else 0),
                1.002, .194, .173, SAND)
    box(p, C, 0, -1.788, 1.465, 2.096, .623, .141)
    for j in range(20):
        z = .2138+j*.1326
        brick(p, 0, -.142, z, 2.1, .184, .068, b=.003)
        if not p.sencilla:
            for i in range(8-j%2):
                brick(p, (i-(7-j%2)/2)*.261, -.095, z+.0663, .127, .249, .062, b=0)
    if p.sencilla:
        for i in range(-3,4):
            brick(p, i*.26, -.116, 1.476, .105, .254, 2.646)


ALTOS = [piece('lad_'+n, fn, piso=True, pared=False) for n, fn in [
    ('remate',parapet), ('escalonado',terrace), ('chimenea',chimney), ('cuarto',plant),
    ('claraboya',sky), ('ductos',vents), ('torre_escalera',stairs)]]
