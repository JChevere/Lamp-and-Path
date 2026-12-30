# The bricks of Saul's palace: a few stones, beams, planks and painted pieces. try/palacekit.js stacks them into every wall, stair, gate and bridge. Millimetres; centred on their own middle.
from land import *
G=np.random.default_rng(77)
def b3(w,h,d,c,t,j=0.): return [(UN(bx(-w/2,w/2,-h/2,h/2,-d/2,d/2,c,j,G)),t)]
def prism(P,z0,z1,t,c=.0): return (UN(H_([(x,y,z) for x,y in P for z in(z0,z1)])),t)
R=lambda y,r,k=14,ph=0:np.array([(r*np.sin(a),y,r*np.cos(a)) for a in (np.arange(k)+ph)/k*2*np.pi])
def ring(P,w,z0,z1,t): # a raised diamond outline
    a=np.array(P,float);q=a*w;o=[H_([(*a[i],z) for i in(k,(k+1)%len(a)) for z in(z0,z1)]+[(*q[i],z) for i in(k,(k+1)%len(a)) for z in(z0,z1)]) for k in range(len(a))];return (UN(U3(o)),t)
D4=lambda w,h:[(w,0),(0,h),(-w,0),(0,-h)]
def flat(P,y0,y1,t): return (UN(H_([(x,y,z) for x,z in P for y in(y0,y1)])),t)
def disc(r0,r1,y0,y1,t,k=36): return (UN(U3([H_([(r*np.sin(a),y,r*np.cos(a)) for a in(i/k*2*np.pi,(i+1)/k*2*np.pi) for r in(max(r0,.01),r1) for y in(y0,y1)]) for i in range(k)])),t)
# beam, rail and log lie along x and deck along z in the game, but stand upright here, so that the grain runs their length
def petals(n,r0,r1,w,y1,t,ph=0.):
    o=[]
    for i in range(n):
        a=(i+ph)/n*2*np.pi;d=np.array([np.sin(a),np.cos(a)]);e=np.array([d[1],-d[0]]);o.append(flat([d*r0-e*w*.25,d*r0+e*w*.25,d*(r0+(r1-r0)*.55)+e*w,d*(r0+(r1-r0)*.55)-e*w,d*(r0+(r1-r0)*.85)+e*w*.62,d*(r0+(r1-r0)*.85)-e*w*.62,d*r1],0,y1,t))
    return o
def medal(): return [disc(0,11.2,0,.5,'RokRedCut'),disc(11.2,12.4,0,.7,'RokCreamCut'),disc(8.9,9.6,0,.62,'RokGoldCut'),disc(0,2.0,0,1.0,'RokGoldCut',12)]+petals(8,2.4,8.2,1.75,.85,'RokGoldCut')
def mosaic():
    o=[disc(0,10.4,0,.5,'RokBlackCut'),disc(10.4,11.4,0,.7,'RokCreamCut'),disc(11.4,17.2,0,.5,'RokGoldCut'),disc(17.2,18.2,0,.7,'RokCreamCut'),disc(18.2,20.4,0,.62,'RokBlackCut'),disc(0,2.2,0,1.0,'RokGoldCut',12)]+petals(8,2.5,9.6,2.0,.85,'RokCreamCut')
    for i in range(12): a=i/12*2*np.pi;d=np.array([np.sin(a),np.cos(a)])*14.3;o.append(flat([d+np.array(v)*1.75 for v in((1,0),(0,1),(-1,0),(0,-1))],0,.8,'RokRedCut'))
    return o
def palmette(): return [prism([(-.45,-4),(.45,-4),(.45,1),(-.45,1)],0,.5,'RokCreamCut')]+[(UN(H_([(x,y,z) for x,y in Q for z in(0,.55)])),'RokCreamCut') for Q in [[(np.cos(a)*r+np.cos(a+1.57)*w,np.sin(a)*r-1.6+np.sin(a+1.57)*w) for r,w in((.8,0),(3.2,.95),(3.2,-.95),(5.6,0))] for a in(1.571,.98,2.16,.42,2.72)]]
def rope(): # six millimetres of three-strand rope; the ends meet, so it can be laid end to end
    L=[]
    for i in range(9): y=-3+6*i/8;L.append(np.array([((1.0+.22*np.cos(3*a-2*np.pi*i/8))*np.sin(a),y,(1.0+.22*np.cos(3*a-2*np.pi*i/8))*np.cos(a)) for a in np.arange(12)/12*2*np.pi]))
    return [(UN(loft(L,False)),'PalRopeCut')]
