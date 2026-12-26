// The lens: the board is seen as if through a camera close to a real tabletop. What lies beyond the board falls out of focus, and flames glow.
// The board itself always stays sharp. The finished picture is copied, softened at a quarter of its size, and laid back only where it is wanted.
const Lens = (R => {
  const T = THREE, cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new T.Mesh(new T.PlaneGeometry(2, 2)), scene = new T.Scene(); quad.frustumCulled = false; scene.add(quad);
  const VS = 'varying vec2 u; void main(){ u = uv; gl_Position = vec4(position.xy, 0., 1.); }', N = 5, v = new T.Vector3(), size = new T.Vector2();
  const mat = (f, uniforms) => new T.ShaderMaterial({ vertexShader: VS, fragmentShader: 'varying vec2 u;' + f, uniforms, depthTest: false, depthWrite: false, toneMapped: false, blending: T.NoBlending });
  const small = mat('uniform sampler2D a; uniform vec2 px; void main(){ gl_FragColor = (texture2D(a, u + px * vec2(-1., -1.)) + texture2D(a, u + px * vec2(1., -1.)) + texture2D(a, u + px * vec2(-1., 1.)) + texture2D(a, u + px)) * .25; }', { a: { value: null }, px: { value: new T.Vector2() } });
  const soft = mat('uniform sampler2D a; uniform vec2 px; void main(){ vec4 c = texture2D(a, u) * .227; c += (texture2D(a, u + px * 1.385) + texture2D(a, u - px * 1.385)) * .316; c += (texture2D(a, u + px * 3.231) + texture2D(a, u - px * 3.231)) * .0703; gl_FragColor = c; }', { a: { value: null }, px: { value: new T.Vector2() } });
  // Only bright, warm light close to a flame may glow, so that crowns, tiles and yellow rings do not.
  const spark = mat(`uniform sampler2D a; uniform vec3 fire[${N}]; uniform float wide; void main(){ vec3 c = texture2D(a, u).rgb; float m = 0.; for (int i = 0; i < ${N}; i++) { vec2 d = (u - fire[i].xy) * vec2(wide, 1.); m = max(m, fire[i].z > 0. ? smoothstep(1., .45, length(d) / fire[i].z) : 0.); } gl_FragColor = vec4(c * m * smoothstep(.72, .98, c.r) * smoothstep(.12, .42, c.r - c.b), 1.); }`, { a: { value: null }, fire: { value: Array.from({ length: N }, () => new T.Vector3()) }, wide: { value: 1 } });
  const lay = mat('uniform sampler2D a, b, c, g; uniform vec4 edge[4]; uniform float wide; void main(){ float k = 0.; for (int i = 0; i < 4; i++) k = max(k, (dot(vec2(u.x * wide, u.y), edge[i].xy) - edge[i].z) / edge[i].w); k = clamp(k, 0., 1.); vec4 s = texture2D(a, u); s = mix(s, texture2D(b, u), smoothstep(0., .4, k)); s = mix(s, texture2D(c, u), smoothstep(.3, 1., k)); vec3 l = texture2D(g, u).rgb * vec3(1.15, .92, .7); gl_FragColor = vec4(s.rgb + l * (1. - s.rgb * .55), s.a); }', { a: { value: null }, b: { value: null }, c: { value: null }, g: { value: null }, edge: { value: Array.from({ length: 4 }, () => new T.Vector4()) }, wide: { value: 1 } });
  let full, W = 0, H = 0, t = {};
  const make = (w, h) => new T.WebGLRenderTarget(Math.max(1, w | 0), Math.max(1, h | 0), { depthBuffer: false, minFilter: T.LinearFilter, magFilter: T.LinearFilter });
  const draw = (m, to) => { quad.material = m; R.setRenderTarget(to); R.render(scene, cam); };
  const blur = (from, via, to, k) => { soft.uniforms.a.value = from.texture; soft.uniforms.px.value.set(k / from.width, 0); draw(soft, via); soft.uniforms.a.value = via.texture; soft.uniforms.px.value.set(0, k / via.height); draw(soft, to); };
  const at = new T.Vector2();
  function apply(view, box, fires) { // box: half the board's width and its middle; fires: things that burn
    R.getDrawingBufferSize(size); if (size.x !== W || size.y !== H) { W = size.x; H = size.y; full?.dispose(); for (const k in t) t[k].dispose(); full = new T.FramebufferTexture(W, H); full.minFilter = full.magFilter = T.LinearFilter; const w = W / 4, h = H / 4; t = { b: make(w, h), b2: make(w, h), c: make(w / 2, h / 2), c2: make(w / 2, h / 2), g: make(w / 2, h / 2), g2: make(w / 2, h / 2) }; }
    const auto = R.shadowMap.needsUpdate; R.copyFramebufferToTexture(at, full);
    small.uniforms.a.value = full; small.uniforms.px.value.set(1 / W, 1 / H); draw(small, t.b2);
    const F = spark.uniforms.fire.value; let n = 0; spark.uniforms.wide.value = W / H; for (const o of fires) { if (n >= N) break; o.getWorldPosition(v); v.y += o.userData.fire ? .35 : .75; const d = v.distanceTo(view.position); v.project(view); if (v.z > 1) continue; F[n++].set(v.x / 2 + .5, v.y / 2 + .5, (o.userData.fire ? .95 : .62) / (2 * Math.tan(view.fov * Math.PI / 360) * d)); } for (; n < N; n++) F[n].z = 0;
    spark.uniforms.a.value = t.b2.texture; draw(spark, t.g2); blur(t.g2, t.g, t.g2, 1.4); blur(t.g2, t.g, t.g2, 2.6); blur(t.g2, t.g, t.g2, 4);
    blur(t.b2, t.b, t.b2, 1); small.uniforms.a.value = t.b2.texture; small.uniforms.px.value.set(1 / t.b2.width, 1 / t.b2.height); draw(small, t.c2); blur(t.c2, t.c, t.c2, 1.2); blur(t.c2, t.c, t.c2, 2);
    // The four sides of the board as they stand on the screen: how far a point lies outside them is how soft it becomes.
    const wide = W / H, P = [[-1, -1, 1.05], [1, -1, 1.05], [1, 1, -1.3], [-1, 1, -1.3]].map(([x, z, y]) => { v.set(x * (box.half + .3), y, box.z + z * (box.half + .3)).project(view); return [(v.x / 2 + .5) * wide, v.y / 2 + .5]; }), mx = P.reduce((a, p) => a + p[0] / 4, 0), my = P.reduce((a, p) => a + p[1] / 4, 0);
    P.forEach((a, i) => { const b = P[(i + 1) % 4]; let x = b[1] - a[1], y = a[0] - b[0]; const l = Math.hypot(x, y) || 1; x /= l; y /= l; let d = x * a[0] + y * a[1]; if (x * mx + y * my > d) { x = -x; y = -y; d = -d; } lay.uniforms.edge.value[i].set(x, y, d, i % 2 ? .3 : .15); });
    const L = lay.uniforms; L.wide.value = wide; L.a.value = full; L.b.value = t.b2.texture; L.c.value = t.c2.texture; L.g.value = t.g2.texture; draw(lay, null); R.shadowMap.needsUpdate = auto;
  }
  return { apply };
});
