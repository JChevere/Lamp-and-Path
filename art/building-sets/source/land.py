# The land kit: scenery carved from Jorge's sheets, as parts that every board shares. Millimetres in figure size (David stands 43), y up, facing +z.
# olive: twisted olive tree. tree: the three-ball tree of the scenes. bush. rockA-C: boulders. step: stepping stone. tent. house.
from david import *
from scipy.interpolate import CubicSpline
limb0=limb
def limb(A,B,*a): # upright rods lean a hair, so that their sides are defined
    A=np.array(A,float);B=np.array(B,float);B=B+[1e-3,0,0] if abs(B[0]-A[0])+abs(B[2]-A[2])<1e-6 else B;return limb0(A,B,*a)
STEPL=90.
RG0=np.random.default_rng(11)
def U3(L): 
    M=L[0]
    for m in L[1:]: M=M+m
    return M
def chain(P,R): # a limb through points, radius R at each
    P=np.array(P,float);return lambda x,y,z:np.min([cap(x,y,z,P[i],P[i+1],R[i],R[i+1]) for i in range(len(P)-1)],axis=0)
def wood(limbs,lo,hi,tris,k=1.6,cutout=None):
    def f(x,y,z):
        d=limbs[0](x,y,z)
        for l in limbs[1:]: d=smin(d,l(x,y,z),k)
        return np.maximum(d,-y)
    m=blob(f,lo,hi,tris,h=.32,soft=.7);return m
def leaf(L,k=1): # masses of leaves: (x,y,z,r,tone)
    o={}
    for i,(x,y,z,r,t) in enumerate(L): o.setdefault(t,[]).append((i,flats((x,y,z),(r*1.0,r*.96,r*1.0),int(np.clip(20+r*2.2,18,52)),100+i+31*k,.93)))
    R=[];ks=sorted(o)
    for t in ks:
        M=U3([m for _,m in o[t]])
        for u in ks:
            if u<t: M=M-U3([m for _,m in o[u]])
        R.append((UN(M.simplify(.05)),'Leaf%sCut'%'ABC'[t]))
    return R
def olive():
    a=chain([(-5.2,0,1.5),(-5,6,3.2),(.5,13,4.4),(7,19.5,2.2),(13.5,24.5,.6),(19,29,0)],[4.2,3.6,3.2,2.9,2.3,1.6]);b=chain([(5.6,0,-.5),(5.4,7,-1.6),(1,14.5,-3.2),(-5.6,21,-1.4),(-11.5,24.5,.6),(-17,28.5,1)],[4.4,3.8,3.4,2.8,2.2,1.6]);c=chain([(-.4,15,-2.4),(1.2,23,-3),(0,32,-2)],[2.8,2.3,1.6])
    roots=[chain([(np.sin(t)*2.6,3.6,np.cos(t)*2.6),(np.sin(t)*9.6,.2,np.cos(t)*8.6)],[3.2,1.9]) for t in np.arange(7)/7*2*np.pi+.35]
    T=wood([a,b,c]+roots,(-22,-1,-13),(23,35,13),620)
    L=[(-3.4,49.5,-1,10.2,0),(-20.6,37.2,2.5,9.4,1),(-15.6,47,-4.5,7.2,2),(8.4,48.8,-6,6.4,2),(3.6,44.2,4.6,6.6,1),(-4.2,37.4,9.0,8.2,0),(-16,37.2,9.6,4.9,2),(-12.6,32.2,9.6,3.1,1),(-20.8,27.4,4,3.4,1),(-13.6,44.6,5.4,3.8,0),(-28.6,33,-1.5,3.2,2),(20.4,40.4,-1.5,6.9,0),(25.4,33.8,1.5,6.4,0),(14.8,34.4,-1.5,4.6,1),(9.2,35.2,2.5,3.6,2),(17.4,34.2,6.6,3.6,1),(20.6,29.8,5.4,3.2,2),(20.4,26.8,-3.2,3.6,1),(29.6,31.6,-2.6,3.0,2),(-11,37.5,-10,8.0,1),(3.2,38.6,-10.5,7.0,0),(13.4,40.4,-8.6,5.4,1),(-22,33.4,-7.2,5.4,0),(24.4,34.4,-7,4.6,2),(-3,36,-1,7.5,1)]
    return [(T,'TrunkOCut')]+leaf(L,1)
