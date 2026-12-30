# The room kit: Saul's house at Gibeah, from Jorge's sheet. Wall panels, beams and furniture that every room of the house can share. Millimetres in figure size (David stands 43).
from land import *
W2=23.
def course(y0,y1,z0,z1,g,x0=-W2,x1=W2,lo=8,hi=13,t='WallStCut'): # a row of cut stones
    o=[];x=x0
    while x<x1-.1:
        w=g.uniform(lo,hi);w=x1-x if x1-x-w<4.5 else w;o.append((UN(bx(x+.1,x+w-.1,y0,y1-.12,z0+g.uniform(-.2,.3),z1+g.uniform(-.3,.5),.7,.2,g)),t));x+=w
    return o
def beam(y0,y1,z0,z1,g,t='BeamCut'): return (UN(bx(-W2,W2,y0,y1,z0,z1,.6)),t)
def cap_(x,y0,y1,z0,z1): return (UN(bx(x-2.7,x+2.7,y0,y1,z0,z1,.8)),'BeamCut')
def wallP(seed,win=False):
    g=np.random.default_rng(seed);B=bx(-W2,W2,6,41,-2.4,2.4,.02);o=[]
    if win: B=B-bx(-2.0,2.0,21,32.5,-9,9,.02);o+=[(UN(bx(-3.4,-1.8,19.8,33.8,1.6,3.2,.3,.08,g)),'PlasterRCut'),(UN(bx(1.8,3.4,19.8,33.8,1.6,3.2,.3,.08,g)),'PlasterRCut'),(UN(bx(-3.6,3.6,32.3,34.4,1.6,3.4,.3,.08,g)),'PlasterRCut'),(UN(bx(-3.9,3.9,19.2,21.1,1.6,3.8,.3,.08,g)),'PlasterRCut')]
    return [(UN(B),'PlasterRCut')]+o+course(-.4,4.6,-3.4,3.9,g)+course(4.6,8.8,-3.2,3.5,g)+[beam(40.4,46.6,-3.8,4.2,g),cap_(-W2,39.6,47.8,-4.4,4.9)]
def lowP():
    g=np.random.default_rng(9);return [(UN(bx(-W2,W2,3.5,11.5,-2.2,2.2,.02)),'PlasterRCut')]+course(-.4,4.8,-3.0,3.2,g)+[beam(11,16,-3.4,3.4,g),cap_(-W2,10.4,17,-3.9,3.9)]
def corner():
    g=np.random.default_rng(12);o=[]
    for k in range(4): a=4.3+(.5 if k%2 else 0);o.append((UN(bx(-a,a,k*10-.4*(k==0),k*10+9.85,-a,a,1.,.3,g)),'WallStCut'))
    return o+[(UN(bx(-5.2,5.2,39.8,49,-5.2,5.2,1.)),'BeamCut')]
def curb(): return course(-.6,4.2,-2.8,2.8,np.random.default_rng(14),lo=6.5,hi=10.5)
def hang(col,seed): # woven cloth on a rod with gold ends
    g=np.random.default_rng(seed);w,h=12.5,27.;Z=lambda x:.55*np.cos(x*.55+.4);X=np.linspace(-w,w,11)
    def sheet(y0,y1,e): return U3([H_([(x,y,Z(x)+q) for x in(a-.01,b+.01) for y in(y0,y1) for q in(.42+e,-.42-e)]) for a,b in zip(X[:-1],X[1:])]).simplify(.02)
    o=[(UN(sheet(0,h,0)),col)]
    for y,d,t in((2.0,.8,'CreamCut'),(3.6,1.5,'CreamCut'),(6.0,.8,'CreamCut'),(12.2,.8,'CreamCut'),(13.8,1.4,'CreamCut'),(h-6.6,.8,'CreamCut'),(h-5.0,1.5,'CreamCut')): o.append((UN(sheet(y,y+d,.14)),t))
    o.append((UN(U3([bx(x-.42,x+.42,-2.6+g.uniform(-.3,.3),.5,Z(x)-.4,Z(x)+.4,.15) for x in np.linspace(-w+.6,w-.6,15)])),'CreamCut'))
    o.append((UN(limb(np.array([-w-2.6,h+.4,.1]),np.array([w+2.6,h+.4,.1]),.85,.85,8,2)),'KnobCut'));o+=[(flats((s*(w+3.2),h+.4,.1),(1.7,1.7,1.7),16,5),'Crown') for s in(1,-1)];return o
def chair():
    g=np.random.default_rng(16);B='BeamCut';b=lambda *a,c=.4,t=B:(UN(bx(*a,c,.1,g)),t);o=[]
    for s in(1,-1): o+=[b(s*7.2-1.3,s*7.2+1.3,0,28,-7.4,-4.9),b(s*7.2-1.3,s*7.2+1.3,0,16.4,4.4,6.9),b(s*7.2-1.5,s*7.2+1.5,15.6,18.0,-6.4,8.2),(flats((s*7.2,28.6,-6.1),(1.9,1.8,1.9),14,4),'KnobCut')]
    o+=[b(-8,8,8.4,10.6,-6.6,6.8),b(-6.6,6.6,3.4,5.0,4.9,6.3),b(-6.4,6.4,24.6,27.2,-7.0,-5.2),b(-6.4,6.4,11.6,13.6,-7.0,-5.2),(UN(bx(-5.6,5.6,12.4,25.4,-6.4,-5.0,.3)),'HangRCut'),(UN(bx(-6.4,6.4,10.4,11.8,-5.0,6.2,.5)),'HangRCut')]
    for x in(-3.6,3.6): o+=[(UN(bx(x-.5,x+.5,12.5,25.3,-5.2,-4.8,.1)),'CreamCut'),(UN(bx(x-.5,x+.5,11.5,12.0,-4.9,6.1,.1)),'CreamCut')]
    return o
