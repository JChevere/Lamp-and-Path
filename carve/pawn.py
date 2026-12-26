# Real 3D pawns built from Jorge's character sheets. Every numbered region is its own closed solid; nothing is taken from the picture but its measurements.
import sys;sys.path.insert(0,'carve')
import numpy as np,json,base64,trimesh
from scipy.spatial import ConvexHull
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.interpolate import CubicSpline
from skimage.measure import marching_cubes
import fast_simplification as fs
PX=443.75;H_=.0068                                       # picture points to one board tile
HONEY,WALNUT,INDIGO,RING,GOLD,INK=0,1,2,3,4,6
class Part:
    def __init__(s,n,name,mat): s.n,s.name,s.mat=n,name,mat;s.V=s.F=None
def grid(lo,hi,h): return [np.arange(a-6*h,b+6.5*h,h,dtype=np.float32) for a,b in zip(lo,hi)]
def planes(P): h=ConvexHull(np.array(P,float));return np.unique(np.round(h.equations,5),axis=0)
def solid(shapes,cuts=(),h=H_,sand=.9,tris=900): # shapes, cuts: convex point sets in picture points (x to his left, y up, z forward)
    A=[np.array(p,float)/PX for p in shapes];lo=np.min([a.min(0) for a in A],0);hi=np.max([a.max(0) for a in A],0);ax=grid(lo,hi,h);x,y,z=np.meshgrid(*ax,indexing='ij',sparse=True)
    def f(p): return np.max([e[0]*x+e[1]*y+e[2]*z+e[3] for e in planes(p).astype(np.float32)],0) if False else __import__('functools').reduce(np.maximum,[np.float32(e[0])*x+np.float32(e[1])*y+np.float32(e[2])*z+np.float32(e[3]) for e in planes(p)])
    d=__import__('functools').reduce(np.minimum,[f(a) for a in A])
    for c in cuts: d=np.maximum(d,-f(np.array(c,float)/PX))
    d=gaussian_filter(np.clip(d,-.04,.04),sand);V,F,_,_=marching_cubes(d,0);V=V*h+[a[0] for a in ax];V,F=V.astype(np.float32),F.astype(np.int32)
    for t,a in((max(9000,tris*4),1),(tris*2,2),(tris,3)):
        if len(F)>t: V,F=fs.simplify(V,F,target_count=t,agg=a)
    return V.astype(float),F.astype(int)
def lathe(prof,seg=64,wave=None,closed=True): # prof: radius, height (picture points); wave: moves heights with the angle
    n=len(prof);V=[];F=[]
    for i in range(seg):
        a=i/seg*2*np.pi
        for r,y in prof: V.append([np.sin(a)*r,wave(a,r,y) if wave else y,np.cos(a)*r])
    V=np.array(V)/PX;c0=len(V);cy=lambda k:np.mean(V[k::n][:,1]);V=np.vstack([V,[[0,cy(0),0],[0,cy(n-1),0]]])
    for i in range(seg):
        j=(i+1)%seg
        for k in range(n-1): a,b,c,d=i*n+k,j*n+k,j*n+k+1,i*n+k+1;F+=[[a,b,c],[a,c,d]]
        F+=[[c0,j*n,i*n],[c0+1,i*n+n-1,j*n+n-1]]
    return V,np.array(F)
