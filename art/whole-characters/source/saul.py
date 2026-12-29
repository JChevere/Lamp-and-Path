# King Saul, in the two scenes of the first one: awake on his throne with the spear across his knees, and asleep in the camp with the spear stuck in the ground by his head (1 Samuel 26:7).
# His head and shoulder cape are King David's, with a grey beard and a plain crown. Parts: head and spear (used in both scenes, placed by the game), throne (with the man seated), bed (with the man under his blanket).
from archerw import *
import pickle
STEP=80.
def cbox(x0,x1,y0,y1,z0,z1,b=.6): # a block with planed edges
    P=[]
    for x,sx in((x0,1),(x1,-1)):
        for y,sy in((y0,1),(y1,-1)):
            for z,sz in((z0,1),(z1,-1)): P+=[(x+sx*b,y+sy*b,z),(x+sx*b,y,z+sz*b),(x,y+sy*b,z+sz*b)]
    return UN(H_(P))
def cushion(x0,x1,y0,y1,z0,z1,r=1.6): # a stuffed pillow: rounded, fuller in the middle
    c=np.array([(x0+x1)/2,(y0+y1)/2,(z0+z1)/2]);h=np.array([x1-x0,y1-y0,z1-z0])/2;R=[]
    for v in np.linspace(-1,1,13):
        k=(1-abs(v)**3.2)**.45*.98+.02;t=(np.arange(56)+.5)/56*2*np.pi;f=lambda a:np.sign(a)*np.abs(a)**.42;R.append(np.c_[c[0]+h[0]*(.86+.14*k)*f(np.sin(t))*min(1,k+.12),np.full(56,c[1]+h[1]*v),c[2]+h[2]*(.86+.14*k)*f(np.cos(t))*min(1,k+.12)])
    return UN(loft(R,False))
def crownS(): # a plain gold crown: a band with two raised edges and eight points, no stones
    y,z,a,b,N0=50.6,-1.3,11.9,12.6,8;k=64;tl=.05;R=lambda h,e:np.array([[(a+e)*np.sin(t),y+h+tl*(b+e)*np.cos(t),z+(b+e)*np.cos(t)] for t in (np.arange(k)+.5)/k*2*np.pi]);hole=loft([R(-2,-1.35),R(14,-1.35)],False)
    o=[(UN(loft([R(0,-.2),R(.1,.25),R(.5,.5),R(.95,.4),R(1.1,.05),R(3.4,.05),R(3.55,.4),R(4.0,.5),R(4.4,.25),R(4.5,-.2)],False)-hole),'Crown')];P=lambda t,h,e:np.array([(a+e)*np.sin(t),y+h+tl*(b+e)*np.cos(t),z+(b+e)*np.cos(t)])
    for i in range(N0): t=i/N0*2*np.pi;w=np.pi/N0*.90;H=5.6 if i%2==0 else 4.6;o.append((UN(H_([P(t-w,4.2,.1),P(t+w,4.2,.1),P(t,4.2,.55),P(t-w,4.2,-1.2),P(t+w,4.2,-1.2),P(t-.045,4.2+H,.6),P(t+.045,4.2+H,.6),P(t,4.2+H,-.2),P(t,4.2+H*.5,.85)])),'Crown'))
    return o