def tree():
    t=chain([(0,0,0),(.4,10,0),(0,19,0),(-.4,30,0)],[4.6,3.3,2.9,1.8]);l=chain([(.2,12.5,0),(-6,20,1),(-12.5,26,1)],[2.5,2.0,1.4]);r=chain([(.4,13.5,0),(6,21,-.6),(11,27,-1)],[2.4,1.9,1.4]);f=chain([(0,16,0),(1,23,5),(2,28,8)],[2.0,1.6,1.1])
    roots=[chain([(np.sin(a)*1.6,3.4,np.cos(a)*1.6),(np.sin(a)*6.6,.2,np.cos(a)*6.2)],[2.6,1.5]) for a in np.arange(5)/5*2*np.pi+.5]
    return [(wood([t,l,r,f]+roots,(-16,-1,-10),(15,33,12),420),'TrunkCut')]+leaf([(0,45.5,-1,12.4,1),(-14,33.5,1.6,9.4,1),(12.6,35.2,-1.6,9.0,1),(3.2,32.4,8.8,7.2,1),(-2.5,33,-8.6,7.4,1)],2)
def bush(): return leaf([(0,3.6,0,5.6,1),(4.6,2.6,1.6,4.0,1),(-4.2,2.4,1.2,3.8,1),(.6,2.2,-4,3.8,1)],3)
def under(M): return M.trim_by_plane((0,1.,0),-.6)
def rock(L,k): return [(UN(under(U3([flats((x,y,z),r,n,k*50+i,.88) for i,(x,y,z,r,n) in enumerate(L)])).simplify(.05)),'RockCut')]
def step_():
    a=np.sort(np.arange(9)/9*2*np.pi+RG0.uniform(-.14,.14,9));P=lambda s,y:[(6.4*s*np.sin(t)*(1+.05*np.cos(3*t)),y,5.7*s*np.cos(t)) for t in a];return [(UN(H_(P(.98,-1.2)+P(1.,.9)+P(.95,1.9)+P(.80,2.25))),'RockCut')]
def bx(x0,x1,y0,y1,z0,z1,c=.5,j=0.,g=RG0): # a box with cut edges, a little uneven
    P=[]
    for x in(x0,x1):
        for y in(y0,y1):
            for z in(z0,z1):
                sx,sy,sz=(1 if x==x1 else -1),(1 if y==y1 else -1),(1 if z==z1 else -1);d=g.uniform(-j,j,3) if j else np.zeros(3);p=np.array([x,y,z])+d
                P+=[p-[sx*c,0,0],p-[0,sy*c,0],p-[0,0,sz*c]]
    return H_(P)
