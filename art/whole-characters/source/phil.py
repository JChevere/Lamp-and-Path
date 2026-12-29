# The Philistine army of the green archer: red (planted, round shield and spear), gold (mid-stride, sword raised, cape) and violet (hand over his brow, torch).
# The stances are those of the first Philistines; head, ribs, tunic, belt and boots are the archer's (archerw.py). Millimetres, y up, facing +z.
from archerw import *
import archerw as A
def trunk(lean=0):
    o=tun()+ribs()
    o.append((UN(rnd(12.2,14.9,8.1,7.1,.75,bul=.12)),'Hide'));o.append((flats((0,13.55,7.5),(1.6,1.6,.9),30,4),'AgedCut'))
    o.append((UN(lv([(22.3,1.03),(22.9,1.0),(23.9,.84),(24.7,.66)],7.6,6.6)),'Hide'));o.append((UN(rnd(24.0,25.9,5.3,5.0,.8)),'Hide'));o.append((UN(lv([(23,1),(32,.96)],4.5,4.5,32)),'Skin'));return o
def head(): return seat(headA(),.76,24.0,26.9,.3)
def lift(o,d=0.):
    R=[]
    for m,t in o: m=m.copy();V=np.array(m.vertices);V[:,2]+=np.clip(V[:,1]-9,0,None)*d;V[:,1]+=UPB;m.vertices=V;R.append((m,t))
    return R
def roundshield(c,f,R=9.4):
    c=np.array(c,float);f=np.array(f,float);f/=np.linalg.norm(f);u=np.cross([0,1,0],f);u/=np.linalg.norm(u);w=np.cross(f,u)
    o=[(UN(disc_(c,f,[(-.9,R-.6),(-.2,R-.2),(.05,R-.2)],64)),'Hide'),(UN(disc_(c,f,[(-.1,R-.15),(.55,R-.4),(1.05,R*.80),(1.5,R*.55),(1.75,R*.28)],64)),'Paint'),(ringat(c+f*.15,f,R-.05,.85),'Aged')]
    o.append((UN(disc_(c,f,[(1.2,3.0),(1.95,2.9),(2.3,2.3)],32)),'Aged'));o.append((flats(tuple(c+f*2.6),(1.75,1.75,1.75),34,6),'AgedCut'))
    for i in range(7): a=i/7*2*np.pi;o.append((flats(tuple(c+(u*np.sin(a)+w*np.cos(a))*R*.70+f*1.25),(.88,.88,.88),24,i+2),'Cream'))
    return o
def red_():
    WW=__import__('whole');WW.RG=np.random.default_rng(7);o=trunk();ha=(12.0,17.2,7.6);hs=(-8.0,14.2,6.6)
    o+=arm((7.4,20.9,-.2),(11.6,15.6,1.2),ha,1)+arm((-7.4,20.9,-.2),(-11.2,15.5,1.4),hs,-1);WW.RG=np.random.default_rng(7)
    for m,t in WW.spear(ha[0],ha[2]): m=m.copy();m.vertices=np.array(m.vertices)+[0,3.4,0];o.append((m,t))
    o+=roundshield((-8.6,14.6,9.6),(-.30,.08,1.));o+=leg(-3.6,1.9,0,(-3.7,7.0,2.3),-.18)+leg(3.7,-1.5,0,(3.9,7.0,-.5),.22)+head();return lift(o)+base()
def gold_():
    o=trunk();hs=np.array([12.0,21.6,9.4]);o+=arm((7.4,20.9,-.2),(12.3,17.4,3.0),hs,1)+arm((-7.4,20.9,-.2),(-11.6,15.6,-1.8),(-12.0,11.4,3.4),-1)
    o+=[(m,t) for m,t in kingsword(tuple(hs),(.10,.86,.50),.0182)];o.append((mantle(.02,.93,26,sweep=7.2,behind=True),'Paint'))
    for s in(1,-1): o.append((flats((s*6.5,22.9,-4.1),(1.45,1.45,1.45),28,4),'AgedCut'))
    return lift(o+head(),.04)+lift(leg(3.7,4.6,0,(3.4,6.8,4.0),.12)+leg(-3.7,-4.9,24,(-3.9,7.2,.2),-.10))+base()
TX,TZ=12.2,9.2
def violet_():
    o=trunk();hi=np.array([-8.9,35.6,9.8]);hl=np.array([TX,17.2,TZ]);a=arm((-7.4,21.2,-.2),(-13.4,27.2,3.4),hi,-1);o+=a[:2];o.append((UN(m3.Manifold.sphere(1.,36).scale((3.3,1.5,2.4)).rotate((14,-22,14)).translate(tuple(hi+[.9,.35,.2]))),'Skin'))
    o+=arm((7.4,20.9,-.2),(11.6,15.5,1.8),hl,1);o.append((whittle([(TX,6.4,TZ),(TX,12,TZ),(TX,18,TZ),(TX,25.2,TZ)],lambda q:.95+.25*q,8,12,.06),'PoleCut'))
    cup=lambda P:UN(loft([np.c_[TX+r*np.sin(t),np.full(28,y),TZ+r*np.cos(t)] for y,r in P for t in[(np.arange(28)+.5)/28*2*np.pi]],False));o.append((cup([(24.0,1.45),(24.4,1.75),(26.6,2.6),(27.3,2.75),(27.5,2.5),(27.45,1.0)]),'Aged'));o.append((cup([(24.9,2.05),(25.2,2.3),(25.7,2.45),(26.0,2.4)]),'Aged'))
    fl=cup([(27.2,1.3),(27.9,1.95),(28.9,2.15),(30.2,1.75),(31.6,1.0),(32.9,.4),(33.6,.08)]);o.append((fl,'Flame'))
    o+=leg(-3.6,1.9,0,(-3.7,7.0,2.3),-.18)+leg(3.7,-1.5,0,(3.9,7.0,-.5),.22)+head();return [(m,dict(Cream='Lilac',Skin='SkinV',SkinCut='SkinVCut',HairCut='BrowCut').get(t,t)) for m,t in lift(o)+base()]
if __name__=='__main__':
    O=pickle.load(open('helm4.pkl','rb'))
    for n,f in(('wholeX',red_),('wholeY',gold_),('wholeZ',violet_)):
        v=[(m,FIX.get(t,t)) for m,t in f()];b=np.array([m.bounds for m,_ in v]);print(n,'pieces',len(v),'tris',sum(len(m.faces) for m,_ in v),'open:',[t for m,t in v if not m.is_watertight],b[:,0].min(0).round(1),b[:,1].max(0).round(1));O[n]=[(np.asarray(m.vertices),np.asarray(m.faces),t) for m,t in v]
    pickle.dump(O,open('helm4.pkl','wb'))
