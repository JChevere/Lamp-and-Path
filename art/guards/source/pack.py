import numpy as np,json,base64,io,sys
from PIL import Image
src,name,q,rc,rn=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])
d=np.load(src+'.npz');b=lambda a:base64.b64encode(a.tobytes()).decode();p,n,u,t=d['p'],d['n'],d['u'],d['t'];lo=p.min(0);sp=np.ptp(p,axis=0).max()
def jpg(f,r,q): im=Image.open(f).convert('RGB').resize((r,r),Image.LANCZOS);o=io.BytesIO();im.save(o,'JPEG',quality=q,subsampling=0);return 'data:image/jpeg;base64,'+base64.b64encode(o.getvalue()).decode()
FOUT='/home/claude/game/try/'+(sys.argv[7] if len(sys.argv)>7 else 'soldier.js')
D=dict(p=b(np.rint((p-lo)/sp*65535).astype('<u2')),lo=lo.tolist(),sp=float(sp),n=b(np.rint(n*127).astype('i1')),u=b(np.rint(u*65535).astype('<u2')),t=b(t.astype('<u2')),wood=int(d['wood']),col=jpg(src+'_col.png',rc,q),nor=jpg(src+'_nor.png',rn,q-2))
open(FOUT,'w').write('''// Test: the first red guard, whole figure in smooth wood, as a single piece, with soft shadow, worn edges and grain painted into one texture. Made by hair/bake.py and hair/pack.py.
const '''+(sys.argv[6] if len(sys.argv)>6 else 'Soldier')+''' = (() => {
  const T = THREE, D = '''+json.dumps(D)+''', me = { ready: false }; let geo = null, M = null;
  const bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)), pic = (s, srgb) => new Promise((ok, no) => { const i = new Image(); i.onload = () => { const t = new T.Texture(i); if (srgb) t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; t.needsUpdate = true; ok(t); }; i.onerror = no; i.src = s; });
  me.load = async () => {
    const q = new Uint16Array(bytes(D.p).buffer), p = new Float32Array(q.length), n = new Int8Array(bytes(D.n).buffer); for (let i = 0; i < q.length; i++) p[i] = (q[i] / 65535 * D.sp + D.lo[i % 3]) * .03;
    const nn = new Float32Array(n.length); for (let i = 0; i < n.length; i++) nn[i] = n[i] / 127;
    geo = new T.BufferGeometry(); geo.setAttribute('position', new T.BufferAttribute(p, 3)); geo.setAttribute('normal', new T.BufferAttribute(nn, 3)); geo.setAttribute('uv', new T.BufferAttribute(new Uint16Array(bytes(D.u).buffer), 2, true)); geo.setIndex(new T.BufferAttribute(new Uint16Array(bytes(D.t).buffer), 1)); geo.addGroup(0, D.wood * 3, 0); geo.addGroup(D.wood * 3, geo.index.count - D.wood * 3, 1); geo.dispose = () => {};
    const [map, normalMap] = await Promise.all([pic(D.col, true), pic(D.nor)]), k = { map, normalMap, normalScale: new T.Vector2(1, 1) };
    M = [new T.MeshStandardMaterial({ ...k, roughness: .7, envMapIntensity: 1.25 }), new T.MeshStandardMaterial({ ...k, roughness: .5, metalness: .6, envMapIntensity: 1.6 })]; me.M = M; me.ready = true;
  };
  me.pawn = () => { const m = new T.Mesh(geo, M); m.castShadow = m.receiveShadow = true; return m; };
  me.piece = foot => { const g = new T.Group(), b = me.pawn(); b.scale.setScalar(1.1); b.position.y = .004; g.add(b); return g; };
  return me;
})();
''');import os;print('soldier.js',os.path.getsize(FOUT)//1024,'KB')
