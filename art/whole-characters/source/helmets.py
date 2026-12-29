# Hair for the master soldier, in millimetres, on his own origin. Every part is a closed solid that sinks 0.5 mm into the head.
import sys;sys.path.insert(0,'.')
import numpy as np,trimesh,pickle,os,fast_simplification as fs
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from skimage.measure import marching_cubes
from head import wood
H=.135;lo=np.array([-12.9,24.4,-14.0]);hi=np.array([12.9,54.8,12.9]);N=np.ceil((hi-lo)/H).astype(int);ax=[lo[i]+np.arange(N[i])*H for i in range(3)];X,Y,Z=[a.astype(np.float32) for a in np.meshgrid(*ax,indexing='ij')]
if os.path.exists('dv.npy'): D=np.load('dv.npy')
else: # signed distance to the locked master's head and neck
    from scipy.ndimage import map_coordinates
    h=.42;n0=np.ceil((hi-lo)/h).astype(int)+2;gx=[lo[i]+np.arange(n0[i])*h for i in range(3)];q=np.stack(np.meshgrid(*gx,indexing='ij'),-1).reshape(-1,3);m=wood();P,fi=trimesh.sample.sample_surface(m,250000,seed=2);n=m.face_normals[fi]
    d,i=cKDTree(P).query(q,k=6);v=q[:,None]-P[i];sg=np.sign(np.einsum('ijk,ijk->ij',v,n[i]).sum(1));s=(sg*d[:,0]).reshape(n0);D=np.empty(X.shape,np.float32)
    for k in range(X.shape[0]): D[k]=map_coordinates(s,[(X[k]-lo[0])/h,(Y[k]-lo[1])/h,(Z[k]-lo[2])/h],order=1)
    D=gaussian_filter(D,1.2);np.save('dv.npy',D)
sm=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1));arc=lambda t:np.sqrt(np.clip(1-(1-np.clip(t,0,1))**2,0,1));lerp=np.interp
smin=lambda a,b,k:np.minimum(a,b)-np.clip(k-np.abs(a-b),0,None)**2/(4*k)
def mesh(f,tris,soft=.7):
    f=gaussian_filter(np.clip(f,-1.2,1.2).astype(np.float32),soft);f=np.pad(f,1,constant_values=1.2);V,F,_,_=marching_cubes(f,0);V=((V-1)*H+lo).astype(np.float32);F=F.astype(np.int32)[:,::-1] if False else F.astype(np.int32)
    for t,a in((40000,3),(tris*3,5),(tris*1.6,6),(tris,7)):
        if len(F)>t: V,F=fs.simplify(V,F,target_count=int(t),agg=a)
    m=trimesh.Trimesh(V,F,process=True);b=m.split(only_watertight=False)
    if len(b)>1: m=max(b,key=lambda q:len(q.faces))
    if m.volume<0: m.invert()
    return m
shell=lambda T:np.maximum(D-T,-(D+.5))

# Helmets stand on the headband line. (U, S, V): across, up and forward in the tilted frame of that line.
q0=np.hypot(1,.215);n=np.array([0,1,-.215])/q0;S=(Y-(38.55+.215*Z))/q0;C0=np.array([0,38.55-.6*.215,-.6]);Vv=(Y-C0[1])*(.215/q0)+(Z-C0[2])/q0;U=X
inner=-(D+.5);TH=np.arctan2(U/10.,Vv/10.6)
ell=lambda a,b:(np.hypot(U/a,Vv/b)-1)*min(a,b)
def ring(a,b,s0,half,r=.45): return np.maximum(np.maximum(ell(a,b)+r,np.abs(S-s0)-half+r),0)+np.minimum(np.maximum(ell(a,b)+r,np.abs(S-s0)-half+r),0)-r if False else (np.hypot(np.maximum(ell(a,b)+r,0),np.maximum(np.abs(S-s0)-half+r,0))+np.minimum(np.maximum(ell(a,b)+r,np.abs(S-s0)-half+r),0)-r)
def studs(a,b,s0,num,r,off=0):
    f=np.full(X.shape,9.,np.float32)
    for i in range(num): t=(i+off)/num*2*np.pi;f=np.minimum(f,np.sqrt((U-a*np.sin(t))**2+(Vv-b*np.cos(t))**2+(S-s0)**2)-r)
    return f
