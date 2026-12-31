# The third box of bricks: crags, dunes, ferns, war gear, bedding and furnishings, for pieces 91-132, the path tiles and the royal rooms. Millimetres.
from nature import *
import room
def shard(w,h,d,lean,seed): # a pointed slab of standing rock
    g=np.random.default_rng(seed);P=[]
    for y,k in((0,1.),(.35,1.02),(.7,.72),(.9,.38),(1.,.10)):
        for q in range(7): a=(q+g.uniform(-.2,.2))/7*2*np.pi;P.append((np.cos(a)*w*.5*k+lean*h*y**1.4,y*h*(1+g.uniform(-.03,.03) if y<1 else 1),np.sin(a)*d*.5*k))
    M=H_(P)
    for i in range(6): n=g.normal(size=3);n[1]*=.4;n/=np.linalg.norm(n);b=M.bounding_box();r=max(np.dot(n,p) for p in P);M=M.trim_by_plane(tuple(-n),-r*g.uniform(.70,.88))
    return [(UN(M),'RokCragCut')]
def field(w,d,f,t,nx=15,nz=12): # a solid under a height field
    xs=np.linspace(-w/2,w/2,nx);zs=np.linspace(-d/2,d/2,nz);H=np.array([[max(0,f(x/w*2,z/d*2)) for z in zs] for x in xs]);V=[(x,H[i,j],z) for i,x in enumerate(xs) for j,z in enumerate(zs)]+[(x,-1.5,z) for x in xs for z in zs];n=nx*nz;I=[]
    for i in range(nx-1):
        for j in range(nz-1): a,b,c,e=i*nz+j,(i+1)*nz+j,(i+1)*nz+j+1,i*nz+j+1;I+=[(a,c,b),(a,e,c),(n+a,n+b,n+c),(n+a,n+c,n+e)]
    R=[i*nz for i in range(nx)]+[(nx-1)*nz+j for j in range(1,nz)]+[i*nz+nz-1 for i in range(nx-2,-1,-1)]+[j for j in range(nz-2,0,-1)]
    for a,b in zip(R,R[1:]+R[:1]): I+=[(a,b,n+b),(a,n+b,n+a)]
    M=m3.Manifold(m3.Mesh(np.array(V,np.float32),np.array(I,np.uint32)));assert M.volume()>0,(M.volume(),M.status());return [(UN(M),t)]
def dune(x,z):
    r=1-(x*x+z*z);
    if r<=0: return 0
    c=.18*np.sin(x*2.4)+.05;s=z-c;h=r**.62;return 24*h*(1-.0*s) if s<0 else 24*h*max(0,1-1.55*s)**1.1
def kite(p,d,u,l,w,t=.35): p,d,u=map(np.array,(p,d,u));return H_([p,p+d*l*.45+u*w,p+d*l*.45-u*w,p+d*l,p+d*l*.4+[0,t,0]])
def fern():
    o=[]
    for i in range(8):
        a=i/8*6.283+.2*(i%2);h=np.array([np.cos(a),0,np.sin(a)]);n=np.array([-h[2],0,h[0]]);C=[h*(1+9.5*t)+[0,7.5*np.sin(t*2.35)+.6,0] for t in np.linspace(0,1,7)]
        for j in range(6): o.append(stick(C[j],C[j+1],.34-.04*j,.30-.04*j,3))
        for j in range(1,7):
            for s in(-1,1): l=3.2*(1-.115*j);o.append(kite(C[j],(n*s+h*.55)/1.14,h*.8,l,.75-.06*j))
    return [(UN(U3(o)),'RokFernCut')]
def vine():
    g=np.random.default_rng(3);o=[]
    for i in range(17): y=-i*1.35;x=1.6*np.sin(i*.8)+g.uniform(-1,1);a=g.uniform(-2.8,-.3);o.append(kite((x,y,0),(np.cos(a),np.sin(a),.25),(-np.sin(a)*1.,np.cos(a),0),3.6,1.35,.0));o.append(stick((1.6*np.sin(i*.8),y,-.2),(1.6*np.sin(i*.8+.8),y-1.35,-.2),.28,.26,3))
    return [(UN(U3([H_(np.vstack([np.asarray(m.to_mesh().vert_properties)[:,:3],np.asarray(m.to_mesh().vert_properties)[:,:3]+[0,0,.4]])) for m in o])),'RokFernCut')]
