# The animals of Jorge's sheets, second carving: smooth forms cut with real flat planes, as a knife leaves them. Millimetres; they face +z.
from beasts import *
import beasts;fs=beasts.fs
from scipy.spatial import cKDTree
def thin(V,F,n): # fewer triangles, all still facing the way they were carved
    m=trimesh.Trimesh(V,F,process=True)
    if m.volume<0: m.invert()
    r=max(0.,1-n/len(m.faces));v,f=fs.simplify(m.vertices.astype('f4'),m.faces.astype('i4'),r,agg=5);return trimesh.Trimesh(v,f,process=True)
_M=lambda m:m if isinstance(m,trimesh.Trimesh) else UN(m)
def field_(L,cut=(),k=1.4,h=.3,kc=.2):
    lo=np.min([f.b[0] for f,_ in L],0);hi=np.max([f.b[1] for f,_ in L],0);n=np.ceil((hi-lo)/h).astype(int)+1;ax=[lo[i]+np.arange(n[i])*h for i in range(3)];P=np.stack(np.meshgrid(*ax,indexing='ij'),-1);G=P.reshape(-1,3);D=None
    for f,kk in L: d=f(G);D=d if D is None else smin(D,d,kk or k)
    for f in cut: D=-smin(-D,f(G),kc)
    return D.reshape(n),lo,h,P
def mc(D,lo,h): V,F,_,_=marching_cubes(D,0.,spacing=(h,)*3);return V+lo,F[:,::-1]
def cuts(D,lo,h,P,a,seed=1,gap=1.5,only=None,most=.62): # flat planes about a across, side by side over the whole skin; a may be a function of the place
    V,F=mc(D,lo,h);N=trimesh.Trimesh(V,F,process=False).vertex_normals;A=a(V) if callable(a) else np.full(len(V),float(a));g=np.random.default_rng(seed);order=g.permutation(len(V));T=cKDTree(V);dead=np.zeros(len(V),bool);S=[]
    if only is not None: dead|=~only(V)
    for i in order:
        if dead[i]: continue
        r=A[i];S.append(i);dead[T.query_ball_point(V[i],r*gap)]=True
    E=D.copy();out=[];GR=np.stack(np.gradient(D,h),-1);GR/=np.linalg.norm(GR,axis=-1,keepdims=True)+1e-9
    for i in S:
        r=A[i];c=V[i];q=T.query_ball_point(c,r*1.12);W=V[q];d=np.linalg.norm(W-c,axis=1);ring=(d>r*.8)&(N[q]@N[i]>.2)
        if ring.sum()<6: continue
        n=N[np.array(q)[d<r*.8]].mean(0);n/=np.linalg.norm(n);dep=np.median(-((W[ring]-c)@n))
        if dep<.03: continue
        dep=min(dep,most*.62);R=r*1.45;i0=np.maximum(0,((c-R-lo)/h).astype(int));i1=np.minimum(D.shape,((c+R-lo)/h).astype(int)+2);s=tuple(slice(x,y) for x,y in zip(i0,i1));Q=P[s]-c;pl=Q@n+dep;ball=R-np.linalg.norm(Q,axis=-1);E[s]=np.maximum(E[s],np.where(GR[s]@n>.62,np.minimum(np.minimum(pl,ball),D[s]+dep*1.25+.05),-9.));out.append((c,n,dep,R))
    return E,out
def mesh(E,lo,h,n,floor=None): V,F=mc(E,lo,h);
def planes(m,a,seed=1,far=.55,turns=9,still=None,tall=.60): # gather the skin into flat planes about a across, and lay every corner where its planes meet
    from scipy.sparse import coo_matrix
    n=m.face_normals;c=m.triangles_center;w=m.area_faces+1e-9;af=a(c) if callable(a) else np.full(len(c),float(a));g=np.random.default_rng(seed)
    q=g.permutation(len(c));S=[]
    af=af*g.uniform(.80,1.35,len(c));sc=A3(1,tall,1);c=c*sc;T=cKDTree(c);free=np.ones(len(c),bool)
    for k in q:
        if free[k]: S.append(k);free[[x for x in T.query_ball_point(c[k],af[k]*.92) if n[x]@n[k]>.55]]=False
    C=c[S];N=n[S];A=af[S];lab=None
    for t in range(turns):
        d=np.full(len(c),1e9);lab=np.zeros(len(c),int)
        for k in range(len(C)):
            near=np.array(T.query_ball_point(C[k],A[k]*2.1),int)
            if not len(near): continue
            e=((c[near]-C[k])**2).sum(1)/A[k]**2*.55+((n[near]-N[k])**2).sum(1)*2.4;b=e<d[near];d[near[b]]=e[b];lab[near[b]]=k
        for k in range(len(C)):
            x=lab==k
            if x.any(): C[k]=np.average(c[x],axis=0,weights=w[x]);v=(n[x]*w[x][:,None]).sum(0);N[k]=v/(np.linalg.norm(v)+1e-9)
    ad=m.face_adjacency
    for _ in range(6): # smooth the borders: a face goes with most of its neighbours
        M=coo_matrix((np.ones(2*len(ad)),(np.r_[ad[:,0],ad[:,1]],np.r_[lab[ad[:,1]],lab[ad[:,0]]])),shape=(len(c),len(C))).tocsr();top=np.asarray(M.argmax(1)).ravel();v=np.asarray(M.max(1).todense()).ravel();lab=np.where(v>=2,top,lab)
    V=m.vertices.copy();X=V.copy();hold=np.ones(len(V)) if still is None else np.clip((still(X)-.12)/.5,0,1);F=m.faces
    pr=np.unique(np.c_[F.ravel(),np.repeat(lab,3)],axis=0)
    for t in range(3):
        for k in range(len(C)):
            x=lab==k
            if x.any(): p=V[F[x]].mean(1);C[k]=np.average(p,axis=0,weights=w[x])
        A_=np.zeros((len(V),3,3))+np.eye(3)*.05;B_=V*.05;nn=N[pr[:,1]];d=(nn*C[pr[:,1]]).sum(1);np.add.at(A_,pr[:,0],nn[:,:,None]*nn[:,None,:]);np.add.at(B_,pr[:,0],nn*d[:,None]);Y=np.linalg.solve(A_,B_[:,:,None])[:,:,0];mv=Y-X;l=np.linalg.norm(mv,axis=1);V=X+mv*(hold*np.minimum(1,far/(l+1e-9)))[:,None]
    O=m.face_normals
    for t in range(14): # where planes would fold over each other in a crease, go back towards the true skin
        f=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);f/=np.linalg.norm(f,axis=1)[:,None]+1e-12;bad=((f*O).sum(1)<.72)&(w>2e-4)
        if not bad.any(): break
        i=np.unique(F[bad]);V[i]=V[i]*.5+X[i]*.5
    return V,F