def tent():
    # The cloth: two sagging sides from the ridge to the ground, closed at the back. The front hangs open in two folds.
    Z0,Z1=-21.,18.;top=36.
    def prof(e,sag=1.): # outline from left foot over the ridge to the right foot
        y=np.array([0,3,9,17,25,31.5,top]);w=np.array([25.5,24.6,21.2,15.6,9.6,4.9,1.2]);w=w+np.array([0,0,.5,.0,-.5,-.5,0])*sag;return [(-a-e,b+(e if b==top else 0)) for a,b in zip(w,y)]+[(a+e,b+(e if b==top else 0)) for a,b in zip(w[::-1],y[::-1])]
    def solid(e,z0,z1,back=2.4): # the back leans in
        R=[]
        for z in np.linspace(z0,z1,5): R.append(np.array([(x*(1+.018*np.cos((z-z0)/(z1-z0)*2*np.pi)),y,z-(back*0)) for x,y in prof(e)]))
        return loft(R,False)
    out=solid(0,Z0,Z1);inn=solid(-1.7,Z0+1.7,Z1+6);shell=out-inn
    o=[(UN(shell),'ClothCut')]
    # stripes: two pale bands woven round sides and back
    band=solid(.28,Z0-.28,Z1+.02)-solid(-.6,Z0+.6,Z1+6);S=U3([band^bx(-60,60,y,y+2.5,-60,60,.01) for y in(13.2,17.6)]);o.append((UN(S),'StripeCut'))
    fl=[]
    for s in(1,-1): # the door folds: gathered at the foot and tied back
        R=[]
        for q in np.linspace(0,1,12):
            y=35.2*(1-q)**1.0+.2;xo=np.interp(y,[0,3,9,17,25,31.5,36],[25.2,24.4,21.4,15.4,9.0,4.4,1.0]);xi=xo-(1.0+9.2*q**1.5);zz=Z1-.5+2.9*np.sin(q*np.pi*.55);k=7;P=[]
            for i in range(k): u=i/(k-1);P.append((s*(xo+(xi-xo)*u),y,zz+.75*np.cos(u*np.pi*2.2)*(.25+q)+.5))
            for i in range(k)[::-1]: u=i/(k-1);P.append((s*(xo+(xi-xo)*u),y,zz+.75*np.cos(u*np.pi*2.2)*(.25+q)-.75))
            R.append(np.array(P)[::s])
        fl.append(loft(R,False));o.append((UN(fl[-1]),'ClothLCut'))
        e=np.array([s*23.2,10.2,Z1+4.0]);p=np.array([s*29.5,.6,Z1+9.0]);o.append((UN(limb(e,p,.62,.62,8,3)),'RopeCut'));o.append((flats(tuple(e),(1.7,1.6,1.7),14,5),'KnobCut'));o.append((UN(H_([(p[0]+a*w,y,p[2]+b*w) for y,w in((-.6,.8),(1.6,1.5),(2.6,1.5),(3.1,1.0)) for a,b in((1,1),(1,-1),(-1,1),(-1,-1))])),'KnobCut'))
        o.append((UN(bx(s*12.6-1.1,s*12.6+1.1,0,19.5,Z1-3.6,Z1-1.6,.3)),'KnobCut'))
    o.append((UN(limb(np.array([0,top+.7,Z0-1.5]),np.array([0,top+.7,Z1+3.5]),1.25,1.25,8,2)),'KnobCut'))
    for z in(Z0-1.8,Z1+3.6): o.append((flats((0,top+.7,z),(2.7,2.5,2.5),18,9),'KnobCut'))
    o.append((UN(bx(-1.0,1.0,24,top,Z1-1.5,Z1+.6,.3)),'KnobCut'))
    o.append((UN(bx(-22.5,22.5,-.4,.25,Z0+2,Z1+1,.05)),'DarkCut'));return o
