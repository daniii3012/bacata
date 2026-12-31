"""Animales por volumen y objetos por perfiles. Los sueltos miran a −Y."""
from math import sin,cos,pi
import numpy as np
import bpy
from taller import Pieza
from costura import g,ovalo,S,FIJO,INK,tronco,elipse,cono,hilo,junta,corte


def perro(p,tipo):
    grande=tipo=='grande'
    chico=tipo=='chiquito'
    p.alto=.69 if grande else .32 if chico else .533
    capa=[.76,.53,.33] if grande else [.62,.42,.271] if chico else [.84,.62,.39]
    alto=.297 if chico else .371 if grande else .337
    l=.201 if chico else .18
    radio=.121 if grande else .094 if chico else .087
    nariz=.399 if grande else .36
    frente=alto+.144
    def animal(q):
        v=q.copy()
        v[...,0]=np.abs(v[...,0])
        cadera=elipse(q,(0,-l,alto-.018),(.098,.128,.119))
        pecho=elipse(q,(0,.09,alto),(.112,.193,.135 if grande else .11))
        d=junta(junta(pecho,cadera,.07),elipse(q,(0,-.05,alto+.008),(.077,.221,.086)),.047)
        # El corvejón va hacia atrás. La mano cae bajo el hombro.
        d=junta(d,hilo(v,[(.061,.137,alto),(.074,.128,.182),(.079,.146,.047),(.08,.169,.026)],
                           [.063,.031,.022,.029]),.024)
        d=junta(d,hilo(v,[(.058,-l,alto),(.067,-l+.034,.681*alto),(.079,-l-.042,.107),
                           (.081,-l-.022,.037),(.081,-l+.006,.026)],[.069,.053,.028,.021,.028]),.031)
        d=junta(d,cono(q,(0,.131,alto),(0,.243,frente),.096,radio*.75),.027)
        d=junta(d,elipse(q,(0,.248,frente),(radio,.109,radio)),.028)
        d=junta(d,cono(q,(0,.287,frente-.034),(0,nariz,frente-.048),.063,.038),.017)
        oreja=((.118,.217,frente-.073) if grande else (.087,.231,frente+.148))
        d=junta(d,cono(v,(radio*.677,.229,frente+.037),oreja,.043,.029 if grande else .009),.012)
        cola=[(0,-l-.073,alto+.044),(.014,-.378,alto+.033),(.054,-.46,alto-.079),(.083,-.442,alto-.176)] if grande else [
              (0,-l-.066,alto+.023),(.016,-.345,alto+.091),(.049,-.341,alto+.211),(.073,-.291,alto+.241)]
        d=junta(d,hilo(q,cola,[.036,.031,.022,.01]),.018)
        return corte(d,-q[...,2],.003)
    def manchas(q,t):
        x,y,z=q.T
        a=np.abs(x)
        t[:]=capa
        t[(z<.067)|((y>.179)&(z<alto+.04)&(z>.246))]=[.937,.872,.737]
        if not grande:
            t[((y<.059)&(z>alto+.01)&(y>-.156))|((a>.043)&(z>frente+.021))]=[.212,.173,.143]
        else:
            t[(a>.086)&(y>.133)&(z>frente-.126)]=[.388,.235,.143]
        t[(y>nariz+.009)&(z>frente-.067)]=[.117,.084,.066]
        if chico:
            m=(y<.144)&(y>-.21)&(z>alto-.133)
            t[m]=[.659,.168,.227]
            t[m&(np.cos(y*101)>.33)]=[.982,.794,.467]
        return t
    p.malla(animal,(-.167,-.53,-.024),(.167,.476,.728),.008,FIJO,tronco,meta=2260,pinta=manchas)
    for s in S:
        ovalo(p,(s*radio*.585,.335,frente+.012),(.014,.013,.015),INK,n=84,v=.003)
    ovalo(p,(0,nariz+.033,frente-.039),(.029,.015,.02),INK,n=99,v=.004)
    if chico:
        p.malla(lambda q:np.maximum(elipse(q,(0,0,alto+.008),(.119,.279,.131)),
                np.maximum(q[...,1]-.153,-.219-q[...,1]))+.003*np.sin(q[...,1]*191),
                (-.13,-.244,.15),(.13,.18,.472),.006,FIJO,tronco,meta=388,
                material=g.TELA,pinta=lambda q,t:np.where((np.cos(q[:,1]*102)>.136)[:,None],
                np.array([.938,.737,.413]),np.array([.685,.213,.241])))


