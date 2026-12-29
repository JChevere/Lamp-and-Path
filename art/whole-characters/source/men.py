# David's men: the stance of the first ones (spear upright in the left hand, right hand at the belt), long robe with a teal edge, teal sash and cloak, golden cap.
# Three men, told apart by robe, beard and hair. Millimetres, y up, facing +z.
from archerw import *
import violet as VV
vq=VV.tq;VS=VV.SS
def cloak(n=40,m=89): # laid over the robe, so nothing shows through
    O=[];I=[];sm_=lambda x:x*x*(3-2*x)
    for s in np.linspace(0,1,n):
        y=24.7-22.6*s;top=sm_(min(1,s/.16));A=np.radians(54+4*top+24*sm_(np.clip((s-.40)/.5,0,1)));ga=7.7*vq(y)+.75+1.2*top;gb=6.9*vq(y)+.75+1.2*top;sw=3.4*s**1.4;fl=1.7*s**1.3;R=[];Q=[]
        for j in range(m):
            q=j/(m-1);t=np.pi-A+2*A*q;c_=np.cos(2*np.pi*4.*q);f=1.0*np.clip(s-.25,0,1)**.8*c_;e=min(j,m-1-j)/4;th=1.2*min(1,.4+.6*e);nx,nz=np.sin(t),np.cos(t);back=(1-nz)/2
            X=(ga+fl+f)*nx;Z=(gb+fl+f)*nz-sw*back;r=np.hypot(X,Z);ux,uz=X/r,Z/r;need=1/np.sqrt((ux/ga)**2+(uz/gb)**2)+th/2;r=(r+need+np.sqrt((r-need)**2+.5))/2;P=np.array([ux*r,y+.3*s**3*c_,uz*r]);N=np.array([ux,0,uz]);R.append(P+N*th/2);Q.append(P-N*th/2)
        O.append(R);I.append(Q)
    return UN(grid(O,I))
def cap_gold():
    c=-.6;pr=[(40.6,1.),(43.2,.99),(45.6,.93),(47.8,.81),(49.5,.63),(50.7,.40),(51.3,.14)];o=[(UN(lv(pr,11.0,11.5,64,c)),'Gold'),(UN(rnd(38.7,41.6,11.35,11.85,.9,64,c)),'Gold')]
    r=lambda y:np.interp(y,*zip(*pr));P=lambda t,y,e:np.array([(11.0*r(y)+e)*np.sin(t),y,c+(11.5*r(y)+e)*np.cos(t)])
    for y,h,n,off,w in((43.6,1.25,14,0,.13),(46.4,1.15,14,.5,.115),(48.7,.8,7,0,.17)): # the woven pattern: dark lozenges let into the cap
        for i in range(n):
            t=(i+off)/n*2*np.pi;Q=[(t-w,y),(t,y+h),(t+w,y),(t,y-h)];o.append((UN(H_([P(a,b,e) for a,b in Q for e in(-1.2,.12)]+[P(t+(a-t)*.7,y+(b-y)*.7,.32) for a,b in Q])),'Umber'))
    return o
BEARD=[mirh([(0,32.15,9.5),(2.0,32.35,9.5),(5.4,33.0,9.25),(7.75,34.7,7.0),(8.95,36.6,3.4),(8.95,36.8,-1.2),(0,29.8,10.9),(3.8,29.6,10.4),(6.8,29.6,8.4),(8.75,29.4,4.8),(8.4,29.4,-1.6),(3.4,24.4,9.4),(5.2,25.4,5.8),(4.2,26.2,1.5),(0,24.1,9.9)]),
 mirh([(0,32.15,9.5),(2.0,32.35,9.5),(5.4,33.0,9.25),(7.75,34.7,7.0),(8.95,36.6,3.4),(8.95,36.8,-1.2),(0,29.8,11.1),(3.2,29.5,10.5),(6.2,29.6,8.4),(8.6,30.4,4.8),(8.3,30.6,-1.6),(1.1,19.6,11.6),(0,19.2,11.9),(3.4,24.4,8.6),(4.0,26.2,1.5)]),
 mirh([(0,32.15,9.5),(2.0,32.35,9.5),(5.4,33.0,9.25),(7.75,34.7,7.0),(8.95,36.6,3.4),(8.95,36.8,-1.2),(0,29.6,11.3),(4.2,29.2,10.8),(7.2,29.0,8.6),(9.2,28.6,5.0),(8.6,28.8,-1.4),(3.9,17.6,12.0),(6.2,20.4,8.6),(5.4,22.8,3.5),(1.6,16.4,12.8),(0,16.2,13.0)])]
