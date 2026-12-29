# Samuel (1 Samuel 16:13): the robed body and combed hair of the kit (robes.py), in cream, blue and violet with white hair.
# Only this is his own: the very long white beard, the staff in his right hand, and the left arm lifting the horn of oil to pour. Millimetres, y up, facing +z.
from robes import *
from scipy.interpolate import PchipInterpolator
def horn():
    P=np.array([(3.1,24.6,13.0),(5.4,25.7,13.1),(8.3,28.0,12.4),(11.0,31.4,10.6),(12.7,35.0,8.4),(13.5,38.2,6.6)]);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];C=CubicSpline(s,P);R=[];k=26;u=np.array([1.,0,0]);rf=lambda q:.62+2.45*q**1.25
    F=[]
    for q in np.linspace(0,1,24):
        d=C(q*s[-1],1);d/=np.linalg.norm(d);u=u-d*(u@d);u/=np.linalg.norm(u);w=np.cross(d,u);a=np.arange(k)/k*2*np.pi;r=rf(q)*(1+.035*np.sin(q*46));R.append(C(q*s[-1])+np.outer(r*np.cos(a),u)+np.outer(r*np.sin(a),w));F.append((C(q*s[-1]),d,u.copy(),w))
    M=loft(R,False);p,d,u,w=F[-1];a=np.arange(k)/k*2*np.pi;cup=loft([p+d*h+np.outer(r*np.cos(a),u)+np.outer(r*np.sin(a),w) for h,r in((-4.0,.9),(-1.6,2.0),(1.0,2.55))],False);o=[(UN(M-cup),'Cream'),(ringat(p-d*.35,d,3.0,.55),'Aged')]
    q=F[15];o.append((ringat(q[0],q[1],rf(15/23)+.05,.42),'Aged'));t,td=F[0][0],F[0][1];o.append((UN(limb(t-td*.5,t+td*1.3,.95,1.05,16,3)),'Aged'))
    e=t-td*.6;o.append((UN(loft([np.c_[e[0]+r*np.cos(a),np.full(k,y),e[2]+r*np.sin(a)] for y,r in((e[1]+.3,.3),(e[1]-.3,.45),(e[1]-1.2,.95),(e[1]-2.0,.9),(e[1]-2.9,.28),(e[1]-3.6,.3),(e[1]-4.4,.72),(e[1]-5.0,.62),(e[1]-5.5,.12))],False)),'Crown')) # the oil running out, two drops on one thread
    return o
