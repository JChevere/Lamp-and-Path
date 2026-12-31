// The Philistine archer at full draw, carved from Jorge's sheet. Made by hair/parch.py, bake.py, packarch.py and slim.py.
const GreenArcher = (() => {
  const T = THREE, D = {}, me = Cast.piece('greenarcher'); let geo = null, M = null;
  const bytes = Cast.bytes, pic = (s, srgb) => new Promise((ok, no) => { const i = new Image(); i.onload = () => { const t = new T.Texture(i); if (srgb) t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; t.needsUpdate = true; ok(t); }; i.onerror = no; i.src = s; });
  me.load = async () => {
    Object.assign(D, await Cast.get('greenarcher')); const q = new Uint16Array(bytes(D.p).buffer), p = new Float32Array(q.length), n = new Int8Array(bytes(D.n).buffer), nn = new Float32Array(n.length); for (let i = 0; i < q.length; i++) { p[i] = (q[i] / 65535 * D.sp + D.lo[i % 3]) * .03; nn[i] = n[i] / 127; }
    geo = new T.BufferGeometry(); geo.setAttribute('position', new T.BufferAttribute(p, 3)); geo.setAttribute('normal', new T.BufferAttribute(nn, 3)); geo.setAttribute('uv', new T.BufferAttribute(new Uint16Array(bytes(D.u).buffer), 2, true)); geo.setIndex(new T.BufferAttribute(new (D.big ? Uint32Array : Uint16Array)(bytes(D.t).buffer), 1)); geo.dispose = () => {};
    const [map, normalMap] = await Promise.all([pic(D.col, true), pic(D.nor)]); M = new T.MeshStandardMaterial({ map, normalMap, normalScale: new T.Vector2(1, 1), roughness: .62, envMapIntensity: 1.25 }); me.M = M; me.ready = true;
  };
  me.piece = () => { const g = new T.Group(), o = new T.Mesh(geo, M); o.castShadow = o.receiveShadow = true; o.scale.setScalar(1.1); o.position.y = .004; g.add(o); return g; };
  me.load = Cast.once(me.load, D);
  return me;
})();
