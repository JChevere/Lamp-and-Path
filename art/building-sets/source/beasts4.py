# beasts4.py: the animals of beasts2.py, made to stand with David and the soldiers: smooth round wood, a few broad flat cuts, a brow with a shaded plane and no eyes.
from beasts2 import *
import beasts2 as b2, manifold3d as m3
_M=b2._M;CAT_=trimesh.util.concatenate;TM=lambda V,F:trimesh.Trimesh(np.asarray(V,float),np.asarray(F,int),process=False)
UP=A3(0,1,0)
def grad(D,p): e=.04;G=np.array([D((p+d)[None])[0]-D((p-d)[None])[0] for d in np.eye(3)*e]);return G/(np.linalg.norm(G)+1e-9)
def onto(D,p):
    p=A3(*p)
    for _ in range(14): p=p-grad(D,p)*np.clip(D(p[None])[0],-1.2,1.2)*.8
    return p
def along(D,p,w,far=9.): # where a line from outside along -w first meets the wood
    t=np.linspace(far,-far,900);d=D(p+w*t[:,None]);i=np.argmax(d<0);return t[i] if d[i]<0 else -far
def prism(P): return m3.Manifold.hull_points(np.asarray(P,float))
def chip(D,p,R,long=(0,1,0),k=1.,most=.95): # one broad flat cut: just deep enough that its rim runs out on the round
    p=onto(D,p);n=grad(D,p);l=A3(*long);l=l-n*(l@n);l/=np.linalg.norm(l);b=np.cross(n,l);a=np.arange(28)/28*2*np.pi;ring=np.cos(a)[:,None]*l*R*k+np.sin(a)[:,None]*b*R
    a=np.arange(64)/64*2*np.pi;unit=np.cos(a)[:,None]*l*k+np.sin(a)[:,None]*b
    for f in(1.15,1.,.88,.76,.66):
        ring=unit*R*f
        for d in np.arange(most,.14,-.03):
            if (D(p-n*d+ring)>.02).all(): return prism(np.r_[p-n*d+ring,p-n*d+ring*1.02+n*3.2])
    return None
def cutters(D,L):
    o=[]
    for q in L:
        p,R,*r=q;long=r[0] if r else (0,1,0);k=r[1] if len(r)>1 else 1.
        for s in((1,-1) if abs(p[0])>1e-6 else(1,)):
            c=chip(D,(s*p[0],p[1],p[2]),R,(s*long[0],long[1],long[2]),k)
            if c is None: print('   no room for',p)
            else: o.append(c)
    return o
def socket(D,c,w,wide,high,deep,slope,low=0.): # the shade under a brow: a ledge above, one flat plane running out onto the cheek
    o=[]
    for s in(1,-1):
        W=A3(s*w[0],w[1],w[2]);W/=np.linalg.norm(W);u=np.cross(UP,W);u/=np.linalg.norm(u);u*=s;v=np.cross(W,u*s);C=A3(s*c[0],c[1],c[2]);P=[]
        for a in(-1,1):
            for t in(1,-1): # deepest beside the nose, running out to nothing at the temple and on the cheek
                q=C+u*a*wide+v*(t*high+(a*slope if t>0 else a*slope*.3));z=along(D,q,W);dp=(deep if a<0 else deep*.12) if t>0 else (-.05 if a>0 else low);P+=[q+W*(z-dp),q+W*(z+5)+v*(1.6 if t>0 else -1.2)+u*a*(1.2 if a>0 else 4.6)]
        o.append(prism(P))
    return o
def smooth(L,tris,chips=(),holes=(),cut=(),k=1.4,h=.24,kc=.2,floor=None):
    G,lo,h,_=field_(L,cut,k,h,kc);V,F=mc(G,lo,h);q=trimesh.Trimesh(V,F,process=True)
    if q.volume<0: q.invert()
    D0=sdf(L,k)
    def D(P):
        d=D0(P)
        for f in cut: d=-smin(-d,f(P),kc)
        return d
    trimesh.smoothing.filter_taubin(q,iterations=6);M=m3.Manifold(m3.Mesh(q.vertices.astype('f4'),q.faces.astype('u4')))
    for c in cutters(D,chips)+list(holes(D) if callable(holes) else holes): M=M-c
    if floor is not None: M=M.trim_by_plane((0,1,0),floor)
    g=M.to_mesh();return b2.thin(np.asarray(g.vert_properties)[:,:3],np.asarray(g.tri_verts),tris)
