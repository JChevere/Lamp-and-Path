# Helmet Collection I, from Jorge's sheet of 27 December 2026. Same frame and rules as helmets.py.
import sys
A=sys.argv[1:];sys.argv=['x']
from helmets import *
import helmets as H0
from scipy.spatial import ConvexHull
def chm(a,b,r): return np.hypot(np.maximum(a+r,0),np.maximum(b+r,0))+np.minimum(np.maximum(a+r,b+r),0)-r   # intersection with a rounded edge
def cham(a,b,r): return np.maximum(np.maximum(a,b),(a+b+r)*.7071)                                          # intersection with a flat cut edge
def head():
    if H0.HEAD is None: hm=mesh(D+.5,900,.5);H0.HEAD=MF(hm.vertices,hm.faces)
    return H0.HEAD
def reed():
    band=np.maximum(cham(D-2.25,np.abs(S)-1.95,.45),inner);out=[(mesh(band,1500,.45),'Paint')]
    v=np.array([0,.215,1])/q0
    for t,ln in((-62,7.0),(-32,7.9),(0,8.6),(32,7.9),(62,7.0)):
        a=np.radians(t);P=C0+np.array([8.75*np.sin(a),0,0])+v*9.25*np.cos(a);r=np.array([np.sin(a),0,0])+v*np.cos(a);r/=np.linalg.norm(r);up=n+np.array([.40*np.sin(a),0,0])+r*.02;up/=np.linalg.norm(up);w=np.cross(up,r);w/=np.linalg.norm(w);r=np.cross(w,up)
        R=[]
        for h,hw,ht in((-1.2,1.45,.85),(0,1.5,.9),(ln-.45,2.15,1.05),(ln,1.75,.7)):
            c=.28;q=[(-hw+c,-ht),(hw-c,-ht),(hw,-ht+c),(hw,ht-c),(hw-c,ht),(-hw+c,ht),(-hw,ht-c),(-hw,-ht+c)];R.append(np.array([P+up*(h+1.0)+w*x+r*z for x,z in q]))
        out.append((UN(loft(R,False)-head()),'Ochre'))
    return out
def dome(R=(9.95,10.55),h=11.72,p=2.25): 
    Q=np.clip(1-np.clip(S/h,0,1.5)**p,0,1)**.62;f=(np.hypot(U/R[0],Vv/R[1])-Q)*8.6;return np.maximum(np.maximum(np.maximum(f,-S-.3),Y-49.97),inner)
def torus(a,b,s0,r): return np.hypot((np.hypot(U/a,Vv/b)-1)*np.sqrt(a*b),S-s0)-r
def israel():
    f=dome();rim=np.maximum(torus(10.35,11.0,-.05,1.3),inner)
    p=np.maximum(np.maximum(Z-3.9-(37-Y)*.06,-7.4-Z),np.maximum(28.6+.13*(4-Z)-Y,Y-38.5));pl=cham(p,D-2.9,.5);pl=np.maximum(np.maximum(pl,-(D-1.55)),-(np.abs(X)-3))
    return [(mesh(f,1300,.5),'Bronze'),(mesh(rim,1200,.5),'Bronze')]+[(mesh(np.maximum(pl,-k*X),650,.45),'Bronze') for k in(1,-1)]
def crest():
    cut=(39.75-.60*(9-Z)-Y)/1.166;f=np.maximum(cham(D-(1.75+.25*sm((44-Y)/8)),cut,.5),inner);g=np.maximum(np.abs(cut+2.1)-.14,-(D-1.55));f=np.maximum(f,-g)
    y,z=Y-37.1,Z+.6;rr=np.hypot(y,z*.985);an=np.degrees(np.arctan2(y,z));seg=np.pi/13;fa=np.arctan2(y,z);fc=rr*np.cos((fa/seg-np.round(fa/seg))*seg);c=cham(fc-12.78,np.abs(X)-1.75,.5);c=cham(c,np.maximum(-(an-21),(an-181))*.21,.4);c=np.where((an<-90),np.maximum(c,1.),c);c=np.maximum(c,-(D-1.1))
    return [(mesh(f,2300,.5),'Indigo'),(mesh(c,1000,.4),'Paint')]
