# Young David the shepherd and King David: the first David's own stance (one foot ahead, the crook planted in his right hand, the left hand low in front, a mantle down his back) in smooth carved wood.
# The heads follow Jorge's sheets of 28 December 2026, without eyes or mouth. The crown follows his third picture. Millimetres, y up, facing +z.
from gold import *
import gold as GG
def tube(P,r,k=8,step=2.4,jit=.07,seed=3): # a whittled stick along a smooth path
    from scipy.interpolate import CubicSpline
    P=np.array(P,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];C=CubicSpline(s,P);n=max(3,int(s[-1]/step));g=np.random.default_rng(seed);R=[];u=np.array([1.,0,0])
    for i,q in enumerate(np.linspace(0,s[-1],n)):
        d=C(q,1);d/=np.linalg.norm(d);u=u-d*(u@d);u/=np.linalg.norm(u);w=np.cross(d,u);a=np.arange(k)/k*2*np.pi;rr=r*(1+g.uniform(-jit,jit,k))*(.82 if i in(0,n-1) else 1);R.append(C(q)+np.outer(rr*np.cos(a),u)+np.outer(rr*np.sin(a),w))
    return UN(loft(R,False))
def ear(x0,x1,y0,y1,z0,z1,s): # a soft block
    ym,zm=(y0+y1)/2,(z0+z1)/2;P=[]
    for x,q in((x0,1.),(x1-.7,1.),(x1,.74)):
        for a in np.arange(12)/12*2*np.pi: c,n=np.cos(a),np.sin(a);f=lambda v:np.sign(v)*abs(v)**.55;P.append((s*(x+.10*(x-x0)*n),ym+f(n)*(y1-y0)/2*q,zm+f(c)*(z1-z0)/2*q))
    return UN(H_(P))
def flats(c,r,n,seed,cut=.92): # a mass whittled into broad flat cuts
    old=__import__('whole').RG;W=__import__('whole');W.RG=np.random.default_rng(seed);m=W.gem(1.,n,cut).scale(r).translate(c);W.RG=old;return m
def Tface(b0,b1,xo,zb,zn,yn,h0,h1,under,dy=0.): # brows and nose in one piece, as on the sheets
    o=[]
    for s in(1,-1): o.append(H_([(s*x,y+dy*x/6,z) for x,y,z in((1.5,b0,zb-3.5),(1.5,b1,zb-3.5),(xo,b0,zb-4),(xo,b1,zb-4),(1.5,b0,zb),(1.5,b1,zb-.35),(xo,b0+.15,zb-1.3),(xo,b1-.1,zb-1.7))]))
    n=H_([(x*s,y,z) for s in(1,-1) for x,y,z in((h0,b1,zb-.3),(h0,b1-1,zb+.1),(h0,b1,zb-4),(h1,yn,under-2),(h1,yn,under),(h1,yn+.5,zn),(h1-.35,yn,zn-.2),(h1-.1,yn+1.4,zn-.5))]);return [(UN(n),'SkinCut'),(UN(o[0]),'HairBCut'),(UN(o[1]),'HairBCut')]
def curls(L,c,r,seed): 
    m=flats(c,r,30,seed)
    for k,(a,h,q,z) in enumerate(L): a=np.radians(a);m=m+flats((c[0]+r[0]*q*np.sin(a),h,c[2]+r[2]*q*np.cos(a)),(z*1.06,z*.92,z*1.0),16,seed+40+k,.90)
    return m