Z=(0,0,1)
def ring_(e,n,o=0.): a=(np.arange(n)+o)/n*2*np.pi;e=np.radians(e);return np.c_[np.sin(a)*np.cos(e),np.full(n,np.sin(e)),np.cos(a)*np.cos(e)]
DIRS=np.r_[ring_(0,8),ring_(42,6,.5),ring_(-42,6,.5),[[0,1,0],[0,-1,0]]] # the same planes left and right
SOFT=.115
def lse(X): m=X.max(1);return m+SOFT*np.log(np.exp((X-m[:,None])/SOFT).sum(1))
def fell(c,r,rx=0.,keep=.955): # a round mass cut in broad even planes with softened edges
    base=ell(c,r,rx);c,r=A3(*c),A3(*r);U=DIRS*r*np.where(np.abs(DIRS[:,1:2])>.9,1.005,keep);N=DIRS/r;N/=np.linalg.norm(N,axis=1)[:,None];h=(U*N).sum(1)
    def f(P):
        q=P-c
        if rx: s_,k=np.sin(rx),np.cos(rx);q=np.c_[q[:,0],k*q[:,1]+s_*q[:,2],-s_*q[:,1]+k*q[:,2]]
        return lse(q@N.T-h)
    f.b=base.b;return f
def fcap(a,b,ra,rb,sx=1.,n=8,keep=.95): # a limb with flat sides
    base=cap(a,b,ra,rb,sx);a,b=A3(*a),A3(*b);d=b-a;L=np.linalg.norm(d);d/=L;X=A3(1,0,0)-d*d[0];X/=np.linalg.norm(X);Y=np.cross(d,X);t=np.arange(n)/n*2*np.pi;S=np.sin(t)[:,None]*X+np.cos(t)[:,None]*Y;sl=(ra-rb)/L;N=S+d*sl;w=np.linalg.norm(N,axis=1);N/=w[:,None]
    def f(P):
        q=P-a;q=q-X*((q@X)*(1-1/sx))[:,None];E=np.c_[q@N.T-ra*keep/w,(q@-d)-ra*keep,((P-b)@d)-rb*keep];return np.maximum(lse(E),base(P)-.12*max(ra,rb))
    f.b=base.b;return f
def ears(P,c,yaw,roll,L,cut,mat,inn,ir,ic): # rounded ears with a pale hollow
    e=[];i_=[]
    for s in(1,-1):
        f=lambda q:tuple(A3(s*q[0],q[1],q[2]));V,F=solid([(ell(f(p),r),kk) for p,r,kk in L],[ell(f(p),r) for p,r in cut],k=.6,h=.14)
        def put(V): a=s*yaw;z=-s*roll;V=np.c_[V[:,0]*np.cos(z)-V[:,1]*np.sin(z),V[:,0]*np.sin(z)+V[:,1]*np.cos(z),V[:,2]];return np.c_[V[:,0]*np.cos(a)+V[:,2]*np.sin(a),V[:,1],-V[:,0]*np.sin(a)+V[:,2]*np.cos(a)]+A3(s*c[0],c[1],c[2])
        t=thin(V,F,560);e.append(TM(put(np.asarray(t.vertices)),t.faces));q=_M(H_(fib(40)*A3(*ir)+A3(*f(ic))));i_.append(TM(put(np.asarray(q.vertices)),q.faces))
    P+=[(CAT_(e),mat),(CAT_(i_),inn)]