def moab():
    f=dome((9.6,10.2),11.3,2.2);g=np.full(X.shape,9.,np.float32);big=dome((10.45,11.05),11.75,2.25)
    for k in range(3): a=k*np.pi/3;g=np.minimum(g,np.abs(U*np.cos(a)-Vv*np.sin(a))-1.05)
    rib=np.maximum(cham(big,g,.35),-S);rib=np.minimum(rib,np.maximum(big,np.hypot(U,Vv)-2.0));rim=np.maximum(chm(ell(11.35,12.0),np.abs(S)-1.5,.5),inner)
    return [(mesh(f,1000,.6),'Copper'),(mesh(np.maximum(np.minimum(rib,rim),Y-49.97),2950,.42),'Bronze')]
def ammon():
    E=lambda y,a,b,k=36:np.c_[a*np.sin((np.arange(k)+.5)/k*2*np.pi),np.full(k,y),-.5+b*np.cos((np.arange(k)+.5)/k*2*np.pi)]
    crown=loft([E(40.3,11.2,11.8),E(40.7,11.55,12.15),E(47.9,12.1,12.7),E(48.6,11.8,12.4)],False)-loft([E(47.9,10.6,11.2),E(49,10.9,11.5)],False)-head()
    sh=loft([E(26,10.95,11.6),E(33,10.8,11.45),E(41,10.7,11.3)],False)-loft([E(25,9.35,10.0),E(33,9.2,9.9),E(40.6,9.1,9.8)],False)
    prof=[(-14,30.4),(-4,30.4),(-1.5,29.6),(3.6,27.6),(5.6,28.6),(6.6,32.6),(4.7,35.6),(4.7,41),(-14,41)]
    q=np.array(prof);cs=m3.CrossSection([q]);cs=cs if cs.area()>0 else m3.CrossSection([q[::-1]])
    pr=cs.extrude(30).transform([[0,0,1,-15],[0,1,0,0],[1,0,0,0]]);sh=sh^pr
    return [(UN((crown+sh)),'Paint')]
def cone(prof,a,b,k=40,off=.5): # turned shape on the tilted line: (height, scale)
    return loft([poly_(a*q,b*q,b*q,k,h,off) for h,q in prof])
def aram():
    c=cone([(-.4,1),(1.5,.985),(3.4,.90),(5.4,.755),(7.4,.565),(9.2,.365),(10.5,.21),(11.2,.12),(11.55,.045)],9.9,10.55)-head()
    band=np.maximum(chm(ell(11.35,12.0),np.abs(S+.05)-1.85,.55),inner)
    return [(UN(c),'Bronze'),(mesh(band,1500,.5),'Paint')]
def poly(P): 
    P=np.array(P,float);P=np.r_[P,P*[-1,1,1]];e=np.unique(np.round(ConvexHull(P).equations,5),axis=0);f=np.full(X.shape,-99.,np.float32)
    for a,b,c,d in e: f=np.maximum(f,a*X+b*Y+c*Z+d)
    return f