def pad():
    o=[flats((0,2.6,0),(16,2.8,13),30,4)];g=np.random.default_rng(8)
    for i in range(80): a=i*2.4;r=np.sqrt((i+.5)/80);p=np.array([np.cos(a)*16.5*r,2.4+3.0*np.sqrt(max(0,1-r*r*.95)),np.sin(a)*13.5*r]);d=np.array([np.cos(a)*(.4+r),.75-.5*r,np.sin(a)*(.4+r)]);d/=np.linalg.norm(d);u=np.cross(d,[0,1,.02]);u/=np.linalg.norm(u);o.append(kite(p-d,d,u,g.uniform(4,5.6),1.25,.5))
    return [(UN(U3(o)),'RokBushCut')]
def tube(P,R,t,k=6):
    P=np.array(P,float);o=[]
    for i in range(len(P)-1): o.append(stick(P[i],P[i+1]+(P[i+1]-P[i])*.06,R[i],R[i+1],k))
    return (UN(U3(o)),t)
def acacia():
    o=[]
    for s,ph in((1,0),(-1,2.2)):
        C=[np.array([s*(1.6+t*t*13+1.2*np.sin(t*6+ph)),t*44,1.6*np.cos(t*5+ph)]) for t in np.linspace(0,1,9)];R=np.linspace(5.0,2.4,9);o+=[stick(C[i],C[i+1]+(C[i+1]-C[i])*.08,R[i],R[i+1],7) for i in range(8)];q=C[-1]
        for x,z,y in((s*30,4,64),(s*18,16,66),(s*16,-16,65),(s*2,3,68)): m=q+(np.array([x,y,z])-q)*.5+[0,-3,0];o+=[stick(q,m,2.2,1.5,5),stick(m,(x,y,z),1.5,.8,5)]
    for i in range(7): a=i*.9;o.append(H_([(np.cos(a)*3,9,np.sin(a)*3),(np.cos(a)*11.5,-.6,np.sin(a)*11.5)]+[(np.cos(a)*r+e*np.sin(a),0-.6,np.sin(a)*r-e*np.cos(a)) for r,e in((3,2.4),(3,-2.4),(9,1.2),(9,-1.2))]+[(np.cos(a)*7,2.6,np.sin(a)*7)]))
    return [(UN(U3(o)),'PalTrunkCut')]
def ringl(y,r,k=16): return R(y,r,k)
def roll(): # lies along x
    f=lambda x0,x1,r,t:(UN(H_([(x,r*np.cos(a),r*np.sin(a)) for x in(x0,x1) for a in np.arange(12)/12*6.283])),t);return [f(-11,11,4.0,'RokRugCut')]+[f(x-.9,x+.9,4.25,'RokLinenCut') for x in(-7.5,-3.8,3.8,7.5)]+[f(s*11-.3,s*11+.3,r,t) for s in(-1,1) for r,t in((3.0,'RokLinenCut'),)]+[f(s*11.2-.3,s*11.2+.3,1.8,'RokRugCut') for s in(-1,1)]
def soft(w,h,d,t,n=16): # a stuffed cushion
    P=[]
    for y,k in((-1,.80),(-.55,.97),(0,1.03),(.55,.97),(1,.80)):
        for a in np.arange(n)/n*6.283+.196: c,s=np.cos(a),np.sin(a);m=max(abs(c),abs(s))**.72;P.append((c/m*w/2*k*.98,y*h/2,s/m*d/2*k*.98))
    return (UN(H_(P)),t)
def linenbox(): return b3(20,1.6,20,.5,'RokLinenCut',.1)
def spear(): return [(UN(H_([(1.5,2,0),(-1.5,2,0),(0,2,.5),(0,2,-.5),(0,10,0),(.9,-.2,.5),(-.9,-.2,.5),(.9,-.2,-.5),(-.9,-.2,-.5),(0,4,.55),(0,4,-.55)])),'RokBronzeCut'),(UN(lo_([(-3,.75),(0,.85)])),'RokBronzeCut')]
def lo_(P,k=8): return loft([R(y,r,k) for y,r in P],False)
def lshield():
    Q=[(-5.2,-11),(5.2,-11),(6.4,-9),(7.2,9),(5.6,11.6),(-5.6,11.6),(-7.2,9),(-6.4,-9)];M=H_([(x*k,y*k,z) for x,y in Q for z,k in((-.7,.97),(.4,1),(1.1,.93))]);o=[]
    for a,b in zip(Q,Q[1:]+Q[:1]):
        L=np.hypot(b[0]-a[0],b[1]-a[1]);n=max(1,int(L/2.6))
        for j in range(n): t=(j+.5)/n;p=np.array([a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t]);o.append(stick((*(p*.86),1.0),(*(p*1.01),.7),.36,.36,4))
    return [(UN(M),'RokLeatherCut'),(UN(U3(o)),'RokLinenCut')]
