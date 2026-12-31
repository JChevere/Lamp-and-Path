# The lion, the lioness and the sheep of Jorge's sheets, sculpted smooth with broad carved planes. Millimetres; they face +z.
import numpy as np, trimesh, fast_simplification as fs, sys
from skimage.measure import marching_cubes
from scipy.cluster.vq import kmeans2
from scipy.spatial import cKDTree
from frontier import *
A3=lambda *a:np.array(a,float)
# ---- soft solids: each is a function of points -> distance
def ell(c,r,rx=0.): 
    c,r=A3(*c),A3(*r)
    def f(P):
        q=P-c
        if rx: s,k=np.sin(rx),np.cos(rx);q=np.c_[q[:,0],k*q[:,1]+s*q[:,2],-s*q[:,1]+k*q[:,2]]
        a=np.linalg.norm(q/r,axis=1);b=np.linalg.norm(q/r**2,axis=1)+1e-9;return a*(a-1)/b
    f.b=(c-r.max()-2,c+r.max()+2);return f
def cap(a,b,ra,rb,sx=1.):
    a,b=A3(*a),A3(*b)
    def f(P): d=b-a;t=np.clip(((P-a)@d)/(d@d),0,1);q=P-a-t[:,None]*d;q=q*[1/sx,1,1];return np.linalg.norm(q,axis=1)-(ra+(rb-ra)*t)
    m=max(ra,rb)*max(1,sx)+2;f.b=(np.minimum(a,b)-m,np.maximum(a,b)+m);return f
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def both(fn,*a): return [fn(*[(tuple([s*q[0],*q[1:]]) if isinstance(q,tuple) else q) for q in a]) for s in(-1,1)]
def solid(L,cut=(),k=1.4,h=.32,kc=.25): # soft union of L, less the solids in cut -> triangles
    lo=np.min([f.b[0] for f,_ in L],0);hi=np.max([f.b[1] for f,_ in L],0);n=np.ceil((hi-lo)/h).astype(int)+1;ax=[lo[i]+np.arange(n[i])*h for i in range(3)];G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3);D=None
    for f,kk in L: d=f(G);D=d if D is None else smin(D,d,kk or k)
    for f in cut: D=-smin(-D,f(G),kc)
    V,F,_,_=marching_cubes(D.reshape(n),0.,spacing=(h,)*3);return V+lo,F[:,::-1]
def norms(V,F): a=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);return a
def carve(V,F,planes,strength=.8,wn=6.,seed=3,keep=None): # broad flat planes, as a knife leaves them
    a=norms(V,F);ar=np.linalg.norm(a,axis=1)+1e-12;n=a/ar[:,None];c=V[F].mean(1);np.random.seed(seed);i=np.random.choice(len(F),min(9000,len(F)),False);X=np.c_[n*wn,c];C,_=kmeans2(X[i],planes,iter=25,minit='++',seed=seed);lab=cKDTree(C).query(X)[1]
    W=np.zeros(len(C));N=np.zeros((len(C),3));P=np.zeros((len(C),3));np.add.at(W,lab,ar);np.add.at(N,lab,a);np.add.at(P,lab,c*ar[:,None]);N/=np.linalg.norm(N,axis=1)[:,None]+1e-9;P/=W[:,None]+1e-9
    S=np.zeros_like(V);w=np.zeros(len(V))
    for j in range(3): v=V[F[:,j]];d=((P[lab]-v)*N[lab]).sum(1);np.add.at(S,F[:,j],N[lab]*np.clip(d,-.7,.7)[:,None]);np.add.at(w,F[:,j],1)
    st=strength if keep is None else strength*keep(V)[:,None];V=V+st*S/w[:,None];m=trimesh.Trimesh(V,F,process=False);trimesh.smoothing.filter_taubin(m,.5,.53,6);return np.asarray(m.vertices),F
def thin(V,F,n): 
    m=trimesh.Trimesh(V,F,process=True);r=max(0.,1-n/len(m.faces));v,f=fs.simplify(m.vertices.astype('f4'),m.faces.astype('i4'),r,agg=5);m=trimesh.Trimesh(v,f,process=True);m.fix_normals();return m
