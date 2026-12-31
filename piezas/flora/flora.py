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
}

parts=[piece('flo_'+key,lambda p,a=a:tree(p,*a),pared=False,piso=False,alcance=.83)
       for key,a in TREES.items()]
if __name__=='__main__':
    bake('flora',parts,lambda n:(10000,600) if n[4:] in TREES else (2500,200),pitch=(13,22))
