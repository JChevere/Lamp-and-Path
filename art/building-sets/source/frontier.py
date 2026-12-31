# The fifth box of bricks: animals, cave shells of layered rock, a commander's tent, arms, for MB-18 to MB-22. Millimetres. Animals face +x.
import village
from village import *
_M=lambda m:m if isinstance(m,trimesh.Trimesh) else UN(m)
MANY=lambda o:trimesh.util.concatenate([_M(m) for m in o])
def sph(p,r,n=24,seed=0): return fib(n,seed,.05)*np.array(r if hasattr(r,'__len__') else (r,r,r))+np.array(p,float)
def chain(L,n=24): S=[sph(q[:3],q[3],n,i) for i,q in enumerate(L)];return [H_(np.r_[a,b]) for a,b in zip(S,S[1:])]
def legs(F,B,z,t,r,ft): # front and hind legs: x of each, height where they start
    o=[];h=[]
    for s in(-1,1):
        for x0,k,f in((F,(0,.4,.2),0),(B,(-1.2,-2.0,.2),1)):
            o+=[stick((x0,t,s*z),(x0+k[0]*r,t*.48,s*z),r*(1.75+.35*f),r*1.0,8),stick((x0+k[0]*r,t*.50,s*z),(x0+k[2],1.6,s*z),r*1.02,r*.78,7)]
            h.append(H_([(x0+k[2]+.3*r+q*np.cos(a)*1.15,y,s*z+q*np.sin(a)) for y,q in((0,r*1.12),(2.0,r*.86)) for a in np.arange(8)*.785]))
    return o,h
def ears(p,l,w,out=.9,up=.5,back=-.25): return [kite((p[0],p[1],s*p[2]),(back,up,s*out),(1,.25,0),l,w,.9) for s in(-1,1)]
def horn(P,r,s): return tube([(x,y,s*z) for x,y,z in P],list(np.linspace(r,r*.22,len(P))),'RokUmberCut',6)[0]
def goat():
    b=chain([(-8.4,17,0,(4.4,5.2,4.2)),(0,16.8,0,(5,5.4,4.6)),(8,18,0,(4.4,5.8,4.0))])+chain([(8.6,19.4,0,(3.6,4.2,3)),(13.4,27,0,2.6)])+chain([(13,27.6,0,(2.9,2.8,2.5)),(18.2,25,0,(1.7,1.7,1.5))]);l,h=legs(7.2,-8.2,2.7,15,1.35,0);b+=l+ears((11.8,28.4,2),5,1.3,1,-.05)+[H_([(16.2,24.6,1),(16.2,24.6,-1),(18.2,23.8,0),(16.4,18.6,0),(15,23.6,0)]),stick((-12,20,0),(-15.4,22.6,0),1.6,.6,6)]
    return [(UN(U3(b)),'RokBreadCut'),(MANY(h),'RokUmberCut'),(MANY([horn([(12.6,29.4,1.2),(11.8,34,1.8),(8.6,37,2.5),(4.6,36.6,3.2),(2.2,33.4,3.7)],1.35,s) for s in(-1,1)]),'RokUmberCut')]
def ewe():
    g=[H_(q*[13,7.4,8.4]+[-2,8.2,0]+ICO*2.9) for q in fib(54,3) if q[1]>-.75]+[H_(fib(40)*[13,7.6,8.6]+[-2,8.0,0])]+[H_(q*[4,4.6,4]+[10.4,14.4,0]+ICO*1.9) for q in fib(16,1)]+[H_(fib(30)*[4.8,6,4.6]+[10,14,0])]
    f=chain([(12.6,18.4,0,(3.2,3.2,2.7)),(17.8,15.6,0,(1.9,1.9,1.7))])+ears((11.8,19.2,2.4),6.2,1.7,1,-.35)+[stick((8,3.4,5.6),(15.6,1.8,6.4),2.2,1.5,8),stick((-5,3.4,8),(4,1.7,9.2),2.6,1.4,8)]
    return [(MANY(g),'RokWoolCut'),(UN(U3(f)),'RokBreadCut'),(MANY([H_(np.array(p)+q*1.7) for p in((16.6,1.7,6.5),(5,1.7,9.3)) for q in(fib(14),)]),'RokUmberCut')]
