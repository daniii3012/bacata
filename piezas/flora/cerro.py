"""Agujas y palmas, con la misma salida de normales que las copas de avenida."""
from ramas import *

def conifer(p,h,w,pal,wood,kind):
    b=Leaves(p)
    pine=kind=='pine'
    stem=bark(p,Vector(),.98*h,w*.089 if pine else .167,wood,vec(.711,.27))
    if pine:
        for i in range(6):
            a=i*2.399
            q=stem(.131+i*.031)
            p.tubo(M,[q,q+vec(a,w*.316,-.56),q+vec(a,w*.508,-.411)],
                   [.093,.054,.011],5,color=wood[2])
    for j in range(12):
        t=j/11
        z=(.345+.631*t) if pine else (.049+.926*t)
        size=w*(.172+.822*(1-t)**.861 if pine else .367+.629*(1-t)**.415)
        center=stem(z)
        for k in range(5 if b.far else 8):
            a=2*pi*k/(5 if b.far else 8)+j*2.399
            q=center+vec(a,size*b.r.uniform(.708,1.191),(-.684 if pine else .942)*(1-.62*t))
            n=(vec(a)+UP*.367).normalized()
            if b.far:
                root=center+UP*(-.617 if not pine else .822)
                mid=vec(a,size*.733,-.352)+center
                b.add([root,mid+vec(a+pi/2,.626*size),q,mid-vec(a+pi/2,.626*size),center-UP*.873],n,pal[k%2])
            else:
                b.twig(center,q,center-UP*.182,pal,.092 if pine else -.078,.237 if pine else .375)
                if k%2==0:
                    b.twig(center.lerp(q,.482),q+UP*.71,center,pal,-.163,.275)
    b.finish()
    fit(p,h)


def palm(p,h,w,pal,wood,kind):
    b=Leaves(p)
    wax=kind=='wax'
    for j in range(1 if wax else 3):
        a=j*2.399
        size=w if wax else w*(1-j*.114)
        head=vec(a,.427 if wax else .637,(h-1.062) if wax else h*(.758-j*.167))
        start=vec(a,.013,-.4)
        path=[start,vec(a,.012,.023),head*.652,head]
        p.tubo(L,path,[.21,.194,.143,.126] if wax else [.146,.123,.105,.078],16,color=wood[j])
        if not b.far:
            for k in range(1,32 if wax else 9):
                q=head*k/(33 if wax else 9)
                rad=(.188-k*.00135) if wax else (.128-k*.005)
                p.torno(M,q,[(rad,0),(rad+.01,.031),(rad,.052)],12,color=wood[1])
        for k in range(14 if wax else (15 if b.far else 43)):
            a=2.399*k
            t=k/(14 if wax else 43)
            n=vec(a,.763,.637)
            if wax:
                end=head+vec(a,size*(.524+t*.479),1.331-3.291*t)
                mid=head.lerp(end,.511)+UP*(1.311-.38*t)
                def arch(u):
                    return head.lerp(mid,u).lerp(mid.lerp(end,u),u)
                if not b.far:
                    p.tubo(M,[arch(i/4) for i in range(5)],[.043,.033,.025,.016,.008],5,color=wood[1])
                for i in range(4 if b.far else 13):
                    den=4 if b.far else 13
                    u=i/den
                    pt=arch(u)
                    length=.316+.351*sin(pi*u)
                    for side in S:
                        delta=vec(a+side*1.119,length,-.331)
                        b.blade(pt,pt+delta,.256 if b.far else .094,n,pal[i%2])
            else:
                v=vec(a,size*(.62+.32*sin(pi*t)),1.58-2.61*t if not b.far else 1.57-.166*k)
                b.blade(head,head+v,.23 if b.far else .101,n,pal[k%3],.179)
    b.finish()
    fit(p,h)
