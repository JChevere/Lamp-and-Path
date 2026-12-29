// The body that Saul's standing guards share (stand, legs, tunic, straps, scales, neck, face, hair). Painted once with a blank team colour; dress() puts in the colours. Made by hair/family.py, bake.py and packfam.py.
const SaulBody = (() => {
  const T = THREE, D = {}, me = Cast.piece('saulbody'); let geo = null, M = null, maps = null;
  const bytes = Cast.bytes, pic = (s, srgb) => new Promise((ok, no) => { const i = new Image(); i.onload = () => { const t = new T.Texture(i); if (srgb) t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; t.needsUpdate = true; ok(t); }; i.onerror = no; i.src = s; });
  const build = async () => {
    Object.assign(D, await Cast.get('saulbody')); const q = new Uint16Array(bytes(D.p).buffer), p = new Float32Array(q.length), n = new Int8Array(bytes(D.n).buffer); for (let i = 0; i < q.length; i++) p[i] = (q[i] / 65535 * D.sp + D.lo[i % 3]) * .03;
    const nn = new Float32Array(n.length); for (let i = 0; i < n.length; i++) nn[i] = n[i] / 127;
    geo = new T.BufferGeometry(); geo.setAttribute('position', new T.BufferAttribute(p, 3)); geo.setAttribute('normal', new T.BufferAttribute(nn, 3)); geo.setAttribute('uv', new T.BufferAttribute(new Uint16Array(bytes(D.u).buffer), 2, true)); geo.setIndex(new T.BufferAttribute(new Uint16Array(bytes(D.t).buffer), 1)); geo.addGroup(0, D.wood * 3, 0); geo.addGroup(D.wood * 3, geo.index.count - D.wood * 3, 1); geo.dispose = () => {};
    const [map, normalMap] = await Promise.all([pic(D.col, true), pic(D.nor)]); maps = { map, normalMap, normalScale: new T.Vector2(1, 1) };
  };
  const mats = () => [new T.MeshStandardMaterial({ ...maps, roughness: .7, envMapIntensity: 1.25 }), new T.MeshStandardMaterial({ ...maps, roughness: .5, metalness: .6, envMapIntensity: 1.6 })];
  let going = null; me.load = () => going ||= build().then(() => {
    const m = bytes(D.m), k = new Float32Array(m.length * 3); for (let i = 0; i < m.length; i++) if (m[i]) k[i * 3 + m[i] - 1] = 1; // which points are team paint, skin, hair
    geo.setAttribute('kind', new T.BufferAttribute(k, 3)); me.ready = true;
  });
  // In the picture, team paint is kept as two amounts: red holds the paint, green the bare wood that shows at worn edges.
  me.dress = (team, skin, hair) => { const M = mats(); M[0].onBeforeCompile = s => {
    s.uniforms.uTeam = { value: new T.Vector3(...team) }; s.uniforms.uSkin = { value: new T.Vector3(...skin) }; s.uniforms.uHair = { value: new T.Vector3(...hair) };
    s.vertexShader = 'attribute vec3 kind; varying vec3 vKind;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vKind = kind;');
    s.fragmentShader = 'uniform vec3 uTeam, uSkin, uHair; varying vec3 vKind;\n' + s.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
      { vec3 c = diffuseColor.rgb; float w = c.g / .46, a = max(0., c.r - .95 * w) / .45; c = mix(c, uTeam * a + vec3(.95, .46, .16) * w, vKind.x); diffuseColor.rgb = c * mix(vec3(1.), uSkin, vKind.y) * mix(vec3(1.), uHair, vKind.z); }`); }; M[0].customProgramCacheKey = () => 'shared body'; return () => { const o = new T.Mesh(geo, M); o.castShadow = o.receiveShadow = true; return o; }; };
  me.load = Cast.once(me.load, D);
  return me;
})();