def lambl():
    g=[H_(q*[7,4,4.6]+[-1,4.8,0]+ICO*1.7) for q in fib(34,3) if q[1]>-.7]+[H_(fib(30)*[7.2,4.2,4.8]+[-1,4.6,0])]
    f=chain([(6.4,6.6,0,(2.8,2.8,2.5)),(11.2,3.4,0,(1.7,1.6,1.5))])+ears((6,7.6,2),4.4,1.3,1,-.4)+[stick((3,2,3.6),(8.6,1.3,4.6),1.6,1.1,7)];return [(MANY(g),'RokWoolCut'),(UN(U3(f)),'RokWoolCut')]
def lionl():
    b=chain([(-15,8,0,(6.6,7.6,7)),(-4,8.6,0,(7,7.6,6.6)),(7,10.6,0,(6.6,8.4,6.4))])+chain([(9,14,0,5.4),(14,20,0,(4.6,4.8,4.2))])+chain([(15.4,20.8,0,(4.0,4.2,3.8)),(20.6,18.8,0,(2.6,2.5,2.4))])
    for s in(-1,1): b+=[stick((8,5,s*5.4),(20,2.3,s*5.6),3.4,2.2,9),H_(sph((21,2.2,s*5.6),(3.2,2.2,2.7),18)),H_(sph((-14,6.4,s*6.6),(7,6,3.4),24)),stick((-12,2.6,s*8.2),(-3,2.0,s*9),2.8,2.0,8),H_(sph((-2.4,2.0,s*9),(3,1.9,2.4),16))]+[H_(sph((13.6,25,s*3.6),(1.4,1.9,1.5),12))]
    t=tube([(-20,8,0),(-25,4,2.4),(-25,1.9,8),(-19,1.8,12.6),(-13,1.9,13.4)],[1.5,1.3,1.1,1.0,.9],'RokBreadCut',7);m=[]
    for i,q in enumerate(fib(64,7)):
        if q[0]>.42 and q[1]>-.75: continue
        c=np.array([11.6,17.8,0])+q*[6.2,8.0,7.0];d=np.array([-.55,-.75,0])+q*[.5,.55,.9];d/=np.linalg.norm(d);u=np.cross(d,[.3,.2,1.]);u/=np.linalg.norm(u);v=np.cross(d,u);m.append(H_([c-d*2,c+u*2.0+d*2,c-u*2.0+d*2,c+v*1.5+d*2,c-v*1.5+d*2,c+d*7.0]))
    m.append(H_(fib(40)*[6.4,8.0,7.2]+[10.6,17.4,0]));return [(UN(U3(b)),'RokBreadCut'),t,(MANY(m+[H_(sph((-12.4,2.2,13.4),(3.2,2,2),16))]),'RokLeatherCut'),(UN(H_(sph((22.8,20,0),(1.1,1,1.3),12))),'RokUmberCut')]
def bearw():
    b=chain([(-13,18,0,(7.6,8.6,8)),(-2,18.4,0,(8.2,8.8,8.2)),(9,18.6,0,(7.4,8.8,7.6))])+chain([(12,20,0,(6,6.6,6)),(18.6,22.6,0,(5.6,5.6,5.4))]);f=[]
    for s in(-1,1):
        b+=[stick((9,16,s*4.8),(12.6,7,s*5),4.8,3.6,10),stick((12.6,8,s*5),(12.4+s*2.4,2,s*5),3.7,3.1,9),H_(sph((14.4+s*2.4,2.3,s*5),(4,2.5,3.2),20)),stick((-13,16,s*4.8),(-15,7.6,s*5),5.4,3.6,10),stick((-15,8,s*5),(-14-s*2,2,s*5),3.7,3.1,9),H_(sph((-12.2-s*2,2.2,s*5),(3.9,2.4,3.1),20)),H_(sph((17,28,s*4.2),(1.6,2.1,2.0),14))]
        f+=[kite((17.4+s*2.4,2,s*5+z),(1,-.25,0),(0,1,0),2.4,.5,.4) for z in(-1.7,0,1.7)]
    return [(UN(U3(b)),'RokUmberCut'),(UN(U3(chain([(21,21.4,0,(3.4,3.2,3)),(26,20,0,(2.2,2.0,2.0))]))),'RokDeerCut'),(MANY(f+[H_(sph((27.6,21,0),(1.1,1,1.3),12))]),'RokAshCut')]