def hood():
    out=poly([(0,48.6,8.2),(0,49.95,0),(0,48.2,-6.5),(0,41,-12.4),(0,33,-12.6),(4.6,47.6,6.5),(5.6,48.4,-1),(5.4,45.6,-8.2),(9.6,43.2,5.5),(11.0,41.5,-1),(8.8,40,-9.4),(12.3,33,2.6),(12.4,32,-3),(9.9,29.5,-10.2),(0,28.5,-12.7),(12.4,29,-2),(0,47.6,12.4),(5.6,45.2,11.2),(10.0,40.5,9.6),(11.4,34,7.8),(8.4,28.6,7.4),(6.8,27.0,6.6)])
    fl=poly([(0,33,-10),(0,26.6,-12.9),(7,27.0,-12.0),(11.6,27.0,-7.6),(12.45,27.2,-1),(11.2,26.6,4.6),(7.4,25.9,7.0),(10.6,33.5,-5),(10.8,33.5,3.4),(6,33,-10)])
    f=smin(out,fl,2.2);ax_=np.abs(X)
    # broad folds: chevrons at the back, sweeping lines on the sides
    tri=lambda t:np.abs((t%1)-.5)*2
    back=sm((-Z-3.5)/4)*sm((46.5-Y)/3)*sm((Y-26)/2);side=(1-sm((-Z-3.5)/4))*sm((ax_-6)/3)*sm((44-Y)/4)*sm((4.0-Z)/3)
    f=f+back*.95*tri((Y-1.05*ax_)/10.5+.02)+side*.6*tri((Y+.75*Z)/10.+.3)
    cav=poly([(0,44.9,16),(6.9,42.2,16),(9.6,34.5,16),(8.0,28.2,16),(5.6,25.2,16),(0,24.2,16),(0,43.4,5.0),(6.2,41.2,5.0),(8.6,35.5,3.4),(7.2,28.6,2.6),(0,25,2.4)])
    neck=np.maximum(np.hypot(X,Z)-6.6,Y-30);f=np.maximum(np.maximum(f,-cav),np.maximum(inner,25.6-Y));f=np.maximum(f,-neck)
    return [(mesh(f,3900,.8),'Paint')]
# ---- Collection II ----
from scipy.ndimage import map_coordinates
def at(f,P): return map_coordinates(f,[(np.asarray(P)[:,k]-lo[k])/H for k in range(3)],order=1,mode='nearest')
def hit(f,th,h,slope=None): # point on a surface, looking out from the axis at angle th; h is height above the tilted line
    r=np.linspace(6,14,400);P=np.c_[r*np.sin(th),np.full(400,h),r*np.cos(th)]
    if slope: P=np.c_[P[:,0],slope[0]+slope[1]*(P[:,2]+C0[2])+h,P[:,2]+C0[2]]
    else: P=frame(P)
    v=at(f,P);i=np.where(v<0)[0].max();e=.25;p=P[i];g=np.array([at(f,[p+e*np.eye(3)[k]])[0]-at(f,[p-e*np.eye(3)[k]])[0] for k in range(3)]);return p,g/np.linalg.norm(g)
def stud(p,g,r,h,k=10):
    u=np.cross(g,[0,1,0]);u/=np.linalg.norm(u);w=np.cross(g,u);R=[]
    for q,z in((1,-.5),(1,h*.25),(.72,h*.8),(.3,h)): t=np.arange(k)/k*2*np.pi;R.append(p+g*z+r*q*(np.cos(t)[:,None]*u+np.sin(t)[:,None]*w))
    return UN(loft(R,False))
def rivet():
    L=(36.2,.29);sp=(Y-L[0]-L[1]*Z)/1.041;Q=np.clip(1-np.clip(S/11.0,0,1.5)**2.25,0,1)**.62;fl=1+.17*np.exp(-np.clip(sp,0,9)/1.15)
    f=(np.hypot(U/9.75,Vv/10.35)-Q*fl)*8.8;f=np.maximum(np.maximum(cham(f,-sp,.3),Y-49.5),inner)
    c=np.array([0,38.6,-.8]);R=[];r_=np.linspace(6,15,500);L2=[]
    for a in np.radians(np.linspace(19,176,27)):
        d=np.array([0,np.sin(a),np.cos(a)]);v=at(f,c+r_[:,None]*d);L2.append(c+d*r_[np.where(v<0)[0].max()])
    L2=np.array(L2);L2[1:-1]=(L2[:-2]+2*L2[1:-1]+L2[2:])/4;T=np.gradient(L2,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]
    for p,t in zip(L2,T): g=np.array([0,-t[2],t[1]]);g=g if g@(p-c)>0 else -g;R.append(np.array([p+[x,0,0]+g*z for x,z in((-1.1,-.7),(1.1,-.7),(1.1,.3),(.75,.62),(-.75,.62),(-1.1,.3))]))
    o=[(mesh(f,2100,.5),'Bronze'),(UN(loft(R,False)-head()),'Bronze')]
    for i in range(16): p,g=hit(f,(i+.5)/16*2*np.pi,2.15,L);o.append((stud(p,g,.78,.62,9),'Bronze'))
    return o
