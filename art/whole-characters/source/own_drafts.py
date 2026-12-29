# Hair for the master soldier, in millimetres, on his own origin. Every part is a closed solid that sinks 0.5 mm into the head.
import sys;sys.path.insert(0,'.')
import numpy as np,trimesh,pickle,os,fast_simplification as fs
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from skimage.measure import marching_cubes
from head import wood
H=.135;lo=np.array([-12.9,33.0,-13.6]);hi=np.array([12.9,50.8,12.9]);N=np.ceil((hi-lo)/H).astype(int);ax=[lo[i]+np.arange(N[i])*H for i in range(3)];X,Y,Z=[a.astype(np.float32) for a in np.meshgrid(*ax,indexing='ij')]
if os.path.exists('dh.npy'): D=np.load('dh.npy')
else: # signed distance to the locked master's head and neck
    from scipy.ndimage import map_coordinates
    h=.42;n0=np.ceil((hi-lo)/h).astype(int)+2;gx=[lo[i]+np.arange(n0[i])*h for i in range(3)];q=np.stack(np.meshgrid(*gx,indexing='ij'),-1).reshape(-1,3);m=wood();P,fi=trimesh.sample.sample_surface(m,250000,seed=2);n=m.face_normals[fi]
    d,i=cKDTree(P).query(q,k=6);v=q[:,None]-P[i];sg=np.sign(np.einsum('ijk,ijk->ij',v,n[i]).sum(1));s=(sg*d[:,0]).reshape(n0);D=np.empty(X.shape,np.float32)
    for k in range(X.shape[0]): D[k]=map_coordinates(s,[(X[k]-lo[0])/h,(Y[k]-lo[1])/h,(Z[k]-lo[2])/h],order=1)
    D=gaussian_filter(D,1.2);np.save('dh.npy',D)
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
def bronze():
    dome=np.maximum(np.maximum(ogive(9.75,10.3,11.55,1.75,10),-S-.3),inner);t=np.abs(((TH/(2*np.pi)*10+.5)%1)-.5)*2*np.pi/10*9.5
    rib=np.maximum(np.maximum(ogive(10.35,10.9,11.9,1.75,40),t*np.clip(1-S/13,.2,1)-.42),-S);knob=np.sqrt(U**2+(S-11.1)**2+Vv**2)-.75
    rim=np.maximum(ring(11.05,11.65,0,1.35),inner);f=smin(np.minimum(dome,knob),rib,.25);f=np.minimum(f,rim);return [(mesh(np.maximum(np.minimum(f,studs(11.0,11.6,0,20,.5,.5)),Y-50),3950,.55),'Bronze')]
def leather():
    g=np.abs(((TH/(2*np.pi)*6+.5)%1)-.5)*2*np.pi/6*np.hypot(U,Vv);dome=D-(2.0+.55*np.sqrt(np.clip(1-(g/6)**2,0,1))-.0);seam=np.maximum(D-2.75,np.abs(g)-.55);st=np.maximum(D-3.1,np.abs(g)-.95)
    k=((S*1.05)%1.0);st=np.maximum(st,np.abs(k-.5)-.2);btn=np.sqrt(U**2+((S-9.7)/.62)**2+(Vv-.1)**2)-1.5;f=np.minimum(smin(dome,seam,.3),np.where(S>1.8,st,9));f=np.minimum(np.minimum(f,btn),np.maximum(ring(11.0,11.6,0,1.45,.6),inner));f=np.maximum(np.maximum(f,inner),-S-1.5)
    return [(mesh(f,3900,.5),'Leather')]
def reeds():
    N0=22;f=np.full(X.shape,9.,np.float32)
    fl=1+.0125*np.clip(S,0,10);a,b=10.45*fl,11.0*fl;rad=(np.hypot(U/a,Vv/b)-1)*10.6;k=TH/(2*np.pi)*N0;c=np.abs(((k+.5)%1)-.5)*2*np.pi/N0*10.7*fl;idx=np.floor(k+.5).astype(int)%N0;top=np.where(idx%2==0,8.95,8.35)
    w=1.42-.0*S;tip=np.maximum(S-top+np.clip(c-.3,0,2)*.75,0);reed=np.maximum(np.maximum(c-w,np.abs(rad)-.95+.35*np.clip(c/1.5,0,1)**2),S-top+.62*c);wall=np.maximum(np.abs(rad)-.42,S-7.6);rs=np.maximum(np.minimum(reed,wall),-S-.4)
    band=np.maximum(ring(11.6,12.15,.1,1.5,.5),inner);bz=np.minimum(ring(11.95,12.5,-1.25,.42,.35),ring(11.95,12.5,1.45,.42,.35));bz=np.minimum(np.maximum(bz,inner),studs(11.6,12.15,.1,16,.62,.5));cap=np.maximum(np.maximum(D-1.55,inner),-S)
    return [(mesh(np.maximum(rs,Y-49.95),2300,.5),'Reed'),(mesh(band,500,.5),'Paint'),(mesh(bz,900,.45),'Bronze'),(mesh(cap,280,1.),'Leather')]
if __name__=='__main__':
    O=pickle.load(open('helm.pkl','rb')) if os.path.exists('helm.pkl') else {}
    for k,fn in dict(bronze=bronze,leather=leather,reeds=reeds).items():
        if sys.argv[1:] and k not in sys.argv[1:]: continue
        v=fn();b=np.array([m.bounds for m,_ in v]);print(k,'triangles',sum(len(m.faces) for m,_ in v),[(t,len(m.faces),m.is_watertight) for m,t in v],b[:,0].min(0).round(2).tolist(),b[:,1].max(0).round(2).tolist());O[k]=[(np.asarray(m.vertices),np.asarray(m.faces),t) for m,t in v]
    pickle.dump(O,open('helm.pkl','wb'))
