"""Cantería de los tres lugares. Cotas finales en metros del mundo."""
from math import cos, sin, pi

from oficio import HONEY, LIGHT, SIDES, STONE, arch, leaf


def wall(p, w, h, a, z, b, mat='panete', color='#ffffff', depth=.49, face=0):
    """Paño entre ejes con vano centrado de ancho a, alféizar z y alto b."""
    for x, width, bottom, height in [(-s*(w+a)/4, (w-a)/2, 0, h) for s in SIDES] + [
            (0, a, 0, z), (0, a, z+b, h-z-b)]:
        if height > .001 and width > .001:
            p.caja(mat, (x, face-depth/2, bottom+height/2), (width, depth, height), color=color, bisel=0)


def fan(p, z, r, f, n, mat='pintada', color='#ffffff'):
    """Abanico de radios de madera y pequeño semicírculo concéntrico."""
    arch(p, 0, z, [(r*.26, f), (r*.26, f+.064), (r*.31, f+.064), (r*.31, f)],
         color, 16, mat=mat)
    for i in range(1, n):
        a = pi*i/n
        p.tubo(mat, [(r*t*cos(a), f+.022, z+r*t*sin(a)) for t in (.28, 1.02)],
               .024*r, 5, color=color)


def rosette(p, x, f, z, r, n=8):
    for j in range(n):
        a = 2*pi*j/n
        leaf(p, x, f, z, r*cos(a), r*sin(a), r*.223, r*.253, HONEY if j%2 else LIGHT)
    p.torno(STONE, (x, f, z), [(.29*r, 0), (.31*r, .18*r), (.21*r, .31*r)], 10, cabeceo=90, color=LIGHT)


def voussoirs(p, r, rise, band, f, n, cap=True):
    """Dovelas a junta abierta sobre una rosca continua con dos filetes."""
    profile = [(r-.012, -.044), (r-.012, f*.65), (r+.035, f*.87), (r+band*.17, f*.87),
               (r+band*.23, f*.49), (r+band*.81, f*.49), (r+band*.9, f),
               (r+band, f), (r+band, -.044)]
    if p.sencilla:
        profile = [profile[i] for i in (0, 1, 4, 5, 7, 8)]
    arch(p, 0, rise, profile, LIGHT, n*2, wear=(1, 3, 5))
    if not p.sencilla:
        for i in range(n):
            arch(p, 0, rise, [(r+band*.215, f*.42), (r+band*.28, f*.811),
                 (r+band*.762, f*.83), (r+band*.84, f*.42)],
                 HONEY if i%3 else LIGHT, 2, pi*i/n+.004, pi*(i+1)/n-.004, wear=(0, 2))
    if cap:
        p.caja(STONE, (0, f*.638, rise+r+.5*band), (band*.87, f*1.48, band*1.424),
               afina=(1.47, 1.118), color=LIGHT, bisel=.021)
        if not p.sencilla:
            rosette(p, 0, f*1.402, rise+r+band*.595, band*.476, 6)