def flap(cz,cy,rz,ry,T=2.75): # rounded ear guard
    e=(np.sqrt(((Z-cz)/rz)**2+((Y-cy)/ry)**2)-1)*min(rz,ry);e=np.minimum(e,np.maximum(np.abs(Z-cz)-rz,cy-Y));e=np.maximum(e,Y-38.4+.0*Z);p=chm(e,D-T,.6);return np.maximum(np.maximum(p,-(D-1.45)),-(np.abs(X)-3))
def leather2():
    d=np.maximum(np.maximum(D-2.0-.5*sm((Y-40)/5),-S),inner);st=np.maximum(chm(np.abs(np.abs(X)-3.35)-1.25,D-2.7-.6*sm((Y-41)/4),.35),-(D-1.2));st=np.maximum(st,1.2-S)
    band=np.maximum(chm(ell(11.2,11.95),np.abs(S)-1.8,.6),inner);fp=flap(-1.4,33.8,4.9,4.8)
    return [(mesh(d,700,.6),'Oxblood')]+[(mesh(np.maximum(st,-k*X),500,.45),'Linen') for k in(1,-1)]+[(mesh(band,1200,.5),'Oxblood')]+[(mesh(np.maximum(fp,-k*X),480,.5),'Oxblood') for k in(1,-1)]
def feathers():
    e=ell(10.95,11.6);band=np.maximum(chm(e,np.abs(S)-1.75,.4),inner);o=[(mesh(band,700,.5),'Paint')];N0=24;v=np.array([0,.215,1])/q0
    for i in range(N0):
        a=(i+0)/N0*2*np.pi;P=C0+np.array([9.7*np.sin(a),0,0])+v*10.25*np.cos(a);r=np.array([np.sin(a),0,0])+v*np.cos(a);up=n+r*.135;up/=np.linalg.norm(up);w=np.cross(up,r);w/=np.linalg.norm(w);r=np.cross(w,up);ln=8.55 if i%2==0 else 8.0;R=[]
        for h,hw,t,gr in((-.4,1.0,.62,.0),(2.6,1.33,.78,.26),(5.6,1.42,.75,.26),(7.35,.85,.6,.16),(ln+.05,.2,.25,.0)): R.append(np.array([P+up*h+w*x+r*z for x,z in((-hw,0),(0,-t),(hw,0),(hw*.5,t),(0,t-gr),(-hw*.5,t))]))
        o.append((UN(loft(R,False)),'Ivory'))
    for i in range(14): p,g=hit(e,(i+.0)/14*2*np.pi,0);o.append((stud(p,g,.95,.42,9),'Bronze'))
    fp=flap(-1.4,34.0,4.5,4.5,2.6);cap=np.maximum(np.maximum(D-1.0,inner),-S);return o+[(mesh(np.maximum(fp,-k*X),330,.5),'Oxblood') for k in(1,-1)]+[(mesh(cap,260,1.),'Oxblood')]
def sdf2(P): # signed distance to a flat outline, seen from the front
    x,y=X[:,:,0],Y[:,:,0];d=np.full(x.shape,1e9);ins=np.zeros(x.shape,bool);P=np.array(P,float)
    for (a,b),(c,e) in zip(P,np.roll(P,-1,0)):
        t=np.clip(((x-a)*(c-a)+(y-b)*(e-b))/((c-a)**2+(e-b)**2),0,1);d=np.minimum(d,np.hypot(x-a-t*(c-a),y-b-t*(e-b)));ins^=((b>y)!=(e>y))&(x<(c-a)*(y-b)/(e-b+1e-12)+a)
    return np.where(ins,-d,d)[:,:,None].astype(np.float32)
