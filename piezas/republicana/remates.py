"""Orden de pilastras, antepechos de azotea y cubiertas de lámina engargolada."""
from math import cos, pi, sin

from oficio import (BLACK, HONEY, IRON, LIGHT, PAINT, SIDES, STONE,
                    course, leaf, panel, refine, sweep)

ZINC, RIB = '#829daa', '#bad0d5'


def base(p):
    p.caja(STONE, (0, .13, .103), (.60, .291, .206), bisel=.018, color=HONEY)
    course(p, .191, .6, [(-.015, 0), (.26, 0), (.283, .027), (.283, .053), (.259, .076),
           (.214, .094), (.208, .117), (.222, .136), (.257, .157), (.265, .19),
           (.247, .216), (.208, .227), (.204, .269), (-.015, .269)], LIGHT, (1, 3, 7, 9), .315)


def shaft(p):
    # Los 60 cm son el ancho del orden. Las estrías continúan a plomo hasta la junta.
    profile = [(-.3, -.017), (-.3, .069), (-.287, .084), (-.26, .084),
               (-.25, .17), (-.237, .182), (-.21, .182)]
    for i in range(6):
        x = (i-2.5)*.07
        if not p.sencilla:
            profile.extend([(x-.029, .182), (x-.021, .163), (x, .155), (x+.021, .163),
                            (x+.029, .182)])
    profile.extend([(-x, f) for x, f in profile[:7][::-1]])
    n = len(profile)
    sweep(p, [[(x, f, z) for x, f in profile] for z in (0, 1)], HONEY, (1, 4, n-6, n-3), smooth=49)


def acanthus(p, x, z, root, reach, height, drift, width, color):
    """Dos lóbulos y una punta que cuelga. El relieve sigue la vuelta de la hoja."""
    # Altura, vuelo y semiancho a lo largo del nervio.
    curve = [(0, 0, .26), (.22, .075, .55), (.41, .136, .86), (.47, .16, .88),
             (.505, .175, .56), (.65, .245, .99), (.715, .303, 1), (.75, .343, .59),
             (.877, .481, .83), (.963, .591, .864), (1, .709, .731), (.996, .82, .64),
             (.951, .925, .59), (.879, .982, .47), (.82, 1, .26), (.794, .985, .109)]
    # Corte transversal con un nervio grueso, dos acanaladuras y el dorso.
    rib = [(-1, 0), (-.72, .37), (-.44, .12), (-.24, .24), (-.085, .79),
           (.085, .79), (.24, .24), (.44, .12), (.72, .37), (1, 0), (.6, -.46),
           (0, -.65), (-.6, -.46)]
    if p.sencilla:
        curve = [curve[i] for i in (0, 3, 6, 9, 11, 13, 15)]
        rib = [(-1, 0), (0, .68), (1, 0), (0, -.61)]
    rings = []
    for i, (h, f, w) in enumerate(curve):
        a, b = curve[max(0, i-1)], curve[min(len(curve)-1, i+1)]
        df, dh = (b[1]-a[1])*reach, (b[0]-a[0])*height
        depth = (.006+.014*w)/(df*df+dh*dh)**.5
        rings.append([(x+drift*(h*.65+f*.35)+u*w*width,
                       root+reach*f+t*depth*dh, z+h*height-t*depth*df) for u, t in rib])
    sweep(p, rings, color, () if p.sencilla else (4,), smooth=51)


