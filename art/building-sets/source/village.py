# The fourth box of bricks: paving, plaster, reed roofs, baskets, crops, fruit, trees, things to pick up and things to push, for MB-09 to MB-15. Millimetres.
import wild
from wild import *
def balls(C,r,sub=0): return [H_([(x+r*a,y+r*b,z+r*c) for a,b,c in ICO]) for x,y,z in C]
_p=(1+5**.5)/2;ICO=np.array([(s*a,t*b,0) for a,b in((1,_p),) for s in(-1,1) for t in(-1,1)]+[(0,s*1,t*_p) for s in(-1,1) for t in(-1,1)]+[(s*_p,0,t*1) for s in(-1,1) for t in(-1,1)])/np.hypot(1,_p)
def fib(n,seed=0,j=0):
    g=np.random.default_rng(seed);i=np.arange(n)+.5;y=1-2*i/n;r=np.sqrt(1-y*y);a=i*2.39996;return np.c_[np.cos(a)*r,y,np.sin(a)*r]*(1+g.uniform(-j,j,(n,1)))
def CAP(Rg):
    f=lambda R,k:np.c_[R[:,0]*k,R[:,1],R[:,2]*k];return [f(Rg[0],.03)-[0,.02,0]]+Rg+[f(Rg[-1],.03)+[0,.02,0]]
def pave(seed): # crazy paving, 24 square
    g=np.random.default_rng(seed);P=[np.array([x,z]) for x in(-8.5,-2.8,2.8,8.5) for z in(-8,0,8)];P=[p+g.uniform(-2.4,2.4,2) for p in P if g.uniform()<.82];o=[]
    for i,p in enumerate(P):
        Q=[np.array(q,float) for q in((-12,-12),(12,-12),(12,12),(-12,12))]
        for j,q in enumerate(P):
            if i==j: continue
            m=(p+q)/2;n=q-p;n/=np.linalg.norm(n);R_=[]
            for a,b in zip(Q,Q[1:]+Q[:1]):
                da,db=np.dot(a-m,n),np.dot(b-m,n)
                if da<=0: R_.append(a)
                if da*db<0: R_.append(a+(b-a)*da/(da-db))
            Q=R_
        if len(Q)<3: continue
        c=sum(Q)/len(Q);h=1.5+g.uniform(-.2,.3);t=g.uniform(-.025,.025,2);f=lambda q,k,y:(c[0]+(q[0]-c[0])*k,y+np.dot(q-c,t),c[1]+(q[1]-c[1])*k);o.append(H_([f(q,k,y) for q in Q for k,y in((.94,-.6),(.93,h-.5),(.85,h))]))
    return [(MANY(o),'RokFlagCut')]
def plast():
    g=np.random.default_rng(3);return b3(20,20,20,.8,'RokPlastCut',.25)
def thatch(): # 24 square; the reeds lie along z
    o=[]
    for i in range(11): x=-10.9+i*2.18;o.append(H_([(x+1.15*np.cos(a),.35*(i%2)+1.15*np.sin(a),z) for a in np.arange(6)*1.047 for z in(-12+.5*(i*7%3),12-.5*(i*5%3))]))
    t=[H_([(x,y,z+s*.6) for x in(-12,12) for y in(1.0,2.0) for s in(-1,1)]) for z in(-7,7)];return [(MANY(o),'RokReedCut'),(MANY(t),'RokBarkCut')]
def basket(r=9,h=13):
    Rg=[]
    for i in range(17):
        t=i/16;y=t*h;q=r*(.74+.26*np.sin(t*1.5));row=int(t*7.99);Rg.append(np.array([(np.cos(a)*q*(1+.045*np.sin(i/16*np.pi*16)+.05*(1 if (j+row)%2 else -1)*.6),y,np.sin(a)*q*(1+.045*np.sin(i/16*np.pi*16)+.05*(1 if (j+row)%2 else -1)*.6)) for j,a in enumerate(np.arange(24)/24*6.283)]))
    I=lo_([(1.4,r*.66),(h*.5,r*.84),(h+1,r*.90)],18);rim=[H_([(q*np.cos(b),y,q*np.sin(b)) for b in(i/20*6.283,(i+1.15)/20*6.283) for q in(r*.90,r*1.06) for y in(h-1.1,h+.7)]) for i in range(20)]
    return [(UN(loft(Rg,False)-I),'RokReedCut'),(MANY(rim),'RokReedCut')]
