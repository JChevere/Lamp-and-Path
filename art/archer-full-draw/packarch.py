# packarch.py: the archer at full draw (hair/parch.py, bake.py parcher) -> greenarcher.js and carved/greenarcher.js
import numpy as np,json,base64,io,subprocess
from PIL import Image
import sys;SRC=sys.argv[1] if len(sys.argv)>1 else '/tmp/parcher.npz';DST=sys.argv[2] if len(sys.argv)>2 else '../try'
d=np.load(SRC);b=lambda a:base64.b64encode(a.tobytes()).decode();p,n,u,t=d['p'],d['n'],d['u'],d['t'];lo=p.min(0);sp=np.ptp(p,axis=0).max();BIG=len(p)>=65536;print(len(p),len(t),lo,p.max(0))
def jpg(f,r,q): im=Image.open(f).convert('RGB').resize((r,r),Image.LANCZOS);o=io.BytesIO();im.save(o,'JPEG',quality=q,subsampling=0);return 'data:image/jpeg;base64,'+base64.b64encode(o.getvalue()).decode()
D=dict(p=b(np.rint((p-lo)/sp*65535).astype('<u2')),lo=lo.tolist(),sp=float(sp),n=b(np.rint(n*127).astype('i1')),u=b(np.rint(u*65535).astype('<u2')),t=b(t.astype('<u4' if BIG else '<u2')),**({'big':1} if BIG else {}),wood=int(d['wood']),col=jpg('/tmp/parcher_col.png',2048,92),nor=jpg('/tmp/parcher_nor.png',1024,90))
s='''// The Philistine archer at full draw, carved from Jorge's sheet. Made by hair/parch.py, bake.py, packarch.py and slim.py.
const GreenArcher = (() => {
  const T = THREE, D = %s, me = { ready: false }; let geo = null, M = null;
  const bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)), pic = (s, srgb) => new Promise((ok, no) => { const i = new Image(); i.onload = () => { const t = new T.Texture(i); if (srgb) t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; t.needsUpdate = true; ok(t); }; i.onerror = no; i.src = s; });
  me.load = async () => {
    const q = new Uint16Array(bytes(D.p).buffer), p = new Float32Array(q.length), n = new Int8Array(bytes(D.n).buffer), nn = new Float32Array(n.length); for (let i = 0; i < q.length; i++) { p[i] = (q[i] / 65535 * D.sp + D.lo[i %% 3]) * .03; nn[i] = n[i] / 127; }
    geo = new T.BufferGeometry(); geo.setAttribute('position', new T.BufferAttribute(p, 3)); geo.setAttribute('normal', new T.BufferAttribute(nn, 3)); geo.setAttribute('uv', new T.BufferAttribute(new Uint16Array(bytes(D.u).buffer), 2, true)); geo.setIndex(new T.BufferAttribute(new (D.big ? Uint32Array : Uint16Array)(bytes(D.t).buffer), 1)); geo.dispose = () => {};
    const [map, normalMap] = await Promise.all([pic(D.col, true), pic(D.nor)]); M = new T.MeshStandardMaterial({ map, normalMap, normalScale: new T.Vector2(1, 1), roughness: .62, envMapIntensity: 1.25 }); me.M = M; me.ready = true;
  };
  me.piece = () => { const g = new T.Group(), o = new T.Mesh(geo, M); o.castShadow = o.receiveShadow = true; o.scale.setScalar(1.1); o.position.y = .004; g.add(o); return g; };
  return me;
})();
'''%json.dumps(D)
open('/tmp/heavy/greenarcher.js','w').write(s);subprocess.run(['python3','slim.py','/tmp/heavy',DST,'greenarcher'],check=True)
