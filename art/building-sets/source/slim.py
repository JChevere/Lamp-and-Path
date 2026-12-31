# slim.py: takes the packed character files, moves their data into carved/<name>.js (small steps, first-use order, WebP pictures) and leaves only the code behind.
# usage: python3 slim.py SRC DST [names]
import sys,json,re,base64,io,os,numpy as np
from PIL import Image
SRC,DST=sys.argv[1:3];NAMES=sys.argv[3:] or 'goliath goldguard robekit saulkit young grown king philbody saulbody greenarcher samuelkit michalkit philred philgold philviolet violet soldier'.split()
os.makedirs(DST+'/carved',exist_ok=True);B=lambda s,t:np.frombuffer(base64.b64decode(s),t);E=lambda a:base64.b64encode(a.astype('u1').tobytes()).decode()
def split(z): z=z.astype(np.uint16);return np.r_[z>>8,z&255]
def zig(d,bits): d=d.astype(np.int64);h=1<<(bits-1);d=(d+h)%(1<<bits)-h;return np.where(d>=0,d*2,-d*2-1)
def step(a,w,bits): a=a.astype(np.int64);d=a.copy();d[w:]-=a[:-w];return zig(d,bits)
Q=lambda a:np.minimum((a.astype(int)+4)>>3,8191) # an eighth of the steps is still far finer than a hair
def pic(s,cap,q): 
    im=Image.open(io.BytesIO(base64.b64decode(s.split(',')[1]))).convert('RGB')
    if im.size[0]>cap: im=im.resize((cap,cap),Image.LANCZOS)
    o=io.BytesIO();im.save(o,'WEBP',quality=q,method=6);return 'data:image/webp;base64,'+base64.b64encode(o.getvalue()).decode()
for n in NAMES:
    s=open(f'{SRC}/{n}.js').read();i=s.index('D = {')+4;D,L=json.JSONDecoder().raw_decode(s[i:])
    p=B(D['p'],'<u2').reshape(-1,3);nn=B(D['n'],'i1').reshape(-1,3).view('u1');u=B(D['u'],'<u2').reshape(-1,2);t=B(D['t'],'<u4' if D.get('big') else '<u2').astype(int);N=len(p)
    U,f=np.unique(t,return_index=True);order=U[np.argsort(f)];order=np.r_[order,np.setdiff1d(np.arange(N),order)];new=np.empty(N,int);new[order]=np.arange(N);t2=new[t]
    top=np.r_[0,np.maximum.accumulate(t2)[:-1]+1];z=top-t2;assert (z>=0).all() and z.max()<65536
    o={**D,'p':E(split(step(Q(p[order].ravel()),3,16))),'n':E(step(nn[order].ravel(),3,8)),'u':E(split(step(Q(u[order].ravel()),2,16))),'t':E(split(z))}
    if 'm' in D: o['m']=E(step(B(D['m'],'u1')[order],1,8))
    big=2048 if n in('goliath',) else 1536;o['col']=pic(D['col'],big,80);o['nor']=pic(D['nor'],big//2,80)
    open(f'{DST}/carved/{n}.js','w').write(f"Cast.give('{n}', {json.dumps(o,separators=(',',':'))});\n")
    c=s[:i]+'{}'+s[i+L:];
    def R(a,b,k=1):
        global c
        assert c.count(a)==k,(n,a,c.count(a));c=c.replace(a,b)
    R("me = { ready: false }",f"me = Cast.piece('{n}')");R("const bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0))","const bytes = Cast.bytes")
    R("    const q = new Uint16Array(bytes(D.p)",f"    Object.assign(D, await Cast.get('{n}')); const q = new Uint16Array(bytes(D.p)")
    j=c.rindex("  return me;");c=c[:j]+"  me.load = Cast.once(me.load, D);\n"+c[j:];c=c.replace('// Test: the','// The',1).replace('// Test: ','// ',1);open(f'{DST}/{n}.js','w').write(c)
    import gzip;print(n,os.path.getsize(f'{SRC}/{n}.js')//1024,'->',len(gzip.compress(open(f'{DST}/carved/{n}.js','rb').read()))//1024,'KB sent')