def heap(): return [(MANY(balls([(p[0]*7*1,abs(p[1])*2.6+.4,p[2]*7) for p in fib(46,2)][:23]+[(p[0]*3.6,3.0,p[2]*3.6) for p in fib(10,3)],1.7)),'RokFruitCut')]
def must(): g=np.random.default_rng(2);return [(UN(bx(-10,10,-1,.2,-10,10,.1,0,G)),'RokFruitCut'),(MANY(balls([(-8.6+i*3.45+g.uniform(-.5,.5),.3+g.uniform(-.3,.5),-8.6+j*3.45+g.uniform(-.5,.5)) for i in range(6) for j in range(6)],1.7)),'RokFruitCut')]
def ear(q,v,n=6,l=2.6): 
    v=np.array(v,float);v/=np.linalg.norm(v);o=[]
    for j in range(n):
        c=np.array(q)+v*j*1.2;u=np.cross(v,[.3,.1,1]);u/=np.linalg.norm(u);w=np.cross(v,u)
        for s in range(3): b=s*2.094+j;m=u*np.cos(b)+w*np.sin(b);o.append(kite(c,v*.85+m*.55,np.cross(v,m),l*(1-.05*j),.6,.45))
    return o
def wheat():
    g=np.random.default_rng(4);o=[]
    for i in range(11):
        a=i*2.4;r=1.3*np.sqrt(i);p=np.array([np.cos(a)*r,0,np.sin(a)*r]);h=g.uniform(16,21);b=np.array([np.cos(a)*r*.55+g.uniform(-1,1),h,np.sin(a)*r*.55+g.uniform(-1,1)])+p*.6;o.append(stick(p,b,.34,.28,3));o+=ear(b,b-p+[g.uniform(-6,6),0,g.uniform(-6,6)])
        if i%2: d=np.array([np.cos(a+1),0,np.sin(a+1)]);o.append(kite(p+[0,3,0],d*.7+[0,1,0],[-d[2],0,d[0]],11,.8,.2))
    return [(MANY(o),'RokEarCut')]
def sheaf():
    o=[];g=np.random.default_rng(6)
    for i in range(34):
        a=i*2.39996;r=np.sqrt((i+.5)/34);d=np.array([np.cos(a),0,np.sin(a)])*r;p=d*8.2;m=d*4.2+[0,13,0];t=d*8.6+[0,25+g.uniform(-2,2),0];o+=[stick(p,m,.75,.7,4),stick(m,t,.7,.5,4)]
        if r>.35: o+=ear(t,t-m,4,3.0)
    return [(MANY(o),'RokEarCut'),(MANY([H_([(q*np.cos(b),y,q*np.sin(b)) for b in(i/14*6.283,(i+1.2)/14*6.283) for q in(3.6,5.4) for y in(11.4,14.8)]) for i in range(14)]),'RokReedCut')]
def hay():
    g=np.random.default_rng(8);n=54;W=g.uniform(-.045,.045,n);Rg=[]
    for t in np.linspace(0,1,12): Rg.append(np.array([(np.cos(a)*q,46*t,np.sin(a)*q) for j,a in enumerate(np.arange(n)/n*6.283) for q in[(29*np.sqrt(max(0,1-t**2.3))*(1.0 if t<.93 else .9)+1.2)*(1+W[j]+(.05 if j%3==0 else 0)*np.cos(t*9+j))]]))
    o=[]
    for i in range(110): p=fib(150,3)[i%75];a=i*2.4;y=g.uniform(1,40);q=29*np.sqrt(max(0,1-(y/46)**2.3))+.6;c=np.array([np.cos(a)*q,y,np.sin(a)*q]);o.append(kite(c,np.array([np.cos(a)*.55+g.uniform(-.3,.3),-.9,np.sin(a)*.55+g.uniform(-.3,.3)]),[-np.sin(a),0,np.cos(a)],g.uniform(5,8),.7,.5))
    rp=[H_([(q*np.cos(b),y,q*np.sin(b)) for b in(i/26*6.283,(i+1.15)/26*6.283) for q in(27.6,30.2) for y in(18.6,20.6)]) for i in range(26)]
    return [(UN(loft(Rg,False)),'RokEarCut'),(MANY(o),'RokEarCut'),(MANY(rp),'RokReedCut')]
def grapes():
    g=np.random.default_rng(1);C=[]
    for y,n,r in((0,5,2.7),(-2.3,6,3.1),(-4.6,4,2.2),(-6.7,3,1.4),(-8.8,1,0)): C+=[(np.cos(i/n*6.283+y)*r,y,np.sin(i/n*6.283+y)*r) for i in range(n)]
    return [(MANY(balls(C,1.75)),'RokFruitCut')]
def fig(): return [(UN(lo_([(-5,.6),(-4.4,2.1),(-2.4,3.0),(0,2.5),(2,1.3),(4,.6)],10)),'RokFruitCut')]
def ball(): return [(UN(H_(fib(42)*4)),'RokFruitCut')]
def lobed(p,d,u,l): # a leaf of five fingers
    d=np.array(d,float);d/=np.linalg.norm(d);u=np.array(u,float);u-=d*np.dot(u,d);u/=np.linalg.norm(u);s=np.cross(d,u);p=np.array(p,float);return [kite(p,d*np.cos(a)+s*np.sin(a),np.cross(d*np.cos(a)+s*np.sin(a),u),l*k,l*k*.20,.35) for a,k in((-1.35,.6),(-.7,.85),(0,1.05),(.7,.85),(1.35,.6))]
