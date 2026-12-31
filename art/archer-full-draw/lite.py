# lite.py: from the finished game piece, drop faces no outside eye can see and thin what is flat; the paint is untouched. The master stays in ../masters.
import numpy as np,meshoptimizer as mo,sys,json,asyncio,base64
from playwright.async_api import async_playwright
d=dict(np.load('/tmp/parcher.npz'));p,n,u,t=d['p'],d['n'],d['u'],d['t'].astype('u4')
import ctypes as C_;from meshoptimizer import simplifier as _s;f_=_s.lib.meshopt_simplifyWithAttributes;z=C_.c_size_t;Pu=C_.POINTER(C_.c_uint);Pf=C_.POINTER(C_.c_float);f_.argtypes=[Pu,Pu,z,Pf,z,z,Pf,z,Pf,z,C_.POINTER(C_.c_ubyte),z,C_.c_float,C_.c_uint,Pf];f_.restype=z
async def eye():
    P=p[t].reshape(-1,3);c=(P.min(0)+P.max(0))/2;R=np.linalg.norm(P-c,axis=1).max();open('/tmp/tri.bin','wb').write((((P-c)/R).astype('<f4')).tobytes())
    async with async_playwright() as q:
        b=await q.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']);g=await b.new_page();await g.goto('about:blank');await g.add_script_tag(path='../try/three.min.js')
        await g.evaluate("s=>{window.B=Uint8Array.from(atob(s),c=>c.charCodeAt(0))}",base64.b64encode(open('/tmp/tri.bin','rb').read()).decode())
        r=await g.evaluate('''async()=>{const T=THREE,P=new Float32Array(B.buffer),n=P.length/9,C=new Uint8Array(n*12);for(let i=0;i<n;i++){const k=i+1;for(let j=0;j<3;j++){C[i*12+j*4]=k&255;C[i*12+j*4+1]=k>>8&255;C[i*12+j*4+2]=k>>16;C[i*12+j*4+3]=255}}
          const S=2048,geo=new T.BufferGeometry();geo.setAttribute('position',new T.BufferAttribute(P,3));geo.setAttribute('c',new T.BufferAttribute(C,4,true));
          const m=new T.ShaderMaterial({vertexShader:'attribute vec4 c;varying vec4 v;void main(){v=c;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec4 v;void main(){gl_FragColor=v;}',side:T.FrontSide});
          const R=new T.WebGLRenderer({antialias:false}),rt=new T.WebGLRenderTarget(S,S,{magFilter:T.NearestFilter,minFilter:T.NearestFilter}),sc=new T.Scene(),cam=new T.OrthographicCamera(-1,1,1,-1,.1,5);const o=new T.Mesh(geo,m);o.frustumCulled=false;sc.add(o);const seen=new Uint8Array(n),px=new Uint8Array(S*S*4),N=170;
          for(let k=0;k<N;k++){const y=1-2*(k+.5)/N,r=Math.sqrt(1-y*y),a=k*2.399963;cam.position.set(r*Math.cos(a)*2.5,y*2.5,r*Math.sin(a)*2.5);cam.lookAt(0,0,0);R.setRenderTarget(rt);R.setClearColor(0,0);R.clear();R.render(sc,cam);R.readRenderTargetPixels(rt,0,0,S,S,px);for(let i=0;i<px.length;i+=4){const q=px[i]|px[i+1]<<8|px[i+2]<<16;if(q)seen[q-1]=1}}
          let s='';for(let i=0;i<n;i++)s+=seen[i];return s}''');await b.close();return np.array(list(r))=='1'
S=asyncio.run(eye());print('triangles',len(t),'seen',S.sum())
_,w=np.unique(np.round(p,4),axis=0,return_inverse=True);w=w.ravel();keep=S.copy()
ek=lambda f:np.sort(np.stack([w[f],w[np.roll(f,-1,1)]],-1),-1)@np.array([1<<20,1]);keep|=np.isin(ek(t),ek(t[S]).ravel()).any(1) # the faces that share an edge with a seen one stay too, so no crack can open
import os
if os.environ.get('KEEP'): keep[:]=True
print('after unseen faces go',keep.sum());t=t[keep]
ix=np.unique(t);mp=np.zeros(len(p),int);mp[ix]=np.arange(len(ix));p,n,u=p[ix],n[ix],u[ix];t=mp[t].astype('u4')
np.savez('/tmp/lite0.npz',p=p,n=n,u=u,t=t)
ext=np.ptp(p,axis=0).max()
for mm in map(float,sys.argv[1:]):
    dst=np.zeros(t.size,'u4');at=np.c_[n,u].astype('f4').copy(order='C');err=np.zeros(1,'f4')
    k=mo.simplify_with_attributes(dst,t.ravel().copy(),p.astype('f4').copy(order='C'),at,np.array([.35]*3+[.6]*2,'f4'),target_index_count=3000,target_error=float(mm/ext),result_error=err)
    q=dst[:k].reshape(-1,3);print('allow',mm,'mm ->',len(q),'triangles',len(np.unique(q)),'points');ix=np.unique(q);mp=np.zeros(len(p),int);mp[ix]=np.arange(len(ix))
    np.savez(f'/tmp/lite_{mm}.npz',p=p[ix],n=n[ix],u=u[ix],t=mp[q],wood=len(q))