def house():
    W,D,H=22.,20.,40.;g=np.random.default_rng(5);o=[];tap=lambda y:1.03-.045*y/H
    P=lambda e,y0,y1,c=.9:[(sx*(W*tap(y)+e-cx),y,sz*(D*tap(y)+e-cz)) for sx in(1,-1) for sz in(1,-1) for y in(y0,y1) for cx,cz in((0,c),(c,0))]
    body=H_(P(0,0,H-2));door=bx(-12.8,-1.8,0,19.6,D-2.6,D+3,.05);win=bx(7.6,13.8,22.6,29.4,D-3.4,D+3,.05);win2=bx(W-3.4,W+3,22.6,29.4,-1,5.4,.05);body=body-door-win-win2;o.append((UN(body),'PlasterCut'))
    # parapet: a thick rim with a raised block at each corner, and the sunken roof
    rim=H_(P(1.9,H-4.6,H+1.2,1.2))-H_([(sx*(W*.93-2.6),y,sz*(D*.93-2.6)) for sx in(1,-1) for sz in(1,-1) for y in(H-2.2,H+9)]);o.append((UN(rim),'PlasterLCut'))
    for sx in(1,-1):
        for sz in(1,-1): o.append((UN(bx(sx*(W*.985+1.7)-3.6*(sx>0)-0*(sx<0)-(0 if sx>0 else 1.2),sx*(W*.985+1.7)+(1.2 if sx>0 else 3.6),H-3.6,H+4.8,sz*(D*.985+1.7)-(3.6 if sz>0 else 1.2),sz*(D*.985+1.7)+(1.2 if sz>0 else 3.6),.9,.25,g)),'PlasterLCut'))
    o.append((UN(bx(-W*.93+1.5,W*.93-1.5,H-3,H-1.85,-D*.93+1.5,D*.93-1.5,.1)),'RoofCut'))
    for x in(-14,0,14):
        for s in(1,-1): o.append((UN(limb(np.array([x,H-7.6,s*(D-3)]),np.array([x,H-7.6,s*(D+3.6)]),1.75,1.75,9,2)),'BeamCut'))
    for z in(-9,9):
        for s in(1,-1): o.append((UN(limb(np.array([s*(W-3),H-7.6,z]),np.array([s*(W+3.6),H-7.6,z]),1.75,1.75,9,2)),'BeamCut'))
    # footing: big uneven stones all round
    st=[]
    for axis,L,off in((0,W,D),(0,W,-D),(1,D,W),(1,D,-W)):
        x=-L*1.03-1.3;end=L*1.03+1.3
        while x<end-.5:
            w=min(g.uniform(6.2,10.5),end-x);w=end-x if end-x-w<3.5 else w;h=g.uniform(5.6,7.4);s=np.sign(off)
            if not(axis==0 and off>0 and x+w>-14.6 and x<-.2):
                a=(x+.12,x+w-.12);b=sorted((s*(abs(off)*1.03-2.0),s*(abs(off)*1.03+1.5)));st.append(bx(*(a if axis==0 else b),-.4,h,*(b if axis==0 else a),.75,.28,g))
            x+=w
    o+=[(UN(m),'StoneCut') for m in st]
    # bare brick where the plaster has fallen away, at the corners
    br=[]
    for (sx,sz),rows in(((-1,1),(9,6)),((1,1),(13,10,5)),((1,-1),(12,8,4)),((-1,-1),(11,9,4))):
        for r,n in enumerate(rows):
            y=6.6+r*3.7;f=tap(y+1.8)
            for ax in(0,1):
                L=(W if ax==0 else D)*f;x=L+.45;lim=L-n*(1. if ax==0 else .8)
                if ax==0 and sz>0 and sx<0: lim=max(lim,14.9)
                first=True
                while x>lim+1.2:
                    w=min(5.4 if (r+first+ax)%2 else 3.4,x-lim);a=sorted((sx*x,sx*(x-w+.25))) if ax==0 else sorted((sz*x,sz*(x-w+.25)));q=(D if ax==0 else W)*f;b=sorted(((sz if ax==0 else sx)*(q-1.2),(sz if ax==0 else sx)*(q+.55)));br.append(bx(*(a if ax==0 else b),y,y+3.4,*(b if ax==0 else a),.45,.12,g));x-=w;first=False
    o.append((UN(U3(br)),'BrickCut'))
    # door: frame, planks, ring; two steps
    zf=D*1.02;o+=[(UN(bx(-15,-12.2,5.4,20,zf-1.2,zf+1.7,.6,.15,g)),'PlasterLCut'),(UN(bx(-2.4,.4,5.4,20,zf-1.2,zf+1.7,.6,.15,g)),'PlasterLCut'),(UN(bx(-15.8,1.2,19.2,22.9,zf-1.2,zf+2.2,.9,.2,g)),'PlasterLCut')]
    for i in range(4): o.append((UN(bx(-12.6+i*2.65,-10.05+i*2.65,5.2,19.6,zf-1.9,zf-.5+.12*(i%2),.22)),'DoorCut'))
    ring=m3.Manifold.revolve(m3.CrossSection([[(1.55+.38*np.cos(a),.38*np.sin(a)) for a in np.arange(8)/8*2*np.pi]]),20).translate((-4.3,11.6,zf+.05));o.append((UN(ring),'BronzeArm'));o.append((flats((-4.3,13.3,zf-.1),(.7,.7,.6),12,3),'BronzeArm'))
    o.append((UN(bx(-14.2,-.4,-.4,5.3,zf-1,zf+3.6,.7,.2,g)),'StoneCut'));o.append((UN(bx(-15.2,.6,-.4,2.7,zf+1,zf+7.0,.7,.2,g)),'StoneCut'))
    o.append((UN(bx(7.6,13.8,22.6,29.4,D-3.7,D-3.3,.05)),'DarkCut'));o.append((UN(bx(W-3.7,W-3.3,22.6,29.4,-1,5.4,.05)),'DarkCut'))
    for i in range(2): x=9.7+i*2.1;o.append((UN(bx(x-.45,x+.45,22.4,29.6,D-1.9,D-1.0,.15)),'BeamCut'));z=1.1+i*2.1;o.append((UN(bx(W-1.9,W-1.0,22.4,29.6,z-.45,z+.45,.15)),'BeamCut'))
    return o
