# The first red guard, whole figure, in smooth carved wood: approved head and beard, round hands, no fingers. Millimetres, y up, facing +z.
import sys
sys.argv=['x']
from fine import *
def lv(prof,a,b,k=48,c=0.): return loft([poly_(a*q,b*q,b*q,k,y,.5,c) for y,q in prof],False)
def rnd(y0,y1,a,b,r=.5,k=48,c=0.,bul=0.): # soft-edged ring
    P=[(y0+r*(1-np.cos(t)),1-r*(1-np.sin(t))/a) for t in np.linspace(0,np.pi/2,4)];Q=[(y1-r*(1-np.cos(t)),1-r*(1-np.sin(t))/a) for t in np.linspace(np.pi/2,0,4)]
    return lv(P+([((y0+y1)/2,1+bul/a)] if bul else [])+Q,a,b,k,c)
def ball(p,r,n=32): return m3.Manifold.sphere(r,n).translate(tuple(map(float,p)))
def blob(fn,lo_,hi_,tris,h=.17,soft=.8):
    lo_=np.array(lo_,float);N=np.ceil((np.array(hi_)-lo_)/h).astype(int);x,y,z=np.meshgrid(*[lo_[i]+np.arange(N[i])*h for i in range(3)],indexing='ij');f=gaussian_filter(np.clip(fn(x,y,z),-1,1).astype(np.float32),soft)
    f=np.pad(f,1,constant_values=1.);V,F,_,_=marching_cubes(f,0);V=((V-1)*h+lo_).astype(np.float32);F=F.astype(np.int32)
    for t,a in((tris*3,5),(tris,6)):
        if len(F)>t: V,F=fs.simplify(V,F,target_count=int(t),agg=a)
    m=trimesh.Trimesh(V,F,process=True);m=max(m.split(only_watertight=False),key=lambda q:len(q.faces))
    if m.volume<0: m.invert()
    return m
def cap(x,y,z,A,B,ra,rb): # limb that tapers from ra to rb
    A,B=np.array(A,float),np.array(B,float);d=B-A;t=np.clip(((x-A[0])*d[0]+(y-A[1])*d[1]+(z-A[2])*d[2])/(d@d),0,1);return np.sqrt((x-A[0]-t*d[0])**2+(y-A[1]-t*d[1])**2+(z-A[2]-t*d[2])**2)-(ra+(rb-ra)*t)
def limb(A,B,ra,rb,k=20,n_=9):
    d=(B-A)/np.linalg.norm(B-A);u=np.cross(d,[0,1,0]);u/=np.linalg.norm(u);w=np.cross(d,u);return loft([np.array([A+(B-A)*q+(u*np.sin(t)+w*np.cos(t))*(ra+(rb-ra)*q) for t in np.arange(k)/k*2*np.pi]) for q in np.linspace(0,1,n_)],False)
def arm(sh,el,ha,s):
    v=np.array(ha,float)-el;v/=np.linalg.norm(v);cu=np.array(el)+v*2.3
    def sl(x,y,z):
        f=smin(cap(x,y,z,sh,el,3.05,2.45),cap(x,y,z,el,cu,2.45,2.55),1.6);return np.maximum(f,(x-cu[0])*v[0]+(y-cu[1])*v[1]+(z-cu[2])*v[2]-.6)
    P=np.array([sh,el,ha]);return [(blob(sl,P.min(0)-4,P.max(0)+4,1500),'Paint'),(UN(limb(cu-v*.8,np.array(ha,float),1.6,1.5)),'Skin'),(UN(ball(ha,2.35)),'Skin')]