def cat4(male=True):
    old=cat(male);skip=[];o=[]
    B=[(fell((0,13.0,-1.4),(5.2,6.0,6.0),.75),0),(fell((0,7.6,-7.2),(5.3,6.9,5.6)),0),(fell((0,16.2,3.0),(5.5,5.6,4.7) if not male else (5.0,5.2,4.4),.3),0),(fcap((0,17,4.4),(0,23.6,6.0),4.7,3.8),2.),(fell((0,14.6,5.4),(4.0,4.2,2.7)),0)]
    for s in(-1,1):
        B+=[(fell((s*4.2,15.6 if not male else 13.8,3.4),(2.6,4.4,3.3) if not male else (2.2,3.4,2.7)),.9),(fcap((s*3.9,13.6,3.8),(s*3.2,8.6,3.7),2.35,1.95),.8),(fell((s*3.6,11.0,2.5),(1.5,2.4,1.5)),.6),(fcap((s*3.2,8.6,3.8),(s*3.0,2.2,4.4),1.9,1.65),.7)]
        B+=[(fell((s*5.4,6.7,-5.0),(2.9,5.7,5.4),-.25),.22),(fcap((s*5.7,3.4,-3.8),(s*5.4,1.9,.2),2.0,1.5),.45)]
    H=[(fell((0,27.0,8.0),(4.1,3.7,4.1)),0),(fcap((0,28.1,10.0),(0,26.2,14.6),1.9,1.25,1.35),.6),(fell((0,25.1,11.0),(2.9,2.1,2.8)),.8)]+[(fell((s*2.6,25.2,8.9),(1.9,2.4,2.4)),.5) for s in(-1,1)]+[(fcap((s*.5,27.9,12.9),(s*3.1,28.75,10.5),.8,.7),.9) for s in(-1,1)]
    body=[]
    head=[]
    holes=lambda D:socket(D,(2.15,27.35,12),(.42,-.05,.9),1.55,.85,.95,.24)
    if male: o.append((smooth(B,5200,body,k=1.5,floor=.05),'BeastTan'));o.append((smooth(H,2600,head,holes,k=1.,h=.17),'BeastTan'))
    else: o.append((smooth(B+[(f,q or 1.6) for f,q in H]+[(fcap((0,24.4,6.4),(0,20,4.8),3.7,4.6),1.8)],8200,body+head,holes,k=1.5,h=.2,floor=.05),'BeastTan'))
    o.append((CAT_([paw(s*x,z,w,1.7,l,deep=.38) for s in(-1,1) for x,z,w,l in((3.0,5.6,2.2,3.1),(5.35,1.7,2.1,3.4))]),'BeastPale'))
    tl=[(1.5,2.6,-11.4),(-3,1.9,-13.2),(-7.4,1.6,-11.4),(-9.7,1.5,-7.4),(-10.1,1.45,-3.6)];Pq=np.array([[np.interp(t,range(5),[p[k] for p in tl]) for k in range(3)] for t in np.linspace(0,4,13)]);Pq[1:-1]=(Pq[:-2]+2*Pq[1:-1]+Pq[2:])/4
    o.append((smooth([(cap(a,b,2.0-.075*i,1.93-.075*i),.5) for i,(a,b) in enumerate(zip(Pq,Pq[1:]))],1100,k=.5,floor=.05),'BeastTan'))
    names=[t for _,t in old];keep=[i for i,t in enumerate(names) if t in('BeastMane','BeastManeL')];o+=[(old[i][0],'BeastHair' if names[i]=='BeastMane' else 'BeastHairL') for i in keep]
    mz=[(ell((s*1.0,24.85,13.6),(1.45,1.25,1.95)),.8) for s in(-1,1)]+[(ell((0,24.6,13.7),(1.55,1.0,2.0)),.7),(ell((0,23.15,12.9),(1.65,1.1,2.1)),.45)]
    o.append((smooth(mz,1500,[],cut=[cap((0,24.15,16.2),(s*2.3,23.45,12.8),.14,.18) for s in(-1,1)]+[cap((0,25.5,15.9),(0,24.1,15.9),.13,.13)],k=.4,h=.13,kc=.12),'BeastPale'))
    o.append((_M(H_([(s*x,y,z) for s in(-1,1) for x,y,z in((.8,26.0,14.6),(.95,26.45,15.55),(1.1,26.05,15.75),(.42,25.35,16.15),(.2,25.15,15.6),(.7,26.1,16.1))])),'BeastNose'))
    ears(o,(3.55,30.0,8.7) if male else (3.6,29.7,6.5),.55,.22,[((0,.05,0),(1.6,1.7,.9),0),((.15,.95,-.1),(1.0,1.2,.62),.5),((-.8,-1.3,0),(1.4,1.2,1.0),.6)],[((.05,.15,1.0),(1.05,1.25,.98))],'BeastTan','BeastPale' if male else 'BeastTanD',(.86,1.02,.14),(.05,.12,.12));return o
