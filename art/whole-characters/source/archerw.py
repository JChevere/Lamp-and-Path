# The green archer: the first archer's stance (bow drawn, the arrow lying along his gaze), feathered headband, bronze ribs, green tunic with a beaded hem, quiver on his back.
# Two bows: the carved one from Jorge's sheet of 28 December 2026 (ball ends, cord bindings, twisted string), here drawn back, and the thin one of the first archer. Millimetres, y up, facing +z.
from david import *
from longhair import fall
from scipy.interpolate import CubicSpline
from scipy.spatial import ConvexHull
UN_=UN
UN=lambda m:UN_(m) if isinstance(m,m3.Manifold) else m
flats_=flats;flats=lambda *a:UN(flats_(*a))
ear_=ear;ear=lambda *a:UN(ear_(*a))
def whittle(P,rf,k=8,n=22,jit=.05,seed=5): # a carved stick along a smooth path, rf(q) its half thickness; every ring turned half a step
    P=np.array(P,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];C=CubicSpline(s,P);g=np.random.default_rng(seed);R=[];u=np.array([1.,.02,0])
    for i,q in enumerate(np.linspace(0,1,n)):
        d=C(q*s[-1],1);d/=np.linalg.norm(d);u=u-d*(u@d);u/=np.linalg.norm(u);w=np.cross(d,u);a=np.arange(k)/k*2*np.pi+.2;r=rf(q)*(1+g.uniform(-jit,jit,k));R.append(C(q*s[-1])+np.outer(r*np.cos(a),u)+np.outer(r*np.sin(a),w))
    return UN(loft(R,False))
def frame(d):
    d=np.array(d,float);d/=np.linalg.norm(d);u=np.cross(d,[.13,.2,1.]);u/=np.linalg.norm(u);return d,u,np.cross(d,u)
def cord(A,B,r=.62,turn=2.6,k=18,step=.5): # a twisted string
    A,B=np.array(A,float),np.array(B,float);L=np.linalg.norm(B-A);d,u,w=frame(B-A);R=[]
    for q in np.linspace(0,1,max(4,int(L/step))):
        a=np.arange(k)/k*2*np.pi;rr=r*(1+.17*np.cos(3*(a-q*L/turn*2*np.pi/3)));R.append(A+(B-A)*q+np.outer(rr*np.cos(a),u)+np.outer(rr*np.sin(a),w))
    return UN(loft(R,False))
def ringat(c,d,r,t): # a cord bound round a stick
    d,u,w=frame(d);k=28;V=[];F=[];m=8
    for i in range(k):
        a=i/k*2*np.pi;e=u*np.cos(a)+w*np.sin(a)
        for j in range(m): b=j/m*2*np.pi;V.append(np.array(c)+e*(r+t*np.cos(b))+d*t*np.sin(b))
    for i in range(k):
        for j in range(m): p,q,s,x=i*m+j,((i+1)%k)*m+j,((i+1)%k)*m+(j+1)%m,i*m+(j+1)%m;F+=[(p,q,s),(p,s,x)]
    M=MF(V,F);return UN(M if M.volume()>0 else MF(V,np.array(F)[:,::-1]))
