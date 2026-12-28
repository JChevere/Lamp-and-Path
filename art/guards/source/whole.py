# Whole-figure guard with his own head, beard and wooden base. Millimetres, y up, facing +z. The approved pawn head is not touched.
import sys
sys.argv=['x']
from full import *
import trimesh as TM
KIT='/home/claude/kit/art/soldier-kit/';UPB=2.7
def H_(P): P=np.array(P,float);return m3.Manifold.hull_points(P)
def mirh(P): P=np.array(P,float);return m3.Manifold.hull_points(np.r_[P,P*[-1,1,1]])
def prism(P,z0,z1): # flat outline seen from the front, cut straight back
    q=np.array(P,float);cs=m3.CrossSection([q]);cs=cs if cs.area()>0 else m3.CrossSection([q[::-1]]);return cs.extrude(z1-z0).translate((0,0,z0))
def flip(P): return [(-x,y) for x,y in P]
def headset(eyes=True):
    o=[]
    skull=mirh([(6.2,41,7.0),(6.6,36.5,8.0),(6.3,31,8.1),(3.4,26.5,7.2),(8.2,40,2.5),(8.4,35,3.0),(7.4,29,2.5),(7.9,38,-5.5),(7.2,31,-5.0),(5.0,43,-7.5),(4.8,31.5,-8.2),(4.5,45,2),(4,45,-4)])
    nose=mirh([(1.0,37.6,7.6),(.95,36.9,8.5),(1.55,32.3,10.9),(2.15,31.7,7.6),(1.75,31.6,10.3)])
    face=skull
    if eyes:
        E=[(2.35,35.95),(5.35,36.75),(5.0,35.75),(3.75,34.75)];cut=prism(E,7.0,12)+prism(flip(E),7.0,12);face=face-cut
        ink=(prism(E,5.5,7.35)+prism(flip(E),5.5,7.35));o.append((UN(ink),'Ink'))
    o.append((UN(face),'SkinCut'));o.append((UN(nose),'SkinCut'))
    for s in(1,-1): # brows: one clean frowning bar each
        B=np.array([(1.35,36.05),(6.35,37.25),(6.35,38.75),(1.35,37.45)]);R=[np.array([[s*x,y,z_] for x,y in (B if z_<8 else B.mean(0)+(B-B.mean(0))*[.96,.82])]) for z_ in(6.6,8.75,9.15)];o.append((UN(loft(R,False)),'HairCut'))
    # full beard: a broad moustache line, wide cheeks, and a blunt wedge at the bottom
    b=mirh([(0,32.15,9.5),(2.0,32.35,9.5),(5.4,33.0,9.25),(7.75,34.7,7.0),(8.95,36.6,3.4),(8.95,36.8,-1.2),(0,29.6,10.9),(3.6,29.4,10.6),(6.6,29.6,8.6),(8.7,29.6,5.0),(8.3,30.0,-1.0),(2.7,21.9,9.0),(4.7,23.4,5.2),(4.4,24.6,1.5),(0,21.7,9.3)])
    o.append((UN(b),'HairCut'))
    g=TM.load(KIT+'hair/swept-back-lower.glb',force='mesh',process=False);m=TM.Trimesh(g.vertices*1000,g.faces,process=False);m.merge_vertices(merge_tex=True,merge_norm=True);o.append((m,'Hair'))
    h=[(-.4,1),(1.2,1.),(3.2,.945),(5.4,.835),(7.6,.69),(9.8,.53),(12.0,.37),(14.0,.235),(15.6,.135),(16.5,.075),(16.8,.03)]
    o.append((UN(turn(h,10.1,10.75)),'Aged'));o.append((UN(band(-1.9,1.8,11.35,12.2,.65)),'Paint'));return o
def seat(o,k=.78,y0=24.0,y1=24.3,dz=.3): # bring the head to the size of the first guard
    R=[]
    for m,t in o: m=m.copy();v=np.array(m.vertices);v[:,1]=(v[:,1]-y0)*k+y1;v[:,0]*=k;v[:,2]=v[:,2]*k+dz;m.vertices=v;R.append((m,t))
    return R
def base(): # chocolate wood with a red wooden ring let into the top, and the pointer that shows where he looks
    d=lv([(0,.975),(.3,1.),(1.3,1.),(1.55,.985),(1.75,.955),(1.95,.95),(2.4,.95),(2.62,.94),(UPB,.92)],13.3,13.3,64)
    p=H_([(-3.1,0,11.2),(3.1,0,11.2),(-3.1,1.55,11.2),(3.1,1.55,11.2),(0,0,17.4),(0,1.1,17.2),(-.5,0,17.0),(.5,0,17.0)]);d=d+p
    r=lv([(UPB-.8,1),(UPB+.12,1),(UPB+.3,.985)],11.9,11.9,64)-lv([(0,1),(UPB+.12,1),(UPB+.4,1.02)],10.75,10.75,64)
    return [(UN(d-lv([(UPB-.7,1),(6,1)],11.9,11.9,64)+lv([(UPB-.9,1),(UPB,1)],10.75,10.75,64)),'Choc'),(UN(r),'Paint')]
