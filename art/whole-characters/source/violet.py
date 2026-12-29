# The violet guard: the one who is always looking round. The first violet guard's stance (left hand shading his brow, right hand holding out the light), a robe wound over a pale tunic, and a turban.
# Two heads to choose from: with the face cover from Jorge's sheet, or the first guard's open face and long narrow beard. Millimetres, y up, facing +z.
from david import *
from longhair import fall
def ringband(y0,f,s,a,b,hh,th,z0=-.6,n=72,ph=0.,wob=.35): # one turn of the turban: a broad soft band with a ridge, tilted
    cs=[(-.15,-1),(.55,-.86),(.92,-.45),(1.,.05),(.86,.55),(.45,.92),(-.2,1.),(-1.,.7),(-1.,-.7)];V=[];F=[];k=len(cs)
    for i in range(n):
        t=i/n*2*np.pi;h=hh*(1+.10*np.sin(2*t+ph));yc=y0+f*np.cos(t)+s*np.sin(t)+wob*np.sin(3*t+ph)
        for e,v in cs: V.append(((a+th*e)*np.sin(t),yc+h*v,z0+(b+th*e)*np.cos(t)))
    for i in range(n):
        for j in range(k): p,q,r,u=i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k;F+=[(p,q,r),(p,r,u)]
    M=MF(V,F);return M if M.volume()>0 else MF(V,np.array(F)[:,::-1])
def turban():
    k=64;t=(np.arange(k)+.5)/k*2*np.pi;R=[]
    for q in np.r_[np.linspace(0,.9,30),.94,.97,1.]:
        r=np.interp(q,[0,.12,.45,.66,.81,.91,.97,1],[.93,1.,1.,.93,.78,.58,.36,.12])
        lo_=37.3+2.6*np.cos(t);R.append(np.c_[9.5*r*np.sin(t),lo_+(54.2-lo_)*q,-.6+10.0*r*np.cos(t)])
    o=[(UN(loft(R,False)),'Paint')]
    for (y,f,s,a,b,h,th,ph),t in(((39.9,2.3,.6,9.9,10.4,2.25,1.75,.2),'Paint'),((42.95,1.9,-.1,10.1,10.6,1.65,2.2,1.7),'Lilac'),((45.9,1.5,-.9,9.9,10.4,2.05,1.75,3.),'Paint'),((48.7,.3,.9,9.0,9.5,1.95,1.55,4.4),'Paint')): o.append((UN(ringband(y,f,s,a,b,h,th,ph=ph,wob=.2)),t))
    c=np.array([0,44.8,12.2]);o.append((UN(disc_(c,(0,.10,1),[(-.8,1.35),(.55,1.5),(.85,1.25),(1.15,.6)],9)),'AgedCut'));return o # the brooch of the first one
def veil(): # drawn over the nose, folds running from the side of the head down to the chin
    k=132;t=(np.arange(k)+.5)/k*2*np.pi;w=(t+np.pi)%(2*np.pi)-np.pi;sm_=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1));side=sm_((np.abs(w)-.42)/.5)
    top=34.5+2.3*sm_((np.abs(w)-.55)/.8);R=[]
    for q in np.linspace(0,1,36):
        y=22.0+(top-22.0)*q;h=np.interp(y,[23.6,25,28,31,33.5,35,37],[6.6,7.0,7.9,9.2,10.3,10.6,10.3]);hz=np.interp(y,[23.6,25,28,31,33.5,35,37],[6.4,7.8,9.8,11.0,11.5,11.3,10.7]);back=np.where(np.cos(t)>0,hz,h*.99)
        ridge=1.15*np.exp(-(w/.30)**2)*np.interp(y,[24,27,33,35],[.2,.9,1.25,.7]);u=np.abs(w);x=5.*u/np.pi+2.*sm_((u-1.75)/(np.pi-1.75))+(y-24)*.23*sm_((np.pi-u)/1.75)*sm_((u-.2)/.5);fold=(np.cos(2*np.pi*x)+.22*np.cos(4*np.pi*x))/1.2;fold=(.62+.10*sm_((u-1.9)/.8))*(fold-.35)*side*np.interp(q,[0,.18,.32,.9,1],[.12,.35,1,1,.45])
        r=1+(ridge+fold)/9;R.append(np.c_[h*r*np.sin(t),y,back*r*np.cos(t)-.2])
    e=R[-1];R.append(np.c_[e[:,0]*.965,e[:,1]+.30,e[:,2]*.965]);R.append(np.c_[e[:,0]*.80,e[:,1]-.2,e[:,2]*.80]);return [(UN(loft(R,False)),'Paint')]
