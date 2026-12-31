"""Cinco puestos y tres personas en la esquina. Los apoyos quedan fuera del archivo del juego."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from montar import Prueba

t = Prueba('oficios','07-oficios','ofi_')
c,put = t.caja,t.poner
t.reparto = ['universitaria','senora','estudiante']
t.gente = [(-2.48,0,-.695,159),(.276,0,-.941,193),(2.068,0,-.673,139)]
t.vista = (0,1.334,10.578,13,10.106,2.078)
t.ojo = (.361,1.236,5.976,16,4.173,1.664)
t.noche = (1.351,1.058,4.369,21,3.76,1.749)
for i in range(14):
    for j in range(7):
        c('laja',i-6.5,-.097,3.526-j,.992,.194,.993,'#d2c5b5')
for x in (-6,6):
    c('ladrillo',x,2.8,-3.286,7,5.6,5,'#c9a796')
    c('laja',x,.45,-3.201,7,.9,5)
t.arbol(-5.11,0,-1.398,.918)
put('tintos',-1.71,.006,.079,14)
put('frutas',0,0,0,-3)
put('arepas',1.95,0,0,-9)
put('tintos',3.547,0,-.486,-49)
put('arepas',-3.512,0,-.46,51)
if t.hay('jugos'):
    t.piezas = t.piezas[:1]
    t.gente = [(-3.457,0,-1.143,165),(-.244,0,-.964,197),(2.697,0,-1.015,171)]
    put('obleas',-3.224,0,-.385,36)
    put('jugos',-1.648,0,0,11)
    put('dulces',-.318,0,0,-5)
    put('perros',1.683,0,-.073,-12)
    put('arepas',3.511,0,-.566,-31)
    t.ojo = (-1.404,1.035,5.641,-13,4.752,1.717)
    t.noche = (1.531,1.224,5.877,16,5.183,1.639)
if t.hay('flores'):
    t.piezas = t.piezas[:1]
    t.gente = [(-2.538,0,-1.237,153),(-.807,0,-.91,208),(2.19,0,-.984,167)]
    put('periodicos',-4.166,0,-.628,35)
    put('flores',-2.041,0,.123,8)
    put('lustrabotas',-.225,0,0)
    put('libros',1.768,0,.032,-11)
    put('carpa',4.517,0,-.866,-26)
    t.ojo = (-2.014,.984,5.975,9,4.419,1.583)
    t.noche = (.29,1.21,11.757,-6,9.404,1.918)
    t.vista = (.271,1.311,13.58,13,12.751,2.838)
if t.hay('reciclaje'):
    t.piezas = t.piezas[:1]
    t.gente = [(-1.981,0,-1.072,163),(.967,0,-1.163,178),(4.176,0,-1.953,228)]
    put('tintos',-4.069,0,-.237,15)
    put('sombrilla_cerrada',-4.911,0,-.14)
    put('frutas',-2.225,0,-.041,18)
    put('arepas',-.462,0,.102)
    put('perros',1.452,0,-.11,-8)
    put('verdulero',4.009,0,-.873,-33)
    put('reciclaje',-2.912,0,1.774,24)
    put('guacales',2.944,0,.978,-22)
    put('basura',-4.766,0,2.471,15)
    put('bultos',4.246,0,1.211,31)
    put('mesa',.411,0,2.2)
    put('silla',-.382,0,2.211,91,'#318698')
    put('silla',1.237,0,2.189,-88,'#b94621')
    put('sombrilla',.324,0,1.662)
    t.vista = (0,1.226,15.891,-10,14.7,3.63)
    t.ojo = (-1.208,1.15,9.427,12,7.762,2.32)
    t.noche = (.11,1.152,13.713,3,10.591,2.143)
if 'plancha' in sys.argv:
    t.piezas.clear()
    t.gente=[(-1.987,0,-.635,24),(.477,0,-1.203,177)]
    put('flores',-1.558,0,.315,11)
    put('perros',.573,0,0,-4)
    t.ojo=(.541,1.013,2.23,9,1.885,1.731)
    t.vista=(-.39,1.087,5.29,-15,5.416,1.796)
    t.noche=(-.554,1.033,5.641,-6,4.03,1.49)
t.ver(sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'c')
