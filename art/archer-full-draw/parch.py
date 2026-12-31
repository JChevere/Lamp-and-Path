# parch.py: the Philistine archer of Jorge's sheet, carved to match it. Front is +z, his left (the bow) is +x. Millimetres; the board under his feet is y = 0.
from beasts2 import *
import beasts2 as b2
CAT_=trimesh.util.concatenate;_M=b2._M;TM=lambda V,F:trimesh.Trimesh(np.asarray(V,float),np.asarray(F,int),process=False)
S26=fib(26)
def RH(P,r=.22): P=np.asarray(P,float);S=S26 if r<.4 else fib(110);return _M(H_((P[:,None]+S*r).reshape(-1,3))) # a block with softened edges
def box(c,h,r=.22,R=None): q=np.array([(a,b,d) for a in(-1,1) for b in(-1,1) for d in(-1,1)])*(A3(*h)-r);q=q if R is None else q@np.asarray(R).T;return RH(q+A3(*c),r)
def rot(ax,a): return trimesh.transformations.rotation_matrix(a,ax)[:3,:3]
def ball(c,r,n=90,R=None): q=fib(n)*(A3(*r) if np.ndim(r) else r);q=q if R is None else q@np.asarray(R).T;return _M(H_(q+A3(*c)))
def sweep(P,A,B,side,n=20,e=2.,caps=True): # rings along P: half width A along side, half thickness B; e: 2 round, more is squarer
    P=np.array(P,float);m=len(P);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];t=np.arange(n)/n*2*np.pi;c,s=np.cos(t),np.sin(t);E_=np.broadcast_to(e,m)[:,None];cx=np.sign(c)*np.abs(c)**(2/E_);sy=np.sign(s)*np.abs(s)**(2/E_);A=np.broadcast_to(A,m);B=np.broadcast_to(B,m);V=[];F=[]
    for i in range(m): sd=A3(*side);sd=sd-T[i]*(sd@T[i]);sd/=np.linalg.norm(sd);N=np.cross(T[i],sd);V.append(P[i]+cx[i][:,None]*sd*A[i]+sy[i][:,None]*N*B[i])
    V=np.concatenate(V);V=np.r_[V,[P[0]],[P[-1]]]
    for i in range(m-1):
        for j in range(n): a,b,c_,d=i*n+j,i*n+(j+1)%n,(i+1)*n+j,(i+1)*n+(j+1)%n;F+=[(a,c_,b),(b,c_,d)]
    for j in range(n): F+=[(len(V)-2,j,(j+1)%n),(len(V)-1,(m-1)*n+(j+1)%n,(m-1)*n+j)]
    q=TM(V,F)
    if q.volume<0: q.invert()
    return q
def turned(prof,n=72,c=(0,0),sx=1.,sz=1.,e=2.,yaw=0.): # (radius, height) pairs spun round, squared off by e
    t=np.arange(n)/n*2*np.pi;a,b=np.sin(t),np.cos(t);a=np.sign(a)*np.abs(a)**(2/e);b=np.sign(b)*np.abs(b)**(2/e);V=[];F=[];m=len(prof);R=rot([0,1,0],yaw)
    for r,y in prof: V.append(np.c_[a*r*sx,np.full(n,y),b*r*sz]@R.T+A3(c[0],0,c[1]))
    V=np.r_[np.concatenate(V),[A3(c[0],prof[0][1],c[1]),A3(c[0],prof[-1][1],c[1])]]
    for i in range(m-1):
        for j in range(n): p,q,u,v=i*n+j,i*n+(j+1)%n,(i+1)*n+j,(i+1)*n+(j+1)%n;F+=[(p,q,u),(q,v,u)]
    for j in range(n): F+=[(len(V)-2,(j+1)%n,j),(len(V)-1,(m-1)*n+j,(m-1)*n+(j+1)%n)]
    q=TM(V,F)
    if q.volume<0: q.invert()
    return q
