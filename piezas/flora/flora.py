"""blender -b --factory-startup -P piezas/flora/flora.py"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from obra import bake,piece
from ramas import tree

ASH=('#395142','#57835a','#a5be60')
GUM=('#264744','#4b7262','#859c65')
GREY=('#84786a','#514d43','#706958')
PALE=('#e2d4b7','#ad7446','#dfb583')
TREES={
    'urapan_1':(12,4.638,ASH,GREY),
    'sietecueros':(5,2.17,('#293d37','#47794b','#93a450'),('#a76a46','#75482e','#dfab78'),
                   'purple',('#a842b0','#e159a4','#842f99')),
    'eucalipto_1':(20,4.013,GUM,PALE,'gum'),
    'urapan_2':(12,4.87,ASH,GREY,'lean'),
    'caucho':(9,5.016,('#193a35','#31614c','#8b994e'),('#77604d','#534633','#a58362'),'rubber'),
    'nogal':(13,4.17,('#253c32','#507353','#afbd6f'),('#62493c','#41382f','#987357'),'fan'),
    'chicala':(5,2.32,('#475e3c','#618a53','#bcc566'),('#776044','#473f30','#9d7d61'),
               'yellow',('#fff098','#ffc32a','#f5ad17')),
    'falso_pimiento':(6,3.24,('#354936','#657745','#a3ae5a'),GREY,'pepper'),
    'cerezo':(5,1.76,('#45643f','#779754','#bec66a'),('#724937','#513324','#997d64'),'cherry'),
}

parts=[piece('flo_'+key,lambda p,a=a:tree(p,*a),pared=False,piso=False,alcance=.83)
       for key,a in TREES.items()]
if __name__=='__main__':
    bake('flora',parts,lambda n:(10000,600) if n[4:] in TREES else (2500,200),pitch=(13,22))