def head_young():
    o=[(UN(mirh([(6.4,51,7.4),(7.4,51,0),(6.8,45,8.7),(7.9,44,1),(6.0,39,10.3),(7.7,38.4,1.5),(4.0,33.0,10.8),(6.4,34.6,5),(3.2,31.8,5),(6.5,48,-6),(5,33,-5)])),'SkinCut')]+Tface(44.0,45.25,6.7,10.7,14.2,39.2,1.6,2.0,9.8,.35)
    for s in(1,-1): o.append((ear(7.0,11.0,35.7,41.7,-2.2,1.9,s),'SkinCut'))
    # big carved curls, above and below the headband, over a solid core
    top=curls([(a,51.7+(k%2)*.5,.80,4.3+.35*(k%3)) for k,a in enumerate(range(8,368,40))]+[(a,55.6+(k%2)*.6,.50,4.5) for k,a in enumerate(range(-10,350,60))]+[(20,58.0,.06,4.3)],(0,53.0,-2.4),(11.0,6.4,11.2),11).trim_by_plane((0,1,-.2),(49.3+.2*.4)/np.hypot(1,.2))
    low=curls([(a,41.0-(k%2)*1.3,.86,4.0+.3*(k%2)) for k,a in enumerate(range(112,260,24))]+[(a,36.4+(k%2)*.7,.72,3.9) for k,a in enumerate(range(130,240,25))],(0,40.6,-5.4),(11.4,7.4,8.6),5)
    for s in(1,-1): low=low+flats((s*8.0,45.4,1.8),(2.9,2.9,3.4),16,6 if s>0 else 9)-m3.Manifold.cube((6.4,7.4,5.4),True).translate((s*10.2,38.2,-.1))
    o+=[(UN(low),'HairBCut'),(UN(top),'HairBCut')]
    T=lambda h,q,k=56:np.array([[11.9*q*np.sin(a),48.7+h+.20*(11.9*q*np.cos(a)-2.4),11.9*q*np.cos(a)-2.4] for a in (np.arange(k)+.5)/k*2*np.pi])
    o.append((UN(loft([T(-1.25,.90),T(-1.2,1.),T(-.95,1.04),T(.95,1.04),T(1.2,1.),T(1.25,.90)],False)),'Clay'));return o
def crown(y=50.6,z=-1.3,a=11.9,b=12.6,N0=8):
    k=64;tl=.05;R=lambda h,e:np.array([[(a+e)*np.sin(t),y+h+tl*(b+e)*np.cos(t),z+(b+e)*np.cos(t)] for t in (np.arange(k)+.5)/k*2*np.pi]);o=[];hole=loft([R(-2,-1.35),R(14,-1.35)],False)
    o.append((UN(loft([R(0,-.2),R(.1,.25),R(.5,.5),R(.95,.4),R(1.1,.05),R(3.9,.05),R(4.05,.4),R(4.5,.5),R(4.9,.25),R(5.,-.2)],False)-hole),'Crown'))
    P=lambda t,h,e:np.array([(a+e)*np.sin(t),y+h+tl*(b+e)*np.cos(t),z+(b+e)*np.cos(t)])
    for i in range(N0): # broad points, each with a ridge down its middle
        t=i/N0*2*np.pi;big=1.18 if i==0 else 1.;w=np.pi/N0*.93*(1.06 if i==0 else 1);o.append((UN(H_([P(t-w,4.7,.1),P(t+w,4.7,.1),P(t,4.7,.55),P(t-w,4.7,-1.2),P(t+w,4.7,-1.2),P(t-.045,4.7+6.3*big,.75),P(t+.045,4.7+6.3*big,.75),P(t,4.7+6.3*big,-.1),P(t,4.7+3*big,.95),P(t-w*.98,5.2,.0),P(t+w*.98,5.2,.0)])),'Crown'))
    M=26;zz=[]
    for i in range(M): # the zigzag cut into the band
        for q in(0,1):
            t0=(i+q/2)/M*2*np.pi;t1=(i+q/2+.5)/M*2*np.pi;h0,h1=(1.55,3.45) if q==0 else (3.45,1.55);A,B=P(t0,h0,.0),P(t1,h1,.0);d=(B-A)/np.linalg.norm(B-A);n=P((t0+t1)/2,2.5,1)-P((t0+t1)/2,2.5,0);g=np.cross(d,n);g/=np.linalg.norm(g);zz.append(H_([A-d*.1+g*.17+n*e for e in(-.3,.14)]+[A-d*.1-g*.17+n*e for e in(-.3,.14)]+[B+d*.1+g*.17+n*e for e in(-.3,.14)]+[B+d*.1-g*.17+n*e for e in(-.3,.14)]))
    o.append((UN(m3.Manifold.batch_boolean(zz,m3.OpType.Add)),'Umber'))
    # precious stones set in the band (2 Samuel 12:30), one under every point, each in a gold ring
    G=['BronzeRuby','BronzeSapphire','BronzeEmerald','BronzeRuby','BronzeSapphire','BronzeRuby','BronzeEmerald','BronzeSapphire']
    for i in range(N0):
        t=i/N0*2*np.pi;r=1.75 if i==0 else 1.38;c=P(t,2.5,0.);n=P(t,2.5,1.)-c;n/=np.linalg.norm(n)
        o.append((UN(disc_(c,n,[(-.6,r+.30),(.30,r+.42),(.52,r+.30),(.55,r-.05),(.30,r-.15)],28)),'Crown'));o.append((UN(disc_(c,n,[(-.4,r-.12),(.50,r-.10),(1.05,r*.66),(1.12,r*.50)],8)),G[i]))
    return o
