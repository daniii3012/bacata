"""Patrones en metros, en el marco de gente/personas. El frente es +Y."""
import numpy as np
import personas as g
from personas import (caja,elipse,cono,hilo,junta,corte,quita,paso,torre,tela,tronco,cabeza,
                      falda,brazo,pierna,FIJO,PIEL,ARRIBA,ABAJO,EXTRA,PELO,TELA,LISO)
S=(-1,1)
W,INK,CREAM='#ffffff','#242528','#f3ede0'


def forma(p,f,centro,radio,tono,k,h=tronco,v=.006,n=155,m=TELA,pinta=None):
    a,b=np.array(centro),np.array(radio)+.012
    p.malla(f,a-b,a+b,v,k,h,tono,meta=n,material=m,pinta=pinta,suave=1)


def caja_redonda(p,c,r,tono,k=FIJO,h=tronco,n=148,v=.006):
    forma(p,lambda q:caja(q,c,r,min(.015,min(r)*.81)),c,r,tono,k,h,v,n)


def ovalo(p,c,r,tono,k=FIJO,h=tronco,n=180,v=.005):
    forma(p,lambda q:elipse(q,c,r),c,r,tono,k,h,v,n,LISO)


def cordon(p,linea,rad,tono,k=FIJO,h=tronco,n=130):
    a,b=np.min(linea,0),np.max(linea,0)
    forma(p,lambda q:hilo(q,linea,[rad]*len(linea)),(a+b)/2,(b-a)/2+rad,
          tono,k,h,min(.007,rad*.64),n)


def retrato(p,mujer,peinado,edad,nariz,rasgos,barba=0):
    p.rasgos=rasgos
    g.rostro(p,mujer,edad,barba,nariz,meta=3080)
    # Iris con limbo y un reflejo corto. Conservar la dirección de la mirada al reducir.
    for idx,s in ((1,-1),(3,1)):
        def mirada(q,base,s=s):
            u=q[:,0]-s*(.031*(.93 if mujer else 1)+.0023)
            v=q[:,2]-1.6281
            r=np.hypot(u,v)
            base[:]=(.739,.69,.638)
            base[r<.0096]=(.124,.084,.066)
            base[r<.008]=(.255,.147,.085)
            base[r<.005]=(.026,.016,.015)
            base[np.hypot(u-.0026,v-.0038)<.0021]=(.914,.868,.762)
            return base
        ob,pr,hue,c,_,mat,_=p.partes[idx]
        p.partes[idx]=(ob,pr,hue,c,395,mat,mirada)
    g.pelo(p,peinado,950 if peinado!='calvo' else 410)


def perfil(p,co):
    # La talla afecta también párpados, pupilas, orejas y sombrero. El anclaje del cuello no se mueve.
    ancho,mandibula,barbilla,ojos,ceja,punta,altura,postura=p.rasgos
    x,z,y=co[:,0],co[:,1],-co[:,2]
    a=np.abs(x)
    mezcla=paso(1.449,1.536,z)
    boca=np.exp(-((z-1.549)/.044)**2)*paso(0,.057,y)
    orbita=np.exp(-((z-1.631)/.032)**2-((a-.034)/.024)**2)*paso(.018,.056,y)
    nariz=np.exp(-((z-1.607)/.022)**2-(a/.017)**2)*paso(.082,.108,y)
    u=x*(1+mezcla*(ancho-1)+mandibula*np.exp(-((z-1.551)/.039)**2))
    u+=ojos*orbita*np.sign(x)
    mejilla=np.exp(-((z-1.58)/.027)**2-((a-.049)/.018)**2)*paso(-.01,.024,y)
    u+=.005*np.sign(x)*mejilla
    h=z+mezcla*((altura-1)*(z-1.49)+ceja*orbita*(a-.025)+.005*np.exp(-((a-.025)/.008)**2)*boca)
    f=y+barbilla*boca+punta*nariz+postura*paso(1.02,1.63,z)+.008*mejilla
    f-=paso(.094,.123,y)*.007*np.exp(-((z-1.6)/.025)**2)
    h-=(z-1.628)*.155*orbita
    if p.nombre in ('colegial','colegiala'):
        u*=1-.085*paso(1.52,1.36,z)
        mano=paso(.185,.235,a)*paso(.921,.86,z)
        h+=mano*(.893-z)*.16
        f-=mano*(y-.035)*.16
    return np.stack([u,h,-f],1).astype('f')