def ogive(a,b,h,p,k): # k flat panels that meet at a point
    R=np.clip(1-np.clip(S/h,0,1.5)**p,-.5,1);P=np.max([ (U/a)*np.sin(t)+(Vv/b)*np.cos(t) for t in np.arange(k)/k*2*np.pi+np.pi/k],0);return (P-R)*a*.86
import manifold3d as m3, trimesh
def MF(V,F): return m3.Manifold(m3.Mesh(np.asarray(V,np.float32),np.asarray(F,np.uint32)))
def UN(M): q=M.to_mesh();return trimesh.Trimesh(q.vert_properties[:,:3],q.tri_verts,process=False)
def frame(P): P=np.asarray(P);v=np.array([0,.215,1])/q0;return C0+P[:,:1]*[1,0,0]+P[:,1:2]*n+P[:,2:]*v
def loft(rings,tilt=True): # stack of equal polygons -> closed solid with clean flat faces
    k=len(rings[0]);V=np.concatenate(rings);F=[]
    for a in range(len(rings)-1):
        for b in range(k): c=(b+1)%k;p,q,u,w=a*k+b,a*k+c,(a+1)*k+c,(a+1)*k+b;F+=[(p,q,u),(p,u,w)]
    F+=[(0,b+1,b) for b in range(1,k-1)];o=(len(rings)-1)*k;F+=[(o,o+b,o+b+1) for b in range(1,k-1)]
    V=frame(V) if tilt else V;M=MF(V,F);return M if M.volume()>0 else MF(V,np.array(F)[:,::-1])
def poly_(a,bf,bb,k,y,off,c=0): t=(np.arange(k)+off)/k*2*np.pi;return np.c_[a*np.sin(t),np.full(k,y),c+np.where(np.cos(t)>0,bf,bb)*np.cos(t)]
HEAD=None
def mir(P): return [(x,y) for x,y in P]+[(-x,y) for x,y in P[::-1] if x]
SH=dict(fierce=mir([(0,36.9),(1.6,37.0),(4.2,38.2),(8.0,39.6),(7.3,36.4),(5.0,34.2),(2.9,33.6),(1.9,32.9),(1.7,30.6),(0,29.6)]),hawk=mir([(0,37.2),(3.6,38.0),(7.8,39.4),(6.9,36.2),(4.6,33.9),(2.3,33.2),(0,31.4)]),
 almond=mir([(0,38.0),(2.6,38.65),(5.2,38.5),(7.9,37.0),(6.0,34.9),(3.6,33.9),(1.7,33.6),(0,34.0)]))
def pris(cs,z0=2,z1=16): return m3.Manifold.extrude(cs,z1-z0).translate((0,0,z0))
def flare(P,z0,z1,g0,g1): # opening whose walls spread toward the front in single clean cuts
    P=np.array(P,float);A=.5*np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1]);P=P if A>0 else P[::-1];e=np.roll(P,-1,0)-P;e/=np.linalg.norm(e,axis=1)[:,None];o=np.c_[e[:,1],-e[:,0]];a=np.roll(o,1,0);m=(a+o)/(1+(a*o).sum(1))[:,None]
    k=len(P);V=np.r_[np.c_[P+m*g0,np.full(k,z0)],np.c_[P+m*g1,np.full(k,z1)]];T=m3.triangulate([P]);F=[tuple(t[::-1]) for t in T]+[tuple(np.array(t)+k) for t in T]
    for b in range(k): c=(b+1)%k;F+=[(b,c,c+k),(b,c+k,b+k)]
    M=MF(V,F);assert M.volume()>0;return M
