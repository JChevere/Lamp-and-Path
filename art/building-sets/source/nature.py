# The bricks of the Judean hills: cut rock, fieldstones, grass, bushes, flowers, old timber, thorn and goat-hair cloth. try/hillset.js builds pieces 73-90 from them. Millimetres.
from palace import *
def crag_(w,h,d,seed,cuts=17,deep=.24,t='RokCragCut'): # a block of rock broken along flat faces
    g=np.random.default_rng(seed);M=m3.Manifold.cube((w,h,d),True);s=np.array([w,h,d])/2
    for i in range(cuts):
        n=g.normal(size=3);n[1]*=.75
        if i<8: n=np.array([(-1)**(i&1),(-1)**(i>>1&1),(-1)**(i>>2&1)])*g.uniform(.55,1.2,3)
        n/=np.linalg.norm(n);r=(np.abs(n)*s).sum();M=M.trim_by_plane(tuple(-n),-r*(1-deep*g.uniform(.35,1.)))
    b=M.bounding_box();k=[(b[i+3]-b[i]) for i in range(3)];c=[(b[i+3]+b[i])/2 for i in range(3)];return [(UN(M.translate(tuple(-x for x in c)).scale(tuple(a/b_ for a,b_ in zip((w,h,d),k)))),t)]
def blades(n,r,h,seed,w=.5,lean=.7,t='RokGrassCut'):
    g=np.random.default_rng(seed);o=[]
    for i in range(n):
        a=g.uniform(0,6.283);q=r*g.uniform(0,.75)**.6;b=np.array([q*np.cos(a),0,q*np.sin(a)]);L=h*g.uniform(.6,1.1);e=np.array([np.cos(a),0,np.sin(a)])*lean*L*g.uniform(.2,1.)*(.35+q/r);s=np.array([-np.sin(a),0,np.cos(a)])*w;m=b+e*.4+[0,L*.6,0]
        o.append(H_([b-s,b+s,b+[np.cos(a)*w,0,np.sin(a)*w],m-s*.8,m+s*.8,b+e+[0,L,0]]))
    return [(UN(U3(o)),t)]
def sprigs(n,R,seed):
    g=np.random.default_rng(seed);o=[flats((0,R*.42,0),(R*.62,R*.5,R*.62),24,seed)]
    for i in range(n):
        y=(i+.5)/n;a=i*2.4+g.uniform(-.3,.3);e=np.arccos(1-y*1.05);d=np.array([np.sin(e)*np.cos(a),max(.12,np.cos(e)),np.sin(e)*np.sin(a)]);d/=np.linalg.norm(d);c=d*R*.62*[1,.95,1]+[0,R*.22,0];u=np.cross(d,[0,1,.01]);u/=np.linalg.norm(u);v=np.cross(d,u);L=R*g.uniform(.34,.5);w=R*.15
        o.append(H_([c-d*L*.25,c+u*w+d*L*.35,c-u*w+d*L*.35,c+v*w*.7+d*L*.35,c-v*w*.7+d*L*.35,c+d*L]))
    return [(UN(U3(o)),'RokBushCut')]
def stick(a,b,ra,rb,k=4):
    a,b=np.array(a,float),np.array(b,float);d=b-a;d/=np.linalg.norm(d);u=np.cross(d,[.13,.2,1.]);u/=np.linalg.norm(u);v=np.cross(d,u);return H_([p+r*(np.cos(q)*u+np.sin(q)*v) for p,r in((a,ra),(b,rb)) for q in np.arange(k)/k*2*np.pi])
def twigs(n,R,seed):
    g=np.random.default_rng(seed);o=[]
    for i in range(n):
        a=i/n*6.283+g.uniform(-.3,.3);l=g.uniform(.2,.75);p=np.array([np.cos(a)*l,1.,np.sin(a)*l]);q=p*R*.55;o.append(stick((0,-.5,0),q,.42,.28,3))
        for s in(-1,1): e=q+np.array([np.cos(a+s*.9)*.35+p[0]*.3,g.uniform(.35,.6),np.sin(a+s*.9)*.35+p[2]*.3])*R*.75;o.append(stick(q,e,.28,.1,3));f=q+(e-q)*.5;o.append(stick(f,f+np.array([np.cos(a-s*1.4)*.2,.28,np.sin(a-s*1.4)*.2])*R*.7,.2,.07,3))
    return [(UN(U3(o)),'PalThornCut')]
def blooms(col,seed,n=5,spike=False):
    g=np.random.default_rng(seed);o=[];c=[];st=[]
    for i in range(n):
        a=i/n*6.283+g.uniform(-.4,.4);r=g.uniform(1.0,3.4) if i else 0;p=np.array([np.cos(a)*r,g.uniform(3.0,4.6)+(1.5 if spike else 0),np.sin(a)*r]);st.append(stick((p[0]*.6,0,p[2]*.6),p,.22,.18,3))
        if spike:
            for j in range(4): y=p[1]-1.6+j*1.15;w=.85-.16*j;o.append(H_([(p[0]+w*np.cos(q),y,p[2]+w*np.sin(q)) for q in np.arange(5)*1.257+j]+[(p[0],y+1.0,p[2]),(p[0],y-.5,p[2])]))
        else:
            for j in range(5): q=j*1.257+i;d=np.array([np.cos(q),.18,np.sin(q)]);e=np.array([-d[2],0,d[0]]);o.append(H_([p,p+d*.8+e*.55,p+d*.8-e*.55,p+d*1.45,p+d*.8+[0,.3,0],p-[0,.25,0]]))
            c.append(H_([p+[.42*np.cos(q),.2,.42*np.sin(q)] for q in np.arange(5)*1.257]+[p+[0,.62,0]]))
    L=[(UN(U3(o)),col),(UN(U3(st)),'RokGrassCut')]
    return L+([(UN(U3(c)),'RokYellowCut' if col!='RokYellowCut' else 'PalFleeceCut')] if c else [])
