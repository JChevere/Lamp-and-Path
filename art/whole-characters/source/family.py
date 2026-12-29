# Saul's standing guards share one body: stand, legs, tunic, straps, belt, coat of scales, neck, face and hair. Each adds only what is his own.
#   red: helmet, full beard, arms, spear and round shield.   violet: turban, moustache and short beard, the arm over his brow, the arm with the lamp.
# The body is painted with a blank team colour; the game puts in red or violet (pack.py, saulbody.js). Millimetres, y up, facing +z.
from redlegs import *
from david import FIX
import violet as VV
def up(o): R=[];[(lambda m:(setattr(m,'vertices',np.array(m.vertices)+[0,UPB,0]),R.append((m,t))))(m.copy()) for m,t in o];return R
def headparts():
    WW.RG=np.random.default_rng(7);h=swap(WW.headset(False),'HairCut');beard=[q for q in h if q[1]=='HairCut' and q[0].bounds[0][1]<22.5 and q[0].bounds[1][2]>9 and np.ptp(q[0].bounds[:,0])>12]
    helm=[q for q in h if q[1] in('Aged','Paint')];rest=[q for q in h if q[0] not in [x[0] for x in beard+helm]];assert len(beard)==1,len(beard);return rest,beard,helm
def shared():
    rest,_,_=headparts();WW.RG=np.random.default_rng(7);b=WW.body();o=lower()+b[11:]+leg(-3.8,2.7,0,(-4.0,7.0,3.1),-.18)+leg(4.0,-1.9,0,(4.2,7.0,-.9),.24)+seat(rest,.76,24.0,26.9,.3);return up(o)+base()
def red_own():
    _,beard,helm=headparts();ha=(9.9,16.6,6.7);hs=(-8.0,14.5,6.2);o=arm((7.5,20.9,-.4),(10.9,15.5,-.2),ha,1)+arm((-7.5,20.9,-.4),(-11.0,15.6,.2),hs,-1);WW.RG=np.random.default_rng(7);WW.body();sp=WW.spear(ha[0],ha[2])
    for m,t in sp: m=m.copy();m.vertices=np.array(m.vertices)+[0,3.4,0];o.append((m,t))
    f=np.array([-.36,.10,1.]);f/=np.linalg.norm(f);o+=WW.shield(np.array([-8.8,15.3,9.1]),f);return up(o+seat(beard+helm,.76,24.0,26.9,.3))
def whiskers(): # a broad moustache that hangs past the corners, and a short pointed beard on the chin; the cheeks stay bare
    o=[]
    for s in(1,-1): o.append(UN(H_([(s*x,y,z) for x,y,z in((0,32.2,9.2),(0,32.0,11.0),(0,29.7,11.2),(2.8,32.0,10.7),(2.9,29.3,11.1),(5.2,30.4,9.5),(4.9,28.0,10.0),(6.4,28.2,8.2),(6.0,25.6,8.6),(4.9,26.0,8.8),(0,30.0,7.5),(5.2,29.0,6.5),(5.0,27.0,6.8))])))
    o.append(UN(mirh([(0,28.6,9.4),(2.7,28.4,9.0),(3.6,27.6,7.0),(3.0,26.0,4.6),(0,27.6,10.6),(2.2,25.6,10.0),(1.0,20.4,10.3),(0,20.0,10.6),(1.6,22.6,7.4)])));return o
def violet_own():
    hi=np.array([-8.6,36.3,9.6]);hl=np.array([11.6,17.4,8.0]);a=arm((-7.4,21.2,-.2),(-13.4,27.6,3.4),hi,-1);o=a[:2];o.append((UN(m3.Manifold.sphere(1.,36).scale((3.3,1.5,2.4)).rotate((14,-22,14)).translate(tuple(hi+[.9,.35,.2]))),'Skin'))
    o+=arm((7.4,20.9,-.2),(11.2,15.6,1.2),hl,1)+VV.lamp_(hl+[0,2.1,.3])+seat([(m,'BrowCut') for m in whiskers()]+VV.turban(),.76,24.0,26.9,.3)
    return [(m,dict(Skin='SkinV',SkinCut='SkinVCut').get(t,t)) for m,t in up(o)]
if __name__=='__main__':
    O=pickle.load(open('helm4.pkl','rb'));P={}
    for n,f in(('wholeSB',shared),('wholeSR',red_own),('wholeSV',violet_own)):
        P[n]=[(m,FIX.get(t,t)) for m,t in f()];O[n]=[(np.asarray(m.vertices),np.asarray(m.faces),t) for m,t in P[n]];print(n,'pieces',len(P[n]),'tris',sum(len(m.faces) for m,_ in P[n]),'open:',[t for m,t in P[n] if not m.is_watertight])
    s=lambda k:sorted((len(F),round(float(np.abs(V).sum()),0)) for V,F,t in O[k]);A=sorted(s('wholeSB')+s('wholeSR'));B=s('wholeB3');print('same red as before:',len(A),len(B),A==B, [x for x in B if x not in A][:4])
    # preview figure, whole
    t2=dict(Skin='SkinV',SkinCut='SkinVCut',HairCut='BrowCut');O['wholeSVX']=[(V,F,t2.get(t,t)) for V,F,t in O['wholeSB']]+O['wholeSV'];pickle.dump(O,open('helm4.pkl','wb'))
