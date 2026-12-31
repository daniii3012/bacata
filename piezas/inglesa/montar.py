"""Montaje de comprobación. Los apoyos y muros de la prueba no entran en el GLB."""
from pathlib import Path
import json
import sys


class Prueba:
    def __init__(self, archivo, notas, prefijo):
        self.archivo, self.notas, self.prefijo = archivo, notas, prefijo
        self.cajas, self.piezas, self.gente = [], [], []
        self.pintura, self.cal = '#365b63', '#f3bd7f'
        self.vista = (0, 4, 24, 16, 23, 1.75)
        self.ojo = (0, 1.7, 2, 5, 17, 1.68)
        self.noche = None
        self.suelo = (0, 0)
        data = (Path(__file__).resolve().parents[2]/'public/arte/piezas'/(archivo+'.glb')).read_bytes()
        doc = json.loads(data[20:20+int.from_bytes(data[12:16], 'little')])
        self.nombres = [n['name'][:-2] for n in doc['nodes'] if n['name'].endswith('_a')]

    def hay(self, nombre):
        return self.prefijo+nombre in self.nombres

    def poner(self, nombre, x=0, z=0, f=0, giro=0, pintura=None, cal=None, escala=(1, 1, 1)):
        key = self.prefijo+nombre
        if key not in self.nombres:
            raise KeyError(key)
        self.piezas.append((key, x, z, f, giro, pintura or self.pintura, cal or self.cal, escala))

    def arbol(self, x, z, f, factor=1):
        self.piezas.append(('arbol', x, z, f, 0, '#ffffff', '#ffffff', (factor,)*3))

    def caja(self, mat, x, z, f, ancho, alto, fondo, color='#ffffff'):
        """f es la cara exterior y z el centro de la caja."""
        self.cajas.append((mat, x, z, f, ancho, alto, fondo, color))

    def muro(self, mat, x, z, f, ancho, alto, vanos, color='#ffffff', fondo=.31):
        """Vanos como (centro X, antepecho, ancho, alto) en metros de la calle."""
        xi, xf = x-ancho/2, x+ancho/2
        fin = z+alto
        limites = sorted({z, fin, *[v for _, a, _, h in vanos for v in (a, a+h) if z < v < fin]})
        for lo, hi in zip(limites, limites[1:]):
            borde = xi
            for u, a, w, h in sorted(vanos)+[(xf, z, 0, alto)]:
                if a <= (lo+hi)/2 < a+h:
                    if u-w/2 > borde+.0001:
                        self.caja(mat, (u-w/2+borde)/2, (hi+lo)/2, f, u-w/2-borde, hi-lo, fondo, color)
                    borde = max(borde, u+w/2)

    def anden(self, width, f=1.85, z=0):
        n = round(width/1.2)
        w = width/n
        for i in range(n):
            x = (i+.5)*w-width/2
            self.caja('concreto', x, z-.101, f, w-.006, .202, f+1, '#e6dfd5' if i%3 else '#ddd6cd')
            self.caja('concreto', x, z-.126, f+.183, w-.009, .235, .183, '#c7bbaa')

    def ver(self, etapa):
        if __name__ != '__main__' and 'bpy' in sys.modules:
            from lamina import dibujar
            dibujar(self, etapa)
        else:
            print(json.dumps(vars(self)))