def broad():
    g=np.random.default_rng(7);o=[]
    for i,q in enumerate(fib(17,1)): 
        if q[1]<-.55: continue
        c=q*[6.4,4.6,6.4];d=np.cross(q,[.2,1,.4]);d=d/np.linalg.norm(d)+q*.35;o+=lobed(c-d*2.5,d,q+[0,.4,0],7.6)
    return [(MANY(o),'RokLeafCut')]
def plume(): # tamarisk: a drooping feather of blossom, from the middle outward along x
    g=np.random.default_rng(5);C=[np.array([t*24,7*np.sin(t*2.6),1.5*np.sin(t*5)]) for t in np.linspace(0,1,8)];o=[stick(C[i],C[i+1],.5-.05*i,.45-.05*i,4) for i in range(7)];b=[]
    for i in range(1,8):
        for s in range(5):
            a=s*1.257+i;m=np.array([.55,np.cos(a)*.8,np.sin(a)*.8]);q=C[i]+m*.4
            for j in range(3): b.append(kite(q+m*j*2.1,m+[.3,-.12*j,0],np.cross(m,[0,.4,1]),3.4-.5*j,.95,.7))
    return [(MANY(o),'RokBarkCut'),(MANY(b),'RokFruitCut')]
def cypress():
    g=np.random.default_rng(9);o=[lo_([(4,2),(8,5.6),(26,5.2),(46,1.6),(54,.3)],9)]
    for i in range(95): t=((i+.5)/95);y=5+t*46;r=7.0*np.sin(min(1,(t+.14)*2.6)*1.57)*(1-t**1.7)+.7;a=i*2.4;c=np.array([np.cos(a)*r*.75,y,np.sin(a)*r*.75]);o.append(kite(c,[np.cos(a)*.38,1,np.sin(a)*.38],[-np.sin(a),0,np.cos(a)],8.5,1.9,.9))
    return [(MANY(o),'RokLeafCut'),(UN(lo_([(0,1.8),(8,1.3)],7)),'RokBarkCut')]
def greens():
    o=[]
    for i in range(9): a=i*2.4;k=.35+.65*i/9;d=np.array([np.cos(a)*k,1.05-.7*k,np.sin(a)*k]);o.append(leaf_(np.array([np.cos(a),0,np.sin(a)])*.8,d/np.linalg.norm(d),np.array([-np.cos(a)*.6,.8,-np.sin(a)*.6]),7.6,1.9))
    return [(MANY(o),'RokLeafCut')]
def bell(): return [(UN(U3([lo_([(0,10.6),(1.6,10.8),(3,9.6),(8,7.0),(14,5.8),(17.6,4.4),(19.4,2.0)],20)-lo_([(-.2,9.0),(3,8.0),(13,4.6),(16,2)],18)]+[H_([(q*np.cos(b),y,q*np.sin(b)) for b in(i/20*6.283,(i+1.1)/20*6.283) for q in(q0-.6,q0+.55) for y in(y0,y0+1)]) for y0,q0 in((4.2,9.0),(14.2,5.9)) for i in range(20)])),'RokBronzeCut'),(UN(U3([stick((0,14,0),(0,-1,0),.6,.6,6),flats((0,-2,0),(2.1,2.1,2.1),20,1)]+[flats((2.4*np.cos(a),21.4+2.4*np.sin(a),0),(1,1,1),8,1) for a in np.linspace(0,3.14,7)])),'RokBronzeCut')]
def stud(): return [(UN(bx(-3.6,3.6,-3.6,3.6,-.5,.6,.35,.05,G)),'RokBronzeCut'),(UN(H_([(1.9,1.9,.4),(-1.9,1.9,.4),(1.9,-1.9,.4),(-1.9,-1.9,.4),(0,0,2.0)])),'RokBronzeCut')]
def pulley(): 
    D=lambda r,z0,z1,k=20:H_([(r*np.cos(a),r*np.sin(a),z) for a in np.arange(k)/k*6.283 for z in(z0,z1)]);return [(UN(U3([D(8.4,-2.6,-1.4),D(6.6,-1.6,1.6),D(8.4,1.4,2.6)])),'RokRingCut'),(UN(D(2.4,-3.6,3.6,12)),'RokBronzeCut')]
def boulder(): return [(UN(H_(fib(64,5,.045)*[19.5,18.6,19.5])),'RokCragCut')]
def ringtop(r,x0,x1,axis='x'):
    o=[]
    for i,q in enumerate((r,r*.80,r*.58,r*.36,r*.15)): e=.35*i;P=[(np.cos(a)*q*(1+.03*np.sin(a*3)),np.sin(a)*q) for a in np.arange(22)/22*6.283];o.append(H_([((x,y,z) if axis=='x' else (y,x,z)) for y,z in P for x in(x0,x1+e*np.sign(x1-x0))]))
    return U3(o)