def head_(): h=head_king(False);h=h[:len(h)-len(crown())]+crownS();return put([(m,'GreyCut' if t=='HairBCut' else t) for m,t in h],.76,28.5,0,0)
UPY=5.6;ZB=2.6 # how far the seated body is raised and moved forward
def throne_():
    o=[(cbox(-18,18,0,2.7,-16,20,.7),'Stone'),(cbox(-15.4,15.4,2.5,5.2,-14.4,17.4,.6),'Cream')]
    o+=[(cbox(-10.6,10.6,5,16.2,-10.5,6.4,.6),'Boot'),(cbox(-12.6,12.6,5,44.6,-13.6,-10.4,.7),'Boot'),(cushion(-9.8,9.8,15.4,19.2,-10,6.9),'Wine'),(cbox(-9.6,9.6,20.5,41.6,-10.8,-9.7,.5),'Wine')]
    top=lambda q:44.0+3.4*np.cos(q*np.pi/2);R=[]
    for q in np.linspace(-1,1,17): x=13.0*q;y=top(q);R.append(np.array([(x,y-2.6,-14),(x,y-2.6,-10.1),(x,y+.2,-9.8),(x,y+1.0,-10.6),(x,y+1.0,-13.4),(x,y+.2,-14.2)]))
    o.append((UN(loft(R,False)),'Crown'))
    for i in range(5): o.append((flats(((i-2)*3.9,40.2,-9.6),(.6,.6,.5),20,i),'AgedCut'))
    for s in(1,-1):
        o+=[(cbox(min(s*10.6,s*13.4),max(s*10.6,s*13.4),5,18.3,-11,6.0,.6),'Boot'),(cbox(min(s*10.2,s*13.9),max(s*10.2,s*13.9),18.0,19.9,-10.6,7.2,.7),'Crown'),(cbox(min(s*10.5,s*13.6),max(s*10.5,s*13.6),5,18.4,5.0,7.6,.6),'Boot'),(flats((s*12.05,21.1,6.2),(1.9,1.9,1.9),40,7),'AgedCut'),(flats((s*12.7,47.0,-12),(2.3,2.3,2.3),40,9),'AgedCut')]
        for i in range(3): o.append((flats((s*12.05,8.4+3.6*i,7.6),(.95,.95,.6),24,i),'AgedCut'))
    # the man, seated
    B=[]
    tn=tunic()[0][0];tr=UN(MF(tn.vertices,tn.faces).trim_by_plane((0,1,0),12.6));B.append((tr,'Paint'))
    C=[(20.0,11.7,8.9),(20.2,11.95,9.15),(21.2,11.7,9.0),(22.2,11.15,8.5),(23.1,10.4,7.7),(23.9,9.3,7.05),(24.6,7.7,6.1),(25.3,5.2,4.9)];L=lambda R:loft([poly_(a,b,b,64,y,.5) for y,a,b in R],False)
    B+=[(UN(L(C)),'SaulCape'),(UN(L([(19.55,11.5,8.7),(19.6,12.0,9.2),(19.85,12.3,9.5),(20.95,12.15,9.35),(21.2,11.85,9.1),(21.25,11.2,8.5)])),'Crown'),(UN(rnd(24.4,26.0,5.35,5.1,.75)),'Crown'),(UN(lv([(23,1),(31,.96)],4.6,4.6,32)),'Skin'),(UN(rnd(12.6,15.3,7.85,6.95,.75,bul=.12)),'Hide')]
    c=SS(0,13.95,0);B.append((UN(disc_(c,(0,0,1),[(-.4,1.9),(1.05,2.05),(1.4,1.7),(1.55,.7)],10)),'AgedCut'));V=np.array([0,UPY,ZB])
    for m,t in B: m=m.copy();m.vertices=np.array(m.vertices)+V;o.append((m,t))
    J=[(np.array([s*3.5,20.7,2.0]),np.array([s*4.5,20.7,11.0]),np.array([s*4.9,9.0,12.4])) for s in(1,-1)] # lap and knees under the long robe
    def fn(x,y,z,g=0.):
        f=smin(cap(x,y,z,np.array([0,20.0,1.0]),np.array([0,19.4,9.6]),4.3,4.2),cap(x,y,z,np.array([0,19.4,9.6]),np.array([0,8.6,12.3]),4.2,4.6),1.2)
        for h,k,a in J:
            d=smin(cap(x,y,z,h,k,4.3,3.9),cap(x,y,z,k,a,3.7,4.0),1.4);f=smin(f,d,3.0)
        return f-g
    lo=(-12,6,-4);hi=(12,27,18);rb=blob(fn,lo,hi,5200);M=MF(rb.vertices,rb.faces).trim_by_plane((0,1,0),7.0);o.append((UN(M),'Paint'));hb=blob(lambda x,y,z:fn(x,y,z,.42),lo,hi,5200);hm=MF(hb.vertices,hb.faces).trim_by_plane((0,1,0),6.7).trim_by_plane((0,-1,0),-8.7);o.append((UN(hm),'Crown'))
    for s in(1,-1):
        P=boot(s*4.9,12.6,0,s*.16)[0]
        for m,t in P: m=m.copy();m.vertices=np.array(m.vertices)*[1,1,1]+[0,5.3,0];o.append((m,t))
        a=arm((s*7.4,26.3,2.4),(s*12.4,23.0,5.4),(s*7.9,26.5,12.3),s);o+=a
    return o
