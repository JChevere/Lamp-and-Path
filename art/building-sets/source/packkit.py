# packkit.py src file Name texcol texnor quality step part,part,...: a kit of parts painted in one picture; the game puts each man together and colours his zones
import numpy as np,json,base64,io,sys,os
from PIL import Image
src,fo,name=sys.argv[1:4];rc,rn,q,step=map(int,sys.argv[4:8]);names=sys.argv[8].split(',');d=np.load(src+'.npz');b=lambda a:base64.b64encode(a.tobytes()).decode();p,n,u,t,m=d['p'].copy(),d['n'],d['u'],d['t'],d['m'];w=int(d['wood'])
k=np.rint(p[:,0]/step).astype(int);p[:,0]-=k*step;assert k.min()==0 and k.max()==len(names)-1 and np.abs(p[:,0]).max()<step/2-5;tk=k[t[:,0]];assert (k[t]==tk[:,None]).all();met=np.arange(len(t))>=w
T=[];R={};c=0
for i,nm in enumerate(names):
    r=[]
    for me in(False,True): s=t[(tk==i)&(met==me)];r+=[c*3,len(s)*3];c+=len(s);T.append(s)
    R[nm]=r
T=np.concatenate(T);lo=p.min(0);sp=np.ptp(p,axis=0).max();BIG=len(p)>=65536
def jpg(f,r,q): im=Image.open(f).convert('RGB').resize((r,r),Image.LANCZOS);o=io.BytesIO();im.save(o,'JPEG',quality=q,subsampling=0);return 'data:image/jpeg;base64,'+base64.b64encode(o.getvalue()).decode()
D=dict(p=b(np.rint((p-lo)/sp*65535).astype('<u2')),lo=lo.tolist(),sp=float(sp),n=b(np.rint(n*127).astype('i1')),u=b(np.rint(u*65535).astype('<u2')),t=b(T.astype('<u4' if BIG else '<u2')),**({'big':1} if BIG else {}),m=b(m.astype('u1')),parts=R,col=jpg(src+'_col.png',rc,q),nor=jpg(src+'_nor.png',rn,q-2))
s='''// Test: the kit for every robed man (David's men, his brothers). One body with arms, cap, hair and beards to choose from, painted once; make() puts a man together and colours him. Made by hair/robes.py, bake.py and packkit.py.
const %s = (() => {
  const T = THREE, D = %s, me = { ready: false }; let base = null, maps = null, going = null;
  const bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)), pic = (s, srgb) => new Promise((ok, no) => { const i = new Image(); i.onload = () => { const t = new T.Texture(i); if (srgb) t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; t.needsUpdate = true; ok(t); }; i.onerror = no; i.src = s; });
  me.load = () => going ||= (async () => {
    const q = new Uint16Array(bytes(D.p).buffer), p = new Float32Array(q.length), n = new Int8Array(bytes(D.n).buffer), nn = new Float32Array(n.length), m = bytes(D.m); for (let i = 0; i < q.length; i++) { p[i] = (q[i] / 65535 * D.sp + D.lo[i %% 3]) * .03; nn[i] = n[i] / 127; }
    base = { position: new T.BufferAttribute(p, 3), normal: new T.BufferAttribute(nn, 3), uv: new T.BufferAttribute(new Uint16Array(bytes(D.u).buffer), 2, true), zone: new T.BufferAttribute(Float32Array.from(m), 1), index: new Uint16Array(bytes(D.t).buffer) };
    const [map, normalMap] = await Promise.all([pic(D.col, true), pic(D.nor)]); maps = { map, normalMap, normalScale: new T.Vector2(1, 1) }; me.ready = true;
  })();
  // parts: names from D.parts. robe, trim (sash, hem, collar, ring), cloak, cap: paint, in linear light. hair: how much lighter or darker than the carved brown.
  const made = {}; me.make = (key, { parts, robe, trim, cloak, cap = [1, 1, 1], hair = [1, 1, 1] }) => { const [geo, M] = made[key] ||= (() => {
    const g = new T.BufferGeometry(), I = []; let split = 0; for (const o of [0, 2]) { if (o) split = I.length; for (const k of ['body', ...parts]) { const r = D.parts[k]; for (let i = r[o]; i < r[o] + r[o + 1]; i++) I.push(base.index[i]); } }
    for (const a of ['position', 'normal', 'uv', 'zone']) g.setAttribute(a, base[a]); g.setIndex(new T.BufferAttribute(Uint16Array.from(I), 1)); g.addGroup(0, split, 0); if (I.length > split) g.addGroup(split, I.length - split, 1); g.dispose = () => {};
    const M = [new T.MeshStandardMaterial({ ...maps, roughness: .7, envMapIntensity: 1.25 }), new T.MeshStandardMaterial({ ...maps, roughness: .5, metalness: .6, envMapIntensity: 1.6 })];
    M[0].onBeforeCompile = s => { s.uniforms.uZone = { value: [robe, trim, cloak, cap, hair].map(a => new T.Vector3(...a)) };
      s.vertexShader = 'attribute float zone; varying float vZone;\\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\\n vZone = zone;');
      s.fragmentShader = 'uniform vec3 uZone[5]; varying float vZone;\\n' + s.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
        { int z = int(vZone + .5); vec3 c = diffuseColor.rgb, k = z == 1 ? uZone[0] : z == 2 ? uZone[1] : z == 3 ? uZone[2] : z == 4 ? uZone[3] : uZone[4]; // in the picture red holds the paint, green the bare wood at worn edges
          if (z > 0 && z < 5) { float w = c.g / .46, a = max(0., c.r - .95 * w) / .45; c = k * a + vec3(.95, .46, .16) * w; } else if (z == 5) { float l = dot(c, vec3(.3, .6, .1)); c = k.r < 0. ? -k * (min(l, .036) + max(l - .036, 0.) * .2) : c * k; } // below zero: bleached first, for white hair
          diffuseColor.rgb = c; }`); };
    M[0].customProgramCacheKey = () => 'robe kit'; return [g, M]; })();
    const g = new T.Group(), o = new T.Mesh(geo, M); o.castShadow = o.receiveShadow = true; o.scale.setScalar(1.1); o.position.y = .004; g.add(o); return g; };
  const teal = [.0435, .575, .504], gold = [.75, .317, .06];
  me.man = i => me.make('man' + i %% 3, { parts: ['spear', 'cap', 'beard' + i %% 3], robe: [[.5655, .11, .025], [.45, .2025, .048], [.2325, .0675, .031]][i %% 3], trim: teal, cloak: teal, cap: gold, hair: [[1, 1, 1], [1.05, .92, .85], [.5, .48, .55]][i %% 3] });
  me.brother = i => me.make('brother' + i %% 3, [
    { parts: ['spear', 'crop', 'beard1'], robe: [.60, .185, .055], trim: [.86, .66, .37], cloak: [.36, .105, .038], hair: [.72, .66, .66] },
    { parts: ['down', 'cap', 'beard0'], robe: [.31, .385, .125], trim: [.80, .49, .14], cloak: [.10, .20, .065], cap: [.60, .165, .05], hair: [.6, .55, .6] },
    { parts: ['down', 'crop', 'beard0'], robe: [.15, .33, .52], trim: [.83, .68, .46], cloak: [.05, .125, .23], hair: [1.75, 1.15, .85] }][i %% 3]);
  return me;
})();
'''%(name,json.dumps(D))
if len(sys.argv)>9: # a different set of figures from the same loader
    i=s.index('  // parts: names from D.parts');j=s.index('  return me;\n})();',i);s='// '+sys.argv[10]+'\n'+s[s.index('\n')+1:i]+open(sys.argv[9]).read()+s[j:]
F='/home/claude/game/try/'+fo;open(F,'w').write(s);print(fo,os.path.getsize(F)//1024,'KB','vertices',len(p),{k:(v[1]+v[3])//3 for k,v in R.items()})