def gorra(p,k=ARRIBA):
    def field(q):
        copa=corte(elipse(q,(0,-.011,1.682),(.091,.11,.084)),1.664-q[...,2]-.05*q[...,1])
        visera=elipse(q,(0,.095,1.668),(.09,.074,.009),-8)
        return junta(copa,visera,.009)
    forma(p,field,(0,.007,1.697),(.105,.171,.088),W,k,cabeza,.004,670)
    cordon(p,[(-.068,.104,1.66),(0,.163,1.658),(.068,.104,1.66)],.003,'#cdbaa0',FIJO,cabeza,90)


def chaqueta(p,w=1,mujer=False,mangas=1.09,borde=.899,arruga=1,k=ARRIBA,n=2150):
    def cierre(q,d):
        z=q[...,2]
        d=junta(d,np.maximum(np.abs(z-.888)-.017,d-.008),.006)
        return quita(d,caja(q,(0,.193,1.14),(.0035,.11,.28),.003),.003)
    # Manga aparte. La sisa queda dentro del hombro, la bocamanga se puede levantar.
    g.torso(p,g.DAMA if mujer else g.TORSO,w,hombro=0,arruga=arruga,extra=cierre,prenda=k,meta=.48*n)
    for s in S:
        def manga(q):
            z=q[...,2]
            d=g.manga(q,s,mangas,borde)+tela(q,.005*arruga,2.1,46)*(.32+paso(1.28,1.15,z))
            return np.maximum(np.minimum(d,np.maximum(d-.007,np.abs(z-borde-.021)-.021)),borde-z)
        forma(p,manga,(s*.21,.01,1.189),(.161,.114,.341),W,k,g.brazo,.008,n*.26)


def piernas(p,w=1,botas=False,claro=False):
    g.pantalon(p,w,meta=1290,largo=.152 if botas else .069)
    g.zapatos(p,bota=botas,prenda=FIJO,color=CREAM if claro else '#302830')


def falda_lana(p,colegio=False):
    fin=.499 if colegio else .365
    def field(q):
        z=q[...,2]
        a=np.arctan2(q[...,0],q[...,1])
        d=torre(q,[(fin,.227,.168,0),(.735,.202,.154,0),(.851,.16,.109,0),(.926,.133,.091,0)])
        d+=paso(.925,fin,z)*.011*np.sin(a*17+z*2.7)
        return np.maximum(d,-d-.024)
    def cuadros(q,t):
        a=np.arctan2(q[:,0],q[:,1])
        k=(np.cos(a*15)>.274)|(np.cos(q[:,2]*63)>.38)
        return np.where(k[:,None],t*.071,t)
    forma(p,field,(0,0,(fin+.972)*.5),(.25,.19,(.972-fin)/2),W,ABAJO,falda,.008,1730,
          TELA,cuadros if colegio else None)
    def medias(q):
        m=q.copy()
        m[...,0]=np.abs(m[...,0])
        return hilo(m,[(.103,-.016,.071),(.095,-.002,.315),(.095,.012,.467),
                       (.095,.018,.509),(.095,.003,.67)],[.036,.052,.044,.053,.058])
    forma(p,medias,(0,0,.37),(.166,.092,.33),CREAM if colegio else '#393139',FIJO,pierna,.009,480)
    g.zapatos(p,color='#302128',prenda=FIJO)


def uniforme(p):
    for s in S:
        cordon(p,[(s*.054,.001,1.464),(s*.054,.074,1.416),(s*.027,.113,1.374)],
               .018,CREAM,n=139)
    ovalo(p,(0,.113,1.389),(.023,.019,.023),'#2f344e')
    cordon(p,[(0,.122,1.385),(.01,.148,1.322),(.014,.155,1.259),(.019,.132,1.18)],.017,'#3c405b')
    g.morral(p,775)