def disk(r0,r1,z0,z1,k=22): return U3([H_([(r*np.cos(a),r*np.sin(a),z) for a in(i/k*6.283,(i+1)/k*6.283) for r in(max(.01,r0),r1) for z in(z0,z1)]) for i in range(k)])
def rshield(col): return [(UN(disk(0,8.2,-.6,.8)),col),(UN(disk(7.6,9.0,-.8,1.3)),'RokBronzeCut'),(UN(U3([flats((0,0,.8),(3.0,3.0,2.4),24,3),disk(0,3.8,.4,1.2,16)]+[flats((5.7*np.cos(a),5.7*np.sin(a),.9),(.75,.75,.7),10,1) for a in np.arange(10)*.6283])),'RokBronzeCut')]
def flag():
    o=[]
    for i in range(12):
        t0,t1=i/12,(i+1)/12;f=lambda t:np.array([t*34,-2.5*t-1.8*np.sin(t*5),2.6*np.sin(t*7)]);h=lambda t:5.6*(1-.42*t)
        for s in((-1,1),) if i<7 else((-1,-.18),(.18,1)): 
            P=[]
            for t in(t0,t1):
                g=(t-.583)/.417 if i>=7 else 0
                for y in s: yy=y if i<7 else (np.sign(y)*(abs(y)+(1-abs(y))*0 if abs(y)==1 else g*.95));c=f(t);P+=[(c[0],c[1]+yy*h(t),c[2]-.35),(c[0],c[1]+yy*h(t),c[2]+.35)]
            o.append(H_(P))
    return [(UN(U3(o)),'RokLinenCut')]
def stake(): return lathe([(-20,2.2),(-19.6,2.5),(-6,2.35),(13,2.3),(19.6,.35),(20,.1)],'PalOldCut',8)
def helm():
    d=flats((0,9,0),(9,10.5,10.5),60,5)-flats((0,8.4,0),(7.9,9.4,9.4),60,5)-bx(-20,20,-9,6,-20,3.5,.1,0,G)*1 if False else None
    O=loft([R(y,r,18)*[.88,1,1] for y,r in((0,9.6),(5,10.2),(10,9.8),(14,7.6),(17,4.2),(18.3,.8))],False);I=loft([R(y,r,18)*[.88,1,1] for y,r in((-2,8.6),(5,9.1),(10,8.7),(13.2,6.6),(15.6,3.2),(16.4,.5))],False);M=O-I
    M=M-H_([(x,y,z) for x,y in((-5.2,8.2),(5.2,8.2),(5.6,5.4),(3.0,-3),(-3.0,-3),(-5.6,5.4)) for z in(0,20)])-bx(-20,20,-5,3.2,-20,-1.5,.05,0,G)
    n=H_([(-.8,9,9.6),(.8,9,9.6),(-1.0,3.4,10.6),(1.0,3.4,10.6),(-.8,9,8),(.8,9,8),(-1,3.4,9.2),(1,3.4,9.2)]);c=[H_([(s*.8,r*np.sin(a)*1.78,r*np.cos(a)) for a in(a0,a0+.36) for r,s in((9.6,1),(9.6,-1),(11.6,.5),(11.6,-.5))]) for a0 in np.arange(.7,2.6,.36)]
    brow=[H_([(9.0*np.sin(a)*k,y,10.35*np.cos(a)*k) for a in(a0,a0+.3) for k in(.95,1.05) for y in(8.0,9.6)]) for a0 in np.arange(-1.2,1.15,.3)]
    return [(UN(U3([M,n]+brow)),'RokBronzeCut'),(UN(U3(c)),'RokBronzeCut'),(UN(flats((0,8,0),(6.8,7.6,7.4),20,1)),'DarkCut')]