def capital(p):
    course(p, 0, .574, [(-.012, 0), (.201, 0), (.224, .016), (.224, .039), (.202, .055),
           (.172, .082), (.158, .169), (.172, .237), (.224, .341), (.242, .398),
           (.242, .421), (-.012, .421)], HONEY, (1, 3, 8), .53)
    for s in SIDES:
        # Volutas vueltas hacia dentro.
        center = s*.19
        p.torno(STONE, (center, .195, .365), [(.094, 0), (.094, .055), (.078, .079),
                (.046, .063), (.031, .085)], 14, cabeceo=90, color=LIGHT)
        if not p.sencilla:
            curl = []
            for i in range(23):
                a = i*pi/14
                r = .086-.0031*i
                curl.append((center+s*r*cos(a), .269, .365+r*sin(a)))
            p.tubo(STONE, curl, .012, 5, color=HONEY)
    # Corona alta detrás de la baja. Cada hoja asoma por el hueco entre dos de delante.
    for i in (-2, -1, 0, 1, 2):
        acanthus(p, i*.086, .084, .157, .153, .309-.057*abs(i), .02*i, .06, HONEY)
    for i in (-1.5, -.5, .5, 1.5):
        acanthus(p, i*.112, .038, .201, .136, .18-.014*abs(i), .009*i, .064, LIGHT)
    course(p, .413, .60, [(-.017, 0), (.216, 0), (.252, .022), (.261, .054), (.296, .067),
           (.296, .112), (.281, .127), (-.017, .127)], LIGHT, (1, 3, 5), .21)


def balustrade(p):
    course(p, 0, 1.5, [(-.28, 0), (0, 0), (.012, .02), (.012, .079), (-.021, .11),
           (-.021, .141), (-.26, .141), (-.26, .107), (-.29, .076)], HONEY, (1, 3))
    course(p, .768, 1.5, [(-.268, 0), (-.015, 0), (.005, .023), (.005, .051), (.024, .064),
           (.024, .101), (.008, .118), (-.139, .132), (-.29, .118), (-.306, .103),
           (-.306, .046), (-.268, .023)], LIGHT, (1, 3, 5, 8))
    profile = [(.096, 0), (.096, .031), (.076, .057), (.062, .085), (.065, .133),
               (.096, .193), (.105, .242), (.102, .284), (.089, .328), (.058, .384),
               (.042, .443), (.042, .491), (.057, .517), (.078, .531), (.078, .553),
               (.061, .568), (.086, .602), (.086, .631)]
    for i in range(-2, 3):
        p.torno(STONE, (i*.3, -.14, .139), profile, 10, color=LIGHT if i%2 else HONEY)


def attic(p):
    p.caja('panete', (0, -.117, .5545), (3, .273, .827), bisel=0)
    course(p, 0, 3, [(-.288, 0), (.088, 0), (.088, .097), (.074, .116),
           (.036, .141), (-.281, .141)], HONEY, (2, 3))
    for s in SIDES:
        p.caja(STONE, (s*1.263, -.062, .57), (.302, .358, .911), color=HONEY, bisel=.019)
        panel(p, STONE, s*1.263, .109, .546, .207, .628, .029, LIGHT)
        p.caja(STONE, (s*1.263, -.049, .958), (.388, .39, .111), bisel=.016, color=LIGHT)
    panel(p, STONE, 0, .013, .555, 2.028, .599, .102, HONEY)
    panel(p, STONE, 0, .108, .555, 1.761, .37, .027, LIGHT)
    for s in SIDES:
        for i in range(4):
            leaf(p, s*(.715-.131*i), .132, .554, -s*.172, .114 if i%2 else -.114, .039, .036)
    for i in range(8):
        a = pi/4*i
        leaf(p, 0, .134, .554, .147*cos(a), .147*sin(a), .039, .043, HONEY)
    p.torno(STONE, (0, .147, .554), [(.055, 0), (.055, .026), (.038, .038)], 10, cabeceo=90, color=LIGHT)
    course(p, .968, 3, [(-.296, 0), (.101, 0), (.151, .034), (.161, .087), (.201, .103),
           (.201, .18), (.178, .202), (-.316, .212), (-.318, .071)], LIGHT, (1, 3, 5))
    p.caja(STONE, (0, -.078, 1.24), (1.62, .393, .146), bisel=.018, color=HONEY)