def logR(): 
    Rg=[]
    for t in np.linspace(0,1,7): Rg.append(np.array([(12.2*(1+.045*np.sin(a*9+t*2)+.05*np.sin(a*17-t*5)+.02*np.sin(a*3+t*9))*np.cos(a),t*40-20,12.2*(1+.045*np.sin(a*9+t*2)+.05*np.sin(a*17-t*5)+.02*np.sin(a*3+t*9))*np.sin(a)) for a in np.arange(34)/34*6.283]))
    M=loft(CAP(Rg),False);return [(MANY([M,H_([(11+3.4*(k>0),3+np.cos(a)*(3.4-k),2+np.sin(a)*(3.4-k)) for a in np.arange(8)*.785 for k in(0,1.4)])]),'RokBarkCut'),(UN(ringtop(11.2,18,20.4,'y')),'RokRingCut'),(UN(ringtop(11.2,-18,-20.4,'y')),'RokRingCut')]
def stump():
    Rg=[]
    for t in np.linspace(0,1,8): Rg.append(np.array([((11+8*(1-t)**3)*(1+(.10+.12*(1-t)**2)*np.sin(a*6+1)+.05*np.sin(a*13+t*3))*np.cos(a),t*16,(11+8*(1-t)**3)*(1+(.10+.12*(1-t)**2)*np.sin(a*6+1)+.05*np.sin(a*13+t*3))*np.sin(a)) for a in np.arange(40)/40*6.283]))
    return [(UN(loft(CAP(Rg),False)),'RokBarkCut'),(UN(ringtop(10.2,14,16.6,'y')),'RokRingCut')]
def zig(y,h,r,n,t='RokCreamCut',f=lambda y:0): 
    o=[]
    for i in range(n*2):
        a0,a1=i/n/2*6.283,(i+1)/n/2*6.283;y0,y1=(y,y+h) if i%2 else (y+h,y);o.append(H_([((r(yy+e)+q)*np.sin(a),yy+e,(r(yy+e)+q)*np.cos(a)) for a,yy in((a0,y0),(a1,y1)) for e in(-.55,.55) for q in(-.7,.45)]))
    for yy in(y-1.8,y+h+1.8): o+=[H_([((r(yy+e)+q)*np.sin(a),yy+e,(r(yy+e)+q)*np.cos(a)) for a in(i/24*6.283,(i+1.05)/24*6.283) for e in(-.45,.45) for q in(-.7,.4)]) for i in range(24)]
    return (MANY(o),t)
def prof(P): ys,rs=zip(*P);return lambda y:float(np.interp(y,ys,rs))
KR=[(0,6),(1,6.8),(7,13.2),(14,15),(20,13.4),(24.5,9.6),(26,9.0),(28,11),(29,11)]
def bigpot(crack=False):
    M=lo_(KR,26)-lo_([(24,7.4),(26,7.4),(30,9.4)],20)
    if crack:
        g=np.random.default_rng(3);p=np.array([-1,27.5]);c=[]
        for br in(((1.5,25),(-2.5,21),(2.5,16.5),(-1.5,12),(2,7)),((2.5,16.5),(7,14),(10,10)),((-2.5,21),(-7,18.5),(-11,14)),((-1.5,12),(-6,8.5))):
            for a,b in zip(br,br[1:]): a,b=map(np.array,(a,b));n=(b-a)[::-1]*[1,-1];n=n/np.linalg.norm(n)*.55;c.append(H_([(x,y,z) for q in(a,b) for s in(1,-1) for x,y in[(q[0]+n[0]*s,q[1]+n[1]*s)] for z in(6,18)]))
        for q in c: M=M-q
    return [(UN(M),'RokTerraCut')]+([] if crack else [])+[zig(13.4,3.8,prof(KR),13)]
def lidpot(): P=[(0,5),(1,5.8),(7,10),(13,10.4),(18,8),(20,7.4)];return [(UN(lo_(P,22)),'RokTerraCut'),(UN(lo_([(20,8.4),(21.2,8.6),(24,4),(24.6,1.6),(26,1.7),(27.6,2.3),(28.6,1.2)],18)),'RokTerraCut'),zig(9.6,3,prof(P),11)]
def shard2(): return [(UN(H_([(x,y+.02*x*x,z) for x,z in((-4.6,-2.4),(-1,-4.4),(3.8,-2.8),(4.8,1.6),(.6,4.2),(-3.6,2.4)) for y in(0,1.3)])),'RokTerraCut')]
def smallpot(): return [(UN(lo_([(0,3),(.8,3.6),(4,5.6),(7,5.4),(9.4,3.6),(10.4,3.6),(11.4,4.4)],16)-lo_([(9,2.6),(12,3.5)],12)),'RokTerraCut')]
# ---- things to find
def cordp(P,r,t='RokReedCut',tw=9): # a twisted cord through points
    P=np.array(P,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];n=max(3,int(L[-1]/(r*2.3)));C=[np.array([np.interp(s,L,P[:,k]) for k in range(3)]) for s in np.linspace(0,L[-1],n)];o=[]
    for i in range(n-1): d=C[i+1]-C[i];u=np.cross(d,[.2,1,.4]);u/=np.linalg.norm(u)+1e-9;o.append(stick(C[i]-d*.18+u*r*.35,C[i+1]+d*.18-u*r*.35,r*.9,r*.9,6))
    return (MANY(o),t)