def ave(p,mirla):
    p.largo=.28 if mirla else .14
    def cuerpo(q):
        m=q.copy()
        m[...,0]=np.abs(m[...,0])
        d=elipse(q,(0,0,.091),(.041,.078,.044),16)
        d=junta(d,elipse(q,(0,.061,.141),(.034,.04,.036)),.026)
        d=junta(d,elipse(m,(.032,-.023,.1),(.016,.079,.033),16),.009)
        d=junta(d,cono(q,(0,-.053,.085),(0,-.175 if mirla else -.132,.067),.024,.009),.009)
        d=junta(d,cono(q,(0,.091,.141),(0,.144 if mirla else .121,.132),.013,.002),.004)
        if not mirla:
            d=junta(d,cono(q,(0,.051,.161),(0,.027,.193),.021,.003),.005)
        d=junta(d,hilo(m,[(.019,.006,.064),(.019,-.012,.039),(.019,.003,.005),
                          (.025,.029,.004)],[.009,.005,.004,.003]),.003)
        return d
    def pluma(q,t):
        x,y,z=q.T
        t[:]=[.127,.131,.156] if mirla else [.606,.489,.37]
        if not mirla:
            t[(z>.127)]=[.591,.593,.572]
            t[(np.abs(x)>.027)&(z>.131)|(z>.17)]=[.188,.165,.15]
            t[(z>.108)&(z<.129)&(y>.016)]=[.823,.328,.153]
            t[(y>.022)&(z<.111)]=[.895,.859,.74]
            t[(np.abs(x)>.041)&(z<.12)&(np.cos(y*280)>.039)]=[.274,.219,.166]
        t[((y>.093)&(z>.12))|(z<.052)]=[1,.547,.104] if mirla else [.342,.255,.195]
        return t
    p.malla(cuerpo,(-.062,-.201,-.012),(.062,.159,.205),.0028,FIJO,tronco,meta=1810,pinta=pluma)
    for s in S:
        ovalo(p,(s*.031,.076,.148),(.005,.005,.005),'#0a0c12',n=84,v=.0016)


def paraguas(p,l,abierto=True):
    n=[10,8,6][l]
    p.tubo('hierro',[(0,0,.062),(0,0,.927)],.009,10,color='#abaeac')
    if l<2:
        p.tubo('madera',[(0,0,.151),(0,0,.043),(.033,0,.016),(.073,0,.035),(.079,0,.067)],
               .015,9,color='#603828')
    if not abierto:
        p.torno('tela',(0,0,.263),[(.065,0),(.039,.273),(.028,.547),(.012,.6)],2*n,color='#28556c')
        if l<2:
            p.torno('tela',(0,0,.427),[(.057,0),(.056,.041)],2*n,color='#a87354')
        return
    for j in range(n):
        def punto(r,z,t):
            a=2*pi*(j+t)/n
            return r*cos(a),r*sin(a),z
        pts=[punto(0,.893,0)]
        for r,z in ((.287,.843),(.55,.681)):
            pts.extend(punto(r,z+.017*(i==1),i*.5) for i in range(3))
        p.malla('tela',pts,[(0,1,2),(0,2,3),(1,4,5,2),(2,5,6,3)],
                color='#286471' if j%2 else '#214558')
        if not l:
            p.tubo('hierro',[(0,0,.882),punto(.284,.831,0),punto(.553,.678,0)],.0056,7,color=INK)
            p.tubo('hierro',[(0,0,.59),punto(.28,.831,0)],.004,6,color=INK)


