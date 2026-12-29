# Hair that falls down the back and stops just above the shoulders: broad carved locks in two layers. Same head and same place under the helmet as the swept-back hair.
import sys
from gold import *
import gold as GG, whole as WW
RB=lambda y:np.interp(y+DROP,[24,25.5,27.5,30,33,36,39,41],[11.7,10.75,9.6,9.1,9.5,9.6,9.2,8.6]) # how far from the middle of the neck: over the skull, in at the nape, out a little at the tips
def P_(t,y,r): # t: turn from straight back, towards his left and right
    return np.array([r*np.sin(t)*.98,y,-.9-r*np.cos(t)])
DROP=2.6 # how much further the locks hang
def lock(t0,y1,w,out,sway=0.,tip=0.,n=13):
    y1-=DROP
    R=[];ys=np.linspace(37.7-.215*(.9+9.3*np.cos(t0)),y1,n);c=[];
    for i,y in enumerate(ys):
        q=i/(n-1);t=t0+sway*np.sin(np.pi*1.1*q)+tip*max(0,q-.6)**1.3;c.append((t,y))
    for i,(t,y) in enumerate(c):
        q=i/(n-1);r=RB(y)+out;k=1 if q<.5 else 1-.80*((q-.5)/.5)**2.3;h=(.55+.45*min(1,k*1.3));ww=w*k*(.86+.14*np.sin(np.pi*min(1,q*1.2)));a=ww/r
        R.append(np.array([P_(t-a,y,r-1.5*h),P_(t+a,y,r-1.5*h),P_(t+a*.97,y,r+.15*h),P_(t+a*.40,y,r+.95*h),P_(t-a*.30,y,r+1.10*h),P_(t-a*.97,y,r+.05*h)]))
    return UN(loft(R,False))
def fall():
    o=[];D_=np.radians
    n,m=9,31;O=[];I=[]
    for q in np.linspace(0,1,n): # one solid layer underneath, so that no light shows between the locks
        A=D_(100-8*q);T_=np.linspace(-A,A,m);Y=lambda t:(37.6-.215*(.9+9.3*np.cos(t)))*(1-q)+(28.4-DROP)*q;O.append([P_(t,Y(t),RB(Y(t))-.3) for t in T_]);I.append([P_(t,Y(t),RB(Y(t))-2.0) for t in T_])
    o.append(UN(grid(O,I)))
    for a,y1,s in((-78,27.9,-.03),(-47,26.3,.05),(-16,25.2,-.05),(16,25.5,.05),(47,26.0,-.05),(78,28.0,.03)): o.append(lock(D_(a),y1,3.0,-.35,s,.10*np.sign(a)))
    for a,y1,s in((-95,29.6,.02),(-63,26.9,.07),(-32,25.5,-.07),(0,24.8,.07),(32,25.2,.07),(63,26.7,-.07),(95,29.8,-.02)): o.append(lock(D_(a),y1,2.95,.35,s,.13*np.sign(a)))
    return o
def swap(v,cut): # v: list of parts of a head, before it is seated
    return [(m,t) for m,t in v if t not in('Hair','HairB')]+[(m,cut) for m in fall()]
if __name__=='__main__':
    O=pickle.load(open('helm4.pkl','rb'));FIX=dict(Bronze='Aged',Aged='BronzeArm',AgedCut='BronzeArmCut')
    h0=GG.head_;h1=WW.headset
    GG.head_=lambda:swap(h0(),'HairBCut');WW.headset=lambda e=True:swap(h1(e),'HairCut')
    WW.RG=np.random.default_rng(7);a=GG.gold.__globals__
    v={}
    GG.head_.__globals__;v['wholeG2']=GG.gold()
    WW.RG=np.random.default_rng(7);v['wholeB2']=WW.red(False)
    for n,q in v.items():
        q=[(m,FIX.get(t,t)) for m,t in q];b=np.array([m.bounds for m,_ in q]);print(n,'pieces',len(q),'tris',sum(len(m.faces) for m,_ in q),'open:',[t for m,t in q if not m.is_watertight]);O[n]=[(np.asarray(m.vertices),np.asarray(m.faces),t) for m,t in q]
    pickle.dump(O,open('helm4.pkl','wb'))