def carved(L,tris,a,cut=(),k=1.4,h=.26,kc=.2,seed=1,gap=1.45,floor=None,only=None,most=.62,far=None,calm=()):
    D,lo,h,P=field_(L,cut,k,h,kc);V,F=mc(D,lo,h);
    if not callable(a) and a<1.45: # small features stay smooth
        if floor is not None: V[:,1]=np.maximum(V[:,1],floor)
        return thin(V,F,tris),None
    m=thin(V,F,max(tris*2,3200));best=None;st=(lambda X:np.min([f(X) for f in[*cut,*calm]],0)) if len(cut) or len(calm) else None
    for t in range(9): # try several ways of cutting and keep the cleanest
        V,F=planes(m,a,seed+t*31,far or .55,still=st)
        if floor is not None: V[:,1]=np.maximum(V[:,1],floor)
        q=thin(V,F,tris);e=q.vertices[q.face_adjacency_edges];x=(np.linalg.norm(e[:,0]-e[:,1],axis=1)*np.clip((q.face_adjacency_angles-.12)/.3,0,1)).sum()
        if best is None or x<best[0]: best=(x,q)
    return best[1],None
def tones(m,pl,mat,share=.33,least=1.6,only=lambda c:True,seed=1): # some whole planes lie in a darker wood
    n=m.face_normals;ad=m.face_adjacency;ok=(n[ad[:,0]]*n[ad[:,1]]).sum(1)>.9972;P=list(range(len(n)))
    def root(x):
        while P[x]!=x: P[x]=P[P[x]];x=P[x]
        return x
    for a,b in ad[ok]: P[root(a)]=root(b)
    r=np.array([root(x) for x in range(len(n))]);g=np.random.default_rng(seed);lab=np.zeros(len(n),bool)
    for k in np.unique(r):
        w=r==k
        if m.area_faces[w].sum()>least and only(np.average(m.triangles_center[w],axis=0,weights=m.area_faces[w])) and g.random()<share: lab|=w
    o=[]
    for w,t in((~lab,mat),(lab,mat+'D')):
        if w.any(): q=m.submesh([np.where(w)[0]],append=True);o.append((trimesh.Trimesh(q.vertices,q.faces,process=False),t))
    return o
def locks(P,U,w,t,name,flip=False,power=1.9,peak=.40): # one lock of hair, a light side and a dark side meeting in a ridge
    P=np.array(P,float);n=len(P);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];Rg=[]
    for i in range(n):
        s=i/(n-1);W=w*((.50+.50*np.sin(s/peak*np.pi/2)) if s<peak else max(.012,1-((s-peak)/(1-peak))**power));H=t*(.55+.45*min(1,s/.3))*(1-.62*s**1.5) if i<n-1 else .03;o=U[i]-T[i]*(U[i]@T[i]);o/=np.linalg.norm(o);b=np.cross(T[i],o)*(-1 if flip else 1)
        Rg.append(np.array([P[i]+b*x*W+o*y*H for x,y in((-1,-.15),(-.62,.50),(.10,1.0),(.66,.42),(1,-.15),(0,-.8))]))
    F=[[],[]];m=len(Rg)
    for i in range(m-1):
        for j in range(6): a,b,c,d=i*6+j,i*6+(j+1)%6,i*6+6+j,i*6+6+(j+1)%6;F[0 if j<2 else 1]+=[(a,c,b),(b,c,d)]
    F[1]+=[(0,j+1,j) for j in range(1,5)]+[((m-1)*6,(m-1)*6+j,(m-1)*6+j+1) for j in range(1,5)]
    V=np.concatenate(Rg);q=trimesh.Trimesh(V-V.mean(0),F[0]+F[1],process=False);k_=np.repeat(np.arange(m-1),12);ax=np.array([(Rg[i].mean(0)+Rg[i+1].mean(0))/2 for i in range(m-1)])-V.mean(0);X_=trimesh.Trimesh(V-V.mean(0),[t for i in range(m-1) for j in range(6) for t in((i*6+j,i*6+6+j,i*6+(j+1)%6),(i*6+(j+1)%6,i*6+6+j,i*6+6+(j+1)%6))],process=False);bad=((X_.face_normals*(X_.triangles_center-ax[k_])).sum(1)*X_.area_faces).sum()<0
    return [trimesh.Trimesh(V,[f[::-1] for f in f_] if bad else f_,process=False) for f_ in F]
def rays(D,c,th,ph,rmax=26.): # the skin seen from inside
    U=np.c_[np.sin(th)*np.cos(ph),np.sin(ph),np.cos(th)*np.cos(ph)];a=np.zeros(len(U));b=np.full(len(U),rmax)
    for _ in range(24): m=(a+b)/2;o=D(c+U*m[:,None])<0;a=np.where(o,m,a);b=np.where(o,b,m)
    return c+U*a[:,None],U
def sdf(L,k):
    def D(P):
        d=None
        for f,kk in L: q=f(P);d=q if d is None else smin(d,q,kk or k)
        return d
    return D
def wool(L,c,rows,N,th,k=1.6,rmax=16.,tuck=1.75): # rows of overlapping, rounded curls, each with a soft swell
    c=A3(*c);D=sdf(L,k);hit=lambda t,p:rays(D,c,t,p,rmax);V,F=solid(L,k=k,h=.34);o=[thin(V,F,800)];u=np.linspace(-1,1,9);g=np.random.default_rng(2)
    for i,e in enumerate(rows):
        n=max(4,int(round(N*max(.2,np.cos(e))**.8)));H=(rows[i]-rows[i-1]) if i else rows[1]-rows[0]
        for j in range(n):
            t0=(j+.5*(i%2)+g.uniform(-.06,.06))/n*2*np.pi;w=np.pi/n*1.12;arc=np.sqrt(np.maximum(0,1-u*u*.98));G=[];z=th*g.uniform(.88,1.12)
            for f,h in((tuck,-.3),(1.15,.40*z),(.62,.86*z),(.22,1.08*z),(.0,.80*z),(-.05,-.35)):
                p,U=hit(t0+u*w*(1 if f<1.2 else .88),e-.52*H*arc*(1.-min(1,max(0,f)/tuck))+f*H);G.append(p+U*((h*(1-.55*u**4)) if h>0 else np.full(9,h))[:,None])
            Q=[]
            for r in range(5):
                for q in range(8): a,b,c_,d=r*9+q,r*9+q+1,r*9+9+q,r*9+10+q;Q+=[(a,c_,b),(b,c_,d)]
            m=trimesh.Trimesh(np.concatenate(G),Q,process=False)
            if (m.face_normals*(m.triangles_center-c)).sum(1)[16:64].mean()<0: m.invert()
            o.append(m)
    return trimesh.util.concatenate(o)