def head_v(cover):
    h=headset(False);o=[(m,'HairBCut' if t=='HairCut' else t) for m,t in h[:4]] # face, nose and the two brows
    if cover:
        cut=lambda m:UN(MF(m.vertices,m.faces).trim_by_plane((0,1,0),34.3));return [(cut(o[0][0]),o[0][1]),(cut(o[1][0]),o[1][1])]+o[2:]+veil()+turban()
    b=mirh([(0,32.15,9.5),(2.0,32.35,9.5),(5.4,33.0,9.25),(7.75,34.7,7.0),(8.95,36.6,3.4),(8.95,36.8,-1.2),(0,29.6,11.2),(3.0,29.4,10.8),(6.0,30.2,8.6),(8.5,31.2,4.8),(8.2,31.6,-1.0),(1.0,20.6,12.6),(0,20.2,12.9),(3.2,25.0,8.0),(3.6,27.6,2.0)]);o.append((UN(b),'HairBCut'))
    return o+[(m,'HairBCut') for m in fall()]+turban()
TV=[(0,1.2),(4,1.135),(8,1.055),(10.5,.99),(12.6,.93),(14.2,.90),(16.5,.92),(19.2,.985),(20.8,.985),(22.2,.93),(23.3,.83),(24.1,.70),(24.6,.58)]
tq=lambda y:np.interp(y,*zip(*TV))
SS=lambda t,y,e:np.array([(7.7*tq(y)+e)*np.sin(t),y,(6.9*tq(y)+e)*np.cos(t)])
def robe(): # one long robe to the floor, like the first guard's: soft folds that open towards the hem
    k=144;t=(np.arange(k)+.5)/k*2*np.pi;R=[]
    def at(y,e):
        low=np.clip((13-y)/13,0,1);up=np.clip((y-14)/3,0,1)*np.clip((24.2-y)/4,0,1);c=np.cos(9*t+.5+.10*y+.35*np.sin(2*t));f=.75*low**.9*(c-.25+.18*np.cos(18*t+1.))+.40*up*np.cos(4*t+(y-10)*.42)
        return np.c_[(7.7*tq(y)+e+f)*np.sin(t),np.full(k,y),(6.9*tq(y)+e+f)*np.cos(t)]
    R=[at(1.75,.1),at(1.72,.75),at(1.85,1.0),at(2.3,1.08)]+[at(y,1.05-.2*min(1,(y-2.3)/5)) for y in np.linspace(3.2,22.6,28)]+[at(23.3,.75),at(24.2,.5)]
    E=[at(.05,.25),at(.1,.6),at(.4,.78),at(1.4,.72),at(2.2,.55),at(2.25,-.2)] # the light edge underneath, standing on the floor
    return [(UN(loft(R,False)),'Paint'),(UN(loft(E,False)),'Lilac')]
def lamp_(c): # a small clay lamp: open saucer, pinched spout, one flame (the light of David's day)
    c=np.array(c,float);k=40;t=(np.arange(k)+.5)/k*2*np.pi;sp=np.exp(-((((t+np.pi)%(2*np.pi))-np.pi)/.42)**2)
    R=[np.c_[c[0]+(r*(1+.42*sp*u))*np.sin(t)*(1-.25*sp*u),np.full(k,c[1]+y)+.35*sp*u,c[2]+(r*(1+.42*sp*u))*np.cos(t)] for y,r,u in((0,1.5,0),(.15,1.8,0),(.9,2.7,.5),(1.75,3.15,1),(2.0,3.1,1),(1.95,2.65,1),(1.25,2.2,.6),(1.15,.6,.0))]
    o=[(UN(loft(R,False)),'Clay')];o.append((UN(lv([(0,1),(.35,1.)],2.3,2.3,32).translate(tuple(c+[0,1.0,0]))),'Umber'))
    fl=lambda h,w:loft([np.array([[c[0]+w*r*np.sin(a),c[1]+2.0+h*y,c[2]+3.35+w*r*np.cos(a)-.0*y] for a in (np.arange(10)+.5)/10*2*np.pi]) for y,r in((0,.35),(.12,.8),(.3,1.),(.5,.82),(.72,.45),(.9,.16),(1.,.04))],False)
    o.append((UN(fl(4.8,1.3)),'Flame'));return o