def band(r0,r1,y0,y1,b=.2,**k): return turned([(r0,y0+b),(r1-b,y0),(r1,y0+b),(r1,y1-b),(r1-b,y1),(r0,y1-b)],**k)
def spline(P,n): # an even curve through P
    from scipy.interpolate import CubicSpline
    P=np.array(P,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];return CubicSpline(d,P)(np.linspace(0,d[-1],n))
# poses: body and head turn, feet, where the string is held (N), pitch of the shot, how far the bow is, its lean, arms from shoulder to wrist (None: worked out), drawn or slack
POSES=dict(
 draw=dict(BY=-.85,feet=((-4.6,-3.0,-1.05),(3.4,2.8,-.12)),N=(-4.7,25.0,8.2),pitch=.02,g=10.8,lean=-.20,w=(.55,.03,.83),R=[(-4.5,23.6,-4.4),(-9.0,24.5,-4.7)],Lm=(2.6,22.5,10.0),shift=2.4,drawn=1),
 down=dict(BY=-.75,feet=((-4.7,-2.6,-.95),(3.6,2.5,-.05)),N=(-4.9,26.6,8.4),pitch=-.34,g=10.6,lean=-.24,w=(.55,-.22,.80),R=[(-4.7,23.7,-4.0),(-9.2,25.6,-4.2)],Lm=(3.2,21.6,9.8),shift=2.4,drawn=1),
 rest=dict(BY=-.12,feet=((-4.45,-.4,-.35),(4.45,.3,.30)),N=(-1.2,18.6,8.9),pitch=-.50,g=5.4,lean=-1.12,off=-1,w=(.80,-.30,.52),R=[(-6.4,23.4,-.2),(-8.9,22.6,1.2)],Lm=(8.48,18.26,9.4),Le=(2.91,.40,-3.18),shift=0.,drawn=0))