def lids(c,r,z,tilt=.3,iris='BeastEye',mat='BeastNose',tall=1.): # an almond eye under a heavy lid
    o=[[],[],[]]
    for s in(-1,1):
        ca,sa=np.cos(tilt),np.sin(tilt);pl=lambda q,dy=0,dz=0:np.c_[s*(c[0]+q[:,0]*ca-q[:,1]*sa),c[1]+dy+q[:,0]*sa+q[:,1]*ca,c[2]+dz+q[:,2]-z*q[:,0]]
        o[0].append(H_(pl(fib(30)*[r*1.22,r*.66*tall,r*.40],.10*r)));o[1].append(H_(pl(fib(34)*[r*.98,r*.46*tall,r*.46],-.02,.10*r)));o[2].append(H_(pl(fib(24)*[r*.34,r*.40,r*.20]+[-.10*r,.03*r,.40*r],0,.08*r)))
    return [(MANY(o[0]),mat),(MANY(o[1]),iris),(MANY(o[2]),mat)]
def paw(x,z,w,h,l,toes=3,deep=.36,tris=900): # a broad foot with its toes cut apart
    q_=lambda d:np.sqrt(1-(d/w)**2*.95);t=[cap((x+d*A[0],h*(.86+(A[1]-.86)*q_(d)),z+.35+l*A[2]*q_(d)),(x+d*B_[0],h*(.86+(B_[1]-.86)*q_(d)),z+.35+l*B_[2]*q_(d)),deep*.7,deep) for d in np.linspace(-w*(.36 if toes<4 else .5),w*(.36 if toes<4 else .5),toes-1) for A,B_ in(((.9,1.78,.40),(1.05,1.36,.86)),((1.05,1.36,.86),(1.15,.0,1.10)))];V,F=solid([(ell((x,h*.86,z+.35),(w,h,l)),0),(ell((x,h*1.35,z-l*.35),(w*.88,h*1.15,l*.62)),0)],t,k=.6,h=.15,kc=.10);V[:,1]=np.maximum(V[:,1],0.);return thin(V,F,tris)