def patch(r,seed,y0,y1,t,k=13):
    g=np.random.default_rng(seed);a=np.sort(np.arange(k)/k*6.283+g.uniform(-.15,.15,k));q=r*g.uniform(.80,1.0,k);P=[(q[i]*np.cos(a[i]),q[i]*np.sin(a[i])) for i in range(k)];C=m3.CrossSection([P]);M=m3.Manifold.extrude(C,y1-y0).rotate((-90,0,0)).translate((0,y0,0));top=m3.Manifold.extrude(C.scale((.82,.82)),.4).rotate((-90,0,0)).translate((0,y1,0));return [(UN(M+top),t)]
def cobbles(seed): # a square of stream bed
    g=np.random.default_rng(seed);o=[]
    for i in range(5):
        for j in range(5): x,z=(i-2)*4+g.uniform(-.7,.7),(j-2)*4+g.uniform(-.7,.7);r=g.uniform(1.5,2.3);o.append(H_([(x+r*np.cos(q)*s,y,z+r*.85*np.sin(q)*s) for q in np.arange(6)*1.047+i for s,y in((1,-.4),(1,.15),(.62,.7))]))
    return [(UN(U3(o)),'RokFieldCut')]
def briar(seed): # 40 long, standing up for the grain; lies along x in the game
    g=np.random.default_rng(seed);t=np.linspace(-20,20,11);ph=g.uniform(0,6);P=[np.array([1.5*np.sin(x*.33+ph)+.5*np.sin(x*.8),x,1.1*np.cos(x*.27+ph)]) for x in t];o=[stick(P[i],P[i+1]+(P[i+1]-P[i])*.03,.72-.02*i,.70-.02*i,5) for i in range(10)]
    for i in range(9): p=P[1+i];a=g.uniform(0,6.283);o.append(stick(p,p+np.array([np.cos(a)*2.3,g.uniform(.4,1.4),np.sin(a)*2.3]),.34,.04,3))
    return [(UN(U3(o)),'PalThornCut')]
def reeds():
    return blades(15,2.6,17,5,.45,.28)
def trough(): 
    M=bx(-34,34,0,19,-13,13,2.0,.5,G)-bx(-28.5,28.5,7,24,-7.5,7.5,1.5,.3,G);return [(UN(M),'RokCragCut')]
def parts4():
    o=[('crA',crag_(24,24,22,1)),('crB',crag_(20,34,20,2)),('crC',crag_(30,16,24,3)),('crD',crag_(16,16,16,4,14)),('crE',crag_(26,9,22,8,14,.17)),('crF',crag_(22,30,24,6)),('crG',crag_(38,44,32,7,20,.30))]
    o+=[(f'fs{i}',crag_(w,h,d,20+i,15,.26,'RokFieldCut')) for i,(w,h,d) in enumerate(((9,5.5,7),(7,5,7),(11,6,8),(6,4.4,6)))]
    o+=[(f'sb{i}',b3(w,6,9,1.0,'RokCragCut',.65)) for i,w in enumerate((9,13,18))]
    o+=[('disc',lathe([(-3,8.2),(-2.2,9.2),(1.6,9.3),(2.6,8.7),(3,7.7)],'RokCragCut',13)),('peb',cobbles(3)),('dirt',patch(10,5,-.6,.3,'RokDirtCut')),('dirt2',patch(10,6,-.6,.3,'RokDirtCut',11)),('sward',patch(10,7,-.6,.6,'RokGrassCut',17)),('sward2',patch(10,8,-.6,.6,'RokGrassCut',15)),('turf',b3(20,2,20,.3,'RokGrassCut')),('soil',b3(20,2,20,.3,'RokDirtCut'))]
    o+=[('tuft',blades(20,3.2,5.2,1)),('tuft2',blades(16,2.6,4.2,2)),('reed',reeds()),('bush',sprigs(44,7,3)),('bush2',sprigs(34,5.4,4)),('twig',twigs(9,7,5)),('twig2',twigs(7,5.5,6)),('fwW',blooms('RokWhiteCut',1)),('fwY',blooms('RokYellowCut',2,6)),('fwP',blooms('RokVioletCut',3,5,True))]
    o+=[('opost',lathe([(-20,2.7),(-19.4,3.1),(-7,3.0),(6,2.8),(19.5,2.9),(20,2.5)],'PalOldCut',9)),('oplank',b3(5,30,1.8,.3,'PalOldCut',.16)),('orail',b3(2.8,34,2.6,.45,'PalOldCut',.12)),('obeam',b3(5,34,5,.6,'PalOldCut',.14)),('briar',briar(1)),('briar2',briar(2)),('goat',b3(20,20,1.2,.2,'PalGoatCut')),('fleece',b3(2.2,20,1.5,.2,'PalFleeceCut')),('trough',trough())]
    o+=[('fringe',[(UN(U3([stick((x,.4,0),(x+.3*((i%3)-1),-3.2-.5*(i%2),.2*((i%2)*2-1)),.62,.3,4) for i,x in enumerate(np.arange(-9.4,9.5,1.45))])),'PalFleeceCut')])]
    return o
if __name__=='__main__': print(len(parts4()));build(parts4(),'wholeNature')