def leafy():
    px=.172;X=lambda a:(a-172)*px;Y=lambda b:(408-b)*px
    t=chain([(0,0,0),(-.3,9,0),(0,17,0)],[5.2,4.2,4.2]);l=chain([(-.5,16,0),(-5,20.5,.8),(-11.5,24.5,1)],[3.2,2.2,1.5]);r=chain([(.5,16,0),(5.5,22,-.4),(11.5,27.5,-.6)],[3.3,2.5,1.6]);m=chain([(0,17,0),(1,24,-1),(1.2,32,-1)],[2.6,2.0,1.5]);b=chain([(0,17,0),(-1.5,23,-5),(-2,28,-8)],[2.4,1.8,1.2]);f=chain([(0,18,0),(2,24,4.5),(2.5,29,7)],[2.2,1.6,1.1])
    roots=[chain([(np.sin(a)*2.4,4.6,np.cos(a)*2.4),(np.sin(a)*6.0,.4,np.cos(a)*5.8)],[3.2,2.5]) for a in np.arange(6)/6*2*np.pi]
    T=wood([t,l,r,m,b,f]+roots,(-16,-1,-13),(17,35,12),520)
    B=[(178,95,-1,57,2),(103,137,-2,42,2),(85,219,2.5,58,2),(183,183,9.5,45,1),(255,148,-1,43,1),(286,225,2,54,1),(252,105,-3,28,1),(135,252,8,31,1),(215,232,9,23,1),(303,172,-6,24,1),(170,190,-10,56,1),(235,215,-10,42,1),(110,190,-9,40,2)]
    return [(T,'TrunkCut')]+leaf([(X(a),Y(b),z,r*px,k) for a,b,z,r,k in B],5)
def frond(az,lift,L=25.,W=5.4,droop=1.): # a folded leaf: a raised rib, two halves falling from it, and a notched edge
    d=np.array([np.sin(az),0,np.cos(az)]);e=np.array([d[2],0,-d[0]]);rib=lambda q:d*L*(q*np.cos(lift*.6)-.06*q*q)+np.array([0,L*(np.sin(lift)*q*1.25-droop*.78*q**2.1),0])
    prof=lambda q:np.interp(q,[0,.12,.35,.62,.86,1],[.16,.55,1.,.92,.55,.03]);R=[];cuts=[.36,.58,.79];Q=sorted([(q,1.) for q in(0,.08,.2,.35,.46,.57,.68,.78,.89,1)]+[(q+.012,.55) for q in cuts])
    for q,k in Q:
        c=rib(q);w=W*prof(q)*k;th=.5+.5*(1-q);R.append(np.array([c+[0,th,0],c+e*w+np.array([0,-w*.52,0]),c+e*w*.93+np.array([0,-w*.52-th*.8,0]),c-[0,th*.8,0],c-e*w*.93+np.array([0,-w*.52-th*.8,0]),c-e*w+np.array([0,-w*.52,0])]))
    return loft(R,False)
