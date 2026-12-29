# The gold guard: on patrol, mid-stride, spear over his shoulder, short cape, crested bronze cap. Same carving as whole.py. Millimetres, y up, facing +z.
from whole import *
import whole
def grid(O,I): # a thick sheet from two matching grids of points [rows][cols]
    O,I=np.array(O,float),np.array(I,float);n,m=O.shape[:2];V=np.r_[O.reshape(-1,3),I.reshape(-1,3)];a=lambda i,j:i*m+j;b=lambda i,j:n*m+i*m+j;F=[]
    for i in range(n-1):
        for j in range(m-1): F+=[(a(i,j),a(i,j+1),a(i+1,j+1)),(a(i,j),a(i+1,j+1),a(i+1,j)),(b(i,j),b(i+1,j+1),b(i,j+1)),(b(i,j),b(i+1,j),b(i+1,j+1))]
    for i in range(n-1): F+=[(a(i,0),a(i+1,0),b(i+1,0)),(a(i,0),b(i+1,0),b(i,0)),(a(i,m-1),b(i+1,m-1),a(i+1,m-1)),(a(i,m-1),b(i,m-1),b(i+1,m-1))]
    for j in range(m-1): F+=[(a(0,j),b(0,j+1),a(0,j+1)),(a(0,j),b(0,j),b(0,j+1)),(a(n-1,j),a(n-1,j+1),b(n-1,j+1)),(a(n-1,j),b(n-1,j+1),b(n-1,j))]
    M=MF(V,F);return M if M.volume()>0 else MF(V,np.array(F)[:,::-1])
TW=[(7.4,1.17),(7.75,1.19),(8.6,1.165),(10.5,1.08),(12.6,.97),(14.2,.90),(16.5,.92),(19.2,.985),(20.8,.985),(22.2,.93),(23.3,.83),(24.1,.70),(24.6,.58)]
tq=lambda y:np.interp(y,*zip(*TW))
def tunic(k=80):
    ys=[7.4,7.75,8.6,9.6,10.6,11.6,12.6,14.2,15.4,16.8,18.2,19.6,20.8,21.6,22.2,22.8,23.3,23.8,24.1,24.6];R=[];H=[]
    fold=lambda y,t:1+.050*np.clip((13-y)/5.4,0,1)**1.1*np.cos(9*t+.5)
    t=(np.arange(k)+.5)/k*2*np.pi;S=lambda y,e=0:np.c_[(7.7*tq(y)*fold(y,t)+e)*np.sin(t),np.full(k,y),(6.6*tq(y)*fold(y,t)+e)*np.cos(t)]
    o=[(UN(loft([S(y) for y in ys],False)),'Rust')]
    o.append((UN(loft([S(7.1,.0),S(7.15,.32),S(7.45,.55),S(9.3,.50),S(9.6,.28),S(9.65,-.4)],False)),'Paint'));return o # gold hem
def boot(x,z,lift,toe=0.): # a short laced boot: sole, foot and shaft. lift: how far the heel is off the ground
    T=np.radians(lift);q=np.array([x,.0,z+3.2]) # turns over the ball of the foot
    def P(a): a=np.array(a,float);y=a[:,1]*np.cos(T)-(a[:,2]-3.2)*np.sin(T);w=a[:,1]*np.sin(T)+(a[:,2]-3.2)*np.cos(T);c,s=np.cos(toe),np.sin(toe);return np.c_[a[:,0]*c+w*s+q[0],y+q[1],-a[:,0]*s+w*c+q[2]]
    oval=lambda y,a,zf,zb,k=28:np.array([[a*np.sin(t)*(1+.10*np.cos(t)),y,(zf if np.cos(t)>0 else zb)*np.cos(t)+.9] for t in (np.arange(k)+.5)/k*2*np.pi])
    H=m3.Manifold.hull_points
    sole=H(np.r_[P(oval(-.15,2.35,4.4,3.2)),P(oval(.75,2.45,4.5,3.3))]);foot=H(np.r_[P(oval(.6,2.2,4.15,3.0)),P(oval(1.7,2.15,3.75,2.9)),P(oval(2.7,1.65,2.6,2.8)),P(oval(3.6,1.5,.9,2.7))])
    top=P([(0,6.4,-1.2)])[0];return [(UN(sole),'Choc'),(UN(foot),'Boot')],P