def lockm(P,w,t,up,seed=0): # a lock of the mane along points P; up: which way is out at each
    P=np.array(P,float);n=len(P);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];Rg=[]
    for i in range(n):
        s=i/(n-1);W=w*((.62+.38*np.sin(min(1,s/.42)*np.pi/2)) if s<.42 else max(.015,(1-((s-.42)/.58)**1.7)));H=t*(1-.55*s) if s<.97 else .05;o=up[i]-T[i]*(up[i]@T[i]);o/=np.linalg.norm(o);b=np.cross(T[i],o)
        Rg.append(np.array([P[i]+b*x*W+o*y*H for x,y in((-1,-.1),(-.52,.62),(.06,1.0),(.60,.55),(1,-.1),(0,-.75))]))
    e=lambda R,d:R*.02+R.mean(0)*.98+d;V=np.concatenate([e(Rg[0],-T[0]*.2)[None][0]]+Rg+[e(Rg[-1],T[-1]*.1)]);m=len(Rg)+2;F=[]
    for i in range(m-1):
        for j in range(6): a,b,c,d=i*6+j,i*6+(j+1)%6,i*6+6+j,i*6+6+(j+1)%6;F+=[(a,c,b),(b,c,d)]
    for i,s in((0,1),(m-1,-1)): F+=[(i*6,i*6+j+(s<0),i*6+j+(s>0)) for j in range(1,5)]
    q=trimesh.Trimesh(V,F,process=False);q.fix_normals();return q