def palm():
    o=[];top=39.;cx=lambda y:.2+5.2*(y/top)**1.7;n=7
    Y=[0,8.2,16,23.4,30.6,37.4];rr=[7.4,4.7,4.1,3.6,3.2,2.9]
    for i in range(5): # stacked rings, each cut to a zigzag where the next one sits in it
        a=(np.arange(n*2)/(n*2)+i*.035)*2*np.pi;z=np.where(np.arange(n*2)%2,1.7,-1.1);P=lambda y,r,s:np.array([[cx(y)+r*np.sin(t),max(0,y+s*q),r*np.cos(t)] for t,q in zip(a,z)]);y0,y1=Y[i],Y[i+1]
        o.append((UN(loft([P(y0-(1.6 if i else 0),rr[i]*(.86 if i else 1.),0),P(y0+(.8 if i else 1.2),rr[i]*(1.02 if i else 1.),0),P(y1,rr[i+1]*1.12,.85),P(y1+.2,rr[i+1]*.7,.4)],False)),'PalmCut' if i%2 else 'PalmLCut'))
    c=np.array([cx(top),top,0]);o.append((flats(tuple(c+[0,.2,0]),(3.1,3.6,3.1),16,4),'PalmCut'))
    M=[frond(az,li,L,W,dr) for az,li,L,W,dr in((.25,1.12,28,8.2,.92),(1.30,.68,29,8.2,1.0),(2.35,1.05,28,8.0,.92),(3.40,.62,29,8.2,1.04),(4.45,1.05,28,8.0,.95),(5.50,.66,29,8.2,1.02),(.80,.20,22,7.0,.95),(2.9,.16,22,7.0,.95),(5.0,.18,22,7.0,.95))]
    o+=[(UN(m.translate(tuple(c+[0,1.6 if k<6 else -.2,0]))),'LeafP%sCut'%('A' if k<6 else 'B')) for k,m in enumerate(M)]
    for az in(.95,-1.0,2.6):
        d=np.array([np.sin(az),0,np.cos(az)]);p=c+d*5.6+[0,-3.4,0];o.append((UN(limb(c+d*1.5+[0,.5,0],p+[0,1.4,0],.6,.45,7,3)),'DateCut'))
        for k,(x,y,z) in enumerate(((0,-.4,0),(1.6,-1.6,.5),(-1.5,-1.8,.3),(.2,-3.4,-.2),(.1,-1.6,1.6),(.1,-1.6,-1.5))): o.append((flats(tuple(p+[x,y,z]),(1.25,1.65,1.25),12,k+3),'DateCut'))
    return o
def ablock(r0,r1,a0,a1,y0,y1,g,c=.5,j=.2): # one stone of a round wall
    P=[];m=(a0+a1)/2
    for r in(r0,r1):
        for a in(a0,m,a1):
            for y in(y0,y1):
                sr=1 if r==r1 else -1;sy=1 if y==y1 else -1;sa=(1 if a==a1 else -1 if a==a0 else 0);dr,da,dy=g.uniform(-j,j)*.6,g.uniform(-j,j)*.4/r,g.uniform(-j,j)*.6
                for q in(0,1,2):
                    rr=r+dr-(sr*c if q==0 else 0);aa=a+da-(sa*c/r if q==1 else 0);yy=y+dy-(sy*c if q==2 else 0);P.append((rr*np.sin(aa),yy,rr*np.cos(aa)))
    return H_(P)
def wall(courses,seed): # thirty degrees of low round wall, for the fold that the lambs are led to
    g=np.random.default_rng(seed);h=3.5;H=np.pi/12;o=[]
    for k in range(courses):
        E=[-H,0,H] if k%2==0 else [-H,-H*.45,H*.5,H]
        for a,b in zip(E[:-1],E[1:]): o.append((UN(ablock(17.6-g.uniform(0,.3),22.2+g.uniform(-.2,.3),a+.008,b-.008,k*h-(.4 if k==0 else 0),(k+1)*h-.12,g)),'FoldCut'))
    return o
