# Goliath (1 Samuel 17:4-7): helmet of brass, coat of mail, greaves of brass, a target of brass between his shoulders, a spear like a weaver's beam with a head of iron.
# The first Goliath's stance: spear upright in his left hand, sword low in his right. Clean-shaven like his army. A fan of red feathers runs across the helmet from ear to ear.
# Built at the size of a soldier with a giant's proportions, then scaled up by S. Millimetres, y up, facing +z.
from phil import *
S=1.5
TA=[(8.0,11.0),(9,10.9),(11,10.0),(13.5,9.0),(15.5,8.7),(18,9.4),(21,10.7),(24,11.6),(26.2,11.5),(28,10.0),(29.6,7.8),(31,5.6)]
TB=[(8.0,9.4),(9,9.3),(11,8.4),(13.5,7.5),(15.5,7.3),(18,7.9),(21,8.7),(24,9.0),(26.2,8.6),(28,7.6),(29.6,6.3),(31,5.0)]
qa=lambda y:np.interp(y,*zip(*TA));qb=lambda y:np.interp(y,*zip(*TB))
G_=lambda t,y,e:np.array([(qa(y)+e)*np.sin(t),y,(qb(y)+e)*np.cos(t)])
def rg(y,e,k=88,f=0): t=(np.arange(k)+.5)/k*2*np.pi;w=f*np.cos(11*t);return np.c_[(qa(y)+e+w)*np.sin(t),np.full(k,y),(qb(y)+e+w)*np.cos(t)]
def body_():
    o=[(UN(loft([rg(y,0,f=.45*np.clip((13.5-y)/5,0,1)) for y in np.r_[np.linspace(8.0,14,9),np.linspace(15,31,17)]],False)),'Paint')]
    for i in range(11): # leather straps with bronze ends
        a=(i+.5)/11*2*np.pi;ex=np.array([np.cos(a),0,-np.sin(a)]);nn=np.array([np.sin(a),.2,np.cos(a)]);nn/=np.linalg.norm(nn);sl=lambda P:np.array([G_(a,y,0)+ex*x+nn*z for y,x,z in P]);b=.35
        sec=lambda y,w,e:sl([(y,-w,-.8),(y,w,-.8),(y,w,e-b),(y,w-b,e),(y,0,e+.12),(y,-w+b,e),(y,-w,e-b)]);o.append((UN(loft([sec(14.6,1.75,.9),sec(12.4,1.95,1.15),sec(9.6,2.1,1.25),sec(7.6,2.15,1.25)],False)),'Hide' if i%2 else 'Boot'))
        o.append((UN(loft([sec(8.5,2.2,1.5),sec(8.0,2.32,1.62),sec(6.9,2.25,1.6),sec(6.2,1.5,1.4)],False)),'Aged'))
    rows=[27.6-1.95*k for k in range(7)] # coat of mail: big rounded scales
    for k,y0 in enumerate(rows):
        n=18
        for i in range(n):
            a=(i+(k%2)/2)/n*2*np.pi;R=[]
            for f,w,e in((0,.86,.20),(.45,1.,.55),(.68,.96,.75),(.86,.70,.85),(1.,.28,.84)):
                y=y0+.6-3.1*f;h=w*np.pi/n*.97;R.append(np.array([G_(a-h,y,-.4),G_(a-h,y,e-.2),G_(a-h*.72,y,e),G_(a,y,e+.14),G_(a+h*.72,y,e),G_(a+h,y,e-.2),G_(a+h,y,-.4)]))
            o.append((UN(loft(R,False)),'Aged'))
    o.append((UN(rnd(12.9,16.1,10.1,8.75,.85,64,bul=.12)),'Hide'));c=np.array([0,14.5,8.7]);o.append((UN(disc_(c,(0,0,1),[(-.4,2.5),(.8,2.7),(1.25,2.4),(1.3,1.9),(1.05,1.7),(1.6,1.1),(1.8,.4)])),'Aged'))
    o.append((UN(rnd(28.6,31.4,7.1,6.4,1.1,56)),'Paint'));o.append((UN(lv([(28,1.06),(33,.98),(38,.95)],5.9,5.6,36)),'Skin'));return o