def scales(t,rows=5,N0=14): # a few big overlapping bronze scales, each one a rounded tongue
    q=lambda y:np.interp(y,*zip(*t));o=[]
    P=lambda y,a,e:np.array([(7.7*q(y)+e)*np.sin(a),y,(6.2*q(y)+e)*np.cos(a)])
    for k in range(rows):
        y0=23.9-k*2.1
        for i in range(N0):
            a=(i+(k%2)/2)/N0*2*np.pi;R=[]
            for f,w,e in((0,.86,.16),(.45,1.,.42),(.68,.96,.58),(.86,.72,.66),(1.,.30,.66)):
                y=y0-3.0*f;h=w*np.pi/N0*.97;R.append(np.array([P(y,a-h,-.35),P(y,a-h,e-.16),P(y,a-h*.72,e),P(y,a,e+.10),P(y,a+h*.72,e),P(y,a+h,e-.16),P(y,a+h,-.35)]))
            o.append((UN(loft(R,False)),'Aged'))
    return o
RG=np.random.default_rng(7)
def gem(r,num=34,cut=.90): # a ball whittled into broad flat cuts
    m=m3.Manifold.cube((2*r,)*3,True);g=np.pi*(3-5**.5)
    for i in range(num):
        z=1-2*(i+.5)/num;a=i*g;q=np.sqrt(1-z*z);d=np.array([q*np.cos(a),z,q*np.sin(a)])+RG.normal(0,.05,3);d/=np.linalg.norm(d);m=m.trim_by_plane(tuple(-d),-r*(cut+RG.uniform(0,.05)))
    return m
def spear(x,z):
    R=[];K=8;ys=np.r_[1.2,np.arange(3.6,41.5,2.55),43.2]
    for n_,y in enumerate(ys): # whittled pole: every ring is turned half a step, so the knife cuts come out as long leaves
        a=(np.arange(K)+.5*(n_%2))/K*2*np.pi;q=1.12*(1+RG.uniform(-.075,.075,K));e=(0 if n_ in(0,len(ys)-1) else 1)*RG.uniform(-.35,.35,K);R.append(np.array([x+q*np.sin(a),y+e,z+q*np.cos(a)]).T)
    V=np.concatenate(R);F=[]
    for r_ in range(len(R)-1):
        for k in range(K):
            c=(k+1)%K;p,q_,u,w=r_*K+k,r_*K+c,(r_+1)*K+c,(r_+1)*K+k;F+=[(p,q_,w),(q_,u,w)] if r_%2==0 else [(p,q_,u),(p,u,w)]
    F+=[(0,b+1,b) for b in range(1,K-1)];t=(len(R)-1)*K;F+=[(t,t+b,t+b+1) for b in range(1,K-1)];M=MF(V,F);M=M if M.volume()>0 else MF(V,np.array(F)[:,::-1])
    knob=gem(1.0,30).scale((1.72,1.95,1.72)).translate((x,1.35,z)).trim_by_plane((0,1,0),-.25);o=[(UN(M),'PoleCut'),(UN(knob),'PoleCut')]
    P=lambda pr,k=24:loft([np.array([[x+r_*np.sin(t),y,z+r_*np.cos(t)] for t in np.arange(k)/k*2*np.pi]) for y,r_ in pr],False)
    o.append((UN(P([(42.2,1.36),(42.45,1.56),(44.7,1.46),(44.95,1.28)])),'Aged'))
    hd=[(44.6,.95,.85),(45.6,1.15,.95),(46.6,1.75,1.08),(47.5,2.4,1.16),(48.4,2.68,1.16),(49.4,2.6,1.1),(50.8,2.2,.96),(52.4,1.55,.76),(53.9,.8,.48),(54.9,.12,.1)]
    o.append((UN(loft([np.array([[x+a*s,y,z+b*c] for s,c in((0,1),(1,0),(0,-1),(-1,0))]) for y,a,b in hd],False)),'Aged'));return o
