# Hair for the master soldier, in millimetres, on his own origin. Every part is a closed solid that sinks 0.5 mm into the head.
import sys;sys.path.insert(0,'.')
import numpy as np,trimesh,pickle,os,fast_simplification as fs
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from skimage.measure import marching_cubes
from head import wood
H=.135;lo=np.array([-12.2,25.0,-16.5]);hi=np.array([12.2,50.6,10.5]);N=np.ceil((hi-lo)/H).astype(int);ax=[lo[i]+np.arange(N[i])*H for i in range(3)];X,Y,Z=[a.astype(np.float32) for a in np.meshgrid(*ax,indexing='ij')]
if os.path.exists('d.npy'): D=np.load('d.npy')
else: # signed distance to the locked master's head and neck
    from scipy.ndimage import map_coordinates
    h=.42;n0=np.ceil((hi-lo)/h).astype(int)+2;gx=[lo[i]+np.arange(n0[i])*h for i in range(3)];q=np.stack(np.meshgrid(*gx,indexing='ij'),-1).reshape(-1,3);m=wood();P,fi=trimesh.sample.sample_surface(m,250000,seed=2);n=m.face_normals[fi]
    d,i=cKDTree(P).query(q,k=6);v=q[:,None]-P[i];sg=np.sign(np.einsum('ijk,ijk->ij',v,n[i]).sum(1));s=(sg*d[:,0]).reshape(n0);D=np.empty(X.shape,np.float32)
    for k in range(X.shape[0]): D[k]=map_coordinates(s,[(X[k]-lo[0])/h,(Y[k]-lo[1])/h,(Z[k]-lo[2])/h],order=1)
    D=gaussian_filter(D,1.2);np.save('d.npy',D)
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
BAND=lambda: (Y-(38.55+.215*Z))/np.hypot(1,.215)   # height above the middle of the headband
def swept():
    F,B=np.array([0,41.3,7.7]),np.array([0,29.6,-9.]);c=(F+B)/2;a=(B-F)/np.linalg.norm(B-F);e=np.array([0,1,0])-a*a[1];e/=np.linalg.norm(e);v=[X-c[0],Y-c[1],Z-c[2]];u=v[1]*e[1]+v[2]*e[2];r=np.hypot(X,u);ph=np.arctan2(X,u);w=np.radians(17.6);L=6.5*w
    k=np.abs(((ph/w+.5)%1)*2-1);k=1-k                       # 0 in a groove, 1 on a ridge
    zmax=lerp(Y.ravel(),[30,36,38.5,40.2,41.6,44],[2.2,3.9,5.2,7.2,10,12]).reshape(Y.shape);edge=np.minimum((L-np.abs(ph))*r,(zmax-Z)*.62);edge=np.minimum(edge,(Y-28.2)*.8)
    A=1.55*sm(r/5.2);T=(.75+.35*sm((3-Z)/8)+A*arc(k*.95)**.9)*arc(edge/1.5)-.6*(1-arc(edge/1.5));f=shell(np.where(edge>0,T,-.6))
    bun=(np.sqrt((X/4.5)**2+((Y-28.9)/4.3)**2+((Z+11.3)/4.2)**2)-1)*4.2;return mesh(f,3900),mesh(bun,700)
def lobes(points,normal,seed,n,size,out,flat):
    q=np.random.default_rng(seed);P=[points[q.integers(len(points))]];d=np.full(len(points),9e9)
    ids=[]
    for _ in range(n): d=np.minimum(d,((points-P[-1])**2).sum(1));i=d.argmax();P.append(points[i]);ids.append(i)
    f=np.full(X.shape,9.,np.float32)
    for i in ids:
        p,nm=points[i],normal[i];t=np.cross(nm,[0,1,0]);t=t/np.linalg.norm(t) if np.linalg.norm(t)>.2 else np.array([1.,0,0]);b=np.cross(nm,t);g=q.uniform(-.5,.5)+(.7 if (int(p[1]*.55)+int((np.arctan2(p[0],p[2])+4)*1.6))%2 else -.6);t,b=t*np.cos(g)+b*np.sin(g),b*np.cos(g)-t*np.sin(g);s=np.array(size)*q.uniform(.9,1.12);w=sm((flat[i]-.9)/2.1);c=p+nm*(out*(.1+.9*w));s[2]*=.72+.28*w;R=s.max()+.6
        k=tuple(slice(max(0,int((c[j]-R-lo[j])/H)),int((c[j]+R-lo[j])/H)+1) for j in range(3));v=[X[k]-c[0],Y[k]-c[1],Z[k]-c[2]];dot=lambda w:v[0]*w[0]+v[1]*w[1]+v[2]*w[2]
        e=(np.sqrt((dot(t)/s[0])**2+(dot(b)/s[1])**2+(dot(nm)/s[2])**2)-1)*s[2];f[k]=np.minimum(f[k],e)
    return f