def bhead(c): # one head for both bears
    H=[(fell((0,0,0),(5.0,4.6,4.5)),0),(fell((0,-1.6,2.2),(3.6,3.0,3.0)),1.)]+[(fell((s*3.2,-1.7,-.2),(2.2,2.8,2.7)),.6) for s in(-1,1)]+[(fcap((s*.7,1.75,3.9),(s*3.5,2.2,1.9),.95,.8),1.0) for s in(-1,1)]+[(fcap((0,1.7,3.3),(0,.2,4.7),1.25,1.1),.5)]
    o=[(smooth(H,2800,[],lambda D:socket(D,(2.65,.55,4),(.45,-.02,.9),1.3,.8,.85,.20),k=1.2,h=.18),'BeastBear')]
    Mz=[(cap((0,-1.7,4.2),(0,-2.75,6.6),2.35,1.85,1.12),0),(ell((0,-3.8,4.6),(1.95,1.2,2.7)),.5),(cap((0,-.9,5.6),(0,-1.5,6.6),1.35,1.25),.7)]
    o.append((smooth(Mz,1500,[],(),k=.6,h=.16,kc=.12),'BeastPale'))
    o.append((_M(H_([(s*x,y,z) for s in(-1,1) for x,y,z in((1.15,-1.5,7.0),(1.0,-1.25,7.8),(1.2,-1.8,8.15),(.45,-2.7,8.45),(.3,-2.8,7.8),(.75,-1.7,8.45))])),'BeastNose'))
    ears(o,(4.25,3.4,-1.4),.18,.18,[((0,0,0),(1.95,2.0,1.15),0),((-.75,-1.4,0),(1.6,1.5,1.3),.6)],[((.08,.05,1.25),(1.25,1.32,1.05))],'BeastBear','BeastPale',(1.08,1.14,.15),(.08,.05,.34));return [(TM(m.vertices+A3(*c),m.faces),t) for m,t in o]
def bearsit4():
    B=[(fell((0,8.6,-1.6),(10.0,8.6,8.8)),0),(fell((0,16.4,-.6),(8.0,8.4,7.0),.16),2.4),(fell((0,22.6,1.2),(6.2,5.6,5.6)),2.0)]
    for s in(-1,1): B+=[(fell((s*7.2,5.4,1.2),(4.3,5.4,6.8),.12),.35),(fell((s*2.7,2.2,5.8),(2.6,2.2,2.6)),.5),(fell((s*5.9,17.0,2.0),(3.4,5.2,3.8)),1.1),(fcap((s*5.8,15.0,3.6),(s*3.2,8.0,8.0),2.75,2.15),.5)]
    B+=[(fell((0,3.0,-8.9),(1.75,1.75,1.6)),.25)]
    o=[(smooth(B,7000,[],k=1.6,floor=.05),'BeastBear')]
    P=[]
    for s in(-1,1):
        t=[cap((s*2.6+d,6.9,10.8),(s*2.6+d*1.15,3.0,10.2),.24,.36) for d in(-.78,0,.78)];V,F=solid([(ell((s*2.6,5.6,8.7),(2.05,2.8,1.8),-.2),0),(cap((s*3.0,7.4,8.2),(s*2.8,6.2,8.5),1.85,1.95),.6)],t,k=.5,h=.15,kc=.10);P.append(thin(V,F,1000))
    o.append((CAT_(P),'BeastBear'));return o+bhead((0,26.0,3.6))
def bearwalk4():
    B=[(fell((0,17.4,2.4),(8.2,8.2,7.4)),0),(fell((0,16.4,-5),(7.7,7.7,8)),0),(fell((0,15.6,-12.2),(8.4,8.5,6.9)),0),(fell((0,21.6,1.8),(4.8,4.2,5.0)),0),(fcap((0,19.6,5.5),(0,19.4,11),6.2,4.9),1.6)];P=[]
    for s,a,b in((-1,1.6,-1.2),(1,-.6,1.0)):
        B+=[(fell((s*6.4,15,3.2),(3.9,6.6,4.9)),1.),(fcap((s*6.4,12,3.4),(s*6.3,4.4,3.6+a),4.0,3.05),.8),(fell((s*6.2,12.4,-12.2),(4.1,6.6,5.4)),.8),(fcap((s*6.2,9.6,-12.0),(s*6.2,4.2,-13.0+b),4.0,2.9),.8)]
        for x,z,l in((6.3,4.6+a,4.3),(6.2,-12.0+b,4.2)): P.append(paw(s*x,z,3.35,2.35,l,toes=5,deep=.36,tris=1100))
    B+=[(fell((0,17.4,-19.0),(1.8,2.0,1.9)),.25)]
    return [(smooth(B,7400,[],k=1.8,h=.28,floor=.05),'BeastBear'),(CAT_(P),'BeastBear')]+bhead((0,19.6,12.0))