def veiled(top=54.,shape='hawk',trim='Dark',fr=1.15):
    global HEAD
    if HEAD is None: hm=mesh(D+.5,900,.5);HEAD=MF(hm.vertices,hm.faces);assert HEAD.volume()>0
    h=(top-38.42)/.978-.09;pw=1.75 if top<51 else 1.6
    cone=loft([poly_(10.5*(1-(x)**pw)+.3*x,10.7*(1-x**pw)+.3*x,11.1*(1-x**pw)+.3*x,10,x*h,.5) for x in(0,.34,.56,.74,.89,1.)])-HEAD
    R=lambda y,a,b,c: poly_(a,b,c,12,y,.5,-.6)
    veil=loft([R(25.2,11.75,11.75,11.9),R(25.9,11.95,11.95,12.1),R(33.6,11.0,11.2,11.2),R(42.,10.3,10.75,10.5)],False)
    # diagonal folds: slice the lower front corners flat
    top_=m3.Manifold.cube((60,60,60),True).translate((0,30,0)).rotate((np.degrees(np.arctan(-.215))*1.,0,0)).translate(tuple(C0+n*.2))
    w=loft([np.array([[-6.5,33.6,2],[6.5,33.6,2],[6.9,39.5,2],[-6.9,39.5,2]],float),np.array([[-6.9,33.2,14],[6.9,33.2,14],[7.3,39.5,14],[-7.3,39.5,14]],float)],False)
    g=.5;fat=loft([R(25.2,11.75+g,11.75+g,11.9+g),R(25.9,11.95+g,11.95+g,12.1+g),R(33.6,11.0+g,11.2+g,11.2+g),R(42.,10.3+g,10.75+g,10.5+g)],False)
    P=np.array(SH[shape],float)[::-1];cs=m3.CrossSection([P]);cs=cs if cs.area()>0 else m3.CrossSection([P[::-1]]);J=m3.JoinType.Miter
    w=flare(P,1.,15.,-.35,.65);lip=(fat^pris(cs.offset(fr+.35,J,3.)))-top_-w
    veil=(veil-top_-w)
    for sg in(1,-1):
        nn=np.array([sg*.62,-.30,.72]);nn/=np.linalg.norm(nn);veil=veil.trim_by_plane(tuple(-nn),-float(nn@np.array([sg*8.2,29.0,7.5])))
    veil=veil-HEAD;veil=max(veil.decompose(),key=lambda m:m.volume())
    if trim=='Dark': veil=veil+(lip-HEAD)
    else: lip=lip-HEAD;veil=veil-lip
    band=UN(loft([poly_(11.35-e,11.45-e,12.1-e,48,y,.5) for y,e in((-1.3,.3),(-1.05,0),(1.05,0),(1.3,.3))])-HEAD)
    return [(UN(cone),'Dark'),(UN(veil),'Dark'),(band,'Paint')]+([] if trim=='Dark' else [(UN(max(lip.decompose(),key=lambda m:m.volume())),trim)])
def strapped(): # rounded cap with ear flaps, bound with two crossed linen straps
    front=np.minimum(37.9-Y,Z-3.9);cut=np.where(np.minimum(37.9-Y,Z-3.9)>0,front,front);r=.7;open_=-(np.hypot(np.maximum(-(37.9-Y)+r,0),np.maximum(-(Z-3.9)+r,0))+np.minimum(np.maximum(-(37.9-Y)+r,-(Z-3.9)+r),0)-r)
    cap=np.maximum(D-(2.15+.35*sm((40-Y)/9)),open_);cap=np.maximum(np.maximum(cap,29.0-Y),inner);cap=-smin(-cap,Y-28.9,.8)
    F,B=np.array([0,43.4,8.]),np.array([0,37.6,-11.]);ax=(F-B)/np.linalg.norm(F-B);e=np.array([0,1,0])-ax*ax[1];e/=np.linalg.norm(e);u=(Y-B[1])*e[1]+(Z-B[2])*e[2];out=[]
    for sg in(1,-1):
        p=u*np.cos(.55)+sg*X*np.sin(.55);T=3.0+(.42*np.exp(-(X/3.2)**2) if sg>0 else 0);edge=np.abs(p)-1.35;st=np.hypot(np.maximum(edge+.3,0),np.maximum(D-T+.3,0))+np.minimum(np.maximum(edge+.3,D-T+.3),0)-.3;st=np.maximum(st,np.where(open_>-.4,inner,-(D-1.2)));out.append(np.maximum(st,28.9-Y))
    return [(mesh(cap,1700,.7),'Dark'),(mesh(np.minimum(*out),2200,.5),'Linen')]