def curly():
    m=wood();P,fi=trimesh.sample.sample_surface(m,60000,seed=5);n=m.face_normals[fi];low=lambda z:lerp(z,[-10,-6,-3,.5,3.2,4.6,6,8.5],[28.6,28.8,31,34,35.4,39.6,41,41.4]);k=(P[:,1]>low(P[:,2])+1)&(np.abs(P[:,0])**2+(P[:,2]+.3)**2>0)&(P[:,1]>28.5);k&=~((P[:,1]<33)&(np.hypot(P[:,0],P[:,2])<5.8))
    k&=(P[:,1]>low(P[:,2])+1.75)|(P[:,2]<-6);p=P[k];sb=np.abs((p[:,1]-(38.55+.215*p[:,2]))/np.hypot(1,.215));L=lobes(p,n[k],11,70,(2.8,1.95,1.75),.85,sb);edge=Y-low(Z.ravel()).reshape(Z.shape)-.55;cap=shell(np.where(edge>0,0.55*arc(edge/1.4)-.5*(1-arc(edge/1.4)),-.6));f=np.minimum(cap,np.maximum(L,-(D+.5)))
    s=np.abs(BAND());f=-smin(-f,-(D-(1.75+5*sm((s-1.2)/2.4))),.5);f=np.maximum(f,28.0-Y);return mesh(f,3950,.55)
def topknot():
    s=BAND();n=np.array([0,.80,-.60]);n/=np.linalg.norm(n);S=np.array([0,43.9,-6.1]);up=np.cross(n,[1,0,0]);v=[X-S[0],Y-S[1],Z-S[2]];hgt=v[1]*n[1]+v[2]*n[2];b=v[1]*up[1]+v[2]*up[2];r=np.hypot(X,b);an=np.arctan2(X,b)
    g=1-np.abs(((an*34/(2*np.pi))%1)*2-1);T=1.0-.27*(1-arc(g*1.6))*sm((r-1.5)/2);edge=s+.9;tab=np.minimum(np.minimum(Y-34.6,(Z-1.2)*1.),4.3-Z);tab=np.where(np.abs(X)>5.5,tab,-1);edge=np.maximum(edge,tab);cap=shell(np.where(edge>0,T*arc(edge/.7)-.5*(1-arc(edge/.7)),-.6));cap=np.maximum(cap,-(edge+.2));cap=np.where(s<-.9,np.maximum(cap,D-.62),cap)
    c=3.33;tw=an+hgt*.42;g=1-np.abs(((tw*11/(2*np.pi))%1)*2-1);rr=np.sqrt((r/4.0)**2+((hgt-c)/3.05)**2);knot=(rr-1)*3.05+.42*(1-arc(g*1.3))*sm((r-.5)/1.6)*sm((hgt-1.5)/1.2);neck=np.maximum(r-2.0,np.abs(hgt-1)-1.6)
    neck=np.maximum(neck,-(D+.5));hair=mesh(cap,2600,.6),mesh(np.minimum(neck,knot),1860,.65);cord=np.hypot(r-2.75,(hgt-1.12)*.9)-.5;return hair,mesh(cord,560,.5)
def band():
    s=np.abs(BAND());f=np.maximum(np.maximum(D-2.05,-(D+.5)),s-1.6);return mesh(f,1400,2.0)
def cut(m): # two solids along the middle of the headband; the outside surface is the uncut one, so no seam shows when both are worn
    import manifold3d as mf
    M=mf.Manifold(mf.Mesh(np.asarray(m.vertices,np.float32),np.asarray(m.faces,np.uint32)));n=np.array([0,1,-.215])/np.hypot(1,.215);out=[]
    for q in M.split_by_plane(n.tolist(),38.55/np.hypot(1,.215)): e=q.to_mesh();out.append(trimesh.Trimesh(e.vert_properties[:,:3],e.tri_verts,process=False))
    return out
if __name__=='__main__':
    O={};full,bun=swept();O['hair/swept-back-top'],O['hair/swept-back-lower']=[[x] for x in cut(full)];O['hair/swept-back-bun']=[bun];c=curly();O['hair/curly-top'],O['hair/curly-lower']=[[x] for x in cut(c)];(cap,knot),cord=topknot();O['hair/topknot-cap']=[cap];O['hair/topknot-knot']=[knot,cord];O['headgear/headband']=[band()]
    for k,v in O.items():
        b=np.array([m.bounds for m in v]);print(k.ljust(24),'triangles',sum(len(m.faces) for m in v),'closed',all(m.is_watertight for m in v),'bodies',[m.body_count for m in v],b[:,0].min(0).round(2).tolist(),b[:,1].max(0).round(2).tolist())
    pickle.dump({k:[(np.asarray(m.vertices),np.asarray(m.faces)) for m in v] for k,v in O.items()},open('parts.pkl','wb'))