def celador(p):
    retrato(p,False,'calvo',.67,1.17,(1.02,.087,.006,-.0015,-.21,.005,.903,.008),.41)
    g.bigote(p)
    gorra(p)
    g.manos(p,.82)
    piernas(p,1.04,True)
    chaqueta(p,1.12,mangas=1.17,arruga=.64)
    g.cuello(p,'camisa',meta=150)
    for s in S:
        caja_redonda(p,(s*.088,.128,1.287),(.052,.016,.056),'#c7c6c2',ARRIBA)
        caja_redonda(p,(s*.088,.143,1.325),(.055,.01,.014),'#a1a6b2',ARRIBA)
        caja_redonda(p,(s*.129,.002,1.438),(.051,.034,.011),'#bba36b',EXTRA,brazo)
    caja_redonda(p,(.114,.124,1.262),(.037,.029,.073),INK)
    cordon(p,[(.128,.135,1.321),(.137,.122,1.434)],.006,INK)
    for i in range(3):
        caja_redonda(p,(.116,.154,1.283-i*.011),(.024,.004,.003),'#80756a',v=.002,n=36)
    cordon(p,[(-.165,.079,.907),(-.171,.085,1.084)],.027,INK)
    ovalo(p,(-.17,.087,1.086),(.043,.041,.033),INK)
    ovalo(p,(-.17,.088,1.11),(.036,.035,.011),'#c8bb92')


def vendedora(p):
    retrato(p,True,'mono',.94,.94,(1.098,.038,.003,.003,.067,-.005,.911,.039))
    g.manos(p,.84)
    piernas(p,1.07)
    chaqueta(p,1.256,True,1.15,1.076,1.26)
    g.cuello(p,'redondo',meta=190)
    for s in S:
        cordon(p,[(s*.258,.024,.896),(s*.252,.012,1.096)],.034,W,PIEL,brazo,225)
        ovalo(p,(s*.251,.011,1.111),(.065,.066,.046),'#d2beb1',ARRIBA,brazo)
        ovalo(p,(s*.071,.007,1.58),(.008,.009,.014),'#bf8c3c',FIJO,cabeza,93,.003)
        cordon(p,[(s*.086,-.081,1.385),(s*.093,.001,1.472),(s*.097,.118,1.383),
                  (s*.073,.202,1.263)],.018,W,EXTRA)
    def bib(q):
        d=torre(q,[(.612,.228,.192,.012),(.91,.233,.181,.009),(1.1,.222,.194,.013),
                   (1.281,.231,.195,.017),(1.356,.194,.167,.012)])
        edge=paso(1.033,1.275,q[...,2])*.112+.012
        return np.maximum(np.maximum(d,-d-.024),edge-q[...,1])+.003*tela(q,1)
    forma(p,bib,(0,.113,.989),(.26,.121,.399),W,EXTRA,falda,.0086,1320)
    for s in S:
        caja_redonda(p,(s*.091,.184,.904),(.078,.019,.093),'#dccbc2',EXTRA,n=235)
        cordon(p,[(s*.018,.202,.993),(s*.165,.199,.993)],.007,CREAM)
    cordon(p,[(.099,.192,.966),(.127,.188,1.078)],.009,'#db9736')


def colegiala(p):
    retrato(p,True,'rizado',0,.86,(1.169,-.142,-.006,.0025,.24,-.005,.846,.012))
    g.manos(p,.7)
    falda_lana(p,True)
    chaqueta(p,.988,True,.926)
    uniforme(p)
    for s in S:
        def coleta(q):
            a=(s*.071,-.066,1.673)
            b=(s*.103,-.076,1.606)
            return hilo(q,[a,b,(s*.128,-.089,1.544),(s*.121,-.053,1.489)],[.029,.021,.044,.02])+.004*np.sin(q[...,2]*211)
        forma(p,coleta,(s*.104,-.071,1.572),(.084,.071,.146),W,PELO,cabeza,.006,373)
        ovalo(p,(s*.105,-.076,1.61),(.035,.029,.009),'#cda167',FIJO,cabeza,69)


GENTE=[celador,vendedora,colegiala]

