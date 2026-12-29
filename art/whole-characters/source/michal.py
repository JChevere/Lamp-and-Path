# Michal, Saul's daughter (1 Samuel 18:20): the robed body of the kit in rose, gold and purple.
# Only this is her own: the long veil with a gold edge, the thin gold band, dark wavy hair, softer brows, and both arms holding flowers. Millimetres, y up, facing +z.
from samuel import *
S_=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def mesh(m): return trimesh.Trimesh(np.asarray(m.vertices),np.asarray(m.faces),process=False)
def man_(m): return m3.Manifold(m3.Mesh(np.asarray(m.vertices,np.float32),np.asarray(m.faces,np.uint32)))
def cloth(e=0.,th=1.35): # cloth laid over the head: close on the crown, in soft folds down the back and onto the shoulders
    k=240;t=(np.arange(k)+.5)/k*2*np.pi-np.pi;a=np.abs(t);c=-.6;top=49.2
    hem=PchipInterpolator([0,1.0,1.45,1.9,2.4,3.15],[20,20,18.8,16.0,13.4,12.2])(a)
    Y=[49.2,48.9,48.0,46.3,44.0,41,37,32,27,22,16,8];Q=[.05,.30,.56,.80,.96,1.065,1.10,1.10,1.085,1.10,1.17,1.27]
    def ring(q,d):
        y=top-(top-44)*(q/.36)**1.8 if q<.36 else 44+(hem-44)*(q-.36)/.64;y=np.broadcast_to(y,a.shape);r=np.interp(y,Y[::-1],Q[::-1]);f=S_((40-y)/22)
        w=f*(1.05*np.cos(8*t+.9*np.sin(.16*y))+.35*np.cos(17*t+1.+.1*y))+.18*S_((46-y)/6)*np.cos(6*t+.14*y)+S_((27-y)/11)*(1.9*S_((a-1.25)/.4)+.9*S_((a-2.)/.6));return np.c_[(11.1*r+w+d)*np.sin(t),y,c+(11.6*r+w+d)*np.cos(t)]
    qs=np.r_[np.linspace(.03,.36,14),np.linspace(.38,1,44)];return loft([ring(q,e) for q in qs]+[ring(q,e-th)-[0,1.1 if q<.36 else 1.1*(1-q)/.64,0] for q in qs[::-1][::2] if q>.10],False)
N=np.array([0,.10,-1.]);N/=np.linalg.norm(N) # the veil is open in front of this slanting plane
def cut(M,z): return M.trim_by_plane(tuple(N),float(N@[0,40.,z]))
def veil():
    v=cut(cloth(),2.6);edge=cut(cloth(.34,1.9),2.75)-cut(cloth(1.,3.5),1.35);return v.simplify(.03),edge.simplify(.03)
def hair():
    m=man_(mane()[0][0]);m=m.warp_batch(lambda V:V*np.c_[1-.07*S_((38-V[:,1])/8),np.ones(len(V)),1-.05*S_((38-V[:,1])/8)]);return m.trim_by_plane(tuple(-N),float(-N@[0,40.,1.5])).trim_by_plane((0,1.,0),28.)
def lock(s): # a long wavy lock in front of the shoulder
    P=np.array([(9.6,38.0,3.4),(10.0,33,3.9),(9.5,28,4.6),(9.8,23,6.2),(8.8,18.4,8.4),(8.7,14.2,10.0)]);u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];C=CubicSpline(u,P);R=[];k=28;a=np.arange(k)/k*2*np.pi
    for q in np.linspace(0,1,40):
        p=C(q*u[-1]);d=C(q*u[-1],1);d/=np.linalg.norm(d);x=np.cross(d,[0,0,1.]);x/=np.linalg.norm(x);y=np.cross(x,d);r=np.interp(q,[0,.12,.5,.85,1],[.5,1.45,1.75,1.1,.18]);g=1+.17*np.cos(3*a+5.5*q);R.append(p+np.outer(r*1.15*g*np.cos(a),x)+np.outer(r*.85*g*np.sin(a),y))
    m=UN(loft(R,False));V=np.array(m.vertices);V[:,0]*=s;m.vertices=V
    if s<0: m.faces=np.array(m.faces)[:,::-1]
    return m