def dbase(): # like the guards' base, without the pointer: David is the one you move
    o=base();m,t=o[0];k=lv([(0,.975),(.3,1.),(1.3,1.),(1.55,.985),(1.75,.955),(1.95,.95),(2.4,.95),(2.62,.94),(UPB,.92)],13.3,13.3,64)
    return [(UN((MF(m.vertices,m.faces)^k)),t)]+o[1:]
def head_king(bare=False):
    o=[(UN(mirh([(6.9,53,6.4),(8.6,53,-1),(7.0,47.6,7.9),(8.7,47,0),(5.7,40,9.7),(8.4,40,1),(4,34,9.5),(6,33,0),(6,50,-7),(5,34,-6)])),'SkinCut')]+Tface(46.3,48.3,7.2,10.1,13.0,40.9,1.8,2.1,9.4,.5)
    for s in(1,-1): o.append((ear(8.2,11.8,38.8,44.8,-3.7,.4,s),'SkinCut'))
    b=mirh([(9.0,47.2,2.4),(9.0,46.6,-.4),(9.0,41,3.7),(0,41.4,11.5),(2.2,41.4,11.2),(5.6,39.5,10.6),(8.8,37.4,2.6),(8.3,38,-.8),(0,28.5,15.6),(1.1,29.2,15.2),(6.4,33.4,9.4),(3.8,31.4,4),(5,36,-1)])
    C=[(1.75,50),(1.95,41.6),(5.5,39.6),(8.25,44),(8.25,50)];o.append((UN(b-prism(C,4,20)-prism(flip(C),4,20)),'HairBCut'))
    back=mirh([(9.6,52,-3.6),(7.2,53,-9.3),(4.0,53,-10.9),(12.6,39,-4.2),(11.2,38.4,-10.8),(4.9,38,-14.1),(9.8,31.2,-4.6),(7.2,29.4,-6.2),(4,29.2,-9.6)]);cap_=mirh([(8.8,53,4.0),(9.3,46.4,2.2),(10.9,45.4,-1.6),(11.2,45.2,-5),(9,53,-5)])
    top=lv([(50,1),(54,.985),(56.6,.86),(58.6,.62),(59.6,.32),(59.9,.1)],10.4,11.1,14,c=-1.3);
    if bare: # grown David before he was king: his own hair, held by the headband he wore as a boy
        crn=curls([(a,53.0+(k%2)*.5,.80,3.7+.3*(k%3)) for k,a in enumerate(range(8,368,36))]+[(a,56.2+(k%2)*.6,.50,4.1) for k,a in enumerate(range(-10,350,60))]+[(20,57.8,.06,4.0)],(0,53.2,-2.0),(9.7,5.8,10.4),31).trim_by_plane((0,1,-.10),51.5);o+=[(UN(back+cap_),'HairBCut'),(UN(crn),'HairBCut')]
        T=lambda h,q,k=56:np.array([[12.0*q*np.sin(a),50.6+h+.10*(12.6*q*np.cos(a)-2.2),12.6*q*np.cos(a)-2.0] for a in (np.arange(k)+.5)/k*2*np.pi]);o.append((UN(loft([T(-1.25,.86),T(-1.2,.965),T(-.95,1.),T(1.05,1.),T(1.3,.965),T(1.35,.80)],False)),'Clay'));return o
    o+=[(UN(back+cap_),'HairBCut'),(UN(top),'HairBCut')];return o+crown()
def put(o,k,y0,y1,dz): 
    R=[]
    for m,t in o: m=m.copy();v=np.array(m.vertices);v[:,1]=(v[:,1]-y0)*k+y1;v[:,0]*=k;v[:,2]=v[:,2]*k+dz;m.vertices=v;R.append((m,t))
    return R