def spearP():
    o=[(UN(limb(np.array([0,0,0]),np.array([0,40,0]),.95,.8,8,3)),'BeamCut'),(UN(limb(np.array([0,38.5,0]),np.array([0,41.5,0]),1.35,1.1,8,2)),'Crown')]
    P=lambda y,w,d:np.array([(w,y,0),(0,y,d),(-w,y,0),(0,y,-d)]);o.append((UN(loft([P(41,.8,.7),P(43.4,2.3,.8),P(46,1.7,.6),P(51,.08,.06)],False)),'Crown'));return o
def lyre(): # David's harp (kinnor) on its low stand
    o=[(UN(bx(-7.4,7.4,4.6,7.0,-3.0,3.0,.5)),'BeamCut')]
    for s in(1,-1): o.append((UN(H_([(s*x,y,z) for x,y,z in((9.6,0,-4.2),(9.6,0,4.2),(6.4,0,-4.2),(6.4,0,4.2),(9.6,1.6,-4.2),(9.6,1.6,4.2),(6.8,5.2,-2.6),(6.8,5.2,2.6),(4.2,5.2,-2.6),(4.2,5.2,2.6))])),'BeamCut'))
    A=[(0,8.6),(5.2,9.4),(9.6,13.4),(10.9,19),(9.5,25),(9.7,30),(12.2,34.6)];C=CubicSpline(np.linspace(0,1,7),np.array(A,float))
    for s in(1,-1):
        R=[]
        for q in np.linspace(0,1,22):
            c=C(q);d=C(q,1);d/=np.linalg.norm(d);n=np.array([-d[1],d[0]]);w=np.interp(q,[0,.3,.7,1],[2.5,2.1,1.5,1.3]);z=np.interp(q,[0,.3,1],[2.6,2.2,1.4]);R.append(np.array([(s*(c[0]+n[0]*a),c[1]+n[1]*a,b) for a,b in((w,z*.6),(w*.6,z),(-w*.6,z),(-w,z*.6),(-w,-z*.6),(-w*.6,-z),(w*.6,-z),(w,-z*.6))]))
        o.append((UN(loft(R,False)),'LyreCut'));o.append((flats((s*12.7,35.4,0),(2.0,2.0,1.9),16,6),'Crown'))
    o.append((UN(H_([(s*x,y,z) for s in(1,-1) for x,y in((7.6,9.6),(8.6,12.6),(7.8,14.6),(4,8.6)) for z in(-2.0,2.9)])),'Crown'))
    for x in(-5,0,5): o.append((flats((x,11.8,2.9),(.95,.95,.7),12,3),'KnobCut'))
    o.append((UN(limb(np.array([-12.6,31.4,.6]),np.array([12.6,31.4,.6]),1.15,1.15,8,2)),'Crown'))
    for i in range(7): x=(i-3)*1.55;o.append((UN(limb(np.array([x,13.8,2.0]),np.array([x*1.45,31.4,1.6]),.30,.30,5,2)),'StringCut'));o.append((flats((x*1.45,32.6,.7),(.62,.8,.62),10,i),'KnobCut'))
    return o
def rugP():
    L,D=24.,14.5;o=[(UN(bx(-L,L,.0,.75,-D,D,.12)),'HangRCut')];st=lambda x0,x1,t,e:(UN(bx(x0,x1,.05,.80+e,-D-.04,D+.04,.05)),t)
    for s in(1,-1):
        for a,b,t in((15.4,16.2,'CreamCut'),(16.9,19.7,'HangBCut'),(20.4,21.2,'CreamCut'),(22.0,22.7,'KnobCut')): o.append(st(*sorted((s*a,s*b)),t,.10))
        o.append((UN(U3([bx(*sorted((s*(L-.3),s*(L+2.4))),.0,.45,z-.42,z+.42,.1) for z in np.linspace(-D+.6,D-.6,16)])),'CreamCut'))
    for z in(-D+2.0,D-2.0): o.append((UN(bx(-14.2,14.2,.05,.88,z-.45,z+.45,.05)),'CreamCut'))
    return o
def column():
    g=np.random.default_rng(18);R=lambda y,r,k=12:np.array([(r*np.sin(a),y,r*np.cos(a)) for a in np.arange(k)/k*2*np.pi]);o=[(UN(bx(-7,7,-.4,8.4,-7,7,1.3,.3,g)),'WallStCut')]
    o.append((UN(loft([R(8,5.4),R(9.6,5.0),R(24,4.5),R(38.4,4.2)],False)),'BeamCut'));o.append((UN(loft([R(37.6,4.4),R(38.6,5.6),R(40.2,5.6),R(41,4.9),R(42,6.3),R(43.6,6.3)],False)),'BeamCut'));o.append((UN(bx(-7,7,43.4,49,-7,7,1.0,.15,g)),'BeamCut'));return o
def parts2(): return [('wall',wallP(5)),('wallN',wallP(6,True)),('low',lowP()),('corner',corner()),('curb',curb()),('hangB',hang('HangBCut',1)),('hangR',hang('HangRCut',2)),('chair',chair()),('spear',spearP()),('lyre',lyre()),('rug',rugP()),('column',column())]
if __name__=='__main__': build(parts2(),'wholeRoom')
