// The gold guard on patrol, whole figure in smooth wood, as a single piece. Made by hair/david.py, redlegs.py, longhair.py, bake.py and pack.py.
const GoldGuard = (() => {
  const T = THREE, D = {}, me = Cast.piece('goldguard'); let geo = null, M = null;
  const bytes = Cast.bytes, pic = (s, srgb) => new Promise((ok, no) => { const i = new Image(); i.onload = () => { const t = new T.Texture(i); if (srgb) t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; t.needsUpdate = true; ok(t); }; i.onerror = no; i.src = s; });
  me.load = async () => {
    Object.assign(D, await Cast.get('goldguard')); const q = new Uint16Array(bytes(D.p).buffer), p = new Float32Array(q.length), n = new Int8Array(bytes(D.n).buffer); for (let i = 0; i < q.length; i++) p[i] = (q[i] / 65535 * D.sp + D.lo[i % 3]) * .03;
    const nn = new Float32Array(n.length); for (let i = 0; i < n.length; i++) nn[i] = n[i] / 127;
    geo = new T.BufferGeometry(); geo.setAttribute('position', new T.BufferAttribute(p, 3)); geo.setAttribute('normal', new T.BufferAttribute(nn, 3)); geo.setAttribute('uv', new T.BufferAttribute(new Uint16Array(bytes(D.u).buffer), 2, true)); geo.setIndex(new T.BufferAttribute(new Uint16Array(bytes(D.t).buffer), 1)); geo.addGroup(0, D.wood * 3, 0); geo.addGroup(D.wood * 3, geo.index.count - D.wood * 3, 1); geo.dispose = () => {};
    const [map, normalMap] = await Promise.all([pic(D.col, true), pic(D.nor)]), k = { map, normalMap, normalScale: new T.Vector2(1, 1) };
    M = [new T.MeshStandardMaterial({ ...k, roughness: .7, envMapIntensity: 1.25 }), new T.MeshStandardMaterial({ ...k, roughness: .5, metalness: .6, envMapIntensity: 1.6 })]; me.M = M; me.ready = true;
  };
  me.pawn = () => { const m = new T.Mesh(geo, M); m.castShadow = m.receiveShadow = true; return m; };
  me.piece = foot => { const g = new T.Group(), b = me.pawn(); b.scale.setScalar(1.1); b.position.y = .004; g.add(b); return g; };
  me.load = Cast.once(me.load, D);
  return me;
})();