def fold_():
    g=np.random.default_rng(21);o=[];gap=.47;h=4.3
    for k in range(4):
        n=17;S=[gap+(2*np.pi-2*gap)*(i+(.5 if k%2 else 0))/n for i in range(n+1)];S=[gap]+[q for q in S if gap+.06<q<2*np.pi-gap-.06]+[2*np.pi-gap]
        for a,b in zip(S[:-1],S[1:]): o.append((UN(ablock(20.2-g.uniform(0,.4),25.4-k*.35+g.uniform(-.3,.3),a+.010,b-.010,k*h-(.4 if k==0 else 0),(k+1)*h-.15,g,.7,.3)),'FoldCut'))
    zf=23.4
    for s in(1,-1): o.append((UN(bx(s*10.2-2.3,s*10.2+2.3,-.4,25.5+s*.5,zf-2.2,zf+2.4,.5,.18,g)),'BeamCut'))
    o.append((UN(H_([(x,y+x*.03,z) for x in(-15.4,15.6) for y,z in((25.2,zf-2.1),(25.2,zf+2.5),(30.2,zf-2.1),(30.2,zf+2.5),(24.7,zf-1.5),(24.7,zf+1.9),(30.7,zf-1.5),(30.7,zf+1.9))])),'BeamCut'))
    for x,z,r in((-17.5,27.5,3.4),(-13.4,28.2,2.3),(17.2,27.4,2.7)): o.append((UN(under(flats((x,r*.45,z),(r,r*.8,r*.9),16,int(r*10),.88))),'RockCut'))
    return o
def post(): return [(UN(bx(-1.5,1.5,-.4,15.5,-1.5,1.5,.4,.12)),'BeamCut'),(flats((0,16,0),(2.1,1.7,2.1),14,3),'KnobCut')]
def pot(out,inn,s,mat,handles=(),n=16,seed=1,soot=None): # turned on a wheel, then faceted: rings of (radius, height) in sheet pixels, s millimetres to the pixel
    g=np.random.default_rng(seed);L=[];n=28
    ph=0.;ga=[9]+[abs(out[k][1]-out[k-1][1]) for k in range(1,len(out))]+[9]
    for k,(r,y) in enumerate(out):
        fine=min(ga[k] if k else 99,ga[k+1] if k<len(out)-1 else 99)<13;ph=0;a=(np.arange(n)+ph)/n*2*np.pi;jit=0 if fine else 1;j=1+g.uniform(-.004,.004,n)*jit;L.append(np.c_[r*s*np.sin(a)*j,np.full(n,y*s)+jit*g.uniform(-.5,.5,n)*s,r*s*np.cos(a)*j])
    for k,(r,y) in enumerate(inn): a=(np.arange(n)+ph)/n*2*np.pi;L.append(np.c_[r*s*np.sin(a),np.full(n,y*s),r*s*np.cos(a)])
    M=loft(L,False)
    for az,P,r in handles: # an ear of clay, thick where it is pressed on
        P=np.array(P,float)*s;C=CubicSpline(np.linspace(0,1,len(P)),P);R=[];d=np.array([np.sin(az),0,np.cos(az)]);e=np.array([d[2],0,-d[0]])
        for q in np.linspace(0,1,15):
            c=C(q);t=C(q,1);t/=np.linalg.norm(t);u=np.array([-t[1],t[0]]);w=r*s*(1.55-.45*np.sin(np.pi*q));R.append(np.array([d*(c[0]+u[0]*w*.72*np.cos(b))+np.array([0,c[1]+u[1]*w*.72*np.cos(b),0])+e*w*np.sin(b) for b in (np.arange(10)+.5)/10*2*np.pi]))
        H=loft(R,False);H=H if H.volume()>0 else m3.Manifold.compose([H]);M=M+H
    if soot is None: return [(UN(M),mat)]
    a=np.arange(40)/40*2*np.pi;h=soot*s+(1.1*np.sin(5*a)+.8*np.sin(11*a+1)+g.uniform(-.5,.5,40))*.9;C2=loft([np.c_[60*np.sin(a),np.full(40,-9.),60*np.cos(a)],np.c_[60*np.sin(a),h,60*np.cos(a)]],False)
    return [(UN(M-C2),mat),(UN(M^C2),'PotSoot')]