def slingB():
    a=np.linspace(0,1,15);U1=[(-7-9*np.sin(t*3.0),6+17*t,-1.5) for t in a[:9]];L1=[(-7,6,0),(-13,9,0),(-17,15,0),(-15,22,0),(-7,26,0),(4,24,0),(12,17,0),(16,9,0),(18,4,1)];L2=[(7,6.5,0),(11,11,2),(9,18,2),(0,22,2),(-9,20,2),(-13,14,2),(-11,9,1),(-7,6,0)]
    M=H_([(q*np.cos(b),y,.62*q*np.sin(b)) for q,y in((8.6,7),(6.4,2),(3,0)) for b in np.arange(14)*.4488])-H_([(q*np.cos(b),y,.62*q*np.sin(b)) for q,y in((7.4,7.6),(5.4,3.2),(2.4,1.6)) for b in np.arange(14)*.4488]);return [(UN(M),'RokLeatherCut'),cordp(L1,1.15),cordp(L2,1.15),cordp([(18,4,1),(20.5,1.6,1),(19,-.4,2),(16.6,1,2),(18,4,1)],1.0),(MANY([flats(c,(2.1,2.1,2.1),20,2) for c in((-7.4,6.2,0),(7.4,6.6,0),(18,4.2,1))]),'RokReedCut')]
def waterskin():
    P=[(-9,8.4,6.4),(-6,8.0,8.0),(0,8.6,8.2),(6,11.6,6.4),(10,16.4,4.2),(12.4,20.6,2.9),(13.4,23,2.7)];o=[]
    for (x,y,r),(X,Y,S) in zip(P,P[1:]): o.append(H_([tuple(np.array([x,y,0])+r*q*[1,1,.82]) for q in fib(26)]+[tuple(np.array([X,Y,0])+S*q*[1,1,.82]) for q in fib(26)]))
    st=[stick(np.array([x+1.4*np.cos(a),y+1.4*np.sin(a),.0])+[0,0,s*q],np.array([x-1.4*np.cos(a),y-1.4*np.sin(a),0])+[0,0,s*q],.45,.45,4) for i in range(9) for s in(1,) for a in(1.2,) for x,y,q in[(-10+i*2.2,3.6+.05*i*i,6.2-.2*abs(i-3))]]
    return [(UN(U3(o)),'RokLeatherCut'),(MANY(st),'RokReedCut'),(UN(lo_([(0,2.0),(5,1.7),(5.4,1.2)],10).rotate((0,0,-26)).translate((13.6,23.4,0))),'RokRingCut'),cordp([(12,20,2),(14.6,20,2.4),(15,21,0),(13,21.4,-2.4),(11,20.6,-1.5),(11.6,19.8,1.6),(13.6,20.2,2.6)],.8),tube([(12,20,-2.4),(4,23,-3.4),(-6,20.4,-3.8),(-13,13,-3)],[.9]*4,'RokLeatherCut',5)]
def bread(): return [(UN(H_([tuple(np.array(c)+np.array(q)*[7.4,7.0,1.7]@np.array(m)) for q in fib(40,i)])),'RokBreadCut') for i,(c,m) in enumerate((((-3.6,14,1.6),[[1,0,0],[0,.93,.36],[0,-.36,.93]]),((3.8,15,-1.4),[[.96,.1,.25],[0,.95,-.3],[-.25,.3,.95]]),((.6,13.2,-4.4),[[1,0,0],[0,.9,-.4],[0,.4,.9]])))]
def grips(): return [cordp([(s*8.4,9,0),(s*11.6,12.4,0),(s*11.8,16.4,0),(s*8.6,14.4,0)],1.0) for s in(-1,1)]
def flask(): P=[(0,5.6),(1,6.4),(8,8.6),(14,8.2),(19,5),(22,3.3),(26,3.2),(27.4,4.4),(28.6,4.3)];return [(UN(lo_(P,20)),'RokTerraCut'),handle([(3,25.4,0),(8.6,26,0),(11.4,22,0),(10.6,17,0),(7.6,13.6,0)],1.25,'RokTerraCut'),(UN(lo_([(27,2.8),(32,3.2),(32.6,2.6)],10)),'RokRingCut'),zig(8.4,3,prof(P),9)]
def scroll():
    C=lambda r,x0,x1,n=16:H_([(x,r*np.cos(a),r*np.sin(a)) for a in np.arange(n)/n*6.283 for x in(x0,x1)]);o=[C(6.2,-19,18)];
    for s in(-1,1): o=[o[0]-C(5.2,s*17,s*23)-C(0,0,1)] if 0 else [o[0]-(C(5.3,s*17.4,s*23)-C(4.0,s*17,s*23))-(C(2.8,s*17.8,s*23)-C(1.6,s*17,s*23))]
    return [(UN(o[0]),'RokPaperCut'),(UN(H_([(x,y,z) for x in(-18.4,17.4) for y,z in((-6,0),(-6.4,4),(-4.4,7.6),(-3.6,7),(-5,3.6),(-5,0))])),'RokPaperCut'),cordp([(x,6.9*np.cos(a),6.9*np.sin(a)) for x,a in zip(np.linspace(-2.6,2.6,31),np.linspace(1.9,1.9+18.8,31))],1.05,'RokRedCut'),cordp([(0,2,7),(-1.6,-2,8.4),(-3,-6,9)],.9,'RokRedCut'),cordp([(0,2,7),(2.4,-1.6,8.6),(4,-6,9.4)],.9,'RokRedCut'),(MANY([H_([(x+q*np.cos(a),y,z+q*np.sin(a)) for y,q in((-6,1.0),(-10.6,2.0)) for a in np.arange(7)*.9]) for x,z in((-3,9),(4,9.4))]),'RokRedCut')]