def shin(x,z,toe): # bare leg and a strapped sandal
    o,P=boot(x,z,0,toe);sole,foot=o[0][0],o[1][0];F_=MF(foot.vertices,foot.faces);c=P([(0,1.4,.9)])[0];big=F_.translate(tuple(-c)).scale((1.10,1.14,1.05)).translate(tuple(c));q=[(sole,'Hide'),(foot,'Skin')]
    for a,b in((.9,2.3),(-2.5,-1.0)): q.append((UN(big^m3.Manifold.hull_points(P([(sx,y,zz) for sx in(-5,5) for y in(.4,9) for zz in(a,b)]))),'Hide'))
    an=P([(0,2.8,-.9)])[0];hi=np.array([x*.95,10.8,z*.4]);kn=np.array([x*.99,7.2,z*.8+.4]);fn=lambda X_,Y_,Z_:smin(cap(X_,Y_,Z_,hi,kn,2.5,2.05),cap(X_,Y_,Z_,kn,an,2.05,1.55),1.2);A=np.array([hi,kn,an]);q.append((blob(fn,A.min(0)-4,A.max(0)+4,700),'Skin'))
    d=(kn-an)/np.linalg.norm(kn-an);q.append((UN(limb(an+d*1.7,an+d*2.6,1.98,2.02,24,3)),'Hide'));return q
def mantle(s0,s1,n,ex=0.,sweep=5.4,m=73,behind=False): # the same hanging cloth as the gold guard's, quieter because he stands. s: 0 at the neck, 1 at the hem
    O=[];I=[];sm_=lambda x:x*x*(3-2*x)
    for s in np.linspace(s0,s1,n):
        top=sm_(min(1,s/.17));y=24.3-16.6*s;A=np.radians(58+27*sm_(np.clip((s-.50)/.42,0,1)) if behind else 82+5*s);sw=sweep*s**1.5;a=5.9+2.45*top+3.3*s;b=5.0+2.15*top+2.4*s;R=[];Q=[]
        for j in range(m):
            q=j/(m-1);t=np.pi-A+2*A*q;c_=np.cos(2*np.pi*4.*q);f=1.0*np.clip(s-(.27 if behind else .10),0,1)**.8*c_;e=min(j,m-1-j)/4;th=1.15*min(1,.4+.6*e)+ex;nx,nz=np.sin(t),np.cos(t);back=(1-nz)/2;r=np.array([(a+f)*nx,y+.3*s**3*c_,(b+f)*nz-sw*back]);R.append(r+[th*.5*nx,0,th*.5*nz]);Q.append(r-[th*.5*nx,0,th*.5*nz])
        O.append(R);I.append(Q)
    return UN(grid(O,I))
SS=lambda t,y,e:np.array([(7.7*tq(y)+e)*np.sin(t),y,(6.6*tq(y)+e)*np.cos(t)])
def strap(t0,y0,t1,y1,w=.8,e=.45):
    R=[];f=lambda q:SS(t0+(t1-t0)*q,y0+(y1-y0)*q,0)
    for q in np.linspace(0,1,15):
        p=f(q);t=t0+(t1-t0)*q;nx=np.array([np.sin(t),.05,np.cos(t)]);T_=f(q+.02)-p;T_/=np.linalg.norm(T_);g=np.cross(T_,nx);g/=np.linalg.norm(g);R.append(np.array([p+g*a+nx*b for a,b in((-w,-.7),(w,-.7),(w,e-.2),(w*.7,e),(-w*.7,e),(-w,e-.2))]))
    return UN(loft(R,False))
