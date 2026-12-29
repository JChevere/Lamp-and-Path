// Light: soft shadows that widen with distance, ambient occlusion (corners and contact points darken), and light you can see in the air.
// The costly part is worked out at a lower size, and only again when the camera or a piece moves.
const Light = (() => {
  const T = THREE;
  // Soft shadows: first find how far away the thing casting the shadow is, then blur by that much. Close to its foot a shadow stays crisp.
  const C = T.ShaderChunk, key = 'shadowmap_pars_fragment', a = C[key].indexOf('#if defined( SHADOWMAP_TYPE_PCF )'), b = C[key].indexOf('#elif defined( SHADOWMAP_TYPE_PCF_SOFT )');
  if (a > 0 && b > a) C[key] = C[key].slice(0, a) + `#if defined( SHADOWMAP_TYPE_PCF )
      float ang = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) * 6.2831853, wide = shadowRadius * .0032, far = 0., hits = 0.;
      for (int i = 0; i < 8; i++) { float r = sqrt((float(i) + .5) / 8.) * wide, th = float(i) * 2.3999632 + ang, z = unpackRGBAToDepth(texture2D(shadowMap, shadowCoord.xy + vec2(cos(th), sin(th)) * r)); if (z < shadowCoord.z) { far += z; hits += 1.; } }
      if (hits < .5) { shadow = 1.; } else {
        float gap = max(0., shadowCoord.z - far / hits), soft = clamp(gap * .10 + .0008, .0009, wide); shadow = 0.;
        for (int i = 0; i < 14; i++) { float r = sqrt((float(i) + .5) / 14.) * soft, th = float(i) * 2.3999632 + ang; shadow += texture2DCompare(shadowMap, shadowCoord.xy + vec2(cos(th), sin(th)) * r, shadowCoord.z); }
        shadow /= 14.;
      }
    ` + C[key].slice(b);
  return R => {
    const cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1), quad = new T.Mesh(new T.PlaneGeometry(2, 2)), flat = new T.Scene(); quad.frustumCulled = false; flat.add(quad);
    const N = 5, size = new T.Vector2(), v = new T.Vector3(), last = new T.Matrix4(), M = new T.Matrix4(), plain = new T.MeshBasicMaterial({ colorWrite: false, side: T.DoubleSide });
    const mat = (f, uniforms) => new T.ShaderMaterial({ vertexShader: 'varying vec2 u; void main(){ u = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: '#include <packing>\nvarying vec2 u; uniform sampler2D dep; uniform mat4 inv;\nvec3 at(vec2 q){ vec4 p = inv * vec4(vec3(q, texture2D(dep, q).r) * 2. - 1., 1.); return p.xyz / p.w; }\n' + f, uniforms: { dep: { value: null }, inv: { value: new T.Matrix4() }, ...uniforms }, depthTest: false, depthWrite: false, toneMapped: false, blending: T.NoBlending });
    const shade = mat(`uniform vec2 px; uniform float scale;
      void main(){ vec3 p = at(u), dx1 = at(u + vec2(px.x, 0.)) - p, dx2 = p - at(u - vec2(px.x, 0.)), dy1 = at(u + vec2(0., px.y)) - p, dy2 = p - at(u - vec2(0., px.y));
        vec3 n = normalize(cross(abs(dx1.z) < abs(dx2.z) ? dx1 : dx2, abs(dy1.z) < abs(dy2.z) ? dy1 : dy2)); float sum = 0., R = .78, turn = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) * 6.2831853;
        for (int i = 0; i < 14; i++) { float k = (float(i) + .5) / 14., th = float(i) * 2.3999632 + turn; vec2 o = vec2(cos(th), sin(th)) * k * R * scale / -p.z; o.x *= px.x / px.y; vec3 d = at(u + o) - p; float q = dot(d, d), w = max(0., 1. - q / (R * R)); sum += max(0., dot(d, n) - .018 * -p.z * .12) / sqrt(q + .0009) * w; }
        gl_FragColor = vec4(clamp(1. - sum / 14. * 6.2, 0., 1.), fract(-p.z * .125), -p.z / 64., 1.); }`, { px: { value: new T.Vector2() }, scale: { value: 1 } });
    const calm = mat('uniform sampler2D a; uniform vec2 px; void main(){ vec4 c = texture2D(a, u); float s = 0., w = 0.; for (int i = -3; i <= 3; i++) { vec4 q = texture2D(a, u + px * float(i)); float k = exp(-float(i * i) * .14) * max(.0005, 1. - abs(q.b - c.b) * 420.); s += q.r * k; w += k; } gl_FragColor = vec4(s / w, c.gba); }', { a: { value: null }, px: { value: new T.Vector2() } });
    // Light in the air: walk from the eye to the thing it sees, and add up the light met on the way: four slanting shafts from behind the board, and the glow around every flame.
    const beams = mat(`uniform mat4 toWorld; uniform vec4 ray[4]; uniform vec3 fire[${N}]; uniform float fireOn[${N}]; uniform float time; uniform vec3 tint;
      // Each beam is an endless soft column slanting down from a window high in the room, so it never starts in mid-air. Its glow along the line of sight is exact, no stepping.
      float erfish(float x){ return tanh(1.2 * x); }
      void main(){ vec3 e = (toWorld * vec4(0., 0., 0., 1.)).xyz, w = (toWorld * vec4(at(u), 1.)).xyz, d = w - e; float L = length(d); d /= L; const vec3 D = vec3(-.62, .62, -.48); vec3 c = vec3(0.); float k = dot(d, D), sn2 = max(1e-4, 1. - k * k), sn = sqrt(sn2), side = smoothstep(.0, .3, sn2);
        for (int j = 0; j < 4; j++) { vec3 o = e - vec3(ray[j].x, 0., ray[j].y); float a = dot(d, o), b = dot(D, o), tc = (k * b - a) / sn2, sc = b + k * tc; vec3 gap = o + d * tc - D * sc; float high = clamp(b + k * clamp(tc, 0., L), 0., 14.), r = ray[j].z * (1. + .035 * high), s = r / sn, live = ray[j].w * (.86 + .14 * sin(time * .35 + float(j) * 2.1));
          float seen = .5 * (erfish((L - tc) / s) + erfish(tc / s)), glow = exp(-dot(gap, gap) / (r * r)) * s * 1.772 * seen * mix(.45, 1., smoothstep(0., 4., high)); c += tint * glow / (1. + glow * .6) * live * 1.15 * side; // looking straight down a beam it thins away instead of flaring
          vec3 q = w - vec3(ray[j].x, 0., ray[j].y); q -= D * dot(q, D); c += tint * exp(-dot(q, q) / (ray[j].z * ray[j].z * 1.6)) * live * smoothstep(3., .6, w.y) * smoothstep(-.5, 0., w.y) * .13; }
        for (int i = 0; i < ${N}; i++) { if (fireOn[i] < .1) continue; vec3 o = fire[i] - e; float b = dot(o, d), h = sqrt(max(.02, dot(o, o) - b * b)); float s = (atan((L - b) / h) + atan(b / h)) / h; c += vec3(1., .62, .28) * s * .05 * fireOn[i] * smoothstep(2.6, .1, h); }
        gl_FragColor = vec4(min(c, vec3(.6)), 1.); }`, { ray: { value: [[-2.7, -.3, .30, .8], [-.4, .9, .20, 1], [1.5, -.5, .36, .62], [3.2, 1.3, .20, .9]].map(a => new T.Vector4(...a)) }, toWorld: { value: new T.Matrix4() }, fire: { value: Array.from({ length: N }, () => new T.Vector3()) }, fireOn: { value: new Array(N).fill(0) }, time: { value: 0 }, tint: { value: new T.Color() } });
    const blur = mat('uniform sampler2D a; uniform vec2 px; void main(){ vec4 c = texture2D(a, u) * .227; c += (texture2D(a, u + px * 1.385) + texture2D(a, u - px * 1.385)) * .316; c += (texture2D(a, u + px * 3.231) + texture2D(a, u - px * 3.231)) * .0703; gl_FragColor = c; }', { a: { value: null }, px: { value: new T.Vector2() } });
    let t = null, W = 0, H = 0, tick = 0; const make = (w, h, o = {}) => new T.WebGLRenderTarget(Math.max(1, w | 0), Math.max(1, h | 0), { depthBuffer: false, minFilter: T.LinearFilter, magFilter: T.LinearFilter, ...o });
    const draw = (m, to) => { quad.material = m; R.setRenderTarget(to); R.render(flat, cam); };
    const me = { ao: null, air: null }, warm = new T.Color('#ffd9a8');
    me.update = (scene, view, moon, fires, moved) => {
      R.getDrawingBufferSize(size); if (size.x !== W || size.y !== H) { W = size.x; H = size.y; if (t) { t.d.depthTexture.dispose(); for (const k in t) t[k].dispose(); } const w = W / 2, h = H / 2; t = { d: make(w, h, { depthBuffer: true, minFilter: T.NearestFilter, magFilter: T.NearestFilter }), a: make(w, h), b: make(w, h), c: make(W / 4, H / 4), e: make(W / 4, H / 4) }; t.d.depthTexture = new T.DepthTexture(t.d.width, t.d.height, T.UnsignedIntType); t.d.depthTexture.minFilter = t.d.depthTexture.magFilter = T.NearestFilter; last.identity(); }
      M.multiplyMatrices(view.projectionMatrix, view.matrixWorldInverse); const same = M.elements.every((x, i) => Math.abs(x - last.elements[i]) < 1e-5); if (same && !moved && ++tick % 6) return; last.copy(M);
      if (!moon.shadow.map) return; const auto = R.shadowMap.needsUpdate, bg = scene.background, hid = []; R.shadowMap.needsUpdate = false;
      scene.traverseVisible(o => { if (o.isSprite || o.isPoints || o.isLine || o.isMesh && (Array.isArray(o.material) ? o.material[0] : o.material).transparent) hid.push(o); }); for (const o of hid) o.visible = false;
      scene.overrideMaterial = plain; scene.background = null; R.setRenderTarget(t.d); R.clear(); R.render(scene, view); scene.overrideMaterial = null; scene.background = bg; for (const o of hid) o.visible = true;
      for (const m of [shade, beams]) { m.uniforms.dep.value = t.d.depthTexture; m.uniforms.inv.value.copy(view.projectionMatrixInverse); }
      shade.uniforms.px.value.set(1 / t.a.width, 1 / t.a.height); shade.uniforms.scale.value = view.projectionMatrix.elements[5] / 2; draw(shade, t.a);
      calm.uniforms.a.value = t.a.texture; calm.uniforms.px.value.set(1 / t.a.width, 0); draw(calm, t.b); calm.uniforms.a.value = t.b.texture; calm.uniforms.px.value.set(0, 1 / t.a.height); draw(calm, t.a);
      const B = beams.uniforms; B.toWorld.value.copy(view.matrixWorld); B.time.value = performance.now() / 1000; B.tint.value.copy(moon.color).lerp(warm, .45); let n = 0; for (const o of fires) { if (n >= N) break; const fl = o.userData.flame; (fl || o).getWorldPosition(v); v.y += fl ? .2 : o.userData.fire ? .35 : .75; B.fire.value[n].copy(v); B.fireOn.value[n++] = fl ? .45 : 1; } for (; n < N; n++) B.fireOn.value[n] = 0; draw(beams, t.c);
      for (const k of [.9]) { blur.uniforms.a.value = t.c.texture; blur.uniforms.px.value.set(k / t.c.width, 0); draw(blur, t.e); blur.uniforms.a.value = t.e.texture; blur.uniforms.px.value.set(0, k / t.c.height); draw(blur, t.c); }
      me.ao = t.a.texture; me.air = t.c.texture; R.setRenderTarget(null); R.shadowMap.needsUpdate = auto;
    };
    // The mirror: the scene seen from under the floor, small and soft. Drawn again only when something moves, or now and then for the flames.
    const twin = new T.PerspectiveCamera(), at = new T.Vector3(), way = new T.Vector3(), look = new T.Vector3(), old = new T.Matrix4(), B4 = new T.Matrix4().set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1), edge = new T.Plane(), mirP = new T.Matrix4(); let pool = null, count = 0;
    me.mirror = (scene, view, floor, moved, on) => {
      const u = floor.userData.polish; u.mirOn.value = on ? 1 : 0; if (!on) return; const y = floor.getWorldPosition(v).y + (floor.userData.y || 0);
      M.multiplyMatrices(view.projectionMatrix, view.matrixWorldInverse); if (pool && !moved && M.elements.every((x, i) => Math.abs(x - old.elements[i]) < 1e-5) && ++count % 8) return; old.copy(M);
      R.getDrawingBufferSize(size); const w = Math.max(1, size.x / 3 | 0), h = Math.max(1, size.y / 3 | 0); if (!pool || u.mir.value !== pool.texture || pool.width !== w || pool.height !== h) { pool?.dispose(); pool = new T.WebGLRenderTarget(w, h, { type: T.HalfFloatType, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter, magFilter: T.LinearFilter }); u.mir.value = pool.texture; u.mirPx.value.set(1 / w, 1 / h); }
      at.setFromMatrixPosition(view.matrixWorld); view.getWorldDirection(way); look.copy(at).add(way); at.y = 2 * y - at.y; look.y = 2 * y - look.y; twin.up.set(0, 1, 0).applyQuaternion(view.quaternion); twin.up.y *= -1; twin.up.negate(); twin.position.copy(at); twin.lookAt(look); twin.up.set(0, 1, 0);
      twin.near = view.near; twin.far = view.far; twin.projectionMatrix.copy(view.projectionMatrix); twin.projectionMatrix.elements[8] *= -1; twin.projectionMatrixInverse.copy(twin.projectionMatrix).invert(); twin.updateMatrixWorld();
      // Only what stands above the surface may show: the near edge of the view is laid along the surface itself.
      edge.set(way.set(0, 1, 0), -y).applyMatrix4(twin.matrixWorldInverse); const p = twin.projectionMatrix.elements, qx = (Math.sign(edge.normal.x) + p[8]) / p[0], qy = (Math.sign(edge.normal.y) + p[9]) / p[5], qw = (1 + p[10]) / p[14], k = 2 / (edge.normal.x * qx + edge.normal.y * qy - edge.normal.z + edge.constant * qw); mirP.copy(twin.projectionMatrix); p[2] = edge.normal.x * k; p[6] = edge.normal.y * k; p[10] = edge.normal.z * k + 1; p[14] = edge.constant * k;
      const bg = scene.background, fog = [scene.fog.near, scene.fog.far], hid = []; scene.traverseVisible(o => { if (o.isPoints) hid.push(o); }); hid.push(floor); for (const o of hid) o.visible = false; scene.background = null; scene.fog.near = 500; scene.fog.far = 900;
      const c = R.getClearAlpha(); R.setClearAlpha(0); R.setRenderTarget(pool); R.clear(); R.render(scene, twin); R.setRenderTarget(null); R.setClearAlpha(c); for (const o of hid) o.visible = true; scene.background = bg; [scene.fog.near, scene.fog.far] = fog;
      u.mirM.value.multiplyMatrices(mirP, twin.matrixWorldInverse).premultiply(B4);
    };
    return me;
  };
})();