def gable(p):
    course(p, 0, 3, [(-.306, 0), (.112, 0), (.155, .031), (.164, .07), (.225, .085),
           (.225, .164), (.208, .18), (-.311, .18)], LIGHT, (1, 3, 5))
    p.placa('panete', (0, -.243, .171), [(-1.36, 0), (0, .789), (1.36, 0)], .305, bisel=.014)
    profile = [(-.281, 0), (.142, 0), (.163, .029), (.165, .063), (.219, .088),
               (.245, .119), (.245, .163), (.222, .18), (-.281, .18)]
    sweep(p, [[(s*(1.357+h*.79444), f, .17+h+.77*(1-abs(s))) for f, h in profile]
              for s in (-1, 0, 1)], LIGHT, (1, 4, 6))
    for s in SIDES:
        for i in range(6):
            x = (i+.68)*.178
            p.caja(STONE, (s*x, .097, .907-x*.567), (.088, .108, .09),
                   ladeo=s*29.5, bisel=.009, color=HONEY, fino=True)
        leaf(p, s*.056, .063, .247, s*.631, .078, .059, .059)
        for i in range(3):
            leaf(p, s*(.104+i*.115), .093, .218, s*.196, .208-.052*i, .031, .058, HONEY)
    for j in range(-4, 5):
        a = j*.309
        leaf(p, .021*j, .094, .262, .368*sin(a), .465*cos(a), .058, .093)
    p.torno(STONE, (0, .1, .281), [(.108, 0), (.108, .064), (.078, .095), (.038, .101)],
            14, cabeceo=90, color=HONEY)


def urn(p):
    p.caja(STONE, (0, 0, .071), (.456, .456, .142), bisel=.019, color=HONEY)
    p.caja(STONE, (0, 0, .157), (.405, .405, .068), bisel=.012, color=LIGHT)
    profile = [(.142, .186), (.157, .203), (.157, .238), (.117, .259), (.078, .297),
               (.079, .347), (.101, .366), (.158, .384), (.224, .436), (.255, .49),
               (.276, .565), (.267, .609), (.252, .639), (.228, .66), (.246, .683),
               (.277, .701), (.277, .737), (.254, .753), (.174, .764), (.071, .828),
               (.045, .838), (.057, .866), (.032, .899), (.009, .9)]
    p.torno(STONE, (0, 0, 0), profile, 22, color=LIGHT)
    if not p.sencilla:
        for i in range(14):
            p.mover(giro=i*360/14)
            p.tubo(STONE, [(0, f, z) for f, z in ((.13, .381), (.216, .437), (.255, .488),
                   (.275, .553), (.267, .595))], [.012, .019, .022, .017, .006], 5, color=HONEY)
        p.mover()