def cat(male=True):
    B=[(ell((0,13.0,-1.4),(5.2,6.0,6.0),.75),0),(ell((0,7.6,-7.2),(5.3,6.9,5.6)),0),(ell((0,16.2,3.0),(5.5,5.6,4.7) if not male else (5.0,5.2,4.4),.3),0),(cap((0,17,4.4),(0,23.6,6.0),4.7,3.8),2.),(ell((0,14.6,5.4),(4.0,4.2,2.7)),0)]
    for s in(-1,1):
        B+=[(ell((s*4.2,15.6 if not male else 13.8,3.4),(2.6,4.4,3.3) if not male else (2.2,3.4,2.7)),.9),(cap((s*3.9,13.6,3.8),(s*3.2,8.6,3.7),2.35,1.95),.8),(ell((s*3.6,11.0,2.5),(1.5,2.4,1.5)),.6),(cap((s*3.2,8.6,3.8),(s*3.0,2.2,4.4),1.9,1.6),.7)]
        B+=[(ell((s*5.4,6.7,-5.0),(2.9,5.7,5.4),-.25),.18),(cap((s*5.7,3.4,-3.8),(s*5.4,1.9,.2),2.0,1.5),.45)]
    if male:
        m,pl=carved(B,3000,lambda V:np.where(V[:,1]<8.5,2.6,3.7)+1.0*(V[:,2]<-2),k=1.5,seed=5,floor=.05,gap=1.22,most=.9)
        g=np.random.default_rng(3);o=tones(m,pl,'BeastTan',.0,2.2,lambda c:abs(c[0])>1.6 and c[1]>4)
    else: # one block from nose to tail
        H=[(ell((0,27.0,8.0),(3.9,3.6,4.1)),0),(cap((0,28.1,10.0),(0,26.2,14.6),1.8,1.15,1.3),.6),(ell((0,25.1,11.0),(2.8,2.1,2.8)),.8)]
        for s in(-1,1): H+=[(ell((s*2.5,25.2,8.9),(1.8,2.3,2.3)),.45),(cap((s*.62,27.75,12.9),(s*2.95,28.95,10.7),.66,.58),.28)]
        B+=[(f,q or 1.6) for f,q in H]+[(cap((0,24.4,6.4),(0,20,4.8),3.7,4.6),1.8)]
        m,pl=carved(B,4600,lambda V:np.where(V[:,1]<8.5,2.6,3.7)*np.where((V[:,1]>23.5)&(V[:,2]>4),np.where(V[:,2]>10,.42,.64),1.)+1.0*(V[:,2]<-2),[ell((s*1.95,27.0,12.6),(1.35,.66,1.0)) for s in(-1,1)],k=1.5,h=.24,kc=.25,seed=5,floor=.05,calm=[ell((s*1.9,28.2,11.8),(1.9,1.0,2.2)) for s in(-1,1)]+[ell((0,26.1,14.6),(1.7,1.3,2.4))]);o=[(m,'BeastTan')]
    o.append((trimesh.util.concatenate([paw(s*x,z,w,1.65,l) for s in(-1,1) for x,z,w,l in((3.0,5.6,2.15,3.1),(5.35,1.7,2.05,3.4))]),'BeastPale'))
    tl=[(1.5,2.6,-11.4),(-3,1.9,-13.2),(-7.4,1.6,-11.4),(-9.7,1.5,-7.4),(-10.1,1.45,-3.6)];Pq=np.array([np.array([np.interp(t,range(5),[p[k] for p in tl]) for k in range(3)]) for t in np.linspace(0,4,13)]);Pq[1:-1]=(Pq[:-2]+2*Pq[1:-1]+Pq[2:])/4
    m,_=carved([(cap(a,b,2.0-.075*i,1.93-.075*i),.5) for i,(a,b) in enumerate(zip(Pq,Pq[1:]))],700,1.5,k=.5,h=.22,floor=.05,gap=1.4);o.append((m,'BeastTan'))
    K=[]
    for q in range(7):
        a=q/7*6.283;P=[];Un=[]
        for j in range(9): s=j/8;r=1.35*(1-.9*s)+.1;P.append((-10.1+.5*s+np.cos(a)*r*.85,max(.35,1.45-.25*s+np.sin(a)*r*.85),-4.2+6.6*s));Un.append(A3(np.cos(a),np.sin(a),.1))
        K+=locks(P,Un,1.0,.55,'x',power=2.4)
    o+=[(trimesh.util.concatenate(K[0::2]),'BeastManeL'),(trimesh.util.concatenate(K[1::2]),'BeastMane')]
    if male:
        H=[(ell((0,27.0,8.0),(3.9,3.6,4.1)),0),(cap((0,28.1,10.0),(0,26.2,14.6),1.8,1.15,1.3),.6),(ell((0,25.1,11.0),(2.8,2.1,2.8)),.8)]
        for s in(-1,1): H+=[(ell((s*2.5,25.2,8.9),(1.8,2.3,2.3)),.45),(cap((s*.62,27.75,12.9),(s*2.95,28.95,10.7),.66,.58),.28)]
        m,pl=carved(H,2000,lambda V:np.where(V[:,2]>10,1.5,2.4),[f for s in(-1,1) for f in [ell((s*1.95,27.0,12.6),(1.35,.66,1.0))]],k=1.,h=.2,kc=.25,gap=1.2,seed=2,most=.9,calm=[ell((s*1.9,28.2,11.8),(1.9,1.0,2.2)) for s in(-1,1)]+[ell((0,26.1,14.6),(1.7,1.3,2.4))]);o+=tones(m,pl,'BeastTan',.0,.9,lambda c:abs(c[0])>2.2)
    mouth=[cap((0,24.15,16.2),(s*2.2,23.5,12.8),.13,.16) for s in(-1,1)]+[cap((0,25.5,15.9),(0,24.1,15.9),.14,.14)]
    m,_=carved([(ell((s*1.0,24.85,13.6),(1.45,1.25,1.95)),.8) for s in(-1,1)]+[(ell((0,24.6,13.7),(1.55,1.0,2.0)),.7),(ell((0,23.15,12.9),(1.65,1.05,2.05)),.45)],1100,.8,mouth,k=.4,h=.14,kc=.16,gap=1.5);o.append((m,'BeastPale'))
    V,F=solid([(ell((0,26.15,15.25),(1.12,.60,.70)),0),(cap((0,25.8,15.6),(0,25.0,15.6),.46,.16),.3)],h=.12);o.append((thin(V,F,220),'BeastNose'));o+=lids((1.86,27.02,12.05),1.0,.34,.34)
    e=[]
    for s in(-1,1):
        c=A3(s*3.75,29.5,6.9) if male else A3(s*3.55,29.7,6.4);V,F=solid([(ell((0,.05,0),(1.55,1.65,.82)),0),(ell((s*.15,.95,-.1),(.95,1.15,.55)),.5),(ell((-s*.8,-1.3,0),(1.4,1.2,1.0)),.6)],[ell((s*.08,.12,.95),(1.02,1.22,.98))],k=.6,h=.14);a=s*.62;z=-s*.22;V=np.c_[V[:,0]*np.cos(z)-V[:,1]*np.sin(z),V[:,0]*np.sin(z)+V[:,1]*np.cos(z),V[:,2]];V=np.c_[V[:,0]*np.cos(a)+V[:,2]*np.sin(a),V[:,1],-V[:,0]*np.sin(a)+V[:,2]*np.cos(a)]+c;e.append(thin(V,F,520))
    o.append((trimesh.util.concatenate(e),'BeastTan'))
    if male:
        core=[(ell((0,25.9,4.4),(5.0,5.2,4.2)),0),(ell((0,18.8,4.6),(5.3,6.2,4.0),.15),2.),(ell((0,20.6,.4),(5.4,6.2,4.6),.4),2.)];D=sdf(core,1.5);V,F=solid(core,h=.4);t=thin(V,F,600);K=[[],[trimesh.Trimesh(t.vertices,t.faces,process=False)]];C=A3(0,21.6,2.6)
        def out(p,h):
            for _ in range(6): e_=.05;G=np.array([D((p+d)[None])[0]-D((p-d)[None])[0] for d in np.eye(3)*e_])/(2*e_);G/=np.linalg.norm(G)+1e-9;p=p+G*(h-D(p[None])[0])
            return p,G
        def flow(p,l,w,hb,t,tip=.5,curl=0.,sink=.2,n=15): # one lock, laid along the way the hair falls
            p,G=out(p,sink);Q=[p];U_=[G]
            for j in range(1,n):
                s=j/(n-1);top=np.clip((p[1]-19)/9,0,1);fr=np.clip((p[2]-2.5)/5,0,1)*(1-top);sd=np.clip(abs(p[0])/5,0,1);d=A3(0,-.30-.85*(1-top)-.15*sd,-(1-fr)*(.35+.75*top));d[0]-=np.sign(p[0])*.55*fr*min(1,abs(p[0])/1.5);d[0]+=np.sign(p[0])*.22*top*sd;d-=G*(d@G);d/=np.linalg.norm(d)+1e-9;d+=np.cross(d,G)*curl*np.sin((s-.12)*6.0);x=min(1,s/.32);p,G=out(p+d/np.linalg.norm(d)*l/(n-1),sink+(hb-sink)*x*x*(3-2*x)+tip*s*s);Q.append(p);U_.append(G)
            a,b=locks(Q,U_,w,t,'x',flip=p[0]<0);K[0].append(a);K[1].append(b)
        for r,(al,N,l,w,hb) in enumerate(((148,7,9.0,2.5,.5),(122,10,10.0,2.5,1.0),(97,13,10.4,2.4,1.6),(73,14,10.0,2.2,2.2))):
            for i in range(N):
                a=(i+.5*(r%2))/N*2*np.pi;q=np.radians(al)
                if r==3 and np.cos(a)<-.25: continue
                flow(C+A3(np.sin(a)*np.sin(q),np.cos(a)*np.sin(q),np.cos(q))*8.5,l*g.uniform(.94,1.08),w*g.uniform(.95,1.06),hb,1.15,curl=(.42 if np.sin(a)>0 else -.42)*(abs(np.sin(a))>.15))
        for i in range(12): # the ring that frames the face, sweeping back
            a=-2.05+i*(4.1/11);p=A3(np.sin(a)*4.0,26.0+np.cos(a)*4.1,7.6-.9*(np.cos(a)>.4));flow(p,9.6 if abs(a)<1.3 else 10.6,1.95,2.5 if abs(a)>.3 else 2.0,1.2,tip=.7,curl=(.38 if a>0 else -.38)*(abs(a)>.25),sink=.9)
        for x,y0,l,hb in((-4.6,21.6,9.0,1.5),(4.6,21.6,9.0,1.5),(-2.9,22.6,10.4,1.9),(2.9,22.6,10.4,1.9),(-1.25,23.0,11.6,2.3),(1.25,23.0,11.6,2.3),(-2.6,18.6,8.2,1.2),(2.6,18.6,8.2,1.2),(0,20.6,12.2,2.9)):
            p,G=out(A3(x,y0,9.0),.5);Q=[p];U_=[G]
            for j in range(1,15): s=j/14;p=p+A3(-x*.052*(1-.3*s)+.13*np.sin(s*6.2)*np.sign(x),-l/14,0);xq=min(1,s/.3);p,G=out(p,.5+(hb-.5)*xq+.5*s*s);Q.append(p);U_.append(G)
            a,b=locks(Q,U_,1.95,1.2,'x',flip=x<0);K[0].append(a);K[1].append(b)
        o+=[(trimesh.util.concatenate(K[0]),'BeastManeL'),(trimesh.util.concatenate(K[1]),'BeastMane')]
    return o