def key():
    o=[stick((-15,0,0),(8,0,0),2.0,2.0,10)]+[H_([(x,q*np.cos(a),q*np.sin(a)) for x in(X-.9,X+.9) for q in(3.1,) for a in np.arange(12)*.5236]) for X in(-4,3.4,7.4)]
    o+=[H_([(14.6+(7.2+q)*np.cos(a),(7.2+q)*np.sin(a),z) for a in(i/20*6.283,(i+1.05)/20*6.283) for q,z in((-1.9,0),(1.9,0),(0,1.9),(0,-1.9))]) for i in range(20)]+[bx(-14.6,-5.6,-3.4,-1.2,-1.3,1.3,.2,0,G)]+[bx(x-1.1,x+1.1,-9.4,-2.8,-1.3,1.3,.2,0,G) for x in(-13.4,-10,-6.7)]+[bx(-14.5,-12.0,-9.6,-7.6,-1.3,1.3,.1,0,G),bx(-8,-5.6,-9.6,-7.6,-1.3,1.3,.1,0,G)]
    return [(UN(U3(o)),'RokBronzeCut')]
def ring(): # stands upright, its stone of lapis to the front, a beetle cut in it
    o=[]
    for i in range(26):
        a0,a1=[-1.571+j/26*6.283 for j in(i,i+1.05)];w=lambda a:3.0+4.0*max(0,np.sin(a))**3;o.append(H_([(q*np.cos(a),10.6+q*np.sin(a),z) for a in(a0,a1) for q in(8.6,10.6) for z in(-w(a),w(a))]))
    B=lambda rx,rz,y0,y1,n=20:H_([(rx*np.cos(a)*(1 if y==y0 else .93),y,rz*np.sin(a)*(1 if y==y0 else .93)) for a in np.arange(n)/n*6.283 for y in(y0,y1)]);b=[flats((0,25.0,1.4),(3.6,1.6,4.4),40,2),flats((0,25.0,-3.8),(2.8,1.4,1.7),24,2),flats((0,24.8,-6.0),(1.6,1.0,1.1),16,2)]+[stick((s*2.6,24.8,z),(s*5.4,24.4,z+d),.5,.35,4) for s in(-1,1) for z,d in((-3.4,-2.2),(.4,-.4),(3,2.2))]
    b[0]=b[0]-bx(-.25,.25,25.6,28,-3,7,.02,0,G);return [(UN(U3(o+[B(8.4,10,19,23.4)-B(6.9,8.5,22.6,24)])),'RokGoldCut'),(UN(B(6.9,8.5,22,24.2)),'RokLapisCut'),(UN(U3(b)),'RokLapisCut')]
def pouch():
    Rg=[];
    for t,r in((0,9),(.04,11),(.25,13.6),(.5,12.2),(.72,7),(.82,3.6),(.88,4.0),(1,7.4)): f=max(0,t-.3);Rg.append(np.array([(r*(1+.16*f*np.cos(a*9))*np.cos(a),t*31+(1.6*np.cos(a*9) if t==1 else 0),.86*r*(1+.16*f*np.cos(a*9))*np.sin(a)) for a in np.arange(36)/36*6.283]))
    I=lo_([(27.5,2),(33.5,6.2)],14);return [(UN(loft(Rg,False)-I),'RokLeatherCut'),cordp([(4.6*np.cos(a),25.4,4.2*np.sin(a)) for a in np.linspace(1.57,1.57+12.4,40)],1.0),cordp([(0,25,4.6),(-3,21,7.6),(-2.6,15,11),(-3.4,11,11.8)],1.0),cordp([(0,25,4.6),(3.4,20,8),(3,13,11.4),(4.4,8,12)],1.0),(MANY([flats(c,(1.9,2.3,1.9),16,2) for c in((0,25.4,5),(-3.4,10,11.8),(4.4,7,12))]),'RokReedCut')]