def fox():
    b=chain([(-4,5.6,0,(5,5.6,4.6)),(1.2,10,0,(3.8,4.8,3.6)),(3.6,14,0,(2.7,3,2.6)),(4.4,18,0,(3.0,2.8,2.8))])+chain([(5.2,18,0,(2.9,2.6,2.6)),(10.6,16.4,0,(1.2,1.1,1.1))])+[H_(sph((-4,4.4,s*3.4),(4.6,4.2,2.4),20)) for s in(-1,1)]
    e=[H_([(5.4,20,s*.7),(3.2,19.6,s*1.6),(4.2,19.2,s*3.2),(6,19.6,s*2.6),(3.8,25.4,s*2.7)]) for s in(-1,1)];l=[stick((3.6,10,s*1.9),(4.8,1.4,s*2.0),1.7,1.1,8) for s in(-1,1)]
    t=chain([(-8,3,0,2.0),(-9.6,2.8,5.4,2.7),(-5,2.9,9.2,3.0),(0,2.7,9.6,2.5)]);w=chain([(0,2.6,9.6,2.45),(5.6,1.9,9.0,.7)])+chain([(4.6,13.4,0,(2.2,2.8,2.1)),(4.4,8.4,0,(1.6,2.4,1.8))])
    return [(UN(U3(b+e+t)),'RokFoxCut'),(UN(U3(w)),'RokWoolCut'),(UN(U3(l+[H_(sph((5.8,1.1,s*2.0),(1.7,1.1,1.3),12)) for s in(-1,1)]+[H_(sph((11.4,16.7,0),(.7,.7,.7),10))])),'RokUmberCut')]
def nest():
    g=np.random.default_rng(3);o=[]
    for i in range(96):
        a=g.uniform(0,6.283);r=g.uniform(6.4,9.2);y=1.0+(r-6.0)*1.3+g.uniform(-1.2,1.4);d=a+1.57+g.uniform(-.35,.35);l=g.uniform(3.4,5.6);p=np.array([np.cos(a)*r,y,np.sin(a)*r]);q=np.array([np.cos(d)*l,g.uniform(-1,1),np.sin(d)*l]);o.append(stick(p-q,p+q,.62,.42,5))
    o.append(UN(lo_([(-1.4,4),(0,6.4),(1.4,6.6)],14)));return [(MANY(o),'RokReedCut'),(MANY([H_(fib(46)*r+p) for p,r in(((-2.6,3.4,1),(2.3,3.1,2.3)),((2.5,3.4,1.7),(2.3,3.1,2.3)),((.2,3.6,-2.8),(2.3,3.1,2.3)))]),'RokWhiteCut')]
def dove():
    b=chain([(-6,5.4,0,(2,1.6,1.8)),(0,6.8,0,(4.2,3.8,3.5)),(3.4,9,0,(2.9,3.2,2.7)),(4.6,13,0,2.2)])+[H_([(-5,5.8,1.6),(-5,5.8,-1.6),(-5,4.6,1.4),(-5,4.6,-1.4),(-13,4.0,2.6),(-13,4.0,-2.6),(-13,3.3,2.4),(-13,3.3,-2.4)])]
    w=[H_([(2.8,8.4,s*2.6),(2.2,5,s*3.2),(-1,9,s*2.6),(-2,5.0,s*4.0),(-9.6,4.8,s*2.2),(-9,3.9,s*2.5)]) for s in(-1,1)]+[H_([(-1.4-i*1.8,7.8-i*.7,s*(3.7-i*.2)),(-4.8-i*2,5.6-i*.5,s*(3.9-i*.35)),(-3-i*2,4.6-i*.1,s*(4.3-i*.35)),(-1-i*2,6,s*(4.5-i*.3))]) for i in range(3) for s in(-1,1)]
    return [(UN(U3(b+w)),'RokWhiteCut'),(MANY([H_([(6.4,13.4,.7),(6.4,13.4,-.7),(6.4,12.3,0),(9.4,12.2,0)])]+[stick((.4,3.8,s*1.4),(.8,.4,s*1.4),.5,.45,5) for s in(-1,1)]+[H_([(-.4,0,s*1.4),(3,0,s*1.4+q),(.8,.8,s*1.4)]+[(.2,0,s*1.4+.5),(.2,0,s*1.4-.5)]) for s in(-1,1) for q in(-1.2,0,1.2)]),'RokFoxCut')]
