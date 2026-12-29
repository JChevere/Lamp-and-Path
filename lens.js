// The glow of flames. The finished picture is copied, softened at a quarter of its size, and the soft light is laid back over it.
const Lens = (R => {
  const T = THREE, cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new T.Mesh(new T.PlaneGeometry(2, 2)), scene = new T.Scene(); quad.frustumCulled = false; scene.add(quad);
  const VS = 'varying vec2 u; void main(){ u = uv; gl_Position = vec4(position.xy, 0., 1.); }', N = 5, v = new T.Vector3(), size = new T.Vector2();
  const mat = (f, uniforms) => new T.ShaderMaterial({ vertexShader: VS, fragmentShader: 'varying vec2 u;' + f, uniforms, depthTest: false, depthWrite: false, toneMapped: false, blending: T.NoBlending });
  const small = mat('uniform sampler2D a; uniform vec2 px; void main(){ gl_FragColor = (texture2D(a, u + px * vec2(-1., -1.)) + texture2D(a, u + px * vec2(1., -1.)) + texture2D(a, u + px * vec2(-1., 1.)) + texture2D(a, u + px)) * .25; }', { a: { value: null }, px: { value: new T.Vector2() } });
  const soft = mat('uniform sampler2D a; uniform vec2 px; void main(){ vec4 c = texture2D(a, u) * .227; c += (texture2D(a, u + px * 1.385) + texture2D(a, u - px * 1.385)) * .316; c += (texture2D(a, u + px * 3.231) + texture2D(a, u - px * 3.231)) * .0703; gl_FragColor = c; }', { a: { value: null }, px: { value: new T.Vector2() } });
  // Only bright, warm light close to a flame may glow, so that crowns, tiles and yellow rings do not.
  const spark = mat(`uniform sampler2D a; uniform vec3 fire[${N}]; uniform float wide; void main(){ vec3 c = texture2D(a, u).rgb; float m = 0.; for (int i = 0; i < ${N}; i++) { vec2 d = (u - fire[i].xy) * vec2(wide, 1.); m = max(m, fire[i].z > 0. ? smoothstep(1., .45, length(d) / fire[i].z) : 0.); } gl_FragColor = vec4(c * m * smoothstep(.72, .98, c.r) * smoothstep(.12, .42, c.r - c.b), 1.); }`, { a: { value: null }, fire: { value: Array.from({ length: N }, () => new T.Vector3()) }, wide: { value: 1 } });
  const lay = mat('uniform sampler2D a, g, ao, air; uniform float on; void main(){ vec4 s = texture2D(a, u); vec3 l = texture2D(g, u).rgb * vec3(1.15, .92, .7); if (on > .5) { float k = texture2D(ao, u).r; s.rgb *= mix(vec3(.30, .22, .40), vec3(1.), mix(k, 1., smoothstep(.75, 1., s.r) * smoothstep(.1, .4, s.r - s.b) * .8)); vec3 m = texture2D(air, u).rgb; s.rgb = mix(s.rgb * s.rgb * (1.6 - .6 * s.rgb), s.rgb, .80); s.rgb += m * (.25 + s.rgb * 1.1) * (1. - s.rgb * .6); } gl_FragColor = vec4(s.rgb + l * (1. - s.rgb * .55), s.a); }', { a: { value: null }, g: { value: null }, ao: { value: null }, air: { value: null }, on: { value: 0 } });
  let full, W = 0, H = 0, t = {};
  const make = (w, h) => new T.WebGLRenderTarget(Math.max(1, w | 0), Math.max(1, h | 0), { depthBuffer: false, minFilter: T.LinearFilter, magFilter: T.LinearFilter });
  const draw = (m, to) => { quad.material = m; R.setRenderTarget(to); R.render(scene, cam); };
  const blur = (from, via, to, k) => { soft.uniforms.a.value = from.texture; soft.uniforms.px.value.set(k / from.width, 0); draw(soft, via); soft.uniforms.a.value = via.texture; soft.uniforms.px.value.set(0, k / via.height); draw(soft, to); };
  const at = new T.Vector2();
  function apply(view, fires, air) { // fires: things that burn
    R.getDrawingBufferSize(size); if (size.x !== W || size.y !== H) { W = size.x; H = size.y; full?.dispose(); for (const k in t) t[k].dispose(); full = new T.FramebufferTexture(W, H); full.minFilter = full.magFilter = T.LinearFilter; const w = W / 4, h = H / 4; t = { b2: make(w, h), g: make(w / 2, h / 2), g2: make(w / 2, h / 2) }; }
    const auto = R.shadowMap.needsUpdate; R.copyFramebufferToTexture(at, full);
    small.uniforms.a.value = full; small.uniforms.px.value.set(1 / W, 1 / H); draw(small, t.b2);
    const F = spark.uniforms.fire.value; let n = 0; spark.uniforms.wide.value = W / H; for (const o of fires) { if (n >= N) break; const fl = o.userData.flame; (fl || o).getWorldPosition(v); v.y += fl ? .16 * o.scale.y : o.userData.fire ? .35 : .75; const d = v.distanceTo(view.position); v.project(view); if (v.z > 1) continue; F[n++].set(v.x / 2 + .5, v.y / 2 + .5, (fl ? .27 * o.scale.y : o.userData.fire ? .95 : .62) / (2 * Math.tan(view.fov * Math.PI / 360) * d)); } for (; n < N; n++) F[n].z = 0;
    spark.uniforms.a.value = t.b2.texture; draw(spark, t.g2); blur(t.g2, t.g, t.g2, 1.4); blur(t.g2, t.g, t.g2, 2.6); blur(t.g2, t.g, t.g2, 4);
    const L = lay.uniforms; L.a.value = full; L.on.value = air?.ao ? 1 : 0; L.ao.value = air?.ao || null; L.air.value = air?.air || null; L.g.value = t.g2.texture; draw(lay, null); R.shadowMap.needsUpdate = auto;
  }
  return { apply };
});