def full():
    o=[]
    sk=[(0,.955),(.35,.985),(.9,1.),(2.5,.978),(5,.925),(7.5,.858),(10,.775),(12,.70),(13.2,.655)];o.append((UN(lv(sk,10.2,9.7)),'Paint'))
    r=lambda y:10.2*np.interp(y,*zip(*sk))
    for i in range(10): # broad straps of the war skirt
        a=(i+.5)/10*2*np.pi;ex=np.array([np.cos(a),0,-np.sin(a)]);R=[]
        for y,w,e in((13.3,1.35,.55),(10.5,1.6,.85),(7.6,1.8,.95),(6.75,1.62,.9),(6.45,1.2,.72)):
            q=r(y)/10.2;c=np.array([10.2*q*np.sin(a),y,9.7*q*np.cos(a)]);nn=np.array([np.sin(a),.32,np.cos(a)]);nn/=np.linalg.norm(nn);b_=.32;R.append(np.array([c+ex*x+nn*z for x,z in((-w,-.9),(w,-.9),(w,e-b_),(w-b_,e),(0,e+.12),(-w+b_,e),(-w,e-b_))]))
        o.append((UN(loft(R,False)),'Gold'))
    o.append((UN(rnd(12.5,15.2,7.75,7.15,.8,bul=.12)),'Oxblood'))
    # breastplate: one smooth barrel that rolls in at the shoulders
    t=[(14.2,.87),(15.6,.90),(17.4,.955),(19.2,1.),(20.8,1.),(22.2,.955),(23.3,.86),(24.1,.735),(24.6,.60)];o.append((UN(lv(t,7.7,6.2)),'Gold'))
    o.append((UN(rnd(23.7,25.9,6.35,6.2,1.05,c=-.2)),'Paint'))
    ha=(11.3,16.6,6.2);hs=(-7.7,13.8,6.3);o+=arm((7.5,20.9,-.4),(11.4,15.5,-.6),ha,1);o+=arm((-7.5,20.9,-.4),(-11.2,15.4,.2),hs,-1)
    # spear
    x,_,z=ha;pole=lambda P,k=16:loft([np.array([[x+r_*np.sin(t),y,z+r_*np.cos(t)] for t in np.arange(k)/k*2*np.pi]) for y,r_ in P],False)
    o.append((UN(pole([(.3,.62),(.6,.85),(47.3,.85),(47.6,.7)])),'Ash'));o.append((UN(pole([(46.2,.95),(46.5,1.25),(47.8,1.25),(48.1,1.)])),'Bronze'))
    hd=lambda P:loft([np.array([[x+a*s,y,z+b*c] for s,c in((0,1),(1,0),(0,-1),(-1,0))]) for y,a,b in P],False);o.append((UN(hd([(47.6,.75,.6),(50.0,2.5,1.15),(50.8,2.45,1.15),(57.4,.14,.12)])),'Bronzed'))
    # shield: a shallow dish that faces a little to his right
    f=np.array([-.36,.10,1.]);f/=np.linalg.norm(f);u=np.cross([0,1,0],f);u/=np.linalg.norm(u);w=np.cross(f,u);c=np.array([-7.9,13.6,8.9])
    disc=lambda P,k=52:UN(loft([np.array([c+f*h+(u*np.sin(t)+w*np.cos(t))*r_ for t in np.arange(k)/k*2*np.pi]) for h,r_ in P],False))
    o.append((disc([(-.5,7.0),(.55,7.35),(1.0,6.4),(1.45,5.0),(1.8,3.4),(1.95,1.5)]),'Paint'))
    o.append((disc([(-.85,7.3),(-.6,7.85),(-.1,8.15),(.45,8.1),(.85,7.75),(.95,7.25),(.7,6.8),(-.3,6.7)]),'Gold'))
    o.append((disc([(1.2,2.5),(1.75,2.45),(2.5,2.15),(3.15,1.5),(3.45,.6)],28),'Bronze'))
    # tall pointed helmet with a red band
    h=[(-.4,1),(1.2,1.),(3.2,.945),(5.4,.835),(7.6,.69),(9.8,.53),(12.0,.37),(14.0,.235),(15.6,.135),(16.5,.075),(16.8,.03)]
    o.append((HD(turn(h,10.1,10.75)),'Gold'));o.append((HD(band(-2.0,1.75,11.35,12.25,.65)),'Paint'))
    return o
if __name__=='__main__':
    O=pickle.load(open('helm4.pkl','rb'));v=full();b=np.array([m.bounds for m,_ in v]);print('pieces',len(v),'tris',sum(len(m.faces) for m,_ in v),'closed',all(m.is_watertight for m,_ in v),b[:,0].min(0).round(1),b[:,1].max(0).round(1));O['full']=[(np.asarray(m.vertices),np.asarray(m.faces),t) for m,t in v];pickle.dump(O,open('helm4.pkl','wb'))