def lion(male=True):
    B=[(ell((0,12.8,-1.6),(5.2,6.2,6.0),.75),0),(ell((0,7.4,-7.2),(5.4,6.8,5.7)),0),(ell((0,16.2,3.0),(5.6,5.6,4.7) if not male else (5.0,5.2,4.4),.3),0)]
    B+=[(cap((0,17,4.4),(0,23.6,6.0),4.9,3.9),2.),(ell((0,14.6,5.4),(4.0,4.2,2.7)),0)]
    for s in(-1,1):
        B+=[(ell((s*4.2,15.6 if not male else 13.8,3.6),(2.6,4.3,3.2) if not male else (2.2,3.4,2.7)),1.1),(cap((s*3.9,14,4.2),(s*3.2,8.4,4.0),2.5,1.95),.9),(cap((s*3.2,8.4,4.0),(s*3.0,2.2,4.6),1.95,1.75),.7),(ell((s*5.5,6.5,-5.0),(3.0,5.6,5.3),-.25),.22),(cap((s*5.6,3.2,-4.2),(s*5.3,1.9,.2),2.1,1.5),.6)]
    V,F=solid(B,k=1.5);V[:,1]=np.maximum(V[:,1],.05);V,F=carve(V,F,120,.8,5.0);o=[(thin(V,F,5200),'BeastTan')]
    # paws with toes
    p=[]
    for s in(-1,1):
        for x,z,l in((3.0,5.6,1.),(5.2,1.7,1.12)):
            t=[cap((s*x+d,3.2,z+1.2),(s*x+d*1.5,-.4,z+4.6),.17,.17) for d in(-.85,.85)];V,F=solid([(ell((s*x,1.25,z+.4),(2.15,1.55,3.0*l)),0),(ell((s*x,1.9,z-1.0),(1.9,1.8,2.0)),0)],t,k=.6,h=.24,kc=.2);V[:,1]=np.maximum(V[:,1],0.);p.append(thin(*carve(V,F,14,.4,5.),420))
    o.append((trimesh.util.concatenate(p),'BeastPale'))
    tl=[(1.5,2.6,-11.4),(-3,1.9,-13.4),(-7.6,1.6,-11.4),(-9.9,1.5,-7.2),(-10.2,1.45,-3.6)];S=[(cap(a,b,r0,r1),.5) for a,b,r0,r1 in zip(tl,tl[1:],(2.0,1.6,1.4,1.25),(1.6,1.4,1.25,1.1))];V,F=solid(S,k=.5,h=.26);V[:,1]=np.maximum(V[:,1],.05);o.append((thin(*carve(V,F,16,.5,5.),520),'BeastTan'))
    V,F=solid([(ell((-10.2,1.45,-2.0),(1.55,1.4,2.2)),0),(cap((-10.2,1.45,-1.6),(-9.6,1.1,2.4),1.15,.12),.5)],h=.2);V[:,1]=np.maximum(V[:,1],.05);o.append((thin(*carve(V,F,10,.8,5.),260),'BeastMane'))
    # the head: skull, cheeks, heavy brow, long flat bridge
    H=[(ell((0,27.0,8.2),(3.85,3.7,4.0)),0),(cap((0,28.0,10.2),(0,26.1,14.6),1.75,1.05,1.25),.7),(ell((0,25.0,11.2),(2.7,2.1,2.7)),.8)]
    for s in(-1,1): H+=[(ell((s*2.45,25.1,9.0),(1.8,2.4,2.3)),.5),(cap((s*.75,27.9,12.5),(s*2.9,29.0,10.6),.62,.55),.35)]
    if not male: H+=[(cap((0,24.6,6.6),(0,20,4.8),3.7,4.6),1.8)]
    eyes=both(ell,(1.78,27.2,12.45),(1.12,.62,.85));mouth=[cap((0,24.25,16.0),(s*2.1,23.55,12.6),.15,.19) for s in(-1,1)]
    V,F=solid(H,eyes,k=1.,h=.22,kc=.3);o.append((thin(*carve(V,F,56,.75,5.,keep=lambda P:1-.7*np.exp(-((np.abs(P[:,0])-1.7)**2+(P[:,1]-27.4)**2+(P[:,2]-12.3)**2)/3)),3000),'BeastTan'))
    V,F=solid([(ell((s*1.0,24.9,13.5),(1.45,1.3,1.85)),.9) for s in(-1,1)]+[(ell((0,24.6,13.6),(1.6,1.0,1.9)),.8),(ell((0,23.2,12.8),(1.7,1.05,2.05)),.2)],mouth,k=.4,h=.16,kc=.2);o.append((thin(*carve(V,F,20,.45,5.),900),'BeastPale'))
    V,F=solid([(ell((0,26.05,15.15),(1.05,.62,.62)),0),(cap((0,25.8,15.4),(0,24.9,15.35),.42,.14),.3)],h=.12);o.append((thin(*carve(V,F,9,.6,4.),160),'BeastNose'))
    def almond(r,z,n=26): # an eye slanting down to the nose
        o_=[]
        for sx in(-1,1): q=fib(n)*r;ca,sa=np.cos(.30),np.sin(.30);o_.append(H_(np.c_[sx*(1.74+q[:,0]*ca-q[:,1]*sa),27.16+q[:,0]*sa+q[:,1]*ca,z+q[:,2]-.30*q[:,0]]))
        return o_
    o.append((MANY(almond(A3(1.0,.52,.34),11.96)),'BeastNose'));o.append((MANY(almond(A3(.80,.40,.40),12.12,34)),'BeastEye'));o.append((MANY([H_(fib(24)*[.25,.30,.14]+[sx*1.70,27.14,12.46]) for sx in(-1,1)]),'BeastNose'))
    e=[];ei=[]
    for s in(-1,1):
        c=A3(s*3.7,29.5,7.0) if male else A3(s*3.4,29.9,6.6);V,F=solid([(ell((0,0,0),(1.65,1.75,.85)),0),(ell((-s*.75,-1.3,0),(1.3,1.2,.9)),.6)],[ell((s*.05,.0,.95),(1.15,1.28,.95))],k=.6,h=.15);a=s*.55;V=np.c_[V[:,0]*np.cos(a)+V[:,2]*np.sin(a),V[:,1],-V[:,0]*np.sin(a)+V[:,2]*np.cos(a)]+c;e.append(thin(V,F,420))
    o+=[(trimesh.util.concatenate(e),'BeastTan')]
    if male:
        core=[(ell((0,26.0,4.7),(5.9,6.0,4.5)),0),(ell((0,18.8,5.0),(6.3,6.8,4.5),.15),2.),(ell((0,20.6,.4),(6.3,6.8,5.1),.4),2.)]
        def D(P):
            d=None
            for f,k in core: q=f(P);d=q if d is None else smin(d,q,k or 1.5)
            return d
        V,F=solid(core,h=.4);C=A3(0,22,3.2);g=np.random.default_rng(4);K=[trimesh.Trimesh(*[thin(V,F,700).vertices,thin(V,F,700).faces],process=False)]
        def out(p,h): # onto the skin of the mane, h above it, and which way is out
            for _ in range(5):
                e=.05;G=np.array([D((p+d)[None])[0]-D((p-d)[None])[0] for d in np.eye(3)*e])/(2*e);G/=np.linalg.norm(G)+1e-9;p=p+G*(h-D(p[None])[0])
            return p,G
        F0=A3(0,26,6.5)
        for al,N,L,w,lift in((52,15,8.0,1.85,1.7),(76,15,9.6,2.15,1.7),(100,14,10.0,2.3,1.5),(124,11,9.6,2.4,1.2),(150,7,8.4,2.4,.9)):
            for i in range(N):
                a=(i+.5*(round(al/22)%2))/N*2*np.pi+g.uniform(-.08,.08);r=np.radians(al);p=C+A3(0,4.0,1.0)*(al<70)+A3(np.sin(a)*np.sin(r)*8,np.cos(a)*np.sin(r)*8,np.cos(r)*8);p,G=out(p,.1);Q=[p];U=[G];l=L*g.uniform(.88,1.12);sw=g.choice([-1,1])*.35 if abs(np.sin(a))>.2 else 0
                for j in range(1,10):
                    s=j/9;top=np.clip((p[1]-20)/8,0,1);front=np.clip((p[2]-3)/5,0,1)*(1-top);d=A3(0,-.35-.75*(1-top),-1.0*(1-front)*(.45+.55*top))+G*0;d[0]-=np.sign(p[0])*.42*front*min(1,abs(p[0])/2);d[0]+=np.sin(a)*.35*top;d=d-G*(d@G);d/=np.linalg.norm(d)+1e-9;b=np.cross(d,G);d=d+b*sw*np.sin(s*5.5);p,G=out(p+d/np.linalg.norm(d)*l/9,.1+lift*s**1.4);Q.append(p);U.append(G)
                K.append(lockm(Q,w*g.uniform(.9,1.1),1.5,U))
        for x,y0,l in((-1.3,23.4,9),(1.3,23.4,9),(-3.4,23.6,9),(3.4,23.6,9),(-2.4,20.4,9),(2.4,20.4,9),(-4.6,20.8,8.4),(4.6,20.8,8.4),(0,20.0,11.4)): # the beard below the chin, running to a point
            p,G=out(A3(x,y0,9.5),.5+.35*(y0<21));Q=[p];U=[G]
            for j in range(1,10): p=p+A3(-x*.07,-l/9,-.03*j);p,G=out(p,.6+1.5*j/9);Q.append(p);U.append(G)
            K.append(lockm(Q,1.9,1.4,U))
        for x in(-1.5,0,1.5): # the forelock, swept back between the ears
            p=A3(x*.7,29.9,9.5);Q=[];U=[]
            for j in range(10): s=j/9;Q.append(p+A3(x*.9*s,1.75*np.sin(s*2.7)+.1,-8.6*s));U.append(A3(0,1,.25))
            K.append(lockm(Q,1.35,.95,U))
        o.append((trimesh.util.concatenate(K),'BeastMane'))
    return o