def bigarm(sh,el,ha):
    sh,el,ha=[np.array(p,float) for p in(sh,el,ha)];v=(ha-el)/np.linalg.norm(ha-el);bi=sh+(el-sh)*.55
    fn=lambda x,y,z:smin(smin(cap(x,y,z,sh,el,3.7,2.75),cap(x,y,z,bi,bi+(el-sh)*.12,3.65,3.4),1.2),cap(x,y,z,el,ha,2.75,2.2),1.4);A=np.array([sh,el,ha]);L=np.linalg.norm(ha-el);o=[(blob(fn,A.min(0)-5,A.max(0)+5,2200),'Skin'),(UN(ball(ha,3.05,36)),'Skin')]
    o.append((UN(limb(el+v*L*.22,el+v*L*.74,3.15,2.85,32,5)+limb(el+v*L*.20,el+v*L*.31,3.5,3.45,32,3)+limb(el+v*L*.64,el+v*L*.76,3.2,3.15,32,3)),'Aged'));return o
def pauldron(s): # three lapping bronze plates
    o=[];c=np.array([s*11.4,26.0,0])
    for dy,r,sc,cut in((-2.5,1.0,(5.3,4.9,5.7),-1.6),(-1.0,1.,(5.5,5.0,5.9),-.6),(.6,1.,(5.2,4.6,5.6),.2)):
        m=m3.Manifold.sphere(1.,64).scale(sc).trim_by_plane((0,1,0),cut-.9);m=m-m3.Manifold.sphere(1.,48).scale((sc[0]-.9,sc[1]-.9,sc[2]-.9));m=m.rotate((0,0,-s*24)).translate(tuple(c+[s*(-dy)*.45,dy,0]));o.append((UN(m),'Aged'))
    o.append((flats(tuple(c+[s*2.0,5.0,0]),(1.25,1.0,1.25),30,5),'AgedCut'));return o
def headG():
    skull=mirh([(6.6,41,7.0),(7.0,36.5,8.2),(7.3,31.0,7.9),(6.7,27.0,7.4),(5.2,24.6,8.4),(2.4,24.0,9.2),(8.4,40,2.5),(8.7,35,3.0),(8.8,29.5,2.0),(7.0,25.6,1.5),(7.9,38,-5.5),(7.4,31,-5.0),(5.0,43,-7.5),(4.8,31.5,-8.2),(4.5,45,2),(4,45,-4)])
    nose=mirh([(1.15,37.4,7.7),(1.1,36.6,9.1),(2.0,32.0,11.5),(2.7,31.2,7.8),(2.2,31.1,10.9)]);o=[(UN(skull),'SkinCut'),(UN(nose),'SkinCut')]
    for s in(1,-1): # one heavy frowning brow each, standing well out over the face
        B=np.array([(1.1,34.7),(7.0,37.5),(7.0,39.6),(1.1,37.3)]);R=[np.array([[s*x,y,z_-(.10*max(0,x-3)**1.3 if z_>8 else 0)] for x,y in(B if z_<9.4 else B.mean(0)+(B-B.mean(0))*[.95,.80])]) for z_ in(6.4,9.6,10.2)];o.append((UN(loft(R,False)),'BrowCut'))
        o.append((ear(7.9,10.6,31.8,36.8,-.6,3.0,s),'SkinCut'))
    for m in fall(): m=m.copy();V=np.array(m.vertices);q=np.clip((V[:,1]-29)/6.5,0,1);V[:,1]+=q*(.215*np.maximum(-V[:,2],0)+2.6);m.vertices=V;o.append((m,'BrowCut'))
    c=-.6;P=[(38.8,11.35),(39.1,11.75),(41.6,11.65),(41.9,11.2)] # helmet: a deep brow band, then a bronze dome hammered in two steps
    o.append((UN(lv([(38.6,.965),(39.0,1.),(41.7,.995),(42.1,.96)],11.7,12.2,64,c)),'Aged'))
    o.append((UN(lv([(41.8,1.),(43.8,.985),(46.2,.93),(48.3,.83),(50.2,.68),(51.8,.47),(52.7,.25),(53.0,.08)],11.0,11.5,64,c)),'Aged'));o.append((UN(lv([(44.6,.985),(44.9,1.015),(45.9,.985),(46.2,.945)],11.0,11.5,64,c)),'Aged'))
    for i in range(12): t=(i+.5)/12*2*np.pi;o.append((flats((11.7*np.sin(t),40.35,c+12.2*np.cos(t)),(.95,.95,.95),24,i+2),'AgedCut'))
    C=np.array([0,42.2,-1.2]);N0=11;A0=np.radians(84);arc=lambda r,a:C+np.array([r*np.sin(a),r*np.cos(a)*1.0,0]) # the fan of feathers across the top
    R=[]
    for a in np.linspace(-A0*1.02,A0*1.02,41): R.append(np.array([arc(r,a)+[0,0,z] for r,z in((9.4,-1.5),(9.4,1.5),(12.0,1.5),(12.5,1.05),(12.5,-1.05),(12.0,-1.5))]))
    o.append((UN(loft(R,False)),'Aged'))
    for i in range(N0):
        a=-A0*.93+2*A0*.93*i/(N0-1);e=np.array([np.sin(a),np.cos(a),0]);g=np.array([np.cos(a),-np.sin(a),0]);L=9.6-2.2*(a/A0)**2-(.9 if i%2 else 0);zz=np.array([0,0,1.]);R=[]
        for q,w,th in((0,1.35,.8),(.35,1.85,1.),(.66,2.1,1.),(.80,1.9,.85),(.92,1.05,.6),(1,.2,.2)): p=C+e*(11.8+L*q);R.append(np.array([p+g*x*w+zz*z*th for x,z in((-1,-.45),(0,-1.1),(1,-.45),(1,.45),(0,1.1),(-1,.45))]))
        o.append((UN(loft(R,False)),'Crest' if i%2 else 'Paint'))
    return o