mir=lambda P:[(-x,y,z) for x,y,z in P]
def both(P): return list(P)+mir(P)
def box(x,y,z,w,h,d): return [(x+a*w,y+b*h,z+c*d) for a in(-1,1) for b in(-1,1) for c in(-1,1)]
def arc(cy,rx,ry,rin,n=11): t=np.linspace(-np.pi/2,np.pi/2,n);return [(rin,cy-ry)]+[(rx-ry*.95+np.cos(a)*ry*.95,cy+np.sin(a)*ry) for a in t]+[(rin,cy+ry)]
def eyes(*face,n=14): # clean three-cornered eyes: the outline is drawn exactly, and laid on the face as an even, thin inlay
    T=np.concatenate([trimesh.Trimesh(p.V,p.F).triangles for p in face if p.name.startswith('Head')]);T=T[(T[:,:,1].max(1)>1.1)&(T[:,:,2].max(1)>.1)]
    def z(x,y):
        a,b,c=T[:,0],T[:,1],T[:,2];d=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1]);d=np.where(abs(d)<1e-12,1e9,d);s=((x-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(y-a[:,1]))/d;t=((b[:,0]-a[:,0])*(y-a[:,1])-(x-a[:,0])*(b[:,1]-a[:,1]))/d;ok=(s>=-1e-6)&(t>=-1e-6)&(s+t<=1+1e-6);return (a[:,2]+s*(b[:,2]-a[:,2])+t*(c[:,2]-a[:,2]))[ok].max()
    V=[];F=[]
    for side in(1,-1):
        f0=len(F)
        A,B,C=[np.array(p,float)/PX for p in((23,525),(75,527.5),(35,513))];at={};b0=len(V);S=[]
        for i in range(n+1):
            for j in range(n+1-i): at[i,j]=len(S);S.append(A+(B-A)*i/n+(C-A)*j/n)
        S=np.array(S);Z=np.array([z(side*x,y) for x,y in S]);cf=np.linalg.lstsq(np.c_[S,S[:,0]**2,np.ones(len(S))],Z,rcond=None)[0];Z=np.maximum(np.c_[S,S[:,0]**2,np.ones(len(S))]@cf,Z)+.0035;m=len(S)
        V+=[(side*x,y,q) for (x,y),q in zip(S,Z)]+[(side*x,y,q-.03) for (x,y),q in zip(S,Z)];G=[]
        for i in range(n):
            for j in range(n-i):
                G.append((at[i,j],at[i+1,j],at[i,j+1]))
                if j<n-i-1: G.append((at[i+1,j],at[i+1,j+1],at[i,j+1]))
        ed={}
        for a,b,c in G:
            for e in((a,b),(b,c),(c,a)): ed[e]=1
        for a,b,c in G: F+=[(b0+a,b0+b,b0+c),(b0+m+a,b0+m+c,b0+m+b)]
        for a,b in ed:
            if (b,a) not in ed: F+=[(b0+b,b0+a,b0+m+a),(b0+b,b0+m+a,b0+m+b)]
        if side<0: F[f0:]=[f[::-1] for f in F[f0:]]
    return np.array(V),np.array(F)
def king_david():
    P=[]
    def add(n,name,mat,VF): p=Part(n,name,mat);p.V,p.F=VF;P.append(p)
    W=CubicSpline(np.radians([-180,-130,-90,-60,-35,-8,20,50,90,130,180]),[146,152,162,146,112,90,103,140,170,156,146],bc_type='periodic');w=lambda a:float(W((a+np.pi)%(2*np.pi)-np.pi))
    # 01 bottom cap and 02 foot: one closed solid, its top edge following the wave
    foot=[(118,0),(130,1.2),(134.5,5),(136,11),(136,50),(136,-1),(135,-2),(132,-3),(118,-3)]
    def wf(a,r,y): t=w(a);return {-1:t-5,-2:t-1.2,-3:t}.get(y,y if y<12 else 11+(t-16)*.5)
    add('01-02','Foot with closed bottom',HONEY,lathe(foot,80,wf))
    ind=[(120,-9),(131.5,-9),(132,-1),(133,.18),(129.5,.45),(124.5,.72),(121,.93),(119.5,1),(100,1)]
    def wi(a,r,y): t=w(a);return t-14 if y==-9 else t+1 if y==-1 else t+1+(211-t-1)*y
    add('03','Curved indigo band',INDIGO,lathe(ind,80,wi))
    add('04','Lower collar ring',RING,lathe(arc(238,132,27.5,96),64));add('05','Upper collar ring',RING,lathe(arc(292.5,125,27,92),64))
    N,F=lathe([(92,306),(92,320),(88,370),(84,420),(82,470)],64);N[:,2]=N[:,2]*.95+4/PX;add('06','Neck',HONEY,(N,F))
    # 07 head core, 08 cheeks, 09 nose, 10 brows and eyes
    core=both([(80,575,40),(84,534,68),(60,534,85),(10,534,92),(84,575,14),(97,512,3),(100,484,30),(92,456,60),(69,432,85),(32,456,99),(10,458,98),(60,434,40),(88,470,-40),(88,575,-60),(60,575,-90),(60,440,-80)])
    top=both([(77,577,60),(85,531,79),(60,531,100),(10,531,107),(60,577,82),(10,577,90),(88,531,30),(84,577,14),(60,534,20),(60,577,20)])
    nose=both([(18,545,98),(16,545,60),(25,459,141),(25,455,137),(25,455,92),(19,520,80)])
    add('07-08','Head core and cheeks',HONEY,solid([core],tris=700))
    add('09','Wedge nose',HONEY,solid([nose],tris=420))
    add('10','Forehead and brow ledge',HONEY,solid([top],tris=420))
    add('10','Eyes',INK,eyes(*P))
    # 11 beard: broad flats that meet in a forward point
    beard=both([(97,525,8),(97,525,-6),(104,512,10),(105,400,0),(104,400,8),(92,372,34),(64,346,82),(6,320,156),(5,337,171),(94,482,56),(67,434,87),(26,462,106),(98,430,46),(58,404,126)])
    half=lambda k:[(k*x,y,z) for x,y,z in [(67,434,58),(67,434,190),(-4,479,88),(-4,479,190),(95,510,-2),(155,498,36),(127,422,115),(155,422,190),(-4,595,60),(-4,595,190),(155,595,-2),(155,595,190),(70,595,-2)]]
    inner=[half(1),half(-1)]
    add('11','Pointed beard',WALNUT,solid([beard],inner,tris=1100))
    ear=lambda s:[(s*92,506,2),(s*92,438,-4),(s*92,506,-46),(s*92,436,-44),(s*134,503,-2),(s*132,440,-7),(s*134,503,-44),(s*131,438,-42)]
    add('12','Ears',HONEY,solid([ear(1),ear(-1)],tris=560))
    # 13 hair: five large flats round the back, a narrower ring at the crown and another underneath
    hair=both([(82,576,34),(100,576,6),(106,576,-30),(88,576,-76),(42,576,-108),(100,510,0),(108,490,-14),(141,420,-52),(130,424,-104),(56,428,-157),(104,405,-22),(118,372,-46),(108,370,-108),(48,376,-149),(90,340,-104),(76,322,-62),(66,320,-100),(30,320,-114),(66,345,-40)])
    add('13','Hair',WALNUT,solid([hair],tris=1000))
    ov=lambda r,y,k=1:[(np.sin(a)*r*k,y,-9+np.cos(a)*r*.945*k) for a in np.arange(64)/64*2*np.pi]
    def oval(prof): V,F=lathe(prof,72);V[:,2]=V[:,2]*.945-9/PX;return V,F
    add('14','Crown rim',GOLD,oval([(90,563),(116,563),(121,565),(123.5,570),(128,622),(127.5,628),(124,632),(90,632)]))
    c=14;tier=[(x,y,z-6) for y in(624,665) for x,z in [(97,84-c*2.2),(97-c,84),(-97+c,84),(-97,84-c*2.2),(-97,-87+c*2.2),(-97+c,-87),(97-c,-87),(97,-87+c*2.2)]]
    add('15','Raised crown tier',GOLD,solid([tier],[box(0,665,80,39,60,45)],tris=560));add('16','Crown top block',GOLD,solid([box(0,668,0,38.5,43,38)],tris=520))
    # the two stars cut in the foot
    for x,y,r in((-82,67,12),(-22,42,13)):
        a0=np.arcsin(x/136);pts=[];q=[(np.sin(i/8*2*np.pi)*(r if i%2==0 else r*.24),np.cos(i/8*2*np.pi)*(r if i%2==0 else r*.24)) for i in range(8)];V=[]
        for rad in(133,136.35):
            for u,v in q+[(0,0)]: V.append([np.sin(a0+u/136)*rad,y+v,np.cos(a0+u/136)*rad])
        F=[]
        for i in range(8): j=(i+1)%8;F+=[[9+i,17,9+j][::1],[i,j,8],[i,9+i,9+j],[i,9+j,j]]
        add('star','Star mark',INK,(np.array(V)/PX,np.array(F)))
    return P
def finish(P): # outward faces, stain in the corners, sanded normals
    M=[];lo=np.array([-.5,-.06,-.5]);h=.0085;n=np.array([119,205,125]);G=np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*h for i in range(3)],indexing='ij'),-1).reshape(-1,3);occ=np.zeros(len(G),bool)
    for p in P:
        m=trimesh.Trimesh(p.V,p.F,process=True);trimesh.repair.fix_normals(m);
        if m.volume<0: m.invert()
        p.m=m;p.ok=m.is_watertight
        if p.n=='star': continue
        b=((G>m.bounds[0])&(G<m.bounds[1])).all(1);idx=np.where(b)[0]
        # inside test by counting crossings along x, column by column
        occ[idx[inside(m,G[idx])]]=True
    O=occ.reshape(n).astype(np.float32);g1,g2=gaussian_filter(O,.018/h),gaussian_filter(O,.06/h);q=lambda g,X:map_coordinates(g,((X-lo)/h).T,order=1)
    for p in P:
        m=p.m;V,F=m.vertices.copy(),m.faces.copy();vn=m.vertex_normals
        for _ in range(3): # finer skin where the shade changes quickly
            m2=trimesh.Trimesh(V,F,process=False);vn=m2.vertex_normals;S=shade(q,g1,g2,V,vn)
            E=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1);U,inv=np.unique(E,axis=0,return_inverse=True);inv=inv.ravel();mid=(V[U[:,0]]+V[U[:,1]])/2;mn=vn[U[:,0]]+vn[U[:,1]];mn/=np.linalg.norm(mn,axis=1)[:,None]+1e-9;sm=shade(q,g1,g2,mid,mn);w=(np.abs(sm-(S[U[:,0]]+S[U[:,1]])/2)>.12)&(np.linalg.norm(V[U[:,0]]-V[U[:,1]],axis=1)>.05)
            if not w.any() or p.n=='star': break
            ix=np.full(len(U),-1);ix[w]=len(V)+np.arange(w.sum());V=np.vstack([V,mid[w]]);e=ix[inv].reshape(3,-1).T;out=[]
            for (a,b,c),(x,y,z) in zip(F,e):
                k=int(x>=0)+int(y>=0)+int(z>=0)
                if k==0: out.append((a,b,c));continue
                if k==3: out+=[(a,x,z),(x,b,y),(z,y,c),(x,y,z)];continue
                while x<0 or (k==2 and y<0): a,b,c,x,y,z=b,c,a,y,z,x
                out+=[(a,x,c),(x,b,c)] if k==1 else [(x,b,y),(a,x,y),(a,y,c)]
            F=np.array(out)
        m2=trimesh.Trimesh(V,F,process=False);p.V,p.F,p.S=V,F,shade(q,g1,g2,V,m2.vertex_normals)*(np.where(np.arange(len(V))%9<2,.45,1) if p.n=='03' and len(V)==722 else 1);p.final_ok=trimesh.Trimesh(V,F,process=True).is_watertight
    return P
