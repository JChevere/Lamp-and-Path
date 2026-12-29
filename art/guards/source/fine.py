# Refined helmets, 27 December 2026: matte wood with small bronze accents. Exact turned and swept solids instead of voxel carving.
import sys
A=sys.argv[1:];sys.argv=['x']
from set1 import *
import set1
def fr(P,t=.215,y0=38.55): # frame whose rings follow the line y = y0 + t z
    P=np.asarray(P,float);q=np.hypot(1,t);c=np.array([0,y0-.6*t,-.6]);return c+P[:,:1]*[1,0,0]+P[:,1:2]*np.array([0,1,-t])/q+P[:,2:]*np.array([0,t,1])/q
def turn(prof,a,b,k=48,t=.215,y0=38.55,off=.5): return loft([fr(poly_(a*q,b*q,b*q,k,h,off),t,y0) for h,q in prof],False)
def band(h0,h1,a,b,c=.4,k=48,t=.215,y0=38.55,bul=0.): 
    e=c/a;m=(h0+h1)/2;P=[(h0,1-e),(h0+c*.45,1-e*.35),(h0+c,1)]+([(m,1+bul/a)] if bul else [])+[(h1-c,1),(h1-c*.45,1-e*.35),(h1,1-e)];return turn(P,a,b,k,t,y0)
def bead(h,a,b,r=.34,k=48,t=.215,y0=38.55): # thin bronze line
    return turn([(h-r,1-.9*r/a),(h-r*.55,1+.55*r/a),(h,1+r/a),(h+r*.55,1+.55*r/a),(h+r,1-.9*r/a)],a,b,k,t,y0)
class Dome:
    def __init__(s,a,b,H,p=.80,r=1.0,flare=0.,h0=-.4,t=.215,y0=38.55,nr=11,k=48): s.a,s.b,s.H,s.p,s.r,s.fl,s.h0,s.t,s.y0,s.nr,s.k=a,b,H,p,r,flare,h0,t,y0,nr,k
    def pr(s,u): # u 0..1 from rim to crown
        x=u*np.pi/2;h=s.H*np.sin(x)**s.r;return h,np.cos(x)**s.p*(1+s.fl*np.exp(-h/1.1))
    def solid(s): return turn([(s.h0,s.pr(0)[1])]+[s.pr(u) for u in np.r_[np.linspace(0,.94,s.nr) if not s.fl else np.r_[0,.03,.07,.12,.18,np.linspace(.27,.94,s.nr-4)],.995]],s.a,s.b,s.k,s.t,s.y0)
    def pt(s,u,th):
        h,q=s.pr(u);return fr([[s.a*q*np.sin(th),h,s.b*q*np.cos(th)]],s.t,s.y0)[0]
    def nrm(s,u,th):
        e=.004;du=s.pt(min(u+e,.999),th)-s.pt(max(u-e,0.),th);dt=s.pt(u,th+e)-s.pt(u,th-e);g=np.cross(dt,du);g/=np.linalg.norm(g);return g if g@(s.pt(u,th)-fr([[0,0,0]],s.t,s.y0)[0])>0 else -g
    def rib(s,path,w,out,n=26,sink=.6): # strip laid over the dome along points (u,th)
        Q=[];Pp=np.array([s.pt(u,t) for u,t in path]);T=np.gradient(Pp,axis=0)
        for i,(u,t) in enumerate(path):
            g=s.nrm(min(u,.985),t);d=T[i]/np.linalg.norm(T[i]);g=g-d*(g@d);g/=np.linalg.norm(g);v=np.cross(d,g);k=out[i] if np.ndim(out) else out;c=min(.32,k*.6);Q.append(np.array([Pp[i]+v*x+g*z for x,z in((-w,-sink),(w,-sink),(w,k-c),(w-c,k),(-w+c,k),(-w,k-c))]))
        return loft(Q,False)
    def over(s,u0,u1,n=15): return [(u,0.) for u in np.linspace(u0,.985,n)]+[(u,np.pi) for u in np.linspace(.985,u1,n)]
HD=lambda M:UN(max((M-head()).decompose(),key=lambda q:q.volume()))
def reed():
    g=[m for m in set1.reed()[1:]];return [(HD(band(-1.95,1.85,10.6,11.25,.45)),'Paint'),(HD(bead(1.0,10.62,11.27,.36)),'Bronze')]+g
