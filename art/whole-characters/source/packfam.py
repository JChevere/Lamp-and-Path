# packfam.py kind src file Name texcol texnor quality [Body team skin hair]: a shared body, or the pieces that one guard adds to it
import numpy as np,json,base64,io,sys,os
from PIL import Image
kind,src,fo,name=sys.argv[1:5];rc,rn,q=map(int,sys.argv[5:8]);d=np.load(src+'.npz');b=lambda a:base64.b64encode(a.tobytes()).decode();p,n,u,t=d['p'],d['n'],d['u'],d['t'];lo=p.min(0);sp=np.ptp(p,axis=0).max()
def jpg(f,r,q): im=Image.open(f).convert('RGB').resize((r,r),Image.LANCZOS);o=io.BytesIO();im.save(o,'JPEG',quality=q,subsampling=0);return 'data:image/jpeg;base64,'+base64.b64encode(o.getvalue()).decode()
D=dict(p=b(np.rint((p-lo)/sp*65535).astype('<u2')),lo=lo.tolist(),sp=float(sp),n=b(np.rint(n*127).astype('i1')),u=b(np.rint(u*65535).astype('<u2')),t=b(t.astype('<u2')),wood=int(d['wood']),col=jpg(src+'_col.png',rc,q),nor=jpg(src+'_nor.png',rn,q-2))
if kind!='own': D['m']=b(d['m'].astype('u1'));D['leg']=int(d['leg'])
head='''const %s = (() => {
  const T = THREE, D = %s, me = { ready: false }; let geo = null, M = null, maps = null;
  const bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)), pic = (s, srgb) => new Promise((ok, no) => { const i = new Image(); i.onload = () => { const t = new T.Texture(i); if (srgb) t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; t.needsUpdate = true; ok(t); }; i.onerror = no; i.src = s; });
  const build = async () => {
    const q = new Uint16Array(bytes(D.p).buffer), p = new Float32Array(q.length), n = new Int8Array(bytes(D.n).buffer); for (let i = 0; i < q.length; i++) p[i] = (q[i] / 65535 * D.sp + D.lo[i %% 3]) * .03;
    const nn = new Float32Array(n.length); for (let i = 0; i < n.length; i++) nn[i] = n[i] / 127;
    geo = new T.BufferGeometry(); geo.setAttribute('position', new T.BufferAttribute(p, 3)); geo.setAttribute('normal', new T.BufferAttribute(nn, 3)); geo.setAttribute('uv', new T.BufferAttribute(new Uint16Array(bytes(D.u).buffer), 2, true)); geo.setIndex(new T.BufferAttribute(new Uint16Array(bytes(D.t).buffer), 1)); geo.addGroup(0, D.wood * 3, 0); geo.addGroup(D.wood * 3, geo.index.count - D.wood * 3, 1); geo.dispose = () => {};
    const [map, normalMap] = await Promise.all([pic(D.col, true), pic(D.nor)]); maps = { map, normalMap, normalScale: new T.Vector2(1, 1) };
  };
  const mats = () => [new T.MeshStandardMaterial({ ...maps, roughness: .7, envMapIntensity: 1.25 }), new T.MeshStandardMaterial({ ...maps, roughness: .5, metalness: .6, envMapIntensity: 1.6 })];
'''%(name,json.dumps(D))
if kind=='body': s='''// Test: the body that Saul's standing guards share (stand, legs, tunic, straps, scales, neck, face, hair). Painted once with a blank team colour; dress() puts in the colours. Made by hair/family.py, bake.py and packfam.py.
'''+head+'''  let going = null; me.load = () => going ||= build().then(() => {
    const m = bytes(D.m), k = new Float32Array(m.length * 3); for (let i = 0; i < m.length; i++) if (m[i]) k[i * 3 + m[i] - 1] = 1; // which points are team paint, skin, hair
    geo.setAttribute('kind', new T.BufferAttribute(k, 3)); me.ready = true;
  });
  // In the picture, team paint is kept as two amounts: red holds the paint, green the bare wood that shows at worn edges.
  me.dress = (team, skin, hair) => { const M = mats(); M[0].onBeforeCompile = s => {
    s.uniforms.uTeam = { value: new T.Vector3(...team) }; s.uniforms.uSkin = { value: new T.Vector3(...skin) }; s.uniforms.uHair = { value: new T.Vector3(...hair) };
    s.vertexShader = 'attribute vec3 kind; varying vec3 vKind;\\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\\n vKind = kind;');
    s.fragmentShader = 'uniform vec3 uTeam, uSkin, uHair; varying vec3 vKind;\\n' + s.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
      { vec3 c = diffuseColor.rgb; float w = c.g / .46, a = max(0., c.r - .95 * w) / .45; c = mix(c, uTeam * a + vec3(.95, .46, .16) * w, vKind.x); diffuseColor.rgb = c * mix(vec3(1.), uSkin, vKind.y) * mix(vec3(1.), uHair, vKind.z); }`); }; M[0].customProgramCacheKey = () => 'shared body'; return () => { const o = new T.Mesh(geo, M); o.castShadow = o.receiveShadow = true; return o; }; };
  return me;
})();
'''
elif kind=='army': s='''// Test: the body that the four Philistine soldiers share (stand, boots, tunic, ribs, belt, neck, face, hair, feathered headband). Painted once with a blank team colour; dress() puts in the colours. Made by hair/philfam.py, bake.py and packfam.py.
'''+head+'''  let going = null, stride = null; me.load = () => going ||= build().then(() => {
    const m = bytes(D.m), k = new Float32Array(m.length * 4); for (let i = 0; i < m.length; i++) if (m[i]) k[i * 4 + m[i] - 1] = 1; // which points are team paint, skin, hair, pale trim
    geo.setAttribute('kind', new T.BufferAttribute(k, 4)); me.ready = true;
  });
  // The same body for a man in mid-step: he leans into it, and his own legs take the place of the standing ones.
  const striding = () => stride ||= (() => { const g = new T.BufferGeometry(), p = geo.attributes.position.array.slice(), y0 = 11.7 * .03; for (let i = 0; i < p.length; i += 3) p[i + 2] += Math.max(0, p[i + 1] - y0) * .04; g.setAttribute('position', new T.BufferAttribute(p, 3)); for (const a of ['normal', 'uv', 'kind']) g.setAttribute(a, geo.attributes[a]); g.setIndex(geo.index); g.addGroup(0, (D.wood - D.leg) * 3, 0); g.addGroup(D.wood * 3, geo.index.count - D.wood * 3, 1); g.dispose = () => {}; return g; })();
  // In the picture, team paint is kept as two amounts: red holds the paint, green the bare wood that shows at worn edges.
  me.dress = (team, skin, hair, trim, step) => { const M = mats(), G = step ? striding() : geo, v = a => ({ value: new T.Vector3(...a) }); M[0].onBeforeCompile = s => {
    Object.assign(s.uniforms, { uTeam: v(team), uSkin: v(skin), uHair: v(hair), uTrim: v(trim) });
    s.vertexShader = 'attribute vec4 kind; varying vec4 vKind;\\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\\n vKind = kind;');
    s.fragmentShader = 'uniform vec3 uTeam, uSkin, uHair, uTrim; varying vec4 vKind;\\n' + s.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
      { vec3 c = diffuseColor.rgb; float w = c.g / .46, a = max(0., c.r - .95 * w) / .45; c = mix(c, uTeam * a + vec3(.95, .46, .16) * w, vKind.x); diffuseColor.rgb = c * mix(vec3(1.), uSkin, vKind.y) * mix(vec3(1.), uHair, vKind.z) * mix(vec3(1.), uTrim, vKind.w); }`); }; M[0].customProgramCacheKey = () => 'army body'; return () => { const o = new T.Mesh(G, M); o.castShadow = o.receiveShadow = true; return o; }; };
  return me;
})();
'''
else:
    B,team,skin,hair=sys.argv[8:12];hair+=(', '+', '.join(sys.argv[12:]) if len(sys.argv)>12 else '');s='// Test: what this guard adds to the shared body. Made by hair/family.py, bake.py and packfam.py.\n'+head+'''  let body = null; me.load = async () => { await Promise.all([build(), %s.load()]); M = mats(); body = %s.dress(%s, %s, %s); me.M = M; me.ready = true; };
  me.piece = () => { const g = new T.Group(), own = new T.Mesh(geo, M); own.castShadow = own.receiveShadow = true; for (const o of [body(), own]) { o.scale.setScalar(1.1); o.position.y = .004; g.add(o); } return g; };
  return me;
})();
'''%(B,B,team,skin,hair)
F='/home/claude/game/try/'+fo;open(F,'w').write(s);print(fo,os.path.getsize(F)//1024,'KB','vertices',len(p))