def deerb(graze,mat='RokDeerCut',k=1.0,horned=0):
    b=chain([(-10,28,0,(4.6,5.4,4.4)),(0,27.4,0,(5,5.4,4.6)),(9.4,28.6,0,(4.4,6,4.2))]);l,h=legs(8.8,-10,2.7,26,1.3,0)
    if graze: b+=chain([(11,28,0,(3.6,4.4,3)),(17,19,0,2.5),(20.4,10.4,0,2.2)])+chain([(20,10,0,(2.6,2.6,2.3)),(23.6,4,0,(1.5,1.6,1.4))])+ears((18.6,11.6,1.6),5.4,1.4,1,.35,-.2);n=(24.2,2.9,0)
    else: b+=chain([(11,30,0,(3.8,4.8,3.4)),(14.4,38,0,2.7),(16,42.6,0,2.5)])+chain([(16,43,0,(2.9,2.7,2.5)),(21.8,41.2,0,(1.7,1.6,1.5))])+ears((14.6,43.6,1.8),5.4,1.4,1,.15);n=(23.4,41.6,0)
    b.append(stick((-14,31,0),(-16.4,27.4,0),1.7,.6,6));o=[(UN(U3(b+l)),mat),(MANY(h+[H_(sph(n,(.9,.8,1),10))]),'RokUmberCut')]
    if horned==1:
        a=[]
        for s in(-1,1):
            M=[(15,45,1.4),(13.4,50,4.4),(12.6,55,8),(13.8,60,9.8)];a+=[tube([(x,y,s*z) for x,y,z in M],[1.0,.9,.75,.35],'RokBreadCut',6)[0]]
            for p,q in(((14.4,47,2.6),(18.6,50.6,4.6)),((13.2,51.6,5.6),(17.4,55,7)),((12.7,55,8),(8.8,59.4,10.4))): m=[(p[i]*.45+q[i]*.55-(i==1)*.7) for i in range(3)];a.append(tube([(x,y,s*z) for x,y,z in(p,m,q)],[.8,.65,.28],'RokBreadCut',6)[0])
        o.append((MANY(a),'RokBreadCut'))
    if horned==2: o.append((MANY([horn([(18.6,12.6,1.0),(16.4,16.4,2.4),(16.4,20.4,3.4),(18.4,24.2,2.8),(19.4,26.4,2.4)],1.05,s) for s in(-1,1)]),'RokUmberCut'))
    return o
def gazelle(): return deerb(True,'RokBreadCut',horned=2)+[(UN(U3(chain([(-8,24.6,0,(4,2.6,4.2)),(8,25,0,(3.6,2.8,3.9))]))),'RokWoolCut')]
def donkey():
    b=chain([(-11,24,0,(5.4,6.2,5.2)),(0,23,0,(6,6.4,5.6)),(10,24.4,0,(5.2,6.6,5))])+chain([(11.6,26,0,(4.4,5.4,3.8)),(17.4,34,0,(3.2,3.4,2.9))])+chain([(17.6,35.4,0,(3.5,3.4,3)),(24.6,30,0,(2.4,2.4,2.1))]);l,h=legs(9.6,-10.8,3.1,22,1.65,0)
    e=[H_([(16.4,38,s*1.0),(18.2,38,s*1.9),(16.6,37.4,s*2.8),(14.8,45,s*3.4),(16.6,44.6,s*3.9),(15,48.4,s*4.3)]) for s in(-1,1)];m=[H_([(8.6+i*1.05-1.4,29+i*1.25,.9),(8.6+i*1.05-1.4,29+i*1.25,-.9),(8.6+i*1.05+1.4,30+i*1.25,.9),(8.6+i*1.05+1.4,30+i*1.25,-.9),(6.2+i*1.05,33.8+i*1.3,0)]) for i in range(8)]
    return [(UN(U3(b+l+e)),'RokFlintCut'),(UN(H_(sph((26,29.2,0),(2.4,2.3,2.2),20))),'RokWoolCut'),(MANY(m+h+[stick((-16,26,0),(-19,17,0),.9,.8,6),H_([(-18.6,18,0),(-20.4,14.6,1.1),(-20.4,14.6,-1.1),(-18.6,14.6,0),(-19.8,9.4,0)])]),'RokAshCut')]