def leg(x,z,lift,knee,toe): # bare shin and knee between boot and tunic
    o,P=boot(x,z,lift,toe);an=P([(0,3.0,-.75)])[0];hi=np.array([x*.92,10.5,z*.25]);kn=np.array(knee,float)
    fn=lambda X_,Y_,Z_:smin(cap(X_,Y_,Z_,hi,kn,2.6,2.05),cap(X_,Y_,Z_,kn,an,2.05,1.65),1.2);A=np.array([hi,kn,an])
    o.append((blob(fn,A.min(0)-4,A.max(0)+4,700),'Skin'))
    d=(kn-an)/np.linalg.norm(kn-an);c0=an+d*.4;c1=an+d*2.9
    o.append((UN(limb(c0,c1,2.05,2.30,24,4)+limb(an-d*1.0,c0+d*.3,1.95,2.07,24,3)+ball(an,2.0,24)+limb(c1-d*.55,c1+d*.35,2.62,2.62,24,3)),'Boot'))
    return o
def cape(): # hangs from the shoulders and swings out behind him as he walks
    n,m=20,85;O=[];I=[];sm_=lambda x:x*x*(3-2*x)
    for i in range(n):
        s=(i/(n-1))**1.15;top=sm_(min(1,s/.17));y=24.3-15.9*s;A=np.radians(58+27*sm_(np.clip((s-.50)/.42,0,1)));sw=7.4*s**1.6;a=5.9+2.45*top+3.3*s;b=5.0+2.15*top+2.6*s;R=[];Q=[]
        for j in range(m):
            q=j/(m-1);t=np.pi-A+2*A*q;c_=np.cos(2*np.pi*4.5*q+np.pi*.5*0+.25);f=1.2*np.clip(s-.27,0,1)**.8*c_;e=min(j,m-1-j)/5;th=1.15*min(1,.4+.6*e)
            nx,nz=np.sin(t),np.cos(t);back=(1-nz)/2;hem=.55*s**3*np.cos(2*np.pi*4.5*q+.25);r=np.array([(a+f)*nx,y+hem,(b+f)*nz-sw*back]);R.append(r+[th*.5*nx,0,th*.5*nz]);Q.append(r-[th*.5*nx,0,th*.5*nz])
        O.append(R);I.append(Q)
    o=[(UN(grid(O,I)),'Paint')]
    # the shoulder cape: wide enough to lie over both shoulders, a little higher in front so that his heart-guard shows
    K=64;aa=(np.arange(K)+.5)/K*2*np.pi;L=lambda R:loft([np.c_[a*np.sin(aa),y+1.15*np.clip(np.cos(aa),0,1)**2*np.clip((25.-y)/4,0,1),b*np.cos(aa)] for y,a,b in R],False)
    o.append((UN(L([(19.7,11.6,8.8),(19.75,12.1,9.3),(20.1,12.3,9.6),(21.2,11.9,9.35),(22.2,11.25,8.75),(23.1,10.45,7.9),(23.9,9.3,7.05),(24.6,7.7,6.1),(25.3,5.2,4.9)])),'Paint'));o.append((UN(rnd(24.4,26.0,5.35,5.1,.75,c=.0)),'Paint'))
    for s in(1,-1): o.append((UN(gem(1.15,30).scale((1.,1.,.7)).translate((s*6.0,22.6,7.3))),'AgedCut'))
    return o