def shield(c,f,Ro=9.7): # five planks in a hammered bronze ring, with a hammered ball in the middle
    u=np.cross([0,1,0],f);u/=np.linalg.norm(u);w=np.cross(f,u);T=np.array([[u[k],w[k],f[k],c[k]] for k in range(3)]);place=lambda M:UN(M.transform(T));o=[]
    ri=Ro-1.05;cyl=m3.Manifold.cylinder(6,ri,ri,72,True);ed=np.array([-ri,-5.3,-1.95,1.95,5.3,ri]);g=.10
    for k in range(5):
        a,b=ed[k]+g,ed[k+1]-g;R=[];ys=np.linspace(-ri-.5,ri+.5,8);D_=RG.uniform(-.30,.10,(8,2));E=RG.uniform(-.8,.8,(8,2));B_=RG.uniform(-.2,.05,(8,2))
        for q,y in enumerate(ys): R.append(np.array([[a,y+E[q,0],.62+D_[q,0]],[b,y+E[q,1],.62+D_[q,1]],[b,y+E[q,1],-.62-B_[q,1]],[a,y+E[q,0],-.62-B_[q,0]]]))
        o.append((place(loft(R,False)^cyl),'PlankCut'))
    o.append((place(m3.Manifold.cylinder(.5,ri-.1,ri-.1,48,True)),'Ink'))
    N0=24;S0=[(Ro-1.55,.72),(Ro-1.0,1.2),(Ro-.28,1.02),(Ro,.05),(Ro-.28,-.95),(Ro-1.0,-1.12),(Ro-1.55,-.68)];K=len(S0);V=[]
    for q,(r_,z_) in enumerate(S0):
        for i in range(N0): t=(i+.5*(q%2)+RG.uniform(-.16,.16))/N0*2*np.pi;jr=RG.uniform(-.13,.13) if 0<q<K-1 else 0;V.append([(r_+jr)*np.sin(t),(r_+jr)*np.cos(t),z_+(RG.uniform(-.13,.13) if 0<q<K-1 else 0)])
    F=[];I=lambda q,i:(q%K)*N0+i%N0
    for q in range(K-1):
        for i in range(N0): F+=[(I(q,i),I(q,i+1),I(q+1,i)),(I(q,i+1),I(q+1,i+1),I(q+1,i))] if q%2==0 else [(I(q,i),I(q,i+1),I(q+1,i+1)),(I(q,i),I(q+1,i+1),I(q+1,i))]
    for i in range(N0): F+=[(I(K-1,i),I(K-1,i+1),I(0,i+1)),(I(K-1,i),I(0,i+1),I(0,i))]
    M=MF(V,F);M=M if M.volume()>0 else MF(V,np.array(F)[:,::-1]);o.append((place(M),'AgedCut'))
    o.append((place(gem(1.0,46,.94).scale((2.75,2.75,2.3)).translate((0,0,.75)).trim_by_plane((0,0,1),.2)),'AgedCut'));return o
def body():
    o=[];sk=[(0,.965),(.35,.99),(.9,1.),(2.5,.978),(5,.925),(7.5,.858),(10,.775),(12,.70),(13.2,.655)];o.append((UN(lv(sk,10.3,9.9)),'Paint'));r=lambda y:np.interp(y,*zip(*sk))
    for i in range(10):
        a=(i+.5)/10*2*np.pi;ex=np.array([np.cos(a),0,-np.sin(a)]);R=[]
        for y,w,e in((13.3,1.35,.55),(10.5,1.6,.85),(7.6,1.8,.95),(6.75,1.62,.9),(6.45,1.2,.72)):
            q=r(y);c=np.array([10.3*q*np.sin(a),y,9.9*q*np.cos(a)]);nn=np.array([np.sin(a),.32,np.cos(a)]);nn/=np.linalg.norm(nn);b_=.32;R.append(np.array([c+ex*x+nn*z for x,z in((-w,-.9),(w,-.9),(w,e-b_),(w-b_,e),(0,e+.12),(-w+b_,e),(-w,e-b_))]))
        o.append((UN(loft(R,False)),'Hide'))
    o.append((UN(rnd(12.4,15.3,8.05,7.0,.8,bul=.12)),'Hide'))
    t=[(14.2,.87),(15.6,.90),(17.4,.955),(19.2,1.),(20.8,1.),(22.2,.955),(23.3,.86),(24.1,.735),(24.6,.60)];o.append((UN(lv(t,7.7,6.2)),'Aged'));o+=scales(t)
    o.append((UN(rnd(23.6,25.4,5.5,5.2,.9,c=.0)),'Paint'));o.append((UN(lv([(23,1),(31,.96)],4.4,4.4,32)),'Skin'));return o
def red(eyes=True):
    o=body();ha=(9.9,16.6,6.7);hs=(-7.7,13.8,6.3);o+=arm((7.5,20.9,-.4),(10.9,15.5,-.2),ha,1);o+=arm((-7.5,20.9,-.4),(-11.0,15.4,.2),hs,-1);x,_,z=ha
    o+=spear(x,z)
    f=np.array([-.36,.10,1.]);f/=np.linalg.norm(f);o+=shield(np.array([-8.3,14.3,9.2]),f)
    o+=seat(headset(eyes));R=[]
    for m,t in o: m=m.copy();m.vertices=np.array(m.vertices)+[0,UPB,0];R.append((m,t))
    return R+base()
if __name__=='__main__':
    O=pickle.load(open('helm4.pkl','rb'))
    for n,e,sh in(('wholeA',True,0),('wholeB',False,0),('wholeC',True,1)):
        v=red(e)
        v=[(m,dict(Bronze='Aged',Aged='BronzeArm',AgedCut='BronzeArmCut').get(t,t)) for m,t in v]
        if sh: v=[(m,dict(Gold='BronzeArm',Bronzed='BronzeBlade').get(t,t)) for m,t in v]
        b=np.array([m.bounds for m,_ in v]);print(n,'pieces',len(v),'tris',sum(len(m.faces) for m,_ in v),'open:',[t for m,t in v if not m.is_watertight],b[:,0].min(0).round(1),b[:,1].max(0).round(1));O[n]=[(np.asarray(m.vertices),np.asarray(m.faces),t) for m,t in v]
    pickle.dump(O,open('helm4.pkl','wb'))