def lathe(P,t,k=14): return [(UN(loft([R(y,r,k) for y,r in P],False)),t)]
def hill(L,seed): # a layered crag
    o=[]
    for i,(x,y,z,w,h,d,a) in enumerate(L):
        g=np.random.default_rng(seed*31+i);P=[]
        for sy,k in((-1,1.),(-.35,1.08),(.4,.95),(1,.66)):
            for q in range(7): b=(q+g.uniform(-.25,.25))/7*2*np.pi+a;s=k*g.uniform(.86,1.12);P.append((x+np.cos(b)*w*s*.5+sy*h*.12,y+sy*h*.5+g.uniform(-.5,.5),z+np.sin(b)*d*s*.5))
        o.append(H_(P))
    return [(UN(U3(o).simplify(.05)),'RokHillCut')]
def parts3():
    o=[(f'st{i}',b3(w,6,8,.75,'RokStoneCut',.32)) for i,w in enumerate((7,8.5,10,11.5,13.5,16))]
    o+=[(f'pv{i}',b3(w,2.2,d,.42,'RokPaveCut',.14)) for i,(w,d) in enumerate(((8,8),(11,8),(14,8),(9.5,7),(12.5,9)))]
    o+=[('core',b3(20,6,8,.05,'RokJointCut')),('red',b3(20,6,8,.05,'RokRedCut')),('cream',b3(20,1.3,8,.12,'RokCreamCut')),('gold',b3(20,1.3,8,.12,'RokGoldCut')),('black',b3(20,6,8,.05,'RokBlackCut'))]
    o+=[('beam',b3(6.5,46,9,.6,'PalWoodCut',.12)),('strap',b3(5.6,8,10,.8,'PalWoodCut',.1)),('post',b3(6,40,6,.6,'PalWoodCut',.1)),('board',b3(5,30,1.8,.28,'PalPlankCut',.1)),('deck',b3(5,34,1.8,.28,'PalPlankCut',.1)),('rail',b3(2.4,34,2.4,.4,'PalWoodCut',.08)),('pale',b3(2.4,16,2.4,.35,'PalWoodCut',.08)),('log',lathe([(-17,2.0),(-16.6,2.4),(16.6,2.4),(17,2.0)],'PalPlankCut',9))]
    o+=[('dia',[ring(D4(2.7,3.7),.56,-.3,.55,'RokGoldCut')]),('loz',[prism(D4(1.5,1.9),-.3,.45,'RokRedCut')]),('palmette',palmette()),('medal',medal()),('mosaic',mosaic())]
    o+=[('shaft',lathe([(-15,5.0),(-5,4.75),(5,4.5),(15,4.2)],'RokStoneCut')),('capital',lathe([(-4,4.2),(-3.4,5.2),(-2,5.2),(-1.4,4.5),(-.4,4.6),(.4,5.9),(2,6.2),(3.4,6.2),(4,5.7)],'RokStoneCut')),('foot',lathe([(-2.6,6.6),(-2,7.0),(-.4,7.0),(.3,6.1),(1.2,6.1),(1.8,5.4),(2.6,5.0)],'RokStoneCut')),('drum',lathe([(-4,9.4),(-3.6,10),(3.6,10),(4,9.4)],'RokStoneCut',20)),('wheel',lathe([(-1.6,7.4),(-1.2,8),(-.5,8),(-.3,7),(.3,7),(.5,8),(1.2,8),(1.6,7.4)],'PalWoodCut',20)),('peg',lathe([(-1,3),(.6,3),(1,2.6)],'PalWoodCut',12))]
    o+=[('rope',rope()),('knot',[(flats((0,0,0),(2.0,2.2,2.0),18,8),'PalRopeCut')]),('iron',b3(2,6,1.2,.25,'DarkCut'))]
    o+=[('hillA',hill([(0,8,0,24,16,18,.2),(5,17,-1,17,9,13,1.),(-7,5,5,14,10,11,2.)],1)),('hillB',hill([(0,6,0,20,12,16,.6),(4,3,6,12,7,9,.1)],2)),('hillC',hill([(0,4,0,13,8,11,.4)],3)),('rubble',hill([(0,1.7,0,5.5,3.4,4.6,.3)],4))]
    return o
if __name__=='__main__': print(len(parts3()));build(parts3(),'wholePalace')