def sash(under):
    o=[(UN(rnd(12.2,13.9,9.05,8.15,.7)),'Lilac'),(UN(rnd(13.6,15.3,8.85,7.95,.7)),'Lilac')]
    # the cross sash is one full loop, stretched over the left shoulder, front and back, down to the right hip
    A=np.array([-7.5,13.3,0]);B=np.array([6.9,24.1,0]);d=(B-A)/np.linalg.norm(B-A);n=np.array([-d[1],d[0],0]);C=(A+B)/2;zz=np.array([0,0,1.]);U=TM.util.concatenate(under);K=96;ph=np.arange(K)/K*2*np.pi;D=np.outer(np.cos(ph),d)+np.outer(np.sin(ph),zz)
    from scipy.spatial import ConvexHull
    rad=[]
    for w in(-1.5,-.75,0,.75,1.5):
        q=np.concatenate([np.asarray(TM.intersections.mesh_plane(m,n,C+n*w)).reshape(-1,3) for m in under]);q=np.c_[(q-C)@d,q[:,2]];h=q[ConvexHull(q).vertices];r=np.zeros(K)
        for i,a in enumerate(ph): # where the ray leaves the outline
            u=np.array([np.cos(a),np.sin(a)]);best=0
            for p,g in zip(h,np.roll(h,-1,0)):
                e=g-p;den=u[0]*e[1]-u[1]*e[0]
                if abs(den)>1e-9:
                    s_=(p[0]*e[1]-p[1]*e[0])/den;v_=(p[0]*u[1]-p[1]*u[0])/den
                    if s_>0 and -1e-6<=v_<=1+1e-6: best=max(best,s_)
            r[i]=best
        rad.append(np.convolve(np.r_[r[-3:],r,r[:3]],np.ones(7)/7,'valid'))
    rad=np.array(rad);V=[];F=[];pr=[(-1.5,-.7),(1.5,-.7),(1.5,.45),(1.15,.75),(0,.58),(-1.15,.75),(-1.5,.45)];k=len(pr)
    for i in range(K):
        for w,e in pr: V.append(C+n*w+D[i]*(np.interp(w,[-1.5,-.75,0,.75,1.5],rad[:,i])+e))
    for i in range(K):
        for j in range(k): p,q,r,u=i*k+j,((i+1)%K)*k+j,((i+1)%K)*k+(j+1)%k,i*k+(j+1)%k;F+=[(p,q,r),(p,r,u)]
    M=MF(V,F);M=M if M.volume()>0 else MF(V,np.array(F)[:,::-1])
    o.append((UN(M.trim_by_plane((0,1,0),13.0)),'Lilac'));c=SS(-.78,13.9,1.9);o.append((UN(flats(tuple(c),(1.75,1.55,1.2),24,3)),'Lilac'))
    for d,y1,w in((-.10,3.6,1.45),(.17,6.4,1.2)): # two hanging ends
        R=[]
        for q in np.linspace(0,1,9):
            p=SS(-.80+d*q*1.1,13.6+(y1-13.6)*q,1.9+.2*q);tt=-.80+d*q;nx=np.array([np.sin(tt),0,np.cos(tt)]);g=np.array([nx[2],0,-nx[0]]);ww=w*(.7+.45*q);R.append(np.array([p+g*a*ww+nx*b for a,b in((-1,-.4),(1,-.4),(1,.12),(.8,.4),(0,.22),(-.8,.4),(-1,.12))]))
        o.append((UN(loft(R,False)),'Lilac'))
    return o
def violet(cover=True):
    WW=__import__('whole');WW.RG=np.random.default_rng(7);o=robe()
    o+=[(UN(rnd(24.0,26.4,5.7,5.4,1.05)),'Paint'),(UN(lv([(23,1),(31,.96)],3.2 if cover else 4.4,3.2 if cover else 4.4,32)),'Skin')]
    hi=np.array([-8.6,36.3,9.6]);hl=np.array([11.6,17.4,8.0])
    a=arm((-7.4,21.2,-.2),(-13.4,27.6,3.4),hi,-1);o+=a[:2];q=m3.Manifold.sphere(1.,36).scale((3.3,1.5,2.4)).rotate((14,-22,14)).translate(tuple(hi+[.9,.35,.2]));o.append((UN(q),'Skin')) # the flat of his hand, over his brow
    LA=arm((7.4,20.9,-.2),(11.2,15.6,1.2),hl,1);print('sleeve',[(t,m.bounds.round(1).tolist()) for m,t in LA]);o+=LA;o+=lamp_(hl+[0,2.1,.3])
    o+=sash([o[0][0],LA[0][0]]);o+=seat(head_v(cover),.76,24.0,26.9,.3);R=[]
    for m,t in o: m=m.copy();m.vertices=np.array(m.vertices)+[0,UPB,0];R.append((m,t))
    return R+base()
if __name__=='__main__':
    O=pickle.load(open('helm4.pkl','rb'))
    for n,c in(('wholeV',True),('wholeW',False)):
        v=[(m,dict(Skin='SkinV',SkinCut='SkinVCut',HairCut='BrowCut',HairBCut='BrowCut').get(FIX.get(t,t),FIX.get(t,t))) for m,t in violet(c)];b=np.array([m.bounds for m,_ in v]);print(n,'pieces',len(v),'tris',sum(len(m.faces) for m,_ in v),'open:',[t for m,t in v if not m.is_watertight],b[:,0].min(0).round(1),b[:,1].max(0).round(1));O[n]=[(np.asarray(m.vertices),np.asarray(m.faces),t) for m,t in v]
    pickle.dump(O,open('helm4.pkl','wb'))