def bow(hb,hd,carved,cant=.33,H=14.6,dep=5.8): # hb: bow hand, hd: hand on the string
    hb,hd=np.array(hb,float),np.array(hd,float);f=hb-hd;f[1]=0;f/=np.linalg.norm(f);f=f*.35+np.array([0,0,.65]);f/=np.linalg.norm(f);s=np.cross([0,1,0],f);v=np.array([0,1.,0])*np.cos(cant)-s*np.sin(cant)*(1 if s[0]>0 else -1) # leaning a little outwards, clear of his face
    Q=lambda y:hb+v*y-f*dep*(np.abs(y)/H)**1.75;P=[Q(y) for y in np.linspace(-H,H,13)];o=[]
    if carved:
        rf=lambda q:np.interp(abs(2*q-1),[0,.35,.75,1],[1.28,1.21,.99,.84]);o.append((whittle(P,rf),'PoleCut'))
        for e in(1,-1):
            d=Q(e*H)-Q(e*(H-.6));d/=np.linalg.norm(d);o.append((flats(tuple(Q(e*H)+d*.95),(1.40,)*3,46,11,.95),'PoleCut'));T_=Q(e*H)-d*.7
            for q in(0,-.72): o.append((ringat(T_+d*q,d,.88,.40),'Cream'))
            o.append((cord(T_-d*.3-f*.6,hd,.43),'Cream'))
    else:
        o.append((whittle(P,lambda q:np.interp(abs(2*q-1),[0,1],[.85,.55]),6,14),'PoleCut'));o+=[(cord(Q(e*H),hd,.24),'Cream') for e in(1,-1)]
    return o
def arrow(A,d,L,r=.42,head=True,c='Cream'): # shaft from A, three carved feathers, bronze point
    A=np.array(A,float);d,u,w=frame(d);o=[(whittle([A,A+d*L*.33,A+d*L*.66,A+d*L],lambda q:r,6,6,.02),'Hide')]
    for a in np.arange(3)/3*2*np.pi+.5:
        e=u*np.cos(a)+w*np.sin(a);g=np.cross(d,e);X=lambda y,h,t:[A+d*y+e*x+g*z for x in(.1,h) for z in(-t,t)];o.append((UN(H_(X(.3,.7,.2)+X(1.1,1.45,.2)+X(3.0,1.35,.2)+X(4.0,.3,.2))),c))
    if head: B=A+d*L;o.append((UN(H_([B-d*.6+u*.5,B-d*.6-u*.5,B-d*.6+w*.5,B-d*.6-w*.5]+[B+d*.8+u*s*1.25 for s in(1,-1)]+[B+d*.8+w*s*.6 for s in(1,-1)]+[B+d*4.0])),'AgedCut'))
    return o
def loopband(under,A,B,hw,th,mat,cut=None,sm=7): # a strap stretched right round him in one tilted loop
    A,B=np.array(A,float),np.array(B,float);d=(B-A)/np.linalg.norm(B-A);n=np.array([-d[1],d[0],0]);C=(A+B)/2;K=96;ph=np.arange(K)/K*2*np.pi;D=np.outer(np.cos(ph),d)+np.outer(np.sin(ph),[0,0,1.]);ws=np.linspace(-hw,hw,3);rad=[]
    for w in ws:
        q=np.concatenate([np.asarray(TM.intersections.mesh_plane(m,n,C+n*w)).reshape(-1,3) for m in under]);q=np.c_[(q-C)@d,q[:,2]];h=q[ConvexHull(q).vertices];r=np.zeros(K)
        for i,a in enumerate(ph):
            u=np.array([np.cos(a),np.sin(a)])
            for p,g in zip(h,np.roll(h,-1,0)):
                e=g-p;den=u[0]*e[1]-u[1]*e[0]
                if abs(den)>1e-9:
                    s_=(p[0]*e[1]-p[1]*e[0])/den;v_=(p[0]*u[1]-p[1]*u[0])/den
                    if s_>0 and -1e-6<=v_<=1+1e-6: r[i]=max(r[i],s_)
        rad.append(np.convolve(np.r_[r[-3:],r,r[:3]],np.ones(7)/7,'valid'))
    rad=np.array(rad);pr=[(-hw,-.7),(hw,-.7),(hw,th-.25),(hw*.75,th),(-hw*.75,th),(-hw,th-.25)];k=len(pr);V=[C+n*w+D[i]*(np.interp(w,ws,rad[:,i])+e) for i in range(K) for w,e in pr];F=[]
    for i in range(K):
        for j in range(k): p,q,r,u=i*k+j,((i+1)%K)*k+j,((i+1)%K)*k+(j+1)%k,i*k+(j+1)%k;F+=[(p,q,r),(p,r,u)]
    M=MF(V,F);M=M if M.volume()>0 else MF(V,np.array(F)[:,::-1]);return (UN(M.trim_by_plane((0,1,0),cut) if cut else M),mat)