def israel():
    d=Dome(9.95,10.55,10.75,p=1.12,r=1.0,nr=9,k=40);rim=turn([(1.0*np.sin(x),1+1.0*np.cos(x)/10.9) for x in np.linspace(-1.45,1.45,8)],10.55,11.2,44);M=None
    for i in range(4): m=d.rib([(u,np.pi/4+i*np.pi/2) for u in np.linspace(.03,.93,11)],.5,.32);M=m if M is None else M+m
    return [(HD(d.solid()+M),'Umber'),(HD(rim),'Umber'),(HD(bead(1.15,10.0,10.6,.36,k=36)),'Bronze'),(UN(turn([(9.7,.17),(10.75,.17),(11.1,.14),(11.3,.08)],9.95,10.55,18)),'Bronze')]
def crest():
    cut=(39.75-.60*(9-Z)-Y)/1.166;f=np.maximum(cham(D-(1.85+.3*sm((44-Y)/8)),cut,.55),inner);f=np.maximum(f,-np.maximum(np.abs(cut+2.1)-.17,-(D-1.7)))
    R=[];c=np.array([0,37.1,-.7])
    for i,an in enumerate(np.linspace(38,150,23)):
        e=min(i,22-i);rr=10.0+min(1,.34+.33*e)*2.75;x=np.radians(an);u=np.array([0,np.sin(x),np.cos(x)]);w=1.55;R.append(np.array([c+u*r+[s,0,0] for s,r in((-w,8.6),(w,8.6),(w,rr-.45),(w-.45,rr),(-w+.45,rr),(-w,rr-.45))]))
    return [(mesh(f,3000,.75),'Indigo'),(HD(loft(R,False)),'Paint')]
def moab():
    d=Dome(9.75,10.35,10.35,k=42,nr=9);o=[(HD(d.solid()),'Chestnut')];M=None
    for i in range(3): 
        th=i*np.pi/3;p=[(u,th) for u in np.linspace(.03,.985,9)]+[(u,th+np.pi) for u in np.linspace(.985,.03,9)];m=d.rib(p,.95,.62);M=m if M is None else M+m
    return o+[(HD(M),'Ochre'),(HD(band(-1.5,1.35,11.2,11.85,.5,k=42)),'Ochre'),(HD(turn([(10.2,.19),(11.2,.19),(11.5,.12)],9.75,10.35,16)),'Bronze')]
def ammon():
    E=lambda y,a,b,k=48:np.c_[a*np.sin((np.arange(k)+.5)/k*2*np.pi),np.full(k,y),-.5+b*np.cos((np.arange(k)+.5)/k*2*np.pi)]
    crown=loft([E(40.0,11.0,11.6),E(40.45,11.4,12.0),E(47.7,11.9,12.5),E(48.25,11.8,12.4),E(48.6,11.4,12.0)],False)-loft([E(48.0,10.3,10.9),E(49,10.75,11.35)],False)-head()
    sh=loft([E(26,10.95,11.6),E(33,10.75,11.4),E(41,10.6,11.2)],False)-loft([E(25,9.35,10.0),E(33,9.2,9.9),E(40.6,9.1,9.8)],False)
    q=np.array([(-14,30.2),(-3,30.2),(-1.0,29.7),(2.8,27.9),(4.2,27.9),(5.2,29.2),(5.9,32.4),(5.3,34.4),(4.6,36.2),(4.6,41),(-14,41)]);cs=m3.CrossSection([q]);cs=cs if cs.area()>0 else m3.CrossSection([q[::-1]]);sh=sh^cs.extrude(30).transform([[0,0,1,-15],[0,1,0,0],[1,0,0,0]])
    ln=loft([E(41.0,11.2,11.8),E(41.2,11.72,12.32),E(41.75,11.76,12.36),E(41.95,11.2,11.8)],False)-loft([E(40,9.8,10.4),E(43,9.8,10.4)],False)
    return [(UN(crown+sh),'Paint'),(UN(ln),'Bronze')]
def aram():
    pf=[(-.4,1),(1.5,.985),(2.6,.935),(3.8,.865),(5.0,.775),(6.2,.672),(7.4,.555),(8.5,.44),(9.5,.33),(10.4,.225),(11.1,.13),(11.5,.05)]
    tip=[(h,q+.035) for h,q in((9.2,.36),(9.5,.33),(10.4,.225),(11.05,.13))]+[(11.55,.05)]
    return [(HD(turn(pf,9.9,10.55)),'Umber'),(HD(band(-1.9,1.7,11.2,11.85,.5)),'Paint'),(UN(turn(tip,9.9,10.55,24)),'Bronze')]