def headM(i):
    hr=('HairBCut','HairCut','BrowCut')[i];h=headset(False);o=[h[0],h[1]]+[(m,hr) for m,t in h[2:4]]+[(UN(BEARD[i]),hr)]
    drop=(0,1.2,-.6)[i]
    for m in fall(): m=m.copy();V=np.array(m.vertices);q=np.clip((V[:,1]-29)/6.5,0,1);V[:,1]+=q*(.215*np.maximum(-V[:,2],0)+2.6)+(1-q)*drop;m.vertices=V;o.append((m,hr))
    return o+cap_gold()
def man(i):
    WW=__import__('whole');WW.RG=np.random.default_rng(7+i);rb='Robe'+'ABC'[i];r=VV.robe();o=[(r[0][0],rb),(r[1][0],'Paint')]
    o+=[(UN(rnd(12.2,13.95,8.95,8.15,.75)),'Paint'),(UN(rnd(13.6,15.4,8.8,8.0,.75)),'Paint')];c=VS(.14,13.7,1.75);o.append((flats(tuple(c),(1.7,1.6,1.2),24,3),'Paint'))
    for d,y1,w in((-.09,5.4,1.25),(.13,7.2,1.1)):
        R=[]
        for q in np.linspace(0,1,9):
            tt=.14+d*q;p=VS(tt,13.4+(y1-13.4)*q,1.75+.25*q);nx=np.array([np.sin(tt),0,np.cos(tt)]);g=np.array([nx[2],0,-nx[0]]);ww=w*(.7+.45*q);R.append(np.array([p+g*a*ww+nx*b for a,b in((-1,-.4),(1,-.4),(1,.12),(.8,.4),(0,.22),(-.8,.4),(-1,.12))]))
        o.append((UN(loft(R,False)),'Paint'))
    ha=(12.2,17.2,7.8);hs=(-6.9,14.6,9.4)
    for a in(arm((7.4,20.9,-.2),(11.6,15.6,1.4),ha,1),arm((-7.4,20.9,-.2),(-11.4,15.6,1.8),hs,-1)): o+=[(m,rb if t=='Paint' else t) for m,t in a]
    for m,t in WW.spear(ha[0],ha[2]): m=m.copy();m.vertices=np.array(m.vertices)+[0,3.4,0];o.append((m,t))
    o+=[(cloak(),'Paint'),(UN(rnd(23.7,26.0,5.7,5.4,1.0)),'Paint'),(UN(lv([(23,1),(31,.96)],4.4,4.4,32)),'Skin')]+seat(headM(i),.76,24.0,26.9,.3);R=[]
    for m,t in o: m=m.copy();m.vertices=np.array(m.vertices)+[0,UPB,0];R.append((m,t))
    return R+dbase()
if __name__=='__main__':
    mm=lambda m:m3.Manifold(m3.Mesh(np.asarray(m.vertices,np.float32),np.asarray(m.faces,np.uint32)))
    O=pickle.load(open('helm4.pkl','rb'))
    for i in range(3):
        v=[(m,FIX.get(t,t)) for m,t in man(i)];n='wholeM%d'%i;b=np.array([m.bounds for m,_ in v]);print(n,'pieces',len(v),'tris',sum(len(m.faces) for m,_ in v),'open:',[t for m,t in v if not m.is_watertight],b[:,0].min(0).round(1),b[:,1].max(0).round(1));O[n]=[(np.asarray(m.vertices),np.asarray(m.faces),t) for m,t in v]
        if i==0:
            C=[m for m,t in v if t=='Paint' and m.bounds[0][2]<-10 and m.bounds[1][1]>24][0];c=mm(C)
            for m,t in v:
                x=(c^mm(m)).volume()
                if m is not C and x>.05: print('cloak x',t,m.bounds.round(1).tolist(),round(x,2))
    pickle.dump(O,open('helm4.pkl','wb'))