def colegial(p):
    retrato(p,False,'corto',0,.824,(1.11,-.089,-.003,.003,.064,-.006,.906,.016))
    piernas(p,.88)
    g.manos(p,.76)
    chaqueta(p,.909,mangas=.94,arruga=1.21)
    uniforme(p)
    for s in S:
        ovalo(p,(s*.088,.004,1.613),(.014,.021,.021),W,PIEL,cabeza,n=126)


def casco(p,moto=False):
    def campo(q):
        cuenco=elipse(q,(0,-.012,1.682),(.103,.131,.113))
        if moto:
            media=q.copy()
            media[...,0]=np.abs(q[...,0])
            oreja=elipse(media,(.086,-.028,1.614),(.029,.08,.103),17)
            return junta(corte(cuenco,1.654-q[...,2]-.237*q[...,1]),oreja,.018)
        else:
            plato=elipse(q,(0,.011,1.664),(.119,.158,.013))
            return junta(corte(cuenco,1.664-q[...,2]),plato,.011)
    forma(p,campo,(0,-.003,1.658),(.131,.188,.157),'#303741' if moto else '#ffbc36',
          FIJO,cabeza,.0056,803,LISO)
    if moto:
        for s in S:
            cordon(p,[(s*.092,.011,1.592),(s*.06,.059,1.518),(0,.072,1.495)],.009,INK,FIJO,cabeza)
        ovalo(p,(0,.083,1.698),(.112,.072,.031),'#628294',FIJO,cabeza,305)
    else:
        for s in S:
            cordon(p,[(s*.039,.092,1.69),(s*.039,.062,1.749),(s*.039,0,1.786),
                      (s*.039,-.069,1.761)],.011,'#eda42d',FIJO,cabeza)


def chaleco(p):
    def corte_v(q):
        d=torre(q,[(.927,.213,.166,0),(1.087,.199,.154,.008),(1.312,.209,.158,0),
                   (1.414,.179,.102,-.006),(1.46,.144,.068,0)])
        x,y,z=[q[...,j] for j in range(3)]
        d=np.maximum(d,-d-.022)
        return np.maximum(d,np.minimum(.012+.52*np.maximum(0,z-1.26)-np.abs(x),y+.008))
    def bandas(q,t):
        k=(np.abs(q[:,2]-1.101)<.029)|(np.abs(q[:,2]-1.019)<.014)
        return np.where(k[:,None],t*.232,t)
    forma(p,corte_v,(0,0,1.197),(.248,.194,.295),W,EXTRA,tronco,.009,1258,TELA,bandas)
    for s in S:
        cordon(p,[(s*.092,.146,1.114),(s*.106,.136,1.299),(s*.121,.069,1.411),
                  (s*.113,.003,1.452),(s*.11,-.097,1.38),(s*.096,-.147,1.135)],.017,'#e7dfaa',n=261)


def obrero(p):
    retrato(p,False,'calvo',.31,1.16,(.986,.076,.004,.003,.15,.003,.792,.013),.77)
    casco(p)
    g.manos(p,1)
    chaqueta(p,1.1,mangas=1.17)
    g.cuello(p,'camisa',meta=150)
    piernas(p,1.124,True)
    chaleco(p)
    for s in S:
        for i in range(3):
            ovalo(p,(s*(.08+i*.017),.102-i*.018,.06+i*.004),(.016,.022,.009),'#b1a48f',FIJO,pierna,67,.004)


def bolsa_mano(p,zapatos=False):
    def agarre(q):
        return g.clase(2),1,1,1
    cordon(p,[(.323,-.07,.643),(.272,.018,.822),(.321,.146,.643)],.012,'#5e4134',FIJO,agarre,171)
    caja_redonda(p,(.333,.036,.526),(.075,.16,.147),'#794137' if zapatos else '#cfad72',FIJO,agarre,431,.009)
    if zapatos:
        for s in S:
            ovalo(p,(.337,.032+s*.071,.668),(.039,.046,.103),INK,FIJO,agarre,155)
            cordon(p,[(.344,.032+s*.071,.71),(.406,.038+s*.071,.741)],.009,INK,FIJO,agarre)
    else:
        for i in range(3):
            ovalo(p,(.331,.093-i*.055,.667),(.055,.039,.061),'#66833c',FIJO,agarre)