def mail():
    prof=lambda y:(8.6+1.7*(1-y/22)+.8*np.sin(y*.16),5.6+1.2*(1-y/22));E_=lambda y,k:np.array([(prof(y)[0]*k*np.cos(a),y,prof(y)[1]*k*np.sin(a)) for a in np.arange(20)/20*6.283]);O=loft([E_(y,1) for y in(0,6,12,18,22)],False)-loft([E_(y,.86) for y in(-1,6,12,18,23)],False);o=[]
    for i in range(8):
        y=1.2+i*2.6;w,d=prof(y);n=19
        for j in range(n):
            a=(j+.5*(i%2))/n*6.283;c,s=np.cos(a),np.sin(a);p=np.array([w*c,y,d*s]);u=np.array([-w*s,0,d*c]);u/=np.linalg.norm(u);h=np.array([c,0,s*1.2]);o.append(H_([p+u*1.45+[0,1.9,0],p-u*1.45+[0,1.9,0],p+u*1.45+h*.75+[0,.1,0],p-u*1.45+h*.75+[0,.1,0],p+h*.9+[0,-1.5,0],p+h*.1+[0,-1.2,0]]))
    st=[H_([(s*x,y,z) for x in(4.2,7.8) for y,z in((21,4.6),(24.5,3),(24.5,-3),(21,-4.6),(22,4.0),(23.4,-2.4))]) for s in(-1,1)]
    return [(UN(O),'RokLeatherCut'),(UN(U3(o)),'RokBronzeCut'),(UN(U3(st)),'RokLeatherCut')]
def sword(): return [(UN(H_([(x,y,z) for x,w in((0,1.9),(24,1.6),(30,.05)) for y,z in((0,w),(0,-w),(.55*(w>.1),0),(-.55*(w>.1),0))])),'RokIronCut'),(UN(bx(-1.6,.6,-1,1,-4,4,.4,.1,G)),'RokBronzeCut'),(UN(H_([(x,1.1*np.cos(a),1.1*np.sin(a)) for x in(-10,-1) for a in np.arange(8)*.785])),'RokLeatherCut'),(UN(flats((-11,0,0),(1.7,1.7,1.7),16,2)),'RokBronzeCut')]
def sling(): t=np.linspace(0,1,13);return [(UN(H_([(5*np.cos(a),.2+.9*(abs(np.cos(a))),2.6*np.sin(a)) for a in np.arange(12)*.5236]+[(3.6*np.cos(a),-.2,1.8*np.sin(a)) for a in np.arange(12)*.5236])),'RokLeatherCut'),tube([(4.6+11*u,.5,3.4*np.sin(u*3.1)) for u in t],[.45]*13,'RokLinenCut',4),tube([(-4.6+20*u*u,.5,-1.5-6.4*np.sin(u*2.9)) for u in t],[.45]*13,'RokLinenCut',4)]
def crook(): return [tube([(0,y,0) for y in np.linspace(0,33,5)]+[(3.6-3.6*np.cos(a),33+3.9*np.sin(a),0) for a in np.linspace(.35,3.9,9)],[1.0]*5+[.95]*8+[.7],'PalOldCut',7)]
def bucket(): return [(UN(loft([R(y,r,14) for y,r in((0,3.6),(8,4.6))],False)-loft([R(y,r,14) for y,r in((1,3.0),(9,4.1))],False)),'RokLeatherCut')]+[(UN(disk(0,1,0,1).scale((1,1,1))),'RokBronzeCut')][:0]+[(UN(U3([H_([(r*np.sin(a),y+e,r*np.cos(a)) for a in(i/14*6.283,(i+1)/14*6.283) for r in(q-.3,q+.4) for e in(0,1.1)]) for y,q in((1.2,3.75),(6.3,4.4)) for i in range(14)])),'RokBronzeCut'),tube([(4.4*np.cos(a),7.5+5.6*np.sin(a),0) for a in np.linspace(0,3.1416,9)],[.42]*9,'RokBronzeCut',5)]
def crackle():
    g=np.random.default_rng(6);n=5;P=[[np.array([(i/n-.5)*47+(g.uniform(-2.6,2.6) if 0<i<n else 0),(j/n-.5)*47+(g.uniform(-2.6,2.6) if 0<j<n else 0)]) for j in range(n+1)] for i in range(n+1)];o=[]
    for i in range(n):
        for j in range(n): Q=[P[i][j],P[i+1][j],P[i+1][j+1],P[i][j+1]];c=sum(Q)/4;o.append(H_([(*(c+(q-c)*k)[[0]],y,(c+(q-c)*k)[1]) for q in Q for k,y in((.965,-.8),(.955,.3),(.90,.55))]))
    return [(UN(U3(o)),'RokDirtCut')]