def sheep2(lamb=False,plain=False): # plain: without eyes, ears and legs
    o=[];Y=13.4 if not lamb else 12.2;R=(6.4,6.3,9.0) if not lamb else (4.5,4.6,6.2);hz=7.0 if not lamb else 5.0;hy=22.4 if not lamb else 20.4;q=1. if not lamb else .94
    body=[(ell((0,Y,-.8),R),0),(ell((0,Y+.6,R[2]*.42),(R[0]*.94,R[1]*.98,R[2]*.55)),0),(cap((0,Y+2.0,hz-1.6),(0,hy-2.4,hz-.6),R[0]*.66,2.7*q),2.0)]+[(ell((sx*R[0]*.52,Y-R[1]*.66,z),(2.4*q,2.5*q,2.6*q)),1.2) for sx in(-1,1) for z in(R[2]*.50,-R[2]*.66)]
    o.append((wool(body,(0,Y+.4,-.4),[-.95,-.62,-.30,.02,.34,.66,.98,1.28],12 if not lamb else 10,1.02*q),'LeafWool'))
    o.append((wool([(ell((0,hy-.1,hz-.2),(2.6*q,2.5*q,2.9*q)),0),(ell((0,hy-1.9,hz-1.2),(2.7*q,2.5*q,2.5*q)),0)],(0,hy-.9,hz-.4),[-.10,.42,.90,1.32],8,.66*q,k=.8,rmax=8.),'LeafWool'))
    m,_=carved([(ell((0,Y-.2,-R[2]-1.0),(1.15*q,2.7*q,1.15*q),.22),0)],320,1.1,h=.18,gap=1.4);o.append((m,'LeafWool'))
    f=lambda x,y,z:(x*q,hy+(y-22.4)*q,hz+(z-7.0)*q);fc=H_([f(*p) for p in((-2.2,22.6,9.0),(2.2,22.6,9.0),(-1.05,23.0,9.9),(1.05,23.0,9.9),(-2.5,20.8,8.6),(2.5,20.8,8.6),(-1.4,21.0,11.25),(1.4,21.0,11.25),(-2.0,18.7,8.9),(2.0,18.7,8.9),(-1.35,17.2,12.45),(1.35,17.2,12.45),(-1.25,16.0,11.9),(1.25,16.0,11.9),(-.8,15.7,11.0),(.8,15.7,11.0),(-.8,17.6,13.0),(.8,17.6,13.0),(-.7,16.2,12.7),(.7,16.2,12.7))])
    nt=[];dk=[]
    for sx in(-1,1):
        n=A3(sx*.80,.18,.56);P=[A3(*f(sx*x,y,z)) for x,y,z in((1.66,21.45,10.05),(2.12,20.55,9.35),(1.60,20.62,10.75))];plain or (nt.append(H_([p+n*d for p in P for d in(-.55,.8)])),dk.append(H_([p-n*d for p in P for d in(.24,.6)])))
        nt.append(UN(cap_h(f(sx*.55,17.0,13.1),f(sx*.95,16.6,12.4),.16*q)));nt.append(UN(cap_h(f(0,16.35,13.0),f(sx*1.4,16.5,11.6),.12*q)))
    o+=[(UN(U3([fc])-U3([m if not isinstance(m,trimesh.Trimesh) else H_(m.vertices) for m in nt])),'ClothFace')]+([] if plain else [(MANY(dk),'BeastNose')])
    if plain is True: return o
    e=[]
    for sx in(-1,1):
        V,F=solid([(ell(f(sx*4.8,21.2,7.6),(2.35*q,1.25*q,.80*q)),0),(ell(f(sx*2.9,21.7,7.6),(1.4*q,.8*q,.7*q)),.5)],[ell(f(sx*5.0,20.9,8.75),(1.7*q,.75*q,.75*q))],h=.16);w=(np.abs(V[:,0])-2.4)/4.6;V[:,1]-=1.25*np.clip(w,0,1)**1.2;V[:,2]+=.5*np.clip(w,0,1);e.append(thin(V,F,320))
        for z in(R[2]*.50,-R[2]*.66):
            x=sx*R[0]*.52;t=Y-R[1]*.72;m,_=carved([(cap((x,t,z),(x,4.0*q,z),1.7*q,1.3*q),0),(ell((x,t-2.4*q,z+.15),(1.6*q,1.2*q,1.55*q)),.4),(cap((x,2.9*q,z),(x,2.2*q,z+.1),1.55*q,1.5*q),.2),(ell((x,.9*q,z+.35),(1.62*q,1.3*q,1.95*q)),.3)],560,1.0,[] if plain=='eyes' else [cap((x,2.0,z+2.3),(x,-.6,z+1.2),.24,.26)],k=.4,h=.17,kc=.12,floor=0.,gap=1.5);e.append(m)
    o.append((trimesh.util.concatenate(e),'ClothFace'));return o
def cap_h(a,b,r): a,b=A3(*a),A3(*b);return H_(np.r_[fib(14)*r+a,fib(14)*r+b])
def bear2():
    B=[(ell((0,17.4,2.4),(8.2,8.2,7.4)),0),(ell((0,16.4,-5),(7.7,7.7,8)),0),(ell((0,15.6,-12.2),(8.4,8.5,6.9)),0),(ell((0,21.6,1.8),(4.8,4.2,5.0)),0),(cap((0,19.6,5.5),(0,19.4,11),6.2,4.9),1.6)]
    for s,a,b in((-1,1.6,-1.2),(1,-.6,1.0)):
        B+=[(ell((s*6.4,15,3.2),(3.9,6.6,4.9)),1.),(cap((s*6.4,12,3.4),(s*6.3,4.4,3.6+a),4.0,3.05),.8),(ell((s*6.2,12.4,-12.2),(4.1,6.6,5.4)),.8),(cap((s*6.2,9.6,-12.0),(s*6.2,4.2,-13.0+b),4.0,2.9),.8)]
    B+=[(ell((0,17.4,-19.0),(1.8,2.0,1.9)),.25)];m,pl=carved(B,3800,lambda V:np.where(V[:,1]<8,1.9,2.6),k=1.8,h=.3,floor=.05,gap=1.18,seed=4,most=.9);g=np.random.default_rng(5);o=tones(m,pl,'BeastBear',.34,1.6)
    P=[];Cw=[]
    for s,a,b in((-1,1.6,-1.2),(1,-.6,1.0)):
        for x,z,l in((6.3,4.6+a,4.3),(6.2,-12.0+b,4.2)):
            P.append(paw(s*x,z,3.35,2.35,l,toes=5,deep=.34,tris=1100));Cw+=[H_(np.r_[fib(12)*.42+[s*x+d,1.35,z+l*.92-.10*d*d*.3],[[s*x+d*1.08,.25,z+l*1.18-.10*d*d*.3]]]) for d in np.linspace(-2.45,2.45,5)]
    o+=[(trimesh.util.concatenate(P),'BeastBear')]
    return o+bearhead(A3(0,19.6,12.0))