def band(M): # the thin gold band lies on hair and veil alike
    T=mesh(UN(M));L=[]
    for t in np.arange(96)/96*2*np.pi:
        d=np.array([np.sin(t),0,np.cos(t)]);o=np.array([0,43.6+.55*np.cos(t),-.6]);h=T.ray.intersects_location([o+d*40],[-d])[0];L.append(max([(x-o)@d for x in h] or [0]))
    L=np.array(L);p=np.c_[L*np.sin(np.arange(96)/96*2*np.pi),L*np.cos(np.arange(96)/96*2*np.pi)];from scipy.ndimage import maximum_filter1d,gaussian_filter1d
    t=np.arange(96)/96*2*np.pi;r=gaussian_filter1d(maximum_filter1d(L,7,mode='wrap'),2.2,mode='wrap')
    k=12;b=np.arange(k)/k*2*np.pi;ring=[np.c_[(r+.05+.42*np.cos(x))*np.sin(t),43.6+.55*np.cos(t)+.62*np.sin(x),-.6+(r+.05+.42*np.cos(x))*np.cos(t)] for x in b]
    V=np.concatenate(ring);F=[]
    for i in range(k):
        for j in range(96): A,B,C,DD=i*96+j,i*96+(j+1)%96,((i+1)%k)*96+(j+1)%96,((i+1)%k)*96+j;F+=[(A,B,C),(A,C,DD)]
    m=trimesh.Trimesh(V,F,process=False)
    if m.volume<0: m.invert()
    return m,r[0]
from scipy.spatial import ConvexHull
def planes(P): P=np.array(P,float);return np.unique(ConvexHull(np.r_[P,P*[-1,1,1]]).equations.round(5),axis=0)
FZ=lambda y:7.25+(41-y)*.062 # the front of the face is one single plane from brow to chin, so that no line runs across it
HEAD=planes([(x,y,FZ(y)) for x,y in((6.1,41),(6.5,36.5),(6.1,31.6),(3.0,26.4))]+[(8.2,40,2.5),(8.4,35,3.0),(7.5,29.8,2.5),(7.9,38,-5.5),(7.2,31,-5.0),(5.0,43,-7.5),(4.8,31.5,-8.2),(4.5,45,2),(4,45,-4)])
NOSE=planes([(.52,37.7,7.2),(.50,37.0,8.1),(.86,32.6,10.1),(1.22,32.0,7.4),(.98,31.95,9.65)])
def sdf(x,y,z): # her first face: flat carved planes with softly rounded edges, and a slim nose. No eyes and no mouth, like everyone in the game
    d=lambda E:np.max([e[0]*x+e[1]*y+e[2]*z+e[3] for e in E],axis=0);return smin(d(HEAD),d(NOSE),.35)
def face():
    m=blob(sdf,np.array([-10.,24,-11]),np.array([10.,48,12]),9000,soft=2.4);n=lv([(20.5,1.12),(22.5,1.0),(25,.95),(29,1.0),(31,1.05)],4.2,4.1,40,-.3);return m,UN(n)
def skinz(x,y): # where the face is, looking from the front
    z=np.linspace(12,2,1200);d=sdf(np.full(1200,x),np.full(1200,y),z);return z[np.argmax(d<0)]
def brow(s): # one thin arched line
    P=np.array([(1.75,37.45),(2.8,37.95),(4.0,38.2),(5.3,37.9),(6.4,37.05)]);C=CubicSpline(np.linspace(0,1,5),P);R=[];k=14;a=np.arange(k)/k*2*np.pi
    for q in np.linspace(0,1,26):
        x,y=C(q);d=C(q,1);d/=np.linalg.norm(d);r=np.interp(q,[0,.1,.35,.8,1],[.12,.36,.44,.27,.05]);z=skinz(x,y);R.append(np.c_[s*(x-d[1]*r*np.cos(a)),y+d[0]*r*np.cos(a),z+.02+r*.75*np.sin(a)])
    m=UN(loft(R,False))
    if m.volume<0: m.invert()
    return m