def bolsa(p,l,maletin=False):
    if not maletin:
        p.caja('tela',(0,0,.184),(.363,.191,.368),afina=(1.095,1.31),color='#c39b58',bisel=.022)
        for s in S:
            p.tubo('tela',[(-.091,s*.082,.34),(-.08,s*.069,.467),(0,s*.031,.52),
                           (.079,s*.069,.467),(.091,s*.082,.341)],.014,9,color='#83553b')
        if l<2:
            for s in S:
                p.torno('tierra',(s*.084,0,.302),[(.051,.021),(.078,.085),(.036,.14)],16,color='#7b9639')
    else:
        p.caja('tela',(0,0,.148),(.433,.128,.296),color='#56382d',bisel=.021)
        p.tubo('hierro',[(-.078,0,.281),(-.07,0,.361),(.07,0,.361),(.078,0,.281)],.015,9,color=INK)
        if l<2:
            p.caja('tela',(0,.062,.218),(.424,.03,.141),color='#715140')
            for s in S:
                p.caja('hierro',(.126*s,.079,.153),(.041,.022,.051),color='#be9e5f')


def coche(p,l):
    for s in S:
        x=s*.266
        for t in S:
            f=t*.334
            p.torno('liso',(x-.027,f,.111),[(.108,0),(.108,.054)],(24,16,10)[l],ladeo=90,color=INK)
            if l==0:
                p.torno('hierro',(x-.035,f,.111),[(.068,0),(.068,.072)],20,ladeo=90,color='#b8b3a4')
            p.tubo('hierro',[(x,f,.115),(x,-f*.812,.677)],.018,9,color=INK)
    if l<2:
        p.tubo('hierro',[(-.261,-.14,.536),(-.261,-.496,1.027),(.261,-.496,1.027),(.261,-.14,.536)],
               .022,10,color=INK)
    p.caja('tela',(0,0,.532),(.524,.749,.264),afina=(1.025,1.088),bisel=.046,segmentos=3,color='#476e69')
    p.torno('tela',(-.271,-.076,.64),[(.343,0),(.341,.542)],(32,18,10)[l],arco=(90,183),
            ladeo=90,color='#618c82')
    for s in S:
        pts=[(s*.27,-.076,.64)]+[(s*.27,-.076-.34*cos(j*pi/16),.64+.34*sin(j*pi/16)) for j in range(9)]
        p.malla('tela',pts,[tuple(range(len(pts)))],color='#547d76')
    if not l:
        p.caja('tela',(0,.178,.674),(.476,.38,.122),bisel=.054,segmentos=3,color='#e3ceb2')


objetos=dict(paraguas=paraguas,paraguas_cerrado=lambda p,l:paraguas(p,l,False),
             bolsa=bolsa,maletin=lambda p,l:bolsa(p,l,True),coche=coche)


def sueltos(cocer):
    for name in ['perro_criollo','perro_grande','perro_chiquito','copeton','mirla']:
        p=g.Persona(name)
        if name.startswith('perro'):
            perro(p,name[6:])
        else:
            ave(p,name=='mirla')
        for i,lod in enumerate('abc'):
            yield 'vec_'+name+'_'+lod,cocer(p,lod,True)
        for ob,*_ in p.partes:
            bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.orphans_purge(do_recursive=True)
    for name,fn in objetos.items():
        for i,lod in enumerate('abc'):
            p=Pieza(name,'a' if not i else 'b',pared=False,piso=False)
            fn(p,i)
            pos,norm,uv,c0,c1,ind=p.cocer()
            yield 'vec_'+name+'_'+lod,(pos,norm,uv,c0,c1,None,ind)