def ripple():
    o=[bx(-24,24,-1,.1,-24,24,.05,0,G)]
    for j in range(6):
        z=-20+j*8;f=lambda x:z+1.6*np.sin(x*.16+j*1.3)
        for i in range(6): x0,x1=-24+i*8,-16+i*8;o.append(H_([(x,y,f(x)+e) for x in(x0,x1) for y,e in((0,-3.4),(1.15,.7),(0,1.7))]))
    return [(UN(U3(o)),'RokSandCut')]
def fleur(): return petals(8,1.2,5.0,1.0,.7,'RokGoldCut')+[disc(0,1.3,0,.95,'RokGoldCut',10)]
def handle(P,r,t): return tube(P,[r]*len(P),t,6)
def pitcher(t='RokTerraCut'): return [(UN(lo_([(0,4.2),(1,4.6),(5,7.0),(9,7.2),(13,5.2),(16,3.4),(19,3.5),(20.5,4.4)],18)-lo_([(17,2.6),(21,3.6)],14)),t),handle([(3.2,18.6,0),(7,19.6,0),(9.6,16.6,0),(9.4,12.6,0),(6.6,9.6,0)],.95,t),(UN(U3([H_([(np.sin(a)*(r+.2),y,np.cos(a)*(r+.2)) for a in(i/18*6.283,(i+1)/18*6.283) for r,y in((7.05,6.2),(7.2,7.2),(6.2,6.2),(6.2,7.2))]) for i in range(18)])),'RokCreamCut')]
def amph(t='RokTerraCut'): return [(UN(lo_([(0,3.4),(1,4.2),(7,8.2),(13,8.4),(18,5.4),(21,3.8),(24,4.0),(25.4,5.2)],18)-lo_([(22,2.8),(26,4.2)],14)),t)]+[handle([(s*3.6,23,0),(s*8,22.6,0),(s*9.6,18.4,0),(s*7.4,14.6,0)],1.0,t) for s in(-1,1)]
def dish(): return [(UN(lo_([(0,2.4),(.5,2.8),(2.4,5.6),(3,5.7)],16)-lo_([(1.0,2.2),(3.4,5.0)],16)),'RokLinenCut')]
def oillamp(): return [(UN(U3([lo_([(0,2.2),(.6,2.6),(2.8,4.4),(4,3.8)],14),H_([(x,y,z) for x,y,z in((2,1.6,1.8),(2,1.6,-1.8),(2,4,1.6),(2,4,-1.6),(7.4,3.4,.8),(7.4,3.4,-.8),(7,4.6,.8),(7,4.6,-.8))])])),'RokTerraCut'),handle([(-3.6,1.6,0),(-6.4,3,0),(-6.2,5.6,0),(-3.4,4.4,0)],.7,'RokTerraCut')]

# --- leaves, thorns, tall grass, gnarled wood, splintered planks (sheets MB-03, MB-05)
import trimesh
MANY=lambda o:trimesh.util.concatenate([UN(m) for m in o])
def leaf_(p,d,u,l,w):
    p,d,u=[np.asarray(q,float) for q in(p,d,u)];s=np.cross(d,u);s/=np.linalg.norm(s)+1e-9
    P=[p,p+d*l*.34+s*w*.92+u*.35,p+d*l*.34-s*w*.92+u*.35,p+d*l*.68+s*w*.72+u*.1,p+d*l*.68-s*w*.72+u*.1,p+d*l-u*l*.12,p+d*l*.45-u*.55,p+d*l*.8-u*.5]
    return H_(P)