def milestone():
    P=[(-12,0),(12,0),(11.6,26)]+[(11.6*np.cos(a),26+13*np.sin(a)) for a in np.linspace(.2,2.94,9)]+[(-11.6,26)];M=H_([(x*k,y,z) for x,y in P for z,k in((-4.6,.96),(-3.6,1),(3.6,1),(4.6,.96))]);z=4.4
    F=lambda Q,h=1.4:H_([(x*k,y,zz) for x,y in Q for zz,k in((z-.6,1),(z+h,.94))]);L=[F([(-6.6,15),(-5,12.4),(4,12.4),(5.6,15),(-6.6,17)]),F([(3,12.8),(9,17.4),(8,18.6),(4,17)]),F([(-3.6,17),(3.6,17),(2.4,18.4),(-2.4,18.4)]),F([(7,19.4),(9.6,19.4),(10,22.6),(8.2,27),(6.8,22.6)],1.7),F([(-7,8),(7,8),(7,9.6),(-7,9.6)])]+[H_([(-7.6+(3.0+q)*np.cos(a),15+(3+q)*np.sin(a),zz) for a in(1.2+i*.45,1.2+(i+1.1)*.45) for q in(-.8,.8) for zz in(z-.6,z+1.2)]) for i in range(8)]
    return [(UN(M),'RokFlagCut'),(UN(U3(L)),'RokFlagCut')]
def oven():
    P=[(0,18),(6,18),(14,15.6),(21,11),(25,5.6),(26,4.6)];M=lo_(P,22)-lo_([(-1,13.6),(12,12.4),(19,7.6),(22,3.0),(28,3.0)],18)-H_([(x,y,zz) for x,y in((-5.4,-1),(5.4,-1),(5.4,6),(3.4,9.6),(0,11),(-3.4,9.6),(-5.4,6)) for zz in(4,24)])
    arch=[H_([((6.0+q)*np.cos(a),5.2+(6.6+q)*np.sin(a) if a<3.2 else 0,17.2+zz-.10*(5+6*np.sin(a))) for a in(i/7*3.1416,(i+.93)/7*3.1416) for q in(-.6,3.2) for zz in(-2.4,1.3)]) for i in range(7)]+[bx(s*7.4-1.9,s*7.4+1.9,-.4,5.2,14.4,18.6,.4,.1,G) for s in(-1,1)]+[bx(-7,7,-.6,1.4,15,20.4,.4,.1,G)]
    return [(UN(M),'RokPlastCut'),(MANY(arch),'RokFlagCut'),(UN(flats((0,1.2,0),(12,1.4,12),24,2)),'RokAshCut')]
def sheep(young=False):
    g=np.random.default_rng(2);L=1.0;W=[];o=[]
    for q in fib(44,3): c=q*np.array([9.6,6.8,6.4] if not young else [7.0,4.8,4.2])+[0,15.4 if not young else 14.6,0];W.append(H_(c+ICO*(3.0 if not young else 2.0)))
    W.append(H_(fib(40)*([9.8,7,6.6] if not young else [7.2,5,4.4])+[0,15.4 if not young else 14.6,0]))
    hx,hy=(13.2,20.4) if not young else (9.4,21.6);W+=[H_(np.array([hx-2.6,hy+2.6,0])+q*2.6+ICO*1.5) for q in fib(9,1)] if not young else [H_(np.array([hx-1.2,hy+2.6,0])+q*1.8+ICO*1.2) for q in fib(7,1)]
    s=1 if not young else .86;o=[H_([(hx+dx*s,hy+dy*s,dz*s) for dx,dy,dz in((-4,2.8,2.4),(-4,2.8,-2.4),(-4,-2.4,2.2),(-4,-2.4,-2.2),(2,1.4,2.0),(2,1.4,-2.0),(5.4,-1.8,1.3),(5.4,-1.8,-1.3),(4.6,-3.8,1.2),(4.6,-3.8,-1.2),(5,0,1),(5,0,-1))])]
    o+=[kite((hx-2.4*s,hy+1.6*s,sg*2.2*s),(-.35,-.12 if not young else .12,sg),(1,.2,0),6.0*s,1.7*s,.8) for sg in(-1,1)]
    X,Z,T=(6.4,3.4,11) if not young else (4.8,2.4,11.6);o+=[stick((sx*X,T,sz*Z),(sx*X+.3,1.4,sz*Z),1.55*s,1.15*s,7) for sx in(-1,1) for sz in(-1,1)]
    H=[H_([(sx*X+.4+q*np.cos(a),y,sz*Z+q*np.sin(a)*.9) for y,q in((0,1.9*s),(1.8,1.5*s)) for a in np.arange(8)*.785]) for sx in(-1,1) for sz in(-1,1)]
    if young: o.append(stick((X-1,16,0),(hx-2.4,hy-1,0),3.0,2.2,9));W.append(H_(np.array([-7.6,14.6,0])+fib(20)*[1.7,3.2,1.6]))
    else: W.append(H_(np.array([10.4,18,0])+fib(24)*[3.6,4.4,3.8]));W.append(H_(np.array([-10.4,14.6,0])+fib(20)*[1.8,3.0,1.7]))
    return [(MANY(W),'RokWoolCut'),(UN(U3(o)),'RokBreadCut' if not young else 'RokWoolCut'),(MANY(H),'RokAshCut')]