def patina():
    yb=27.9;Zc=Z+.6;t=np.clip((Y-38.5)/11.35,0,1.5);Q=np.clip(1-t**2.2,0,1)**.55;fl=1+.155*np.exp(-np.clip(Y-yb,0,20)/2.3);f=(np.hypot(X/10.3,Zc/11.0)-Q*fl)*9.0
    H_=[(0,38.75),(1.6,39.9),(3.6,41.0),(5.6,40.9),(7.4,39.4),(8.35,36.6),(8.6,33.),(9.2,30.2),(10.6,28.2),(12.9,26.9),(12.9,20)];op=np.maximum(sdf2(H_+[(-a,b) for a,b in H_[::-1] if a]),-(Z-.5))
    hol=np.maximum(f+1.5,Y-37.5);g=np.maximum(np.maximum(np.maximum(f,Y-49.95),yb+.35-Y),inner);g=np.maximum(np.maximum(g,-hol),.35-op)
    ed=np.minimum(op,Y-yb);tr=np.maximum(chm(f-.42,ed-1.05,.25),np.maximum(-ed,np.maximum(-(f+1.75),yb-Y)));tr=np.maximum(tr,inner)
    return [(mesh(g,2000,.5),'Patina'),(mesh(tr,1900,.65),'Bronze')]
def royal():
    h0,h1=-1.7,3.35;q=lambda h:1-(h-h0)*.0245;a,b=11.55,12.2
    low=cone([(h0,q(h0)-.02),(h0+.35,q(h0)),(h1,q(h1)),(h1+.01,.86)],a,b,48)-head();up=cone([(h1-.8,.86),(h1+.0,q(h1)-.012),(8.95,q(8.95)-.01),(9.35,q(9.35)-.045)],a,b,48)-head();boss=cone([(8.8,.235),(10.3,.235),(10.75,.2)],a,b,20);o=[(UN(low),'Paint'),(UN(up+boss),'Bronze')]
    M=None;T=14
    def pt(k,out): th=k*np.pi/T;h=2.45 if k%2 else -.75;s=q(h);return frame([[ (a*s+out)*np.sin(th),h,(b*s+out)*np.cos(th)]])[0]
    for k in range(2*T):
        p0,p1=pt(k,0),pt(k+1,0);d=p1-p0;d/=np.linalg.norm(d);g=pt(k,1)-p0+pt(k+1,1)-p1;g-=d*(g@d);g/=np.linalg.norm(g);w=np.cross(d,g);R=[]
        for p,e in((p0,-.2),(p1,.2)): R.append(np.array([p+d*e+w*x+g*z for x,z in((-.27,-.4),(.27,-.4),(.27,.3),(-.27,.3))]))
        m=loft(R,False);M=m if M is None else M+m
    return o+[(UN(M),'Bronze')]
G=dict(reed=reed,israel=israel,crest=crest,moab=moab,ammon=ammon,aram=aram,hood=hood,rivet=rivet,leather2=leather2,feathers=feathers,patina=patina,royal=royal)
if __name__=='__main__':
    O=pickle.load(open('helm3.pkl','rb')) if os.path.exists('helm3.pkl') else {}
    for k,fn in G.items():
        if A and k not in A: continue
        v=fn();b=np.array([m.bounds for m,_ in v]);print(k,sum(len(m.faces) for m,_ in v),[(t,len(m.faces),m.is_watertight) for m,t in v],b[:,0].min(0).round(2).tolist(),b[:,1].max(0).round(2).tolist(),flush=True);O[k]=[(np.asarray(m.vertices),np.asarray(m.faces),t) for m,t in v]
    pickle.dump(O,open('helm3.pkl','wb'))
