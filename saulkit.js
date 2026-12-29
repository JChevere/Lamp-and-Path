// King Saul (1 Samuel 18:10, 26:7), awake on his throne and asleep in the camp. One head and one spear for both. Made by hair/saul.py, bake.py and packkit.py.
const SaulKit = (() => {
  const T = THREE, D = {}, me = Cast.piece('saulkit'); let base = null, maps = null, going = null;
  const bytes = Cast.bytes, pic = (s, srgb) => new Promise((ok, no) => { const i = new Image(); i.onload = () => { const t = new T.Texture(i); if (srgb) t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; t.needsUpdate = true; ok(t); }; i.onerror = no; i.src = s; });
  me.load = () => going ||= (async () => {
    Object.assign(D, await Cast.get('saulkit')); const q = new Uint16Array(bytes(D.p).buffer), p = new Float32Array(q.length), n = new Int8Array(bytes(D.n).buffer), nn = new Float32Array(n.length), m = bytes(D.m); for (let i = 0; i < q.length; i++) { p[i] = (q[i] / 65535 * D.sp + D.lo[i % 3]) * .03; nn[i] = n[i] / 127; }
    base = { position: new T.BufferAttribute(p, 3), normal: new T.BufferAttribute(nn, 3), uv: new T.BufferAttribute(new Uint16Array(bytes(D.u).buffer), 2, true), zone: new T.BufferAttribute(Float32Array.from(m), 1), index: new Uint16Array(bytes(D.t).buffer) };
    const [map, normalMap] = await Promise.all([pic(D.col, true), pic(D.nor)]); maps = { map, normalMap, normalScale: new T.Vector2(1, 1) }; me.ready = true;
  })();
  // Each part is its own piece of wood, so that one head and one spear serve both scenes. at: millimetres.
  const geos = {}, part = (name, { at = [0, 0, 0], s = 1, rx = 0, rz = 0, tuck = false } = {}) => { M ||= [new T.MeshStandardMaterial({ ...maps, roughness: .7, envMapIntensity: 1.25 }), new T.MeshStandardMaterial({ ...maps, roughness: .5, metalness: .6, envMapIntensity: 1.6 })];
    const g = geos[name + tuck] ||= (() => { const g = new T.BufferGeometry(), r = D.parts[name], I = [...base.index.subarray(r[0], r[0] + r[1]), ...base.index.subarray(r[2], r[2] + r[3])], N = new Map(), P = [], Q = [], U = [], J = [];
      for (const i of I) { let k = N.get(i); if (k === undefined) { N.set(i, k = N.size); let x = base.position.getX(i), y = base.position.getY(i), z = base.position.getZ(i); if (tuck && z > .06) z = .06 + (z - .06) * (1 - .72 * Math.min(1, Math.max(0, (.315 - y) / .315))); P.push(x, y, z); Q.push(base.normal.getX(i), base.normal.getY(i), base.normal.getZ(i)); U.push(base.uv.array[i * 2], base.uv.array[i * 2 + 1]); } J.push(k); }
      g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(Q, 3)); g.setAttribute('uv', new T.BufferAttribute(Uint16Array.from(U), 2, true)); g.setIndex(J); g.addGroup(0, r[1], 0); if (r[3]) g.addGroup(r[1], r[3], 1); g.dispose = () => {}; return g; })();
    const o = new T.Mesh(g, r3(name) ? M : M[0]); o.castShadow = o.receiveShadow = true; o.position.set(...at.map(v => v * .03)); o.scale.setScalar(s); o.rotation.set(rx, 0, rz); return o; };
  let M = null; const r3 = name => D.parts[name][3] > 0, up = (...a) => { const g = new T.Group(), k = new T.Group(); k.add(...a); k.scale.setScalar(1.1); g.add(k); return g; };
  me.throne = () => up(part('throne'), part('head', { at: [0, 28.9, 2.9] }), part('spear', { s: .84, rz: -Math.PI / 2 + .03, at: [-22.5, 26.9, 12.4] }));
  me.asleep = () => up(part('bed'), part('head', { tuck: true, rx: -1.32, at: [0, 12.6, -2.6] }), part('spear', { at: [19.5, -3, -18] }));
  me.load = Cast.once(me.load, D);
  return me;
})();
