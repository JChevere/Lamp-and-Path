// The lions, bears, donkey, sheep and lamb, carved from the sheets. Made by hair/beasts4.py, bake.py, packland.py and slim.py.
const BeastKit = (() => {
  const T = THREE, D = {}, me = Cast.piece('beastkit'); let base = null, maps = null, going = null;
  const bytes = Cast.bytes, pic = (s, srgb) => new Promise((ok, no) => { const i = new Image(); i.onload = () => { const t = new T.Texture(i); if (srgb) t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; t.needsUpdate = true; ok(t); }; i.onerror = no; i.src = s; });
  me.load = () => going ||= (async () => {
    Object.assign(D, await Cast.get('beastkit')); const q = new Uint16Array(bytes(D.p).buffer), p = new Float32Array(q.length), n = new Int8Array(bytes(D.n).buffer), nn = new Float32Array(n.length), m = bytes(D.m); for (let i = 0; i < q.length; i++) { p[i] = (q[i] / 65535 * D.sp + D.lo[i % 3]) * .03; nn[i] = n[i] / 127; }
    base = { position: new T.BufferAttribute(p, 3), normal: new T.BufferAttribute(nn, 3), uv: new T.BufferAttribute(new Uint16Array(bytes(D.u).buffer), 2, true), zone: new T.BufferAttribute(Float32Array.from(m), 1), index: new (D.big ? Uint32Array : Uint16Array)(bytes(D.t).buffer) };
    const [map, normalMap] = await Promise.all([pic(D.col, true), pic(D.nor)]); maps = { map, normalMap, normalScale: new T.Vector2(1, 1) }; me.ready = true;
  })();
  // Every tree, tent and house on every board shares these shapes. leaf, cloth: how much lighter or darker than the carved colour.
  me.wind = { value: 0 }; const geos = {}, mats = {};
  const geo = name => geos[name] ||= (() => { const g = new T.BufferGeometry(), r = D.parts[name], I = [...base.index.subarray(r[0], r[0] + r[1]), ...base.index.subarray(r[2], r[2] + r[3])]; for (const a of ['position', 'normal', 'uv', 'zone']) g.setAttribute(a, base[a]); g.setIndex(new T.BufferAttribute(base.index.constructor.from(I), 1)); g.addGroup(0, r[1], 0); if (r[3]) g.addGroup(r[1], r[3], 1);
    const p = base.position, b = new T.Box3(), v = new T.Vector3(); for (const i of I) b.expandByPoint(v.fromBufferAttribute(p, i)); g.boundingBox = b; g.boundingSphere = b.getBoundingSphere(new T.Sphere()); g.dispose = () => {}; return g; })();
  const wood = (leaf, cloth, sway) => mats[leaf + '|' + cloth + sway] ||= (() => { const m = new T.MeshStandardMaterial({ ...maps, roughness: .78, envMapIntensity: 1.1 });
    m.onBeforeCompile = s => { s.uniforms.uLeaf = { value: new T.Vector3(...leaf) }; s.uniforms.uCloth = { value: new T.Vector3(...cloth) }; s.uniforms.wind = me.wind;
      s.vertexShader = 'attribute float zone; varying float vZone; uniform float wind;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vZone = zone;' + (sway ? ' { float h = max(0., position.y - .3), ph = modelMatrix[3].x * 1.7 + modelMatrix[3].z; h = h * h * .009; transformed.x += h * (sin(wind * 1.3 + ph) + .4 * sin(wind * 2.9 + ph * 2. + position.x * 2.)); transformed.z += h * .6 * sin(wind * 1.7 + ph * 1.3); }' : ''));
      s.fragmentShader = 'uniform vec3 uLeaf, uCloth; varying float vZone;\n' + s.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\n diffuseColor.rgb *= vZone > 1.5 ? uCloth : vZone > .5 ? uLeaf : vec3(1.);'); };
    m.customProgramCacheKey = () => 'land' + sway; return m; })();
  let bronze = null; const GROWS = new Set(['olive', 'tree', 'bush', 'leafy', 'palm']);
  me.part = (name, { s = 1, at = [0, 0, 0], turn = 0, leaf = [1.12, 1.38, 1.05], cloth = [1, 1, 1] } = {}) => { const o = new T.Mesh(geo(name), [wood(leaf, cloth, GROWS.has(name)), bronze ||= new T.MeshStandardMaterial({ ...maps, roughness: .5, metalness: .6, envMapIntensity: 1.6 })]); o.castShadow = o.receiveShadow = true; o.scale.setScalar(1.1 * s); o.position.set(...at); o.rotation.y = turn; const g = new T.Group(); g.add(o); g.userData.carved = true; return g; };
  me.load = Cast.once(me.load, D);
  return me;
})();