def bearhead(c,q=1.): # the same head for both bears, about its middle c
    H=[(ell((0,0,0),(5.0,4.5,4.4)),0),(ell((0,-1.6,2.2),(3.5,3.0,3.0)),1.)]+[(ell((s*3.2,-1.7,-.2),(2.2,2.8,2.7)),.6) for s in(-1,1)]+[(cap((s*1.1,1.5,3.6),(s*3.2,1.8,2.0),.62,.55),.4) for s in(-1,1)]
    m,pl=carved(H,1500,1.7,[ell((s*2.35,.35,4.0),(.85,.55,.8)) for s in(-1,1)],k=1.2,h=.22,kc=.25,gap=1.18,seed=7,most=.9);o=tones(m,pl,'BeastBear',.3,.9)
    m,_=carved([(cap((0,-1.3,2.8),(0,-3.0,6.6),2.35,1.7,1.12),0),(ell((0,-3.8,4.6),(1.9,1.2,2.6)),.5),(cap((0,.5,3.5),(0,-1.5,6.4),1.0,1.05),.5)],800,1.3,[cap((0,-3.75,8.6),(s*2.2,-3.9,4.4),.13,.16) for s in(-1,1)],k=.6,h=.18,kc=.14,gap=1.3);o.append((m,'BeastPale'))
    V,F=solid([(ell((0,-1.95,7.9),(1.35,.92,.95)),0),(cap((0,-2.6,8.3),(0,-3.4,8.2),.34,.14),.3)],[ell((s*.72,-2.1,8.75),(.30,.24,.4)) for s in(-1,1)],h=.12,kc=.08);o.append((thin(V,F,320),'BeastNose'));o+=lids((2.42,.35,3.42),.74,.42,.10)
    e=[];r=[]
    for s in(-1,1): V,F=solid([(ell((s*4.25,3.4,-1.6),(1.9,2.0,1.15)),0),(ell((s*3.5,2.0,-1.6),(1.6,1.5,1.3)),.6)],[ell((s*4.35,3.45,-.4),(1.2,1.3,1.0))],k=.6,h=.16);e.append(thin(V,F,520))
    o.append((trimesh.util.concatenate(e),'BeastBear'));o.append((MANY([H_(fib(30)*[1.15,1.25,.22]+[s*4.32,3.42,-1.12]) for s in(-1,1)]),'BeastPale'))
    return [(trimesh.Trimesh(m.vertices*q+c,m.faces,process=False),t) for m,t in o]
def bearsit(): # seated, hands on his feet, round as his base
    B=[(ell((0,8.6,-1.6),(10.0,8.6,8.8)),0),(ell((0,16.4,-.6),(8.0,8.4,7.0),.16),2.4),(ell((0,22.6,1.2),(6.2,5.6,5.6)),2.0)]
    for s in(-1,1): B+=[(ell((s*7.2,5.4,1.2),(4.3,5.4,6.8),.12),.35),(ell((s*2.7,2.2,5.8),(2.6,2.2,2.6)),.5),(ell((s*5.9,17.0,2.0),(3.4,5.2,3.8)),1.1),(cap((s*5.8,15.0,3.6),(s*3.2,8.0,8.0),2.75,2.15),.5)]
    B+=[(ell((0,3.0,-8.9),(1.75,1.75,1.6)),.25)]
    m,pl=carved(B,3400,lambda V:np.where(V[:,2]>4,2.1,3.1),k=1.6,h=.28,floor=.05,gap=1.2,seed=9,most=1.);o=tones(m,pl,'BeastBear',.34,1.8);P=[]
    for s in(-1,1):
        t=[cap((s*2.6+d,6.6,10.7),(s*2.6+d*1.15,3.0,10.1),.22,.34) for d in(-.75,0,.75)];V,F=solid([(ell((s*2.6,5.6,8.7),(1.95,2.7,1.75),-.2),0),(cap((s*3.1,8.0,8.0),(s*2.8,6.4,8.5),2.1,1.95),.5)],t,k=.5,h=.15,kc=.10);P.append(thin(V,F,900))
    o.append((trimesh.util.concatenate(P),'BeastBear'));return o+bearhead(A3(0,26.0,3.6),.98)