def archer(pose='draw'):
    K=POSES[pose]
    O={};SEC=['board'];LOG=[];add=lambda t,*m:(O.setdefault(t,[]).extend(m),LOG.extend((SEC[0],q) for q in m));BY=K['BY'] # he aims straight over the marker (+z); the body stands a little sideways, bow shoulder forward
    RB=rot([0,1,0],BY);on=lambda p:RB@A3(*p)
    # the board: two steps, a sunk floor, a green ring, a marker
    add('ArcBase',turned([(13.9,-5.0),(14.8,-4.7),(14.95,-4.3),(14.95,-2.5),(14.75,-2.1),(14.2,-1.95),(13.75,-1.9),(13.75,-.45),(13.45,-.05),(12.95,0),(12.85,-.3),(0,-.3)],n=96),turned([(10.8,-.35),(10.7,-.1),(10.6,-.04),(0,-.04)],n=96))
    add('ArcGreen',turned([(10.75,-.4),(10.8,.12),(11.0,.30),(12.55,.30),(12.85,.15),(12.9,-.4)],n=96))
    add('ArcMark',RH([(-2.35,-.55,14.0),(2.35,-.55,14.0),(-2.35,-.55,14.8),(2.35,-.55,14.8),(0,-5.0,14.7),(0,-1.9,16.4),(0,-5.0,14.3)],.14))
    # boots: a rounded foot on a welted sole with a heel, a round shaft, a turned cuff
    def boot(x,z,yaw):
        SEC[0]='boot'+('L' if x>0 else 'R');RM=rot([0,1,0],yaw);f=lambda m:TM(np.asarray(m.vertices)@RM.T+A3(x,0,z),m.faces);q=np.linspace(0,2*np.pi,40,endpoint=False)
        def outline(g): return np.array([(np.sin(a)*((2.35 if np.cos(a)<0 else 2.62)+g),np.cos(a)*((2.35 if np.cos(a)<0 else 2.62)+g)+(-.85 if np.cos(a)<0 else 2.75)) for a in q])
        def slab(y0,y1,g,b=.13): return _M(H_([(px,y,pz) for y,e in((y0,g-b),(y0+b,g),(y1-b,g),(y1,g-b)) for px,pz in outline(e)]))
        add('ArcTrim',f(slab(.32,.98,.30)));add('ArcTrim',f(slab(-.02,.36,.20,.06)))
        L=[(ell((0,1.7,2.55),(2.62,2.35,2.75)),0),(ell((0,1.9,.4),(2.5,2.9,3.0)),1.0),(cap((0,2.2,-.55),(0,6.2,-.55),2.36,2.42),.9)];V,F=solid(L,h=.2);m=trimesh.Trimesh(V,F);import manifold3d as m3
        if m.volume<0: m.invert()
        M=m3.Manifold(m3.Mesh(np.asarray(m.vertices,'f4'),np.asarray(m.faces,'u4'))).trim_by_plane((0,1,0),.9).trim_by_plane((0,-1,0),-6.0);g=M.to_mesh();add('ArcBoot',f(b2.thin(np.asarray(g.vert_properties)[:,:3],np.asarray(g.tri_verts),2600)))
        cf=turned([(2.2,5.45),(2.75,5.5),(3.0,5.75),(3.05,6.1),(2.98,6.75),(2.75,7.0),(2.3,7.05),(2.3,9.0)],n=48,c=(0,-.55));add('ArcLeath',f(cf))
        an=turned([(2.3,4.0),(2.62,4.03),(2.70,4.2),(2.70,4.5),(2.62,4.67),(2.3,4.7)],n=48,c=(0,-.55));add('ArcTrim',f(an))
    boot(*K['feet'][0]);boot(*K['feet'][1])
    # skirt: it starts inside the belt, in the belt's own outline, and rounds out below
    SEC[0]='skirt';P2=lambda v:np.asarray(v)@RB.T;N=14
    def ro(t,r,y): # a point on the skirt's outline at height y
        u=np.clip((y-7.2)/(13.6-7.2),0,1);e=2.15+.55*u;sx=1.07;sz=.93-.13*u;a,b=np.sin(t),np.cos(t);a=np.sign(a)*abs(a)**(2/e);b=np.sign(b)*abs(b)**(2/e);return A3(a*r*sx,y,b*r*sz)
    rs=lambda y:np.interp(y,[7.2,8.5,13.7],[7.55,7.25,6.02]) # its radius
    tt=np.arange(72)/72*2*np.pi;ys=[7.45,8.5,10.5,12.5,13.7];V=[P2([ro(t,rs(y)-.42,y) for t in tt]) for y in ys];n=72;V=np.r_[np.concatenate(V),[on((0,ys[0],0)),on((0,ys[-1],0))]];F=[]
    for i in range(len(ys)-1):
        for j in range(n): p,q,u,v=i*n+j,i*n+(j+1)%n,(i+1)*n+j,(i+1)*n+(j+1)%n;F+=[(p,q,u),(q,v,u)]
    for j in range(n): F+=[(len(V)-2,(j+1)%n,j),(len(V)-1,(len(ys)-1)*n+j,(len(ys)-1)*n+(j+1)%n)]
    m=TM(V,F);m.invert() if m.volume<0 else 0;add('ArcDark',m)
    tf=np.linspace(0,2*np.pi,2001);pf=np.array([ro(t,rs(9.5),9.5) for t in tf]);sf=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pf,axis=0),axis=1))];even=lambda q:np.interp(q%1*sf[-1],sf,tf)+2*np.pi*np.floor(q)
    for i in range(N):
        a=i/N;h=.43/N
        def flap(y0,y1,o0,o1): return P2([ro(even(a+d*h),rs(y)+o,y) for y in(y0,(y0+y1)/2,y1) for d in(-1,-.5,0,.5,1) for o in(o0,o1)])
        add('ArcLeath',RH(flap(8.5,13.6,-.25,.14),.13),RH(flap(7.25,8.55,-.25,.40),.13))
    SEC[0]='tunic'
    # tunic: three plates, one over the other, and a belt
    k=dict(sx=1.07,sz=.80,e=2.7,yaw=BY,n=80)
    add('ArcLeath',turned([(5.6,13),(5.95,16),(6.0,19.2),(5.8,19.6),(5.4,19.7)],**k),turned([(5.4,18.9),(6.15,19.3),(6.32,19.6),(6.3,22.5),(5.95,22.95),(5.5,23.0)],**k),turned([(5.5,22.0),(6.3,22.5),(6.6,22.85),(6.5,24.4),(6.1,25.5),(5.2,26.2),(3.9,26.55),(0,26.6)],**k))
    add('ArcLeath',band(5.6,6.95,13.15,16.0,.28,**k));bz=lambda x:(6.95*.80)*(1-min(1,abs(x)/(6.95*1.07))**2.7)**(1/2.7)
    B0=on((.75,14.5,bz(.75)));Rz=RB@rot([1,0,0],np.pi/2);disc=lambda pr:(lambda q:TM(np.asarray(q.vertices)@Rz.T+B0,q.faces))(turned(pr,n=64))
    add('ArcGold',disc([(2.3,-.5),(2.5,-.3),(2.55,.25),(2.45,.70),(2.2,.88),(1.92,.78),(1.75,.45),(1.62,.38),(1.5,.50),(1.35,.82),(1.05,1.08),(.6,1.24),(0,1.3)]))
    for x,s in((-3.6,1),(4.7,1),(-3.8,-1),(3.8,-1),(0,-1)): add('ArcGold',RH([on((x+dx,14.55+dy,s*(bz(x)+dz))) for dx,dy,dz in((-.55,0,0),(.55,0,0),(0,.62,0),(0,-.62,0),(0,0,.35))],.12))
    # a rolled collar, the neck, and the strap that follows the back down to the quiver
    P=[on((3.15*np.sin(q),26.62,2.75*np.cos(q)+.1)) for q in np.linspace(0,2*np.pi,41)];add('ArcTrim',sweep(P,.46,.40,(0,1,0),n=14));add('ArcSkin',turned([(2.45,25.5),(2.45,29.5)],n=32,c=(.1,.2)))
    rt=lambda y:np.interp(y,[15,19,20,22.3,23,24.4,25.5,26.2,26.6],[6.05,6.22,6.42,6.56,6.70,6.60,6.22,5.35,4.0])
    Fz=lambda p:((abs(p[0])/1.07)**2.7+(abs(p[2])/.80)**2.7+1e-9)**(1/2.7)-rt(p[1])
    zs=lambda x,y:(rt(y)*.80)*max(0,1-(abs(x)/(rt(y)*1.07))**2.7)**(1/2.7);sx=lambda y:(20.4-y)/1.38
    fr=[A3(sx(y),y,zs(sx(y),y)) for y in np.linspace(15.2,26.0,22)];tp=[A3(-4.25,26.38,1.5),A3(-4.3,26.45,0),A3(-4.25,26.38,-1.5)];path=spline(fr+tp+[p*[1,1,-1] for p in fr[::-1]],90)
    def ribbon(Q,w,t0,t1,ctr=None):
        Q=np.asarray(Q);T=np.gradient(Q,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];V=[];F=[];pr=[(-w,t0),(-w,t1-.09),(-w+.09,t1),(w-.09,t1),(w,t1-.09),(w,t0)];n=len(pr)
        for q,t in zip(Q,T):
            N=np.array([Fz(q+e)-Fz(q-e) for e in np.eye(3)*.15]);N=N-t*(N@t);N/=np.linalg.norm(N);W=np.cross(t,N);V+=[q+W*a+N*b for a,b in pr]
        m=len(Q);V=np.array(V)@RB.T
        for i in range(m-1):
            for j in range(n): a,b,c,d=i*n+j,i*n+(j+1)%n,(i+1)*n+j,(i+1)*n+(j+1)%n;F+=[(a,b,c),(b,d,c)]
        for j in range(1,n-1): F+=[(0,j+1,j),((m-1)*n,(m-1)*n+j,(m-1)*n+j+1)]
        q=TM(V,F);q.invert() if q.volume<0 else 0;return q
    SEC[0]='strap';add('ArcTrim',ribbon(path,.80,-.5,.34))
    SEC[0]='head'
    # head, turned toward the mark
    HY=0.;HR=rot([0,1,0],HY);hc=A3(0,1.55,.3);hd=lambda P:np.asarray(P,float)@HR.T+hc
    face=[(s*x,y,z) for s in(-1,1) for x,y,z in((2.9,36.5,5.6),(2.9,31.2,5.85),(1.75,26.5,5.7),(1.5,25.7,4.8),(4.9,36.5,4.2),(5.15,31.6,4.4),(4.7,29.0,3.9),(2.9,25.9,2.9),(5.4,36.5,-1),(5.5,31,-1),(4.4,27.8,-1.0),(1.8,26.4,0))]
    add('ArcSkin',RH(hd(face),.16));add('ArcSkin',RH(hd([(s*x,y,z) for s in(-1,1) for x,y,z in((.6,34.0,5.8),(.62,33.6,6.5),(1.5,29.5,5.8),(1.3,29.4,7.9),(1.15,30.0,8.1))]),.16))
    for s in(-1,1):
        add('ArcBrow',RH(hd([(s*x,y+o,z) for x,y,z in((.95,33.15,5.9),(3.35,33.75,5.75),(.95,33.15,6.65),(3.35,33.75,6.45),(4.15,33.85,5.0),(4.2,33.85,5.55)) for o in(-.42,.42)]),.13))
        add('ArcSkin',RH(hd([(s*(4.9+2.05*np.sin(a)),31.9+2.15*np.cos(a),z) for a in np.linspace(0,np.pi,25) for z in(1.05,2.35)]),.34))
    # hair: a heavy bob, cut in broad flutes, short of the face
    Ys=[(37,5.6),(34.6,5.95),(33.9,6.6),(31.8,7.05),(29.6,7.15),(27.9,6.6),(26.8,5.5),(26.2,4.0)];ed=np.radians(np.array([-91,-73,-55,-37,-18.5,0,18.5,37,55,73,91]));hp=lambda a,r,y:A3(np.sin(np.pi+a)*r,y,np.cos(np.pi+a)*r*1.08-.35)
    for a0,a1 in zip(ed,ed[1:]):
        g=.017;P=[hp(a,r*(1 if k!=1 else 1.035),y) for y,r in Ys for k,a in enumerate((a0+g,(a0+a1)/2,a1-g))]+[hp(a,3.2,y) for y in(37,27.4) for a in(a0,a1)];add('ArcHair',RH(hd(P),.14))
    add('ArcHair',RH(hd([hp(a,r-.55,y) for y,r in Ys for a in np.linspace(-1.50,1.50,15)]),.05))
    SEC[0]='crown'
    # the crown band, its studs, the feathers
    q=turned([(6.0,34.55),(7.2,34.5),(7.55,34.75),(7.55,35.35),(7.25,35.6),(7.2,37.4),(7.5,37.65),(7.55,38.3),(7.25,38.6),(6.4,38.6),(6.2,38.0),(0,38.0)],n=72,sz=1.0);add('ArcBand',TM(hd(q.vertices),q.faces))
    for i in range(14): a=(i+.5)/14*2*np.pi;add('ArcGold',ball(hd([(np.sin(a)*7.3,36.5,np.cos(a)*7.3)])[0],.72,220))
    for i in range(12):
        a=i/12*2*np.pi;out=A3(np.sin(a),0,np.cos(a));sd=A3(np.cos(a),0,-np.sin(a));L=12.6 if i%2==0 else 11.8;tl=.43;up=A3(0,np.cos(tl),0)+out*np.sin(tl);nn=np.cross(sd,up);nn=nn if nn@out>0 else -nn;b0=A3(0,37.2,0)+out*5.1
        P=[b0+up*(L*t)+sd*x*w+nn*z for t,w,d in((0,1.12,.42),(.35,1.55,.45),(.70,2.02,.46),(.80,1.86,.40),(.93,.80,.24),(1.,.10,.08)) for x,z in((-1,-d*.35),(1,-d*.35),(-1,d*.25),(1,d*.25),(0,d*1.25),(0,-d*1.25))]
        add('ArcGreen' if i%2==0 else 'ArcCream',RH(hd(P),.13))
    add('ArcHair',TM(hd(turned([(6.1,37.8),(5.2,38.9),(3.0,39.6),(1.4,39.8),(1.2,40.5),(0,40.7)],n=40).vertices),turned([(6.1,37.8),(5.2,38.9),(3.0,39.6),(1.4,39.8),(1.2,40.5),(0,40.7)],n=40).faces))
    # arms
    def sleeve(P,r):
        Q=spline(P,24);rr=np.interp(np.linspace(0,1,24),[0,.12,.5,.9,1],[r*1.0,r*1.01,r*1.0,r*.95,r*.93]);add('ArcGreen',sweep(Q,rr,rr,(0,1,0),n=28));add('ArcGreen',ball(Q[0],r*1.005,900));T=Q[-1]-Q[-2];T/=np.linalg.norm(T);c=Q[-1]
        L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];at=lambda q:A3(*[np.interp(q,L_,Q[:,k]) for k in range(3)])
        for d0,d1,k_ in((-1.6,.3,1.10),(-2.35,-2.1,1.06),(-5.6,-5.2,1.05)):
            ds=np.linspace(L_[-1]+d0,min(L_[-1],L_[-1]+d1),7);P_=[at(q) for q in ds]+([c+T*d1] if d1>0 else []);k2=np.full(len(P_),k_);k2[0]=k2[-1]=k_*.96;r_=np.array([np.interp(min(q,L_[-1])/L_[-1],np.linspace(0,1,24),rr) for q in list(ds)+([L_[-1]] if d1>0 else [])]);add('ArcGreen',sweep(P_,r_*k2,r_*k2,(0,1,0),n=28))
        return c,T
    AN=A3(*K['N']);ph=K['pitch'];ad=A3(0,np.sin(ph),np.cos(ph));AT=AN+ad*(K['g']+6.);side=np.cross(ad,A3(0,1,0));side/=np.linalg.norm(side);upn=np.cross(side,ad) # side: his right
    SEC[0]='armR'
    w=A3(*K['w']);w/=np.linalg.norm(w);hx=AN-w*2.75;c,T=sleeve(K['R']+[tuple(hx-w*8.),tuple(hx-w*3.3)],3.05)
    # both hands are one design: a smooth fist, the wrist, and a round thumb
    def fist(G):
        add('ArcSkin',RH(G([(a,b*q,d*q) for a,q in((-1.2,.9),(.6,1.),(2.1,.86)) for b,d in((1.5,.8),(1.5,-.8),(-1.55,.8),(-1.55,-.8),(.7,1.55),(.7,-1.55),(-.8,1.55),(-.8,-1.55))]),1.05))
        add('ArcSkin',RH(G([(a,b,d) for a in(-3.9,-1.0) for b,d in((1.1,.6),(1.1,-.6),(-1.2,.6),(-1.2,-.6),(.4,1.2),(.4,-1.2),(-.5,1.2),(-.5,-1.2))]),.8))
    u=np.cross(w,A3(0,1,0));u/=np.linalg.norm(u);v=np.cross(u,w);v=v if v[1]>0 else -v;u=u if u[2]<0 else -u;hx=AN-w*2.75;fist(lambda P:[hx+w*a+v*b+u*d for a,b,d in P]) # the thumb lies on the inner side, toward his chest
    SEC[0]='armL'
    le=K['lean'];bu=upn*np.cos(le)-side*np.sin(le);bs=np.cross(ad,bu);g=K['g'];GP=AN+ad*g-bu*2.98-bs*1.62*K.get('off',1)
    le_=K.get('Le');fd_=GP-A3(*K['Lm']);fd_/=np.linalg.norm(fd_);wr=GP-fd_*K.get('cuff',4.1) if le_ is None else GP-ad*le_[0]-bu*le_[1]+bs*le_[2] # where the sleeve ends: straight behind the hand, on the forearm's own line
    fa=(GP-wr)/np.linalg.norm(GP-wr);fu=bu-fa*(bu@fa) if abs(bu@fa)<.75 else ad-fa*(ad@fa);fu/=np.linalg.norm(fu);fd=np.cross(fa,fu)
    HB=lambda P:[GP+fa*(a-(.75 if le_ is None else 0))+fu*(b*(1.07 if le_ is None else 1))+fd*d for a,b,d in P];c,T=sleeve([tuple(on((6.4,23.4,.8))),K['Lm']]+([tuple(GP-fd_*8.)] if le_ is None and np.linalg.norm(GP-A3(*K['Lm']))>10 else [])+[tuple(wr)],2.95)
    fist(HB)
    SEC[0]='bow'
    # the bow, in the plane of the arrow
    BP=lambda a,y:GP+ad*(a-g)+bu*(y-21.6)
    curl=lambda x,y,r,sg:[(x+r*np.cos(t),y+sg*r*np.sin(t)) for t in np.radians((165,130,95,60,25,-10,-45))]
    for sgn,L in((1,[(0,27.9),(.05,29.6),(-.55,31.6),(-2.1,33.9),(-4.1,36.0),(-5.35,38.0)]+curl(-4.30,39.75,1.25,1)),(-1,[(0,18.9),(.0,17.2),(-.5,15.4),(-1.9,13.2),(-3.7,11.1),(-4.75,9.1)]+curl(-3.55,7.6,1.2,-1))):
        Q=spline([BP(g+a,y) for a,y in L],110);t=np.linspace(0,1,110);A=np.interp(t,[0,.5,.75,.9,1],[1.35,1.2,1.0,.90,.92]);B=np.interp(t,[0,.5,.72,.86,.93,1],[1.12,1.05,.88,.66,.70,.92]);add('ArcBow',sweep(Q,A,B,bs,n=28,e=np.interp(t,[0,.62,.8,1],[3.2,3.0,2.1,2.0])))
        add('ArcBow',ball(Q[-1],(.93,.93,.93),500))
        y0=27.0 if sgn>0 else 18.15
        for d in(0,.95): add('ArcBow',sweep([BP(g,y0+sgn*(d-.42)),BP(g,y0+sgn*(d-.2)),BP(g,y0+sgn*(d+.2)),BP(g,y0+sgn*(d+.42))],[1.45,1.72,1.72,1.45],[1.3,1.58,1.58,1.3],bs,n=28,e=2.6))
        SEC[0]='string';add('ArcString',sweep([BP(g-5.75 if sgn>0 else g-4.95,38.4 if sgn>0 else 8.9),AN],.24,.24,bs,n=10));SEC[0]='bow'
    add('ArcBow',sweep([BP(g,19),BP(g,20.6),BP(g,22.6),BP(g,24),BP(g,27.5)],[.78,.78,1.0,1.2,1.2],[.72,.72,.9,1.,1.],bs,n=24)) # slimmer where the fist closes round it
    SEC[0]='arrow'
    # the arrow
    add('ArcString',sweep([AN-ad*.6,AT-ad*2.2],.40,.40,side,n=14));bw=(upn+side)/2**.5;bt=np.cross(ad,bw) # a flat head: a thin blade with a ridge down the middle, two barbs behind, a socket on the shaft
    for q in(1,-1): add('ArcIron',RH([AT+ad*1.1]+[AT-ad*a+bw*q*b+bt*c for a,b,c in((3.05,1.75,0),(2.7,1.72,0),(2.0,0,.34),(2.0,0,-.34),(.2,0,.26),(.2,0,-.26),(2.3,.30,.24),(2.3,.30,-.24))],.05))
    add('ArcIron',sweep([AT-ad*3.4,AT-ad*3.2,AT-ad*1.2,AT-ad*.7],[.50,.58,.46,.2],[.50,.58,.42,.2],side,n=16))
    SEC[0]='quiver'
    # the quiver on his back, leaning over his right shoulder
    q0=on((-2.9,12.2,-9.5));q1=on((-10.1,25.4,-7.5));d=(q1-q0);Lq=np.linalg.norm(d);d/=Lq;st=A3(0,0,1)-d*d[2];st/=np.linalg.norm(st);qq=lambda a,b,r:sweep([q0+d*a,q0+d*(a+.12),q0+d*(b-.12),q0+d*b],[r[0]-.12,r[0],r[1],r[1]-.12],[(r[0]-.12)*.9,r[0]*.9,r[1]*.9,(r[1]-.12)*.9],st,n=8)
    add('ArcQuiv',qq(.4,Lq-1.2,(2.75,3.4)));add('ArcQuiv',qq(-.5,1.9,(3.05,3.15)),qq(Lq-2.3,Lq,(3.72,3.9)));add('ArcDark',qq(Lq-.6,Lq+.03,(3.2,3.25)))
    sd=np.cross(d,st)
    for a in np.arange(8)*np.pi/4: add('ArcQuiv',sweep([q0+d*1.6+(st*np.cos(a)+sd*.9*np.sin(a))*2.82,q0+d*(Lq-2.2)+(st*np.cos(a)+sd*.9*np.sin(a))*3.38],.26,.26,st,n=8))
    for h_,r_ in((.7,3.0),(Lq-1.15,3.8),(6.8,3.12)):
        for a in((np.pi*.875,np.pi*1.125) if h_<2 or h_>Lq-2 else (np.pi*1.0,)): o_=st*np.cos(a)+sd*.9*np.sin(a);add('ArcGold',ball(q0+d*h_+o_*r_,.42,120))
    for i,(x,z,l) in enumerate(((-1.5,.9,5.9),(0,1.4,6.6),(1.5,.9,5.8),(-1.4,-.9,6.6),(.2,-1.2,7.4),(1.6,-.7,6.5))):
        b_=q1+sd*x*1.15+st*z*1.1-d*1.5;e_=d+sd*x*.055+st*z*.055;e_/=np.linalg.norm(e_);add('ArcString',sweep([b_,b_+e_*(l+1.3)],.42,.42,st,n=10),ball(b_+e_*(l+1.5),(.44,.5,.44),40))
        for a in(.3,.3+2.094,.3+4.189): o_=st*np.cos(a)+sd*np.sin(a);n_=np.cross(o_,e_);add('ArcCream',RH([b_+e_*(l+k0)+o_*r_+n_*y_ for k0,r_ in((-2.7,.3),(-2.0,1.15),(-.3,1.3),(.7,.95),(1.1,.35)) for y_ in(-.1,.1)],.09))
    for a_ in(4.2,9.4):
        r_=3.22+.052*a_;add('ArcTrim',sweep([q0+d*(a_-.75),q0+d*(a_-.62),q0+d*(a_+.62),q0+d*(a_+.75)],[r_-.12,r_,r_,r_-.12],[(r_-.12)*.93,r_*.93,r_*.93,(r_-.12)*.93],st,n=8));p=RB.T@(q0+d*a_);y=p[1]+.6;x1=sx(y);x0=max(p[0]+1.2,-5.6)
        B_=[A3(x,y,-zs(x,y)) for x in np.linspace(x1+.3,x0,14)];add('ArcTrim',ribbon(B_,.62,-.4,.26));e=B_[-1];add('ArcTrim',RH([on(e+A3(dx,dy,-.1)) for dx in(-.5,.5) for dy in(-.45,.45)]+[on(p+A3(dx+.9,dy,2.0)) for dx in(-.5,.5) for dy in(-.45,.45)],.16))
    for n_,q in LOG:
        if n_!='board': q.apply_translation((K['shift'],0,0))
    archer.log=LOG;archer.paint={id(q):t for t,m in O.items() for q in m};O2=[]
    for t,m in O.items():
        for q in m:
            if q.is_watertight and q.volume<0: q.invert()
        q=CAT_(m);O2.append((TM(np.asarray(q.vertices)+A3(0,5,0),q.faces),t))
    return O2
if __name__=='__main__': build([('parch'+n,archer(n)) for n in POSES],'wholeParch')
