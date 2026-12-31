"""Replanteos de comprobación. Imprime con python3 piezas/republicana/montaje.py.

Las posiciones son metros finales. El origen está al centro del frente del predio,
al ras del piso. X crece hacia la derecha del observador y f positivo hacia él.
Cada registro contiene el nombre, X, salida, altura del apoyo y giro sobre Z.
"""


def palace():
    for i in range(-12, 13):
        x = round(5.36*i, 3)
        yield 'cen_lievano_galeria', x, 0, 0, 0
        yield 'cen_lievano_fondo', x, 0, 0, 0
        yield 'cen_lievano_cuerpo', x, 0, 6.48, 0
        if abs(i) in (0, 11):
            yield 'cen_lievano_pabellon', x, 0, 16.50, 0
        elif 2 <= abs(i) <= 9:
            yield 'cen_lievano_mansarda', x, 0, 16.50, 0


def capitol():
    for x in range(-20, 21, 8):
        yield 'cen_capitolio_gradas', x, 0, 0, 0
        yield 'cen_capitolio_entablamento', x, 0, 18.4, 0
        for f in (-2, -8, -14):
            yield 'cen_capitolio_columna', x, f, 1.44, 0
        for f in (-21, -29, -37):
            yield 'cen_capitolio_piso', x, f, 1.44, 0
        yield 'cen_capitolio_patio', x, -41, 1.44, 0
    for side in (-1, 1):
        for i in range(5):
            yield 'cen_capitolio_ala', side*(28.05+i*8.1), 0, 0, 0
        for f in (-21, -29, -37):
            yield 'cen_capitolio_patio', side*24, f, 1.44, -side*90
    yield 'cen_capitolio_salon', 0, -41, 23.5, 0


def theatre():
    yield 'cen_colon_escalinata', 0, 0, -1.8, 0
    for x in (-6.4, 0, 6.4):
        yield 'cen_colon_portada', x, 0, 0, 0
        yield 'cen_colon_balcon', x, 0, 7.35, 0
        yield 'cen_colon_salon', x, 0, 7.35, 0
    for x in (-14.3, 14.3):
        yield 'cen_colon_lateral', x, 0, 0, 0
    yield 'cen_colon_remate', 0, 0, 16.2, 0


SITES = {
    'teatro-colon': theatre,
    'capitolio': capitol,
    'palacio-lievano': palace,
}


if __name__ == '__main__':
    import json
    print(json.dumps({name: list(fn()) for name, fn in SITES.items()}, ensure_ascii=False))