def fleece2(L,c,rows,N,th,k=1.6): # a round body under rows of overlapping, rounded curls
    c=A3(*c)
    def D(P):
        d=None
        for f,kk in L: q=f(P);d=q if d is None else smin(d,q,kk or k)
        return d
    def hit(th_,ph): # the skin of the body, seen from its middle
        U=np.c_[np.sin(th_)*np.cos(ph),np.sin(ph),np.cos(th_)*np.cos(ph)];a=np.zeros(len(U));b=np.full(len(U),16.)
        for _ in range(22): m=(a+b)/2;o=D(c+U*m[:,None])<0;a=np.where(o,m,a);b=np.where(o,b,m)
        return c+U*a[:,None],U
    V,F=solid(L,k=k,h=.34);o=[thin(V,F,900)];u=np.linspace(-1,1,9)
    for i,e in enumerate(rows):
        n=max(4,int(round(N*max(.2,np.cos(e))**.8)));H=(rows[i]-rows[i-1]) if i else rows[1]-rows[0]
        for j in range(n):
            t0=(j+.5*(i%2))/n*2*np.pi;w=np.pi/n*1.10;arc=np.sqrt(np.maximum(0,1-u*u*.98));G=[]
            for f,h in((1.75,-.25),(1.1,.42*th),(.45,.82*th),(.02,th),(-.06,-.35)): # from the tucked-in top to the thick lower edge
                lo=e-.50*H*arc*(1.-min(1,max(0,f)/1.75));x=t0+u*w*(1 if f<1.2 else .9);p,U=hit(x,lo+f*H*.98*(1 if f>0 else 1));G.append(p+U*(h*(1-.42*u**4) if h>0 else h)[:,None] if h>0 else p+U*h)
            P=np.concatenate(G);Q=[]
            for r in range(4):
                for q in range(8): a,b,c_,d=r*9+q,r*9+q+1,r*9+9+q,r*9+10+q;Q+=[(a,c_,b),(b,c_,d)]
            m=trimesh.Trimesh(P,Q,process=False);
            if (m.face_normals*(m.triangles_center-c)).sum(1)[16:48].mean()<0: m.invert()
            o.append(m)
    return trimesh.util.concatenate(o)