def gcape(n=40,m=89): # his cape: laid over the coat of mail, never closer to it than the scales stand out, and behind the shoulder plates
    O=[];I=[];sm_=lambda x:x*x*(3-2*x)
    for s in np.linspace(0,1,n):
        y=29.7-27.1*s;top=sm_(min(1,s/.16));A=np.radians(50+3*top+30*sm_(np.clip((s-.42)/.45,0,1)));sw=7.6*s**1.5;a=(5.9+2.45*top+3.3*s)*1.24;b=(5.0+2.15*top+2.4*s)*1.26;R=[];Q=[]
        yb=np.clip(y,8,29);ga=qa(yb)+1.75*top+.35;gb=qb(yb)+1.75*top+.35
        for j in range(m):
            q=j/(m-1);t=np.pi-A+2*A*q;c_=np.cos(2*np.pi*4.*q);f=1.15*np.clip(s-.27,0,1)**.8*c_;e=min(j,m-1-j)/4;th=1.4*min(1,.4+.6*e);nx,nz=np.sin(t),np.cos(t);back=(1-nz)/2
            X=(a+f)*nx;Z=(b+f)*nz-sw*back;r=np.hypot(X,Z);ux,uz=X/r,Z/r;need=1/np.sqrt((ux/ga)**2+(uz/gb)**2)+th/2;k=.8;r=(r+need+np.sqrt((r-need)**2+k*k))/2 # smoothly the larger of the two
            P=np.array([ux*r,y+.4*s**3*c_,uz*r]);N=np.array([ux,0,uz]);R.append(P+N*th/2);Q.append(P-N*th/2)
        O.append(R);I.append(Q)
    return grid(O,I)
