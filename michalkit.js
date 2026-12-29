// Michal, Saul's daughter (1 Samuel 18:20). The robed body comes from robekit.js; here are her veil with its gold edge, the gold band, dark hair, softer brows, and the arms that hold the flowers. Made by hair/michal.py, bake.py and packfam.py.
const MichalKit = (() => {
  const T = THREE, D = {}, me = Cast.piece('michalkit'); let geo = null, M = null, maps = null;
  const bytes = Cast.bytes, pic = (s, srgb) => new Promise((ok, no) => { const i = new Image(); i.onload = () => { const t = new T.Texture(i); if (srgb) t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; t.needsUpdate = true; ok(t); }; i.onerror = no; i.src = s; });
  const build = async () => {
    Object.assign(D, await Cast.get('michalkit')); const q = new Uint16Array(bytes(D.p).buffer), p = new Float32Array(q.length), n = new Int8Array(bytes(D.n).buffer); for (let i = 0; i < q.length; i++) p[i] = (q[i] / 65535 * D.sp + D.lo[i % 3]) * .03;
    const nn = new Float32Array(n.length); for (let i = 0; i < n.length; i++) nn[i] = n[i] / 127;
    geo = new T.BufferGeometry(); geo.setAttribute('position', new T.BufferAttribute(p, 3)); geo.setAttribute('normal', new T.BufferAttribute(nn, 3)); geo.setAttribute('uv', new T.BufferAttribute(new Uint16Array(bytes(D.u).buffer), 2, true)); geo.setIndex(new T.BufferAttribute(new Uint16Array(bytes(D.t).buffer), 1)); geo.addGroup(0, D.wood * 3, 0); geo.addGroup(D.wood * 3, geo.index.count - D.wood * 3, 1); geo.dispose = () => {};
    const [map, normalMap] = await Promise.all([pic(D.col, true), pic(D.nor)]); maps = { map, normalMap, normalScale: new T.Vector2(1, 1) };
  };
  const mats = () => [new T.MeshStandardMaterial({ ...maps, roughness: .7, envMapIntensity: 1.25 }), new T.MeshStandardMaterial({ ...maps, roughness: .5, metalness: .6, envMapIntensity: 1.6 })];
  let body = null; me.load = async () => { await Promise.all([build(), RobeKit.load()]); M = mats(); body = () => RobeKit.make('michal', { parts: [], ownFace: true, robe: [.60, .060, .165], trim: [.80, .40, .045], cloak: [.10, .02, .25] }).children[0]; me.M = M; me.ready = true; };
  me.piece = () => { const g = new T.Group(), own = new T.Mesh(geo, M); own.castShadow = own.receiveShadow = true; for (const o of [body(), own]) { o.scale.setScalar(1.1); o.position.y = .004; g.add(o); } g.scale.setScalar(.95); const k = new T.Group(); k.add(g); return k; };
  me.load = Cast.once(me.load, D);
  return me;
})();