def shade(q,g1,g2,V,N): return np.clip(1-1.5*np.clip(q(g1,V+N*.012)-.3,0,1)-1.1*np.clip(q(g2,V+N*.03)-.28,0,1)+np.clip(.42-q(g1,V),0,.3)*.7,.25,1.16)
def inside(m,X): # winding by rays straight up, in numpy
    T=m.triangles;out=np.zeros(len(X),int);xz=np.round(X[:,[0,2]],5);u,inv=np.unique(xz,axis=0,return_inverse=True);inv=inv.ravel();u=u+np.array([1.3e-5,2.1e-5]);cr=[[] for _ in u]
    order=np.lexsort((u[:,1],u[:,0]))
    for t in T:
        a,b,c=t[:,[0,2]];k=np.where((u[:,0]>=t[:,0].min())&(u[:,0]<=t[:,0].max())&(u[:,1]>=t[:,2].min())&(u[:,1]<=t[:,2].max()))[0]
        if not len(k): continue
        d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-14: continue
        p=u[k]-a;s=(p[:,0]*(c[1]-a[1])-(c[0]-a[0])*p[:,1])/d;v=((b[0]-a[0])*p[:,1]-p[:,0]*(b[1]-a[1]))/d;ok=(s>=0)&(v>=0)&(s+v<=1)
        for i,y in zip(k[ok],t[0,1]+s[ok]*(t[1,1]-t[0,1])+v[ok]*(t[2,1]-t[0,1])): cr[i].append(y)
    cr=[np.sort(c) for c in cr];return np.array([np.searchsorted(cr[i],y)%2==1 for i,y in zip(inv,X[:,1])])
if __name__=='__main__':
    import pickle,time;t=time.time();P=finish(king_david());pickle.dump(P,open('kingdavid.pkl','wb'));A=np.vstack([p.V for p in P])
    for p in P: print(p.n.ljust(6),p.name.ljust(26),len(p.F),'closed' if p.final_ok else 'OPEN',np.round(np.ptp(p.V,0),3))
    print('total',sum(len(p.F) for p in P),'size',np.ptp(A,0).round(3),round(time.time()-t))