def ewe2(lamb=False):
    o=[];Y=13.4 if not lamb else 12.2;R=(6.3,6.2,9.0) if not lamb else (4.5,4.5,6.3);hz=7.0 if not lamb else 5.0;hy=22.4 if not lamb else 20.4;q=1. if not lamb else .92
    body=[(ell((0,Y,-.8),R),0),(ell((0,Y+.6,R[2]*.42),(R[0]*.94,R[1]*.98,R[2]*.55)),0),(cap((0,Y+2.0,hz-1.6),(0,hy-2.4,hz-.6),R[0]*.66,2.7*q),2.0)]
    for sx in(-1,1):
        for z in(R[2]*.50,-R[2]*.66): body.append((ell((sx*R[0]*.52,Y-R[1]*.66,z),(2.4*q,2.5*q,2.6*q)),1.2))
    o.append((fleece2(body,(0,Y+.4,-.4),[-.95,-.60,-.27,.05,.36,.67,.98,1.28],13 if not lamb else 11,.95*q),'LeafWool'))
    V,F=solid([(ell((0,hy,hz),(3.0*q,2.8*q,3.2*q)),0),(ell((0,hy-1.8,hz-1.0),(2.9*q,2.6*q,2.6*q)),0)],k=.8,h=.2);o.append((thin(*carve(V,F,34,1.0,5.),900),'LeafWool'))
    V,F=solid([(ell((0,Y-.2,-R[2]-1.0),(1.15*q,2.6*q,1.1*q),.22),0)],h=.2);o.append((thin(*carve(V,F,14,.5,4.),260),'LeafWool'))
    f=lambda x,y,z:(x*q,hy+(y-22.4)*q,hz+(z-7.0)*q);fc=H_([f(*p) for p in((-2.3,22.7,9.1),(2.3,22.7,9.1),(-1.1,23.2,9.9),(1.1,23.2,9.9),(-2.45,20.6,8.5),(2.45,20.6,8.5),(-1.35,20.9,11.2),(1.35,20.9,11.2),(-1.9,18.8,8.9),(1.9,18.8,8.9),(-1.2,17.0,12.5),(1.2,17.0,12.5),(-1.1,16.0,11.9),(1.1,16.0,11.9),(-.7,15.8,11.0),(.7,15.8,11.0),(-.8,17.5,12.9),(.8,17.5,12.9))])
    nt=[];dk=[]
    for sx in(-1,1):
        T=[(1.72,21.35,9.95),(2.06,20.55,9.35),(1.62,20.62,10.65)];n=A3(sx*.80,.18,.56);P=[A3(*f(sx*x,y,z)) for x,y,z in T];nt.append(H_([p+n*d for p in P for d in(-.5,.8)]));dk.append(H_([p-n*d for p in P for d in(.22,.6)]))
    o+=[(UN(fc-U3(nt)),'ClothFace'),(MANY(dk),'BeastNose')]
    e=[];leg=[]
    for sx in(-1,1):
        V,F=solid([(ell(f(sx*4.7,21.2,7.6),(2.35*q,1.2*q,.78*q)),0),(ell(f(sx*2.9,21.7,7.6),(1.4*q,.8*q,.7*q)),.5)],h=.18);w=(np.abs(V[:,0])-2.4)/4.6;V[:,1]-=1.15*np.clip(w,0,1)**1.2;V[:,2]+=.5*np.clip(w,0,1);e.append(thin(*carve(V,F,12,.6,4.),260))
        for z in(R[2]*.50,-R[2]*.66):
            x=sx*R[0]*.52;t=Y-R[1]*.75;cu=[cap((x,-.5,z+1.0),(x,1.7,z+2.6),.16,.16)];V,F=solid([(cap((x,t,z),(x,3.1*q,z),1.6*q,1.3*q),0),(cap((x,2.9*q,z),(x,2.0*q,z+.1),1.5*q,1.45*q),.25),(ell((x,.9*q,z+.35),(1.6*q,1.25*q,1.85*q)),.35)],cu,k=.4,h=.2,kc=.15);V[:,1]=np.maximum(V[:,1],0);leg.append(thin(*carve(V,F,20,.6,4.),420))
    o.append((trimesh.util.concatenate(e+leg),'ClothFace'));return o
def parts8(): return [('lion',lion()),('lioness',lion(False)),('sheep',ewe2()),('lamb',ewe2(True))]
if __name__=='__main__': build(parts8(),'wholeBeasts')