def fronds(): return None
def dates(): return grapes()

# ---- ground details, MB-17
def curl(): # a dry leaf, curled at its tip
    o=[]
    for i in range(6):
        t0,t1=i/6,(i+1)/6;f=lambda t:(-7+14*t,.5+2.6*(2*t-1)**2+.4*np.sin(t*5));w=lambda t:3.4*np.sin(np.pi*min(1,t*1.02+.02))**.8
        for s in(-1,1): o.append(H_([(f(t)[0],f(t)[1]+(.9*k)+e,s*w(t)*k) for t in(t0,t1) for k in(0,1) for e in(0,.35)]))
    o.append(stick((-9.6,3.6,.4),(-6.6,2.8,0),.4,.3,4));return [(MANY(o),'RokLeafCut')]
def hoof(): return [(MANY([H_([(s*1.5+x*(1-.25*(z>0)),y,z) for x,z in((-1.1,-2.6),(1.1,-2.6),(1.2,0),(.5,3),(-.5,3),(-1.2,0)) for y in(0,.18)]) for s in(-1,1)]),'DarkCut'),(MANY([H_([(s*(2.9+q)*np.cos(a),y,(3.6+q)*np.sin(a)) for a in(-1.3+i*.52,-1.3+(i+1.05)*.52) for q,y in((0,0),(.9,0),(.35,.55))]) for s in(-1,1) for i in range(5)]),'RokDirtCut')]
def splog(): # a rotten log 44 long along x, torn open at -x
    Rg=[]
    for t in np.linspace(0,1,7): Rg.append(np.array([(-10+t*31,8.4+(8.2+1.2*t)*(1+.06*np.sin(a*7+t*4)+.05*np.sin(a*12))*np.cos(a),(8.2+1.2*t)*(1+.06*np.sin(a*7+t*4)+.05*np.sin(a*12))*np.sin(a)) for a in np.arange(28)/28*6.283]))
    c=lambda R,k,dx:np.c_[R[:,0]+dx,8.4+(R[:,1]-8.4)*k,R[:,2]*k];M=loft([c(Rg[0],.7,6),c(Rg[0],.72,-.4)]+Rg+[c(Rg[-1],.03,.02)],False);g=np.random.default_rng(5);o=[]
    for i in range(13):
        a=i/13*6.283;l=g.uniform(6,15);q=lambda r,b,x:(x,8.4+r*np.cos(b),r*np.sin(b));o.append(H_([q(r,b,x) for r in(6.2,8.3) for b in(a-.24,a+.24) for x in(-9,-11)]+[q(7.6,a+g.uniform(-.1,.1),-10-l)]))
    kn=[H_([(4+(3.6-k)*np.cos(a),12.4+k*.5+(3.2-k)*np.sin(a)*.6,6.4+(3.2-k)*np.sin(a)*.4+k*.9) for a in np.arange(9)*.7 for k in(-1,1.6)]),stick((12,14,-2),(19,24,-7),3.2,2.2,8)]
    return [(MANY([M]+kn),'RokBarkCut'),(MANY(o),'RokRingCut')]
def gully(x,z): # eroded ground: ledges at the back, channels running to the front
    r=max(abs(x),abs(z));e=min(1,max(0,(r-.60)/.34));b=min(1,max(0,(-z-.52)/.10));return 1.1+5.6*b*(.8+.2*np.sin(x*9))+2.4*e*(1-b)*(abs(x)>.6)*(.6+.5*np.sin(z*5+x*3))+.35*np.sin(x*16+2*np.sin(z*3))*(1-e)
def parts6():
    o=[('paveA',pave(1)),('paveB',pave(5)),('paveC',pave(9)),('plast',plast()),('thatch',thatch()),('basket',basket()),('heap',heap()),('must',must()),('wheat',wheat()),('sheaf',sheaf()),('hay',hay()),('grapes',grapes()),('fig',fig()),('ball',ball()),('broad',broad()),('plume',plume()),('cypress',cypress()),('greens',greens())]
    o+=[('bell',bell()),('stud',stud()),('pulley',pulley()),('boulder',boulder()),('logR',logR()),('stump',stump()),('crackpot',bigpot(True)),('bigpot',bigpot()),('lidpot',lidpot()),('smallpot',smallpot()),('sherd',shard2())]
    o+=[('slingB',slingB()),('waterskin',waterskin()),('bread',bread()+grips()),('flask',flask()),('scroll',scroll()),('key',key()),('ring',ring()),('pouch',pouch()),('milestone',milestone()),('oven',oven()),('sheep',sheep()),('lamb',sheep(True)),('curl',curl()),('hoof',hoof()),('splog',splog()),('gully',field(48,48,gully,'RokDirtCut',22,20))]
    return o
if __name__=='__main__': print(len(parts6()));build(parts6(),'wholeVillage')