def goliath():
    o=body_();hs=np.array([16.8,20.6,9.4]);hw=np.array([-16.2,14.0,7.6])
    o+=bigarm((11.0,25.6,-.2),(16.2,18.4,1.8),hs)+bigarm((-11.0,25.6,-.2),(-16.4,18.2,.6),hw)+pauldron(1)+pauldron(-1)
    d=np.array([-.25,-.42,.86]);o+=kingsword(tuple(hw),tuple(d),.0190)
    x,z=hs[0],hs[2];o.append((whittle([(x,-1.6,z),(x,20,z),(x,40,z),(x,58.5,z)],lambda q:1.62-.12*q,9,24,.05),'PoleCut'));o.append((flats((x,-1.5,z),(2.1,2.1,2.1),40,6,.94),'Aged'))
    for y in(27,28.2,31,32.2,35,36.2): o.append((ringat((x,y,z),np.array([0,1.,0]),1.62,.55),'Cream'))
    P=lambda pr:UN(loft([np.array([[x+r*np.sin(t),y,z+r*np.cos(t)] for t in np.arange(28)/28*2*np.pi]) for y,r in pr],False));o.append((P([(56.6,1.8),(56.9,2.2),(60.6,2.0),(60.9,1.75)]),'Aged'))
    hd=[(60.2,1.3,1.2),(61.4,1.7,1.35),(62.8,2.9,1.5),(64.2,3.9,1.55),(65.6,4.1,1.5),(67.4,3.7,1.35),(69.8,2.6,1.05),(72.0,1.4,.7),(73.8,.2,.15)];o.append((UN(loft([np.array([[x+a*s,y,z+b*c] for s,c in((0,1),(1,0),(0,-1),(-1,0))]) for y,a,b in hd],False)),'BronzeIron'))
    m=UN(gcape());o.append((m,'Paint'))
    b=m.vertices;zz=lambda y:b[(np.abs(b[:,1]-y)<.8)&(np.abs(b[:,0])<3)][:,2].min();ys=np.linspace(15,25.6,9);zs=np.array([zz(y) for y in ys]);k=(zz(25.6)-zz(15))/10.6;f=np.array([0,k,-1.]);f/=np.linalg.norm(f);yc=20.3;zc=(zs-k*(ys-yc)).min();c=np.array([0,yc,zc])+f*.15 # the round shield lies flat on the cape
    o+=[(UN(disc_(tuple(c),f,[(-.9,5.6),(.3,6.0),(.75,5.7),(.8,5.0),(.6,4.7),(1.3,3.0),(1.5,2.6)],56)),'Aged'),(flats(tuple(c+f*1.75),(1.7,1.7,1.3),34,6),'AgedCut')]
    H=seat(headG(),.745,24.0,29.4,2.0);o+=H;R=[]
    for l in(leg(-4.3,1.7,0,(-4.6,7.0,2.3),-.22),leg(4.4,-1.4,0,(4.8,7.0,-.4),.26)):
        for i,(m,t) in enumerate(l): m=m.copy();m.vertices=np.array(m.vertices)*[1.3,1.5,1.3];R.append((m,'Aged' if i==3 else t))
        for x_,z_ in((l[3][0].bounds[:,0].mean()*1.3,l[3][0].bounds[1][2]*1.3),): R.append((flats((x_,11.0,z_-.35),(1.5,1.8,1.0),30,7),'AgedCut')) # greaves of brass, with a knee boss
    U=[]
    for m,t in o: m=m.copy();m.vertices=np.array(m.vertices)+[0,3.4,0];U.append((m,t)) # long legs
    o=R+U;Q=[]
    for m,t in o: m=m.copy();V=np.array(m.vertices)*S;V[:,1]+=UPB*1.15;m.vertices=V;Q.append((m,t))
    for m,t in dbase(): m=m.copy();m.vertices=np.array(m.vertices)*[S*1.04,1.15,S*1.04];Q.append((m,t))
    return Q
if __name__=='__main__':
    O=pickle.load(open('helm4.pkl','rb'));v=[(m,FIX.get(t,t)) for m,t in goliath()];b=np.array([m.bounds for m,_ in v]);print('pieces',len(v),'tris',sum(len(m.faces) for m,_ in v),'open:',[t for m,t in v if not m.is_watertight],b[:,0].min(0).round(1),b[:,1].max(0).round(1),'world top',(b[:,1].max(0)*.033).round(2));O['wholeGo']=[(np.asarray(m.vertices),np.asarray(m.faces),t) for m,t in v];pickle.dump(O,open('helm4.pkl','wb'))