HP=np.pi/2
def jarP(): return pot([(45,0),(50,8),(70,52),(92,96),(108,134),(110,150),(108,156),(109,166),(100,186),(84,216),(80,222),(66,250),(49,272),(45,284),(53,297),(56,303),(54,312)],[(39,313),(35,300),(33,280),(40,250),(40,180)],.064,'PotJar',[(q,[(44,270),(72,277),(103,262),(116,225),(104,176)],15) for q in(HP,-HP)],16,2)
def jugP(): return pot([(56,0),(62,8),(84,45),(98,85),(101,102),(98,112),(99,122),(86,160),(66,204),(50,238),(43,262),(44,280),(53,300),(56,306),(53,314)],[(39,314),(33,298),(31,262),(40,220),(40,150)],.056,'PotJug',[(HP,[(41,276),(70,286),(98,268),(108,220),(98,172),(90,138)],14)],16,3)
def jugletP(): return pot([(53,0),(60,10),(80,45),(97,85),(99,100),(97,108),(98,120),(84,150),(60,176),(42,186),(34,200),(32,240),(33,272),(44,300),(49,308),(46,318)],[(33,318),(26,298),(23,250),(26,200),(30,160)],.044,'PotBlack',[(HP,[(31,240),(58,250),(86,232),(95,196),(88,150),(80,138)],14)],16,4)
def cookP(): return pot([(76,0),(84,6),(106,36),(130,74),(138,96),(136,108),(120,136),(100,168),(88,184),(87,194),(95,210),(98,220),(94,230)],[(80,230),(74,212),(74,190),(104,140),(100,60),(60,22)],.058,'PotJar',[(q,[(92,206),(122,212),(146,186),(150,150),(132,102)],15) for q in(HP,-HP)],18,5,96)
def kraterP(): return pot([(66,0),(72,10),(94,46),(98,52),(118,86),(124,92),(142,128),(158,160),(157,172),(134,206),(126,216)],[(112,216),(110,204),(124,168),(100,96),(62,26)],.060,'PotKrater',[(q,[(140,190),(170,206),(184,176),(170,138),(140,118)],14) for q in(HP/2,-HP/2,HP*1.5,-HP*1.5)],20,6)
def bowlP(): return pot([(78,0),(82,4),(80,16),(96,34),(124,66),(148,96),(152,102),(161,128),(162,140)],[(144,142),(140,128),(112,78),(66,34)],.056,'PotBowl',(),20,7)
def parts(): return [('olive',olive()),('tree',tree()),('bush',bush()),('rockA',rock([(0,7,0,(13,11,11),30)],1)),('rockB',rock([(0,5,0,(11,8.5,9),26),(9.5,3,3,(6.5,5,6),18)],2)),('rockC',rock([(0,2.6,0,(6.8,4.8,5.8),18)],3)),('step',step_()),('tent',tent()),('house',house()),('leafy',leafy()),('palm',palm()),('wall3',wall(3,31)),('wall2',wall(2,32)),('post',post()),('fold',fold_()),('jar',jarP()),('jug',jugP()),('juglet',jugletP()),('cookpot',cookP()),('krater',kraterP()),('bowl',bowlP())]
def build(P,key):
    O=pickle.load(open('helm4.pkl','rb'));K=[]
    for k,(n,o) in enumerate(P):
        o=[(UN(m) if hasattr(m,'num_tri') else m,t) for m,t in o]
        for m,t in o:
            if m.is_watertight and m.volume<0: m.invert()
        b=np.array([m.bounds for m,_ in o]);print(n,'pieces',len(o),'tris',sum(len(m.faces) for m,_ in o),b[:,0].min(0).round(1),b[:,1].max(0).round(1),'open',[t for m,t in o if not m.is_watertight])
        f=[(np.asarray(m.vertices),np.asarray(m.faces),t) for m,t in o];O['whole_'+n]=f;K+=[(V+[STEPL*k,0,0],F,t) for V,F,t in f]
    O[key]=K;pickle.dump(O,open('helm4.pkl','wb'))
if __name__=='__main__': build(parts(),'wholeLand')