def ejecutiva(p):
    retrato(p,True,'largo',.18,1.044,(.978,-.069,.002,-.002,.12,.006,.94,.007))
    g.manos(p,.84)
    piernas(p,.906,False,True)
    chaqueta(p,1.03,True,.963,arruga=.44)
    for s in S:
        cordon(p,[(s*.068,.026,1.452),(s*.091,.114,1.329),(.015,.134,1.112)],.019,'#adaaa6',ARRIBA)
    g.bufanda(p)
    bolsa_mano(p,True)


def domiciliario(p):
    retrato(p,False,'calvo',.092,1.21,(1.131,-.041,.006,.002,.181,-.01,.779,.027),.22)
    g.manos(p,.89)
    piernas(p,.926,True)
    chaqueta(p,1.136,mangas=1.18,arruga=1.28)
    g.capota(p)
    casco(p,True)
    caja_redonda(p,(0,-.314,1.185),(.229,.186,.255),W,EXTRA,n=570,v=.011)
    caja_redonda(p,(0,-.311,1.408),(.24,.196,.06),'#e2d7c4',EXTRA,n=311,v=.01)
    for s in S:
        cordon(p,[(s*.131,-.185,1.396),(s*.128,.015,1.452),(s*.125,.103,1.353),
                  (s*.122,.116,1.144),(s*.176,-.14,1.038)],.023,INK,n=246)
        cordon(p,[(s*.212,-.496,.999),(s*.211,-.496,1.369)],.011,'#d2cead')
    caja_redonda(p,(0,-.503,1.174),(.219,.011,.024),'#ecdfab')


GENTE.extend([colegial,obrero,ejecutiva,domiciliario])

def reciclador(p):
    retrato(p,False,'calvo',.54,1.088,(.947,-.036,.009,.002,.15,.006,.887,.033),.73)
    piernas(p,.994,True)
    gorra(p,EXTRA)
    chaqueta(p,1.04,mangas=1.214,borde=.962,arruga=1.33)
    g.capota(p,EXTRA)
    for s in S:
        def guante(q):
            a=(.251*s,.027,.952)
            b=(.269*s,.034,.829)
            return junta(cono(q,a,b,.047,.041),elipse(q,(.265*s,.041,.837),(.032,.047,.096)),.017)
        forma(p,guante,(s*.257,.036,.873),(.065,.074,.136),'#c69b67',FIJO,brazo,.006,385)
        cordon(p,[(s*.252,.048,.883),(s*.242,.082,.827)],.019,'#775133',FIJO,brazo)
        cordon(p,[(s*.106,.082,1.379),(s*.114,.115,1.217),(s*.154,.082,.999)],.027,'#d5c395',EXTRA)
    caja_redonda(p,(0,-.142,1.139),(.156,.031,.159),'#a3ad95',ARRIBA,n=312)
    caja_redonda(p,(0,.15,1.051),(.121,.034,.073),'#9ea49c',ARRIBA,n=255)


def abuela(p):
    retrato(p,True,'mono',1.34,1.114,(.996,.067,-.004,.001,-.236,.01,.827,.069))
    g.manos(p,.81)
    falda_lana(p)
    chaqueta(p,1.159,True,1.055,arruga=1.28)
    for s in S:
        cordon(p,[(s*.058,.046,1.458),(s*.081,.139,1.318),(s*.029,.151,1.163)],.016,
               '#d5b8a5',ARRIBA,n=151)
        for i in range(5):
            x=s*(.026+.029*i)
            cordon(p,[(x,.151-.011*i,.885),(x,.139-.011*i,1.04)],.005,'#efd2c0',ARRIBA,n=66)
    for z in (1.148,1.054,.956):
        ovalo(p,(0,.142,z),(.012,.011,.012),'#cc9b5f',n=71,v=.003)
    bolsa_mano(p)