def crook(): return tube([(10.0,.1,3.4),(11.4,9,4.2),(12.6,17,5.0),(14.1,27,6.0),(15.3,35.4,6.8),(15.9,39.2,7.1),(17.4,42.0,7.2),(19.7,42.9,7.2),(21.8,41.6,7.2),(22.5,39.1,7.2),(22.0,37.0,7.2)],1.08,8,1.9)
def kingsword(c,d,k=.0212): # Jorge's sword sheet: ridged bronze blade, flared guard, walnut grip, eight-sided pommel. c: middle of the grip, d: the way it points
    c=np.array(c,float);d=np.array(d,float);d/=np.linalg.norm(d);f=np.array([1.,0,-.10]);f-=d*(f@d);f/=np.linalg.norm(f);u=np.cross(d,f);W=lambda P:np.array([c+k*(u*x+d*y+f*z) for x,y,z in P]);g=np.random.default_rng(4);o=[]
    R=[];ys=[(205,98),(330,98),(460,97),(600,96),(740,95),(880,94),(1010,92),(1090,85),(1155,68),(1210,44),(1250,20),(1264,5)]
    for i,(y,w) in enumerate(ys): # broad hammer marks along both faces
        j=g.uniform(-5,5,4) if 0<i<8 else np.zeros(4);t=70*min(1,.25+.75*w/94);e=min(8,w*.25);R.append(W([(-w+j[0],y,e),(-w*.45,y+j[1]*2,e+(t-e)*.52+j[1]*.6),(0,y,t),(w*.45,y+j[2]*2,e+(t-e)*.52+j[2]*.6),(w+j[3],y,e),(w+j[3],y,-e),(w*.45,y,-e-(t-e)*.52+j[1]*.6),(0,y,-t),(-w*.45,y,-e-(t-e)*.52+j[2]*.6),(-w+j[0],y,-e)]))
    o.append((UN(loft(R,False)),'AgedCut'))
    R=[]
    for x,h,t in((-212,32,36),(-198,50,52),(-156,46,48),(-84,37,46),(0,36,54),(84,37,46),(156,46,48),(198,50,52),(212,32,36)): b=.36;y0=166+(8 if abs(x)>100 else 0);R.append(W([(x,y0-h,-t*b),(x,y0-h,t*b),(x,y0-h*b,t),(x,y0+h*b,t),(x,y0+h,t*b),(x,y0+h,-t*b),(x,y0+h*b,-t),(x,y0-h*b,-t)]))
    o.append((UN(loft(R,False)),'AgedCut'));oc=lambda y,a,b,tw=0:W([(a*np.sin(t)/.924,y,b*np.cos(t)/.924) for t in (np.arange(8)+.5)/8*2*np.pi+tw])
    o.append((UN(loft([oc(y,a,b,tw) for y,a,b,tw in((-150,62,56,.0),(-90,58,52,.08),(-30,60,54,.18),(30,60,54,.28),(90,60,54,.38),(142,68,58,.46))],False)),'Boot'))
    o.append((UN(loft([oc(y,a,b) for y,a,b in((-262,70,66),(-254,78,74),(-206,98,92),(-192,98,92),(-138,66,60),(-130,58,54))],False)),'Boot'));return o