def roof(p, dormer=False):
    """El paño con buhardilla sustituye un tramo entero. No hay lámina tras el vidrio."""
    def field(a, b, z0, z1):
        def line(z):
            return -.345*z
        profile = [(line(z0), z0), (line(z1), z1), (line(z1)-.086, z1), (line(z0)-.086, z0)]
        p.moldura(IRON, ((a+b)/2, 0, 0), profile, b-a, color=ZINC)
    if dormer:
        field(-1.5, -.566, 0, 2.385)
        field(.566, 1.5, 0, 2.385)
        field(-.566, .566, 0, .346)
        field(-.566, .566, 1.857, 2.385)
    else:
        field(-1.5, 1.5, 0, 2.385)
    p.moldura(IRON, (0, 0, 0), [(-.821, 2.381), (-2.04, 2.723), (-2.04, 2.614),
              (-.881, 2.301)], 3, color=ZINC)
    for i in range(6):
        x = (i-2.5)*.5
        if not dormer or abs(x) > .566:
            p.caja(IRON, (x, -.404, 1.194), (.033, .052, 2.493), cabeceo=-19.035,
                   bisel=.006, color=RIB)
        p.tubo(IRON, [(x, -.827, 2.383), (x, -2.038, 2.72)], .024, 4, color=RIB)
    p.moldura(IRON, (0, 0, 0), [(-.132, 0), (.08, 0), (.11, .018), (.11, .061),
              (.09, .081), (-.132, .081)], 3, color=RIB)
    p.moldura(IRON, (0, -.82, 2.35), [(-.134, 0), (.041, 0), (.064, .025),
              (.064, .074), (.036, .096), (-.134, .096)], 3, color=RIB)
    if not dormer:
        return
    for s in SIDES:
        p.moldura(IRON, (s*.618, 0, 0), [(-.105, .254), (.057, .254), (.057, 1.931),
                  (-.785, 1.931)], .136, color=RIB)
        p.caja(STONE, (s*.591, .056, 1.074), (.198, .258, 1.637), bisel=.018, color=HONEY)
        panel(p, STONE, s*.591, .177, 1.039, .109, 1.33, .035, LIGHT)
    p.lamina('vidrio', (0, -.09, 1.05), 1.108, 1.576)
    for x in (-.474, 0, .474):
        p.caja(PAINT, (x, -.041, 1.069), (.087, .139, 1.554), bisel=.009)
    for z, h in ((.325, .092), (.813, .052), (1.317, .052), (1.793, .088)):
        p.caja(PAINT, (0, -.047, z), (.961, .121, h), bisel=.008)
    for z in (.213, 1.81):
        course(p, z, 1.535, [(-.189, 0), (.163, 0), (.226, .028), (.252, .049),
               (.252, .101), (.231, .122), (-.19, .122)], LIGHT, (1, 4), .224)
    p.placa(IRON, (0, -.796, 1.899), [(-.691, 0), (0, .388), (.691, 0)], .906, color=RIB, bisel=.01)
    sweep(p, [[(s*(.669+h*.83), f, 1.898+h+.351*(1-abs(s))) for f, h in
            [(-.846, 0), (.198, 0), (.23, .033), (.255, .044), (.255, .091), (.233, .11), (-.846, .11)]]
            for s in (-1, 0, 1)], LIGHT, (1, 4))
    for i in range(-2, 3):
        a = i*.547
        leaf(p, i*.033, .114, 1.923, .193*sin(a), .221*cos(a), .038, .054, HONEY)


def dormer(p):
    roof(p, True)


def dome(p):
    p.torno(STONE, (0, 0, 0), [(1.462, 0), (1.50, .042), (1.5, .122),
            (1.405, .18), (1.374, .232)], 32, color=HONEY)
    profile = [(1.356, .216), (1.419, .26), (1.457, .29), (1.457, .34), (1.328, .383),
               (1.257, .438), (1.211, .523), (1.178, .715), (1.119, .939), (1.046, 1.113),
               (.944, 1.279), (.824, 1.422), (.661, 1.576), (.482, 1.681), (.292, 1.758), (.18, 1.781)]
    p.torno(IRON, (0, 0, 0), profile, 36, color=ZINC)
    for i in range(12):
        a = pi*i/6
        p.tubo(IRON, [(r*cos(a), r*sin(a), z) for r, z in profile[3:]], .033, 5, color=RIB, fino=True)
    p.torno(IRON, (0, 0, 1.736), [(.308, 0), (.33, .057), (.33, .088), (.226, .117),
            (.197, .187), (.207, .249), (.263, .267), (.263, .303), (.208, .332),
            (.139, .36), (.073, .473), (.067, .564)], 20, color=RIB)
    p.torno('liso', (0, 0, 2.281), [(.061, 0), (.108, .068), (.112, .123), (.076, .184),
            (.033, .203), (.018, .399)], 14, color='#bc8957')


ROOFS = [
    ('rep_pilastra_base', base, {}),
    ('rep_pilastra_fuste', shaft, {}),
    ('rep_pilastra_capitel', capital, {}),
    ('rep_balaustrada', balustrade, {'pared': False}),
    ('rep_atico', attic, {'pared': False}),
    ('rep_fronton', gable, {'pared': False}),
    ('rep_copa', urn, {'pared': False, 'piso': True}),
    ('rep_mansarda', roof, {'pared': False}),
    ('rep_buhardilla', dormer, {'pared': False}),
    ('rep_cupulin', dome, {'pared': False}),
]