def snake():
    P=[];n=70
    for i in range(n): t=i/(n-1);a=t*3*6.283;r=11.5-6*t;P.append((np.cos(a)*r,2.6+6.2*t*t+2.2*t,np.sin(a)*r*.92))
    e=P[-1];P+=[(e[0]+1,e[1]+2.6,e[2]+.6),(e[0]+3.2,e[1]+5,e[2]+1),(e[0]+7,e[1]+6,e[2]+1.4)];R=[.5+2.4*min(1,i/14) for i in range(n)]+[2.4,2.1,1.9];A=[[],[]]
    for i in range(0,len(P)-1): A[(i//3)%2].append(H_(np.r_[sph(P[i],(R[i],R[i]*.92,R[i]),13),sph(P[i+1],(R[i+1],R[i+1]*.92,R[i+1]),13)]))
    h=np.array(P[-1]);H=H_(np.r_[sph(h+[1,.3,0],(2.6,1.9,2.6),18),sph(h+[6,-.2,.2],(1.2,1,1.2),12)]);return [(MANY(A[0]+[H]),'RokBreadCut'),(MANY(A[1]),'RokUmberCut'),(MANY([stick(h+[7,-.3,.2],h+[10,.2,s*1+.2],.25,.12,4) for s in(-1,1)]),'RokRedCut')]
def comb():
    o=[];b=[H_(fib(40,2,.04)*[11.4,12.4,3.6]+[0,0,-2.4])]
    for i in range(-4,5):
        for j in range(-4,5):
            x=i*2.9+(j%2)*1.45;y=j*2.5;q=(x/11)**2+(y/12)**2
            if q>.92: continue
            z=1.8*(1-q);h=lambda r,z0,z1:H_([(x+r*np.sin(a),y+r*np.cos(a),z_) for a in np.arange(6)*1.0472 for z_ in(z0,z1)]);o.append(h(1.55,-3,z+1.2)-h(1.12,z-.9,z+3))
    return [(MANY(o),'RokYellowCut'),(UN(b[0]),'RokFoxCut')]
def bee():
    o=[[],[]]
    for i in range(5): f=lambda x:3.0*np.sqrt(max(.02,1-((x+.4)/5.4)**2));x0,x1=-5+i*1.9,-5+(i+1)*1.9;o[i%2].append(H_([(x,f(x)*np.cos(a),f(x)*np.sin(a)) for x in(x0,(x0+x1)/2,x1) for a in np.arange(10)*.6283]))
    o[1].append(H_(sph((5.6,-.2,0),2.0,16)));w=[H_([(1.4,2.4,s*.8),(-.6,2.4,s*.8),(1.2,2.8,s*1.0),(-1.6,7,s*5.8),(2.2,6.6,s*5.6),(.2,8.2,s*6.8),(.2,7.7,s*6.8)]) for s in(-1,1)];return [(MANY(o[0]),'RokYellowCut'),(MANY(o[1]),'RokAshCut'),(MANY(w),'RokWhiteCut')]
# ---- layered rock, hollowed out
def crust(w,d,h,seed,p=3.0,fl=0,n=46,lay=7.2,tw=.0,keep=.30): # an outcrop w wide, d deep, h high; every layer juts out or falls back
    g=np.random.default_rng(seed);m=int(round(h/lay));Rg=[];A=np.arange(n)/n*6.283
    for i in range(m):
        o=g.uniform(-1.9,1.2) if 0<i else .4;ph=g.uniform(0,6.28,4)
        for e in(0,1):
            y=(i+(.03 if not e else .97))*h/m;t=(i+.35*e)/m;k=(1-t**p)**(1/1.9) if not fl else 1-.03*t;k=max(k,keep);P=[]
            for a in A:
                c,s=np.cos(a),np.sin(a);q=5.0;r=(abs(c)**q+abs(s)**q)**(-1/q);j=o-e*.9+1.1*np.sin(a*5+ph[0])+.8*np.sin(a*11+ph[1])+.5*np.sin(a*17+ph[2]);X=max(1,(w/2-1.8)*k+j*(.8 if w>100 else .45));Z=max(1,(d/2-1.8)*(.88+.12*k if not fl else 1)+j*.45);P.append((X*r*c+tw*t*w*.1,y,Z*r*s))
            Rg.append(np.array(P))
    return loft([np.c_[Rg[0][:,0]*.02,Rg[0][:,1]*0-.3,Rg[0][:,2]*.02]]+Rg+[np.c_[Rg[-1][:,0]*.02,Rg[-1][:,1]+.2,Rg[-1][:,2]*.02]],False)
def bowl(S,seed=1,p=2.6,n=15): # a passage through slices [z, x, width, height]
    g=np.random.default_rng(seed);o=[];L=[]
    for z,x,w,h in S: L.append([(x+np.sign(np.cos(a))*abs(np.cos(a))**(2/p)*(w/2)+g.uniform(0,.9)*np.sign(np.cos(a)),(np.sin(a)**(2/p))*h+g.uniform(0,1.2),z) for a in np.linspace(0,np.pi,n)]+[(x-w/2,-3,z),(x+w/2,-3,z)])
    return U3([H_(a+b) for a,b in zip(L,L[1:])])
def crM1(): return [(UN(crust(142,47,94,4)-bowl([(-40,0,40,64),(-14,1,40,64),(2,-1,40,65),(14,0,42,66),(40,0,54,70)],2,3.2)),'RokCragCut')]
def crM2(): return [(UN(crust(96.6,47,88,6,p=7)-bowl([(-40,-23.4,36.2,62),(6,-23.4,36.2,62),(16,-23.4,36.4,63),(40,-23.4,37.4,65)],3,3.2)-bowl([(-40,23.4,36.2,62),(6,23.4,36.2,62),(16,23.4,36.4,63),(40,23.4,37.4,65)],4,3.2)-bowl([(-17.4,0,80,61),(4,0,80,61)],5,5)),'RokCragCut')]
def crT():
    M=crust(143.6,47,86,8,p=4.6,keep=.93);g=np.random.default_rng(4);S=[]
    for x in np.linspace(-90,90,16): S.append([(x,y+g.uniform(0,1.5)*(y>30),z*(1+.0*x)) for z,y in((-17.4,-3),(-17.4-g.uniform(0,.6),34),(-14,57),(-2,65),(10,65),(19.4,56),(19.4,-3))])
    W=[H_([(x+s*q,y,z) for x,q,y in((0,80,9),(0,80,24),(0,80,47),(0,80,56)) for s in(-1,1) for z in(12,40)])];return [(UN(M-U3([H_(a+b) for a,b in zip(S,S[1:])])-W[0]),'RokCragCut')]
def crV(): return [(UN(crust(143.6,47,98,11,p=3.6)-bowl([(-17.4,0,126,72),(-6,0,130,77),(8,0,131,79),(20,0,132,82),(40,0,140,88)],6,3.4,21)),'RokCragCut')]
def crLow():
    M=crust(143.8,47.6,71,14,fl=1)-bowl([(-17.4,0,132,60),(9,0,132,60)],7,6,17)
    for i,x in enumerate((-48,0,48)): M=M-bowl([(4,x,39,60),(16,x,39,61),(40,x,43,64)],8+i,3.4)
    return [(UN(M),'RokCragCut')]
def crArch(): return [(UN(crust(143,42,104,17,p=2.6)-bowl([(-40,2,72,78),(-10,1,62,74),(8,-1,62,74),(40,-2,74,80)],9,2.5)),'RokCragCut')]
def crPil(): 
    Rg=[];g=np.random.default_rng(5)
    for i,(y,r) in enumerate(((0,10.5),(6,9.4),(7,8.2),(16,7),(17,7.7),(26,6.0),(27,6.5),(38,5.6),(39,6.3),(48,6.6),(49,8.2),(56,9.6),(57,10.6),(62,10.8),(64,9.4))): Rg.append(np.array([((r+.6*np.sin(a*4+i)+.5*np.sin(a*9+i*2))*np.cos(a),y,(r+.6*np.sin(a*4+i)+.5*np.sin(a*9+i*2))*np.sin(a)) for a in np.arange(20)/20*6.283]))
    return [(UN(loft(CAP(Rg),False)),'RokCragCut')]
def crSlab(): # a great flat slab, 46 square
    return crag_(46,9,46,21,22,.10)
# ---- the commander's tent, 128 across
def pol(r,a,y): return (r*np.sin(a),y,r*np.cos(a))
def zz(R0,y0,h,a0,a1,n,t='RokGoldCut'): # a raised zigzag round the tent; R0(y): radius
    o=[]
    for i in range(n*2):
        A,B=a0+(a1-a0)*i/(n*2),a0+(a1-a0)*(i+1)/(n*2);u,v=(y0,y0+h) if i%2 else (y0+h,y0);o.append(H_([pol(R0(y+d)+q,a,y+d) for a,y in((A,u),(B,v)) for d in(-.9,.9) for q in(-.3,.9)]))
    return (MANY(o),t)
def band(R0,y0,y1,a0,a1,t='RokGoldCut',n=44): return (MANY([H_([pol(R0(y)+q,a,y) for a in(a0+(a1-a0)*i/n,a0+(a1-a0)*(i+1)/n) for y in(y0,y1) for q in(-.3,.8)]) for i in range(n)]),t)
def pavwall():
    R0=lambda y:64-8*y/54;g0=.34;n=52;o=[]
    f=lambda a:.9*np.sin(a*24)
    for i in range(n): a,b=g0+(6.283-2*g0)*i/n,g0+(6.283-2*g0)*(i+1)/n;o.append(H_([pol(R0(y)+f(q)+d,q,y) for q in(a,b) for y in(0,54) for d in(-1.6,0)]))
    c=[]
    for s in(-1,1):
        for j in range(4): q=lambda t,k:pol(R0(54*(1-t))+.5+k,s*(.34+.02*j-(.16*(1-t)**1.5 if t<.75 else 0)+.035*j),54*(1-t));c+=[H_([q(t0,0),q(t0,2.6),q(t1,0),q(t1,2.6),pol(R0(54*(1-t0))+1.4,s*(.36+.055*j+.05),54*(1-t0)),pol(R0(54*(1-t1))+1.4,s*(.36+.055*j+.05),54*(1-t1))]) for t0,t1 in((0,.3),(.3,.55),(.55,.75),(.75,1))]
    e=1.5;return [(MANY(o+c),'RokRedCut'),zz(lambda y:R0(y)+e-.6,13,7,.46,5.823,26),band(lambda y:R0(y)+e-.6,9.4,11,.46,5.823),band(lambda y:R0(y)+e-.6,22,23.6,.46,5.823)]+[(tube([pol(R0(22)+3.4+1.2*np.sin(u*3.14),s*(.30+.24*u),21) for u in np.linspace(0,1,5)],[1.1]*5,'x',6)[0],'RokGoldCut') for s in(-1,1)]
def pavroof():
    n=48;o=[];pr=[(52,62),(60,52),(72,34),(86,16),(98,3)]
    for i in range(n):
        a,b=6.283*i/n,6.283*(i+1)/n;f=lambda q,r:r*(1+.018*np.cos(q*12))
        o+=[H_([pol(max(.1,f(q,r)-d),q,y-d*.7) for q in(a,b) for y,r in(pr[j],pr[j+1]) for d in(0,1.6)]) for j in range(4)]
        o.append(H_([pol(62.4+d,q,y) for q,y in((a,53),(b,53),(a,44.4),(b,44.4),((a+b)/2,41.6)) for d in(-.9,.5)]))
    k=lambda y:62.6;return [(MANY(o),'RokRedCut'),zz(k,46.4,4,0,6.283,30),band(k,52,53.4,0,6.283),band(k,43.6,44.8,0,6.283)]+[(UN(lo_([(96,2.6),(98,3.6),(100,2.2),(102,1.6),(104,3.8),(107,4.4),(110,3),(113,1),(118,.15)],14)),'RokGoldCut')]
def bow(): P=[(3.4*np.sin(t*3.14)*1.0+4.6*np.sin(t*3.14)-(1.6 if t in(0,1) else 0),t*46,0) for t in np.linspace(0,1,13)];return [tube(P,[.5,.8,1.0,1.1,1.2,1.3,1.35,1.3,1.2,1.1,1.0,.8,.5],'PalOldCut',7),(UN(stick((-1.4,.6,0),(-1.4,45.4,0),.3,.3,5)),'RokLinenCut'),(tube([(7.9,19,0),(8,23,0),(7.9,27,0)],[1.8]*3,'x',8)[0],'RokLeatherCut')]
def quiver():
    g=np.random.default_rng(6);o=[];F=[]
    for i in range(7): a=i*.9;r=0 if i==0 else 2.3;x,z=r*np.cos(a),r*np.sin(a);y=32+g.uniform(-1,3);o.append(stick((x*.7,16,z*.7),(x*1.2,y,z*1.2),.45,.4,5));F+=[H_([(x*1.2,y-5,z*1.2),(x*1.2,y-.2,z*1.2),(x*1.2+1.5*np.cos(q),y-3.6,z*1.2+1.5*np.sin(q)),(x*1.2+1.4*np.cos(q),y+.4,z*1.2+1.4*np.sin(q))]+[(x*1.2+.2*np.sin(q),y-2,z*1.2-.2*np.cos(q))]) for q in(a,a+2.1,a+4.2)]
    return [(UN(lo_([(0,3.2),(1,4.0),(22,4.9),(23,4.9)],14)-lo_([(20,4.0),(24,4.2)],14)),'RokReedCut'),(MANY([lo_([(y,r+.1),(y+.5,r+.7),(y+1.8,r+.7),(y+2.3,r+.1)],14) for y,r in((2,4.0),(10,4.3),(19.6,4.8))]),'RokLeatherCut'),(MANY(o),'PalOldCut'),(MANY(F),'RokLinenCut')]
def splint(): # a post snapped off at the top, 40 high
    g=np.random.default_rng(8);o=[H_([(3.2*np.cos(a),y,3.2*np.sin(a)) for y in(0,28) for a in np.arange(9)*.698])]
    for i in range(8): a=i*.785;q=g.uniform(4,12);o.append(H_([(r*np.cos(a+d),y,r*np.sin(a+d)) for r in(.6,3.15) for d in(-.38,.38) for y in(27,29)]+[(2.3*np.cos(a),28+q,2.3*np.sin(a))]))
    return [(UN(U3(o)),'PalOldCut')]
def ringpull(): return [(UN(disk(3.0,4.3,-.7,.7,16).translate((0,-3.4,1.6))),'RokBronzeCut'),(UN(H_([(q*np.cos(a),q*np.sin(a),z) for q,z in((2.2,0),(1.4,2.2)) for a in np.arange(8)*.785])),'RokBronzeCut')]
def parts7():
    o=[('goat',goat()),('ewe',ewe()),('lambl',lambl()),('lionl',lionl()),('bearw',bearw()),('fox',fox()),('nest',nest()),('dove',dove()),('doe',deerb(True)),('stag',deerb(False,horned=1)),('gazelle',gazelle()),('donkey',donkey()),('snake',snake()),('comb',comb()),('bee',bee())]
    o+=[('crM1',crM1()),('crM2',crM2()),('crT',crT()),('crV',crV()),('crLow',crLow()),('crArch',crArch()),('crPil',crPil()),('crSlab',crSlab()),('pavwall',pavwall()),('pavroof',pavroof()),('bow',bow()),('quiver',quiver()),('splint',splint()),('ringpull',ringpull())]
    # the great pieces are carved at half size, so that they leave room for the small ones in the painted picture; the game sets them at 2
    half=lambda q:[(trimesh.Trimesh(m.vertices*.5,m.faces,process=False),t) for m,t in q]
    return [(n,half(q) if n[:2] in('cr','pa') else q) for n,q in o]
if __name__=='__main__': 
    import json;L=parts7();B={}
    for n,q in L: v=np.vstack([m.vertices for m,_ in q])*(2 if n[:2] in('cr','pa') else 1);a,b=v.min(0),v.max(0);B[n]=[round(float(x),1) for x in [*((a+b)/2),b[1]-a[1]]]
    open('/tmp/box7.json','w').write(json.dumps(B))
    print({n:sum(len(m.faces) for m,_ in q) for n,q in L});build(L,'wholeFrontier')