def flowers(): # nine blossoms on one bundle of stems, tied between her hands
    o=[];C=np.array([0,15.4,10.6]);g=np.random.default_rng(4)
    B=[(0,22.4,12.4,'Poppy',1.)]+[(3.0*np.sin(a),20.9+.5*np.cos(2*a),11.9+2.3*np.cos(a),m,.92) for a,m in zip(np.arange(6)/6*2*np.pi+.25,('Veil','Crown','Poppy','Veil','Poppy','Crown'))]
    for x,y,z,m,s in B:
        p=np.array([x,y,z]);n=p-np.array([0,16.5,10.2]);n/=np.linalg.norm(n);u=np.cross(n,[0,0,1.]);u/=np.linalg.norm(u);w=np.cross(n,u);M=None
        for i in range(5):
            a=i/5*2*np.pi+x;d=u*np.cos(a)+w*np.sin(a);q=m3.Manifold.sphere(1.,14).scale((.82*s,.42*s,.98*s));e=np.cross(n,d);A=np.c_[e,n,d];A=A if np.linalg.det(A)>0 else np.c_[-e,n,d];q=q.transform(np.c_[A,p+d*.82*s+n*.12]);M=q if M is None else M+q
        o.append((UN(M),m));o.append((flats(tuple(p+n*.42*s),(.58*s,)*3,16,7),'Gold' if m=='Crown' else 'Crown'))
        o.append((UN(limb(C+[x*.08,0,(z-11.5)*.1],p-n*.1,.36,.42,10,5)),'Leaf'))
    for a in(.6,2.1,3.6,5.2): # leaves
        d=np.array([np.sin(a),0,np.cos(a)]);R=[];e=np.array([d[2],0,-d[0]])
        for q,wd in((0,.3),(.35,1.05),(.7,.9),(1,.08)): p=C+[0,2.2,0]+d*(1.0+3.3*q)+np.array([0,2.6*q-1.0*q*q,0]);R.append(np.array([p-e*wd,p+[0,-.28,0],p+e*wd,p+[0,.22,0]]))
        m=UN(loft(R,False))
        if m.volume<0: m.invert()
        o.append((m,'Leaf'))
    o.append((UN(limb(C-[0,3.6,-.4],C+[0,1.2,0],1.15,.95,14,5)),'Leaf'));return o
def own():
    o=[]
    for s in(1,-1): o+=[(m,'ZRobe' if t=='Paint' else t) for m,t in arm((s*7.4,20.9,-.2),(s*10.9,15.4,2.6),(s*2.55,15.2,10.7),s)]
    o+=flowers();v,e=veil();F,nk=face();h=hair();b,r=band(v+h)
    H=[(UN(v),'Veil'),(UN(e),'Crown'),(UN(h),'Hair'),(lock_(1),'Hair'),(lock_(-1),'Hair'),(b,'Crown'),(brow(1),'Hair'),(brow(-1),'Hair'),(F,'FaceSoft'),(nk,'FaceSoft'),(flats((0,44.1,-.6+r+.35),(.95,1.15,.7),18,5),'BronzeRuby')]
    for m,t in H:
        if m.volume<0: m.invert()
    o+=seat(H,.76,24.0,26.9,.3);return [((lambda m:(setattr(m,'vertices',np.array(m.vertices)+[0,UPB,0]),m)[1])(m.copy()),t) for m,t in o]
lock_=lock
if __name__=='__main__':
    O=pickle.load(open('helm4.pkl','rb'));P=own();G=dict(parts());f=lambda o:[(np.asarray(m.vertices),np.asarray(m.faces),FIX.get(t,t)) for m,t in o]
    print('own pieces',len(P),'tris',sum(len(m.faces) for m,_ in P),'open',[t for m,t in P if not m.is_watertight])
    isb=lambda m,t:t=='HairCut' and m.bounds[0][2]>4 and m.bounds[0][1]>37 or t in('SkinCut','Skin') and m.bounds[0][1]>25;bd=[(m,t) for m,t in G['body'] if not isb(m,t)];print('brows left out',len(G['body'])-len(bd))
    O['wholeMic']=[(V,F,'MicRobe' if t=='ZRobe' else t) for V,F,t in f(P)];O['wholeMicB']=f(bd);c=dict(ZRobe='MicRobe',ZTrim='Crown',ZCloak='SaulCape',HairCut='Hair');O['wholeMicX']=[(V,F,c.get(t,t)) for V,F,t in O['wholeMicB']+O['wholeMic']];pickle.dump(O,open('helm4.pkl','wb'))