def tun():
    a=tunic();o=[(a[0][0],'Paint'),(a[1][0],'Cream')]
    for i in range(10): # beads along the hem, bronze and pale by turns
        t=(i+.5)/10*2*np.pi;p=SS(t,6.55,.30);o.append((flats(tuple(p),(.72,1.25,.72),26,i+3),'AgedCut' if i%2 else 'Cream'))
    return o
def ribs(): # five bronze ribs, each lapping over the one below
    ys=[14.3,16.1,17.9,19.7,21.4,22.9];k=64;t=(np.arange(k)+.5)/k*2*np.pi;S=lambda y,e:np.c_[(7.7*tq(y)+e)*np.sin(t),np.full(k,y),(6.6*tq(y)+e)*np.cos(t)];o=[]
    for a,b in zip(ys[:-1],ys[1:]): o.append((UN(loft([S(a-.25,-.3),S(a-.25,.62),S(a-.05,.86),S(a+.35,.90),S(b-.2,.36),S(b+.15,.22),S(b+.2,-.4)],False)),'Aged'))
    return o
def headA():
    skull=mirh([(6.2,41,7.0),(6.6,36.5,8.0),(6.5,31.5,8.0),(5.4,27.6,7.4),(3.6,25.6,7.6),(1.2,25.2,8.2),(8.2,40,2.5),(8.4,35,3.0),(7.9,29.5,2.0),(5.6,26.0,1.5),(7.9,38,-5.5),(7.2,31,-5.0),(5.0,43,-7.5),(4.8,31.5,-8.2),(4.5,45,2),(4,45,-4)]);h=headset(False)
    o=[(UN(skull),'SkinCut'),h[1]]+[(m,'HairCut') for m,t in h[2:4]]
    for s in(1,-1): o.append((ear(7.4,10.4,31.8,37.0,.5,4.1,s),'SkinCut'))
    
    for m in fall(): # the locks start right under the headband
        m=m.copy();V=np.array(m.vertices);q=np.clip((V[:,1]-29)/6.5,0,1);V[:,1]+=q*(.215*np.maximum(-V[:,2],0)+2.6);m.vertices=V;o.append((m,'HairCut'))
    c=-.6;R=lambda y0,y1,a,r:rnd(y0,y1,a,a+.5,r,64,c)
    o+=[(UN(R(38.6,41.2,11.1,.7)),'Aged'),(UN(R(40.9,43.3,10.75,.5)),'Paint'),(UN(R(43.0,45.0,11.1,.7)),'Aged')]
    for i in range(16): t=(i+.5)/16*2*np.pi;o.append((flats((10.95*np.sin(t),42.1,c+11.45*np.cos(t)),(.85,.85,.85),22,i+2),'AgedCut'))
    o.append((UN(lv([(43.5,1),(46.5,.99),(49.0,.9),(50.6,.7),(51.4,.42)],10.0,10.4,48,c)),'Paint')) # the cap inside the feathers
    N0=16
    for i in range(N0): # sixteen carved feathers, leaning outwards
        t=(i)/N0*2*np.pi;e=np.array([np.sin(t),0,np.cos(t)]);g=np.array([np.cos(t),0,-np.sin(t)]);tall=57.6 if i%2==0 else 56.2;R_=[]
        for q,w,th in((0,1.65,.62),(.35,1.98,.72),(.68,2.15,.72),(.80,1.95,.62),(.92,1.05,.45),(1,.22,.18)):
            y=43.4+(tall-43.4)*q;r=10.2+3.6*q**1.25;p=np.array([0,y,c])+e*(r+(.25 if i%2 else 0));R_.append(np.array([p+g*a*w+e*b*th for a,b in((-1,-.8),(1,-.8),(1,.45),(0,1.25),(-1,.45))]))
        o.append((UN(loft(R_,False)),'Cream' if i%2 else 'Paint'))
    return o