def hull(P): P=np.array(P,float);return m3.Manifold.hull_points(np.r_[P,P*[-1,1,1]])
def vee(y0,s,top=60.): q=np.array([(0,y0),(16,y0+s*16),(16,top),(-16,top),(-16,y0+s*16)]);cs=m3.CrossSection([q]);cs=cs if cs.area()>0 else m3.CrossSection([q[::-1]]);return cs.extrude(20).translate((0,0,-21))
def hood():
    o=hull([(0,49.0,8.0),(0,49.9,0),(0,48.0,-6.5),(0,41.5,-11.4),(0,33,-11.9),(4.6,47.4,6.5),(5.4,48.2,-1),(5.0,45.8,-7.6),(9.4,43.0,5.2),(10.6,41.5,-1),(8.4,40.5,-8.4),(11.9,33,2.6),(12.0,32.5,-3),(9.4,33,-9.6),(0,47.6,12.2),(5.4,45.4,11.2),(9.8,40.6,9.6),(11.5,34,7.6),(10.4,29.2,6.9),(8.6,26.6,6.4),(11.6,28.6,1),(11.2,28.4,-5),(0,29.4,-11.6),(7.4,29,-9.8)])
    sk=hull([(0,30.6,-10.8),(0,26.0,-13.2),(6.6,26.2,-12.0),(11.0,26.4,-7.8),(12.4,26.6,-1.5),(12.0,26.2,3.4),(8.6,25.9,6.3),(11.4,31.6,-1),(10.8,31.2,-6),(10.6,31.0,4.4),(6,31.0,-10)])
    b=o+sk;b=b+(o.translate((0,0,-.42))^vee(32.6,.95))+(o.translate((0,.0,-.84))^vee(38.6,.95))
    cav=hull([(0,44.9,17),(6.7,42.3,17),(9.3,35.5,17),(8.0,28.6,17),(5.4,25.0,17),(0,24.2,17),(0,43.6,5.0),(6.1,41.4,5.0),(8.5,35.6,3.4),(7.2,28.8,2.6),(5.0,24.8,2.4),(0,24.2,2.4)])
    nk=m3.Manifold.cylinder(14,6.7,6.7,40).rotate((-90,0,0)).translate((0,18,0));nk=nk if nk.bounding_box()[4]>28 else m3.Manifold.cylinder(14,6.7,6.7,40).rotate((90,0,0)).translate((0,32,0))
    return [(UN(max((b-cav-nk-head()).decompose(),key=lambda q:q.volume())),'Paint')]
def rivet():
    d=Dome(9.7,10.3,12.4,.78,flare=.13,h0=-.35,t=.29,y0=36.55);o=[(HD(d.solid()),'Umber')];o.append((HD(d.rib(d.over(.24,.24),1.0,.6)),'Bronze'))
    for i in range(16): t=(i+.5)/16*2*np.pi;o.append((stud(d.pt(.15,t),d.nrm(.15,t),.74,.6,10),'Bronze'))
    return o
def flaps(cz,cy,rz,ry,n): fp=np.maximum(flap(cz,cy,rz,ry,2.7),S+1.0);return [(mesh(np.maximum(fp,-k*X),n,.8),'Oxblood') for k in(1,-1)]
def leather2():
    d=Dome(9.95,10.6,10.75,nr=9,k=42);o=[(HD(d.solid()),'Oxblood'),(HD(d.rib(d.over(.04,.04,11),2.0,.55)),'Linen')]
    return o+[(HD(band(-1.8,1.75,11.15,11.85,.55,k=42)),'Oxblood'),(HD(bead(1.95,10.35,11.0,.3,k=36)),'Bronze')]+flaps(-1.4,33.9,4.4,4.5,420)
def feathers():
    o=[q for q in set1.feathers() if q[1]=='Ivory'];d=Dome(9.0,9.6,8.6,nr=6,k=22)
    for i in range(14): t=i/14*2*np.pi;p=fr([[10.95*np.sin(t),0,11.6*np.cos(t)]])[0];g=fr([[11.95*np.sin(t),0,12.6*np.cos(t)]])[0]-p;o.append((stud(p,g/np.linalg.norm(g),.9,.42,8),'Bronze'))
    return [(HD(band(-1.75,1.75,10.95,11.6,.4,k=32)),'Paint'),(UN(d.solid()),'Oxblood')]+o+flaps(-1.4,34.0,4.2,4.4,250)