DB=[(ell((0,21.6,-4),(5.3,5.7,10.2)),0),(ell((0,22.6,-11),(5.2,5.7,5.0)),0),(ell((0,21.4,3.6),(4.7,5.9,4.7)),0)]
def donkey2():
    L=list(DB)+[(cap((0,23.5,5.4),(0,31.8,11.2),4.3,3.1,.82),1.8)];legs_=((-1,2.6,-1.6),(1,-.4,1.4))
    for s,a,b in legs_:
        L+=[(ell((s*3.1,20.4,3.8),(2.5,4.8,3.2)),1.),(cap((s*3.3,17.4,3.8),(s*3.3,11.2,4.2+a*.7),2.4,1.55),.9),(ell((s*3.3,10.4,4.5+a*.8),(1.75,1.8,1.8)),.5),(cap((s*3.3,9.8,4.2+a*.8),(s*3.3,4.6,3.7+a),1.45,1.2),.4),(ell((s*3.3,4.0,3.8+a),(1.6,1.35,1.7)),.4)]
        L+=[(ell((s*3.2,19.2,-11.4),(2.9,5.6,4.4)),1.),(cap((s*3.3,15.6,-11.0),(s*3.2,11.2,-13.0+b*.6),2.7,1.65),.9),(ell((s*3.2,10.9,-13.2+b*.6),(1.6,2.0,1.9)),.4),(cap((s*3.2,10.2,-13.2+b*.6),(s*3.2,4.6,-12.0+b),1.4,1.2),.4),(ell((s*3.2,4.0,-11.9+b),(1.6,1.35,1.7)),.4)]
    m,pl=carved(L,4200,lambda V:np.where(V[:,1]<13,1.9,3.0),k=1.6,h=.26,gap=1.2,seed=6,floor=2.2,most=.9);c=m.triangles_center;n=m.face_normals;pale=((n[:,1]<-.45)&(c[:,1]<18.6)&(c[:,1]>14)&(np.abs(c[:,0])<4.4)&(c[:,2]<4)&(c[:,2]>-10.5))&False;o=[];yb=m.vertices[(np.abs(m.vertices[:,0])<1.2)&(np.abs(m.vertices[:,2]+4)<2)][:,1].min()
    q=m.submesh([np.where(~pale)[0]],append=True);o+=tones(q,pl,'BeastAss',.33,1.8);V,F=solid([(ell((0,yb+2.35,-4.0),(3.9,2.75,6.6)),0)],h=.25);o.append((thin(V,F,260),'BeastAssP'))
    h=[]
    for s,a,b in legs_:
        for x,z in((3.3,3.9+a),(3.2,-11.8+b)): h.append(UN(H_([(s*x+r*np.cos(t)*.95,y,z+.35*(y<1)+r*np.sin(t)*1.12) for y,r in((0,2.15),(.5,2.2),(3.4,1.72)) for t in np.arange(12)*.5236])-U3([H_(bxp(s*x,z+2.9))])))
    o.append((trimesh.util.concatenate(h),'BeastDark'))
    H=[(ell((0,32.8,12.0),(3.3,3.6,3.8)),0),(ell((0,30.0,13.6),(2.7,3.5,3.0)),.9),(cap((0,32.4,14.0),(0,27.4,17.2),2.3,2.0),.9)]+[(cap((s*1.5,34.0,15.0),(s*3.0,33.8,13.3),.5,.45),.35) for s in(-1,1)]
    m,pl=carved(H,1500,1.6,[ell((s*2.55,31.7,15.35),(.85,.62,.95)) for s in(-1,1)],k=1.2,h=.2,kc=.22,gap=1.2,seed=3,most=.9,calm=[ell((s*2.3,33.6,14.4),(1.4,.9,1.6)) for s in(-1,1)]);o+=tones(m,pl,'BeastAss',.3,.9)
    m,_=carved([(ell((0,26.6,17.7),(2.45,2.45,2.5)),0),(ell((0,25.2,17.6),(2.1,1.6,2.3)),.4)],900,1.3,[ell((s*1.15,26.9,20.05),(.34,.52,.45)) for s in(-1,1)]+[cap((0,24.9,20.4),(s*2.2,25.2,17.6),.14,.18) for s in(-1,1)],k=.5,h=.17,kc=.14,gap=1.4);o.append((m,'BeastAssP'));o.append((MANY([H_(fib(20)*[.32,.46,.3]+[s*1.12,26.9,19.72]) for s in(-1,1)]),'BeastNose'))
    o+=lids((2.62,31.75,15.15),.92,.72,-.05,'BeastNose','BeastAssP',1.75)[:2]
    e=[[],[],[]]
    for s in(-1,1):
        V,F=solid([(ell((0,4.2,0),(1.75,5.0,1.0)),0),(ell((0,.4,0),(1.3,1.6,1.0)),.6)],[ell((0,4.5,1.15),(1.12,4.1,1.0))],k=.6,h=.17);t=thin(V,F,700);z=-s*.24;a=s*.30;W=np.asarray(t.vertices)
        def pl_(W): W=np.c_[W[:,0]*np.cos(a)+W[:,2]*np.sin(a),W[:,1],-W[:,0]*np.sin(a)+W[:,2]*np.cos(a)];return np.c_[W[:,0]*np.cos(z)-W[:,1]*np.sin(z),W[:,0]*np.sin(z)+W[:,1]*np.cos(z),W[:,2]]+[s*1.95,35.2,10.6]
        y=t.triangles_center[:,1];fz=t.face_normals[:,2];inn=(np.abs(t.triangles_center[:,0])<1.05)&(fz>.55)&(y>1.0)&(y<7.6)&(t.triangles_center[:,2]<.55)
        for k_,d_ in((0,-1),(2,1)): q=t.slice_plane([0,7.2,0],[0,d_,0]);e[k_].append(trimesh.Trimesh(pl_(np.asarray(q.vertices)),q.faces,process=False))
        q=H_(fib(60)*[.98,3.7,.20]+[0,4.35,.24]);q=_M(q).slice_plane([0,7.2,0],[0,-1,0]);e[1].append(trimesh.Trimesh(pl_(np.asarray(q.vertices)),q.faces,process=False))
    o+=[(trimesh.util.concatenate(e[0]),'BeastAss'),(trimesh.util.concatenate(e[1]),'BeastAssP'),(trimesh.util.concatenate(e[2]),'BeastDark')]
    K=[]
    for i in range(11): # the mane, cut in blocks
        t=i/10;p=A3(0,36.2-9.6*t-1.2*np.sin(t*3.1),9.8-9.0*t);d=A3(0,.80,-.62-.0*t);d/=np.linalg.norm(d);u=np.cross(d,[1,0,0]);l=3.3+.9*np.sin(t*3.1);K.append(H_([p+d*y+A3(sx*w,0,0)+u*sz*.50 for y,w in((-1.6,.9),(l*.8,1.0),(l,.62)) for sx in(-1,1) for sz in(-1,1)]))
    o.append((MANY(K),'BeastDark'));Q=[]
    for i,(x,a) in enumerate(((-.8,-.8),(.8,.8),(0,0),(-.45,2.6),(.45,-2.6))):
        P=[];Un=[]
        for j in range(12): s=j/11;P.append((x*(1-s*.6)*1.1,25.6-1.2*s-15.4*s,-15.4-3.2*np.sin(min(1,s*1.5)*1.5)+1.2*s*s+(.6 if i>2 else -.3)*(1-s)));Un.append(A3(np.sin(a),.1,-np.cos(a)))
        Q+=locks(P,Un,1.25,.95,'x',power=2.6,peak=.62)
    o.append((trimesh.util.concatenate(Q),'BeastDark'));return o
