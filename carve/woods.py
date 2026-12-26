# Tiling wood for the pawns: plain colour, long quiet grain and small knife flecks. No light or shadow is painted in.
import numpy as np,cv2
from scipy.ndimage import gaussian_filter
S=512
def noise(q,sx,sy): z=gaussian_filter(q.normal(size=(S,S)),(sy,sx),mode='wrap');return z/z.std()
def make(kind,seed):
    q=np.random.default_rng(seed);g=noise(q,2.2,70)*.55+noise(q,7,110)*.6+noise(q,.8,16)*.35;fl=np.zeros((S,S),np.float32)
    for _ in range({'honey':260,'walnut':420,'indigo':260,'ring':200}[kind]):
        x,y=q.integers(0,S,2);l=q.integers(5,14);a=np.pi/2+q.normal()*.35;p=(int(x+np.cos(a)*l),int(y+np.sin(a)*l))
        for ox in(-S,0,S):
            for oy in(-S,0,S): cv2.line(fl,(int(x+ox),int(y+oy)),(p[0]+ox,p[1]+oy),float(q.uniform(.4,1)),1,cv2.LINE_AA)
    fl=cv2.GaussianBlur(fl,(0,0),.7);c=dict(honey=(208,128,68),walnut=(136,80,52),indigo=(50,60,96),ring=(50,60,96))[kind];lift=dict(honey=(246,184,116),walnut=(178,114,76),indigo=(84,94,132),ring=(84,94,132))[kind]
    im=np.array(c)[None,None]*(1+.05*g[...,None]);k=np.clip(fl,0,1)[...,None]*dict(honey=.32,walnut=.38,indigo=.3,ring=.3)[kind];im=im*(1-k)+np.array(lift)*k
    if kind=='ring': # the paint is rubbed through to the wood along the widest part of the ring
        y=np.abs(np.arange(S)/S-.5)[:,None];w=noise(q,10,14)*.7+noise(q,2.2,7)*.7;w=np.clip((w+.35-(y/.12)**2*1.2)/1.6,0,1)[...,None]*.6;im=im*(1-w)+np.array((172,104,64))*w
    return np.clip(im,0,255).astype(np.uint8),np.clip(128+g*9-fl*46,0,255).astype(np.uint8)

# The crown's yellow paint, drawn to fit it: one picture wraps round its sides, the other lies on it seen from above. The paint is rubbed through to the wood at the edges a hand would touch.
PXT=443.75;Y0,Y1=555/PXT,715/PXT;R0=.32
def paint(shape,seed):
    h,w=shape;q=np.random.default_rng(seed);N=lambda sx,sy:(lambda z:z/z.std())(gaussian_filter(q.normal(size=shape),(sy,sx),mode='wrap'));g=N(3,40)*.5+N(9,60)*.6+N(16,1)*.3;im=np.array((229,166,32))[None,None]*(1+.05*g[...,None]);return q,N,g,im
def rub(im,g,N,near,q): # near: 0 at an edge, 1 one touch-width away
    w=N(12,4)*.6+N(2.4,1.6)*.45+N(40,20)*.55;k=np.clip((w+.75-near*3.1)/.8,0,1);s=np.clip((N(26,.9)*.6+N(1.2,1.2)*.5+N(40,30)*.8-2.95)/.5,0,1)*.7;k=np.maximum(k,s)[...,None]*.88;wood=np.array((150,86,44))[None,None]*(1+.09*g[...,None]);im=im*(1-k)+wood*k;return np.clip(im,0,255).astype(np.uint8),np.clip(134+g*7-k[...,0]*46,0,255).astype(np.uint8)
def gold():
    h,w=512,1536;q,N,g,im=paint((h,w),21);y=(1-(np.arange(h)+.5)/h)*(Y1-Y0)*PXT+555;a=((np.arange(w)+.5)/w*2-1)*np.pi;A,Y=np.meshgrid(a,y);d=np.full((h,w),99.)
    for e in(563,631,711): d=np.minimum(d,np.abs(Y-e))
    d=np.where(np.abs(A)>.47,np.minimum(d,np.abs(Y-665)),d) # in front the tall block runs down past the tier
    def corner(d,x,z,lo,hi,r): c=np.arctan2(x,z);D=np.abs((A-c+np.pi)%(2*np.pi)-np.pi)*r;m=(Y>lo)&(Y<hi);return np.where(m,np.minimum(d,D),d)
    for x in(-1,1):
        for z in(-1,1): d=corner(d,x*38.5,z*38,668,712,54);d=corner(d,x*90,z*70-6,634,664,110)
        d=corner(d,x*39,78,634,664,87)
    side=rub(im,g,N,np.clip(d/11,0,1),q)
    n=768;q,N,g,im=paint((n,n),22);c=((np.arange(n)+.5)/n*2-1)*R0*PXT;X,Z=np.meshgrid(c,-c);box=lambda x0,x1,z0,z1:np.abs(np.maximum(np.maximum(x0-X,X-x1),np.maximum(z0-Z,Z-z1)));d=np.abs(np.hypot(X,(Z+9)/.945)-126);d=np.minimum(d,box(-38.5,38.5,-38,38));d=np.minimum(d,box(-97,97,-93,78));d=np.where((Z>34)&(Z<80),np.minimum(d,np.abs(np.abs(X)-39)),d)
    return side,rub(im,g,N,np.clip(d/11,0,1),q)