def helmet():
    d=Dome(9.95,10.6,9.6,p=.92,r=1.0,nr=11,k=48);o=[(UN(d.solid()),'Aged'),(UN(band(-1.9,1.5,11.25,12.05,.6)),'Aged')]
    c=np.array([0,37.6,-.6]);tl=np.arctan(.215)
    def P(an,r,x): a=np.radians(an);return c+np.array([x,r*np.sin(a),r*np.cos(a)])
    a0,a1=32,172;R=[]
    for an in np.linspace(a0,a1,25): R.append(np.array([P(an,r,x) for x,r in((-1.75,8.8),(1.75,8.8),(1.75,11.55),(1.35,11.95),(-1.35,11.95),(-1.75,11.55))]))
    o.append((UN(loft(R,False)),'Aged'));K=8;w=(a1-a0-6)/K # horsehair crest: eight clean blocks, tallest over the brow
    for k in range(K):
        s=a0+3+k*w;e=s+w-1.1;h=lambda an:15.7-1.9*((an-88)/80)**2;R=[]
        for q,cut in((0,.35),(.07,0),(.5,-.12),(.93,0),(1,.35)):
            an=s+(e-s)*q;H_1=h(an)-cut;R.append(np.array([P(an,r,x) for x,r in((-1.3,11.3),(1.3,11.3),(1.62-cut,H_1-.75),(1.0,H_1),(-1.0,H_1),(-1.62+cut,H_1-.75))]))
        o.append((UN(loft(R,False)),'CrestCut'))
    return o
def head_():
    o=[]
    for m,t in headset(False):
        if t in('Aged','Paint'): continue
        if t in('HairCut','Hair'): t={'HairCut':'HairBCut','Hair':'HairB'}[t]
        o.append((m,t))
    # brows a little more level than the red guard's, and a shorter beard that ends in a point
    keep=[q for q in o if q[1] not in('HairBCut',)]
    for s in(1,-1):
        B=np.array([(1.45,36.35),(6.35,37.05),(6.35,38.45),(1.45,37.8)]);R=[np.array([[s*x,y,z_] for x,y in (B if z_<8 else B.mean(0)+(B-B.mean(0))*[.96,.82])]) for z_ in(6.6,8.75,9.15)];keep.append((UN(loft(R,False)),'HairBCut'))
    b=mirh([(0,32.15,9.5),(2.0,32.35,9.5),(5.4,33.0,9.25),(7.75,34.7,7.0),(8.95,36.6,3.4),(8.95,36.8,-1.2),(0,29.8,10.7),(3.4,29.7,10.3),(6.4,29.8,8.4),(8.75,29.4,4.8),(8.4,29.4,-1.6),(8.9,36.0,-1.8),(1.5,23.9,9.1),(4.3,25.8,5.4),(4.2,26.2,1.5),(0,23.6,9.4)]);keep.append((UN(b),'HairBCut'));return keep+helmet()
def spear2(A,B): # the red guard's spear, cut shorter and laid along a line from its butt A towards B
    RGs=whole.RG;o=whole.spear(0,0);R=[];A,B=np.array(A,float),np.array(B,float);d=(B-A)/np.linalg.norm(B-A);u=np.cross(d,[1,0,0]);u/=np.linalg.norm(u);v=np.cross(u,d);L=8.5
    for m,t in o:
        m=m.copy();V=np.array(m.vertices);y=V[:,1];y2=np.where(y>41.6,y-L,np.where(y>2.8,2.8+(y-2.8)*(41.6-L-2.8)/(41.6-2.8),y));V=A+V[:,:1]*v+np.c_[y2]*d+V[:,2:]*u;m.vertices=V
        if m.volume<0: m.invert()
        R.append((m,t))
    return R
def sword(): # a short bronze sword in a leather sheath on his belt
    A=np.array([-7.3,15.2,5.0]);B=np.array([-10.3,6.2,.6]);d=(B-A)/np.linalg.norm(B-A);f=np.array([-.8,.05,.75]);f-=d*(f@d);f/=np.linalg.norm(f);u=np.cross(d,f);X_=lambda P:loft([np.array([A+d*y+u*a*s+f*b*c for s,c in((-.55,1),(.55,1),(1,.3),(1,-.3),(.55,-1),(-.55,-1),(-1,-.3),(-1,.3))]) for y,a,b in P],False)
    return [(UN(X_([(0,1.18,.62),(8.6,1.05,.56),(9.8,.72,.45),(10.5,.25,.2)])),'Boot'),(UN(X_([(-.15,1.35,.8),(1.0,1.35,.8)])),'Aged'),(UN(X_([(8.7,1.18,.68),(9.9,.86,.6),(10.8,.3,.3)])),'Aged'),(UN(X_([(-1.0,2.0,.62),(-.8,2.15,.7),(-.15,1.95,.62)])),'Aged'),(UN(X_([(-3.6,.6,.6),(-2.4,.72,.7),(-.8,.62,.6)])),'Choc'),(UN(gem(1.02,30).translate(tuple(A-d*4.1))),'AgedCut')]