def patina():
    k=52;c=-.6;Pf=[(27.9,1.125),(28.3,1.11),(29.0,1.085),(30.2,1.05),(32,1.02),(35,1.005),(39,.99)]+[(39+10.9*np.sin(x),.99*np.cos(x)**.86) for x in np.linspace(.25,1.5,9)]
    L=lambda g,y0=0,y1=99:loft([poly_(10.35*q+g,11.05*q+g,11.05*q+g,k,y,.5,c) for y,q in Pf if y0<=y<=y1],False)
    H_=[(0,38.9),(1.5,39.75),(3.4,40.5),(5.3,40.4),(6.9,39.5),(7.9,37.9),(8.3,35.6),(8.45,33.),(8.7,30.6),(9.2,28.6),(9.8,27.0),(9.8,20)];q=np.array(H_+[(-a,b) for a,b in H_[::-1] if a]);cs=m3.CrossSection([q]);cs=cs if cs.area()>0 else m3.CrossSection([q[::-1]])
    ex=lambda g:(cs.offset(g,m3.JoinType.Round,2.,24) if g else cs).extrude(16).translate((0,0,.5))
    hol=loft([poly_(10.35*q_-1.5,11.05*q_-1.5,11.05*q_-1.5,k,y,.5,c) for y,q_ in [(27,1.17)]+Pf[1:6]]+[poly_(7.5,8.2,8.2,k,38.2,.5,c)],False)
    sh=L(0)-hol-head();bot=m3.Manifold.cube((40,2,40),True);low=lambda y:m3.Manifold.cube((60,20,60),True).translate((0,y-10,0))
    g=sh-ex(.45)-low(28.35);tr=((L(.38)-hol-head())^(ex(.95)+low(28.85)))-ex(0)
    big=lambda M:max(M.decompose(),key=lambda q:q.volume());return [(UN(big(g)),'Olive'),(UN(big(tr)),'Bronze')]
def royal():
    o=set1.royal();h1=3.35;q=lambda h:1-(h+1.7)*.0245;a,b=11.55,12.2
    up=turn([(2.55,.86),(h1,q(h1)-.012),(8.7,q(8.7)-.012),(9.1,q(9.1)-.03),(9.35,q(9.35)-.07)],a,b,48);return [o[0],(HD(up),'Umber'),(HD(bead(h1+.1,a*.868,b*.868,.33)),'Bronze'),(UN(turn([(8.9,.215),(10.15,.215),(10.45,.195),(10.6,.15)],a,b,24)),'Bronze'),o[2]]
def roundh():
    d=Dome(9.95,10.55,11.35,nr=9,k=40);s=d.solid();T=28;M=None
    for k in range(T):
        p=[d.pt(.085+.085*(j%2),(j*np.pi*2/T)) for j in(k,k+1)];g=[d.nrm(.13,(j*np.pi*2/T)) for j in(k,k+1)];w=np.cross(p[1]-p[0],g[0]);w/=np.linalg.norm(w);R=[]
        e=(p[1]-p[0])/np.linalg.norm(p[1]-p[0])*.12
        for P,G,s_ in((p[0],g[0],-1),(p[1],g[1],1)): R.append(np.array([P+e*s_-G*.42,P+e*s_+w*.26+G*.4,P+e*s_-w*.26+G*.4]))
        m=loft(R,False);M=m if M is None else M+m
    return [(HD(s-M),'Umber'),(HD(band(-1.5,1.2,11.2,11.85,.45,k=40)),'Paint'),(HD(bead(1.3,10.2,10.8,.36,k=32)),'Bronze')]
G=dict(reed=reed,israel=israel,crest=crest,moab=moab,ammon=ammon,aram=aram,hood=hood,rivet=rivet,leather2=leather2,feathers=feathers,patina=patina,royal=royal,roundh=roundh)
if __name__=='__main__':
    O=pickle.load(open('helm4.pkl','rb')) if os.path.exists('helm4.pkl') else {}
    for k,fn in G.items():
        if A and k not in A: continue
        try: v=fn()
        except Exception as e:
            import traceback;print(k,'FAILED');traceback.print_exc(limit=-3);continue
        b=np.array([m.bounds for m,_ in v]);print(k,sum(len(m.faces) for m,_ in v),'closed',all(m.is_watertight for m,_ in v),b[:,0].min(0).round(2).tolist(),b[:,1].max(0).round(2).tolist(),[(t,len(m.faces)) for m,t in v if len(m.faces)>100],flush=True);O[k]=[(np.asarray(m.vertices),np.asarray(m.faces),t) for m,t in v]
    pickle.dump(O,open('helm4.pkl','wb'))
