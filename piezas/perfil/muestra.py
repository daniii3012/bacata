"""Pruebas con los módulos repetidos y con las sencillas a 300 m."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from montar import Prueba

tag=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'muestra'
from montaje import DATOS,replanteo,revisar


def skyline(key):
    pref,w,d,h,giro=DATOS[key]
    t=Prueba(key,'11-perfil',pref)
    t.coste=revisar(key)
    for name,x,f,z,a in replanteo(key):
        t.poner(name[4:],x,z,f,a)
    t.reparto=['oficinista','universitaria']
    t.gente=[(-2,0,2,42),(1.9,0,1.478,60)]
    t.anden(w+10,4)
    t.vista=(-6,h*.48,h*1.97,28,h*1.55,h*.23)
    t.lejos=(4,h*.49,h*1.93,-15,300,2)
    t.ojo=(-.17,3.537,19,17,17.25,1.75)
    t.noche=(-4,h*.465,h*2.04,21,h*1.71,7)
    if key=='avianca':
        t.gente=[(-2.56,0,-7.251,18),(4.2,0,-3.5,50)]
        t.ojo=(1.26,2.9,29.7,11,19.613,1.715)
    if key=='bacata':
        t.vista=(5,82,328,-25,274,43)
        t.lejos=(-12,83,320,24,300,2)
        t.noche=(6,83,352,-17,288,6)
        t.ojo=(-1.7,4.26,24.3,-24,22,1.823)
    if key=='atrio':
        t.suelo=(-2.635,0)
        t.cajas=[]
        t.caja('laja',0,-1.32,202,470,2.64,202,'#a99b95')
        for side in (-1,1):
            t.caja('laja',side*129,-1.32,0,212,2.64,230,'#a99b95')
        t.caja('laja',0,-1.32,-46,46,2.64,182,'#a99b95')
        t.gente=[(2.558,-2.4,-11.9,39),(-4.57,-2.4,-13.11,-55)]
        t.ojo=(-.75,-3.9,31,12,16.2,16.7)
        t.noche=(-6,73,306,24,260,23.5)
    if key=='chile':
        t.vista=(6,32,142,-19,130,27)
        t.lejos=(-7,35,137,18,300,2)
        t.ojo=(0,4.213,29,28,23,1.73)
        t.noche=(-6,34,148,18,126,12)
    t.ver(key)


if tag in DATOS:
    skyline(tag)
else:
    t=Prueba('perfil','11-perfil','per_')
    t.reparto=['oficinista','universitaria']
    t.gente=[(-1.714,0,2.440,15),(2.873,0,1.617,72)]
    t.vista=(0,12.84,54,27,65,5.41)
    t.ojo=(0,2.973,11.631,13,9.58,1.736)
    t.noche=(0,11.773,51,8,52,1.831)
    t.lejos=(0,13.6,53,-17,300,2)
    t.anden(30,5)
    t.poner('vestibulo')
    for side in range(4):
        for i in range(8):
            if tag!='muestra':
                u,f=[(8.7,0),(9,-17.7),(-8.7,-18),(-9,-.3)][side]
                t.poner('esquina_'+('franja' if i<2 else 'cortina' if side%2 else 'reticula'),u,3.4*i,f,side*90)
            for j in range(6):
                if side==0 and i<2 and (j in (2,3) or (tag!='muestra' and j>=4 and not i)):
                    continue
                x=(j-2.5)*3
                u,f=[(x,0),(9,-9-x),(-x,-18),(-9,-9+x)][side]
                key='franja' if side%2 or i<2 else 'reticula'
                if tag!='muestra' and i>=2:
                    if side%2:
                        key='cortina' if (i+j)%4==1 else 'parasol'
                    elif j==0 or j==5:
                        key='ladrillo'
                t.poner(key,u,3.4*i,f,side*90)
    t.caja('concreto',0,27.107,0,18,.186,18)
    if tag!='muestra':
        t.poner('marquesina',0,3.405,.091)
        t.poner('parqueadero',6)
        t.poner('plazoleta',-6,0,3.621,180)
        t.ojo=(.091,2.697,23,14,18.87,2.813)
    if tag=='b':
        for side in range(4):
            for j in range(6):
                x=(j-2.5)*3
                u,f=[(x,0),(9,-9-x),(-x,-18),(-9,-9+x)][side]
                t.poner('antepecho',u,27.2,f,side*90)
        t.poner('maquinas',-2,27.2,-6)
        t.poner('antena',-6.4,27.2,-12)
        for x in (2.75,5.62):
            t.poner('enfriador',x,27.2,-4)
        t.poner('valla',2.981,27.2,-13.83)
        t.poner('gondola',-2.612,27.2)
        t.vista=(-3,18.8,73,25,83,35.1)
        t.ojo=(-1.4,30,28.8,21,29,43)
        t.lejos=(0,19.1,75,-18,300,2)
        t.noche=(0,17.9,77,19,85,8)
    t.ver(tag)