def rapera(p):
    retrato(p,True,'rizado',0,1.143,(1.06,-.053,.002,.004,-.13,-.008,.874,.019))
    g.manos(p,.91)
    piernas(p,1.069,False,True)
    chaqueta(p,1.238,True,1.407,arruga=1.354,n=2630)
    g.capota(p,ARRIBA)
    for s in S:
        for j in range(3):
            linea=[(s*(.07+j*.012+.009*np.sin(k*1.9)),.009+.041*j+.003*np.cos(k*2.5),1.664-.027*k)
                   for k in range(12+j)]
            cordon(p,linea,.0146,W,PELO,cabeza,291)
            ovalo(p,linea[-1],(.014,.013,.021),'#bd9e4d',FIJO,cabeza,68)
        ovalo(p,(s*.105,-.005,1.623),(.043,.053,.064),INK,FIJO,cabeza,277)
        ovalo(p,(s*.135,-.005,1.623),(.021,.036,.046),W,EXTRA,cabeza,185)
    cordon(p,[(-.112,0,1.64),(-.101,-.01,1.73),(-.053,0,1.786),(.032,0,1.791),
              (.099,0,1.743),(.111,0,1.637)],.014,INK,FIJO,cabeza,333)


def roquero(p):
    retrato(p,False,'largo',.29,1.153,(.979,-.043,.01,-.001,.25,.009,.923,.024),.83)
    def barba(q):
        t=q.copy()
        t[...,0]=np.abs(t[...,0])
        return hilo(t,[(.054,.017,1.59),(.049,.052,1.55),(.026,.067,1.522),(0,.067,1.517)],
                    [.012,.019,.026,.03])+.0018*np.sin(t[...,0]*187)
    forma(p,barba,(0,.049,1.553),(.083,.072,.086),W,PELO,cabeza,.005,692,LISO)
    g.bigote(p)
    g.manos(p,.95)
    piernas(p,.867,True)
    chaqueta(p,1.065,mangas=1.067,arruga=.68)
    for s in S:
        cordon(p,[(s*.07,.076,1.426),(s*.113,.121,1.307),(-.018,.14,1.115)],
               .022,'#949bad',ARRIBA)
        for j in (0,1,2):
            ovalo(p,(s*.133,.071+j*.004,1.361-.019*j),(.007,.008,.007),'#ababa9',n=63,v=.003)
        caja_redonda(p,(s*.107,.028,.154),(.05,.043,.02),INK,h=pierna)


def manga_corta(p,ancho,puño):
    chaqueta(p,ancho,mangas=1.01,borde=puño,arruga=.88)
    for s in S:
        def antebrazo(q):
            return hilo(q,[(.246*s,.017,puño+.009),(.25*s,.021,1.075),(.26*s,.028,.893)],[.038,.042,.027])
        forma(p,antebrazo,(s*.246,.019,1.055),(.063,.069,.185),W,PIEL,brazo,.007,343)
    g.manos(p,.868)


def hincha(p):
    retrato(p,False,'corto',.349,.98,(1.077,.071,.004,.0036,.045,-.003,.853,-.009),.455)
    piernas(p,1.077,False,True)
    manga_corta(p,1.228,1.19)
    g.cuello(p,'redondo',FIJO,CREAM,meta=190)
    for s in S:
        cordon(p,[(s*.065,.004,1.465),(s*.054,.097,1.412),(0,.133,1.357)],.009,CREAM)
        cordon(p,[(s*.19,-.028,1.434),(s*.228,-.024,1.363),(s*.258,-.014,1.285)],.011,CREAM,FIJO,brazo)
        ovalo(p,(.251*s,.018,1.206),(.056,.057,.024),CREAM,FIJO,brazo)


def deportista(p):
    retrato(p,True,'mono',.105,.972,(1.012,-.067,.007,-.002,.168,.001,.914,.016))
    piernas(p,.799,False,True)
    g.manos(p,.782)
    chaqueta(p,.946,True,.917,arruga=.513,k=EXTRA)
    g.cuello(p,'parado',ARRIBA,meta=190)
    for s in S:
        cordon(p,[(s*.084,-.042,1.433),(s*.09,.084,1.385),(s*.075,.135,1.269),
                  (s*.103,.093,1.057)],.014,W,ARRIBA)
        cordon(p,[(s*.15,.008,.839),(s*.15,.013,.51),(s*.141,-.009,.193)],.009,W,ARRIBA,pierna)
        ovalo(p,(s*.257,.018,.94),(.048,.044,.039),W,ARRIBA,brazo)
    caja_redonda(p,(0,.117,1.002),(.147,.046,.059),INK,n=231)
    cordon(p,[(-.078,.064,1.684),(0,.092,1.69),(.078,.064,1.684)],.015,W,ARRIBA,cabeza)