def cheeks(guards=True,knob=False,M=('Paint','Bronze')): # painted dome with a carved zigzag, bronze rim and hanging cheek guards
    R=np.clip(1-np.clip(S/11.72,0,1.5)**2.25,0,1)**.62;dome=(np.hypot(U/10.05,Vv/10.65)-R)*8.6;dome=np.maximum(np.maximum(dome,D-6),-S-.3);dome=np.maximum(dome,Y-50)
    k=np.abs(((TH/(2*np.pi)*30)%1)*2-1);zig=np.abs(S-(1.75+1.0*k))*.72-.17;dome=np.maximum(dome,-np.maximum(zig,-(dome+.42)));dome=dome+.42*np.exp(-((S-9.35)/.2)**2);dome=np.maximum(dome,inner)
    rim=np.maximum(ring(11.35,12.1,-.1,.95,.35),inner);poly=[(1.4,39.4),(4.9,39.4),(5.9,35),(5.6,30.6),(4.4,28.4),(1.7,30.0),(-.3,33.8)];c=np.mean(poly,0);f=np.full(X.shape,-9.,np.float32)
    for (a,b),(p,q) in zip(poly,poly[1:]+poly[:1]):
        m=np.array([q-b,-(p-a)]);m=m/np.linalg.norm(m);m=m if m@(np.array([a,b])-c)>0 else -m;f=np.maximum(f,(Z-a)*m[0]+(Y-b)*m[1])
    ax_=np.abs(X);T=2.75;pl=np.hypot(np.maximum(f+.4,0),np.maximum(D-T+.4,0))+np.minimum(np.maximum(f+.4,D-T+.4),0)-.4;pl=np.maximum(np.maximum(pl,-(D-1.75)),-(ax_-3.));bc=(2.95,34.0);rr=np.hypot(Z-bc[0],Y-bc[1]);pl=np.maximum(pl,-np.maximum(np.abs(rr-1.95)-.16,-(D-T+.3)))
    boss=np.maximum(np.maximum(np.sqrt(rr**2+((D-T+.1)*1.15)**2)-1.12,-(ax_-3)),-(D-1.75));an=np.arctan2(Y-bc[1],Z-bc[0]);dots=np.sqrt((rr-1.62)**2+(((an*10/(2*np.pi)+.5)%1-.5)*2*np.pi/10*1.62)**2+(D-T)**2)-.27;dots=np.maximum(dots,-(ax_-3))
    hook=np.hypot(np.hypot(Y-37.45,Z-3.2)-.95,D-T-.15)-.38;hook=np.maximum(hook,-(ax_-3));g=np.minimum(np.minimum(smin(pl,boss,.15),dots),hook)
    if not guards:
        if knob: dome=np.maximum(smin(dome+.0,np.sqrt(U**2+((S-10.35)/.8)**2+Vv**2)-1.75,.5),Y-50)
        return [(mesh(dome,3250,.36),M[0]),(mesh(rim,700,.5),M[1])]
    return [(mesh(dome,1780,.42),'Paint'),(mesh(rim,500,.5),'Bronze')]+[(mesh(np.maximum(g,-k*X),850,.42),'Bronze') for k in(1,-1)]
if __name__=='__main__':
    O=pickle.load(open('helm2.pkl','rb')) if os.path.exists('helm2.pkl') else {}
    for k,fn in dict(v1=lambda:veiled(trim='Paint'),v2=lambda:veiled(trim='Bronze'),v3=lambda:veiled(),strapped=strapped,cheeks=cheeks,round_a=lambda:cheeks(False),round_b=lambda:cheeks(False,True,('Bronze','Paint'))).items():
        if sys.argv[1:] and k not in sys.argv[1:]: continue
        v=fn();b=np.array([m.bounds for m,_ in v]);print(k,'triangles',sum(len(m.faces) for m,_ in v),[(t,len(m.faces),m.is_watertight) for m,t in v],b[:,0].min(0).round(2).tolist(),b[:,1].max(0).round(2).tolist());O[k]=[(np.asarray(m.vertices),np.asarray(m.faces),t) for m,t in v]
    pickle.dump(O,open('helm2.pkl','wb'))