def bed_():
    o=[(cbox(-14.6,14.6,0,1.7,-29,25,.5),'Wine'),(cbox(-12.8,12.8,1.5,3.7,-27.4,23.4,.7),'Cream'),(cushion(-10.6,10.6,3.0,10.4,-27.4,-13.4),'Wine')]
    for i in range(10):
        for z,s in((-29,-1),(25,1)): x=-13.0+i*26/9;o.append((UN(limb(np.array([x,.95,z-s*.4]),np.array([x,.55,z+s*2.3]),.42,.62,8,3)),'Crown'))
    for s in(1,-1): o.append((cushion(*(sorted((s*10.0,s*10.0))),3,8,-26,-15) if 0 else flats((s*10.4,6.0,-20.7),(1.0,1.0,1.0),24,5),'AgedCut'))
    o.append((UN(m3.Manifold.sphere(1.,64).scale((10.6,6.2,5.6)).translate((0,8.0,-1.6))),'Cream'));o.append((UN(lv([(0,1),(7,.95)],4.6,4.6,32).rotate((-90,0,0)).translate((0,9.6,.5))),'Skin'))
    # the blanket: over his chest, knees and feet, falling to the mattress on both sides, with folds at the edges
    def H(x,z):
        w=np.interp(z,[0,6,16,24],[11.6,11.2,9.6,9.0]);e=np.clip(1-(np.abs(x)/w)**2.7,0,1)**.62;top=np.interp(z,[-1,3,9,15,19.5,22.6,24.6,26],[14.2,14.6,12.6,13.2,11.6,13.4,10.0,4.6]);return 4.2+(top-4.2)*e
    n,mm_=44,61;O=[];I=[];xs=np.linspace(-15.0,15.0,mm_);zs=np.linspace(.2,25.6,n);U_=lambda x,z:np.array([x+.0*z,H(x,z)-.055*max(0,abs(x)-12.2)**2*1.6+.45*np.cos(z*.95+(1 if x>0 else 2.2))*np.clip((abs(x)-7.5)/5,0,1),z])
    for z in zs:
        A=[U_(x,z) for x in xs];O.append(A);I.append([p-[0,1.15,0] for p in A])
    o.append((UN(grid(O,I)),'Paint'))
    O=[];I=[]
    for z in np.linspace(-.5,2.3,5): A=[U_(x,z)+[0,.42,0] for x in xs*1.005];O.append(A);I.append([p-[0,1.7,0] for p in A])
    o.append((UN(grid(O,I)),'Crown'))
    a=arm((9.0,11.2,-1.6),(11.6,15.6,5.6),(2.6,17.4,8.4),1);o+=[(m,'Cream' if t=='Paint' else t) for m,t in a];return o
def spear_():
    WW=__import__('whole');WW.RG=np.random.default_rng(7);return WW.spear(0.,0.)
def parts(): return [('throne',throne_()),('bed',bed_()),('head',head_()),('spear',spear_())]
def tuck(o): # lying down: the beard rests on his chest
    R=[]
    for m,t in o: m=m.copy();V=np.array(m.vertices);q=np.clip((10.5-V[:,1])/10.5,0,1);V[:,2]=np.where(V[:,2]>2,2+(V[:,2]-2)*(1-.72*q),V[:,2]);m.vertices=V;R.append((m,t))
    return R
def place(o,s=1.,rx=0.,rz=0.,at=(0,0,0)):
    R=[];cx,sx=np.cos(rx),np.sin(rx);cz,sz=np.cos(rz),np.sin(rz)
    for m,t in o: m=m.copy();V=np.array(m.vertices)*s;V=np.c_[V[:,0],V[:,1]*cx-V[:,2]*sx,V[:,1]*sx+V[:,2]*cx];V=np.c_[V[:,0]*cz-V[:,1]*sz,V[:,0]*sz+V[:,1]*cz,V[:,2]];m.vertices=V+np.array(at);R.append((m,t))
    return R
RB=-1.32;HT=(0,28.9,2.9);HB=(0,12.6,-2.6)
if __name__=='__main__':
    O=pickle.load(open('helm4.pkl','rb'));P=parts();K=[]
    for k,(n,o) in enumerate(P):
        o=[(m,FIX.get(t,t)) for m,t in o];b=np.array([m.bounds for m,_ in o]);print(n,'pieces',len(o),'tris',sum(len(m.faces) for m,_ in o),b[:,0].min(0).round(1),b[:,1].max(0).round(1),'open',[t for m,t in o if not m.is_watertight]);K+=[(np.asarray(m.vertices)+[STEP*k,0,0],np.asarray(m.faces),t) for m,t in o]
    O['wholeSaul']=K;D=dict(P);f=lambda o:[(np.asarray(m.vertices),np.asarray(m.faces),FIX.get(t,t)) for m,t in o]
    O['wholeS1']=f(D['throne']+place(D['head'],1,0,0,HT)+place(D['spear'],.84,0,-np.pi/2+.03,(-22.5,26.9,12.4)));O['wholeS2']=f(D['bed']+place(tuck(D['head']),1,RB,0,HB)+place(D['spear'],1,0,0,(19.5,-3,-18)));pickle.dump(O,open('helm4.pkl','wb'))