def madre(p):
    retrato(p,True,'rizado',.28,1.23,(1.068,-.026,-.001,.0037,-.079,-.009,.83,-.01))
    g.manos(p,.833)
    piernas(p)
    chaqueta(p,1.065,True,1.06)
    g.cuello(p,'redondo',meta=190)
    ovalo(p,(0,.202,1.129),(.145,.094,.198),W,EXTRA,tronco,454)
    for s in S:
        cordon(p,[(s*.098,-.118,1.273),(s*.131,.006,1.435),(s*.124,.152,1.276),
                  (s*.092,.251,1.144)],.03,'#c6c2b3',EXTRA,n=275)
        cordon(p,[(s*.1,.19,1.093),(s*.164,.163,1.112),(s*.172,.121,1.005)],.042,
               '#dfb691',FIJO,n=233)
        ovalo(p,(s*.171,.147,.999),(.039,.06,.039),CREAM)
    ovalo(p,(.012,.188,1.339),(.079,.079,.087),W,PIEL,tronco,462)
    ovalo(p,(.017,.179,1.397),(.091,.087,.061),'#dca775',n=293)
    ovalo(p,(.032,.178,1.458),(.024,.026,.027),CREAM)
    ovalo(p,(.012,.259,1.336),(.013,.016,.011),'#ffb39a',PIEL,n=82,v=.004)
    for s in S:
        x=.012+s*.029
        cordon(p,[(x-.01,.259,1.353),(x,.263,1.35),(x+.01,.257,1.353)],.003,INK,n=66)


def campesino(p):
    retrato(p,False,'calvo',1.094,1.137,(1.02,.023,.004,-.0026,-.18,.009,.845,.046),.31)
    g.bigote(p)
    g.sombrero(p)
    g.manos(p)
    piernas(p,1.015,True)
    chaqueta(p,1.007,mangas=.971,n=1550)
    def ruana(q):
        x,y,z=(q[...,j] for j in range(3))
        a=np.arctan2(x,y)
        d=torre(q,[(.746,.364,.209,0),(.99,.328,.205,0),(1.242,.302,.195,0),
                   (1.38,.252,.136,0),(1.465,.147,.091,0),(1.487,.062,.071,0)])
        d+=.014*paso(1.467,.895,z)*np.sin(a*10+z*5.4)
        borde=.795+.239*np.abs(np.sin(a))**3
        return np.maximum(np.maximum(d,-d-.025),borde-z)
    def orla(q,t):
        a=np.arctan2(q[:,0],q[:,1])
        z=q[:,2]-.239*np.abs(np.sin(a))**3
        return t*np.where((np.abs(z-.871)<.022)|(np.abs(z-.929)<.011),.271,1)[:,None]
    def lana(q):
        return g.clase(2),np.clip(q[:,0]/.179,-1,1),.31*paso(.128,.33,np.abs(q[:,0])),0
    for j in range(2):
        borde=[]
        for a in np.linspace(-1.21,1.21,17):
            z=.859+.064*j+.228*abs(np.sin(a))**3
            d=.011*np.sin(10*a+z*5.4)
            borde.append(((.355-.1*(z-.79)-1.47*d)*np.sin(a),(.212-d)*np.cos(a),z))
        cordon(p,borde,.011 if j==0 else .006,'#d0b38b',FIJO,lana,206)
    forma(p,ruana,(0,0,1.137),(.404,.262,.381),W,EXTRA,lana,.011,2460,TELA,orla)
    for s in S:
        cordon(p,[(.101*s,-.014,.105),(.097*s,-.012,.281)],.07,'#29312a',FIJO,pierna,256)
        ovalo(p,(.097*s,-.014,.312),(.075,.074,.022),'#535338',FIJO,pierna)


GENTE.extend([reciclador,abuela,rapera,roquero,hincha,deportista,madre,campesino])