LONG=[(0,32.15,9.5),(2.0,32.35,9.5),(5.4,33.0,9.25),(7.75,34.7,7.0),(8.95,36.6,3.4),(8.95,36.8,-1.2),(0,29.6,11.4),(4.3,29.2,10.9),(7.4,28.8,8.8),(9.3,28.2,5.0),(8.6,28.4,-1.4),(6.6,20.6,9.6),(5.6,21.6,4.5),(4.2,14.6,12.4),(1.3,10.6,13.2),(0,10.3,13.5),(3.6,15.8,8.2)]
def mane(): # an old prophet's hair: parted in the middle, swept off the forehead, thick wavy locks down to the shoulders
    c=-.6;k=288;t=(np.arange(k)+.5)/k*2*np.pi-np.pi;a=np.abs(t);S_=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1));N0=8
    hem=PchipInterpolator([0,.10,.30,.55,.80,.98,1.12,1.35,1.8,2.6,3.15],[42.0,41.2,40.3,39.5,37.5,34.6,30.0,25.6,23.8,22.6,22.4])(a);H0=hem.copy()
    lock=lambda ph:(np.sqrt(np.cos(ph)**2+.05)-.02)**.8 # rounded carved locks with a groove between
    hem=hem-S_((a-.9)/.4)*1.7*(lock(N0*a+1.0*np.sin(.62*24))-.5)
    Y=[51.4,51.0,49.9,48.0,45.6,43,40,36,32,28,24,20];Q=[.05,.27,.50,.70,.84,.945,1.01,1.035,1.055,1.09,1.12,1.10];top=51.4
    ys=45.6+3.4*S_((1.15-a)/.7) # where the crown ends and the falling hair begins: higher over the brow, so the rows never bunch up
    def ring(q,e):
        y=np.where(q<.42,top-(top-ys)*(q/.42)**1.8,ys+(np.minimum(hem,45.5)-ys)*(q-.42)/.58) if q<1 else np.minimum(hem,45.5);r=np.interp(y,Y[::-1],Q[::-1]);fr=1-.135*S_((1.0-a)/.55)*S_((49.5-y)/5) # close to the forehead
        x0=11.0*r*fr*np.sin(t);z0=11.6*r*fr*np.cos(t);te=a;wv=S_((51.2-y)/6)
        # Over the brow the strands follow the hairline: they leave the parting sideways and turn down past the temples. Elsewhere they fall.
        W=S_((z0+2.0)/6.5)*S_((1.5-a)/.35);dd=np.full(k,9.)
        for i in np.flatnonzero(W>0): sd=(HP[:,0]*x0[i]>=0);dd[i]=np.sqrt(((HP[sd]-[x0[i],y[i],z0[i]])**2).sum(1)).min()
        dk=7.6*np.tanh(dd/7.6);tn=np.interp(y,[33,46],[1.12,.42])+(dk-7.5*np.exp(-a/.5))/6.5;te=te*(1-W)+tn*W;run=a*11
        ph=N0*te+(1.05*np.sin(.62*y+.5*np.cos(2*a))*(.35+.65*wv))*(1-W)+W*.35*np.sin(.62*run+.30*dd);w=(.95*lock(ph)-.45)*(1+.4*W)*(np.clip(q/.2,0,1)*(1-S_((a-.5)/.3)*(1-S_((q-.06)/.34))))+(.34*np.sin(.62*y*1.0+1.2+2.2*a)*wv)*(1-W)+.12*W*np.sin(.55*run+.8)+(.16+.10*W)*np.cos(2*ph+1.)*wv
        w=w*(1-.45*W*np.exp(-dd/1.3))+1.0*np.exp(-((a-.68)/.2)**2)*S_((45-y)/4)*S_((y-34)/3) # the front edge lies down on the brow
        part=np.exp(-(x0/(.75+.35*S_((q-.5)/.5)))**2)*(z0>-7)*np.clip((y-36)/3,0,1)*1.05;tuck=np.clip((q-.88)/.12,0,1)**2*(.8-.35*S_((1.1-a)/.4));g=np.where(e<0,.25,1.)
        return np.c_[x0+(e+(w-part)*g-tuck)*np.sin(t),y-part*.45*g-3.7*S_((y-40)/11.4),c+z0+(e+(w-part)*g-tuck)*np.cos(t)]
    yh=np.minimum(H0,45.6);rh=np.interp(yh,Y[::-1],Q[::-1]);fh=1-.135*S_((1.0-a)/.55)*S_((49.5-yh)/5);sel=a<1.6;HP=np.c_[11.0*rh*fh*np.sin(t),yh,11.6*rh*fh*np.cos(t)][sel];HP=HP[np.argsort(t[sel])];HP=np.array([np.interp(np.linspace(0,len(HP)-1,1400),np.arange(len(HP)),HP[:,i]) for i in range(3)]).T
    qs=np.r_[np.linspace(.03,.42,16),np.linspace(.44,1,64)];out=[ring(q,0.) for q in qs];inn=[ring(q,-1.7)-[0,1.2 if q<.42 else 1.2*(1-q)/.58,0] for q in qs[::-1][::4] if q>.12];M=loft(out+inn,False)
    try: M=M.simplify(.03)
    except Exception as e: print('simplify',e)
    return [(UN(M),'WhiteSoft')]
def own():
    hr=np.array([8.6,27.4,10.9]);hl=np.array([-12.2,16.6,7.8]);o=[(m,'ZRobe' if t=='Paint' else t) for m,t in arm((7.4,21.2,-.2),(12.4,22.4,3.4),hr,1)+arm((-7.4,20.9,-.2),(-11.5,15.4,1.2),hl,-1)]
    o+=horn();o.append((whittle([(-12.9,.9,8.2),(-12.3,14,7.9),(-11.9,30,7.6),(-11.6,45.5,7.4)],lambda q:np.interp(q,[0,.05,.9,1],[1.35,1.15,1.05,1.25]),8,20,.08),'PoleCut'));o.append((flats((-11.6,46.3,7.4),(1.95,1.8,1.95),36,8),'PoleCut'))
    b=mirh(LONG);G=[] # long carved strands down the beard
    o+=seat([(UN(b),'WhiteCut')]+mane(),.76,24.0,26.9,.3);return [((lambda m:(setattr(m,'vertices',np.array(m.vertices)+[0,UPB,0]),m)[1])(m.copy()),t) for m,t in o]
if __name__=='__main__':
    O=pickle.load(open('helm4.pkl','rb'));P=own();G=dict(parts());f=lambda o:[(np.asarray(m.vertices),np.asarray(m.faces),FIX.get(t,t)) for m,t in o]
    X=[m for m,t in P if t=='WhiteCut'];hid=[m for m,t in G['body'] if t=='HairCut'];r=lambda m:np.hypot(m.vertices[:,0]/(11.15*.76),(m.vertices[:,2]-(.3-.6*.76))/(11.75*.76)).max();print('locks reach',max(r(m) for m in hid).round(3))
    print('own pieces',len(P),'tris',sum(len(m.faces) for m,_ in P),'open',[t for m,t in P if not m.is_watertight]);O['wholeSam']=[(V,F,'SamRobe' if t=='ZRobe' else t) for V,F,t in f(P)];O['wholeSamB']=f(G['body']);c=dict(ZRobe='Linen',ZTrim='Lilac',ZCloak='SaulCape',HairCut='WhiteCut');O['wholeSamX']=[(V,F,c.get(t,t)) for V,F,t in O['wholeSamB']+O['wholeSam']];pickle.dump(O,open('helm4.pkl','wb'))