def leafball(seed,rx=15,h=26,rz=14,n=19):
    g=np.random.default_rng(seed);o=[flats((0,h*.40,0),(rx*.80,h*.44,rz*.80),40,seed)]
    for i in range(n):
        t=(i+.5)/n;y=1-t*1.12;r=np.sqrt(max(0,1-y*y));a=i*2.39996+seed;N=np.array([np.cos(a)*r,max(y,-.12),np.sin(a)*r]);C=np.array([N[0]*rx*.80,h*.40+N[1]*h*.46,N[2]*rz*.80])
        N/=np.linalg.norm(N);A=np.cross(N,[.3,1,.2]);A/=np.linalg.norm(A);B=np.cross(N,A);q0=g.uniform(0,6)
        for j in range(6): q=q0+j*1.047;D=(A*np.cos(q)+B*np.sin(q))*.90+N*.44;D/=np.linalg.norm(D);U=N-D*np.dot(N,D);U/=np.linalg.norm(U);p=C+N*.4;l=g.uniform(6.2,8.2);o.append(leaf_(p,D,U,l,l*.27))
    return [(MANY(o),'RokLeafCut')]
def crooked(P,r0,r1,seed,k=7,wig=1.2): # a branch along points, bent a little everywhere
    g=np.random.default_rng(seed);P=np.array(P,float);S=[]
    for i in range(len(P)-1):
        for t in(0,.5): S.append(P[i]+(P[i+1]-P[i])*t+(g.normal(size=3)*wig if i+t>0 else 0))
    S.append(P[-1]);R_=np.linspace(r0,r1,len(S));return [stick(S[i],S[i+1]+(S[i+1]-S[i])*.07,R_[i],R_[i+1],k) for i in range(len(S)-1)]
def thorn():
    g=np.random.default_rng(5);o=[]
    for j,(ph,a,y,z) in enumerate(((0,7,13,3),(2.1,8,14,-3),(4.0,6,9,1),(1.0,6,20,0),(3.2,7,17,4),(5.2,5,7,-4))):
        P=[(x,max(1.5,y+a*np.sin(x*.13+ph)),z+3.4*np.cos(x*.13+ph)) for x in np.linspace(-24,24,9)];o+=crooked(P,1.75-.12*j,1.35-.1*j,j,5,.7)
        for i in range(10):
            q=np.array(P[g.integers(0,9)]);d=g.normal(size=3);d[1]=abs(d[1])+.2;d[0]*=.6;d/=np.linalg.norm(d);l=g.uniform(5,10);e=q+d*l
            if abs(e[0])>24.5: continue
            o.append(stick(q,e,.8,.12,4))
            for s in(.35,.65): f=q+d*l*s;w=g.normal(size=3);w/=np.linalg.norm(w);o.append(stick(f,f+w*3,.4,.06,3))
    return [(MANY(o),'PalOldCut')]
def blades():
    g=np.random.default_rng(9);o=[]
    for i in range(26):
        a=g.uniform(0,6.28);r=6.5*np.sqrt(g.uniform());p=np.array([np.cos(a)*r,0,np.sin(a)*r]);d=np.array([np.cos(a)+.7,0,np.sin(a)*.8]);h=g.uniform(17,31);b=g.uniform(2,9);w=np.array([-d[2],0,d[0]]);w/=np.linalg.norm(w)
        C=[p+d*b*t*t+[0,h*t*(1-.10*t),0] for t in np.linspace(0,1,5)]
        for j in range(4): k0,k1=.85*(1-j/4)+.06,.85*(1-(j+1)/4)+.06;o.append(H_([C[j]+w*k0,C[j]-w*k0,C[j]+d*.28,C[j+1]+w*k1,C[j+1]-w*k1,C[j+1]+d*.2]))
    return [(MANY(o),'RokLeafCut')]
def ears():
    g=np.random.default_rng(10);o=[]
    for i in range(6):
        a=i*1.05;p=np.array([np.cos(a)*4,0,np.sin(a)*4]);d=np.array([1,0,.25*np.sin(i)]);h=30+3*(i%3);C=[p+d*(9*t*t)+[0,h*t,0] for t in np.linspace(0,1,5)]
        o+=[stick(C[j],C[j+1],.32,.28,3) for j in range(4)];q=C[-1];v=(C[-1]-C[-2]);v/=np.linalg.norm(v);v=v+[.35,-.1,0];v/=np.linalg.norm(v)
        for j in range(7):
            c=q+v*j*1.25+[0,-.012*j*j,0]
            for s in range(3): b=s*2.094+j;n=np.array([-v[1]*np.cos(b),v[0]*np.cos(b),np.sin(b)]);o.append(kite(c,(v*.8+n*.6),np.cross(v,n),2.7*(1-.06*j),.62,.45))
    return [(MANY(o),'RokEarCut')]