def disc_(c,f,P,k=44):
    f=np.array(f,float);f/=np.linalg.norm(f);u=np.cross([0,1,0],f);u/=np.linalg.norm(u);w=np.cross(f,u);return loft([np.array([np.array(c)+f*h+(u*np.sin(t)+w*np.cos(t))*r_ for t in np.arange(k)/k*2*np.pi]) for h,r_ in P],False)
def harness(): # round bronze heart-guard on crossed leather straps, and a broad belt
    o=[(UN(rnd(12.5,15.4,7.75,6.85,.8,bul=.12)),'Hide')];S=lambda t,y,e:np.array([(7.7*tq(y)+e)*np.sin(t),y,(6.6*tq(y)+e)*np.cos(t)])
    for s in(1,-1):
        R=[]
        for q in np.linspace(-.25,1.12,15):
            t=s*(-1.0+1.75*q);y=14.6+7.9*q;p=S(t,y,0);nx=np.array([np.sin(t),.05,np.cos(t)]);T_=S(s*(-1.0+1.75*(q+.02)),14.6+7.9*(q+.02),0)-p;T_/=np.linalg.norm(T_);g=np.cross(T_,nx);g/=np.linalg.norm(g);R.append(np.array([p+g*a+nx*b for a,b in((-1.15,-.7),(1.15,-.7),(1.15,.30),(.85,.52),(-.85,.52),(-1.15,.30))]))
        o.append((UN(loft(R,False)),'Hide'))
    c=S(0,18.3,.15);o.append((UN(disc_(c,(0,.06,1),[(-.6,3.0),(.35,3.35),(.75,3.2),(.80,2.6),(.62,2.35),(1.0,1.6),(1.18,.5)])),'Aged'));o.append((UN(gem(.95,30).translate(tuple(c+[0,.05,1.15]))),'AgedCut'))
    b=S(0,13.95,0);o.append((UN(disc_(b,(0,0,1),[(-.4,1.45),(1.0,1.55),(1.3,1.25),(1.45,.5)],8)),'AgedCut'));return o
def gold():
    o=tunic()+harness()+cape()+[(UN(lv([(23,1),(31,.96)],4.4,4.4,32)),'Skin')]
    ha=(11.2,18.0,7.4);hs=(-12.0,10.9,-1.6)
    for a in(arm((7.4,20.9,-.2),(11.6,15.4,1.0),ha,1),arm((-7.4,20.9,-.2),(-11.3,15.3,-2.6),hs,-1)): o+=[(m,'Rust' if t=='Paint' else t) for m,t in a]
    o+=spear2((10.4,11.6,15.1),(12.6,30.4,-7.6));o+=sword()+seat(head_(),.76,24.0,26.9,.3)
    R=[]
    for m,t in o: # he leans into his step
        m=m.copy();V=np.array(m.vertices);V[:,2]+=np.clip(V[:,1]-9,0,None)*.05;m.vertices=V;R.append((m,t))
    for l in(leg(-3.7,4.6,0,(-3.3,6.8,4.0),-.12),leg(3.7,-4.9,24,(3.9,7.2,.2),.10)): R+=l
    L=[]
    for m,t in R: m=m.copy();m.vertices=np.array(m.vertices)+[0,UPB,0];L.append((m,t))
    return L+base()
if __name__=='__main__':
    O=pickle.load(open('helm4.pkl','rb'));v=gold();v=[(m,dict(Bronze='Aged',Aged='BronzeArm',AgedCut='BronzeArmCut').get(t,t)) for m,t in v]
    b=np.array([m.bounds for m,_ in v]);print('pieces',len(v),'tris',sum(len(m.faces) for m,_ in v),'open:',[t for m,t in v if not m.is_watertight],b[:,0].min(0).round(1),b[:,1].max(0).round(1));O['wholeG']=[(np.asarray(m.vertices),np.asarray(m.faces),t) for m,t in v];pickle.dump(O,open('helm4.pkl','wb'))