def donkey4():
    old=donkey2();L=list(DB)+[(cap((0,23.5,5.4),(0,31.8,11.2),4.3,3.1,.82),1.8)];lg=((-1,2.6,-1.6),(1,-.4,1.4))
    for s,a,b in lg:
        L+=[(fell((s*3.1,20.4,3.8),(2.5,4.8,3.2)),1.),(fcap((s*3.3,17.4,3.8),(s*3.3,11.2,4.2+a*.7),2.4,1.6),.9),(fell((s*3.3,10.4,4.5+a*.8),(1.75,1.8,1.8)),.6),(fcap((s*3.3,9.8,4.2+a*.8),(s*3.3,4.6,3.7+a),1.5,1.3),.5),(fell((s*3.3,4.0,3.8+a),(1.65,1.35,1.7)),.5)]
        L+=[(fell((s*3.2,19.2,-11.4),(2.9,5.6,4.4)),1.),(fcap((s*3.3,15.6,-11.0),(s*3.2,11.2,-13.0+b*.6),2.7,1.7),.9),(fell((s*3.2,10.9,-13.2+b*.6),(1.6,2.0,1.9)),.6),(fcap((s*3.2,10.2,-13.2+b*.6),(s*3.2,4.6,-12.0+b),1.45,1.3),.5),(fell((s*3.2,4.0,-11.9+b),(1.65,1.35,1.7)),.5)]
    m=smooth(L,7600,[],k=1.6,floor=2.2)
    o=[(m,'BeastAss')];yb=m.vertices[(np.abs(m.vertices[:,0])<1.2)&(np.abs(m.vertices[:,2]+4)<2)][:,1].min();V,F=solid([(ell((0,yb+2.35,-4.0),(3.9,2.75,6.6)),0)],h=.25);o.append((thin(V,F,700),'BeastAssP'))
    H=[(fell((0,32.8,12.0),(3.3,3.6,3.8)),0),(fell((0,30.0,13.6),(2.7,3.5,3.0)),.9),(fcap((0,32.4,14.0),(0,27.4,17.2),2.3,2.0),.9)]+[(fcap((s*1.3,33.9,14.9),(s*3.0,33.6,12.8),.8,.7),.9) for s in(-1,1)]
    o.append((smooth(H,2600,[],lambda D:socket(D,(2.7,32.15,14.4),(.72,-.02,.68),1.3,.8,.8,.08),k=1.2,h=.17),'BeastAss'))
    o.append((smooth([(ell((0,26.6,17.7),(2.45,2.45,2.5)),0),(ell((0,25.2,17.6),(2.1,1.6,2.3)),.4)],1300,[((0,27.6,19.7),.95,(1,0,0),1.3)],cut=[ell((s*1.15,26.9,20.05),(.34,.5,.45)) for s in(-1,1)],k=.5,h=.16,kc=.12),'BeastAssP'))
    # nostrils, ears, mane, hooves and tail stay as they were
    n=[t for _,t in old];dk=[i for i,t in enumerate(n) if t=='BeastNose'];o.append(old[dk[0]])
    for i,(q,t) in enumerate(old):
        b=q.bounds
        if t=='BeastDark' or b[0,1]>33.5: o.append((q,t))
    return o
def sheep4(lamb=False): return b2.sheep2(lamb,plain='eyes')
def parts8(): return list(dict(lion=cat4(),lioness=cat4(False),sheep=sheep4(),lamb=sheep4(True),bear=bearsit4(),bearwalk=bearwalk4(),donkey=donkey4(),pack=pack()).items())
if __name__=='__main__': build(parts8(),'wholeBeasts')