def figure(king=False,grown=False):
    lead=king or grown;trim='Crown' if king else 'Stripe'
    cloth='Cream' if king else 'Wool';o=[]
    for m,t in tunic():
        if t=='Paint':
            if lead: o.append((m,trim))
        else: o.append((m,cloth))
    for a in(arm((7.4,20.9,-.2),(11.3,15.6,-.4),(12.5,16.6,5.0) if not lead else (12.7,17.6,7.6),1),arm((-7.4,20.9,-.2),(-10.9,15.2,.4),(-9.6,12.2,6.6) if not lead else (-9.4,14.6,7.0),-1)): o+=[(m,cloth if t=='Paint' else t) for m,t in a]
    o.append((UN(lv([(23,1),(31,.96)],4.4,4.4,32)),'Skin'));o+=kingsword((12.7,17.6,7.6),(.10,.83,.55)) if lead else [(crook(),'PoleCut')];o.append((mantle(0,1,26,sweep=6.2 if king else 5.4,behind=True),'Paint'))
    sw=6.2 if king else 5.4
    for a,b,n in(((.90,1.002,4),) if king else ((.80,.835,3),(.865,.935,3),(.962,.985,3))): o.append((mantle(a,b,n,.22,sw,behind=True),'Crown' if king else 'Stripe'))
    if lead:
        o.append((UN(rnd(12.5,15.4,7.75,6.85,.8,bul=.12)),'Hide'));c=SS(0,13.95,0);o.append((UN(disc_(c,(0,0,1),[(-.4,1.9),(1.05,2.05),(1.4,1.7),(1.55,.7)],10)),'AgedCut'))
        C=[(20.0,11.9,9.2),(20.2,12.15,9.45),(21.2,11.85,9.25),(22.2,11.25,8.7),(23.1,10.45,7.8),(23.9,9.3,7.05),(24.6,7.7,6.1),(25.3,5.2,4.9)];L=lambda R:loft([poly_(a,b,b,64,y,.5) for y,a,b in R],False)
        o.append((UN(L(C)),'Paint'));o.append((UN(L([(19.55,11.7,9.0),(19.6,12.2,9.5),(19.85,12.5,9.8),(20.95,12.35,9.65),(21.2,12.05,9.4),(21.25,11.4,8.8)])),trim));o.append((UN(rnd(24.4,26.0,5.35,5.1,.75)),trim))
        for m,t in sword()[:3]: m=m.copy();m.vertices=np.array(m.vertices)+[-.5,-.6,1.3];o.append((m,t))
    else:
        for y,r_ in((13.0,.0),(14.25,-.05)): o.append((UN(rnd(y-.75,y+.75,7.7+r_,6.8+r_,.7)),'Linen'))
        c=SS(.12,13.7,.7);o.append((UN(flats(tuple(c),(1.35,1.25,1.0),24,3)),'Linen'))
        for dx,y1 in((.7,8.4),(-.5,9.3)): p=SS(.12+dx*.13,y1,1.0);o.append((tube([tuple(c),tuple((c+p)/2+[dx*.3,0,.45]),tuple(p)],.52,6,1.2),'Linen'))
        # sling on his right, shepherd's bag on his left (1 Samuel 17:40)
        p0,p1,p2=SS(.62,13.6,.7),SS(.66,10.2,1.1),SS(.60,7.6,1.4);o.append((tube([tuple(p0),tuple(p1),tuple(p2+[0,-1.6,0])],.38,6,1.2),'Hide'));o.append((UN(flats(tuple(p1),(1.25,1.5,.8),22,8)),'Hide'))
        o.append((strap(.80,23.0,-.86,11.6),'Hide'));A=-.55;cs,sn=np.cos(A),np.sin(A);B_=np.array([-6.3,9.6,8.0]);Z=lambda P:H_([(B_[0]+x*cs+z*sn,B_[1]+y,B_[2]-x*sn+z*cs) for x,y,z in P])
        bx=lambda x,y0,y1,z0,z1,r:[(sx*(x-(r if e else 0)),(y0 if yy<0 else y1)-yy*(0 if e else r),(z0 if zz<0 else z1)-zz*(0 if e==2 else r*.8 if e else r*.0)) for sx in(1,-1) for yy in(1,-1) for zz in(1,-1) for e in(0,1)]
        o.append((UN(Z(bx(3.0,-3.0,2.2,-1.5,1.5,.9))),'Hide'));o.append((UN(Z([(sx*x,y,z) for sx in(1,-1) for x,y,z in((3.25,2.6,-1.7),(3.25,2.0,1.9),(2.9,2.75,1.2),(3.15,.4,2.05),(1.2,-.9,2.1),(3.1,.5,1.3),(1.2,-.8,1.3))])),'Leather'));kx=Z([(x,y-.4,z+2.2) for x,y,z in((.7,0,0),(-.7,0,0),(0,.7,0),(0,-.7,0),(.5,.5,.4),(-.5,.5,.4),(.5,-.5,.4),(-.5,-.5,.4),(0,0,-.6))]);o.append((UN(kx),'Linen'))
        # sheepskin over both shoulders: a solid layer, so that no sleeve shows, with carved tufts on it
        L=lambda R:loft([poly_(a,b,b,64,y,.5) for y,a,b in R],False);fl=[(UN(L([(20.3,11.0,8.3),(20.5,11.6,8.8),(21.3,11.6,8.8),(22.2,11.1,8.4),(23.1,10.3,7.7),(23.9,9.1,6.9),(24.6,7.4,5.9),(25.3,5.0,4.7)])),'Fleece')]
        for n,rx,rz,y,q,off in((17,10.6,7.9,21.3,2.05,.5),(14,8.7,6.5,23.3,2.05,0),(10,5.7,4.8,24.9,1.75,.5)):
            for i in range(n):
                a=(i+off)/n*2*np.pi;z_=q*(.95+(i%3)*.06);fl.append((UN(flats((np.sin(a)*rx,y,np.cos(a)*rz),(z_*1.12,z_*.86,z_),20,20+i)),'Fleece'))
        o+=fl
    legs=shin(-3.3,-1.7,-.14)+shin(3.3,2.6,.12)
    if lead: h=put(head_king(grown),.725,28.5,23.1,.3);k=1.
    else: h=put(head_young(),.70,31.0,25.6,.1);k=.9
    R=[]
    for m,t in o+legs+h: m=m.copy();m.vertices=np.array(m.vertices)*k+[0,UPB,0];R.append((m,t))
    return R+dbase()
FIX=dict(Bronze='Aged',Aged='BronzeArm',AgedCut='BronzeArmCut')
if __name__=='__main__':
    O=pickle.load(open('helm4.pkl','rb'))
    for n,kg,gr in(('wholeY',False,False),('wholeK',True,False),('wholeD',False,True)):
        v=[(m,FIX.get(t,t)) for m,t in figure(kg,gr)];b=np.array([m.bounds for m,_ in v]);print(n,'pieces',len(v),'tris',sum(len(m.faces) for m,_ in v),'open:',[t for m,t in v if not m.is_watertight],b[:,0].min(0).round(1),b[:,1].max(0).round(1));O[n]=[(np.asarray(m.vertices),np.asarray(m.faces),t) for m,t in v]
    pickle.dump(O,open('helm4.pkl','wb'))