def bxp(x,z): return [(x+a,y,z+b) for a in(-.16,.16) for y in(-.5,3.6) for b in(-1.1,1.)]
def pack(): # blanket, saddle, girth, halter and two sacks of bread for the road
    D=sdf(DB+[(ell((s*3.2,19.2,-11.4),(2.9,5.6,4.4)),1.) for s in(-1,1)]+[(ell((s*3.1,20.4,3.8),(2.5,4.8,3.2)),1.) for s in(-1,1)],1.6);M={};add=lambda n,m:M.setdefault(n,[]).append(_M(m))
    def at(a,z,h): # a point on the back: a from the top round the side, z along
        c=np.c_[np.zeros(len(a)),np.full(len(a),21.6),z];U_=np.c_[np.sin(a),np.cos(a),np.zeros(len(a))];lo=np.zeros(len(a));hi=np.full(len(a),14.)
        for _ in range(24): m=(lo+hi)/2;i=D(c+U_*m[:,None])<0;lo=np.where(i,m,lo);hi=np.where(i,hi,m)
        return c+U_*(lo+h)[:,None]
    def slab_(a0,a1,z0,z1,h0,h1,n,na=4,nz=3): # a patch of cloth lying on the back
        A,Z=np.meshgrid(np.linspace(a0,a1,na+1),np.linspace(z0,z1,nz+1),indexing='ij');A=A.ravel();Z=Z.ravel();T_=at(A,Z,h1);B_=at(A,Z,h0);W=nz+1;F=[];K=len(A)
        for i in range(na):
            for j in range(nz): a,b,c,d=i*W+j,i*W+j+1,i*W+W+j,i*W+W+j+1;F+=[(a,b,c),(b,d,c),(K+a,K+c,K+b),(K+b,K+c,K+d)]
        for L_ in([i*W for i in range(na+1)],[i*W+nz for i in range(na,-1,-1)],[na*W+j for j in range(nz+1)],[j for j in range(nz,-1,-1)]):
            for p,q in zip(L_,L_[1:]): F+=[(p,q,K+p),(q,K+q,K+p)]
        m=trimesh.Trimesh(np.r_[T_,B_],F,process=False);m.fix_normals();add(n,m)
    Z0,Z1=-11.4,1.4;slab_(-1.72,1.72,Z0,Z1,.1,.75,'BeastCream',26,9)
    for s in(-1,1):
        for a0,a1,h,n in((.50,.62,1.0,'BeastRed'),(1.56,1.68,1.0,'BeastRed'),(1.02,1.08,1.0,'BeastRed'),(1.44,1.49,1.0,'BeastRed')): slab_(s*a0,s*a1,Z0+.5,Z1-.5,.5,h,n,2,9)
        for a0,a1 in((.36,.42),(.70,.76)): slab_(s*a0,s*a1,Z0+.5,Z1-.5,.5,.95,'BeastBlue',1,9)
        for z0,z1 in((Z0,Z0+.55),(Z1-.55,Z1)): slab_(0,s*1.72,z0,z1,.3,1.15,'BeastCream',14,1)
        slab_(s*1.70,s*1.78,Z0,Z1,.0,1.2,'BeastCream',1,10)
        for i,z in enumerate(np.linspace(Z0+1.7,Z1-1.7,5)): # woven diamonds, a light one in each
            f=lambda r,h:at(np.array([s*(1.26+t*r*.135) for t in(0,1,0,-1)]),np.array([z+t*r*1.12 for t in(1,0,-1,0)]),h);add('BeastBlue',H_(np.r_[f(1,.5),f(1,1.05)]));add('BeastCream',H_(np.r_[f(.42,.6),f(.42,1.25)]))
        for i,z in enumerate((Z0+1.0,Z0+2.9,Z0+4.8,Z1-4.8,Z1-2.9,Z1-1.0)):
            p=at(np.array([s*1.79]),np.array([z]),.5)[0];n=('BeastRed','BeastCream','BeastBlue')[i%3];T_=lo_([(-3.0,.95),(-1.0,.75),(-.75,.34),(-.35,.50),(.0,.42),(.35,.12)],10);add(n,T_.translate(tuple(p+A3(0,-.2,0))));add('BeastCream' if n!='BeastCream' else 'BeastRed',lo_([(-.95,.46),(-.70,.48)],10).translate(tuple(p+A3(0,-.2,0))))
    A=np.linspace(0,2*np.pi,49);T_=at(A,np.full(49,-4.4),1.25);W=[]
    for z,h in((-5.4,.2),(-5.4,1.3),(-3.8,1.3),(-3.8,.2)): W.append(at(A,np.full(49,z),h))
    F=[]
    for i in range(48):
        for k in range(4): a,b,c,d=k*49+i,k*49+i+1,((k+1)%4)*49+i,((k+1)%4)*49+i+1;F+=[(a,b,c),(b,d,c)]
    m=trimesh.Trimesh(np.concatenate(W),F,process=False);m.fix_normals();m.invert() if m.volume<0 else 0;add('BeastLeath',m)
    for y,r,h,n in((28.3,(4.3,4.7),1.1,'BeastRed'),(29.1,(4.0,4.4),.9,'BeastCream')): add(n,H_([(x*r[0],y+yy*h,-5.0+z*r[1]) for yy,q in((-.6,.88),(-.2,1.),(.3,.96),(.6,.80)) for x,z in [(np.cos(a)*q,np.sin(a)*q) for a in np.arange(24)*.2618]]))
    for i in range(26): a=i*.2417;add('BeastBlue',H_(np.array([(np.cos(b)*4.38,28.35+y,-5+np.sin(b)*4.78) for b in(a,a+.12) for y in(-.28,.28)]+[(np.cos(b)*4.1,28.35+y,-5+np.sin(b)*4.4) for b in(a,a+.12) for y in(-.28,.28)])))
    for z in(-.4,-9.6): # the two bolsters, bound in bands
        cyl=lambda x0,x1,r:H_([(x,30.2-.016*x*x+r*np.cos(a),z+r*np.sin(a)) for x in(x0,x1) for a in np.arange(14)*.4488]);E=[(-5.4,-4.9,1.25,'BeastRed'),(-4.9,-3.5,1.62,'BeastRed'),(-3.5,-3.05,1.74,'BeastCream'),(-3.05,-2.2,1.66,'BeastBlue'),(-2.2,-1.75,1.74,'BeastCream')]
        for x0,x1,r,n in E: add(n,cyl(x0,x1,r));add(n,cyl(-x1,-x0,r))
        add('BeastRed',cyl(-1.75,1.75,1.62));add('BeastCream',cyl(-.35,.35,1.72))
    r='BeastRope';ring_=lambda c,rx,ry,tilt,n=22:[(c[0]+rx*np.cos(a),c[1]+ry*np.sin(a)*np.cos(tilt),c[2]-ry*np.sin(a)*np.sin(tilt)) for a in np.linspace(0,2*np.pi,n)]
    add(r,cordp(ring_((0,28.7,16.2),2.85,2.95,-.62),.40)[0])
    for s in(-1,1): add(r,cordp([(s*2.75,28.8,16.0),(s*3.05,31.2,13.0),(s*2.95,33.6,10.7),(s*1.7,36.0,9.4),(0,36.5,9.2)],.38)[0]);add(r,cordp([(s*2.7,28.0,15.8),(s*3.6,24.6,12.6),(s*4.6,21.8,9.0),(s*5.3,22.2,5.4),(s*5.4,25.2,2.2),(s*3.6,28.6,.8)],.40)[0])
    for s in(-1,1): add(r,H_(fib(20)*.72+[s*2.85,28.5,16.0]))
    for s in(-1,1): # bread for the road
        V,F=solid([(ell((s*5.4,23.6,-14.2),(2.2,3.0,2.5)),0),(cap((s*4.4,26.4,-14.0),(s*3.6,28.2,-13.8),1.0,.75),.6)],h=.24);add('BeastSack',thin(*carve(V,F,16,.6,4.),420));add(r,cordp([(s*4.35+1.05*np.cos(a),26.7+.3*np.cos(a)*s,-14.0+1.05*np.sin(a)) for a in np.linspace(0,6.283,12)],.24)[0])
    add(r,cordp([(-3.7,28.0,-13.8),(-1.5,29.2,-13.4),(1.5,29.2,-13.4),(3.7,28.0,-13.8)],.36)[0])
    return [(trimesh.util.concatenate(m),n) for n,m in M.items()]
def cut_(L): return [(m,t+'Cut' if t in('BeastTan','BeastTanD','BeastBear','BeastBearD','BeastAss','BeastAssD') else t) for m,t in L]
def parts8(): return [(n,cut_(q)) for n,q in [('lion',cat()),('lioness',cat(False)),('sheep',sheep2()),('lamb',sheep2(True)),('bear',bearsit()),('bearwalk',bear2()),('donkey',donkey2()),('pack',pack())]]
if __name__=='__main__': 
    import sys
    build(parts8(),'wholeBeasts')
