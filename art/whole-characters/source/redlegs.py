# The red guard with legs: the same planted stance, shield, spear, scales, helmet and hair as whole.py, in a short tunic and boots.
from longhair import *
import whole as WW, gold as GG
def lower():
    o=[]
    for m,t in tunic()[:1]: o.append((m,'Paint'))
    t=(np.arange(80)+.5)/80*2*np.pi;fold=lambda y:1+.050*np.clip((13-y)/5.4,0,1)**1.1*np.cos(9*t+.5);S=lambda y,e:np.c_[(7.7*tq(y)*fold(y)+e)*np.sin(t),np.full(80,y),(6.6*tq(y)*fold(y)+e)*np.cos(t)]
    o.append((UN(loft([S(7.1,0),S(7.15,.30),S(7.4,.46),S(8.1,.42),S(8.35,.24),S(8.4,-.4)],False)),'Hide')) # a narrow leather hem
    for i in range(9): # the broad leather straps, hanging from the belt over the tunic
        a=(i+.5)/9*2*np.pi;ex=np.array([np.cos(a),0,-np.sin(a)]);R=[]
        for y,w,e in((13.3,1.35,.75),(11.6,1.55,.95),(9.9,1.68,1.0),(9.25,1.5,.95),(9.0,1.1,.78)):
            q=float(tq(y));c=np.array([7.7*q*np.sin(a),y,6.6*q*np.cos(a)]);nn=np.array([np.sin(a),.25,np.cos(a)]);nn/=np.linalg.norm(nn);b=.32;R.append(np.array([c+ex*x+nn*z for x,z in((-w,-.9),(w,-.9),(w,e-b),(w-b,e),(0,e+.12),(-w+b,e),(-w,e-b))]))
        o.append((UN(loft(R,False)),'Hide'))
    return o
def redlegs():
    WW.RG=np.random.default_rng(7);h1=WW.headset;head=swap(h1(False),'HairCut');WW.RG=np.random.default_rng(7)
    b=WW.body();o=lower()+b[11:] # body(): the long skirt and its ten straps come first; belt, scales, collar and neck stay
    ha=(9.9,16.6,6.7);hs=(-8.0,14.5,6.2);o+=arm((7.5,20.9,-.4),(10.9,15.5,-.2),ha,1);o+=arm((-7.5,20.9,-.4),(-11.0,15.6,.2),hs,-1);sp=WW.spear(ha[0],ha[2])
    for m,t in sp: m=m.copy();m.vertices=np.array(m.vertices)+[0,3.4,0];o.append((m,t)) # held clear of the ground
    f=np.array([-.36,.10,1.]);f/=np.linalg.norm(f);o+=WW.shield(np.array([-8.8,15.3,9.1]),f)
    o+=leg(-3.8,2.7,0,(-4.0,7.0,3.1),-.18)+leg(4.0,-1.9,0,(4.2,7.0,-.9),.24)+seat(head,.76,24.0,26.9,.3);R=[]
    for m,t in o: m=m.copy();m.vertices=np.array(m.vertices)+[0,UPB,0];R.append((m,t))
    return R+base()
if __name__=='__main__':
    O=pickle.load(open('helm4.pkl','rb'));FIX=dict(Bronze='Aged',Aged='BronzeArm',AgedCut='BronzeArmCut');v=[(m,FIX.get(t,t)) for m,t in redlegs()];b=np.array([m.bounds for m,_ in v])
    print('pieces',len(v),'tris',sum(len(m.faces) for m,_ in v),'open:',[t for m,t in v if not m.is_watertight],b[:,0].min(0).round(1),b[:,1].max(0).round(1));O['wholeB3']=[(np.asarray(m.vertices),np.asarray(m.faces),t) for m,t in v];pickle.dump(O,open('helm4.pkl','wb'))