def bole(): # a gnarled, ridged trunk standing 48 tall, wide at the root
    T_=np.linspace(0,1,13);Rg=[]
    for t in T_:
        r=10.5+7*(1-t)**3-1.6*np.sin(t*3.1);P=[]
        for i in range(30): a=i/30*6.283;f=1+.13*np.sin(a*5+t*3.6)+.07*np.sin(a*9-t*5)+.05*np.sin(a*3+t*9);P.append((np.cos(a+t*.7)*r*f,t*48,np.sin(a+t*.7)*r*f))
        Rg.append(np.array(P))
    return [(UN(loft(Rg,False)),'RokBarkCut')]
def limb(seed): # a bare branch 46 long, lying up +y, with forks
    g=np.random.default_rng(seed);P=[(3*np.sin(y*.12+seed),y,2.5*np.cos(y*.1+seed)-2.5) for y in np.linspace(0,46,7)];o=crooked(P,4.6,1.0,seed,8,.8)
    for i,(j,s) in enumerate(((2,1),(3,-1),(4,1),(5,-1))): q=np.array(P[j]);e=q+np.array([s*(15-2*i),10,g.uniform(-7,7)]);m=(q+e)/2+[0,-2.5,0];o+=crooked([q,m,e],2.7-.4*i,.5,seed+i+7,6,.5);o+=crooked([m,m+(e-m)*.6+[s*1,6,3]],1.3,.3,seed+i+20,5,.3)
    return [(UN(U3(o)),'RokBarkCut')]
def snap(): # a plank along x, sound at -22 and splintered at +22
    o=[H_([(x,y,z) for x in(-22,9) for y,z in((-1.2,-3.3),(1.2,-3.3),(-1.2,3.3),(1.2,3.3))])];g=np.random.default_rng(4)
    for i in range(5): z=-2.7+i*1.35;l=(20,13,22,15,18)[i];o.append(H_([(8,y,z+s*.72) for y in(-1.15,1.15) for s in(-1,1)]+[(8+(l-8)*.6,y,z+s*.6) for y in(-1,1.05) for s in(-1,1)]+[(l,g.uniform(-.6,.8),z)]))
    return [(UN(U3(o)),'PalPlankCut')]
def parts5():
    o=[('shA',shard(20,60,17,.16,1)),('shB',shard(24,46,19,.10,2)),('shC',shard(15,34,13,.2,3)),('peak',shard(62,92,54,.06,5)),('dune',field(68,46,dune,'RokSandCut',18,16)),('mound',field(70,52,lambda x,z:19*max(0,1-(x*x+z*z))**.8,'RokGrassCut',14,11))]
    o+=[('fern',fern()),('vine',vine()),('fwR',blooms('RokPoppyCut',7,5)),('egg',[(flats((0,0,0),(3.4,2.1,2.7),60,3),'RokFlintCut')]),('pad',pad()),('acacia',acacia()),('crackle',crackle()),('ripple',ripple())]
    o+=[('roll',roll()),('sack',lathe([(0,5.6),(1,6.8),(5,7.4),(9,6.2),(12,3.0),(13,1.8),(14,2.0),(17,3.6)],'RokLinenCut',12)),('pack',b3(20,13,13,3.0,'RokLeatherCut',.5)),('linen',linenbox()),('cush',[soft(20,6,20,'RokLinenCut')]),('rugb',b3(20,1.2,20,.2,'RokRugCut'))]
    o+=[('spearh',spear()),('lshield',lshield()),('rshield',rshield('RokFernCut')),('bshield',rshield('RokBronzeCut')),('flag',flag()),('stake',stake()),('helm',helm()),('mail',mail()),('sword',sword()),('sling',sling()),('crook',crook()),('bucket',bucket())]
    o+=[('fleur',fleur()),('pitcher',pitcher()),('amph',amph()),('dish',dish()),('oillamp',oillamp()),('ash',patch(8,9,-.4,.5,'RokAshCut',12)),('sash',b3(20,3,1,.12,'RokRedCut')),('lyre',room.lyre())]
    o+=[('leafA',leafball(1)),('leafB',leafball(4,16,23,13.5,17)),('thorn',thorn()),('blades',blades()),('ears',ears()),('bole',bole()),('limbA',limb(1)),('limbB',limb(6)),('snap',snap())]
    return o
if __name__=='__main__': print(len(parts5()));build(parts5(),'wholeWild')