QA,QB=(2.0,9.8,-8.3),(7.0,22.6,-7.4) # lies right against his back
def quiver():
    A=np.array(QA);B=np.array(QB);d,u,w=frame(B-A);L=np.linalg.norm(B-A);X=lambda P,k=24:loft([A+d*y+np.outer(r*np.cos(np.arange(k)/k*2*np.pi),u)+np.outer(r*np.sin(np.arange(k)/k*2*np.pi),w) for y,r in P],False)
    o=[(UN(X([(0,1.7),(.4,2.05),(L*.5,2.3),(L,2.55)])),'Boot'),(UN(X([(-.2,1.9),(.1,2.25),(1.4,2.35),(1.6,2.2)])),'Aged'),(UN(X([(L-1.5,2.65),(L-1.3,2.85),(L+.2,2.95),(L+.45,2.7)])),'Aged')]
    for i,(a,b) in enumerate(((0,0),(1.25,.3),(-.6,1.15),(-.9,-.95),(.7,-1.2))): p=B+u*a+w*b;o+=arrow(p+d*(5.4-(i%3)*.5),-d+(u*-a+w*-b)*.04,7.,.38,False,'Paint' if i%2 else 'Cream')
    return o
def archer(carved=True):
    WW=__import__('whole');WW.RG=np.random.default_rng(7);o=tun()+ribs();chest=[m for m,_ in o[-5:]]
    o.append((UN(rnd(12.2,14.9,8.1,7.1,.75,bul=.12)),'Hide'));o.append((flats((0,13.55,7.5),(1.6,1.6,.9),30,4),'AgedCut'))
    o.append((UN(lv([(22.3,1.03),(22.9,1.0),(23.9,.84),(24.7,.66)],7.6,6.6)),'Hide'));o.append((UN(rnd(24.0,25.9,5.3,5.0,.8)),'Hide'));o.append((UN(lv([(23,1),(32,.96)],4.5,4.5,32)),'Skin'))
    hb=np.array([-7.0,22.7,16.2]);hd=np.array([-2.9,22.9,9.0]);el=np.array([-11.6,21.4,7.2]);er=np.array([12.0,21.7,1.6])
    a=arm((-7.4,20.9,.3),el,hb,-1);b=arm((7.4,20.9,.2),er,hd,1);o+=a+b;v=(hb-el)/np.linalg.norm(hb-el);o.append((UN(limb(el+v*3.6,el+v*7.0,2.0,1.9,24,4)),'Hide')) # leather guard on the bow arm
    o+=bow(hb,hd,carved);f=hb-hd;f/=np.linalg.norm(f);up=np.array([0,.0,0]);o+=arrow(hd-f*3.6+up,f,19.6,.5)
    o.append(loopband(chest+[b[0][0]],(-7.2,13.4,0),(6.6,23.7,0),1.0,.55,'Boot',13.5));o+=quiver()
    o+=leg(-3.6,1.9,0,(-3.7,7.0,2.3),-.18)+leg(3.7,-1.5,0,(3.9,7.0,-.5),.22)+seat(headA(),.76,24.0,26.9,.3);R=[]
    for m,t in o: m=m.copy();m.vertices=np.array(m.vertices)+[0,UPB,0];R.append((m,t))
    return R+base()
if __name__=='__main__':
    O=pickle.load(open('helm4.pkl','rb'))
    for n,c in(('wholeR',True),('wholeS',False)):
        v=[(m,FIX.get(t,t)) for m,t in archer(c)];b=np.array([m.bounds for m,_ in v]);print(n,'pieces',len(v),'tris',sum(len(m.faces) for m,_ in v),'open:',[t for m,t in v if not m.is_watertight],b[:,0].min(0).round(1),b[:,1].max(0).round(1));O[n]=[(np.asarray(m.vertices),np.asarray(m.faces),t) for m,t in v]
    pickle.dump(O,open('helm4.pkl','wb'))
