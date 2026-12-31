// Everything carved for the table: board, scenery and figures. All shapes are made here, no image files.
const Pieces = (() => {
  const T = THREE, S = 1.6; // distance between places
  const mats = {};
  const rnd = seed => () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  // One cloud-and-vein pattern, computed once. The velvet uses it for its brushed patches.
  const N = 384, field = (() => {
    const r = rnd(4711), G = 64, lat = Float32Array.from({ length: G * G }, r), f = new Float32Array(N * N * 2);
    const noise = (x, y, m) => { // repeats every m cells, so the stone has no seams
      const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v), q = (p, k) => lat[((p % m + m) % m) + ((k % m + m) % m) * G];
      return (q(i, j) * (1 - a) + q(i + 1, j) * a) * (1 - b) + (q(i, j + 1) * (1 - a) + q(i + 1, j + 1) * a) * b;
    };
    const fbm = (x, y, m) => { let s = 0, w = .5; for (let k = 0; k < 4; k++) { s += w * noise(x * m, y * m, m); m *= 2; w /= 2; } return s; };
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const u = x / N, v = y / N, a = fbm(u, v, 4), b = fbm(u + .37, v + .61, 4), i = (y * N + x) * 2;
      f[i] = Math.max(0, 1 - Math.abs(Math.sin((u * 2 + v + a * 1.9) * Math.PI)) * 9) * (.35 + b) + Math.max(0, 1 - Math.abs(Math.sin((u - v * 2 + b * 2.3) * Math.PI)) * 16) * .55; // veins
      f[i + 1] = a; // clouds
    }
    return f;
  })();
  const hex = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16));
  const paint = draw => { const cv = document.createElement('canvas'); cv.width = cv.height = N; draw(cv.getContext('2d')); const m = new T.CanvasTexture(cv); m.wrapS = m.wrapT = T.RepeatWrapping; m.colorSpace = T.SRGBColorSpace; m.anisotropy = 8; return m; };
  // Velvet: short fibres, soft patches where the nap has been brushed, and a pale sheen at a slant.
  const velvet = (c, sheen) => mats['v' + c] ||= (() => {
    const cv = document.createElement('canvas'), M = 1024, r = rnd(515), A = hex(c); cv.width = cv.height = M;
    const x = cv.getContext('2d'), im = x.createImageData(M, M);
    for (let i = 0; i < M * M; i++) { const nap = field[((((i / M | 0) * N / M) | 0) * N + ((i % M) * N / M | 0)) * 2 + 1], q = .8 + nap * .3 + (r() - .5) * .2; for (let j = 0; j < 3; j++) im.data[i * 4 + j] = Math.min(255, A[j] * q); im.data[i * 4 + 3] = 255; }
    x.putImageData(im, 0, 0);
    const map = new T.CanvasTexture(cv); map.wrapS = map.wrapT = T.RepeatWrapping; map.repeat.set(.24, .24); map.colorSpace = T.SRGBColorSpace; map.anisotropy = 8;
    return new T.MeshPhysicalMaterial({ map, bumpMap: map, bumpScale: 1.2, roughness: 1, envMapIntensity: .3, sheen: 1, sheenColor: new T.Color(sheen), sheenRoughness: .45 });
  })();
  const brass = () => mat('#d9a95c', { metalness: .8, roughness: .3, flatShading: false });
  const mat = (c, o = {}) => mats[c + JSON.stringify(o)] ||= new T.MeshStandardMaterial({ color: c, roughness: .85, flatShading: true, ...o });
  const glow = c => mats['g' + c] ||= new T.MeshBasicMaterial({ color: c });
  const mesh = (g, m, x = 0, y = 0, z = 0, sh = true) => { const o = new T.Mesh(g, m); o.position.set(x, y, z); o.castShadow = sh; o.receiveShadow = sh; return o; };
  const cone = (r, h, n = 8, r2 = 0) => new T.CylinderGeometry(r2, r, h, n);
  const ball = (r, n = 1) => new T.IcosahedronGeometry(r, n);
  const group = (...a) => { const g = new T.Group(); if (a.length) g.add(...a); return g; };
  const lathe = (pts, n = 14) => new T.LatheGeometry(pts.map(p => new T.Vector2(...p)), n);

  function slab(w, d, h, r, m) {
    const s = new T.Shape(), a = w / 2, b = d / 2;
    s.moveTo(-a + r, -b); s.lineTo(a - r, -b); s.quadraticCurveTo(a, -b, a, -b + r); s.lineTo(a, b - r); s.quadraticCurveTo(a, b, a - r, b);
    s.lineTo(-a + r, b); s.quadraticCurveTo(-a, b, -a, b - r); s.lineTo(-a, -b + r); s.quadraticCurveTo(-a, -b, -a + r, -b);
    const g = new T.ExtrudeGeometry(s, { depth: h, bevelEnabled: true, bevelSize: .06, bevelThickness: .06, bevelSegments: 2, curveSegments: 20 });
    g.rotateX(-Math.PI / 2);
    const o = mesh(g, m); return o;
  }

  // A flame cut from flat planes in bands: red at the root, orange, gold, and a pale tip. The bands meet in a zigzag.
  const flameMat = () => mats.flame ||= new T.MeshBasicMaterial({ vertexColors: true, toneMapped: false, side: T.DoubleSide });
  function flame(h, w, n = 6, tones = ['#d92414', '#ee3b16', '#ff6417', '#ff8e1f', '#ffb92e', '#ffe36b']) {
    const R0 = [[0, .5], [.13, .92], [.3, 1], [.5, .8], [.7, .47], [.86, .2], [1, 0]], C = tones.map(c => new T.Color(c)), P = [], K = [];
    const at = (j, i) => { const [y, q] = R0[j], a = i / n * 6.2832 + j * .16, zig = j && j < R0.length - 1 ? (i % 2 ? .055 : -.045) : 0; return [Math.sin(a) * q * w, (y + zig) * h, Math.cos(a) * q * w * .86]; };
    for (let j = 0; j < R0.length - 1; j++) for (let i = 0; i < n; i++) { const A = at(j, i), B = at(j, i + 1), D = at(j + 1, i), E = at(j + 1, i + 1); P.push(...A, ...B, ...E, ...A, ...E, ...D); const k = .9 + ((i * 5 + j * 3) % 7) / 7 * .2; for (let q = 0; q < 6; q++) K.push(C[j].r * k, C[j].g * k, C[j].b * k); }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('color', new T.Float32BufferAttribute(K, 3)); g.computeVertexNormals(); return mesh(g, flameMat(), 0, 0, 0, false);
  }
  // Everything see-through is worked out here number by number. It must never be drawn on a canvas: phones that guard privacy alter canvas pixels, and in thin mist that shows as coloured specks.
  const thin = (w, h, f) => { const D = new Uint8Array(w * h * 4); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const [r, g, b, a] = f((x + .5) / w, (y + .5) / h); D.set([r, g, b, Math.max(0, Math.min(255, Math.round(a * 255)))], (y * w + x) * 4); } const m = new T.DataTexture(D, w, h, T.RGBAFormat); m.magFilter = T.LinearFilter; m.minFilter = T.LinearMipmapLinearFilter; m.generateMipmaps = true; m.needsUpdate = true; return m; };
  const halo = () => mats.halo ||= (() => { const S = [[0, 255, 190, 90, .95], [.3, 255, 140, 50, .42], [.65, 255, 110, 40, .12], [1, 255, 100, 40, 0]], m = thin(128, 128, (x, y) => { const d = Math.min(1, Math.hypot(x - .5, y - .5) * 2), i = d < .3 ? 0 : d < .65 ? 1 : 2, A = S[i], B = S[i + 1], k = (d - A[0]) / (B[0] - A[0]); return [1, 2, 3, 4].map(j => A[j] + (B[j] - A[j]) * k); }); m.colorSpace = T.SRGBColorSpace; return m; })();
  // Many small soft lights or puffs drawn in one go. Sizes are in board units; px turns them into pixels.
  const px = { value: 1800 };
  const puffMap = () => mats.puff ||= (() => { const q = rnd(99), B = Array.from({ length: 26 }, () => { const a = q() * 6.28, d = Math.sqrt(q()) * 30; return [64 + Math.cos(a) * d, 64 + Math.sin(a) * d, 14 + q() * 18]; }); return thin(128, 128, (x, y) => { let clear = 1; for (const [cx, cy, r] of B) clear *= 1 - .3 * Math.max(0, 1 - Math.hypot(x * 128 - cx, y * 128 - cy) / r); return [255, 255, 255, 1 - clear]; }); })();
  function motes(n, light) { // light: glowing specks that add to the picture; otherwise soft puffs of smoke or dust
    const G = new T.BufferGeometry(), P = new Float32Array(n * 3), C = new Float32Array(n * 4), Z = new Float32Array(n * 2), at = (k, a, s) => G.setAttribute(k, new T.BufferAttribute(a, s).setUsage(T.DynamicDrawUsage)); at('position', P, 3); at('tint', C, 4); at('size', Z, 2);
    const m = mats[light ? 'motesL' : 'motesP'] ||= new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: light ? T.AdditiveBlending : T.NormalBlending, uniforms: { px, map: { value: light ? null : puffMap() } },
      vertexShader: 'uniform float px; attribute vec4 tint; attribute vec2 size; varying vec4 vT; varying float vA; void main(){ vT = tint; vA = size.y; vec4 q = modelViewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * q; gl_PointSize = tint.a <= 0. ? 0. : size.x * px / -q.z; }',
      fragmentShader: light ? 'varying vec4 vT; void main(){ float d = length(gl_PointCoord - .5) * 2.; if (d > 1.) discard; float g = pow(1. - d, 2.6) * .55 + smoothstep(.3, .1, d); gl_FragColor = vec4(mix(vT.rgb, vec3(1., .97, .85), smoothstep(.22, .02, d) * .7), g * vT.a); }'
        : 'uniform sampler2D map; varying vec4 vT; varying float vA; void main(){ vec2 u = gl_PointCoord - .5; float c = cos(vA), s = sin(vA); u = mat2(c, -s, s, c) * u; float a = texture2D(map, u + .5).a * smoothstep(.5, .36, length(u)); gl_FragColor = vec4(vT.rgb, a * vT.a); }' });
    const o = new T.Points(G, m); o.frustumCulled = false; o.renderOrder = light ? 6 : 5;
    o.userData.set = (i, x, y, z, s, r, g, b, a, turn = 0) => { P[i * 3] = x; P[i * 3 + 1] = y; P[i * 3 + 2] = z; Z[i * 2] = s; Z[i * 2 + 1] = turn; C[i * 4] = r; C[i * 4 + 1] = g; C[i * 4 + 2] = b; C[i * 4 + 3] = a; };
    o.userData.done = () => { for (const k in G.attributes) G.attributes[k].needsUpdate = true; }; return o;
  }
  // A split log: bark outside, pale wood where it was cut.
  function log(a, b, q, bark = '#6d4129') {
    const A = new T.Vector3(...a), B = new T.Vector3(...b), d = B.clone().sub(A), M = A.clone().addScaledVector(d, .55).add(new T.Vector3(.012, .006, -.01)), g = group(shaft([a, M.toArray(), b], q, q * .86, bark, 6)), u = d.clone().normalize();
    for (const [p0, s, k] of [[A, -1, .84], [B, 1, .7]]) for (const [f, c, o] of [[1, '#e6b878', .004], [.5, '#c98f50', .007]]) { const e = facets(new T.CylinderGeometry(q * k * f, q * k * f, .004, 6), c, {}, .04); e.position.copy(p0).addScaledVector(u, s * o); e.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), u); g.add(e); }
    return g;
  }
  function fire() {
    const g = new T.Group(), kit = new T.Group(), r = rnd(2026), n = 11;
    for (let i = 0; i < n; i++) { // a ring of chunky stones, each one different
      const a = i / n * 6.2832 + (r() - .5) * .16, q = .43 + (r() - .5) * .04, o = facets(new T.DodecahedronGeometry(.105 + r() * .032, 0), ['#8c8590', '#a39ba6', '#77707e'][i % 3], {}, .13); o.position.set(Math.sin(a) * q, .062, Math.cos(a) * q); o.scale.set(1.18, .8, .95); o.rotation.set(r() * .5, a + r(), r() * .5); kit.add(o);
    }
    kit.add(loft([[.004, .36, .36], [.02, .3, .3]], 11, '#33232a', {}, .15));
    for (let i = 0; i < 5; i++) { const a = i / 5 * 6.2832 + .35, h = .4 + (i % 2) * .05; kit.add(log([Math.sin(a) * .27, .035, Math.cos(a) * .27], [-Math.sin(a) * .055, h, -Math.cos(a) * .055], .042 + (i % 3) * .004, i % 2 ? '#6d4129' : '#7d4c30')); } // logs leaning together
    kit.add(log([.5, .05, .36], [.72, .055, .08], .05), log([.6, .05, .42], [.8, .05, .16], .046, '#7d4c30'), log([.57, .135, .37], [.77, .13, .13], .044)); // spare wood
    g.add(bake(kit));
    const coals = new T.Group(); for (let i = 0; i < 9; i++) { const a = r() * 6.28, q = r() * .2, o = new T.Mesh(ball(.034 + r() * .02, 0), glow(i % 3 ? '#ff6a24' : '#ffb347')); o.position.set(Math.sin(a) * q, .04, Math.cos(a) * q); coals.add(o); } g.add(coals);
    const fl = [[0, .05, 0, 1.08, .185], [-.155, .05, .1, .6, .11], [.165, .05, .06, .7, .118], [.03, .05, -.16, .62, .11]].map(([x, y, z, h, w]) => { const f = flame(h, w); f.position.set(x, y, z); g.add(f); return f; });
    const NE = 34, NS = 16, embers = motes(NE, true), smoke = motes(NS, false), seed = Array.from({ length: NE }, () => [r(), r() * 6.28, .55 + r() * .8, r()]); g.add(smoke, embers);
    const add = o => ({ map: halo(), transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false, opacity: o });
    const pool = new T.Mesh(new T.PlaneGeometry(4.4, 4.4).rotateX(-Math.PI / 2), new T.MeshBasicMaterial(add(.3))), air = new T.Sprite(new T.SpriteMaterial(add(.17))); pool.position.y = .035; air.scale.set(2.1, 2.1, 1); air.position.y = .42; g.add(pool, air);
    const light = new T.PointLight('#ffa04c', 13, 8.5, 1.45); light.position.y = 1.35; g.add(light);
    g.userData = { light, fire: true, embers, tick(u) { // flames lick and lean, sparks climb and fade, the glow breathes
      fl.forEach((f, i) => { const k = u * (5.2 + i * 1.3) + i * 2; f.scale.set(1 + Math.sin(k * 1.3) * .07, 1 + Math.sin(k) * .11 + Math.sin(k * 2.3) * .05, 1 + Math.cos(k * 1.1) * .07); f.rotation.set(Math.sin(k * .5) * .07, Math.sin(k * .23) * .5, Math.cos(k * .43) * .08); });
      seed.forEach(([f, a, v, w], i) => { // embers whirl up, cool from gold to red, and go out
        const k = (u * .23 * v + f) % 1, rr = .07 + k * (.2 + w * .42), h = a + k * (3 + w * 4), e = Math.min(1, k * 9) * (1 - k) ** .8 * (.72 + .28 * Math.sin(u * 19 * v + i));
        embers.userData.set(i, Math.sin(h) * rr + k * k * .35, .3 + k * (1.5 + w * 1.5), Math.cos(h) * rr, .085 + w * .07 - k * .03, 1, .78 - k * .5, .32 - k * .24, e); }); embers.userData.done();
      for (let i = 0; i < NS; i++) { // smoke: lit orange at the bottom, then grey-violet, wider and thinner as it climbs
        const k = (u * .085 + i / NS) % 1, a = i * 2.4, sw = Math.sin(u * .5 + i) * .1, lit = Math.max(0, 1 - k * 3.2); smoke.userData.set(i, Math.sin(a) * .07 + sw * k + k * k * .75, .82 + k * 2.5, Math.cos(a) * .06 - k * .2, .4 + k * 1.15, .68 + lit * .3, .64, .74 - lit * .4, Math.min(1, k * 6) * (1 - k) ** 1.2 * .62, a + u * (i % 2 ? .12 : -.1)); } smoke.userData.done();
      const b = 1 + Math.sin(u * 7.3) * .05 + Math.sin(u * 17.1) * .035; light.intensity = 11 * b; pool.material.opacity = .3 * b; air.material.opacity = .17 * b; } };
    return g;
  }
  // The cruse of water and the oil jar share one shape: a round belly, a narrow neck, two ear handles and painted bands.
  function lpJug(c = '#d9713f', bands = false) {
    if (LandKit.ready) return group(LandKit.part('jar', { s: .87 }));
    const dark = shade(c, .78), g = group(loft([[0, .085, .085], [.02, .1, .1], [.06, .135, .135], [.15, .2, .2], [.25, .215, .215], [.34, .17, .17], [.41, .092, .092], [.48, .078, .078], [.53, .105, .105], [.56, .128, .128]], 10, c, {}, .08), loft([[.545, .134, .134], [.575, .13, .13]], 10, dark));
    for (const s of [-1, 1]) g.add(shaft([[s * .075, .47, 0], [s * .15, .5, 0], [s * .222, .455, 0], [s * .238, .37, 0], [s * .185, .3, 0]], .02, .022, dark, 5));
    if (bands) { // two pale lines with a row of points between them
      const at = y => .2155 - .5 * (y - .25), ring = (y, h, col) => loft([[y, at(y) + .004, at(y) + .004], [y + h, at(y + h) + .004, at(y + h) + .004]], 10, col, {}, .02), tr = []; g.add(ring(.256, .014, '#fbead0'), ring(.326, .012, '#fbead0'));
      for (let i = 0; i < 20; i++) { const v = (a, y) => { const q = a / 20 * 6.2832, R0 = at(y) + .006; return [Math.sin(q) * R0, y, Math.cos(q) * R0]; }; tr.push([v(i, .272), v(i + 1, .272), v(i + .5, .322)]); } g.add(sheet(tr, '#2f9c93', .05));
    }
    return g;
  }
  function jar() { // oil for the lamp: it glows a little, so that it reads as something worth fetching
    const g = new T.Group(), kit = group(lpJug('#e07a42', true), loft([[-.045, .3, .3], [-.012, .285, .285], [0, .27, .27]], 12, '#e6ab48', METAL)); g.add(bake(kit)); kit.position.y = .045;
    g.add(mesh(new T.CylinderGeometry(LandKit.ready ? .074 : .098, LandKit.ready ? .074 : .098, .012, 10), glow('#ffc23d'), 0, LandKit.ready ? .606 : .624, 0, false));
    const add = o => ({ map: halo(), transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false, opacity: o }), pool = new T.Mesh(new T.PlaneGeometry(1.5, 1.5).rotateX(-Math.PI / 2), new T.MeshBasicMaterial(add(.3))), air = new T.Sprite(new T.SpriteMaterial(add(.3))); pool.position.y = .02; air.scale.set(.8, .8, 1); air.position.y = .66; g.add(pool, air); return g;
  }
  // Water-worn: rounded and a little flat, with only small facets.
  function pebble(R0, x, y, z, c, q) { const o = facets(new T.IcosahedronGeometry(R0, 1), c, {}, .045); o.position.set(x, y, z); o.scale.set(1.18 + q() * .15, .78, .98); o.rotation.set((q() - .5) * .3, q() * 6, (q() - .5) * .3); return o; }
  // Five smooth stones from the brook, on a scrap of hide with a sling beside them.
  function stonePile() {
    const q = rnd(505), g = new T.Group(), n = 9, edge = Array.from({ length: n }, (_, i) => { const a = i / n * 6.2832; return [Math.sin(a) * (.29 + q() * .05), .008 + q() * .012, Math.cos(a) * (.27 + q() * .05)]; });
    g.add(sheet(edge.map((e, i) => [[0, .022, 0], e, edge[(i + 1) % n]]), '#8a5530', .09));
    [[-.1, .075, .06, .1], [.105, .072, .075, .092], [.0, .078, -.1, .098], [.135, .062, -.07, .078], [.02, .185, .01, .09]].forEach(([x, y, z, s], i) => g.add(pebble(s, x, y, z, ['#9a958a', '#aea99d', '#837e75', '#a39e92', '#bab5a9'][i], q)));
    g.add(shaft([[-.24, .03, -.02], [-.255, .035, .1], [-.2, .035, .19], [-.09, .035, .235], [.03, .035, .23]], .013, .013, '#5f3a24', 4), chunk(.042, .06, .04, .225, '#5f3a24', 1.5, .5, .9), shaft([[.09, .035, .225], [.19, .035, .2], [.255, .035, .11]], .013, .013, '#5f3a24', 4)); return bake(g);
  }
  // A thicket to hide in: tangled clumps, high at the back and open at the front, with a hollow in the middle.
  // A rounded head of leaves: a low-poly ball with real leaves lying over it like shingles. Leaves gather in lf by colour.
  function clump(g, lf, q, tones, R0, x, y, z, c, tall = 1, n = 13) {
    const o = facets(new T.IcosahedronGeometry(R0, 1), c, {}, .13), P = o.geometry.attributes.position, seen = {}; for (let i = 0; i < P.count; i++) { const k = [P.getX(i), P.getY(i), P.getZ(i)].map(v => v.toFixed(3)).join(), m = seen[k] ||= .88 + q() * .24; P.setXYZ(i, P.getX(i) * m, P.getY(i) * m * tall, P.getZ(i) * m); } o.position.set(x, y, z); g.add(o);
    for (let k = 0; k < n; k++) {
      const b = k * 2.4 + q(), up = .1 + (k / n) * 1.3, cu = Math.cos(up), su = Math.sin(up), N3 = [Math.cos(b) * cu, su, Math.sin(b) * cu], D = [Math.cos(b) * su, -cu, Math.sin(b) * su], W = [-Math.sin(b), 0, Math.cos(b)], s = R0 * (.42 + q() * .16); // N out, D down the slope, W across
      const v = (n, d, w) => [x + (N3[0] * (1.02 + n) * R0 + D[0] * d * s + W[0] * w * s), y + (N3[1] * (1.02 + n) * R0 * tall + D[1] * d * s), z + (N3[2] * (1.02 + n) * R0 + D[2] * d * s + W[2] * w * s)];
      const top = v(.03, -.55, 0), tip = v(.2, .85, 0), m0 = v(.13, .1, 0), l1 = v(.06, -.1, -.42), l2 = v(.1, .4, -.3), r1 = v(.06, -.1, .42), r2 = v(.1, .4, .3);
      (lf[tones[Math.abs(k + Math.round(x * 9)) % tones.length]] ||= []).push([top, l1, m0], [l1, l2, m0], [l2, tip, m0], [top, m0, r1], [r1, m0, r2], [r2, m0, tip]);
    }
  }
  const leafy = (g, list, tones, seed, n) => { const lf = {}, q = rnd(seed); list.forEach(([x, y, z, s, tall], i) => clump(g, lf, q, tones, s, x, y, z, tones[i % 2 ? 0 : tones.length - 1], tall, n)); for (const k in lf) g.add(sheet(lf[k], k, .13)); return thinned(g); };
  function thicket(K) {
    const q = rnd(909), g = new T.Group(), tones = [K.bush, shade(K.bush, 1.28), shade(K.bush, .82), '#7cc25f'], lf = {};
    for (let i = 0; i < 9; i++) { const a = .72 + i / 8 * 4.84, back = .5 - Math.cos(a) * .5, R0 = .15 + back * .055 + (i % 2) * .02, d = .585 + (i % 2) * .035; clump(g, lf, q, tones, R0, Math.sin(a) * d, R0 * .85 + back * .06, Math.cos(a) * d, tones[i % 3], 1 + back * .42); }
    for (const [a, d, s] of [[.5, .66, .09], [5.78, .66, .1], [2.5, .7, .1], [3.9, .7, .11], [1.6, .73, .09], [4.7, .73, .09]]) clump(g, lf, q, tones, s, Math.sin(a) * d, s * .8, Math.cos(a) * d, tones[2], 1);
    for (const k in lf) g.add(sheet(lf[k], k, .13)); return sway(bake(thinned(g)));
  }
  // The breeze: everything in this group leans a little, more the higher it stands. Each plant keeps its own time.
  const wind = { value: 0 }; LandKit.wind = wind;
  function sway(g) {
    const m = mats.sway ||= (() => { const q = facetMat().clone(); q.onBeforeCompile = s => { glowThrough(s); s.uniforms.wind = wind; s.vertexShader = 'uniform float wind;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nfloat hh = max(0., position.y), ph = floor(position.x * .8) + position.z * .7; hh = hh * hh / (hh + .35) * .055; transformed.x += hh * (sin(wind * 1.3 + ph) + .5 * sin(wind * 2.9 + ph * 2. + position.x * 3.)); transformed.z += hh * .6 * sin(wind * 1.7 + ph * 1.3);'); }; return q; })();
    g.traverse(o => { if (o.isMesh && o.material === facetMat()) o.material = m; }); return g;
  }

  // The lamp each level leads to: a golden oil lamp with a pinched spout, on a carved limestone stand.
  function oilLamp() {
    const gold = '#e6ab48', n = 14, ring = (y, R0, sp, up = 0) => Array.from({ length: n }, (_, i) => { const a = i / n * 6.2832, s = Math.max(0, Math.cos(a)) ** 7; return [Math.cos(a) * R0 + s * sp, y + s * up, Math.sin(a) * R0 * (1 - s * .55) * .94]; });
    const wrap = (rings, c, o, v) => { const P = rings.flat(), F = []; for (let j = 0; j < rings.length - 1; j++) for (let i = 0; i < n; i++) F.push([j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n]); const m = solid(P, F, c, v); m.material = facetMat(o); return m; };
    const oil = ring(.208, .07, 0), g = group(
      wrap([ring(.015, .001, 0), ring(.015, .085, 0), ring(.045, .15, .05, .01), ring(.1, .2, .14, .025), ring(.14, .196, .18, .035), ring(.158, .17, .18, .03)], gold, METAL, .1),
      wrap([ring(.158, .17, .18, .03), ring(.182, .125, .06, .01), ring(.186, .098, 0)], shade(gold, 1.12), METAL, .1), // closed shoulders
      loft([[.18, .1, .1], [.204, .096, .096], [.206, .072, .072]], 12, shade(gold, .86), METAL),
      loft([[0, .1, .1], [.022, .085, .085]], 10, shade(gold, .8), METAL),
      shaft([[-.18, .07, 0], [-.262, .078, 0], [-.31, .13, 0], [-.3, .2, 0], [-.24, .232, 0], [-.175, .205, 0], [-.14, .165, 0]], .021, .021, gold), loft([[.17, .034, .03, .312], [.192, .034, .03, .316], [.194, .02, .018, .316]], 8, shade(gold, .86), METAL), bar([.316, .18, 0], [.325, .222, 0], .013, .011, '#3a2527', 5));
    const G = new T.BufferGeometry(), P = []; oil.forEach((q, i) => P.push(0, .208, 0, ...oil[(i + 1) % n], ...q)); G.setAttribute('position', new T.Float32BufferAttribute(P, 3)); G.computeVertexNormals(); g.add(mesh(G, glow('#ffb52e'), 0, 0, 0, false)); return g;
  }
  function lampStand() {
    const stone = '#ecdcc0', dim = '#d3bd9b', gold = '#e6ab48', g = new T.Group(), kit = group(
      loft([[0, .335, .335], [.06, .335, .335], [.075, .32, .32]], 12, dim, {}, .06), loft([[.075, .265, .265], [.13, .265, .265], [.145, .25, .25]], 12, stone, {}, .06), loft([[.145, .19, .19], [.18, .165, .165]], 12, dim),
      loft([[.17, .125, .125], [.3, .112, .112], [.5, .105, .105]], 8, stone, {}, .1), loft([[.172, .148, .148], [.198, .148, .148]], 12, gold, METAL), loft([[.485, .13, .13], [.51, .13, .13]], 12, gold, METAL),
      loft([[.51, .115, .115], [.56, .165, .165], [.6, .235, .235]], 12, dim), loft([[.6, .262, .262], [.65, .262, .262], [.662, .248, .248]], 12, stone, {}, .06));
    const lamp = oilLamp(); lamp.position.y = .66; lamp.rotation.y = -.62; lamp.scale.setScalar(1.12); kit.add(lamp); g.add(bake(kit));
    const fire = new T.Group(), f = flame(.42, .078, 6, ['#e2381a', '#f4521c', '#ff741e', '#ff9426', '#ffb636', '#ffdc66']); fire.add(f); fire.position.set(Math.cos(.62) * .362, .885, Math.sin(.62) * .362); g.add(fire);
    const dust = motes(9, true); g.add(dust);
    const add = o => ({ map: halo(), transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false, opacity: o });
    const pool = new T.Mesh(new T.PlaneGeometry(2.6, 2.6).rotateX(-Math.PI / 2), new T.MeshBasicMaterial(add(.22))), air = new T.Sprite(new T.SpriteMaterial(add(.13))); pool.position.y = .03; air.position.copy(fire.position); air.position.y += .16; air.scale.set(1.05, 1.05, 1); g.add(pool, air);
    const light = new T.PointLight('#ffa850', 3.4, 5.5, 1.3); light.position.set(fire.position.x + .15, 2.1, fire.position.z + .45); g.add(light);
    g.userData = { light, flame: fire, joy: 0, tick(u) { // a small steady flame; it leaps up when David arrives
      for (let i = 0; i < 9; i++) { const k = (u * .13 + i / 9) % 1, a = i * 2.4 + u * .35, q = .2 + .22 * Math.sin(i * 1.7) ** 2; dust.userData.set(i, fire.position.x + Math.sin(a) * q, 1 + k * 1.05, fire.position.z + Math.cos(a) * q, .075, 1, .8, .4, Math.sin(k * Math.PI) * .75); } dust.userData.done();
      const k = u * 4.3, j = g.userData.joy *= .985, b = 1 + Math.sin(u * 6.1) * .05 + Math.sin(u * 13.7) * .03; f.scale.set((1 + Math.sin(k * 1.4) * .06) * (1 + j * .5), (1 + Math.sin(k) * .09 + Math.sin(k * 2.2) * .04) * (1 + j * 1.1), (1 + Math.cos(k * 1.2) * .06) * (1 + j * .5)); f.rotation.set(Math.sin(k * .4) * .06, Math.sin(k * .2) * .5, Math.cos(k * .37) * .07); light.intensity = 3.4 * b * (1 + j * .6); air.material.opacity = .13 * b * (1 + j * .7); pool.material.opacity = .22 * b * (1 + j); } };
    return g;
  }
  function spear(len = 1.35) { return group(mesh(cone(.022, len, 6, .022), mat('#8a5f48'), 0, len / 2, 0), mesh(cone(.07, .22, 4), mat('#e9e4f2', { metalness: .3, roughness: .4 }), 0, len + .1, 0)); }
  // Smooth cloth: a soft surface with a pale edge of light and no facets.
  const cloth = (c, sheen) => mats['c' + c] ||= new T.MeshPhysicalMaterial({ color: c, roughness: .72, side: T.DoubleSide, envMapIntensity: .6, sheen: .7, sheenColor: new T.Color(sheen), sheenRoughness: .4 });
  const curve = (pts, n = 28) => new T.CatmullRomCurve3(pts.map(([x, y]) => new T.Vector3(x, y, 0))).getPoints(n).map(p => new T.Vector2(Math.max(0, p.x), p.y));
  // ---------- low-poly figures ----------
  // Every shape is a handful of flat planes. Each plane gets its own slight tint, so the cuts read clearly.
  const facetMat = (o = {}) => mats['lp' + JSON.stringify(o)] ||= (() => { const q = new T.MeshStandardMaterial({ vertexColors: true, flatShading: true, roughness: .78, side: T.DoubleSide, envMapIntensity: .7, ...o }); q.onBeforeCompile = s => glowThrough(s); return q; })();
  // Light soaks through leaves and tent cloth: lit from behind they glow in their own colour. Thin parts are marked by adding 4 to their red.
  const thinGlow = { value: 1 };
  const glowThrough = s => {
    s.uniforms.thinGlow = thinGlow;
    s.vertexShader = 'varying float vThin;\n' + s.vertexShader.replace('#include <color_vertex>', '#include <color_vertex>\n vThin = step(3., vColor.r); vColor.r -= 4. * vThin;');
    s.fragmentShader = 'varying float vThin; uniform float thinGlow;\n' + s.fragmentShader.replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
      if (vThin > .5) { vec3 through = vec3(0.), l3; float near;
        #if NUM_DIR_LIGHTS > 0
        #pragma unroll_loop_start
        for (int i = 0; i < NUM_DIR_LIGHTS; i ++) { l3 = directionalLights[ i ].direction; through += directionalLights[ i ].color * (.55 * max(0., dot(-geometryNormal, l3)) + .5 * pow(max(0., dot(-geometryViewDir, l3)), 3.)); }
        #pragma unroll_loop_end
        #endif
        #if NUM_POINT_LIGHTS > 0
        #pragma unroll_loop_start
        for (int i = 0; i < NUM_POINT_LIGHTS; i ++) { l3 = pointLights[ i ].position + vViewPosition; near = length(l3); l3 /= near; through += pointLights[ i ].color * getDistanceAttenuation(near, pointLights[ i ].distance, pointLights[ i ].decay) * (.7 * max(0., dot(-geometryNormal, l3)) + .15); }
        #pragma unroll_loop_end
        #endif
        vec3 own = diffuseColor.rgb; float top = max(own.r, max(own.g, own.b)) + .001; own = mix(own, own * own / top, .5);
        reflectedLight.directDiffuse += through * own * RECIPROCAL_PI * thinGlow * 1.5; }`);
  };
  const thinned = g => { g.traverse(o => { if (!o.isMesh || !o.geometry.userData.sheet || o.geometry.userData.thin) return; const a = o.geometry.attributes.color; for (let i = 0; i < a.count; i++) a.array[i * 3] += 4; o.geometry.userData.thin = 1; }); return g; };
  const METAL = { metalness: .45, roughness: .42 };
  function facets(g, color, o, vary = .1) {
    g = g.index ? g.toNonIndexed() : g; const n = g.attributes.position.count, c = new T.Color(color), a = new Float32Array(n * 3), r = rnd(n * 31 + 7);
    for (let i = 0; i < n; i += 3) { const k = 1 + (r() - .5) * vary * 2; for (let j = 0; j < 3; j++) { a[(i + j) * 3] = c.r * k; a[(i + j) * 3 + 1] = c.g * k; a[(i + j) * 3 + 2] = c.b * k; } }
    g.setAttribute('color', new T.BufferAttribute(a, 3)); return mesh(g, facetMat(o));
  }
  // Rings stacked into a solid: [height, half width, half depth, shift x, shift z, turn]
  function loft(rings, n, color, o, vary) {
    const p = [], at = (r, i) => { const a = (i + .5) / n * 6.2832 + (r[5] || 0); return [Math.sin(a) * r[1] + (r[3] || 0), r[0], Math.cos(a) * r[2] + (r[4] || 0)]; };
    for (let k = 0; k < rings.length - 1; k++) for (let i = 0; i < n; i++) { const A = at(rings[k], i), B = at(rings[k], i + 1), C = at(rings[k + 1], i + 1), D = at(rings[k + 1], i); p.push(...A, ...B, ...C, ...A, ...C, ...D); }
    for (const [r, up] of [[rings[0], 0], [rings.at(-1), 1]]) for (let i = 0; i < n; i++) { const c = [r[3] || 0, r[0], r[4] || 0], A = at(r, i), B = at(r, i + 1); p.push(...c, ...(up ? [...A, ...B] : [...B, ...A])); }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.computeVertexNormals(); return facets(g, color, o, vary);
  }
  const chunk = (r, x, y, z, color, sx = 1, sy = 1, sz = 1, turn = 0) => { const o = facets(new T.IcosahedronGeometry(r, 0), color); o.position.set(x, y, z); o.scale.set(sx, sy, sz); o.rotation.y = turn; return o; };
  function bar(a, b, r0, r1, color, n = 6, o) { // a straight tapered limb or shaft
    const A = new T.Vector3(...a), d = new T.Vector3(...b).sub(A), m = facets(new T.CylinderGeometry(r1, r0, d.length(), n), color, o); m.position.copy(A).addScaledVector(d, .5); m.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), d.normalize()); return m;
  }
  // One unbroken shaft along a bent line. The corners are mitred, so no gap opens at a bend.
  function shaft(pts, r0, r1, c, n = 6) {
    const Q = pts.map(p => new T.Vector3(...p)), dir = i => Q[i + 1].clone().sub(Q[i]).normalize(), P = [], F = []; let up = new T.Vector3(0, 0, 1);
    Q.forEach((q, i) => {
      const a = i ? dir(i - 1) : dir(0), b = i < Q.length - 1 ? dir(i) : a, m = a.clone().add(b).normalize(), side = up.clone().addScaledVector(a, -up.dot(a)).normalize(), other = a.clone().cross(side), rr = r0 + (r1 - r0) * i / (Q.length - 1);
      for (let k = 0; k < n; k++) { const w = (k + .5) / n * 6.2832, v = side.clone().multiplyScalar(Math.cos(w) * rr).addScaledVector(other, Math.sin(w) * rr); v.addScaledVector(a, -v.dot(m) / a.dot(m)); P.push([q.x + v.x, q.y + v.y, q.z + v.z]); }
      up = side.addScaledVector(b, -side.dot(b)).normalize();
    });
    for (let i = 0; i < Q.length - 1; i++) for (let k = 0; k < n; k++) { const a = i * n + k, b = i * n + (k + 1) % n; F.push([a, b, b + n, a + n]); }
    F.push(Array.from({ length: n }, (_, k) => n - 1 - k), Array.from({ length: n }, (_, k) => (Q.length - 1) * n + k)); return solid(P, F, c, .07);
  }
  const SKIN = '#c98d6a', BRONZE = '#d9a24e';
  // The stand: a true round disc of dark bronze with a crisp bevel and a ring in the piece's own colour.
  // Guards also have a pointer on the rim that shows which way they are looking.
  function disc(profile, m, n = 96) { // profile: [radius, height] from the bottom edge to the middle; smooth all round, sharp at each step
    const P = [], N3 = []; for (let j = 0; j < profile.length - 1; j++) { const [r0, y0] = profile[j], [r1, y1] = profile[j + 1], l = Math.hypot(r1 - r0, y1 - y0), nr = (y1 - y0) / l, ny = (r0 - r1) / l;
      for (let i = 0; i < n; i++) { const a = i / n * 6.283185, b = (i + 1) / n * 6.283185, V = (q, y, w) => [Math.sin(w) * q, y, Math.cos(w) * q], M = w => [Math.sin(w) * nr, ny, Math.cos(w) * nr]; P.push(...V(r0, y0, a), ...V(r0, y0, b), ...V(r1, y1, b), ...V(r0, y0, a), ...V(r1, y1, b), ...V(r1, y1, a)); N3.push(...M(a), ...M(b), ...M(b), ...M(a), ...M(b), ...M(a)); } }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(N3, 3)); return mesh(g, m);
  }
  function base(c, points = false) {
    const metal = mat('#77604a', { flatShading: false, metalness: .55, roughness: .36 }), g = group(
      disc([[.362, 0], [.372, .01], [.372, .046], [.344, .076], [.336, .076], [.33, .101], [.318, .106], [.308, .1], [.3, .1]], metal), disc([[.3, .1], [.276, .1]], mat(c, { flatShading: false, roughness: .45 })), disc([[.276, .1], [0, .1]], metal));
    if (points) { const s = new T.Shape(); s.moveTo(-.135, -.3); s.lineTo(.135, -.3); s.lineTo(0, -.485); s.closePath(); const q = new T.ExtrudeGeometry(s, { depth: .038, bevelEnabled: true, bevelSize: .014, bevelThickness: .014, bevelSegments: 1 }); q.rotateX(-Math.PI / 2); g.add(mesh(q, metal, 0, .014, 0)); }
    return g;
  }
  const arm = (sh, el, ha, cloth, bare = SKIN) => group(bar(sh, el, .068, .082, cloth), chunk(.075, ...el, cloth), bar(el, ha, .045, .038, bare), chunk(.058, ...ha, bare));
  const neck = (skin = SKIN) => loft([[.755, .06, .065], [.83, .062, .067]], 7, skin);
  const shade = (c, k) => '#' + new T.Color(c).multiplyScalar(k).getHexString();
  // A closed solid from corner points; faces list the corners in turn.
  function solid(P, faces, c, vary = .06) { const p = []; faces.forEach(f => { for (let i = 1; i < f.length - 1; i++) p.push(...P[f[0]], ...P[f[i]], ...P[f[i + 1]]); }); const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.computeVertexNormals(); return facets(g, c, {}, vary); }

  // A head cut from flat planes: strong brow and wedge nose, with no eyes or mouth.
  // tilt: brows, plus is stern and minus is gentle. lift: brow height.
  function head({ skin = SKIN, brow = '#4a2a22', tilt = 0, lift = 0, thick = 1, nose = 1, jaw = 1 } = {}) {
    const g = group(loft([[.782, .052 * jaw, .05, 0, .045], [.818, .096 * jaw, .092, 0, .032], [.862, .127 * jaw, .124, 0, .012], [.912, .143, .144], [.958, .138, .143, 0, -.002], [1.012, .13, .133, 0, -.01], [1.066, .07, .075, 0, -.015]], 8, skin, {}, .045));
    const z = .1345;
    // Nose: narrow at the brow, broad at the tip, with a shadowed underside.
    g.add(solid([[-.011, .94, z], [.011, .94, z], [0, .936, z + .017], [-.024 * nose, .872, z - .002], [.024 * nose, .872, z - .002], [-.011 * nose, .878, z + .05 * nose], [.011 * nose, .878, z + .05 * nose]], [[0, 3, 5, 2], [2, 5, 6], [2, 6, 4, 1], [0, 2, 1]], shade(skin, 1.07), .04), solid([[-.024 * nose, .872, z - .002], [.024 * nose, .872, z - .002], [.011 * nose, .878, z + .05 * nose], [-.011 * nose, .878, z + .05 * nose]], [[0, 1, 2, 3]], shade(skin, .62), 0));
    for (const s of [-1, 1]) {
      const b = facets(new T.BoxGeometry(.052, .0135 * thick, .019), brow, {}, .05), P = b.geometry.attributes.position; for (let i = 0; i < P.count; i++) if (P.getX(i) * s > 0) P.setY(i, P.getY(i) * .45); // brows taper outwards
      b.position.set(s * .041, .937 + lift, z + .006); b.rotation.z = s * tilt; b.rotation.y = s * .12; g.add(b);
      g.add(loft([[.872, .012, .018, s * .142, -.004], [.9, .02, .03, s * .15, -.01], [.93, .017, .028, s * .15, -.014], [.942, .006, .014, s * .146, -.014]], 5, shade(skin, .94)));
    }
    return g;
  }
  // Beard and moustache. long: how far it hangs; wide: at the jaw; tip: width at the end.
  function beard(c, { long = 1, wide = 1, tip = .4, droop = .02 } = {}) {
    const y = v => .8 - (.8 - v) * long, g = group(loft([[y(.715), .06 * tip * wide, .035 * tip + .012, 0, .118], [y(.765), .09 * wide * (.55 + tip * .45), .052, 0, .1], [.812, .118 * wide, .078, 0, .07], [.846, .137 * wide, .098, 0, .048], [.866, .1465, .1, 0, .036]], 8, c, {}, .12));
    for (const s of [-1, 1]) g.add(solid([[0, .871, .157], [s * .026, .868, .154], [s * .062, .853 - droop, .13], [0, .853, .16], [s * .02, .85, .156], [s * .05, .842 - droop, .134]], s > 0 ? [[0, 3, 4, 1], [1, 4, 5, 2]] : [[0, 1, 4, 3], [1, 2, 5, 4]], shade(c, 1.35), .08), loft([[.85, .012, .04, s * .134, .035], [.95, .012, .022, s * .143, .01]], 4, c));
return g;
  }
  // Everything above the neck is carved a little larger than life, so that faces read across the board.
  const crown = (...a) => { const g = group(...a), k = 1.17; g.scale.setScalar(k); g.position.set(0, .79 * (1 - k), 0); return g; };
  function lpSpear(from, to) { const d = new T.Vector3(...to).sub(new T.Vector3(...from)), g = group(bar(from, to, .019, .019, '#8a5b3e')), tip = facets(new T.OctahedronGeometry(.062, 0), '#e6e2ee', METAL); tip.scale.y = 2.2; tip.position.set(...to).addScaledVector(d.normalize(), .1); tip.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), d); g.add(tip); return g; }

  // The one smooth thing on the table: a cape hung from both shoulders, with broad soft folds.
  function cape(c, sheen, { top = .74, hem = .13, wide = 1, open = 1.32, sweep = .07 } = {}) {
    const L = top - hem, g = new T.LatheGeometry(curve([[.36 * wide, hem], [.335 * wide, hem + L * .16], [.275 * wide, hem + L * .5], [.225 * wide, hem + L * .8], [.18 * wide, top - .02], [.13 * wide, top + .02]]), 96, open, 6.2832 - open * 2), p = g.attributes.position;
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), h = Math.max(0, 1 - (y - hem) / (L * .95)) ** 1.4, k = 1 + .07 * h * Math.cos(Math.atan2(x, -z) * 6); p.setX(i, x * k); p.setZ(i, z * k - h * sweep); }
    g.computeVertexNormals(); return mesh(g, cloth(c, sheen));
  }
  // A foot, built like one: heel, ankle bones, a sloping instep and a broad, plain front. s: -1 or 1 for the side.
  const FOOT = [[-.058, .02, .034], [-.044, .036, .066], [-.012, .037, .096], [.024, .038, .08], [.062, .045, .053], [.094, .049, .034], [.112, .045, .025]]; // along the foot: position, half width, height
  function along(list, c, k = 1, vary = .07) { // a solid with a rounded top, from slices along the foot
    const P = [], n = 6, F = []; list.forEach(([z, w, h]) => [[-1, 0], [-.92, .5], [-.45, .97], [.45, .97], [.92, .5], [1, 0]].forEach(([a, b]) => P.push([a * w * k, b * h * k, z])));
    for (let i = 0; i < list.length - 1; i++) for (let j = 0; j < n; j++) { const a = i * n + j, b = i * n + (j + 1) % n; F.push([a, a + n, b + n, b]); }
    F.push([0, 1, 2, 3, 4, 5], [5, 4, 3, 2, 1, 0].map(q => q + (list.length - 1) * n)); return solid(P, F, c, vary);
  }
  function sole(c, k = 1) { const s = new T.Shape(); [[-.026, -.064], [.026, -.064], [.042, -.03], [.042, .03], [.057, .09], [.05, .135], [.018, .152], [-.03, .146], [-.055, .118], [-.055, .085], [-.042, .02], [-.042, -.03]].forEach(([a, b], i) => i ? s.lineTo(a * k, -b * k) : s.moveTo(a * k, -b * k)); s.closePath(); const g = new T.ExtrudeGeometry(s, { depth: .02, bevelEnabled: false }); g.rotateX(-Math.PI / 2); return facets(g, c, {}, .05); }
  function sandal(x, z, s, skin, hide, k = 1.12) {
    const g = new T.Group(), f = new T.Group(); f.position.y = .02; f.add(along([...FOOT.slice(0, 6), [.122, .046, .026], [.142, .033, .018]], skin)); // the toes are one plain shape
    for (const q of [-1, 1]) f.add(chunk(.014, q * .036, .083, -.012, skin, .7, 1, 1)); // ankle bones
    f.add(along([[.066, .0475, .0545], [.09, .053, .0405]], hide), along([[-.05, .036, .066], [-.032, .042, .086]], hide)); // straps over the ball and round the heel
    f.add(bar([0, .097, .004], [0, .045, .08], .0085, .0085, hide, 4), loft([[.098, .045, .047, 0, -.012], [.116, .043, .045, 0, -.012]], 7, hide), chunk(.012, s * .043, .107, -.006, '#e9d3a6'));
    const base = sole(shade(hide, .72)); base.scale.x = -s; base.material = facetMat({ side: T.DoubleSide }); g.add(base, f); g.scale.setScalar(k); g.position.set(x, .098, z); g.rotation.y = s * .17; return g;
  }
  function boot(x, z, s, hide, k = 1.12) { // a soldier's closed boot
    const g = new T.Group(), f = along([...FOOT.slice(0, 6), [.122, .046, .035], [.146, .03, .024]], hide, 1.1); f.position.y = .02;
    const base = sole(shade(hide, .6), 1.08); base.scale.x = -s; g.add(base, f, loft([[.09, .046, .05, 0, -.012], [.165, .057, .059, 0, -.008], [.178, .066, .068, 0, -.008], [.198, .065, .067, 0, -.008]], 7, hide), bar([-.03, .075, .058], [.034, .088, .03], .0075, .0075, shade(hide, 1.5), 4), bar([.03, .075, .058], [-.034, .088, .03], .0075, .0075, shade(hide, 1.5), 4)); g.scale.setScalar(k); g.position.set(x, .098, z); g.rotation.y = s * .14; return g;
  }
  // Hand-woven wool: a plain cloth with pale bands near the hem.
  const woven = (c, band, sheen) => mats['w' + c] ||= (() => {
    const cv = document.createElement('canvas'); cv.width = 64; cv.height = 256; const x = cv.getContext('2d'), r = rnd(63); x.fillStyle = c; x.fillRect(0, 0, 64, 256);
    x.fillStyle = band; [[.045, .035], [.105, .014], [.14, .05], [.215, .014]].forEach(([v, h]) => x.fillRect(0, 256 * (1 - v - h), 64, 256 * h));
    for (let i = 0; i < 256; i += 2) { x.fillStyle = `rgba(20,10,30,${r() * .13})`; x.fillRect(0, i, 64, 1); }
    const map = new T.CanvasTexture(cv); map.colorSpace = T.SRGBColorSpace; map.anisotropy = 8;
    return new T.MeshPhysicalMaterial({ map, roughness: .9, side: T.DoubleSide, envMapIntensity: .4, sheen: .6, sheenColor: new T.Color(sheen), sheenRoughness: .5 });
  })();
  // how: 'young' the shepherd boy, 'armour' the boy in Saul's armour, 'captain' the commander. withSpear: carrying Saul's spear.
  // Rows of small metal plates, each row laid over the one below. rings: [height, half width, half depth], top first.
  function scales(rings, n, h, cols, o = METAL) {
    const out = toned(), q = rnd(71); rings.slice().reverse().forEach(([y, a, b], j) => { for (let i = 0; i < n; i++) { const w = (i + (j % 2) * .5) / n * 6.2832, d = 6.2832 / n * .56, P = (k, yy, e) => [Math.sin(k) * (a + e), yy, Math.cos(k) * (b + e)], A = P(w - d, y, .002), B = P(w + d, y, .002), C = P(w + d * .86, y - h * .62, .016), D = P(w, y - h, .02), E = P(w - d * .86, y - h * .62, .016), M = P(w, y - h * .35, .026); out.add(cols[Math.floor(q() * cols.length)], [A, M, B], [B, M, C], [C, M, D], [D, M, E], [E, M, A]); } });
    const g = out.done(.1); g.traverse(m => { if (m.isMesh) m.material = facetMat(o); }); return g;
  }
  function sword(hand, tip, c = '#e4e0ea', grip = BRONZE) { // from the fist to the point
    const H = new T.Vector3(...hand), D = new T.Vector3(...tip).sub(H), L = D.length(), g = new T.Group(), blade = solid([[-.03, .05, 0], [.03, .05, 0], [0, .05, .012], [0, .05, -.012], [-.036, L * .72, 0], [.036, L * .72, 0], [0, L * .72, .012], [0, L * .72, -.012], [0, L, 0]], [[0, 2, 6, 4], [2, 1, 5, 6], [1, 3, 7, 5], [3, 0, 4, 7], [4, 6, 8], [6, 5, 8], [5, 7, 8], [7, 4, 8]], c, .06); blade.material = facetMat(METAL);
    g.add(blade, block(.13, .025, .035, grip, 0, .03, 0), bar([0, -.05, 0], [0, .05, 0], .016, .016, '#5a3222', 6), chunk(.028, 0, -.065, 0, grip)); g.position.copy(H); g.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), D.normalize()); return g;
  }
  // Townsfolk, prophets and brothers: a long robe, a mantle, and whatever each one carries.
  function folk({ robe = '#c9a27c', sash = '#8a3b3f', mantle = '#5b7f8f', sheen = '#cfe6ee', skin = SKIN, hair = '#4a2a22', beardStyle = { long: 1 }, veil = false, cap: capC, foot = '#8a5530', ring = '#77604a', carry = '', brow, small = 1 } = {}) {
    const g = group(base(ring)), top = crown(head({ skin, brow: brow || hair, tilt: .06, lift: .004, thick: beardStyle ? 1.15 : .85, jaw: beardStyle ? 1 : .9, nose: beardStyle ? 1.05 : .9 }));
    g.add(loft([[.1, .262, .235], [.14, .268, .24], [.3, .232, .2], [.48, .185, .155], [.6, .196, .15], [.7, .178, .13], [.765, .085, .08]], 11, robe, {}, .08), loft([[.1, .27, .243], [.14, .274, .247]], 11, sash, {}, .08), loft([[.475, .2, .17], [.525, .196, .166]], 10, sash), bar([.06, .5, .17], [.085, .24, .215], .03, .042, sash, 5), bar([.02, .5, .172], [.02, .3, .205], .024, .034, shade(sash, .85), 5));
    for (const s of [-1, 1]) g.add(chunk(.052, s * .09, .125, .235, foot, 1, .6, 1.4));
    g.add(cape(mantle, sheen, { hem: .16, sweep: .06, top: .75 }), neck(skin), top);
    if (beardStyle) top.add(beard(hair, beardStyle));
    if (veil) { top.add(loft([[.93, .163, .165, 0, -.012], [.99, .172, .176, 0, -.012], [1.07, .13, .136, 0, -.016], [1.115, .05, .055, 0, -.016]], 11, veil, {}, .06), nape(shade(veil, .96), { low: .7, top: .99, wide: .176, from: 1.25 }), loft([[.965, .176, .18, 0, -.01], [.985, .177, .181, 0, -.01]], 11, '#f2c35a', METAL), nape(hair, { low: .82, top: .97, wide: .152, from: 1.15 })); }
    else { top.add(loft([[.965, .15, .152, 0, -.006], [1.03, .148, .152, 0, -.01], [1.08, .1, .105, 0, -.012], [1.104, .03, .03, 0, -.012]], 10, hair, {}, .13), nape(hair, { low: .8, from: 1.7 })); if (capC) top.add(loft([[.955, .17, .172, 0, -.006], [1.0, .168, .17, 0, -.006], [1.06, .13, .134, 0, -.01], [1.11, .05, .05, 0, -.01]], 9, capC, {}, .08), loft([[.95, .178, .18, 0, -.006], [.985, .176, .178, 0, -.006]], 9, shade(capC, 1.35), {}, .08)); }
    const L1 = [-.19, .68, 0], R1 = [.19, .68, 0];
    if (carry === 'horn') { // the horn of oil, lifted to pour
      g.add(arm(R1, [.3, .72, .12], [.22, .86, .27], robe, skin), arm(L1, [-.29, .54, .03], [-.31, .56, .19], robe, skin), shaft([[.13, .79, .3], [.2, .85, .3], [.27, .93, .27], [.31, 1.03, .2]], .02, .058, '#ead9b8', 8), loft([[-.01, .062, .062], [.012, .062, .062]], 8, BRONZE, METAL), shaft([[-.3, .1, .2], [-.32, 1.18, .19]], .022, .018, '#7a5238')); const rim = g.children.at(-2); rim.position.set(.312, 1.03, .198); rim.rotation.set(-.55, 0, -.35);
      g.add(chunk(.022, .115, .765, .305, '#ffcf52'), chunk(.015, .112, .7, .306, '#ffcf52', .8, 1.5, .8)); }
    else if (carry === 'spear') g.add(arm(R1, [.3, .55, .05], [.315, .6, .19], robe, skin), arm(L1, [-.29, .54, .08], [-.17, .5, .23], robe, skin), lpSpear([.32, .1, .2], [.32, 1.3, .2]));
    else if (carry === 'bread') g.add(arm(R1, [.29, .55, .08], [.12, .53, .25], robe, skin), arm(L1, [-.29, .55, .08], [-.12, .53, .25], robe, skin), at(basket('#d9a05a'), 0, .5, .3, 0, .85));
    else if (carry === 'flowers') { g.add(arm(R1, [.28, .54, .08], [.1, .56, .24], robe, skin), arm(L1, [-.28, .54, .08], [-.1, .55, .24], robe, skin)); for (let i = 0; i < 9; i++) { const a = i * 2.4, d = .03 + (i % 3) * .025; g.add(chunk(.03, Math.cos(a) * d, .66 + (i % 3) * .02, .27 + Math.sin(a) * d, ['#e8404a', '#fff6e4', '#f7c53d'][i % 3], 1, .8, 1, i), bar([0, .54, .25], [Math.cos(a) * d, .65, .27 + Math.sin(a) * d], .007, .007, '#6f9a45', 3)); } }
    else g.add(arm(R1, [.29, .54, .04], [.24, .42, .16], robe, skin), arm(L1, [-.29, .54, .04], [-.24, .42, .16], robe, skin));
    g.scale.setScalar(1.2 * small); return bake(group(g));
  }
  const samuel = () => SamuelKit.ready ? SamuelKit.piece() : folk({ robe: '#efe4d0', sash: '#5d6fa8', mantle: '#7a5bb0', sheen: '#d9c8ff', hair: '#e9e4e0', brow: '#cfc8c6', beardStyle: { long: 1.7, tip: .5, wide: 1.05, droop: .02 }, ring: '#8a66ea', carry: 'horn' });
  const michal = () => MichalKit.ready ? MichalKit.piece() : folk({ robe: '#c8406a', sash: '#f0b24c', mantle: '#7b2d6a', sheen: '#ffb8e0', skin: '#d8a27e', hair: '#3a211c', beardStyle: null, veil: '#f6dfc6', ring: '#c8406a', carry: 'flowers', small: .94 });
  const brother = i => RobeKit.ready ? RobeKit.brother(i) : folk([{ robe: '#b5673c', sash: '#e9d3a6', mantle: '#8a4a2c', sheen: '#ffd0a8', carry: 'spear' }, { robe: '#7f8f55', sash: '#d9b36a', mantle: '#4f6a3c', sheen: '#dff0b8', beardStyle: { long: .7 }, capC: 0, cap: '#a65a34' }, { robe: '#5f86a3', sash: '#e6d6b8', mantle: '#39566f', sheen: '#cfe8ff', hair: '#6a3a26', beardStyle: { long: .5 } }][i % 3]);
  const follower = i => folk({ robe: ['#a8552a', '#8f6a3a', '#7a4a34'][i % 3], sash: '#22aaa0', mantle: '#22aaa0', sheen: '#a8fff0', hair: ['#3a211c', '#552a18', '#2d2220'][i % 3], beardStyle: { long: .6 + i * .2 }, cap: '#d9a24e', ring: '#22aaa0', carry: 'spear', small: .95 });

  // Saul awake, on his throne, a javelin across his knees.
  function throne() {
    if (SaulKit.ready) return SaulKit.throne();
    const g = new T.Group(), w = '#7a4a30', c = '#6a3d8f';
    g.add(block(1.05, .08, .95, '#a98a72', 0, 0, .02), block(.86, .08, .76, '#c2a386', 0, .08, -.02), block(.62, .34, .5, w, 0, .16, -.1), block(.66, .05, .54, '#b8323f', 0, .5, -.1), block(.66, .95, .09, w, 0, .16, -.37), block(.52, .5, .03, '#b8323f', 0, .56, -.32));
    for (const s of [-1, 1]) { g.add(block(.08, .3, .5, w, s * .34, .5, -.12), chunk(.07, s * .34, .82, .1, BRONZE), chunk(.075, s * .29, 1.16, -.37, BRONZE), bar([s * .29, .16, -.37], [s * .29, 1.12, -.37], .04, .04, '#e0a94e', 6)); for (let i = 0; i < 3; i++) g.add(chunk(.026, s * .345, .3 + i * .1, .14, '#e0a94e')); }
    const skin = '#c99a7c', hair = '#6d5a56', top = crown(head({ skin, brow: hair, tilt: -.2, lift: .002, thick: 1.4, nose: 1.12 }), beard(hair, { long: 1.2, tip: .7, wide: 1.04, droop: .025 })), man = group(loft([[.42, .2, .16], [.52, .18, .148], [.64, .205, .155], [.72, .18, .135], [.765, .085, .08]], 10, c), neck(skin), top, cape('#c0392f', '#ffb0a0', { hem: .45, sweep: 0, top: .77 }));
    top.add(loft([[.965, .152, .154, 0, -.006], [1.04, .145, .15, 0, -.01], [1.09, .07, .07]], 10, hair, {}, .12), nape(hair, { low: .78 }), loft([[.985, .164, .166], [1.045, .17, .172]], 10, '#f2b53c', METAL)); for (let i = 0; i < 9; i++) { const a = i / 9 * 6.2832, q = facets(new T.ConeGeometry(.045, .11, 4), '#f7c455', METAL); q.position.set(Math.sin(a) * .16, 1.09, Math.cos(a) * .16); top.add(q); }
    for (const s of [-1, 1]) man.add(bar([s * .1, .44, .02], [s * .13, .45, .3], .1, .085, c), bar([s * .13, .46, .3], [s * .13, .12, .34], .088, .1, shade(c, .86)), chunk(.055, s * .13, .1, .4, '#5a3222', 1, .6, 1.5), arm([s * .19, .68, 0], [s * .3, .54, .1], [s * .2, .5, .3], c, skin));
    man.position.set(0, .13, -.02); g.add(man, lpSpear([-.62, .6, .28], [.62, .7, .28])); g.scale.setScalar(1.08); return bake(group(g));
  }

  // ---------- the Philistines ----------
  // Beardless, in ribbed bronze and tasselled kilts, with tall feathered crowns. The colour still tells what each one does.
  function plumes(c, c2, k = 1) {
    const g = group(loft([[.935, .168, .17], [.965, .176, .178], [1.0, .176, .178], [1.02, .17, .172]], 12, BRONZE, METAL), loft([[.968, .18, .182], [.99, .18, .182]], 12, c)), out = toned(), n = 20; for (let i = 0; i < 12; i++) { const a = i / 12 * 6.2832; g.add(chunk(.014, Math.sin(a) * .18, .98, Math.cos(a) * .18, '#f7dc92')); }
    for (let i = 0; i < n; i++) { const a = i / n * 6.2832, d = .15, h = (.2 + (i % 2) * .018) * k, P = (b, R0, y) => [Math.sin(b) * R0, y, Math.cos(b) * R0], y0 = 1.01; out.add(i % 2 ? c : c2, [P(a - d, .158, y0), P(a, .172, y0), P(a - d * 1.05, .2, y0 + h * .8)], [P(a, .172, y0), P(a, .226, y0 + h), P(a - d * 1.05, .2, y0 + h * .8)], [P(a, .172, y0), P(a + d, .158, y0), P(a + d * 1.05, .2, y0 + h * .8)], [P(a, .172, y0), P(a + d * 1.05, .2, y0 + h * .8), P(a, .226, y0 + h)]); }
    g.add(out.done(.08), loft([[1.0, .15, .15], [1.03 + .1 * k, .165, .165]], 12, shade(c, .5))); return g;
  }
  function philistine(t) {
    const [c, c2, ring] = { s: ['#b8323f', '#f0dfc2', '#c93345'], p: ['#e08f24', '#fff0cf', '#f0a02c'], t: ['#6f50c8', '#e6dcff', '#8a66ea'], a: ['#2f8a5a', '#dff2c8', '#3f9b6a'] }[t], skin = { s: '#c48a64', p: '#cf9670', t: '#b27a56', a: '#c98f68' }[t], g = group(base(ring, true)), step2 = t === 'p' ? .13 : .03;
    for (const s of [-1, 1]) { const z = s * step2; g.add(bar([s * .085, .44, z * .3], [s * .095, .29, z * .8], .07, .052, skin), loft([[.12, .05, .06, s * .095, z - .005], [.2, .046, .052, s * .095, z - .01], [.3, .058, .062, s * .095, z * .85]], 7, BRONZE, METAL), boot(s * .095, z, s, '#6b3a22')); }
    g.add(loft([[.3, .24, .215], [.33, .238, .213], [.46, .2, .17]], 11, c, {}, .08), loft([[.295, .245, .22], [.325, .243, .218]], 11, c2, {}, .06)); for (let i = 0; i < 8; i++) { const a = (i + .5) / 8 * 6.2832; g.add(chunk(.02, Math.sin(a) * .24, .265, Math.cos(a) * .215, i % 2 ? c2 : '#f0b24c', .8, 1.7, .8)); }
    [[.455, .505, .204, .172, .19, .158], [.505, .555, .194, .162, .186, .152], [.555, .605, .196, .16, .192, .152], [.605, .655, .206, .162, .2, .152], [.655, .705, .204, .156, .186, .138]].forEach(([a, b, x0, z0, x1, z1], i) => g.add(loft([[a, x0 + .008, z0 + .008], [b, x1, z1]], 11, i % 2 ? '#c88f3e' : BRONZE, METAL))); // ribs of bronze
    g.add(loft([[.45, .212, .18], [.485, .21, .178]], 11, '#5a3222'), chunk(.036, 0, .468, .182, BRONZE), loft([[.7, .175, .132], [.765, .085, .08]], 11, '#5a3222'), neck(skin));
    const top = crown(head({ skin, brow: '#2f1c18', tilt: { s: .28, p: .06, t: .18, a: .22 }[t], thick: 1.3, nose: 1.12, jaw: 1.1 }), plumes(c, c2), nape('#2f1c18', { low: .82, top: .95, from: 1.7 })); g.add(top);
    const L1 = [-.19, .68, 0], R1 = [.19, .68, 0];
    if (t === 's') { g.add(arm(R1, [.3, .55, .05], [.315, .6, .19], skin, skin), arm(L1, [-.29, .54, .08], [-.17, .5, .23], skin, skin), lpSpear([.32, .1, .22], [.32, 1.34, .22])); const sh = group(loft([[0, .25, .25], [.03, .245, .245], [.06, .15, .15], [.085, .05, .05]], 14, c), loft([[-.008, .262, .262], [.022, .256, .256]], 14, BRONZE, METAL), chunk(.055, 0, .085, 0, BRONZE), ...Array.from({ length: 7 }, (_, i) => chunk(.022, Math.sin(i * .8976) * .18, .058, Math.cos(i * .8976) * .18, '#f7dc92'))); sh.rotation.x = Math.PI / 2; sh.position.set(-.16, .47, .27); g.add(sh); }
    if (t === 'p') { g.add(arm(R1, [.31, .62, .1], [.3, .72, .26], skin, skin), arm(L1, [-.3, .55, -.04], [-.31, .44, .1], skin, skin), sword([.3, .72, .27], [.33, 1.16, .52]), cape(c, '#ffe6b0', { hem: .36, sweep: .11, wide: .95 })); }
    if (t === 't') { g.add(arm(L1, [-.31, .74, .13], [-.15, .985, .225], skin, skin), arm(R1, [.28, .55, .08], [.31, .6, .23], skin, skin)); g.add(bar([.31, .3, .24], [.31, .78, .24], .018, .022, WOOD, 6), loft([[.78, .04, .04, .31, .24], [.84, .06, .06, .31, .24]], 7, BRONZE, METAL), chunk(.05, .31, .885, .24, '#ff9a2e', .9, 1.5, .9), chunk(.03, .31, .93, .24, '#ffe08a', .8, 1.7, .8)); }
    if (t === 'a') { // bow drawn, the arrow lying along his gaze
      g.add(arm(L1, [-.27, .7, .16], [-.17, .72, .34], skin, skin), arm(R1, [.32, .72, -.02], [.05, .73, .12], skin, skin), shaft([[-.17, 1.12, .2], [-.17, 1.02, .31], [-.17, .86, .37], [-.17, .72, .385], [-.17, .58, .37], [-.17, .42, .31], [-.17, .32, .2]], .02, .014, '#7a4526', 6), bar([-.17, 1.115, .2], [-.05, .73, .1], .005, .005, '#fff3dc', 3), bar([-.17, .325, .2], [-.05, .73, .1], .005, .005, '#fff3dc', 3), bar([-.03, .73, .1], [-.19, .725, .56], .009, .009, '#d9b98c', 4)); const tip = facets(new T.ConeGeometry(.024, .07, 4), '#e4e0ea', METAL); tip.rotation.x = Math.PI / 2; tip.position.set(-.2, .725, .59); g.add(tip);
      const qv = group(loft([[0, .05, .05], [.32, .062, .062]], 8, '#7a4526'), loft([[.3, .068, .068], [.33, .068, .068]], 8, BRONZE, METAL), ...Array.from({ length: 5 }, (_, i) => group(bar([Math.cos(i * 1.3) * .03, .28, Math.sin(i * 1.3) * .03], [Math.cos(i * 1.3) * .035, .42, Math.sin(i * 1.3) * .035], .007, .007, '#d9b98c', 3), chunk(.02, Math.cos(i * 1.3) * .036, .43, Math.sin(i * 1.3) * .036, i % 2 ? c : c2, .5, 1.4, 1)))); qv.position.set(.1, .4, -.2); qv.rotation.z = -.35; g.add(qv); }
    g.scale.setScalar(1.2); return bake(group(g));
  }
  function goliath() { // 1 Samuel 17:5-7: helmet of brass, coat of mail, greaves, a target between his shoulders, and a spear like a weaver's beam
    if (GoliathW.ready) return GoliathW.piece();
    const skin = '#b97b57', c = '#8a2233', dk = '#2a1a19', g = new T.Group(), top = crown(head({ skin, brow: dk, tilt: .32, lift: -.004, thick: 1.7, nose: 1.25, jaw: 1.18 }), beard(dk, { long: 1.15, wide: 1.1, tip: .95, droop: .015 }), nape(dk, { low: .76, from: 1.7 }), plumes('#8a2233', '#f0dfc2', 1.15), loft([[.95, .182, .184], [1.0, .182, .184], [1.08, .15, .152], [1.15, .07, .07]], 11, BRONZE, METAL)); top.scale.multiplyScalar(.86); top.position.y = .79 * (1 - top.scale.y);
    for (const s of [-1, 1]) { const z = s * .06; g.add(bar([s * .1, .46, 0], [s * .125, .31, z], .098, .075, skin, 7), loft([[.12, .068, .078, s * .13, z], [.2, .062, .07, s * .13, z - .008], [.27, .078, .084, s * .128, z], [.33, .08, .086, s * .125, z + .006]], 8, BRONZE, METAL), chunk(.045, s * .125, .325, z + .075, '#f0c468'), boot(s * .13, z, s, '#4a2620', 1.4)); }
    g.add(loft([[.3, .285, .25], [.47, .235, .195]], 12, c, {}, .08)); for (let i = 0; i < 11; i++) { const a = (i + .5) / 11 * 6.2832; g.add(bar([Math.sin(a) * .245, .47, Math.cos(a) * .205], [Math.sin(a) * .3, .27, Math.cos(a) * .265], .036, .046, i % 2 ? '#5a3222' : '#7a4526', 4), chunk(.024, Math.sin(a) * .3, .285, Math.cos(a) * .268, BRONZE)); }
    g.add(loft([[.45, .235, .195], [.56, .235, .18], [.66, .27, .19], [.72, .24, .16], [.775, .1, .09]], 12, '#8a5b34'), scales([[.735, .22, .15], [.69, .262, .182], [.645, .268, .19], [.6, .258, .186], [.555, .244, .182], [.51, .238, .186], [.465, .242, .2]], 19, .062, ['#d9a24e', '#c88f3e', '#e6b562', '#b57f35']), loft([[.465, .252, .212], [.505, .25, .21]], 12, c), chunk(.05, 0, .485, .212, BRONZE), neck(skin), top);
    for (const s of [-1, 1]) g.add(loft([[.64, .085, .1, s * .27, 0], [.7, .095, .11, s * .262, 0], [.76, .05, .06, s * .23, 0]], 8, BRONZE, METAL), loft([[.65, .09, .105, s * .27, 0], [.67, .092, .107, s * .27, 0]], 8, c));
    g.add(cape(c, '#ff9aa0', { hem: .2, sweep: .12, wide: 1.12, top: .78 }));
    const A = (s, e, h) => group(bar([s * .25, .69, 0], e, .088, .078, skin, 7), chunk(.078, ...e, skin), bar(e, h, .072, .056, skin, 7), chunk(.072, ...h, skin), bar(mix(e, h, .35), mix(e, h, .8), .08, .068, BRONZE, 7, METAL)); g.add(A(1, [.4, .56, .06], [.42, .62, .24]), A(-1, [-.4, .54, .02], [-.4, .42, .2]));
    g.add(bar([.44, .02, .26], [.41, 1.42, .24], .034, .032, '#6b4024', 7)); for (let i = 0; i < 4; i++) g.add(loft([[-.012, .046, .046], [.012, .046, .046]], 7, '#e9d3a6')), g.children.at(-1).position.set(.435 - i * .006, .75 + i * .07, .254); { const q = facets(new T.OctahedronGeometry(.085, 0), '#c9c4d2', METAL); q.scale.set(1, 2.4, .5); q.position.set(.408, 1.58, .238); g.add(q); }
    g.add(sword([-.4, .42, .22], [-.52, .2, .62], '#d6d2de')); const tg = group(loft([[0, .15, .15], [.03, .145, .145], [.05, .05, .05]], 12, BRONZE, METAL), chunk(.035, 0, .06, 0, c)); tg.rotation.x = -Math.PI / 2; tg.position.set(0, .62, -.27); g.add(tg);
    const out = group(base('#8a2233'), g); g.scale.setScalar(1.62); g.position.y = -.06; out.children[0].scale.set(1.3, 1, 1.3); out.scale.setScalar(1.2); return bake(group(out));
  }

  // ---------- things to find, and places to use ----------
  function harp() { // David's lyre, resting on a low stool
    if (RoomKit.ready) return RoomKit.part('lyre', { s: .66, turn: -.25 });
    const g = group(block(.44, .05, .34, '#8a5b3e', 0, .2, 0), ...[-1, 1].flatMap(x => [-1, 1].map(z => bar([x * .17, 0, z * .12], [x * .15, .21, z * .1], .022, .02, WOOD, 5)))), h = group(loft([[0, .15, .06], [.1, .18, .075], [.2, .15, .06]], 9, '#a8642f'), loft([[.13, .06, .085], [.15, .06, .085]], 8, '#3a1d16'), shaft([[-.12, .16, 0], [-.19, .32, 0], [-.17, .48, 0], [-.21, .58, 0]], .026, .017, '#c98a45', 6), shaft([[.12, .16, 0], [.19, .32, 0], [.17, .48, 0], [.21, .58, 0]], .026, .017, '#c98a45', 6), bar([-.23, .53, 0], [.23, .53, 0], .018, .018, '#f0bd5e', 6, METAL), chunk(.03, -.215, .6, 0, '#f0bd5e'), chunk(.03, .215, .6, 0, '#f0bd5e')); for (let i = 0; i < 7; i++) h.add(bar([-.09 + i * .03, .16, .062], [-.13 + i * .0433, .53, .012], .0035, .0035, '#fff6dc', 3)); h.position.set(0, .25, 0); h.rotation.x = -.16; g.add(h); return bake(g);
  }
  const loaves = i => bake(i % 3 === 0 ? group(basket('#d9a05a'), ...[0, 1, 2, 3, 4].map(k => chunk(.07, Math.cos(k * 1.25) * .075, .2, Math.sin(k * 1.25) * .075, k % 2 ? '#d99a52' : '#c98644', 1.15, .75, 1, k))) : i % 3 === 1 ? group(block(.4, .04, .3, WOOD, 0, 0, 0), ...[[-.09, 0, .1], [.1, .02, .09], [0, -.05, .085]].map(([x, z, q], k) => loft([[.04 + (k === 2 ? .1 : 0), q, q, x, z], [.14 + (k === 2 ? .09 : 0), q * .98, q * .98, x, z]], 10, ['#f3dc9a', '#f8e7b4', '#efd488'][k], {}, .06))) : group(sack(-.06, 0, .02), sack(.12, 0, -.05), chunk(.05, -.06, .31, .02, '#e9c766')));
  const gift = i => bake(i % 2 ? group(at(lpJug('#7c3f6a'), 0, 0, 0, .4, .8), at(lpJug('#94527c'), .19, 0, .1, 1.4, .55)) : group(basket('#d9a05a'), ...[0, 1, 2, 3].map(k => chunk(.075, Math.cos(k * 1.57) * .07, .2, Math.sin(k * 1.57) * .07, k % 2 ? '#d99a52' : '#c98644', 1.15, .75, 1, k))));
  const stone1 = i => { const q = rnd(50 + i), g = group(loft([[.002, .15, .13], [.012, .14, .12]], 9, '#8a5530', {}, .08), pebble(.115, 0, .1, 0, ['#9a958a', '#aea99d', '#837e75', '#a39e92', '#bab5a9'][i % 5], q)); return bake(g); };
  function armourStand() { const g = group(bar([0, 0, 0], [0, .95, 0], .03, .026, WOOD, 6), bar([-.24, .68, 0], [.24, .68, 0], .024, .024, WOOD, 6), bar([-.17, .02, 0], [.17, .02, 0], .03, .03, WOOD, 6), bar([0, .02, -.17], [0, .02, .17], .03, .03, WOOD, 6)); g.position.set(.42, 0, -.42); return bake(group(g)); }
  function den(K) { // a dark hole among rocks: the lion's way home
    const g = group(at(cave(K.rock, K.rock2, K.bush), 0, 0, -.62, 0, .62)), q = rnd(44); for (let i = 0; i < 5; i++) g.add(bar([-.3 + q() * .6, .02, -.1 + q() * .3], [-.3 + q() * .6, .03, -.1 + q() * .3], .014, .012, '#efe2cb', 4)); return bake(g);
  }
  // Scenery for the town, the king's court, the valley and the coast.
  function pillar(h = 1.35, c = '#c9ab86') { return group(block(.42, .1, .42, shade(c, .85), 0, 0), loft([[.1, .16, .16], [.16, .19, .19], [.2, .15, .15], [h * .5, .14, .14], [h - .2, .12, .12], [h - .14, .15, .15], [h, .2, .2]], 12, c, {}, .07), loft([[.24, .155, .155], [.29, .155, .155]], 12, '#b8323f'), loft([[h - .27, .13, .13], [h - .23, .13, .13]], 12, '#e0a94e', METAL), block(.44, .09, .44, shade(c, 1.1), 0, h)); }
  function brazier() { const g = group(...[0, 2.1, 4.2].map(a => bar([Math.sin(a) * .2, 0, Math.cos(a) * .2], [Math.sin(a) * .09, .52, Math.cos(a) * .09], .02, .02, BRONZE, 5, METAL)), loft([[.48, .09, .09], [.56, .2, .2], [.62, .22, .22]], 10, BRONZE, METAL), loft([[.6, .17, .17], [.63, .15, .15]], 9, '#ff7a24')); for (const [x, z, h, w] of [[0, 0, .42, .1], [-.08, .04, .26, .065], [.08, .03, .3, .07]]) { const f = flame(h, w); f.position.set(x, .6, z); g.add(f); } return g; }
  const court = () => group(at(pillar(1.5), -.62, 0, -.1), at(pillar(1.5), .62, 0, -.1), block(1.7, .16, .36, '#d8bd98', 0, 1.6, -.1), block(1.05, 1.28, .05, '#8a2f4a', 0, .3, -.2, .06), block(1.05, .07, .06, '#e0a94e', 0, .5, -.19), block(1.05, .07, .06, '#e0a94e', 0, 1.42, -.19), at(brazier(), 0, 0, .3, 0, .9));
  function rug() { const g = new T.Group(); [[1.05, .75, '#8a2f4a', .006], [.93, .63, '#e0a94e', .01], [.85, .55, '#6a3d8f', .014], [.45, .28, '#e9d3a6', .018]].forEach(([w, d, c, y]) => { const o = block(w, .006, d, c, 0, y, 0, .05); g.add(o); }); for (let i = 0; i < 11; i++) for (const s of [-1, 1]) g.add(bar([-.5 + i * .1, .012, s * .375], [-.5 + i * .1, .006, s * .43], .01, .012, '#e9d3a6', 3)); return group(g, at(jars(), .3, .02, -.12, 0, .8), at(basket('#7c3f6a'), -.22, .02, .06, 0, .9)); }
  const terebinth = () => leafy(group(shaft([[0, 0, 0], [-.05, .26, .02], [.03, .52, 0], [.02, .95, 0]], .17, .06, '#6f5646', 7), shaft([[.0, .42, 0], [.24, .7, .04], [.5, .92, .05]], .09, .04, '#7d6351', 6), shaft([[-.02, .38, 0], [-.26, .68, .02], [-.5, .88, -.03]], .09, .04, '#6f5646', 6), ...[0, 1.6, 3.1, 4.6].map(a => bar([Math.cos(a) * .06, .14, Math.sin(a) * .06], [Math.cos(a) * .27, 0, Math.sin(a) * .27], .07, .03, '#6f5646', 5))), [[-.5, .98, 0, .3], [.52, 1.02, .05, .3], [0, 1.28, -.05, .36], [-.26, 1.22, .22, .25], [.28, 1.2, .24, .26], [.02, 1.02, .34, .23], [.05, 1.04, -.32, .26]], ['#5f8f45', '#7aa94f', '#4d7a3a', '#93bd5c'], 91, 13);
  const standard = () => { const g = group(bar([0, 0, 0], [0, 1.55, 0], .028, .022, '#5a3222', 6), loft([[0, .15, .15], [.08, .1, .1]], 7, '#8f8a9b'), at(loft([[-.02, .17, .17], [.02, .17, .17]], 14, BRONZE, METAL), 0, 1.62, 0)); g.children.at(-1).rotation.x = Math.PI / 2; for (let i = 0; i < 8; i++) { const a = i / 8 * 6.2832; g.add(at(facets(new T.ConeGeometry(.035, .11, 4), '#f0c468', METAL), Math.sin(a) * .215, 1.62 + Math.cos(a) * .215, 0)); g.children.at(-1).rotation.z = -a; } g.add(chunk(.07, 0, 1.62, .03, '#8a2233', 1, 1, .5), sheet([...quad([.03, 1.36, 0], [.03, 1.18, 0], [.42, 1.12, .06], [.42, 1.3, .06]), [[.42, 1.3, .06], [.42, 1.12, .06], [.62, 1.2, 0]]], '#8a2233', .1), sheet([...quad([-.03, 1.36, 0], [-.03, 1.18, 0], [-.42, 1.08, .06], [-.42, 1.26, .06]), [[-.42, 1.26, .06], [-.42, 1.08, .06], [-.6, 1.14, 0]]], '#39466f', .1)); return g; };
  const camp2 = i => LandKit.ready ? group(at(LandKit.part('tent', { s: .84, cloth: [[.42, 1.5, 2.9], [1.5, .6, .72], [.55, 1.25, 1.7]][i % 3] }), 0, 0, 0, -.38)) : tent(['#39466f', '#8a2233', '#4a4a5e'][i % 3], -.42, .1);
  function gate() { const c = '#c9ab86', dk = shade(c, .82), g = group(block(1.1, 1.0, .5, c, 0, 0, -.1, .06), block(.46, .74, .06, '#3a241f', 0, 0, .15), block(.6, .1, .1, WOOD, 0, .74, .16)); for (const s of [-1, 1]) { g.add(block(.5, 1.32, .66, shade(c, 1.05), s * .72, 0, -.04, .06), block(.56, .08, .72, dk, s * .72, 1.3, -.04)); for (let i = 0; i < 3; i++) g.add(block(.12, .14, .7, c, s * .72 + (i - 1) * .2, 1.38, -.04)); g.add(block(.1, .22, .03, '#3a241f', s * .72, .8, .29), chunk(.05, s * .34, .62, .19, '#ffb33d', .8, 1.5, .8), bar([s * .34, .35, .17], [s * .34, .58, .19], .018, .022, WOOD, 5), block(.16, .7, .02, s > 0 ? '#8a2233' : '#39466f', s * .72, .5, .3)); } for (let i = 0; i < 4; i++) g.add(block(.14, .14, .52, dk, -.36 + i * .24, 1.0, -.1)); for (let i = 0; i < 4; i++) g.add(block(.03, .72, .04, '#6b4024', -.15 + i * .1, 0, .17)); return g; }
  function boat() { const out = toned(), n = 7, L = i => -.72 + i * .24, w = i => .24 * Math.sin(Math.PI * (i + .6) / (n + .2)) ** .7, up = i => .06 * (i - 3) ** 2 * .5; for (let i = 0; i < n - 1; i++) for (const s of [-1, 1]) { const K0 = [L(i), .02 + up(i) * .6, 0], K1 = [L(i + 1), .02 + up(i + 1) * .6, 0], a = [L(i), .14 + up(i), s * w(i) * .8], b = [L(i + 1), .14 + up(i + 1), s * w(i + 1) * .8], c = [L(i), .28 + up(i), s * w(i)], d = [L(i + 1), .28 + up(i + 1), s * w(i + 1)]; out.add('#6b4024', ...quad(K0, K1, b, a)); out.add(i % 2 ? '#8a5b3e' : '#96673f', ...quad(a, b, d, c)); } const g = group(out.done(.1), bar([0, .1, 0], [0, 1.2, 0], .026, .02, WOOD, 6), bar([0, 1.1, -.36], [0, 1.1, .36], .018, .018, WOOD, 5), shaft([[-.72, .6, 0], [-.82, .74, 0], [-.76, .86, 0]], .035, .014, '#e0a94e', 5), block(.5, .03, .3, '#a9764f', 0, .16, 0)); const S1 = []; for (let i = 0; i < 4; i++) S1.push(...quad([.02 + .1 * Math.sin(i / 4 * 3.14), 1.08 - i * .17, -.34], [.02 + .1 * Math.sin(i / 4 * 3.14), 1.08 - i * .17, .34], [.02 + .1 * Math.sin((i + 1) / 4 * 3.14), 1.08 - (i + 1) * .17, .34], [.02 + .1 * Math.sin((i + 1) / 4 * 3.14), 1.08 - (i + 1) * .17, -.34])); g.add(sheet(S1, '#e9d3a6', .1), chunk(.09, .135, .78, 0, '#8a2233', .2, 1, 1)); return g; }
  // Who waits at the end. They stand beside the finish, never on it. [figure, how far from the middle of the circle]
  const FIG = { samuel, michal, throne, king, brother: i => brother(i) }, who = (n, i) => FIG[n](i);
  const HOST = { samuel: () => [who('samuel'), .98], michal: () => [who('michal'), .98], throne: () => [who('throne'), 1.16], saultent: () => [who('throne'), 1.16], king: () => [who('king'), 1.3], brothers: () => [group(who('brother', 0), at(who('brother', 1), -.8, 0, -.34, .35, .94), at(who('brother', 2), .74, 0, -.42, -.35, .92)), 1.02], gate: () => [gate(), 1.12] };
  // The finish: a golden star set in the stone. When the way is open it shines, with a light above it and an arrow pointing down.
  function goalMark(y = .052) {
    const g = new T.Group(), gold = '#f0b94c', S2 = [], D2 = [], R1 = (a, q, h) => [Math.sin(a) * q, h, Math.cos(a) * q]; for (let i = 0; i < 8; i++) { const a = i / 8 * 6.2832, q = i % 2 ? .17 : .285, b = .3927, tip = R1(a, q, .004), l = R1(a - b, .095, .004), k = R1(a + b, .095, .004); S2.push([[0, .03, 0], l, tip]); D2.push([[0, .03, 0], tip, k]); }
    const star = group(loft([[-.004, .32, .32], [.003, .32, .32], [.003, 0, 0]], 40, '#1d2f63', {}, .02), sheet(S2, '#ffe08a', .03), sheet(D2, '#e09a2e', .03), loft([[0, .318, .318], [.012, .318, .318], [.012, .288, .288], [0, .288, .288]], 40, gold, METAL, .03)); star.traverse(o => { if (o.isMesh) o.castShadow = false; }); star.position.y = y; g.add(bake(star));
    const soft = o => new T.MeshBasicMaterial({ color: '#ffd98a', transparent: true, opacity: o, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide, toneMapped: false });
    const beamMap = mats.beamMap ||= thin(4, 128, (x, y) => [255, 255, 255, 1 - y]);
    const lit = new T.Group(), bm = soft(.34); bm.map = beamMap; const beam = new T.Mesh(new T.CylinderGeometry(.37, .34, .95, 28, 1, true), bm); beam.position.y = y + .49; beam.renderOrder = 7;
    const ring = new T.Mesh(new T.RingGeometry(.4, .455, 40).rotateX(-Math.PI / 2), soft(.9)), pool = new T.Mesh(new T.PlaneGeometry(1.7, 1.7).rotateX(-Math.PI / 2), Object.assign(soft(.2), { map: halo() })); ring.position.y = y + .02; pool.position.y = y + .012;
    const arrow = new T.Group(), dn = facets(new T.ConeGeometry(.19, .27, 4).rotateX(Math.PI), '#ffbe2e', { emissive: '#b06a10', emissiveIntensity: .55 }, .1), up = facets(new T.ConeGeometry(.19, .1, 4), '#ffe6a0', { emissive: '#b06a10', emissiveIntensity: .55 }, .1); up.position.y = .185; arrow.add(dn, up); arrow.traverse(o => { o.castShadow = false; });
    arrow.children.forEach(o => { o.material = new T.MeshBasicMaterial({ vertexColors: true, toneMapped: false }); }); dn.position.y = .02; lit.add(beam, ring, pool); g.add(lit, arrow); g.userData = { on: true, tall: .62, tick(u) { const open = lit.visible = g.userData.on; arrow.visible = open; if (!open) return; const b = .5 + .5 * Math.sin(u * 2.6); ring.scale.setScalar(1 + b * .1); ring.material.opacity = .55 + b * .4; bm.opacity = .24 + b * .14; pool.material.opacity = .1 + b * .1; arrow.position.y = g.userData.tall + Math.sin(u * 2.6) * .09; arrow.rotation.y = u * 1.1; } }; g.userData.tick(0); return g;
  }
  const companion = (what, i) => { if (what === 'men') return follower(i); if (what === 'donkey') { const g = group(base('#d98a22'), at(donkey(), 0, .1, .02, 0, 1)); g.scale.setScalar(1.06); return bake(group(g)); } return lambPiece(i); };
  function david(withSpear, how = '') {
    const boy = how === 'young' || how === 'armour' || how === 'sword', clad = how === 'armour' || how === 'captain';
    const wool = '#d3b188', teal = '#1fa39a', hair = '#74352a', skin = '#d29a76', hide = '#8a5530', top = crown(head({ brow: '#5c2a20', skin: '#d29a76', tilt: .12, lift: .004, thick: 1.25, jaw: 1.05, nose: 1.02 })), g = group(base('#22aaa0'));
    // Bare shins and strapped sandals under a short tunic, one foot a little ahead.
    for (const [x, z] of [[-.085, -.045], [.085, .06]]) {
      const calf = [x * 1.01, .27, z - .006]; g.add(bar([x * .95, .44, z * .4], calf, .066, .054, skin), bar(calf, [x, .19, z - .014], .056, .037, skin), sandal(x, z, Math.sign(x), skin, hide));
    }
    // Undyed tunic, worn uneven at the hem, tied with rope.
    g.add(loft([[.3, .238, .215], [.42, .215, .185], [.5, .18, .148], [.62, .195, .15], [.7, .175, .13], [.765, .085, .08]], 9, wool, {}, .09));
    for (let i = 0; i < 9; i++) { const q = (i + .5) / 9 * 6.2832, n = (i % 3) * .018; g.add(solid([[Math.sin(q - .33) * .236, .304, Math.cos(q - .33) * .213], [Math.sin(q + .33) * .236, .304, Math.cos(q + .33) * .213], [Math.sin(q) * .238, .262 - n, Math.cos(q) * .216]], [[0, 1, 2]], shade(wool, .9))); }
    g.add(loft([[.484, .2, .168, 0, 0, 0], [.503, .206, .174, 0, 0, .2], [.522, .198, .166, 0, 0, .4]], 9, '#e9d3a6'), chunk(.03, .045, .5, .172, '#e9d3a6'), bar([.05, .495, .178], [.062, .35, .205], .013, .015, '#e9d3a6', 4), bar([.036, .495, .178], [.026, .385, .2], .013, .015, '#e9d3a6', 4));
    // His sling, tucked in the rope on the right.
    g.add(bar([.13, .51, .145], [.165, .39, .175], .01, .01, hide, 4), chunk(.036, .168, .37, .18, hide, 1.25, .7, .7), bar([.172, .36, .178], [.15, .27, .19], .01, .01, hide, 4));
    // A woven mantle down his back, and a sheepskin over his shoulders.
    const back = cape(teal, '#a8fff0', { hem: .25, sweep: .075, top: .75 }); back.material = woven('#22aaa0', '#efe0bd', '#a8fff0'); g.add(back);
    const fleece = (n, rx, rz, y, q, off) => { for (let i = 0; i < n; i++) { const a = (i + off) / n * 6.2832; if (Math.cos(a) > .93) continue; g.add(chunk(q * (.92 + (i % 3) * .08), Math.sin(a) * rx, y - Math.max(0, Math.cos(a)) * .02, Math.cos(a) * rz - .008, i % 2 ? '#fff6e4' : '#efe2cb', 1.1, .85, 1, i * 1.7)); } };
    fleece(13, .2, .15, .705, .07, .5); fleece(10, .135, .115, .765, .058, 0);
    g.add(neck(skin), top);
    // Short cropped curls. A solid cap of hair covers the whole skull first, so there is nothing to see through; the curls sit half sunk in it.
    top.add(loft([[.97, .15, .152, 0, -.004], [1.02, .15, .154, 0, -.008], [1.066, .118, .124, 0, -.012], [1.096, .055, .06, 0, -.014]], 10, hair, {}, .1));
    { const rows = [[.846, 2.0, .137], [.862, 1.95, .152], [.905, 1.88, .158], [.945, 1.42, .157], [.985, 1.3, .154]], n = 9, P = [], F = []; // back and sides, trimmed round the ears
      rows.forEach(([y, a0, q], j) => { for (let i = 0; i <= n; i++) { const a = a0 + (6.2832 - 2 * a0) * i / n, k = i === 0 || i === n ? .138 : q; P.push([Math.sin(a) * k, y, Math.cos(a) * k - .003]); if (j && i) { const b = j * (n + 1) + i, c = b - n - 1; F.push([c - 1, c, b, b - 1]); } } });
      top.add(solid(P, F, hair, .1)); }
    const curl = (n, y, q, z, size, from = 0, off = 0) => { for (let i = 0; i < n; i++) { const a = from + (6.2832 - 2 * from) * (from ? i / (n - 1) : (i + off) / n); top.add(chunk(size * (.92 + (i % 3) * .08), Math.sin(a) * q, y + (i % 2) * .006, Math.cos(a) * q + z, i % 3 ? hair : shade(hair, 1.22), 1, .8, 1, a * 2.3)); } };
    curl(12, 1.03, .133, -.006, .043); curl(9, 1.068, .094, -.01, .044, 0, .5); curl(5, 1.093, .045, -.012, .042); // crown and fringe
    curl(8, .938, .137, -.004, .04, 1.62); curl(7, .893, .137, -.004, .04, 2.02); // sides and nape
    top.add(loft([[.968, .168, .17, 0, -.005], [.998, .166, .168, 0, -.005]], 10, '#c4603a'), loft([[.976, .1715, .1735, 0, -.005], [.985, .1705, .1725, 0, -.005]], 10, '#f3e2bd'), chunk(.026, .17, .975, -.02, '#c4603a'));
    g.add(arm([.165, .68, .01], [.285, .56, .05], [.318, .55, .19], wool, skin)); // staff hand
    g.add(arm([-.165, .68, .01], [-.27, .55, .03], [-.255, .43, .15], wool, skin));
    // The shepherd's bag of 1 Samuel 17:40: a leather scrip with a flap, on a strap across his chest.
    const bag = group(loft([[-.085, .075, .04], [-.02, .092, .052], [.055, .08, .042]], 6, hide), loft([[.0, .088, .057], [.06, .086, .05], [.07, .07, .04]], 6, '#a86c3f'), chunk(.018, 0, .0, .056, '#efe0bd')); bag.position.set(-.18, .37, .2); bag.rotation.y = -.45; g.add(bag, shaft([[.12, .69, .13], [.0, .59, .168], [-.15, .43, .21]], .017, .017, '#6b4024', 4));
    if (clad) { // scale armour over the tunic
      g.add(scales([[.7, .19, .15], [.655, .2, .158], [.61, .2, .16], [.565, .197, .16], [.52, .2, .168], [.475, .212, .182]], 15, .06, how === 'captain' ? ['#d9a24e', '#c88f3e', '#e6b562'] : ['#b9a58c', '#a8957e', '#cbb89d']));
      if (how === 'captain') { g.add(loft([[.49, .214, .184], [.53, .212, .182]], 10, '#7a2c34', {}, .08)); for (const s of [-1, 1]) g.add(loft([[.66, .075, .085, s * .2, 0], [.71, .07, .08, s * .19, 0], [.745, .03, .04, s * .165, 0]], 7, BRONZE, METAL)); }
      else top.add(loft([[.955, .2, .206, 0, 0], [1.02, .202, .208], [1.12, .17, .176], [1.2, .085, .085], [1.25, .012, .012]], 9, BRONZE, METAL), loft([[.945, .212, .218], [.98, .21, .216]], 9, '#8a5b34'), ...[-1, 1].map(s => loft([[.82, .012, .04, s * .165, .03], [.96, .02, .07, s * .182, .01]], 4, BRONZE, METAL))); // Saul's helmet, too big for him
    }
    if (withSpear) g.add(lpSpear([.27, .1, .15], [.365, 1.3, .25]));
    else if (how === 'captain') g.add(sword([.318, .55, .19], [.36, 1.12, .33]));
    else if (how === 'sword') { const s = sword([.318, .55, .19], [.5, 1.62, .3], '#e9e5f0'); s.scale.x = 1.5; g.add(s); } // Goliath's own, far too big for him
    else g.add(shaft([[.27, .1, .15], [.35, 1.06, .235], [.36, 1.125, .238], [.39, 1.175, .239], [.436, 1.196, .239], [.48, 1.176, .239], [.505, 1.13, .239], [.5, 1.07, .239]], .023, .02, '#9a6a45'));
    if (boy) { const k = .85, stand = g.children[0], inner = new T.Group(); g.children.slice(1).forEach(o => inner.add(o)); top.scale.multiplyScalar(1.1); top.position.y = .79 * (1 - top.scale.y); inner.scale.setScalar(k); inner.position.y = .1 * (1 - k); g.add(stand, inner); } // a boy: smaller, with a larger head
    g.scale.setScalar(1.2); return bake(group(g));
  }

  // s stands, p walks, t turns. Each has a pose and gear that tell you how he behaves.
  // Hair that falls from under a helmet or turban: a thick cap round the back of the head, ending in chunky locks.
  function nape(c, { low = .8, top = .985, wide = .158, from = 1.72 } = {}) {
    const n = 9, W = 6.2832 - from * 2, q = rnd(733), tr = [], dark = [], P = (i, y, R0) => { const a = from + W * i / n; return [Math.sin(a) * R0, y, Math.cos(a) * R0]; };
    for (let i = 0; i < n; i++) {
      const e = Math.sin(Math.PI * (i + .5) / n), y1 = low + (1 - e) * .035 + (i % 2) * .018, m = i + .5, out = wide + .012 + (i % 2) * .012;
      const A = P(i, top, wide - .012), B = P(i + 1, top, wide - .012), C = P(i, .9, wide), D = P(i + 1, .9, wide), M0 = P(m, .915, out + .012), E0 = P(i, y1 + .03, wide - .006), F = P(i + 1, y1 + .03, wide - .006), M1 = P(m, y1 + .028, out), tip = P(m, y1 - .022, wide - .022), in0 = P(i, y1 + .03, .11), in1 = P(i + 1, y1 + .03, .11);
      tr.push([A, C, M0], [A, M0, B], [B, M0, D], [C, E0, M1], [C, M1, M0], [M0, M1, F], [M0, F, D]); dark.push([E0, tip, M1], [M1, tip, F], [E0, in0, tip], [tip, in1, F], [in0, in1, tip]);
    }
    return group(sheet(tr, c, .16), sheet(dark, shade(c, .72), .1));
  }
  // The new pawns stand on the foot of the set he is played in: his own colour in the ring, and the point shows where he looks.
  const pawnFoot = (c, wide = 1.26) => { const g = new T.Group(); g.add(base(c, true)); g.scale.set(wide, 1.2, wide); return { g, top: .12 }; };
  // The violet guard's lamp: a living flame over the carved one, with a small quiet halo, so that the clay stays visible.
  const litGuard = () => { const g = VioletGuard.piece(), f = mesh(new T.LatheGeometry([[0, 0], [.036, .02], [.049, .05], [.04, .085], [.022, .125], [.007, .16], [0, .172]].map(([r, y]) => new T.Vector2(r, y)), 10), glow('#ff8a24'), .383, .795, .384, false), i = mesh(new T.LatheGeometry([[0, 0], [.02, .012], [.027, .035], [.018, .07], [0, .1]].map(([r, y]) => new T.Vector2(r, y)), 8), glow('#ffd070'), .383, .805, .424, false); i.scale.set(1, 1, .5);
    const h = new T.Sprite(mats.haloV ||= new T.SpriteMaterial({ map: halo(), transparent: true, toneMapped: false, opacity: .22, blending: T.AdditiveBlending, depthWrite: false })); h.position.set(.383, .87, .40); h.scale.setScalar(.62); g.add(f, i, h); return g; };
  // The carved Philistine army. The violet one's torch burns with a living flame, like the lamp of Saul's violet guard.
  const litTorch = () => { const g = PhilViolet.piece(), x = 12.2 * .033, y = 29.9 * .033, z = 9.2 * .033, turned = (P, n) => new T.LatheGeometry(P.map(([r, y]) => new T.Vector2(r, y)), n);
    const f = mesh(turned([[0, 0], [.058, .012], [.076, .055], [.062, .105], [.036, .155], [.014, .2], [0, .222]], 10), glow('#ff8a24'), x, y, z, false), i = mesh(turned([[0, 0], [.03, .015], [.042, .045], [.028, .09], [0, .135]], 8), glow('#ffd070'), x, y + .008, z + .05, false); i.scale.set(1, 1, .7);
    const h = new T.Sprite(mats.haloV ||= new T.SpriteMaterial({ map: halo(), transparent: true, toneMapped: false, opacity: .22, blending: T.AdditiveBlending, depthWrite: false })); h.position.set(x, y + .1, z + .02); h.scale.setScalar(.8); g.add(f, i, h); return g; };
  const philPawn = t => t === 's' ? PhilRed.ready ? PhilRed.piece() : null : t === 'p' ? PhilGold.ready ? PhilGold.piece() : null : PhilViolet.ready ? litTorch() : null;
  const pawn = t => t === 't' && VioletGuard.ready ? litGuard() : t === 'p' && GoldGuard.ready ? GoldGuard.piece() : t === 's' && Soldier.ready ? Soldier.piece(pawnFoot('#c93345', 1.3)) : t === 'a' && GreenArcher.ready ? GreenArcher.piece() : null;
  function guard(t, army, nth = 0) {
    if (t === 'g') return goliath(); { const p = army && (t === 's' || t === 'p' || t === 't') ? philPawn(t) : pawn(t); if (p) return p; } if (t === 'a' || army) return t === 'l' || t === 'b' ? guard(t) : philistine(t);
    if (t === 'l' || t === 'b') { const g = group(base(t === 'l' ? '#e07a2c' : '#a06a44', true), at(t === 'l' ? lion(nth % 2) : bear(), 0, .1, 0, 0, t === 'l' ? .98 : 1)); g.scale.setScalar(1.2); return bake(group(g)); }
    const g = new T.Group(), dark = '#33211f', skin = { s: '#b97b57', p: '#c98f68', t: '#a56b4b' }[t];
    if (t === 's') { // planted like a wall: breastplate, big shield, upright spear
      const c = '#b8323f', d = '#8a2233';
      g.add(base('#c93345', true), loft([[.1, .29, .25], [.24, .265, .225], [.48, .2, .165]], 10, c), loft([[.44, .215, .18], [.52, .19, .16], [.64, .225, .175], [.715, .2, .145], [.75, .1, .09]], 8, BRONZE, METAL), loft([[.445, .222, .186], [.485, .212, .178]], 8, d));
      for (let i = 0; i < 9; i++) { const a = (i + .5) / 9 * 6.2832; g.add(bar([Math.sin(a) * .218, .455, Math.cos(a) * .184], [Math.sin(a) * .262, .29, Math.cos(a) * .224], .034, .042, i % 2 ? d : '#d9a24e', 4)); }
      const top = crown(head({ skin, brow: '#2a1a19', tilt: .3, lift: -.003, thick: 1.5, nose: 1.15, jaw: 1.08 }), beard(dark, { wide: 1.06, tip: 1.05, long: .95, droop: .012 }), loft([[.968, .175, .178], [1.005, .172, .175], [1.09, .12, .122], [1.18, .055, .056], [1.26, .008, .008]], 8, BRONZE, METAL), loft([[.957, .185, .188], [.99, .183, .186]], 8, d)); g.add(neck(skin), top); // stern
      top.add(nape(dark, { low: .795, from: 1.75 })); for (const x of [-1, 1]) top.add(loft([[.835, .01, .028, x * .152, .03], [.965, .018, .055, x * .166, .01]], 4, BRONZE, METAL));
      g.add(arm([.19, .68, 0], [.3, .55, .05], [.315, .6, .19], c, skin), arm([-.19, .68, 0], [-.29, .54, .08], [-.17, .5, .23], c, skin), lpSpear([.32, .05, .22], [.32, 1.3, .22]));
      const sh = group(loft([[0, .225, .225], [.035, .215, .215], [.075, .07, .07], [.1, .02, .02]], 10, c), loft([[-.005, .24, .24], [.02, .235, .235]], 10, BRONZE, METAL), chunk(.055, 0, .085, 0, BRONZE)); sh.rotation.x = Math.PI / 2; sh.position.set(-.16, .46, .27); g.add(sh);
    }
    if (t === 'p') { // mid-stride: bare legs, short cape, spear over the shoulder
      const c = '#a8552a', d = '#f0b24c', gold = '#f0a02c';
      g.add(base('#f0a02c', true));
      for (const [x, z, k] of [[-.09, .15, .05], [.09, -.14, .02]]) g.add(bar([x * .9, .46, z * .1], [x, .3, z * .7 + k], .07, .056, SKIN), bar([x, .3, z * .7 + k], [x, .23, z - .01], .05, .038, SKIN), boot(x, z, Math.sign(x), '#6b3a22'));
      g.add(loft([[.32, .24, .24], [.42, .215, .2], [.52, .175, .15], [.64, .2, .155], [.71, .18, .13], [.76, .085, .08]], 9, c), loft([[.5, .188, .162], [.55, .182, .156]], 9, d), chunk(.036, 0, .525, .16, BRONZE));
      g.add(cape(gold, '#fff0b8', { hem: .34, sweep: .13, wide: .95 }), loft([[.7, .19, .15], [.76, .16, .135], [.795, .095, .095]], 8, gold));
      const top = crown(head({ skin, brow: '#4a2415', tilt: .02, lift: .006 }), beard('#552a18', { long: .55, tip: .9, wide: .98, droop: .004 }), loft([[.962, .172, .176], [1.012, .17, .174], [1.08, .125, .13], [1.125, .05, .055]], 8, BRONZE, METAL)); g.add(neck(skin), top); top.add(nape('#552a18', { low: .825, wide: .156 })); // wide awake
      for (let i = 0; i < 6; i++) { const a = -1.0 + i * .42; const q = facets(new T.BoxGeometry(.045, .095, .088), i % 2 ? '#c4472f' : '#e0603a'); q.position.set(0, 1.012 + Math.cos(a) * .15, -Math.sin(a) * .185); q.rotation.x = -a; top.add(q); }
      g.add(arm([.18, .68, 0], [.29, .55, .02], [.2, .64, .16], c, skin), arm([-.18, .68, 0], [-.28, .54, -.07], [-.3, .4, .02], c, skin), lpSpear([.2, .5, .42], [.21, 1.2, -.55]));
    }
    if (t === 't') { // always looking round: robe wound with a sash, hand at his brow, lantern out
      const c = '#7c5bd0', d = '#4b348f', pale = '#efe4ff';
      g.add(base('#8a66ea', true), loft([[.1, .285, .25, 0, 0, 0], [.22, .262, .228, 0, 0, .12], [.36, .222, .19, 0, 0, .26], [.5, .178, .148, 0, 0, .4], [.63, .2, .152, 0, 0, .5], [.71, .178, .132, 0, 0, .55], [.765, .085, .08, 0, 0, .55]], 9, c));
      g.add(loft([[.48, .196, .165, 0, 0, .4], [.545, .19, .16, 0, 0, .45]], 9, pale), bar([.15, .725, .09], [.03, .63, .165], .036, .036, pale, 4), bar([.03, .63, .165], [-.12, .53, .16], .036, .036, pale, 4), bar([-.13, .5, .13], [-.17, .24, .215], .03, .045, pale, 4), bar([.15, .725, -.09], [.03, .63, -.165], .036, .036, pale, 4), bar([.03, .63, -.165], [-.12, .53, -.155], .036, .036, pale, 4));
      const top = crown(head({ skin, brow: '#241a2c', tilt: .16, lift: -.005, thick: 1.2, nose: 1.1 }), beard('#2d2233', { long: 1.5, tip: .25, wide: .95, droop: .03 })); g.add(neck(skin), top); top.add(nape('#2d2233', { low: .78, wide: .155, from: 1.85 })); // narrowed, searching
      top.add(loft([[.96, .168, .17, 0, 0, 0], [.985, .192, .195, 0, 0, .3], [1.03, .178, .18, 0, 0, .6]], 8, pale), loft([[1.02, .165, .168, .01, 0, .3], [1.065, .17, .172, -.01, 0, .7], [1.105, .13, .132, -.01, 0, 1]], 8, '#d5c2fa'), loft([[1.095, .115, .117, 0, 0, .6], [1.14, .1, .1, 0, 0, 1], [1.18, .03, .03, 0, 0, 1.3]], 7, c), chunk(.035, 0, 1.0, .19, '#ffcb6b'));
      g.add(arm([-.18, .68, 0], [-.31, .74, .13], [-.15, .985, .225], c, skin), arm([.18, .68, 0], [.28, .55, .08], [.31, .6, .23], c, skin));
      const lan = group(loft([[-.17, .055, .055], [-.155, .055, .055]], 6, BRONZE, METAL), loft([[-.03, .058, .058], [.015, .015, .015]], 6, BRONZE, METAL), mesh(new T.CylinderGeometry(.04, .04, .12, 6), glow('#ffdf8a'), 0, -.092, 0, false), bar([0, .01, 0], [0, .075, 0], .008, .008, d, 4)); lan.position.set(.31, .5, .25); g.add(lan);
    }
    g.scale.setScalar(1.2); return bake(group(g));
  }

  function king() { // Saul asleep on his back, spear in the ground at his bolster, jug at his side
    if (SaulKit.ready) { const g = SaulKit.asleep(), j = lpJug(), light = new T.PointLight('#ffc766', 7, 4, 1.6); bake(j); j.scale.setScalar(.9); j.position.set(.76, 0, -.12); light.color.set('#ffb45e'); light.intensity = 2.6; light.position.set(0, 2, .5); g.add(j, light); g.userData = { light }; return g; }
    const g = new T.Group();
    g.add(...[[.86, .05, 1.5, '#7d3557', .025], [.74, .05, 1.38, '#e8c9a0', .07]].map(([w, h, d, c, y]) => { const o = facets(new T.BoxGeometry(w, h, d, 4, 1, 6), c, {}, .05); o.position.y = y; return o; }));
    for (let i = 0; i < 9; i++) for (const s of [-1, 1]) g.add(bar([-.4 + i * .1, .03, s * .74], [-.4 + i * .1, .012, s * .82], .014, .02, '#f0b24c', 4));
    const pil = facets(new T.BoxGeometry(.6, .13, .27, 3, 1, 2), '#b8455a'); pil.position.set(0, .15, -.5); g.add(pil);
    const top = crown(head({ skin: '#c99a7c', brow: '#8d8288', tilt: -.22, lift: .002, thick: 1.4, nose: 1.12 }), beard('#8d8288', { long: 1.25, tip: .7, wide: 1.04, droop: .025 })), man = group(neck('#c99a7c'), top); // grey beard, tired face
    for (let i = 0; i < 7; i++) { const a = 1.5 + i / 6 * 3.28; top.add(chunk(.065, Math.sin(a) * .135, .93, Math.cos(a) * .135, '#8d8288', 1, 1.3, 1, i)); }
    top.add(loft([[.985, .158, .16], [1.045, .165, .167]], 8, '#f2b53c', METAL)); for (let i = 0; i < 8; i++) { const a = i / 8 * 6.2832, q = facets(new T.ConeGeometry(.048, .11, 4), '#f7c455', METAL); q.position.set(Math.sin(a) * .155, 1.09, Math.cos(a) * .155); top.add(q); }
    man.rotation.x = -Math.PI / 2; man.position.set(0, .31, .42); g.add(man);
    g.add(chunk(.2, 0, .2, -.23, '#fbead0', 1.25, .55, .8)); // shoulders under the blanket's edge
    // The blanket: one low-poly sheet, lifted by his chest, knees and feet.
    { const W = 8, D = 10, G = new T.PlaneGeometry(.84, .98, W, D).rotateX(-Math.PI / 2), p = G.attributes.position, r = rnd(41);
      for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i) + .24, e = Math.max(0, 1 - (Math.abs(x) / .3) ** 2.4), len = .24 - Math.max(0, z) * .12 + .05 * Math.exp(-(((z - .3) / .12) ** 2)) + .07 * Math.exp(-(((z - .6) / .07) ** 2)); p.setXYZ(i, x + (r() - .5) * .025, .1 + e * len * Math.min(1, Math.max(0, .735 - z) / .07) + r() * .018, z + (r() - .5) * .02); }
      G.computeVertexNormals(); g.add(facets(G, '#7a4bb0', {}, .13)); }
    g.add(bar([-.37, .125, -.255], [-.2, .28, -.255], .026, .026, '#f0b24c', 4), bar([-.2, .28, -.255], [0, .355, -.255], .026, .026, '#f0b24c', 4), bar([0, .355, -.255], [.2, .28, -.255], .026, .026, '#f0b24c', 4), bar([.2, .28, -.255], [.37, .125, -.255], .026, .026, '#f0b24c', 4));
    g.add(bar([.25, .24, -.2], [.27, .31, .04], .06, .062, '#fbead0'), bar([.27, .31, .04], [.06, .38, .1], .045, .038, SKIN), chunk(.056, .04, .385, .11, SKIN)); // an arm resting on his chest
    g.add(lpSpear([.56, 0, -.5], [.53, 1.3, -.5])); const j = lpJug(); j.scale.setScalar(.82); j.position.set(-.62, 0, -.42);
    const light = new T.PointLight('#ffc766', 7, 4, 1.6); light.position.y = 1.5;
    g.add(j, light); bake(g); g.userData = { light }; return g;
  }

  function plaque(text) { // an engraved brass plate with scooped corners, on a dark wood backing
    const W = 3.7, H = .5, Q = 1480, h = 200, cv = document.createElement('canvas'); cv.width = Q; cv.height = h; const x = cv.getContext('2d'), map = new T.CanvasTexture(cv); map.colorSpace = T.SRGBColorSpace; map.anisotropy = 16;
    const line = (i, k) => { x.beginPath(); x.moveTo(i + k, i); x.lineTo(Q - i - k, i); x.arc(Q - i, i, k, Math.PI, Math.PI / 2, true); x.lineTo(Q - i, h - i - k); x.arc(Q - i, h - i, k, -Math.PI / 2, Math.PI, true); x.lineTo(i + k, h - i); x.arc(i, h - i, k, 0, -Math.PI / 2, true); x.lineTo(i, i + k); x.arc(i, i, k, Math.PI / 2, 0, true); x.closePath(); };
    const draw = () => {
      const m = x.createLinearGradient(0, 0, Q, h); [['#c98f3c', 0], ['#f3cf86', .22], ['#dba954', .42], ['#ffe6a8', .6], ['#d39c46', .8], ['#efc87a', 1]].forEach(([c, k]) => m.addColorStop(k, c)); x.fillStyle = m; x.fillRect(0, 0, Q, h);
      const q = rnd(12); for (let i = 0; i < 420; i++) { x.fillStyle = q() > .5 ? 'rgba(255,248,214,.09)' : 'rgba(110,60,10,.07)'; x.fillRect(q() * Q - 200, q() * h, 200 + q() * 700, 1); } // brushed
      for (const [d, c] of [[2, 'rgba(255,246,210,.85)'], [0, '#5b2f14']]) { x.strokeStyle = c; x.lineWidth = 4; x.save(); x.translate(0, d); line(17, 34); x.stroke(); x.restore(); }
      let f = 104; x.textAlign = 'center'; x.textBaseline = 'middle'; const font = () => { x.font = f + 'px Marcellus, Georgia, serif'; }; font(); while (x.measureText(text).width > Q - 420) { f -= 4; font(); }
      for (const [d, c] of [[3, 'rgba(255,248,216,.9)'], [0, '#46210f']]) { x.fillStyle = c; x.fillText(text, Q / 2, h / 2 + 5 + d); // cut into the metal: dark letters, a bright lower edge
        for (const s of [-1, 1]) { const u = Q / 2 + s * (Q / 2 - 118), v = h / 2 + 8 + d; x.beginPath(); x.moveTo(u - 34, v); x.lineTo(u + 22, v); x.lineTo(u + 44, v - 14); x.quadraticCurveTo(u + 30, v + 32, u, v + 32); x.quadraticCurveTo(u - 26, v + 30, u - 34, v); x.fill(); x.beginPath(); x.moveTo(u + 40, v - 20); x.quadraticCurveTo(u + 26, v - 34, u + 42, v - 60); x.quadraticCurveTo(u + 58, v - 34, u + 40, v - 20); x.fill(); } }
      map.needsUpdate = true; };
    draw(); document.fonts?.load('104px Marcellus').then(draw, () => {});
    const shape = (a, b, k) => { const s = new T.Shape(); s.moveTo(-a + k, -b); s.lineTo(a - k, -b); s.absarc(a, -b, k, Math.PI, Math.PI / 2, true); s.lineTo(a, b - k); s.absarc(a, b, k, -Math.PI / 2, -Math.PI, true); s.lineTo(-a + k, b); s.absarc(-a, b, k, 0, -Math.PI / 2, true); s.lineTo(-a, -b + k); s.absarc(-a, -b, k, Math.PI / 2, 0, true); return s; };
    const plate = (s, d, m, z) => { const o = mesh(new T.ExtrudeGeometry(s, { depth: d, bevelEnabled: true, bevelSize: .014, bevelThickness: .014, bevelSegments: 1, curveSegments: 6 }), m); o.position.z = z; return o; };
    const G = new T.ShapeGeometry(shape(W / 2, H / 2, .1), 8), P = G.attributes.position, U = G.attributes.uv; for (let i = 0; i < P.count; i++) U.setXY(i, P.getX(i) / W + .5, P.getY(i) / H + .5);
    const face = mesh(G, new T.MeshStandardMaterial({ map, metalness: .3, roughness: .38, emissive: '#ffffff', emissiveMap: map, emissiveIntensity: .16 }), 0, 0, .062); face.castShadow = false;
    const g = group(plate(shape(W / 2 + .1, H / 2 + .055, .12), .02, mat('#2c1512', { roughness: .4 }), 0), plate(shape(W / 2, H / 2, .1), .02, brass(), .026), face);
    for (const s of [-1, 1]) g.add(mesh(new T.SphereGeometry(.026, 10, 6), brass(), s * (W / 2 - .085), 0, .06)); return g;
  }

  // ---------- places ----------
  // Joins all the flat-shaded planes of a model into one mesh, so that a phone draws a whole scene quickly.
  function bake(g) {
    g.updateMatrixWorld(true); const inv = g.matrixWorld.clone().invert(), sets = new Map(), M = new T.Matrix4();
    g.traverse(o => { if (o.isMesh && o.material.vertexColors) { const k = o.material; sets.has(k) || sets.set(k, []); sets.get(k).push(o); } });
    for (const [m, list] of sets) {
      if (list.length < 2) continue;
      const n = list.reduce((s, o) => s + o.geometry.attributes.position.count, 0), P = new Float32Array(n * 3), N3 = new Float32Array(n * 3), C = new Float32Array(n * 3); let i = 0;
      for (const o of list) { const q = o.geometry; q.computeVertexNormals(); q.applyMatrix4(M.multiplyMatrices(inv, o.matrixWorld)); P.set(q.attributes.position.array, i); N3.set(q.attributes.normal.array, i); C.set(q.attributes.color.array, i); i += q.attributes.position.array.length; o.parent.remove(o); q.dispose(); }
      const q = new T.BufferGeometry(); q.setAttribute('position', new T.BufferAttribute(P, 3)); q.setAttribute('normal', new T.BufferAttribute(N3, 3)); q.setAttribute('color', new T.BufferAttribute(C, 3)); g.add(mesh(q, m));
    }
    return g;
  }
  const at = (o, x, y, z, ry = 0, s = 1) => { o.position.set(x, y, z); o.rotation.y = ry; o.scale.multiplyScalar(s); return o; };
  const block = (w, h, d, c, x = 0, y = 0, z = 0, vary) => { const o = facets(new T.BoxGeometry(w, h, d), c, {}, vary); o.position.set(x, y + h / 2, z); return o; };
  const WOOD = '#8a5b3e', DARK = '#5a3527', LINEN = '#f0dfc2';

  // Plants of the land: olive, acacia, date palm, cypress, broom, reeds, anemones.
  // Rocks with real corners: a rough solid, squashed and knocked about.
  function rock(R0, x, y, z, c, q, sx = 1, sy = .8, sz = 1) { const o = new T.DodecahedronGeometry(R0, 0), p = o.attributes.position, seen = {}; for (let i = 0; i < p.count; i++) { const k = [p.getX(i), p.getY(i), p.getZ(i)].map(v => v.toFixed(3)).join(), m = seen[k] ||= .82 + q() * .36; p.setXYZ(i, p.getX(i) * m * sx, p.getY(i) * m * sy, p.getZ(i) * m * sz); } const f = facets(o, c, {}, .13); f.position.set(x, y, z); f.rotation.y = q() * 6; return f; }
  const olive = () => leafy(group(shaft([[0, 0, 0], [.06, .2, .02], [.02, .4, 0], [-.2, .8, .05]], .115, .035, '#7b6353', 6), shaft([[.03, .32, 0], [.18, .55, -.03], [.33, .8, -.04]], .07, .032, '#8a7160', 5), bar([.02, .1, .04], [.13, 0, .1], .05, .03, '#7b6353', 5), bar([0, .1, 0], [-.13, 0, .03], .05, .03, '#7b6353', 5)),
    [[-.25, .92, .05, .25], [.08, 1.04, -.08, .29], [.37, .9, 0, .24], [.04, .84, .22, .2], [-.02, 1.24, 0, .19]], ['#8fae52', '#a9c266', '#7b9a48', '#bcd07c'], 51, 12);
  const acacia = () => leafy(group(shaft([[0, 0, 0], [-.03, .24, 0], [.05, .5, 0], [.06, 1, .02]], .08, .025, '#6b4a38', 5), shaft([[.04, .44, 0], [-.14, .68, .03], [-.31, .94, .05]], .05, .022, '#6b4a38', 5), shaft([[.05, .5, 0], [.24, .7, -.03], [.39, .97, -.05]], .05, .022, '#6b4a38', 5)),
    [[-.36, .98, .05, .25, .5], [.42, 1.01, -.05, .27, .5], [.04, 1.13, .08, .3, .5], [-.12, 1.08, -.2, .24, .5], [.2, 1.06, -.22, .22, .5], [.12, 1.0, .26, .2, .5]], ['#8a9850', '#94a358', '#74833f', '#a9b56a'], 71, 11);
  function date(h = 1.45) { // a palm with broad folded leaves and a ringed trunk
    const g = group(), q = rnd(Math.round(h * 100)); let X = 0;
    for (let i = 0; i < 6; i++) { const x0 = .034 * i * i * .22, x1 = .034 * (i + 1) ** 2 * .22; g.add(loft([[i * h / 6, .078 - i * .005, .078 - i * .005, x0], [(i + .9) * h / 6, .108 - i * .006, .108 - i * .006, x1], [(i + 1) * h / 6, .085 - i * .005, .085 - i * .005, x1]], 6, i % 2 ? '#7a5545' : '#8c654f', {}, .1)); X = x1; }
    for (let i = 0; i < 10; i++) { // each leaf: a raised rib, two halves that fall away from it, and a notched edge
      const a = i * 2.4, up = i % 3 === 0 ? .2 : .06, len = .74 + q() * .16, ca = Math.cos(a), sa = Math.sin(a), n = 6, tr = [], rib = k => [X + ca * len * k, h + up * Math.sin(k * 2.4) * 1.6 - .5 * k * k + .02, sa * len * k], wd = k => .165 * Math.sin(Math.PI * Math.min(1, k * .86 + .12)) + .004;
      for (let j = 0; j < n; j++) for (const s of [-1, 1]) { const A = rib(j / n), B = rib((j + 1) / n), e = (P, k, d) => [P[0] - sa * wd(k) * s * d, P[1] - wd(k) * .55, P[2] + ca * wd(k) * s * d]; tr.push([A, B, e(B, (j + 1) / n, j % 2 ? 1 : .8)], [A, e(B, (j + 1) / n, j % 2 ? 1 : .8), e(A, j / n, j % 2 ? .62 : 1)]); }
      g.add(sheet(tr, ['#4f9a5e', '#66b06a', '#3f8652'][i % 3], .11));
    }
    for (let i = 0; i < 4; i++) g.add(chunk(.055, X + Math.cos(i * 1.6) * .1, h - .07, Math.sin(i * 1.6) * .1, '#b0592f')); return g;
  }
  function cedar(h = 1.45) { // skirts of branches, each cut to points
    const g = group(bar([0, 0, 0], [0, .3, 0], .065, .055, '#7a4a35', 6)), n = 9, L = 4;
    for (let k = 0; k < L; k++) { const y0 = .2 + k * (h - .3) / (L + .35), R0 = .44 - k * .092, y1 = y0 + (h - .2) / L * 1.28, tr = [], P = i => { const a = i / (n * 2) * 6.2832 + k * .5, z = i % 2 ? 1 : .8; return [Math.sin(a) * R0 * z, y0 + (i % 2 ? -.035 : .05), Math.cos(a) * R0 * z]; }, t1 = k === L - 1 ? .001 : R0 * .22, Q = i => { const a = i / (n * 2) * 6.2832 + k * .5; return [Math.sin(a) * t1, y1, Math.cos(a) * t1]; }; for (let i = 0; i < n * 2; i++) { tr.push([P(i), P(i + 1), Q(i + 1)], [P(i), Q(i + 1), Q(i)], [P(i + 1), P(i), [0, y0 + .09, 0]]); } g.add(sheet(tr, ['#3f7d5c', '#478a63', '#52986b', '#62a877'][k], .09)); }
    return g;
  }
  function cypress(h = 1.4) { // a tall flame of upright leaves, row over row
    const g = group(bar([0, 0, 0], [0, .24, 0], .055, .05, DARK, 6)), q = rnd(Math.round(h * 70)), rad = k => .215 * Math.sin(Math.PI * Math.min(1, .22 + k * .8)) ** .8 * (1 - k * .55) + .004, Y = k => .13 + k * (h - .2), out = {}, n = 7, L = 7;
    g.add(loft([0, .2, .5, .8, .98].map(k => [Y(k), rad(k) * .86, rad(k) * .86]), 7, '#467a44'));
    for (let j = 0; j < L; j++) for (let i = 0; i < n; i++) { const k = j / L, a = (i + (j % 2) / 2) / n * 6.2832 + q() * .15, w = .5 * 6.2832 / n * 1.12, p = (b, kk, m) => [Math.sin(b) * rad(kk) * m, Y(kk), Math.cos(b) * rad(kk) * m], A = p(a - w, k, .98), B = p(a + w, k, .98), M = p(a, k + .07, 1.2), tip = p(a, Math.min(1, k + .27), 1.13); tip[1] += .02; (out[['#5d9152', '#6fa45e', '#4f8349'][(i + j * 2) % 3]] ||= []).push([A, M, tip], [M, B, tip], [A, B, M]); }
    for (const c in out) g.add(sheet(out[c], c, .1)); return g;
  }
  const shrub = (c = '#6f9a5c', s = 1) => { const g = leafy(group(), [[0, .11, 0, .165], [.18, .085, .05, .12], [-.16, .08, .07, .115], [.04, .1, .17, .11]], [c, shade(c, 1.24), shade(c, .82), shade(c, 1.1)], 83, 9); g.scale.setScalar(s); return g; };
  const blade = (x, z, h, a, lean, c, w = .02) => { const dx = Math.cos(a) * lean, dz = Math.sin(a) * lean, sx = -Math.sin(a) * w, sz = Math.cos(a) * w, m = [x + dx * .35, h * .6, z + dz * .35], e = [x + dx, h, z + dz]; return [c, [[[x - sx, 0, z - sz], [x + sx, 0, z + sz], [m[0] + sx * .8, m[1], m[2] + sz * .8]], [[x - sx, 0, z - sz], [m[0] + sx * .8, m[1], m[2] + sz * .8], [m[0] - sx * .8, m[1], m[2] - sz * .8]], [[m[0] - sx * .8, m[1], m[2] - sz * .8], [m[0] + sx * .8, m[1], m[2] + sz * .8], e]]]; };
  const tuft = (c, r, n = 7) => { const g = group(), sets = {}; for (let i = 0; i < n; i++) { const [k, tr] = blade((r() - .5) * .07, (r() - .5) * .07, .13 + r() * .15, i / n * 6.28 + r(), .05 + r() * .09, i % 3 ? c : shade(c, 1.22)); (sets[k] ||= []).push(...tr); } for (const k in sets) g.add(sheet(sets[k], k, .08)); return g; };
  const flowers = (r, c = '#e0445a') => { const g = tuft('#6f9a55', r, 4); for (let i = 0; i < 4; i++) { const x = (r() - .5) * .32, z = (r() - .5) * .26, h = .13 + r() * .08; g.add(bar([x, 0, z], [x, h, z], .008, .008, '#6f9a55', 3), chunk(.036, x, h + .02, z, i % 2 ? c : '#fff0dc', 1, .7, 1)); } return g; };
  const reeds = r => { const g = group(); for (let i = 0; i < 8; i++) { const x = (r() - .5) * .34, z = (r() - .5) * .22, h = .34 + r() * .3, l = (r() - .5) * .12; g.add(bar([x, 0, z], [x + l, h, z], .014, .009, '#8ba35c', 4)); if (i % 2) g.add(bar([x + l, h - .02, z], [x + l * 1.2, h + .12, z], .028, .024, '#8a5a38', 5)); } return g; };
  const boulder = (r, c, s = 1) => { const g = group(rock(.23, 0, .12, 0, c, r, 1.2, .85), rock(.14, .25, .07, .08, shade(c, 1.1), r), rock(.1, -.21, .05, .13, shade(c, .92), r)); g.scale.setScalar(s); return g; };
  const pebbles = (r, c) => group(...[0, 1, 2].map(i => rock(.045 + r() * .04, (i - 1) * .14 + r() * .05, .024, r() * .14, i % 2 ? c : shade(c, .88), r, 1.15, .7)));

  // Built things.
  const lerp = (a, b, k) => '#' + new T.Color(a).lerp(new T.Color(b), k).getHexString();
  // Coloured triangles gathered by tone, then made into sheets.
  function toned() { const m = {}; return { add: (c, ...tr) => (m[c] ||= []).push(...tr), done: (vary = .06) => group(...Object.keys(m).map(c => sheet(m[c], c, vary))) }; }
  // A mountain: peaks rise from a loose net of points. Each face is coloured by how steep and how high it is.
  function massif(peaks, W, D, c, c2, cap, seed) {
    const q = rnd(seed), nx = Math.round(W / .15), nz = Math.round(D / .15), out = toned(), P = [], top = Math.max(...peaks.map(p => p[2])), PH = peaks.map(() => q() * 6);
    const high = (x, z) => peaks.reduce((m, [a, b, h, R0], i) => { const dx = x - a, dz = z - b, an = Math.atan2(dz, dx), d = Math.hypot(dx, dz) / (R0 * (1 + .2 * Math.cos(an * 3 + PH[i]) + .1 * Math.cos(an * 5 + PH[i] * 2))); return Math.max(m, d < 1 ? h * (.72 * (1 - d) + .28 * (1 - d * d)) : 0); }, 0);
    for (let j = 0; j <= nz; j++) for (let i = 0; i <= nx; i++) { let x = -W / 2 + W * (i + (q() - .5) * .62) / nx, z = -D / 2 + D * (j + (q() - .5) * .62) / nz; peaks.forEach(p => { if (Math.hypot(p[0] - x, p[1] - z) < .075) { x = p[0]; z = p[1]; } }); let y = high(x, z); if (y) y = Math.max(.01, y * (.93 + q() * .14)); P.push([x, y - .02, z]); }
    const face = (A, B, C) => {
      if (Math.max(A[1], B[1], C[1]) < 0) return; const n = new T.Vector3(...B).sub(new T.Vector3(...A)).cross(new T.Vector3(...C).sub(new T.Vector3(...A))).normalize(), y = (A[1] + B[1] + C[1]) / 3 / top;
      out.add(y > .7 - (n.y > .5 ? .1 : 0) + (q() - .5) * .08 ? cap : n.y > .62 ? shade(c2, 1.06) : n.y > .42 ? c2 : y < .22 ? shade(c, .84) : c, [A, B, C]);
    };
    for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const a = P[j * (nx + 1) + i], b = P[j * (nx + 1) + i + 1], d = P[(j + 1) * (nx + 1) + i], e = P[(j + 1) * (nx + 1) + i + 1]; if (Math.abs(a[1] - e[1]) < Math.abs(b[1] - d[1])) { face(a, d, e); face(a, e, b); } else { face(a, d, b); face(b, d, e); } }
    return out.done(.05);
  }
  // Layered rock: rings [height, half width, half depth, shift x, shift z] and a colour for each layer. Buttresses run down through every layer.
  function strata(rings, tones, n, seed, rough = .3) {
    const q = rnd(seed), m = Array.from({ length: n }, (_, i) => 1 - rough / 2 + (i % 2 ? .3 : .7) * rough + (q() - .5) * rough * .5), out = toned();
    const R = rings.map(([y, a, b, sx = 0, sz = 0]) => m.map((k, i) => { const w = (i + .5) / n * 6.2832, j = k + (q() - .5) * .05; return [Math.sin(w) * a * j + sx, y + (y ? (q() - .5) * .035 : 0), Math.cos(w) * b * j + sz]; }));
    for (let k = 0; k < R.length - 1; k++) for (let i = 0; i < n; i++) { const h = (i + 1) % n; out.add(tones[k], ...quad(R[k][i], R[k][h], R[k + 1][h], R[k + 1][i])); }
    const e = R.at(-1), y = rings.at(-1), mid = [y[3] || 0, y[0] + .02, y[4] || 0]; for (let i = 0; i < n; i++) out.add(tones.at(-1), [mid, e[i], e[(i + 1) % n]]);
    return out.done(.06);
  }
  // Fallen stones along the foot, so that a big rock grows out of the ground.
  const scree = (list, c, seed) => { const q = rnd(seed); return list.map(([x, z, s], i) => rock(s, x, s * .42, z, i % 2 ? c : shade(c, 1.12), q, 1.15, .85)); };
  const mesa = (c, c2) => { const a = shade(c, 1.08), b = '#e2b283', d = '#a5633f'; return group(
    strata([[0, .84, .64], [.2, .72, .54], [.24, .66, .49], [.52, .62, .46], [.56, .67, .5], [.66, .66, .49], [.7, .59, .44], [1.0, .55, .41], [1.04, .61, .46], [1.16, .59, .44], [1.17, .5, .37]], [d, a, c, b, b, a, d, b, c2, shade(b, 1.08)], 14, 77),
    strata([[0, .4, .36, .72, .26], [.16, .34, .3, .72, .25], [.19, .3, .26, .72, .25], [.42, .28, .24, .72, .24], [.45, .32, .28, .72, .24], [.55, .3, .26, .72, .24], [.56, .24, .2, .72, .24]], [d, a, c, b, c2, shade(b, 1.08)], 10, 41), ...scree([[-.72, .42, .13], [-.3, .66, .09], [.2, .66, .12], [1.05, .5, .08]], c2, 9)); };
  const cliff = (c, c2, bush) => group(massif([[-.12, -.14, 1.72, .92], [.5, -.02, 1.12, .66], [-.66, .02, .92, .58], [.12, .3, .56, .5], [-.36, .34, .4, .4]], 2.3, 1.7, c, c2, LandKit.ready ? '#efcf9f' : '#f1ebee', 311), ...scree([[-.62, .56, .13], [-.42, .68, .08], [.62, .5, .15], [.85, .42, .09]], c2, 23), at(shrub(bush, .62), .36, .02, .66), at(shrub(bush, .45), -.86, .02, .42));
  // A hillside with a real hollow in it: rings run over the opening like a rainbow, from the dark inside out to the skyline and down behind.
  function cave(c, c2, bush) {
    const q = rnd(613), n = 12, out = toned(), rows = [[.15, .3, -.12, 0], [.2, .4, .2, 0], [.27, .5, .5, .05], [.36, .6, .56, .1], [.56, .8, .42, .16], [.8, 1.02, .14, .2], [.92, 1.2, -.14, .22], [.96, .95, -.42, .14], [.9, .02, -.66, 0]], tones = ['#0d0810', '#150d18', shade(c, .62), c2, c, shade(c, .95), c2, c];
    const P = rows.map(([a, h, z, j], k) => Array.from({ length: n + 1 }, (_, i) => { const w = i / n * Math.PI, m = 1 + (q() - .5) * j * 1.5, co = Math.cos(w), sg = Math.sign(co) * Math.abs(co) ** .8; return [sg * a * m, k === 8 ? -.02 : (i % n ? Math.sin(w) ** .8 * h * m * (k > 4 ? 1 + .13 * Math.sin(w * 3 + .7) : 1) : -.02), z + (q() - .5) * j * .8]; }));
    for (let k = 0; k < rows.length - 1; k++) for (let i = 0; i < n; i++) { const tr = quad(P[k][i], P[k + 1][i], P[k + 1][i + 1], P[k][i + 1]); tr.forEach((t3, h) => out.add(k > 2 && k < 7 && (i * 7 + k * 3 + h) % 5 === 0 ? shade(c2, 1.07) : tones[k], t3)); }
    for (let i = 1; i < n - 1; i++) out.add('#070409', [P[0][0], P[0][i], P[0][i + 1]]);
    out.add('#1d131d', ...quad([-.27, .008, .52], [.27, .008, .52], [.15, .008, -.12], [-.15, .008, -.12]));
    const g = group(out.done(.05), ...scree([[-.47, .66, .15], [.5, .64, .17], [-.68, .52, .1], [.72, .52, .1], [.33, .74, .07]], c2, 57), at(shrub(bush, .7), -.8, .02, .5), at(shrub(bush, .5), .3, .9, .2), at(shrub(bush, .42), -.3, .74, .4));
    return g;
  }
  function ruin() { // a broken gateway, grown over with ivy
    const g = group(), c = '#e0c8a2', c2 = '#cbb089', q = rnd(71), st = (w, h, d, x, y, z, ry = 0) => { const o = block(w, h, d, q() > .5 ? c : c2, 0, 0, 0, .07); o.position.set(x, y + h / 2, z); o.rotation.y = ry; g.add(o); };
    for (let y = 0; y < 5; y++) st(.27 - y * .006, .2, .27, -.42, y * .2, 0, (q() - .5) * .12); for (let y = 0; y < 3; y++) st(.27, .2, .27, .36, y * .2, 0, (q() - .5) * .14);
    st(.62, .15, .31, -.24, 1.0, 0, .04); st(.3, .12, .29, .36, .6, .01, .2); st(.34, .16, .24, .1, 0, .32, .6); st(.2, .13, .2, .66, 0, .2, -.4); for (let i = 0; i < 4; i++) st(.24, .05, .2, -.62 + i * .3, 0, .36 + (i % 2) * .07, q());
    const lf = {}; for (let i = 0; i < 64; i++) { const k = i / 64, top = i < 26, x = top ? -.55 + k * 1.5 : -.56 + q() * .15, y = top ? 1.12 + q() * .06 : 1.1 - (k - .4) * 1.55, z = .15 + q() * .05 - (top && i % 3 ? .1 : 0), s = .045 + q() * .03, a = q() * 6, col = ['#3f8f52', '#57a85f', '#2f7646'][i % 3], v = w => [x + Math.cos(a + w) * s, y + Math.sin(a + w) * s, z + Math.sin(a * 3 + w) * .025]; (lf[col] ||= []).push([v(0), v(2.1), v(4.2)]); } for (const k in lf) g.add(sheet(lf[k], k, .12)); return g;
  }
  function house(o = {}) { // a flat-roofed village house: parapet, stair to the roof, awning, lit window
    const w = o.w || 1, h = o.h || .74, d = o.d || .74, c = o.c || '#e3caa2', dk = shade(c, .84), lt = shade(c, 1.1), g = group(block(w, h, d, c, 0, 0, 0, .05), block(w + .05, .05, d + .05, dk, 0, 0));
    for (const [W, D, x, z] of [[w + .06, .07, 0, d / 2], [w + .06, .07, 0, -d / 2], [.07, d + .06, w / 2, 0], [.07, d + .06, -w / 2, 0]]) g.add(block(W, .1, D, lt, x, h, z, .05));
    for (let i = 0; i < 4; i++) g.add(bar([-w * .36 + i * w * .24, h * .86, d / 2 - .04], [-w * .36 + i * w * .24, h * .86, d / 2 + .08], .022, .022, WOOD, 5)); // roof beams
    g.add(block(.25, .43, .03, '#3a241f', -w * .2, 0, d / 2), block(.31, .05, .06, WOOD, -w * .2, .43, d / 2), block(.035, .43, .05, WOOD, -w * .2 - .14, 0, d / 2), block(.035, .43, .05, WOOD, -w * .2 + .14, 0, d / 2), block(.36, .035, .16, dk, -w * .2, 0, d / 2 + .07));
    g.add(block(.16, .17, .025, '#ffcf7a', w * .24, .34, d / 2, 0), block(.2, .03, .06, WOOD, w * .24, .31, d / 2), block(.02, .17, .04, WOOD, w * .24, .34, d / 2), block(.16, .02, .04, WOOD, w * .24, .415, d / 2));
    if (o.stair !== 0) for (let i = 0; i < 6; i++) g.add(block(.24, h * (i + 1) / 6.6, .12, i % 2 ? c : dk, w / 2 + .12, 0, d / 2 - .06 - i * .12, .05));
    if (o.awning !== 0) { const q = sheet([...quad([-w * .42, h * .82, d / 2], [w * .02, h * .82, d / 2], [w * .04, h * .66, d / 2 + .28], [-w * .44, h * .66, d / 2 + .28])], o.cloth || '#b8455a', .1); g.add(q, bar([-w * .43, 0, d / 2 + .27], [-w * .43, h * .67, d / 2 + .27], .015, .015, WOOD, 5), bar([w * .035, 0, d / 2 + .27], [w * .035, h * .67, d / 2 + .27], .015, .015, WOOD, 5)); }
    g.add(at(lpJug(), w * .3, h + .02, 0, 1, .55), at(bedroll('#3f93b4'), -w * .2, h + .02, -.1, .4, .7)); return g;
  }
  const village = () => group(at(house({ w: .82, h: .66, cloth: '#2f8f8a' }), -.5, 0, .12, .16), at(house({ w: .74, h: 1.0, d: .66, c: '#d8b98e', awning: 0, stair: 0 }), .12, 0, -.34, -.05), at(house({ w: .72, h: .6, d: .62, c: '#ecd6b2', stair: 0 }), .78, 0, .1, -.2));
  function drystone(n, h = 3, seed = 3) { // a dry-stone wall, each course set over the joints of the last
    const g = group(), q = rnd(seed), cs = LandKit.ready ? ['#c2935f', '#d3a872', '#b38350', '#ddb884'] : ['#b3a595', '#c4b7a4', '#9f9284', '#d0c4b0']; for (let y = 0; y < h; y++) for (let i = 0; i < n - (y % 2); i++) g.add(rock(.088, (i - (n - 1 - (y % 2)) / 2) * .165 + (q() - .5) * .02, .06 + y * .105, (q() - .5) * .03, cs[Math.floor(q() * 4)], q, 1.12, .72, 1)); return g;
  }
  const terrace = K => group(at(drystone(9, 3, 7), 0, 0, .3), at(drystone(5, 2, 9), .52, 0, -.12, .3), at(leafy(group(bar([0, 0, 0], [.03, .3, 0], .05, .035, '#7b6353', 5)), [[0, .42, 0, .2], [.14, .36, .05, .13]], ['#7fae52', '#98c266', '#5f8f45'], 31, 11), -.35, 0, -.12), at(shrub(K.bush, .7), .1, 0, .02));
  function sheaf(s = 1, seed = 5) { // barley cut and tied
    const out = toned(), q = rnd(seed), cs = ['#e2b550', '#f0c969', '#cf9f3f', '#f7dc92']; for (let i = 0; i < 46; i++) { const a = i * 2.4, k = Math.sqrt((i + .5) / 46), r0 = .15 * k, r1 = .05 * k, r2 = (.13 + q() * .06) * k, h = .52 + q() * .1, c = cs[i % 4], P = (R0, y, o) => [Math.cos(a) * R0 - Math.sin(a) * o, y, Math.sin(a) * R0 + Math.cos(a) * o], w = .011; out.add(c, ...quad(P(r0, 0, -w), P(r0, 0, w), P(r1, .25, w), P(r1, .25, -w)), ...quad(P(r1, .25, -w), P(r1, .25, w), P(r2, h, w), P(r2, h, -w))); const e = P(r2 * 1.32, h + .15, 0); out.add(cs[(i + 1) % 4], [P(r2, h - .02, -.024), P(r2, h - .02, .024), e], [P(r2 * .8, h, 0), P(r2 * 1.35, h + .05, 0), e]); }
    const g = group(out.done(.1), loft([[.215, .062, .062], [.25, .07, .07], [.285, .062, .062]], 8, '#a8642f', {}, .12)); g.scale.setScalar(s); return g;
  }
  const sheaves = () => group(at(sheaf(1.15, 5), -.22, 0, .02, .3), at(sheaf(1.05, 6), .2, 0, -.1, 1.4), at(sheaf(.95, 7), .06, 0, .26, 2.2));
  function stalks(list, seed) { // standing barley: bent stems with heavy bearded ears
    const out = toned(), q = rnd(seed), cs = ['#d8b24e', '#e9c766', '#c49a3c', '#b6a24a']; list.forEach(([x, z, h], i) => { const a = q() * 6.28, l = .05 + q() * .07, c = Math.cos(a), s = Math.sin(a), w = .012, P = (k, y, o = 0) => [x + c * l * k - s * o, y, z + s * l * k + c * o], t1 = cs[i % 4], t2 = cs[(i + 1) % 2]; out.add(t1, ...quad(P(0, 0, -w), P(0, 0, w), P(.35, h * .7, w), P(.35, h * .7, -w))); out.add(t2, [P(.3, h * .66, -.026), P(.3, h * .66, .026), P(1.5, h * 1.04)], [P(.1, h * .7), P(.9, h * .72), P(1.5, h * 1.04)], [P(1.2, h * .95, -.02), P(1.2, h * .95, .02), P(2.3, h * 1.2)]); if (i % 3 === 0) out.add('#a9ad55', [P(0, h * .3, -.01), P(0, h * .3, .01), [x - c * .11, h * .46, z - s * .11]]); }); return out.done(.12);
  }
  const barley = () => { const q = rnd(88), l = []; for (let i = 0; i < 13; i++) for (let j = 0; j < 7; j++) l.push([-.62 + i * .1 + (q() - .5) * .06, -.3 + j * .1 + (q() - .5) * .06, .42 + q() * .16]); return stalks(l, 8); };
  const barleyRing = () => { const q = rnd(404), l = []; for (let i = 0; i < 175; i++) { const a = .62 + q() * 5.04, d = .5 + q() * .25, b = .5 - Math.cos(a) * .5; l.push([Math.sin(a) * d, Math.cos(a) * d, .34 + b * .3 + q() * .1]); } return sway(bake(group(stalks(l, 9), at(sheaf(.62, 3), -.62, 0, .42)))); }; // a place to hide in the standing corn
  const canyon = (c, c2) => group(strata([[0, 1.0, .5], [.22, .92, .44], [.27, .84, .39], [.62, .8, .37], [.66, .87, .41], [.8, .85, .4], [.84, .74, .34], [1.22, .7, .32], [1.27, .78, .36], [1.42, .75, .35], [1.44, .64, .29]], [shade(c, .8), c, shade(c, .88), c2, '#efc39a', c, shade(c, .84), c2, '#efc39a', shade(c2, 1.1)], 17, 131), strata([[0, .42, .34, -.78, .34], [.3, .36, .29, -.78, .33], [.34, .42, .33, -.78, .33], [.5, .4, .31, -.78, .33], [.52, .32, .25, -.78, .33]], [shade(c, .8), c, c2, shade(c2, 1.1)], 11, 43), ...scree([[.2, .56, .13], [.45, .6, .09], [.95, .5, .14], [-.25, .55, .08]], c2, 29));
  const arch = (c, c2) => { const q = rnd(77), pts = Array.from({ length: 9 }, (_, i) => { const a = Math.PI * (i / 8); return [Math.cos(a) * .52 * (1 + (q() - .5) * .08), .28 + Math.sin(a) * .78 * (1 + (q() - .5) * .08), (q() - .5) * .08]; }); return group(hideRock(pts, c, c2), strata([[0, .34, .32, .55], [.2, .27, .26, .55], [.24, .31, .29, .55], [.4, .24, .23, .54]], [shade(c, .82), c2, c], 10, 14), strata([[0, .38, .34, -.55], [.16, .31, .28, -.55], [.2, .35, .31, -.55], [.42, .25, .24, -.54]], [shade(c, .82), c2, c], 10, 15), ...scree([[.1, .3, .09], [-.2, .36, .07], [.86, .3, .1]], c2, 6)); };
  function hideRock(pts, c, c2) { const n = 9, q = rnd(19), out = toned(), Q = pts.map(p => new T.Vector3(...p)), R = Q.map((p, i) => { const d = Q[Math.min(i + 1, Q.length - 1)].clone().sub(Q[Math.max(0, i - 1)]).normalize(), z = new T.Vector3(0, 0, 1), s = z.clone().cross(d).normalize(), m = .2 + .035 * Math.cos(i * 1.7); return Array.from({ length: n }, (_, k) => { const a = k / n * 6.2832, w = m * (.88 + q() * .24); return p.clone().addScaledVector(z, Math.cos(a) * w * 1.15).addScaledVector(s, Math.sin(a) * w).toArray(); }); }); for (let i = 0; i < R.length - 1; i++) for (let k = 0; k < n; k++) { const h = (k + 1) % n; out.add([c, c2, shade(c, .88), '#efc39a'][(i + (k > 4 ? 1 : 0)) % 4], ...quad(R[i][k], R[i][h], R[i + 1][h], R[i + 1][k])); } return out.done(.08); }
  const graze = r => group(at(sheep({ graze: true }), -.28, 0, .06, .7 + r(), .95), at(sheep({ graze: true, face: '#e9d8c2', wool: ['#f2e3cb', '#fff3de', '#e2d0b4', '#d9c4a4'] }), .36, 0, -.12, -1.1 - r(), .88));
  const pen = () => { const g = group(at(sheep(), -.2, 0, .02, .6, .82), at(sheep({ ram: true, face: '#3f3432' }), .26, 0, -.08, -.7, .86)); for (let i = 0; i < 6; i++) { const a = 1.0 + i * .86, n = 4; g.add(at(drystone(n, 3, 20 + i), Math.sin(a) * .66, 0, Math.cos(a) * .52, a)); } for (let i = 0; i < 12; i++) { const a = .75 + i / 11 * 4.75; g.add(chunk(.075, Math.sin(a) * .66, .36, Math.cos(a) * .52, i % 2 ? '#8a7a4a' : '#75683e', 1.5, .7, 1, i)); } return g; };
  const poppies = r => { const g = tuft('#7fae4c', r, 5); for (let i = 0; i < 5; i++) { const x = (r() - .5) * .4, z = (r() - .5) * .3, h = .12 + r() * .1, c = ['#e8404a', '#f7c53d', '#fff6e4', '#8a63d8'][Math.floor(r() * 4)]; g.add(bar([x, 0, z], [x, h, z], .008, .007, '#6f9a45', 3), loft([[h, .012, .012, x, z], [h + .022, .042, .042, x, z], [h + .03, .03, .03, x, z]], 5, c, {}, .1), chunk(.013, x, h + .032, z, '#ffe08a')); } return g; };
  // The sheepfold: a round pen of stone with thorn along the top, open wherever a path comes in. A lamp burns at its gate.
  function fold(K, n) {
    const carved = LandKit.ready, g = new T.Group(), kit = group(loft([[.004, .6, .6], [.012, .56, .56]], 14, '#c9a868', {}, .12)), q = rnd(5), open2 = [Math.PI, Math.PI / 2, 0, -Math.PI / 2].filter((_, d) => n[d] >= 0), cs = ['#b3a595', '#c4b7a4', '#9f9284', '#d0c4b0'];
    if (carved) { // the same pale stone as the great fold: low walls between the ways in, lowest on the near side
      const O = open2.map(a => (a + 6.2832) % 6.2832).sort((a, b) => a - b), gap = .47, seg = Math.PI / 6;
      O.forEach((a, i) => { const from = a + gap, to = (O[i + 1] ?? O[0] + 6.2832) - gap, n2 = Math.max(1, Math.ceil((to - from) / seg - .02)), st = n2 > 1 ? (to - from - seg) / (n2 - 1) : 0; for (let k = 0; k < n2; k++) { const m = from + seg / 2 + st * k; g.add(LandKit.part(Math.cos(m) > .45 ? 'wall2' : 'wall3', { s: .93, turn: m })); } });
      for (const b of open2) for (const s of [-1, 1]) { const p = LandKit.part('post', { s: .92, turn: b }); p.position.set(Math.sin(b + s * .47) * .62, 0, Math.cos(b + s * .47) * .62); g.add(p); }
    } else for (let y = 0; y < 3; y++) for (let i = 0; i < 24; i++) { const a = (i + (y % 2) / 2) / 24 * 6.2832; if (open2.some(b => Math.abs(Math.atan2(Math.sin(a - b), Math.cos(a - b))) < .47)) continue; const near = .5 + Math.cos(a) * .5; if (y > 1 && near > .7) continue; const o = rock(.092, Math.sin(a) * .66, .06 + y * .105, Math.cos(a) * .66, cs[Math.floor(q() * 4)], q, 1.05, .74, 1); kit.add(o); if (y === 2) for (const s of [-1, 1]) kit.add(bar([Math.sin(a) * .66, .3, Math.cos(a) * .66], [Math.sin(a + s * .16) * (.66 + q() * .1), .42 + q() * .06, Math.cos(a + s * .16) * (.66 + q() * .1)], .013, .004, '#6f5f3a', 4)); }
    if (!carved) for (const b of open2) for (const s of [-1, 1]) { const x = Math.sin(b + s * .47) * .66, z = Math.cos(b + s * .47) * .66; kit.add(bar([x, 0, z], [x, .5, z], .042, .036, WOOD, 6), chunk(.05, x, .52, z, '#a9764f')); }
    for (let i = 0; i < 16; i++) { const a = q() * 6.28, d = q() * .45; kit.add(bar([Math.cos(a) * d, .02, Math.sin(a) * d], [Math.cos(a) * d + (q() - .5) * .2, .025, Math.sin(a) * d + (q() - .5) * .2], .008, .006, '#efd48a', 3)); } // straw
    g.add(bake(kit)); const lamp = lampStand(); lamp.scale.setScalar(.7); const free = [.785, -.785, 2.356, -2.356].map(a => a + Math.PI).find(a => !open2.some(b => Math.abs(Math.atan2(Math.sin(a - b), Math.cos(a - b))) < .6)) ?? 3.9; lamp.position.set(Math.sin(free) * .98, -.05, Math.cos(free) * .98); g.add(lamp); g.userData.lamp = lamp; return g;
  }
  // Playing pieces for the shepherd's chapter.
  const lambPiece = i => { const c = ['#d2455a', '#2f8fae', '#e0912f'][i % 3]; const g = group(base(c), at(lamb(c, i), 0, .1, .02, 0, 1.12)); g.scale.setScalar(1.02); return bake(group(g)); };

  function booth() { const g = group(); for (const x of [-.32, .32]) for (const z of [-.26, .26]) g.add(bar([x * 1.15, 0, z * 1.15], [x, .95, z], .035, .028, WOOD, 5)); g.add(block(.78, .05, .66, '#a9764f', 0, .5)); for (let i = 0; i < 6; i++) g.add(bar([-.45, .97 + (i % 2) * .025, -.36 + i * .145], [.45, .97 + (i % 2) * .025, -.36 + i * .145], .06, .06, i % 2 ? '#8fa35e' : '#a3ae68', 5)); for (let i = 0; i < 4; i++) g.add(bar([-.09, .1 + i * .12, .4 - i * .025], [.09, .1 + i * .12, .4 - i * .025], .014, .014, WOOD, 4)); g.add(bar([-.09, 0, .43], [-.09, .56, .31], .017, .017, WOOD, 4), bar([.09, 0, .43], [.09, .56, .31], .017, .017, WOOD, 4)); return g; }
  function well() { const g = group(...(LandKit.ready ? [at(LandKit.part('jug', { s: 1 }), .56, 0, .2, .6)] : []), loft([[0, .4, .4], [.27, .37, .37]], 10, '#b9a9a4', {}, .2), loft([[.27, .4, .4], [.34, .39, .39]], 10, '#d6c8bf'), loft([[.342, .28, .28], [.346, .28, .28]], 10, '#3f7f93')); for (const x of [-.34, .34]) g.add(bar([x, .2, 0], [x, .98, 0], .032, .028, WOOD, 5)); g.add(bar([-.4, .95, 0], [.4, .95, 0], .03, .03, WOOD, 5), bar([.05, .95, 0], [.05, .6, 0], .008, .008, LINEN, 3), loft([[.44, .07, .07, .05], [.6, .09, .09, .05]], 7, '#a9764f')); return g; }
  function cart() { const g = group(block(.98, .08, .54, WOOD, 0, .33)); for (const z of [-.27, .27]) { g.add(block(.98, .16, .04, '#a9764f', 0, .42, z)); for (const x of [-.3, .3]) { const w = facets(new T.CylinderGeometry(.22, .22, .05, 9).rotateX(Math.PI / 2), DARK), h = facets(new T.CylinderGeometry(.07, .07, .08, 6).rotateX(Math.PI / 2), BRONZE); w.position.set(x, .22, z * 1.25); h.position.set(x, .22, z * 1.25); g.add(w, h); } } g.add(sack(-.27, .41, 0), sack(.05, .41, .04), sack(.3, .41, -.03), bar([.48, .37, 0], [.86, .1, 0], .028, .022, WOOD, 5)); return g; }
  function sack(x = 0, y = 0, z = 0) { return loft([[y, .13, .12, x, z], [y + .13, .155, .14, x, z], [y + .24, .06, .06, x, z], [y + .3, .08, .07, x, z]], 7, '#d3b483'); }
  function crate(s = .3) { const g = group(block(s * .92, s * .92, s * .92, '#b57f50', 0, s * .04, 0, .05)), e = s * .13, h = s / 2, c = '#8f5c38'; for (const a of [-1, 1]) for (const b of [-1, 1]) g.add(block(e, s, e, c, a * (h - e / 2), 0, b * (h - e / 2)), block(s, e, e, c, 0, 0, a * (h - e / 2) * 1.005), block(s, e, e, c, 0, s - e, a * (h - e / 2) * 1.005), block(e, e, s, c, a * (h - e / 2) * 1.005, 0, 0), block(e, e, s, c, a * (h - e / 2) * 1.005, s - e, 0)); for (const z of [-1, 1]) g.add(bar([-h * .74, s * .14, z * h * .95], [h * .74, s * .86, z * h * .95], e * .45, e * .45, c, 4)); return g; }
  const basket = (fill = '#d98b3a') => group(loft([[0, .11, .11], [.06, .145, .145], [.12, .155, .155]], 9, '#c79a5e', {}, .16), loft([[.12, .165, .165], [.155, .16, .16]], 9, '#a87843'), ...[[-.05, .03], [.06, .04], [0, -.06], [.02, .0]].map(([x, z], i) => chunk(.055, x, .165 + (i === 3 ? .035 : 0), z, i % 2 ? fill : shade(fill, .85))));
  const bedroll = c => { const g = group(), R0 = facets(new T.CylinderGeometry(.095, .095, .44, 9).rotateZ(Math.PI / 2), c, {}, .1); R0.position.y = .095; g.add(R0); for (const x of [-.13, .13]) { const s = facets(new T.CylinderGeometry(.102, .102, .035, 9).rotateZ(Math.PI / 2), DARK); s.position.set(x, .095, 0); g.add(s); } for (const x of [-.222, .222]) { const s = facets(new T.CylinderGeometry(.05, .05, .006, 7).rotateZ(Math.PI / 2), LINEN); s.position.set(x, .095, 0); g.add(s); } return g; };
  const skins = () => { const g = group(); for (const a of [0, 2.1, 4.2]) g.add(bar([Math.sin(a) * .2, 0, Math.cos(a) * .2], [-Math.sin(a) * .03, .56, -Math.cos(a) * .03], .017, .014, WOOD, 5)); g.add(rope([0, .52, 0], [0, .4, 0]), loft([[.13, .03, .03], [.18, .09, .06], [.28, .1, .07], [.36, .05, .04], [.41, .022, .022]], 7, '#9a5f3a', {}, .1)); return g; }; // a goatskin of water on a tripod
  function kitchen() { // supper hung over the coals
    const g = group(), q = rnd(12); for (let i = 0; i < 8; i++) { const a = i / 8 * 6.28; g.add(rock(.075, Math.sin(a) * .27, .04, Math.cos(a) * .27, i % 2 ? '#8f8893' : '#a39ba6', q)); } g.add(loft([[.004, .22, .22], [.02, .18, .18]], 8, '#33232a')); for (let i = 0; i < 5; i++) g.add(chunk(.04, (q() - .5) * .24, .035, (q() - .5) * .24, i % 2 ? '#ff7a2c' : '#ffb347'));
    if (LandKit.ready) { g.add(at(LandKit.part('cookpot', { s: 1.05, turn: .3 }), 0, .05, 0), at(LandKit.part('bowl', { s: .75 }), .46, 0, .16), at(LandKit.part('jug', { s: .85, turn: 2 }), -.46, 0, -.06)); return g; } // the pot sits right on the coals
    for (const s of [-1, 1]) g.add(bar([s * .42, 0, .1], [s * .4, .62, 0], .024, .02, WOOD, 5), bar([s * .42, 0, -.1], [s * .4, .62, 0], .024, .02, WOOD, 5)); g.add(bar([-.5, .6, 0], [.5, .6, 0], .02, .02, '#a9764f', 5), rope([0, .6, 0], [0, .42, 0]), loft([[.15, .08, .08], [.19, .145, .145], [.29, .165, .165], [.36, .125, .125]], 9, '#4b3a42', {}, .12), loft([[.36, .145, .145], [.385, .14, .14]], 9, '#66525a'), loft([[.375, .115, .115], [.387, .11, .11]], 9, '#c9793a')); return g;
  }
  const stump = () => { const g = group(loft([[0, .2, .2], [.09, .155, .155], [.24, .145, .145]], 8, '#75492f', {}, .13), loft([[.24, .15, .15], [.262, .145, .145]], 8, '#8c5a3a'), loft([[.262, .118, .118], [.266, .118, .118]], 8, '#e6bd80'), loft([[.267, .06, .06], [.269, .06, .06]], 7, '#cf9a5c')); for (const a of [.4, 2.3, 4.1]) g.add(bar([Math.sin(a) * .13, .09, Math.cos(a) * .13], [Math.sin(a) * .31, .01, Math.cos(a) * .31], .055, .025, '#75492f', 5)); return g; };
  const fallen = () => group(log([-.34, .09, .04], [.34, .1, -.05], .088, '#75492f'), bar([.1, .14, 0], [.17, .27, .07], .025, .015, '#75492f', 5), chunk(.04, -.12, .17, .02, '#6fae5a', 1.4, .5, 1), chunk(.03, .02, .175, -.01, '#86c767', 1.4, .5, 1));
  const supplies = r => { const k = Math.floor(r() * 3); return k === 0 ? group(at(crate(.27), -.13, 0, 0, .2), at(basket(), .17, 0, .05)) : k === 1 ? group(at(sack(), -.12, 0, 0, .3), at(sack(), .13, 0, .06, 1.2, .85), at(crate(.2), .02, 0, -.2, .5)) : group(at(basket('#a8b84f'), -.14, 0, .02), at(bedroll('#3f7f93'), .1, 0, .12, .5)); };
  let jn = 0; const POTS = [['jar', .82, 'juglet', .9], ['jug', .95, 'bowl', .8], ['krater', .95, 'jug', .8], ['jar', .8, 'jug', .82]];
  const jars = () => { if (LandKit.ready) { const [a, s, b, z] = POTS[jn++ % 4]; return group(at(LandKit.part(a, { s, turn: .4 }), -.15, 0, 0), at(LandKit.part(b, { s: z, turn: 1.9 }), .2, 0, .1)); } return jars0(); };
  const jars0 = () => group(at(lpJug(), -.12, 0, 0, .4, .62), at(lpJug(), .16, 0, .08, 1.2, .5));
  function rack() { const g = group(bar([-.4, 0, 0], [-.4, .62, 0], .03, .026, WOOD, 5), bar([.4, 0, 0], [.4, .62, 0], .03, .026, WOOD, 5), bar([-.46, .56, 0], [.46, .56, 0], .025, .025, WOOD, 5)); for (let i = 0; i < 4; i++) g.add(lpSpear([-.28 + i * .19, .02, .15], [-.27 + i * .19, 1.02, -.06])); for (const x of [-.2, .22]) { const s = group(loft([[0, .17, .17], [.05, .06, .06]], 9, '#b8323f'), loft([[-.01, .185, .185], [.015, .18, .18]], 9, BRONZE)); s.rotation.x = 1.25; s.position.set(x, .2, .22); g.add(s); } return g; }
  function banner(c = '#b8323f') { const g = group(bar([0, 0, 0], [0, 1.5, 0], .028, .022, WOOD, 5), bar([-.24, 1.4, 0], [.24, 1.4, 0], .018, .018, WOOD, 5), chunk(.06, 0, 1.56, 0, BRONZE), loft([[0, .15, .15], [.09, .1, .1]], 7, '#a7969f')); const s = new T.Shape(); s.moveTo(-.2, 0); s.lineTo(.2, 0); s.lineTo(.2, -.72); s.lineTo(0, -.58); s.lineTo(-.2, -.72); s.closePath(); const f = facets(new T.ShapeGeometry(s), c); f.position.set(0, 1.39, .03); g.add(f, block(.4, .05, .012, '#f0b24c', 0, 1.24, .035), chunk(.075, 0, 1.06, .04, '#f0b24c', 1, 1, .3)); return g; }
  const sheet = (tris, c, vary = .05) => { const G = new T.BufferGeometry(); G.setAttribute('position', new T.Float32BufferAttribute(tris.flat(2), 3)); G.computeVertexNormals(); const o = facets(G, c, {}, vary); o.geometry.userData.sheet = 1; return o; };
  const quad = (a, b, c, d) => [[a, b, c], [a, c, d]];
  const mix = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
  const peg = (x, z) => bar([x, 0, z], [x * 1.03, .1, z * 1.03], .017, .02, WOOD, 4);
  const rope = (a, b) => bar(a, b, .0075, .0075, '#e9d9b4', 3);
  // A ridge tent: sagging woven roof with a pale border, door flaps folded back, ropes and pegs. reach: how far the ropes run out.
  function tent(c, turn, reach = .2) {
    const g = new T.Group(), W = .66, H = .98, L = .62, over = .1, cream = '#f3e3c6', deep = shade(c, .72), band = shade(c, 1.35), X = 5;
    for (const s of [-1, 1]) { // the roof, from ridge to ground, in rows so that the border can change colour
      const at = (k, u) => [s * (W * 1.04 * k - Math.sin(k * Math.PI) * .045), H * (1 - k) + .02 - Math.sin(k * Math.PI) * .06 - (k ? 0 : Math.sin(u * Math.PI) * .035), -L - over + (2 * L + 2 * over) * u];
      const row = (k0, k1, col, v) => { const tr = []; for (let i = 0; i < X; i++) tr.push(...quad(at(k0, i / X), at(k0, (i + 1) / X), at(k1, (i + 1) / X), at(k1, i / X))); g.add(sheet(tr, col, v)); };
      row(0, .36, c, .08); row(.36, .66, c, .08); row(.66, .71, band); row(.71, .97, cream);
      // Front and back walls, with the two halves of the door turned outward.
      for (const [z, front] of [[L - .02, 1], [-L + .02, 0]]) {
        const top = [0, H * .87, z], out = [s * W * .84, .01, z], inn = [s * (front ? .23 : 0), .01, z], k = .74, a = mix(top, out, k), b = mix(top, inn, k);
        g.add(sheet([[top, a, b]], front ? shade(c, .9) : deep), sheet(quad(a, out, inn, b), cream));
        if (front) { const f = [s * .37, .015, z + .2], m = mix(top, f, k); g.add(sheet([[top, b, m]], band), sheet(quad(b, inn, f, m), cream)); }
      }
      for (const z of [-L * .55, L * .55]) { const e = at(.66, .5); g.add(rope([e[0], e[1], z], [s * (W + reach), .04, z * 1.15]), peg(s * (W + reach), z * 1.15)); }
    }
    g.add(sheet([[[0, H * .82, -L + .06], [-W * .74, .02, -L + .06], [W * .74, .02, -L + .06]]], '#2a1826', 0), block(W * 1.5, .015, L * 1.8, '#2f1c2a', 0, .004, 0, .05), block(.3, .02, .42, '#c9793a', 0, .008, L - .12, .1));
    g.add(bar([0, H + .02, -L - over - .09], [0, H + .02, L + over + .09], .025, .025, WOOD, 6), chunk(.036, 0, H + .02, L + over + .1, BRONZE));
    for (const s of [-1, 1]) g.add(rope([0, H + .01, s * (L + over + .05)], [0, .04, s * (L + over + reach + .1)]), peg(0, s * (L + over + reach + .1)));
    g.rotation.y = turn; return thinned(g);
  }
  function pavilion(c = '#b8455a') { // the king's round tent
    const g = new T.Group(), n = 12, cream = '#f5e6cb', q = (R0, y, i) => { const a = (i - .5) / n * 6.2832; return [Math.sin(a) * R0, y, Math.cos(a) * R0]; };
    for (let i = 0; i < n; i++) {
      const k = i % 2 ? c : cream, A = q(.64, 0, i), B = q(.64, 0, i + 1), C = q(.62, .74, i + 1), D = q(.62, .74, i);
      if (i) g.add(sheet(quad(A, B, mix(B, C, .16), mix(A, D, .16)), '#d9a24e'), sheet(quad(mix(A, D, .16), mix(B, C, .16), C, D), k));
      const E = q(.79, .7, i), F = q(.79, .7, i + 1), G1 = q(.42, 1.03, i + 1), H1 = q(.42, 1.03, i), I = q(.17, 1.32, i), J = q(.17, 1.32, i + 1), m = q(.8, .57, i + .5);
      g.add(sheet([...quad(E, F, G1, H1), ...quad(H1, G1, J, I), [I, J, [0, 1.62, 0]]], k, .07), sheet([[E, m, F]], i % 2 ? '#d9a24e' : c), chunk(.022, m[0], m[1] - .012, m[2], BRONZE));
      if (i % 2) { const a = i / n * 6.2832; g.add(rope([Math.sin(a) * .79, .7, Math.cos(a) * .79], [Math.sin(a) * 1.0, .04, Math.cos(a) * 1.0]), peg(Math.sin(a) * 1.0, Math.cos(a) * 1.0)); }
    }
    // The door: curtains tied back, a lit inside, and a carpet.
    g.add(loft([[.01, .6, .6], [.7, .58, .58]], 12, '#4a2233', {}, .05), block(.3, .66, .02, '#ffb45c', 0, .02, .585, 0), block(.34, .02, .62, '#b8323f', 0, .004, .82, .06), block(.26, .008, .56, '#e0a94e', 0, .024, .82, .05), block(.2, .008, .5, '#8f2436', 0, .031, .82, .05));
    for (const s of [-1, 1]) g.add(sheet([[[s * .02, .74, .63], [s * .18, .74, .62], [s * .175, .34, .64]], [[s * .175, .34, .64], [s * .2, .0, .62], [s * .1, .0, .67]]], c, .1), chunk(.026, s * .172, .34, .655, BRONZE), bar([s * .27, 0, .95], [s * .27, .83, .95], .02, .017, WOOD, 5), chunk(.03, s * .27, .86, .95, BRONZE));
    g.add(sheet([...quad([-.31, .8, .95], [.31, .8, .95], [.27, .74, .64], [-.27, .74, .64])], cream), bar([0, 1.58, 0], [0, 1.92, 0], .016, .014, WOOD, 5), sheet([[[0, 1.9, 0], [0, 1.72, 0], [.3, 1.8, .03]]], '#e0a94e'), chunk(.045, 0, 1.94, 0, BRONZE)); return g;
  }
  // ---------- animals ----------
  // One continuous hide drawn over a spine. Each slice: [z, y, half width, height above the spine, depth below it, x].
  // tone(j, a) gives the colour of a facet from its slice and its angle (0 along the back, 3.14 along the belly).
  function hide(spine, n, tone, vary = .07, seed = 5) {
    const out = toned(), q = rnd(seed), R = spine.map(([z, y, w, up, dn, x = 0], j) => { const a = spine[Math.max(0, j - 1)], b = spine[Math.min(spine.length - 1, j + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nz = -(b[1] - a[1]) / l, ny = (b[0] - a[0]) / l; return Array.from({ length: n }, (_, i) => { const k = (i + (j % 2) * .5) / n * 6.2832, c = Math.cos(k), v = c > 0 ? c * up : c * dn, m = 1 + (q() - .5) * .05; return [x + Math.sin(k) * w * m, y + ny * v * m, z + nz * v * m, k]; }); });
    const fan = tr => { const a = Math.atan2(tr.reduce((s, p) => s + Math.sin(p[3]), 0), tr.reduce((s, p) => s + Math.cos(p[3]), 0)); return Math.abs(a); }, put = (j, ...tr) => out.add(tone(j, fan(tr)), tr.map(p => p.slice(0, 3)));
    for (let j = 0; j < R.length - 1; j++) for (let i = 0; i < n; i++) { const h = (i + 1) % n, [A, B, C, D] = [R[j][i], R[j][h], R[j + 1][h], R[j + 1][i]]; if (j % 2) { put(j, A, B, C); put(j, A, C, D); } else { put(j, A, B, D); put(j, B, C, D); } }
    for (const j of [0, R.length - 1]) { const s = spine[j], c = [s[5] || 0, s[1], s[0], 0]; for (let i = 0; i < n; i++) out.add(tone(Math.min(j, R.length - 2), R[j][i][3]), [c, R[j][i], R[j][(i + 1) % n]].map(p => p.slice(0, 3))); }
    return out.done(vary);
  }
  // A leg from shoulder to hoof. Slices: [y, half width, half depth, x, z, colour], top first.
  function leg(rings, n = 7) {
    { const [y, a, b, x, z, c] = rings[0]; rings = [[y + a * .55, a * .5, b * .55, x * .88, z, c], ...rings]; }
    const out = toned(), R = rings.map(([y, a, b, x, z], j) => Array.from({ length: n }, (_, i) => { const k = (i + (j % 2) * .5) / n * 6.2832; return [x + Math.sin(k) * a, y, z + Math.cos(k) * b]; }));
    for (let j = 0; j < R.length - 1; j++) for (let i = 0; i < n; i++) { const h = (i + 1) % n; out.add(rings[j + 1][5], [R[j][i], R[j + 1][i], R[j][h]], [R[j][h], R[j + 1][i], R[j + 1][h]]); }
    const e = rings.at(-1), f = rings[0]; for (let i = 0; i < n; i++) { out.add(e[5], [[e[3], e[0], e[4]], R.at(-1)[(i + 1) % n], R.at(-1)[i]]); out.add(f[5], [[f[3], f[0], f[4]], R[0][i], R[0][(i + 1) % n]]); } return out.done(.07);
  }
  // A folded ear: base, two edges and a tip, dark outside and soft inside.
  function ear(x, y, z, len, wide, out, inn, { lean = .3, back = .2, droop = 0 } = {}) {
    const s = Math.sign(x), D = new T.Vector3(s * lean, 1 - droop, -back).normalize(), W = new T.Vector3(s, 0, .55).normalize(), F = new T.Vector3().crossVectors(D, W).multiplyScalar(s).normalize(), P = (d, w, f) => new T.Vector3(x, y, z).addScaledVector(D, d * len).addScaledVector(W, w * wide).addScaledVector(F, f * wide).toArray();
    const b0 = P(-.08, -.4, 0), b1 = P(-.08, .4, 0), l = P(.42, -.62, .25), r2 = P(.42, .62, .25), l2 = P(.75, -.4, .2), r3 = P(.75, .4, .2), tip = P(1, 0, .1), m = P(.42, 0, -.42), m1 = P(.75, 0, -.25), mb = P(-.05, 0, -.4), i0 = P(.36, 0, -.16), i1 = P(.72, 0, -.06);
    return group(sheet([[b0, l, mb], [mb, l, m], [mb, m, b1], [b1, m, r2], [l, l2, m], [m, l2, m1], [m, m1, r2], [r2, m1, r3], [l2, tip, m1], [m1, tip, r3]], out, .08), sheet([[b0, i0, l], [b1, r2, i0], [b0, b1, i0], [l, i0, i1], [l, i1, l2], [r2, i1, i0], [r2, r3, i1], [l2, i1, tip], [i1, r3, tip]], inn, .06));
  }
  // Tufts of hair laid like shingles round a neck. rows: [z, y, radius across, radius up, length, colours, how many].
  function ruff(rows, seed, back = .8) {
    const out = toned(), q = rnd(seed); rows.forEach(([z, y, rx, ry, len, cols, n], j) => { for (let i = 0; i < n; i++) {
      const a = (i + (j % 2) * .5 + (q() - .5) * .25) / n * 6.2832, da = 6.2832 / n * .62, L2 = len * (.82 + q() * .36), P = (b, k, o) => [Math.sin(b) * (rx + o) , y + Math.cos(b) * (ry + o) - (Math.cos(b) < 0 ? k * .25 : 0), z - k * back];
      const A = P(a - da, 0, 0), B = P(a + da, 0, 0), M = P(a, L2 * .35, len * .42), l = P(a - da * .75, L2 * .5, len * .2), r2 = P(a + da * .75, L2 * .5, len * .2), tip = P(a, L2, len * .22), c = cols[Math.floor(q() * cols.length)];
      out.add(c, [A, l, M], [A, M, B], [B, M, r2], [l, tip, M], [M, tip, r2]); out.add(shade(c, .7), [A, tip, l], [A, B, tip], [B, r2, tip]); } }); return out.done(.09);
  }
  const mirror = f => [f(-1), f(1)];

  const donkey = pack => { if (!BeastKit.here) return donkey0(); const o = { s: .64 }, g = lit(BeastKit.part('donkey', { ...o, leaf: [1, 1, 3] }), 1.4, 1.36, 1.3); if (pack !== false) g.add(BeastKit.part('pack', o)); return g; }; // the donkey, loaded for the road unless told otherwise
  function donkey0() { // a pack donkey on the road: halter, fringed blanket, two panniers and a bedroll
    const c = '#a0918f', dk = '#6b5c5e', pale = '#ece2d6', mane = '#3f3234', cream = '#d9ccc0', strap = '#7a3f28';
    const body = [[-.37, .53, .04, .04, .07], [-.335, .54, .095, .068, .12], [-.25, .55, .13, .085, .15], [-.13, .54, .14, .078, .165], [0, .53, .148, .074, .178], [.12, .535, .142, .082, .172], [.22, .55, .118, .09, .15], [.29, .56, .07, .06, .1]];
    const g = group(hide(body, 12, (j, a) => a > 2.35 ? pale : a > 1.9 ? cream : a < .28 ? dk : c),
      hide([[.13, .56, .1, .09, .15], [.21, .63, .092, .085, .125], [.27, .715, .075, .07, .1], [.315, .8, .064, .06, .085], [.345, .87, .058, .05, .07]], 9, (j, a) => a < .35 ? dk : a > 2.6 ? cream : c),
      hide([[.29, .905, .045, .035, .04], [.335, .9, .068, .046, .07], [.39, .868, .07, .044, .084], [.445, .822, .057, .038, .07], [.495, .775, .047, .034, .052], [.54, .735, .05, .036, .046], [.575, .705, .044, .03, .036], [.59, .69, .022, .016, .02]], 9, (j, a) => j > 3 ? pale : a > 2.7 ? cream : j < 2 && a < .5 ? dk : c));
    for (const s of [-1, 1]) {
      g.add(leg([[.52, .055, .09, s * .078, .16, c], [.42, .05, .066, s * .084, .165, c], [.32, .035, .044, s * .082, .162, c], [.255, .038, .046, s * .082, .168, dk], [.21, .028, .032, s * .082, .166, c], [.1, .025, .028, s * .082, .168, cream], [.062, .033, .037, s * .082, .172, cream], [.05, .035, .04, s * .082, .176, mane], [0, .041, .053, s * .083, .186, mane]]),
        leg([[.53, .062, .115, s * .076, -.22, c], [.43, .058, .098, s * .088, -.215, c], [.34, .042, .06, s * .086, -.215, c], [.265, .034, .047, s * .084, -.25, dk], [.21, .028, .034, s * .084, -.248, c], [.1, .025, .029, s * .084, -.228, cream], [.062, .033, .037, s * .084, -.222, cream], [.05, .035, .04, s * .084, -.218, mane], [0, .041, .053, s * .085, -.208, mane]]),
        ear(s * .042, .925, .305, .235, .062, c, '#e3c1b0', { lean: .34, back: .1 }));
      for (const [a, b] of [[[.052, .905, .335], [.056, .765, .475]], [[.052, .905, .335], [.066, .835, .33]], [[.066, .835, .33], [.054, .745, .47]]]) g.add(bar([s * a[0], a[1], a[2]].map((v, i) => i ? v : v + s * .016), [s * b[0], b[1], b[2]].map((v, i) => i ? v : v + s * .012), .0085, .0085, strap, 4));
      g.add(chunk(.014, s * .066, .765, .478, BRONZE), chunk(.009, s * .03, .735, .586, '#8c7a74', 1, 1, .6));
    }
    g.add(bar([-.066, .8, .5], [.066, .8, .5], .009, .009, strap, 4), bar([-.06, .935, .325], [.06, .935, .325], .009, .009, strap, 4)); // noseband and headpiece
    { const out = toned(); for (let i = 0; i < 11; i++) { const k = i / 10, y = .69 + k * .25, z = .155 + k * .15 + (k > .85 ? .03 : 0), h = .055 - Math.abs(k - .5) * .03, c2 = i % 2 ? mane : '#54434a'; out.add(c2, [[-.018, y - .02, z + .012], [.018, y - .02, z + .012], [0, y + h, z - h * .75]], [[-.018, y - .02, z + .012], [0, y + h, z - h * .75], [0, y - .055, z - .045]], [[.018, y - .02, z + .012], [0, y - .055, z - .045], [0, y + h, z - h * .75]]); } g.add(out.done(.1)); } // stiff brush of a mane
    g.add(shaft([[0, .565, -.355], [0, .5, -.42], [0, .4, -.43], [0, .32, -.42]], .019, .011, c, 5), chunk(.036, 0, .27, -.418, mane, .8, 1.9, .8));
    // Blanket: follows the back, striped and fringed.
    const at2 = (z, a, o) => { let j = 0; while (j < body.length - 2 && body[j + 1][0] < z) j++; const A = body[j], B = body[j + 1], k = (z - A[0]) / (B[0] - A[0]), m = i => A[i] + (B[i] - A[i]) * k, cs = Math.cos(a); return [Math.sin(a) * (m(2) + o), m(1) + cs * (cs > 0 ? m(3) + o : m(4) + o), z]; };
    { const out = toned(), zs = [-.2, -.17, -.13, -.09, -.02, .05, .09, .13, .16], cs = ['#f0b24c', '#1f8f88', '#f0dfc2', '#b8323f', '#b8323f', '#f0dfc2', '#1f8f88', '#f0b24c'], as = [-1.95, -1.4, -.85, -.3, .3, .85, 1.4, 1.95]; for (let i = 0; i < zs.length - 1; i++) { for (let k = 0; k < as.length - 1; k++) out.add(cs[i], ...quad(at2(zs[i], as[k], .014), at2(zs[i], as[k + 1], .014), at2(zs[i + 1], as[k + 1], .014), at2(zs[i + 1], as[k], .014))); for (const s of [-1, 1]) { const a = at2(zs[i], 1.95 * s, .014), b = at2(zs[i + 1], 1.95 * s, .014), m = mix(a, b, .5); m[1] -= .045; m[0] += s * .004; out.add('#f0dfc2', [a, b, m]); } } g.add(out.done(.05)); }
    // Panniers of woven rope, filled with bread and figs.
    for (const s of [-1, 1]) { const x = s * .232, w = loft([[.3, .06, .1], [.34, .078, .125], [.42, .088, .14], [.5, .092, .148]], 9, '#c08f50', {}, .16); w.position.set(x, 0, -.02); g.add(w); for (const [y, r1, r2] of [[.345, .084, .131], [.42, .094, .146], [.5, .1, .156]]) { const b = loft([[y - .012, r1, r2], [y + .012, r1, r2]], 9, '#e0b878', {}, .12); b.position.set(x, 0, -.02); g.add(b); } for (let i = 0; i < 6; i++) g.add(chunk(.042, x + (i % 2 ? .03 : -.03), .52 + (i % 3) * .01, -.12 + i * .04, s > 0 ? ['#d98b3a', '#e6a552'][i % 2] : ['#7c3f6a', '#94527c'][i % 2], 1.1, .8, 1.1, i)); g.add(bar([s * .15, .6, -.09], [s * .23, .505, -.09], .01, .01, strap, 4), bar([s * .15, .6, .05], [s * .23, .505, .05], .01, .01, strap, 4)); }
    { const q = group(facets(new T.CylinderGeometry(.062, .062, .3, 9).rotateZ(Math.PI / 2), '#2f7f9c', {}, .1), ...[-.151, .151].map(x => { const e = facets(new T.CylinderGeometry(.042, .042, .004, 9).rotateZ(Math.PI / 2), '#f0dfc2', {}, .05); e.position.x = x; return e; }), ...[-.08, .08].map(x => { const e = facets(new T.CylinderGeometry(.067, .067, .022, 9).rotateZ(Math.PI / 2), strap, {}, .06); e.position.x = x; return e; })); q.position.set(0, .68, -.02); g.add(q); }
    return g;
  }

  function ibex() { // a buck of En-gedi: deep chest, dark flank stripe and great ridged horns
    const c = '#b98a5c', lt = '#d2ab7c', pale = '#efe0c8', dk = '#5b4032', horn = '#6b5646';
    const g = group(hide([[-.33, .5, .035, .035, .05], [-.3, .515, .08, .06, .1], [-.21, .52, .108, .07, .122], [-.09, .505, .112, .066, .13], [.04, .5, .118, .072, .15], [.15, .515, .112, .085, .15], [.23, .54, .08, .07, .11], [.27, .55, .04, .04, .06]], 11, (j, a) => a > 2.4 ? pale : a > 1.75 && a <= 2.4 ? dk : a < .25 ? dk : a < .8 ? lt : c),
      hide([[.14, .56, .088, .07, .13], [.215, .635, .074, .065, .1], [.262, .72, .06, .055, .075], [.285, .79, .052, .045, .06]], 8, (j, a) => a > 2.5 ? dk : a < .4 ? dk : c),
      hide([[.245, .83, .036, .03, .034], [.285, .832, .055, .038, .054], [.34, .8, .053, .036, .062], [.4, .755, .04, .03, .046], [.45, .715, .034, .026, .032], [.478, .695, .024, .018, .022]], 8, (j, a) => j > 3 ? pale : a < .6 ? dk : a > 2.6 ? pale : lt));
    for (const s of [-1, 1]) {
      g.add(leg([[.49, .046, .075, s * .06, .14, c], [.38, .038, .05, s * .068, .145, c], [.27, .026, .032, s * .066, .145, dk], [.225, .03, .035, s * .066, .15, pale], [.18, .021, .024, s * .066, .148, dk], [.075, .019, .021, s * .066, .15, pale], [.045, .025, .029, s * .066, .154, dk], [0, .029, .04, s * .067, .164, dk]]),
        leg([[.5, .05, .1, s * .06, -.2, c], [.39, .046, .08, s * .07, -.195, c], [.29, .032, .045, s * .068, -.2, c], [.225, .026, .036, s * .067, -.235, dk], [.18, .021, .026, s * .067, -.232, dk], [.075, .019, .022, s * .067, -.212, pale], [.045, .025, .029, s * .067, -.206, dk], [0, .029, .04, s * .068, -.196, dk]]),
        ear(s * .045, .838, .262, .1, .034, c, pale, { lean: 1.2, back: .35, droop: .55 }));
      const H = Array.from({ length: 10 }, (_, i) => { const k = i / 9, a = .25 + k * 3.35, R0 = .2; return [s * (.026 + k * .075), .797 + Math.sin(a) * R0 * 1.02, .098 + Math.cos(a - .1) * R0 * .98]; }); g.add(shaft(H, .031, .007, horn, 6)); // the horns, knobbed along the front
      for (let i = 0; i < 8; i++) { const p0 = H[i], a = .25 + i / 9 * 3.35; g.add(chunk(.026 - i * .0017, p0[0], p0[1] + Math.sin(a) * .012, p0[2] + Math.cos(a) * .012, i % 2 ? '#7d6654' : '#8d7560', .95, .62, .95, i)); }
    }
    g.add(leg([[.735, .02, .026, 0, .375, dk], [.68, .017, .022, 0, .385, dk], [.6, .004, .005, 0, .375, dk]], 5), shaft([[0, .535, -.315], [0, .56, -.36], [0, .53, -.395]], .022, .007, dk, 5)); return g;
  }

  // Curly wool: small knots packed over a rounded body.
  function fleece(list, tones, size, n, seed) {
    const q = rnd(seed), g = group(); list.forEach(([x, y, z, a, b, c, m = 1]) => { g.add(chunk(1, x, y, z, tones[0], a * .93, b * .93, c * .93)); const N1 = Math.round(n * m); for (let i = 0; i < N1; i++) { const v = 1 - 2 * (i + .5) / N1, w = i * 2.39996, h = Math.sqrt(1 - v * v), s = size * (.85 + q() * .4); g.add(chunk(s, x + Math.cos(w) * h * a, y + v * b, z + Math.sin(w) * h * c, tones[Math.floor(q() * tones.length)], 1.1, .85, 1.1, q() * 6)); } }); return g;
  }
  // Jorge's sheep: cream with a dark face, russet, and grey. The lambs wear the same three coats.
  const COATS = [{ leaf: [1.16, 1.13, 1.04], cloth: [.17, .115, .10] }, { leaf: [.62, .25, .095], cloth: [1.15, 1.06, .96] }, { leaf: [.20, .215, .28], cloth: [1.15, 1.12, 1.08] }];
  const wooly = o => BeastKit.part('sheep', { s: .85, ...COATS[o.ram ? 2 : o.wool ? 1 : 0] });
  function sheep(o = {}) { return BeastKit.here ? group(wooly(o)) : sheep0(o); }
  function sheep0({ ram = false, graze = false, wool = ['#f4ead8', '#fff6e6', '#e6d8c2', '#fbf0dc'], face = '#5a4640' } = {}) {
    const dk = '#3d2f2e', lit = shade(face, 1.25), g = group(fleece([[0, .44, -.03, .165, .155, .235], [0, .5, .15, .115, .12, .1, .42]], wool, .055, 74, 21));
    for (const s of [-1, 1]) for (const z of [.12, -.17]) g.add(leg([[.36, .036, .045, s * .078, z, face], [.22, .024, .028, s * .078, z, face], [.17, .027, .031, s * .078, z + .004, lit], [.07, .02, .022, s * .078, z, face], [.04, .026, .03, s * .078, z + .004, dk], [0, .029, .037, s * .078, z + .01, dk]], 6));
    const H = group(hide([[-.06, .035, .034, .03, .035], [-.02, .035, .056, .042, .052], [.04, .018, .058, .042, .06], [.1, -.02, .046, .036, .046], [.15, -.055, .038, .03, .034], [.175, -.072, .024, .018, .022]], 8, (j, a) => j > 3 ? lit : a < .5 ? lit : face), ...mirror(s => ear(s * .05, .045, -.015, .115, .036, face, '#c98f82', { lean: 1.5, back: .1, droop: 1.15 })), fleece([[0, .072, -.03, .05, .034, .045]], wool, .03, 14, 8));
    if (ram) for (const s of [-1, 1]) H.add(shaft(Array.from({ length: 11 }, (_, i) => { const k = i / 10, a = 1.35 + k * 5, R0 = .098 * (1 - k * .5); return [s * (.055 + k * .075), .02 + Math.sin(a) * R0, -.055 + Math.cos(a) * R0]; }), .036, .01, '#c9a77a', 6));
    H.position.set(0, graze ? .19 : .6, graze ? .33 : .26); H.rotation.x = graze ? .75 : .12; if (graze) g.add(...fleece([[0, .36, .255, .068, .1, .07]], wool, .042, 18, 12).children.slice()); else g.add(...fleece([[0, .555, .205, .075, .085, .07]], wool, .042, 18, 12).children.slice());
    g.add(H, leg([[.5, .03, .03, 0, -.27, wool[2]], [.42, .034, .034, 0, -.29, wool[0]], [.35, .012, .012, 0, -.285, wool[2]]], 6)); return g;
  }
  function lamb(ribbon = '#d2455a', coat = 0) {
    if (!BeastKit.here) return lamb0(ribbon); const g = group(BeastKit.part('lamb', { s: .82, ...COATS[coat % 3] })), rib = loft([[-.02, .118, .112], [.02, .112, .106]], 11, ribbon, {}, .04); rib.position.set(0, .435, .085); rib.rotation.x = .62; g.add(rib, chunk(.034, 0, .375, .205, '#f0bd5e', 1, 1.1, 1), chunk(.012, 0, .34, .21, '#6b4c44')); return g; }
  function lamb0(ribbon = '#d2455a') { // small, leggy and white, with a bell on a ribbon
    const wool = ['#fffaf0', '#fff3e0', '#f1e6d4', '#ffffff'], face = '#f3ddc8', dk = '#6b4c44', g = group(fleece([[0, .36, -.03, .122, .118, .172], [0, .43, .095, .078, .085, .066, .35]], wool, .044, 62, 33));
    for (const s of [-1, 1]) for (const z of [.085, -.125]) g.add(leg([[.3, .03, .036, s * .062, z, face], [.18, .02, .023, s * .062, z, face], [.14, .024, .027, s * .062, z + .003, '#fff0de'], [.055, .017, .019, s * .062, z, face], [.034, .022, .026, s * .062, z + .004, dk], [0, .025, .033, s * .062, z + .01, dk]], 6));
    const H = group(hide([[-.075, .005, .04, .036, .042], [-.035, .01, .07, .056, .064], [.022, -.006, .073, .054, .07], [.075, -.034, .054, .042, .052], [.112, -.054, .042, .032, .036], [.13, -.064, .022, .016, .02]], 9, (j, a) => j > 3 ? '#e7b9a8' : a > 2.5 ? '#fff0de' : face), ...mirror(s => ear(s * .06, .022, -.04, .15, .05, face, '#e9a596', { lean: 1.5, back: .15, droop: 1.1 })), fleece([[0, .06, -.045, .058, .038, .05]], wool, .033, 15, 9)); H.position.set(0, .565, .165); H.scale.setScalar(1.12);
    const rib = loft([[-.02, .118, .104], [.02, .114, .1]], 11, ribbon, {}, .06); rib.position.set(0, .475, .115); rib.rotation.x = .5; g.add(H, rib, chunk(.034, 0, .415, .222, '#f0bd5e', 1, 1.1, 1), chunk(.012, 0, .38, .226, dk), leg([[.42, .02, .02, 0, -.2, wool[2]], [.36, .026, .026, 0, -.215, wool[0]], [.29, .009, .009, 0, -.21, wool[2]]], 6)); return g;
  }

  // Locks that stand out round the face like rays. rows: [z, radius across, radius up, length, how far the tips lean back, colours, how many].
  function mane(rows, y, seed) {
    const out = toned(), q = rnd(seed); rows.forEach(([z, rx, ry, len, dz, cols, n], j) => { for (let i = 0; i < n; i++) {
      const a = (i + (j % 2) * .5 + (q() - .5) * .22) / n * 6.2832, da = 6.2832 / n * .6, down = Math.cos(a) < -.2 ? 1.25 : 1, L2 = len * down * (.85 + q() * .32), P = (b, k, o = 0) => [Math.sin(b) * (rx + k * L2), y + Math.cos(b) * (ry + k * L2), z + k * dz + o];
      const A = P(a - da, 0), B = P(a + da, 0), l = P(a - da * .8, .5, -.012), r2 = P(a + da * .8, .5, -.012), M = P(a, .32, .035), tip = P(a + (q() - .5) * .12, 1), c = cols[Math.floor(q() * cols.length)], k = P(a, .5, -.06);
      out.add(c, [A, M, B], [A, l, M], [B, M, r2]); out.add(shade(c, 1.13), [l, tip, M], [M, tip, r2]); out.add(shade(c, .62), [l, k, tip], [k, r2, tip], [A, k, l], [B, r2, k]); } }); return out.done(.08);
  }
  // The face of a lion, drawn plane by plane: heavy brow, long bridge, broad nose, full lips and a squared chin.
  function lionHead(c, lt, pale, dk) {
    const V = { A: [0, .108, .02], B: [0, .066, .088], C: [0, .034, .122], D: [0, .006, .172], N: [.03, .004, .16], T: [0, -.024, .178], F: [.05, .104, .006], G: [.094, .062, -.018], H: [.07, .064, .06], I: [.022, .058, .096], J: [.024, .038, .092], K: [.068, .049, .057], L: [.046, .026, .08], M: [.082, .012, .046], O: [.106, -.004, -.018], P: [.034, .008, .134], Q: [.064, -.022, .108], R: [.05, -.052, .114], S: [0, -.036, .164], U: [.036, -.028, .156], v: [.078, -.052, .046], W: [.036, -.066, .124], X: [0, -.064, .143], Y: [0, -.112, .1], Z: [.052, -.098, .03], b: [.026, .03, .114] };
    const out = toned(), mid = shade(c, .9), f = (k, ...names) => names.forEach(n => { const p = [...n].map(q => V[q]); out.add(k, p); out.add(k, p.map(([x, y, z]) => [-x, y, z]).reverse()); });
    f(lt, 'AFI', 'AIB', 'FHI'); f(c, 'FGH', 'GMK', 'GOM', 'HGK'); f(shade(c, .62), 'IHK', 'IKJ'); f(shade(lt, 1.08), 'BIJ', 'BJb', 'BbC', 'CbP', 'CPN', 'CND'); f(mid, 'KML', 'LMP', 'JLb', 'LPb'); f(c, 'OvM', 'MvQ', 'QvR', 'RvW', 'vZW'); f(pale, 'MQP', 'PQU', 'NPU', 'TNU', 'QRU'); f(shade(pale, .93), 'TUS', 'URS'); f('#3a1c17', 'DNT', 'SRW', 'SWX'); f(shade(pale, 1.02), 'XWY', 'WZY');
    const g = group(out.done(.035)), eye = toned(), dark = [V.J, V.K, V.L]; for (const s of [-1, 1]) { eye.add('#2a120e', dark.map(([x, y, z]) => [x * s, y, z])); const m = (p, k) => p.map((v, i) => v + ([.046, .038, .0775][i] - v) * k); eye.add('#ffc23d', [m(V.J, .38), m(V.K, .38), m(V.L, .38)].map(([x, y, z]) => [x * s, y + .0005, z + .003])); eye.add('#1c0b09', [[.041, .043, .0835], [.048, .044, .0815], [.0445, .031, .0835]].map(([x, y, z]) => [x * s, y, z + .0025]));
      g.add(ear(s * .083, .098, -.012, .062, .06, c, dk, { lean: .62, back: .05 })); for (const [x, y, z] of [[.047, -.016, .137], [.054, -.028, .131], [.043, -.036, .14]]) g.add(chunk(.0045, x * s, y, z, dk)); }
    g.add(eye.done(0), leg([[-.098, .026, .02, 0, .1, pale], [-.125, .02, .016, 0, .096, pale], [-.15, .004, .004, 0, .088, pale]], 6)); return g;
  }
  const lion = she => { if (!BeastKit.here) return lion0(); const g = BeastKit.part(she ? 'lioness' : 'lion', { s: .80, leaf: [1, 1, 4] }); g.children[0].material[0].color.setRGB(1.42, 1.3, 1.14); return g; }; // the seated lion, and his lioness
  function lion0() { // stalking: shoulders up, head low, one paw reaching
    const c = '#d99a4c', lt = '#e8b46a', pale = '#f5ddb0', dk = '#7a3d1d', m0 = ['#8a431c', '#9d5222', '#74351a'], m1 = ['#b5652a', '#a3561f', '#c47732'];
    const g = group(hide([[-.41, .44, .035, .04, .05], [-.375, .455, .085, .07, .1], [-.28, .465, .118, .08, .135], [-.15, .445, .108, .068, .115], [0, .44, .118, .07, .135], [.12, .455, .13, .1, .155], [.21, .45, .118, .095, .14], [.28, .44, .07, .06, .09]], 12, (j, a) => a > 2.45 ? pale : a < .5 ? lt : c),
      hide([[.16, .47, .11, .1, .12], [.27, .485, .1, .09, .1], [.34, .485, .09, .08, .085]], 9, () => m0[0]));
    const fr = (s, fx, fz, bend) => leg([[.47, .058, .085, s * .1, .16, c], [.36, .054, .068, s * .112, .165, c], [.255, .043, .05, s * .11, .165 + bend, lt], [.13, .036, .04, s * .108, fz - .02, c], [.07, .04, .046, s * .108, fz, lt], [.055, .05, .072, s * .108, fz + .03, lt], [0, .054, .08, s * .108, fz + .035, pale]], 8), hd = (s, fz) => leg([[.47, .062, .115, s * .085, -.27, c], [.36, .064, .105, s * .102, -.26, c], [.25, .046, .062, s * .104, -.255, lt], [.17, .033, .042, s * .102, -.31 + (fz + .3) * .5, c], [.075, .032, .037, s * .102, fz - .025, c], [.055, .046, .07, s * .102, fz + .015, lt], [0, .05, .078, s * .102, fz + .02, pale]], 8);
    g.add(fr(-1, 0, .33, .05), fr(1, 0, .13, -.01), hd(-1, -.36), hd(1, -.22));
    for (const [x, z] of [[-.108, .41], [.108, .21], [-.102, -.27], [.102, -.155]]) for (const k of [-.026, 0, .026]) g.add(chunk(.021, x + k, .028, z + .025, lt, .8, .8, 1.2));
    g.add(ruff([[.1, .5, .1, .11, .22, m0, 13], [.17, .5, .115, .125, .22, m0, 14]], 17), mane([[.2, .15, .15, .13, -.16, m0, 17], [.275, .135, .14, .125, -.1, m0.concat(m1), 17], [.335, .115, .12, .115, -.05, m1, 16], [.375, .098, .104, .085, -.01, [...m1, '#cf8a3e'], 15]], .53, 23));
    const H = lionHead(c, lt, pale, dk); H.position.set(0, .53, .375); H.scale.setScalar(1.2); H.rotation.x = .06; g.add(H);
    g.add(shaft([[0, .48, -.39], [0, .4, -.48], [0, .3, -.53], [0, .27, -.6], [0, .33, -.67], [0, .42, -.68]], .026, .014, c, 6), ruff([[0, 0, .012, .012, .11, m0, 6], [.05, 0, .014, .014, .12, m0, 6]], 4)); const tuftEnd = g.children.at(-1); tuftEnd.position.set(0, .45, -.68); tuftEnd.rotation.x = Math.PI / 2; return g;
  }
  const lit = (g, r, v, b) => { g.children[0].material[0].color.setRGB(r, v, b); return g; };
  const bear = () => BeastKit.here ? lit(BeastKit.part('bear', { s: .80, leaf: [1, 1, 2] }), 1.5, 1.42, 1.34) : bear0(); // the seated bear
  function bear0() { // a Syrian bear: heavy shoulders, tawny back, broad paws
    const c = '#6e4a34', lt = '#8d6446', back = '#a67c56', dk = '#3d2820', sn = '#c79d72';
    const g = group(hide([[-.38, .42, .06, .06, .08], [-.345, .44, .14, .1, .16], [-.24, .46, .185, .125, .22], [-.08, .46, .19, .12, .235], [.06, .48, .188, .15, .235], [.16, .49, .17, .16, .22], [.25, .48, .12, .11, .16], [.3, .47, .07, .07, .1]], 12, (j, a) => a < .55 ? back : a < 1.05 ? lt : a > 2.6 ? dk : c, .11),
      hide([[.18, .5, .13, .12, .15], [.28, .51, .115, .1, .125], [.35, .5, .095, .08, .1]], 9, (j, a) => a < .6 ? back : lt, .1));
    const L2 = (s, z, hind) => leg([[.45, .075, hind ? .12 : .1, s * .125, z, c], [.3, .076, hind ? .105 : .088, s * .14, z, c], [.17, .062, .07, s * .138, z + (hind ? -.03 : 0), dk], [.08, .058, .064, s * .138, z, dk], [.06, .068, .095, s * .138, z + .03, c], [0, .074, .104, s * .138, z + .035, dk]], 8);
    g.add(L2(-1, .24), L2(1, .13), L2(-1, -.2, 1), L2(1, -.29, 1)); for (const [x, z] of [[-.138, .37], [.138, .26], [-.138, -.07], [.138, -.16]]) for (let k = -2; k < 3; k++) { const q = facets(new T.ConeGeometry(.011, .045, 4), '#e9dcc4'); q.rotation.x = Math.PI / 2 + .35; q.position.set(x + k * .026, .02, z + .02 - Math.abs(k) * .006); g.add(q); }
    { const out = toned(), q = rnd(61); for (let i = 0; i < 64; i++) { const z = -.33 + q() * .56, a = (q() - .5) * 2.7, k = Math.max(0, 1 - Math.abs((z + .02) / .5) ** 2), w = .176 * Math.sqrt(k + .04), h = .128 * Math.sqrt(k + .04), P = (dz, da, o) => [Math.sin(a + da) * (w + o), .47 + Math.cos(a + da) * (h + o) + (z > .02 ? .012 : 0), z + dz]; out.add([lt, back, c][Math.abs(a) < .6 ? 1 : i % 3 ? 0 : 2], [P(.05, -.14, -.004), P(.05, .14, -.004), P(-.055, 0, .022)], [P(.05, -.14, -.004), P(-.055, 0, .022), P(-.03, 0, -.03)], [P(.05, .14, -.004), P(-.03, 0, -.03), P(-.055, 0, .022)]); } g.add(out.done(.1)); } // shaggy coat
    const H = group(hide([[-.08, .02, .07, .07, .08], [-.02, .03, .115, .082, .1], [.05, .02, .108, .07, .092], [.1, -.01, .07, .042, .062], [.155, -.025, .055, .034, .048], [.195, -.032, .046, .028, .038], [.208, -.034, .02, .012, .018]], 10, (j, a) => j > 2 ? sn : a < .7 ? back : lt, .08), solid([[-.03, .004, .186], [.03, .004, .186], [0, -.034, .218], [-.02, .014, .166], [.02, .014, .166]], [[0, 2, 1], [0, 1, 4, 3], [0, 3, 2], [1, 2, 4]], '#2a1a18', .05));
    for (const s of [-1, 1]) { H.add(ear(s * .088, .085, -.02, .07, .062, c, '#c08d6c', { lean: .6, back: .05 })); const b = facets(new T.BoxGeometry(.05, .018, .022), '#54392a', {}, .05); b.position.set(s * .044, .066, .088); b.rotation.set(.6, 0, s * .22); H.add(b); }
    H.position.set(0, .54, .38); H.rotation.x = .16; g.add(H, chunk(.045, 0, .49, -.41, c)); return g;
  }
  const ibexRock = (c, c2) => group(strata([[0, .62, .5], [.2, .52, .42], [.24, .46, .37], [.5, .4, .32], [.54, .34, .27]], [shade(c, .86), c2, c, shade(c2, 1.05)], 11, 87), strata([[0, .28, .26, .5, .24], [.22, .22, .2, .5, .22], [.26, .17, .15, .5, .22]], [c, c2], 8, 19), at(ibex(), 0, .53, 0, .5, .92), ...scree([[-.52, .36, .1], [.12, .52, .08]], c2, 5));
  const dune = c => loft([[0, .85, .5], [.14, .6, .32, .1], [.24, .2, .1, .22]], 9, c, {}, .04);
  function bridge() { // a humped footbridge: planks across, a rail down each side
    const g = group(), L2 = .72, hy = z => .1 + .2 * (1 - (z / L2) ** 2), n = 9;
    for (let i = 0; i < n; i++) { const z = -L2 + (i + .5) * 2 * L2 / n, o = block(.58 + (i % 3) * .02, .045, 2 * L2 / n - .022, ['#a9764f', '#96673f', '#b5825a'][i % 3], 0, 0, 0); o.position.set(0, hy(z), z); o.rotation.x = Math.atan(.4 * z / L2 / L2); g.add(o); }
    for (const s of [-.27, .27]) {
      g.add(shaft([-1, -.5, 0, .5, 1].map(k => [s, hy(k * L2) - .03, k * L2]), .035, .035, DARK, 5), shaft([-1, -.5, 0, .5, 1].map(k => [s, hy(k * L2) + .27, k * L2]), .021, .021, WOOD, 5));
      for (const k of [-1, 0, 1]) g.add(bar([s, k ? -.03 : hy(0) - .04, k * L2], [s, hy(k * L2) + .32, k * L2], .032, .028, WOOD, 5));
    }
    return g;
  }

  // The five kinds of country in this chapter: ground, layers under it, and what grows or lies there.
  const LAND = {
    desert: { top: '#c08a4e', sheen: '#ffdca6', patch: ['#cf9d60', '#b27c44'], side: '#9a6238', rock: '#b98560', rock2: '#cf9d72', bush: '#8f9558', wing: ['palm', 'rocks', 'acacia', 'dune', 'thorn', 'mesa'], fill: ['rocks', 'acacia', 'thorn'], small: ['pebbles', 'tuft', 'pebbles'], edge: ['boulder', 'thorn', 'boulder', 'tuft'] },
    mountain: { top: '#85818f', sheen: '#dfe3f5', patch: ['#94909c', '#777383'], side: '#625a6e', rock: '#8f8a9b', rock2: '#a9a3b2', bush: '#7f9f62', wing: ['cedar', 'rocks', 'ibex', 'cedar', 'rocks', 'cairn'], fill: ['rocks', 'cedar', 'cedar'], small: ['pebbles', 'pebbles', 'tuft'], edge: ['boulder', 'boulder', 'thorn', 'cairn'] },
    grass: { top: '#6f8f4a', sheen: '#e4f5a8', patch: ['#7f9f55', '#5f8042'], side: '#7a5a40', rock: '#a39a9c', rock2: '#b8afae', bush: '#6aa34e', wing: ['olive', 'log', 'cypress', 'rocks', 'grove', 'stump'], fill: ['cypress', 'stump', 'olive'], small: ['flowers', 'tuft', 'pebbles', 'tuft'], edge: ['shrub', 'flowers', 'boulder', 'stump', 'shrub', 'tuft'] },
    camp: { top: '#94694a', sheen: '#f5cfa5', patch: ['#a37855', '#80593f'], side: '#6a4334', rock: '#a08a88', rock2: '#b7a09a', bush: '#7a8a50', wing: ['tent', 'crate', 'rack', 'pot', 'cart', 'skins'], fill: ['pot', 'crate', 'palm'], small: ['pebbles', 'tuft', 'pebbles'], edge: ['supplies', 'bedroll', 'boulder', 'supplies', 'jars', 'skins'] },
  };

  Object.assign(LAND, {
    hills: { day: 1, top: '#7c9a47', sheen: '#f0f7b4', patch: ['#8dab52', '#6c8c3e'], side: '#8a6242', rock: '#b9ab98', rock2: '#cfc3ae', bush: '#74a94a', tuft: '#a4cf55', wing: ['olive', 'graze', 'terrace', 'cypress', 'poppies', 'grove'], fill: ['olive', 'graze', 'cypress'], small: ['poppies', 'tuft', 'poppies', 'pebbles'], edge: ['poppies', 'shrub', 'boulder', 'tuft', 'poppies'] },
    barley: { day: 1, top: '#b58a48', sheen: '#ffe6a4', patch: ['#c39a56', '#a37a3e'], side: '#8f5f38', rock: '#b8a48c', rock2: '#cfbea2', bush: '#9aa64a', tuft: '#c9b552', wing: ['barley', 'sheaves', 'barley', 'olive', 'barley', 'terrace'], fill: ['barley', 'sheaves', 'barley'], small: ['tuft', 'poppies', 'tuft', 'pebbles'], edge: ['tuft', 'sheaf', 'poppies', 'boulder', 'tuft'] },
    wadi: { top: '#94705f', sheen: '#ffd8bc', patch: ['#a47e6a', '#826153'], side: '#7c4a3c', rock: '#b5654a', rock2: '#d08a64', bush: '#8a8a4c', tuft: '#b79a55', wing: ['canyon', 'rocks', 'thorn', 'canyon', 'arch', 'acacia'], fill: ['rocks', 'acacia', 'canyon'], small: ['pebbles', 'tuft', 'pebbles'], edge: ['boulder', 'thorn', 'boulder', 'cairn'] },
    dusk: { top: '#7d8a4e', sheen: '#ffd9a0', patch: ['#8f9958', '#6c7a45'], side: '#6f4638', rock: '#a08f94', rock2: '#b9a8a6', bush: '#6f8f4c', tuft: '#a9b25a', wing: ['olive', 'terrace', 'cypress', 'rocks', 'grove', 'graze'], fill: ['cypress', 'terrace', 'olive'], small: ['tuft', 'poppies', 'pebbles', 'tuft'], edge: ['shrub', 'boulder', 'tuft', 'poppies'] },
  });
  Object.assign(LAND, {
    village: { top: '#8d7560', sheen: '#ffe0b8', patch: ['#9b826b', '#7d6754'], side: '#6b4a3c', rock: '#a8988c', rock2: '#beafa1', bush: '#6f9a50', tuft: '#8fae5a', wing: ['homeA', 'olive', 'jars', 'homeB', 'cart', 'cypress'], fill: ['homeB', 'olive', 'well'], small: ['pebbles', 'tuft', 'pebbles'], edge: ['jars', 'boulder', 'supplies', 'shrub', 'tuft'] },
    palace: { top: '#8a5f58', sheen: '#ffd0a8', patch: ['#96695f', '#7b534e'], side: '#5f3a3f', rock: '#c2a386', rock2: '#d8bd98', bush: '#6f9a50', tuft: '#8fae5a', wing: ['pillar', 'brazier', 'pillar', 'rug', 'pillar', 'banner'], fill: ['brazier', 'pillar', 'banner'], small: ['tiles', 'tiles', 'tiles'], edge: ['jars', 'tiles', 'jars', 'tiles'] },
    elah: { top: '#a08a52', sheen: '#ffeeb4', patch: ['#ad9860', '#8d7846'], side: '#7a5540', rock: '#a89a8c', rock2: '#bfb1a0', bush: '#7d9a4c', tuft: '#b9b05a', wing: ['terebinth', 'philtent', 'rocks', 'standard', 'thorn', 'philtent'], fill: ['rocks', 'terebinth', 'philtent'], small: ['tuft', 'pebbles', 'poppies', 'tuft'], edge: ['shrub', 'boulder', 'tuft', 'thorn', 'poppies'] },
    coast: { top: '#b89a72', sheen: '#fff0c8', patch: ['#c5a880', '#a68a64'], side: '#80604a', rock: '#a99c94', rock2: '#c0b3a6', bush: '#86a05a', tuft: '#a9b56a', wing: ['palm', 'philtent', 'rocks', 'standard', 'palm', 'crate'], fill: ['palm', 'philtent', 'standard'], small: ['pebbles', 'tuft', 'pebbles'], edge: ['boulder', 'supplies', 'tuft', 'jars'] },
  });
  // The carved land. Three weaves of the same cloth, so that a camp is not all one colour.
  const WEAVE = [[1, 1, 1], [1.75, .72, .8], [.42, 1.5, 2.9]], big = (name, s, o = {}) => LandKit.part(name, { s, ...o });
  const oliveW = (s = .86, turn = 0) => LandKit.ready ? big('olive', s, { turn }) : olive(), tentW = (i, s = .84) => LandKit.ready ? group(at(big('tent', s, { cloth: WEAVE[i % 3] }), 0, 0, 0, -.38)) : tent(['#d2455a', '#3f93b4', '#e08a3a'][i % 3], -.42, .06);
  const houseW = (s = 1, turn = .16) => LandKit.ready ? big('house', s, { turn }) : house({ w: .8, h: .68, cloth: '#2f8f8a' });
  const leafyW = (s = .92, turn = 0) => LandKit.ready ? big('leafy', s, { turn }) : terebinth(), palmW = (s = 1, turn = 0) => LandKit.ready ? big('palm', s, { turn }) : date();
  const rocksW = (r, c, s = 1) => { if (!LandKit.ready) return boulder(r, c, s); const t = r() * 6.28; return r() < .5 ? big('rockB', .62 * s, { turn: t }) : group(at(big('rockA', .5 * s, { turn: t }), 0, 0, 0), at(big('rockC', .55 * s, { turn: t + 1 }), .24 * s, 0, .13 * s)); };
  const shrubW = (c, s = 1) => LandKit.ready ? big('bush', .62 * s, { turn: s * 3 }) : shrub(c, s);
  // Jorge's Sheepfold Gate, with the tree growing inside it and two sheep at home.
  const penW = () => LandKit.ready ? group(big('fold', 1.02), at(big('tree', .66, { turn: 2 }), -.34, 0, -.3), at(big('bush', .5), .3, 0, -.42), at(sheep(), -.12, 0, .22, .5, .8), at(sheep({ ram: true, face: '#3f3432' }), .32, 0, .0, -.6, .84)) : pen();
  const villageW = () => LandKit.ready ? group(at(big('house', 1.0), -.62, 0, .1, .2), at(big('house', .86), .78, 0, -.28, -.32), at(big('tree', .62), .1, 0, -.62)) : village();
  const tan = k => ({ ...k, rock: lerp(k.rock, '#c48d58', .72), rock2: lerp(k.rock2, '#dcb07c', .72) }); // hills and cliffs in the colour of the carved boulders
  // Builds one level's diorama. Returns the group and the parts the game moves.
  function board(L, idx) {
    const B = Engine.parse(L), g = new T.Group(), r = rnd(idx * 977 + 31), live = [], K = LandKit.ready ? tan(LAND[L.land || 'camp']) : LAND[L.land || 'camp'], deco = new T.Group(), flora = new T.Group(), kit = new T.Group();
    const X = x => (x - (B.W - 1) / 2) * S, Z = y => (y - (B.H - 1) / 2) * S;
    // A square board. The paths sit towards the front; the scenery fills the back and the sides.
    // A board with a plan is built from the palace set (palacekit.js): its edges fall on whole squares, and the places lie at the height of the piece under them.
    const PLAN = L.plan && PalaceKit.ready ? L.plan : null, laid = PLAN ? PLAN.lay.map(([n, x, z, t = 0, o = {}]) => PalaceKit.lay(n, x, z, t, PLAN.sand ? { sand: true, ...o } : PLAN.dry ? { ...o, dry: true } : o)) : [], lift = {};
    if (PLAN?.auto) { const taken = laid.flatMap(o => { const [n, x, z, t, q] = o.userData.at, [a, b] = PalaceKit.foot(n, q), [w, d] = t % 2 ? [b, a] : [a, b]; return w && d ? [[x, z, x + w, z + d]] : []; }), s = PLAN.sand ? { sand: true } : PLAN.dry ? { dry: true } : {}; B.nodes.forEach((n, i) => { if (taken.some(([x, z, X1, Z1]) => n.x >= x && n.x < X1 && n.y >= z && n.y < Z1)) return; const to = 'nesw'.split('').filter((c, k) => { const [a, b] = [[0, -1], [1, 0], [0, 1], [-1, 0]][k]; return n.n.some(m => m !== null && m !== undefined && B.nodes[m] && Math.sign(B.nodes[m].x - n.x) === a && Math.sign(B.nodes[m].y - n.y) === b); }).join(''); laid.push(PalaceKit.lay((PLAN.tiles || {})[n.x + ',' + n.y] || PLAN.auto, n.x, n.y, 0, { ...s, to })); }); }
    laid.forEach(o => PalaceKit.path(o).forEach(([x, y, h]) => { const k = Math.round(x * 2) / 2 + ',' + Math.round(y * 2) / 2; if (h) lift[k] = h; }));
    const ROOM = !PLAN && L.land === 'palace' && RoomKit.ready; // indoors: a paved floor inside Saul's walls
    const M = .78, w0 = (B.W - 1) * S + M * 2, d0 = (B.H - 1) * S + M * 2, w = PLAN ? B.W * S + .36 : Math.max(w0, d0 + 1.45), d = w, zc = PLAN ? 0 : d0 / 2 - d / 2, BACK = d - d0;
    const PLANT = new Set(['cedar', 'olive', 'acacia', 'palm', 'cypress', 'grove', 'oasis', 'thorn', 'shrub', 'tuft', 'flowers', 'reeds', 'banner', 'barley', 'poppies', 'terebinth']), put = (o, x, y, z, ry = 0, s = 1) => { (o.userData.plant ? flora : deco).add(at(o, x, y + rise(x, z) - (rise(x, z) ? .025 : 0), z, ry + o.rotation.y, s)); return o; };
    const out0 = {};
    // The land rises and dips round the edges; under the paths it stays flat. rise() gives its height at any point.
    const px = w0 / 2 - M + .52, pz = d0 / 2 - M + .52, f0 = idx * 1.7;
    const bed = x => -d0 / 2 - BACK * .5 + .24 + Math.sin(x * 1.15 + .6) * .12, off = (x, z) => Math.abs(z - bed(x)); // the middle of the stream, and how far a point lies from it
    const rise = (x, z) => { if (ROOM || PLAN) return 0; if (L.brook && z < -pz) { const k = Math.max(0, Math.min(1, (.47 - off(x, z)) / .2)); return -.27 * k * k * (3 - 2 * k); } const q = Math.max(0, Math.min(1, Math.max(Math.abs(x) - px, Math.abs(z) - pz) / .95)), s = q * q * (3 - 2 * q); return s * (.09 + .085 * Math.sin(x * 1.25 + f0) * Math.cos(z * 1.1 - f0) + .05 * Math.sin(x * 2.3 - z * 1.7 + f0 * 2)); };
    if (PLAN) { // paved squares, left open where a stair goes down
      const out3 = toned(), TONE = ['#b08458', '#a2784e', '#bd9264', '#977049', '#b58b61'], A = -w / 2, e = B.W / 2 * S, base = [], open = new Set(), q3 = (x0, x1, z0, z1, y, c) => { const k = c ? .02 : 0; (c ? out3.add(c, ...quad([x0 + k, y, z0 + k], [x0 + k, y, z1 - k], [x1 - k, y, z1 - k], [x1 - k, y, z0 + k])) : base.push(x0, y, z0, x0, y, z1, x1, y, z1, x0, y, z0, x1, y, z1, x1, y, z0)); };
      for (const o of laid) if (o.userData.hole) { const [n, x, z, t, q] = o.userData.at, f = PalaceKit.foot(n, q), [a, b] = t % 2 ? [f[1], f[0]] : f; for (let i = 0; i < a; i++) for (let j = 0; j < b; j++) open.add((x + i) + ',' + (z + j)); } // the piece brings its own floor
      for (let j = 0; j < B.H; j++) for (let i = 0; i < B.W; i++) { if (lift[i + ',' + j] < 0 || open.has(i + ',' + j)) continue; const x = i * S - e, z = j * S - e; q3(x, x + S, z, z + S, 0); if (PLAN.hills) continue; for (let a = 0; a < 3; a++) { const cut = .38 + r() * .24; for (const [u, v] of [[0, cut], [cut, 1]]) q3(x + u * S, x + v * S, z + a * S / 3, z + (a + 1) * S / 3, .006 + r() * .006, TONE[Math.floor(r() * 5)]); } }
      for (const [x0, x1, z0, z1] of [[A, -A, A, -e], [A, -A, e, -A], [A, -e, -e, e], [e, -A, -e, e]]) q3(x0, x1, z0, z1, 0);
      const G = new T.BufferGeometry(); G.setAttribute('position', new T.Float32BufferAttribute(base, 3)); G.setAttribute('uv', new T.Float32BufferAttribute(base.filter((_, i) => i % 3 !== 1), 2)); G.computeVertexNormals(); g.add(mesh(G, PLAN.hills ? velvet(PLAN.sand ? '#d39a4c' : PLAN.dry ? '#b98f58' : K.top, K.sheen) : velvet('#6d4e37', K.sheen))); const F = out3.done(.07); F.traverse(o => { o.castShadow = false; }); g.add(F);
      const O = new T.Group(); O.position.set(-e, 0, -e); laid.forEach(o => O.add(o)); if (PLAN.ring) O.add(PalaceKit.ring(B.W, B.H, PLAN.ring, { paint: true })); g.add(O); out0.laid = laid;
    } else { const n = Math.round(w / (L.brook ? .2 : .34)), P = [], U = [], V2 = (i, j) => { const x = -w / 2 + w * i / n, z = zc - w / 2 + w * j / n; return [x, rise(x, z), z]; };
      for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const A = V2(i, j), B2 = V2(i, j + 1), C = V2(i + 1, j + 1), D = V2(i + 1, j); for (const q of (i + j) % 2 ? [A, B2, C, A, C, D] : [A, B2, D, B2, C, D]) { P.push(...q); U.push(q[0], q[2]); } }
      const G = new T.BufferGeometry(); G.setAttribute('position', new T.Float32BufferAttribute(P, 3)); G.setAttribute('uv', new T.Float32BufferAttribute(U, 2)); G.computeVertexNormals(); g.add(mesh(G, velvet(ROOM ? '#6d4e37' : K.top, K.sheen))); }
    earth(kit, w, K, r, (x, z) => rise(x, z + zc), L.brook ? .2 : .34).position.z = zc;
    gameBox(kit, w, L.name, zc);
    g.add(bake(kit));

    // Ground cover: flat irregular patches of a second tone, kept inside the rounded corners.
    const inside = (x, z, m = .1) => { const a = w / 2 - m, b = d / 2 - m, R0 = .05; x = Math.max(-a, Math.min(a, x)); let q = Math.max(-b, Math.min(b, z - zc)); const cx = Math.abs(x) - (a - R0), cz = Math.abs(q) - (b - R0); if (cx > 0 && cz > 0) { const l = Math.hypot(cx, cz); if (l > R0) { x = Math.sign(x) * (a - R0 + cx / l * R0); q = Math.sign(q) * (b - R0 + cz / l * R0); } } return [x, q + zc]; };
    if (ROOM) { // flagstones, each one a little different, laid close
      const n = Math.round(w / .52), c = w / n, J = Array.from({ length: (n + 1) ** 2 }, (_, k) => { const i = k % (n + 1), j = Math.floor(k / (n + 1)), e = i % n && j % n ? .26 : 0; return [-w / 2 + c * (i + (r() - .5) * e * 2), zc - w / 2 + c * (j + (r() - .5) * e * 2)]; }), out3 = toned(), TONE = ['#b08458', '#a2784e', '#bd9264', '#977049', '#b58b61'];
      for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const V4 = [J[j * (n + 1) + i], J[(j + 1) * (n + 1) + i], J[(j + 1) * (n + 1) + i + 1], J[j * (n + 1) + i + 1]], m = [0, 1].map(a => V4.reduce((q, v) => q + v[a], 0) / 4), y = .006 + r() * .008, P = V4.map(v => { const d = Math.hypot(v[0] - m[0], v[1] - m[1]), k = 1 - .022 / d; return [m[0] + (v[0] - m[0]) * k, y, m[1] + (v[1] - m[1]) * k]; }); out3.add(TONE[Math.floor(r() * 5)], ...quad(...P)); }
      const F = out3.done(.07); F.traverse(o => { o.castShadow = false; }); deco.add(F);
    } else if (!PLAN) for (let i = 0; i < 24; i++) {
      const cx = (r() - .5) * w * .9, cz = zc + (r() - .5) * d * .9, R0 = .35 + r() * .75, n = 7, y = .003 + i * .0004, pts = Array.from({ length: n }, (_, k) => { const a = k / n * 6.2832, q = R0 * (.7 + r() * .5); return inside(cx + Math.cos(a) * q * 1.3, cz + Math.sin(a) * q); }), p = [], [mx, mz] = inside(cx, cz); if ([[mx, mz], ...pts].some(([x, z]) => Math.abs(rise(x, z)) > .004 || L.brook && z < bed(x) + .55)) continue;
      for (let k = 0; k < n; k++) { const A = pts[k], C = pts[(k + 1) % n]; p.push(mx, y, mz, C[0], y, C[1], A[0], y, A[1]); }
      const G = new T.BufferGeometry(); G.setAttribute('position', new T.Float32BufferAttribute(p, 3)); G.computeVertexNormals(); const o = facets(G, K.patch[i % 2], {}, .035); o.castShadow = false; deco.add(o);
    }

    // The path: round limestone stops with a carved ring, joined by worn slabs.
    const over = PLAN?.village || PLAN?.frontier ? .075 : PLAN?.wild ? .05 : 0; // ground tiles and paths have a little thickness: stops and figures stand on top
    const pos = i => new T.Vector3(X(B.nodes[i].x), (lift[B.nodes[i].x + ',' + B.nodes[i].y] || 0) + over, Z(B.nodes[i].y)), out = out0, road = new T.Group(), lime = '#eedcba', q0 = rnd(idx * 31 + 5);
    B.nodes.forEach((n, i) => {
      const p = pos(i), c = shade(lime, .97 + q0() * .06), stop = loft([[-.01, .425, .425], [.03, .425, .425], [.05, .402, .402], [.05, .352, .352], [.04, .344, .344], [.04, .322, .322], [.05, .314, .314]], 56, c, {}, 0), groove = loft([[.0405, .345, .345], [.0408, .321, .321]], 56, '#b99a72', {}, 0);
      for (const o of [stop, groove]) { o.position.set(p.x, p.y, p.z); road.add(o); }
      for (const k of [1, 2]) if (n.n[k] >= 0) {
        const v = pos(n.n[k]), across = k === 1; if (Math.abs(v.y - p.y) > .1) continue; let at0 = .42; const cuts = [.265, .25, .26].map(w => w + (q0() - .5) * .04), sum = cuts.reduce((a, b) => a + b); // three slabs fill the gap
        for (const w0 of cuts) { const w = w0 / sum * (S - .84), m = at0 + w / 2, d = .2 + (q0() - .5) * .035, o = facets(new T.BoxGeometry(across ? w - .022 : d, .05, across ? d : w - .022), shade(lime, .9 + q0() * .12), {}, .015); at0 += w; o.position.set(across ? p.x + m : p.x + (q0() - .5) * .02, p.y + .012 + q0() * .006, across ? p.z + (q0() - .5) * .02 : p.z + m); o.rotation.y = (q0() - .5) * .07; road.add(o); }
      }
    });
    { const f = B.start >= 0 ? pos(B.start) : new T.Vector3(); road.children.sort((a, b) => a.position.distanceToSquared(f) - b.position.distanceToSquared(f)); const r = bake(road); g.add(r); out.road = []; r.traverse(o => { if (o.isMesh) out.road.push(o); }); } // laid in order from David outward, so the game can draw the path at the start
    B.nodes.forEach((n, i) => {
      let o; const p = pos(i);
      if (n.k === 'b') o = L.land === 'barley' ? barleyRing() : thicket(K);
      if (n.k === 'r') { o = stonePile(); (out.piles ||= {})[i] = o; }
      if (n.k === 'c') { const q = (out.fetch ||= {}), k = Object.keys(q).length; o = { stones: stone1, gifts: gift }[L.fetchKind]?.(k) || loaves(k); q[i] = o; }
      if (n.k === 'h') { o = harp(); out.harp = o; }
      if (n.k === 'a') o = armourStand();
      if (n.k === 'd') o = den(K);
      if (n.k === 'j') { o = jar(); out.jar = o; }
      if (n.k === 'E') {
        const mk = goalMark(L.fold ? .066 : .052); mk.position.set(p.x, p.y, p.z); g.add(mk); live.push(mk); out.goal = mk;
        if (L.fold) { o = fold(K, n.n); out.exit = o.userData.lamp; live.push(out.exit); }
        else {
          // Free sides of the circle, best first: no path leaving that way, no stop or tent there, and behind the circle rather than in front of it.
          const at2 = (x, y) => B.nodes.some(m => m.x === x && m.y === y), prop = (x, y) => B.props.some(m => m.x === x && m.y === y), sides = [[0, -1], [-1, -1], [1, -1], [-1, 0], [1, 0], [-1, 1], [1, 1], [0, 1]].map(([dx, dy], q) => { const diag = dx && dy, d = dy === -1 ? 0 : dx === 1 ? 1 : dy === 1 ? 2 : 3; if (!diag && n.n[d] >= 0) return null; let v = q * .5; if (at2(n.x + dx, n.y + dy)) v += diag ? .4 : 3; if (prop(n.x + dx, n.y + dy)) v += diag ? 1 : 4; if (diag) v += (n.n[dy < 0 ? 0 : 2] >= 0 ? .8 : 0) + (n.n[dx < 0 ? 3 : 1] >= 0 ? .8 : 0); if (L.brook && dy < 0 && n.y === 0) v += 1.2; if (PLAN && (n.x + dx < 0 || n.x + dx >= B.W || n.y + dy < 0 || n.y + dy >= B.H || (lift[(n.x + dx) + ',' + (n.y + dy)] || 0) + over !== p.y)) return null; return { v, x: dx / Math.hypot(dx, dy), z: dy / Math.hypot(dx, dy) }; }).filter(Boolean).sort((a, b) => a.v - b.v); if (!sides.length) sides.push({ v: 9, x: -.70, z: -.70 }); // on a narrow height the lamp stands in the corner of its own square
          const who = L.king ? 'king' : L.meet, spots = out.spots = []; let used = null;
          if (HOST[who]) { const [f, d] = HOST[who](); used = sides[0]; f.position.set(p.x + used.x * d, .0, p.z + used.z * d); f.rotation.y = who === 'king' ? (Math.abs(used.x) > .9 ? 0 : used.x * .3) : who === 'gate' ? 0 : Math.atan2(-used.x, -used.z) * (used.z > 0 ? 1 : .75); g.add(f); out.host = f; spots.push([f.position.x, f.position.z, who === 'king' || who === 'brothers' || who === 'gate' ? 1.25 : .95]); if (who === 'king') spots.push([f.position.x + .1, f.position.z - .75, 1.25]); if (f.userData.light) live.push(f); }
          const sp = used ? sides.find(q => q.x * used.x + q.z * used.z < .3) || sides.at(-1) : sides[0], lamp = lampStand(), ls = used ? .62 : .95, ld = used ? .82 : PLAN ? .86 : .92; lamp.scale.setScalar(ls); lamp.position.set(p.x + sp.x * ld, p.y, p.z + sp.z * ld); g.add(lamp); live.push(lamp); out.exit = lamp; spots.push([lamp.position.x, lamp.position.z, .6]);
        }
      }
      if (o) { o.position.copy(p); o.position.y += .05; g.add(o); }
    });

    // The gaps in the path grid hold larger pieces.
    const cloths = ['#d2455a', '#3f93b4', '#e08a3a']; let tn = idx;
    const make = {
      tent: () => tentW(tn++), bigtent: () => tentW(tn++, 1.06), cedar: () => cedar(), pot: kitchen, stump, log: fallen, bedroll: () => bedroll(cloths[tn++ % 3]), skins, crate: () => group(at(crate(.32), -.1, 0, 0, .2), at(crate(.22), .2, 0, .06, .7), at(crate(.2), -.09, .32, .01, .6)), olive: () => oliveW(.86, (tn++ * 2.1) % 6.28), acacia, palm: () => palmW(1, (tn++ * 1.7) % 6.28), cypress: () => cypress(), booth, well, house: () => houseW(1.08), cart, rack, donkey, ruin, bridge,
      homeA: () => LandKit.ready ? group(houseW(1.08, .2), at(big('jar', .85, { turn: .5 }), .52, 0, .98), at(big('juglet', .9), .8, 0, 1.0)) : houseW(1.08, .2), homeB: () => LandKit.ready ? group(houseW(.94, -.22), at(big('jug', .95, { turn: -.5 }), .3, 0, .92)) : houseW(.94, -.22), pillar: () => pillar(), brazier: () => brazier(), court, rug, tiles: () => { const g = group(); if (ROOM) return g; for (let i = 0; i < 3; i++) { const o = block(.2, .012, .2, ['#a87a68', '#9c6c60', '#b58a74'][i], (i - 1) * .2, 0, (i % 2) * .1, .04); o.rotation.y = .785; g.add(o); } return g; }, terebinth: () => leafyW(.9, (tn++ * 2.3) % 6.28), standard, philtent: () => camp2(tn++), gate, boat,
      village: villageW, terrace: () => terrace(K), sheaf: () => sheaf(.95, 5), sheaves, barley, canyon: () => canyon(K.rock, K.rock2), arch: () => arch(K.rock, K.rock2), graze: () => graze(r), pen: penW, poppies: () => poppies(r), sheep: () => sheep({ graze: true }),
      banner: () => banner(), pavilion: () => pavilion(), mesa: () => mesa(K.rock, K.rock2), cliff: () => cliff(K.rock, K.rock2, K.bush), cave: () => cave(K.rock, K.rock2, K.bush), ibex: () => ibexRock(K.rock, K.rock2), dune: () => dune(K.patch[0]),
      grove: () => group(at(oliveW(.84), -.28, 0, -.1), at(cypress(1.5), .72, 0, -.15), at(shrubW(K.bush), .1, 0, L.brook ? -.34 : .38)), oasis: () => group(at(palmW(1.05), -.3, 0, -.1), at(palmW(.74, 2.4), .42, 0, .12), at(shrubW(K.bush), .05, 0, .35)), rocks: () => rocksW(r, K.rock, 1.7),
      boulder: () => rocksW(r, r() > .5 ? K.rock : K.rock2, .85), thorn: () => shrubW(K.bush, .8), shrub: () => shrubW(K.bush, 1), tuft: () => tuft(K.tuft || (L.land === 'grass' ? '#86bf4e' : L.land === 'mountain' ? '#8fb07a' : '#b9a457'), r, 7), flowers: () => flowers(r), pebbles: () => pebbles(r, K.rock2), supplies: () => supplies(r), jars, reeds: () => reeds(r),
      cairn: () => group(loft([[0, .16, .14], [.1, .15, .13]], 6, K.rock), loft([[.1, .12, .11], [.19, .11, .1]], 6, K.rock2), loft([[.19, .08, .08], [.26, .07, .06]], 6, K.rock), chunk(.05, 0, .3, 0, K.rock2)),
    };
    for (const k in make) if (PLANT.has(k)) { const f = make[k]; make[k] = () => { const o = f(); o.userData.plant = true; return o; }; }
    const standIn = L.gaps || {}, holes = (out.spots || []).map(([x, z]) => [x, z]), clear = (x, z, m = .35) => !(out.spots || []).some(([a, b, q]) => Math.hypot(a - x, b - z) < q * .62 + m);
    B.props.forEach(q => {
      const x = X(q.x), z = Z(q.y); holes.push([x, z]);
      if (q.k === 'F') { const o = fire(); o.position.set(x, 0, z); g.add(o); live.push(o); }
      else put(make[q.k === 'T' ? standIn.T || 'tent' : q.k === 'P' ? standIn.P || 'palm' : standIn.K || 'rocks'](), x, 0, z, 0, (q.k !== 'K' && B.nodes.some(m => m.k === 'E' && m.x === q.x && q.y - m.y === 1) ? .86 : 1) * ({ olive: .64, terebinth: .62, palm: .7, tent: .98, philtent: .98 }[q.k === 'T' ? standIn.T || 'tent' : ''] || 1)); // a tree or tent just in front of the finish is kept low, so the star can be seen
    });

    // The far edge, behind every path: the landmark scenery.
    if (!PLAN) {
    const row = [...L.back]; for (let i = 1; row.length < Math.floor(w / 1.75); i += 2) row.splice(Math.min(i, row.length), 0, K.fill[i % K.fill.length]);
    const step = (w - .3) / row.length, zr = -d0 / 2 - BACK * .5 + .05;
    if (L.brook) { // a stream along the far side
      const n = 40, X0 = i => -w / 2 + w * i / n, out2 = toned(), q = rnd(66), sand = ['#d9bd84', '#cfae74', '#a88a5c'], blue = LandKit.ready ? ['#2f6c70', '#3b7f82', '#69a5a4'] : ['#2f86a8', '#3f9fbd', '#6cc3d2'], wob = Array.from({ length: n + 1 }, () => [0, 1].map(() => (q() - .5) * .05));
      const P = (i, d, y, s = 0) => [X0(i), y, bed(X0(i)) + d + (s ? wob[i][s > 0 ? 1 : 0] : 0)], wet = [];
      for (let i = 0; i < n; i++) {
        for (const s of [-1, 1]) [[.5, .004, .42, .02], [.42, .02, .355, -.015], [.355, -.015, .27, -.09]].forEach(([d0, y0, d1, y1], k) => { const a = P(i, s * d0, y0, s), b = P(i + 1, s * d0, y0, s), c = P(i + 1, s * d1, y1, s), e = P(i, s * d1, y1, s); out2.add(sand[k], ...(s > 0 ? quad(a, b, c, e) : quad(e, c, b, a))); });
        const Y = -.055, row2 = [-.36, -.24, 0, .24, .36]; for (let k = 0; k < 4; k++) { const a = P(i, row2[k + 1], Y), b = P(i + 1, row2[k + 1], Y), c = P(i + 1, row2[k], Y), e = P(i, row2[k], Y), edge = k === 0 || k === 3; ((i + k) % 2 ? [[a, b, c], [a, c, e]] : [[a, b, e], [b, c, e]]).forEach(tr => wet.push([edge ? blue[q() < .75 ? 2 : 1] : blue[q() < .6 ? 0 : 1], tr])); }
      }
      for (const [i, s] of [[0, -1], [n, 1]]) { // where the board is cut: water, then its bed
        const x = s * .006, F = (d, y) => { const v = P(i, d, y); v[0] += x; return v; }, wall = (c, d0, d1, y0, y1) => out2.add(c, ...(s > 0 ? quad(F(d1, y0), F(d0, y0), F(d0, y1), F(d1, y1)) : quad(F(d0, y0), F(d1, y0), F(d1, y1), F(d0, y1))));
        wall('#c9a870', -.47, .47, -.32, -.2); wall('#c9a870', -.47, -.33, -.2, .008); wall('#c9a870', .33, .47, -.2, .008); wall('#2f86a8', -.33, .33, -.21, -.05); }
      deco.add(out2.done(.05)); const water = toned(); wet.forEach(([c, tr]) => water.add(c, tr));
      const wet2 = new T.MeshStandardMaterial({ vertexColors: true, flatShading: true, roughness: .2, metalness: .1, side: T.DoubleSide, envMapIntensity: 1.2 }); wet2.userData.ripple = 1; const wetU = polish(wet2, '.42 + .6 * low', 1.6, 0);
      const G = group(); water.done(.05).children.slice().forEach(o => { o.castShadow = false; G.add(o); }); G.children.forEach(o => { o.material = wet2; }); G.userData.polish = wetU; G.userData.y = -.055;  deco.add(G);
      // Smooth grey stones in the shallows and on the banks: David chose his five here.
      for (let i = 0; i < 26; i++) { const x = (q() - .5) * (w - .5), s = i % 2 ? 1 : -1, d = .2 + q() * .25, R0 = .045 + q() * .06; if (Math.abs(x - .1) < .42) continue; deco.add(pebble(R0, x, d < .34 ? -.045 : -.005 + (d - .34) * .2, bed(x) + s * d, ['#9a958a', '#aea99d', '#837e75', '#bab5a9'][i % 4], q)); }
      if (LandKit.ready && L.land === 'elah') { // Jorge's Elah Brook: three stepping stones, boulders and bushes along the banks, and the tree that leans over the water
        const lay = (name, x, d, o = {}, y = 0) => { const p = big(name, o.s || 1, o); at(p, x, y, bed(x) + d); (name === 'tree' || name === 'bush' ? flora : deco).add(p); };
        [[-.34, .25], [.06, .02], [.46, -.22]].forEach(([x, d], i) => lay('step', x, d, { s: .98, turn: i * 1.3 }, -.035));
        lay('tree', -1.28, -.62, { s: .92 }); lay('bush', -.74, -.66, { s: .8 }); lay('bush', -1.75, -.42, { s: .7, turn: 1 });
        lay('rockA', .98, -.74, { s: .8, turn: .4 }); lay('rockB', 1.5, -.52, { s: .66, turn: 2.2 }); lay('bush', 1.62, .5, { s: .62, turn: 2 }); lay('rockC', 1.2, .5, { s: .95 }); lay('rockB', -1.3, .54, { s: .66, turn: .5 }); lay('rockC', -.86, .56, { s: .9, turn: 1.4 });
      } else { put(bridge(), .1, 0, bed(.1), .05); deco.children.at(-1).position.y = 0; }
      [-.42, -.31, -.17, .2, .31, .43].forEach((f, i) => { const x = w * f, o = reeds(r); at(o, x, -.03, bed(x) + (i % 2 ? .37 : -.37)); flora.add(o); });
      // Ripples of light that drift downstream.
      const m = 16, R1 = Array.from({ length: m }, () => [q(), (q() - .5) * .4, .1 + q() * .14, .035 + q() * .03]), pos2 = new Float32Array(m * 18), rg = new T.BufferGeometry(); rg.setAttribute('position', new T.BufferAttribute(pos2, 3));
      const rip = new T.Mesh(rg, mats.ripple ||= new T.MeshBasicMaterial({ color: '#d8f4f4', transparent: true, opacity: .62, side: T.DoubleSide })); rip.frustumCulled = false;
      rip.userData.tick = u => { R1.forEach(([f, d, l, sp], i) => { const k = (f + u * sp * .55) % 1, x = -w / 2 + .3 + (w - .6) * k, s = Math.sin(Math.PI * Math.min(1, k * 8, (1 - k) * 8) / 2), e = l * s, th = .016 * s, z = v => bed(v) + d; const a = [x - e, z(x - e)], b = [x, z(x)], c = [x + e, z(x + e)]; [a[0], a[1], b[0], b[1] - th, b[0], b[1] + th, c[0], c[1], b[0], b[1] + th, b[0], b[1] - th].forEach((v, j) => { pos2[i * 18 + (j >> 1) * 3 + (j & 1) * 2] = v; if (!(j & 1)) pos2[i * 18 + (j >> 1) * 3 + 1] = -.048; }); }); rg.attributes.position.needsUpdate = true; };
      rip.userData.tick(0); g.add(rip); live.push(rip);
    }
    if (ROOM) { // Jorge's Music Chamber: high walls behind, low ones at the sides and in front, so that nobody is ever hidden
      const R = RoomKit.part, zb = zc - w / 2, U = 46 * .033, n = Math.max(3, Math.round(w / U)), sx = w / n / U, wallAt = (name, x, z, turn, k = sx, sy = 1) => { const o = R(name); o.children[0].scale.x *= k; o.children[0].scale.y *= sy; o.position.set(x, 0, z); o.rotation.y = turn; g.add(o); return o; }, X4 = i => -w / 2 + w / n * (i + .5);
      for (let i = 0; i < n; i++) { wallAt(i % 2 ? 'wallN' : 'wall', X4(i), zb + .13, 0); wallAt('low', -w / 2 + .12, zb + w / n * (i + .5), Math.PI / 2); wallAt('low', w / 2 - .12, zb + w / n * (i + .5), -Math.PI / 2); wallAt('curb', X4(i), zb + w - .1, 0); }
      for (const s of [-1, 1]) { wallAt('corner', s * (w / 2 - .15), zb + .15, 0, 1); wallAt('corner', s * (w / 2 - .14), zb + w - .14, 0, .92, .42); }
      const lay = (o, x, z, y = 0) => { o.position.set(x, y, z); g.add(o); return o; }, hx = out.host ? out.host.position.x : 0, side = hx > 0 ? -1 : 1, plain = Array.from({ length: n }, (_, i) => i).filter(i => i % 2 === 0).map(X4), near = x => plain.reduce((a, b) => Math.abs(b - x) < Math.abs(a - x) ? b : a), cx = near(side * w * .1);
      lay(R('hangB', { s: 1 }), cx, zb + .30, .42); lay(R('hangR', { s: .82 }), plain.filter(x => x !== cx).sort((a, b) => Math.abs(b - hx) - Math.abs(a - hx))[0], zb + .30, .46); if (Math.abs(hx) < w * .32) lay(R('hangR', { s: 1 }), hx, zb + .30, .42);
      lay(R('rug', { s: 1 }), cx + side * .1, zb + 1.12); lay(R('chair', { s: 1, turn: -side * .3 }), cx - side * .1, zb + .86, .02);
      const sp = R('spear', { s: .92 }); sp.children[0].rotation.set(-.16, 0, side * .13); lay(sp, cx + side * 1.02, zb + .56);
      lay(big('jar', 1.35, { turn: -.55 }), side * (w / 2 - .62), zb + .62); lay(big('jug', 1.2, { turn: 2 }), side * (w / 2 - 1.08), zb + .58); lay(big('krater', 1.05), side * (w / 2 - .62), zb + 1.16);
    } else row.forEach((k, i) => { const rx = -w / 2 + .15 + step * (i + .5), rz = L.brook ? zr - (k === 'philtent' ? .78 : .5) : zr + (i % 2 ? .06 : -.1), near = (out.spots || []).some(([a, b, q]) => Math.abs(a - rx) < q * .6 + .8 && b - rz < q * .5 + .62); if (k) put(make[k](), rx + (k === 'banner' && L.king && near ? 1.35 : 0), 0, near && !L.brook ? Math.max(-d0 / 2 - BACK + .5, rz - .5) : rz, k === 'cart' || k === 'donkey' ? .5 : 0, L.brook && k === 'philtent' ? .78 : 1); });
    // Wide boards have room for taller things on both sides, well clear of the paths.
    const wing = (w - w0) / 2; let wn = idx;
    if (wing > .9) for (const s of [-1, 1]) for (let z = -d0 / 2 + .75; z < d0 / 2 - .3; z += 1.75) put(make[K.wing[wn++ % K.wing.length]](), s * (w0 / 2 + wing * .52 + (r() - .5) * .15), 0, z + (r() - .5) * .4, (r() - .5) * .7, .92);
    // Low things along the other edges and in the squares, never tall enough to hide a path.
    const edge = i => make[K.edge[i % K.edge.length]](); let e = idx;
    for (let y = 0; y < B.H; y++) for (const s of [-1, 1]) if (r() < .74) { const [x, z] = inside(s * (w0 / 2 - .12), Z(y) + S / 2, .3); if (y < B.H - 1 && clear(x, z)) put(edge(e++), x, 0, z, r() * 1.2 - .6, .82); }
    for (let x = 0; x < B.W - 1; x++) if (r() < .8) put(edge(e++), X(x) + S / 2, 0, d0 / 2 - .34, r() - .5, .72);
    for (let i = 0; i < B.W; i++) if (r() < .8 && clear(X(i) + S / 2 * (i < B.W - 1 ? 1 : 0), -d0 / 2 + .16) && !(L.brook && off(X(i) + S / 2, -d0 / 2 + .16) < .62)) { const o = make[K.small[i % K.small.length]](); put(o, X(i) + S / 2 * (i < B.W - 1 ? 1 : 0), 0, -d0 / 2 + .16); }
    for (let y = 0; y < B.H - 1; y++) for (let x = 0; x < B.W - 1; x++) for (let k = 0; k < 2; k++) if (r() < .72) {
      const px = X(x) + S / 2 + (k ? .22 : -.2) + (r() - .5) * .2, pz = Z(y) + S / 2 + (k ? -.18 : .2) + (r() - .5) * .16; if (holes.some(h => Math.hypot(h[0] - px, h[1] - pz) < .85)) continue;
      put(make[K.small[Math.floor(r() * K.small.length)]](), px, 0, pz, r() * 6, .9);
    }
    }
    g.add(bake(deco), sway(bake(flora))); air(g, live, w, zc, L.land || 'camp', idx);
    // Corner points for the camera: the paths alone, and the whole diorama.
    const V = (x, y, z) => new T.Vector3(x, y, z), play = [], whole = [];
    for (const s of [-1, 1]) { play.push(V(s * (w0 / 2 - .1), 0, d0 / 2 - .1), V(s * (w0 / 2 - .1), 0, -d0 / 2), V(s * (w0 / 2 - .5), PLAN ? 2.3 : 1.3, -d0 / 2 + M)); whole.push(V(s * (w / 2 + .5), -1.6, d0 / 2 + .5), V(s * (w / 2 + .5), -1.6, d0 / 2 - d - .5), V(s * w / 2, 1.3, d0 / 2 - d + .7)); }
    return { g, B, pos, live, w, d, zc, play, whole, land: L.land || 'camp', day: !!K.day, lit: B.props.some(q => q.k === 'F'), ...out };
  }

  // The cut sides of the land: topsoil, clay and stone in uneven bands, like a slice lifted out of the ground.
  function earth(g, w, K, r, rise, cell) {
    const e = new T.Group(), c = new T.Color(K.side), tone = k => '#' + c.clone().multiplyScalar(k).getHexString(), n = Math.round(w / cell), h = .95;
    for (let side = 0; side < 4; side++) {
      const f = new T.Group(), y = [0, -.17, -.45, -h].map((q, i) => Array.from({ length: n + 1 }, (_, k) => { const e = -w / 2 + w * k / n, s = Math.sin(side * Math.PI / 2), c2 = Math.cos(side * Math.PI / 2), top = rise(e * c2 + s * w / 2, -e * s + c2 * w / 2); return i ? q - .03 + top * (i === 1 ? .8 : i === 2 ? .4 : 0) + (i < 3 ? (r() - .5) * .08 : 0) : top; })), out = Array.from({ length: 4 }, () => Array.from({ length: n + 1 }, (_, k) => 0));
      [K.patch[0], tone(1.45), tone(1.05)].forEach((col, i) => { const p = []; for (let k = 0; k < n; k++) { const P = (j, q) => [-w / 2 + w * q / n, y[j][q], out[j][q]]; p.push(...P(i, k), ...P(i + 1, k), ...P(i + 1, k + 1), ...P(i, k), ...P(i + 1, k + 1), ...P(i, k + 1)); } const G = new T.BufferGeometry(); G.setAttribute('position', new T.Float32BufferAttribute(p, 3)); G.computeVertexNormals(); f.add(facets(G, col, {}, .13)); });
      for (let k = 0; k < w * .8; k++) { const o = chunk(.05 + r() * .06, (r() - .5) * (w - .4), -.55 - r() * .3, .02, K.rock2, 1.3, .8, .5, r()); f.add(o); }
      f.position.set(Math.sin(side * Math.PI / 2) * w / 2, 0, Math.cos(side * Math.PI / 2) * w / 2); f.rotation.y = side * Math.PI / 2; e.add(f);
    }
    g.add(e); return e;
  }

  const FLOOR = -1.86;
  // The lid's printed picture: David's lamp and the lit path to the camp.
  function lidArt() {
    return mats.lid ||= (() => {
      const Q = 1024, cv = document.createElement('canvas'); cv.width = cv.height = Q; const x = cv.getContext('2d'), map = new T.CanvasTexture(cv); map.colorSpace = T.SRGBColorSpace; map.anisotropy = 8;
      const poly = (c, ...p) => { x.fillStyle = c; x.beginPath(); p.forEach(([a, b], i) => i ? x.lineTo(a, b) : x.moveTo(a, b)); x.fill(); };
      const draw = () => {
        const sky = x.createLinearGradient(0, 0, 0, 700); sky.addColorStop(0, '#2a1c52'); sky.addColorStop(.6, '#7a4470'); sky.addColorStop(1, '#e08a62'); x.fillStyle = sky; x.fillRect(0, 0, Q, Q);
        poly('#5b3a6e', [0, 560], [150, 430], [290, 540], [430, 400], [610, 560], [780, 420], [1024, 570], [1024, 800], [0, 800]); poly('#6d4678', [430, 400], [610, 560], [470, 600]); poly('#6d4678', [780, 420], [1024, 570], [850, 610]);
        poly('#4a5a4a', [0, 650], [260, 590], [560, 650], [820, 600], [1024, 660], [1024, 1024], [0, 1024]); poly('#5d7050', [0, 760], [420, 680], [1024, 790], [1024, 1024], [0, 1024]); poly('#6f8558', [0, 900], [600, 800], [1024, 900], [1024, 1024], [0, 1024]);
        poly('#c8455a', [700, 700], [800, 540], [900, 700]); poly('#f3dfc4', [765, 700], [800, 540], [835, 700]); poly('#2e1c33', [783, 700], [800, 625], [817, 700]); poly('#a83a50', [560, 680], [625, 575], [690, 680]); poly('#f3dfc4', [602, 680], [625, 575], [648, 680]);
        x.strokeStyle = '#ffe9c4'; x.lineWidth = 13; x.lineJoin = 'round'; const w = [[250, 960], [420, 860], [330, 780], [540, 740], [760, 725]]; x.beginPath(); w.forEach(([a, b], i) => i ? x.lineTo(a, b) : x.moveTo(a, b)); x.stroke(); w.forEach(([a, b], i) => { x.fillStyle = '#ffe9c4'; x.beginPath(); x.ellipse(a, b, 36 - i * 5, 20 - i * 3, 0, 0, 7); x.fill(); });
        const gl = x.createRadialGradient(250, 830, 5, 250, 830, 190); gl.addColorStop(0, '#ffdf8ad0'); gl.addColorStop(1, '#ffdf8a00'); x.fillStyle = gl; x.fillRect(40, 620, 420, 400);
        poly('#d8793f', [165, 890], [335, 875], [310, 925], [195, 935]); poly('#b85f31', [165, 890], [250, 925], [195, 935]); poly('#ffcb6b', [318, 878], [300, 835], [330, 780], [345, 840]);
        x.fillStyle = '#fff3e2'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = '132px Marcellus, Georgia, serif'; x.fillText('Lamp and Path', 512, 185, 900); x.font = '44px Marcellus, Georgia, serif'; x.fillStyle = '#ffd9a0'; x.fillText('David in Saul’s camp', 512, 290);
        x.strokeStyle = '#f0b24c'; x.lineWidth = 10; x.strokeRect(28, 28, Q - 56, Q - 56); map.needsUpdate = true;
      };
      draw(); document.fonts?.load('132px Marcellus').then(draw, () => {});
      return new T.MeshStandardMaterial({ map, roughness: .55 });
    })();
  }
  // Polished walnut, grain running along each side.
  const walnut = (k = 1) => mats['walnut' + k] ||= (() => {
    const Q = 1024, h = 256, cv = document.createElement('canvas'); cv.width = Q; cv.height = h; const x = cv.getContext('2d'), q = rnd(4242); x.fillStyle = `rgb(${142 * k},${76 * k},${40 * k})`; x.fillRect(0, 0, Q, h);
    for (let i = 0; i < 90; i++) { const y = q() * h, a = (q() - .5) * 26, d = q() > .6; x.strokeStyle = d ? `rgba(226,146,82,${.05 + q() * .12})` : `rgba(48,18,10,${.08 + q() * .2})`; x.lineWidth = .8 + q() * (d ? 5 : 3); x.beginPath(); for (const o of [-h, 0, h]) { x.moveTo(0, y + o); x.bezierCurveTo(Q * .3, y + a + o, Q * .7, y - a + o, Q, y + o); } x.stroke(); }
    const map = new T.CanvasTexture(cv); map.wrapS = map.wrapT = T.RepeatWrapping; map.colorSpace = T.SRGBColorSpace; map.anisotropy = 8; return new T.MeshStandardMaterial({ map, roughness: .32, metalness: .08, envMapIntensity: .9, flatShading: true });
  })();
  // A moulding run round all four sides, with mitred corners. profile: [how far it stands out, height], from top to bottom.
  function moulding(profile, half, m) {
    const P = [], U = []; let v0 = 0;
    for (let j = 0; j < profile.length - 1; j++) { const [a, y0] = profile[j], [b, y1] = profile[j + 1], v1 = v0 + Math.hypot(a - b, y0 - y1);
      for (let s = 0; s < 4; s++) { const c = Math.cos(s * Math.PI / 2), n = Math.sin(s * Math.PI / 2), V = (x, y, z) => [x * c + z * n, y, z * c - x * n], A = half + a, B = half + b, q = [[-A, y0, A, v0], [-B, y1, B, v1], [B, y1, B, v1], [-A, y0, A, v0], [B, y1, B, v1], [A, y0, A, v0]]; for (const [x, y, z, v] of q) { P.push(...V(x, y, z)); U.push(x / 3.4 + s * .37, v / 1.15); } } v0 = v1; }
    const G = new T.BufferGeometry(); G.setAttribute('position', new T.Float32BufferAttribute(P, 3)); G.setAttribute('uv', new T.Float32BufferAttribute(U, 2)); G.computeVertexNormals(); return mesh(G, m);
  }
  // The land stands in a high walnut base; the lid of the game box lies behind it.
  function gameBox(g, w, title, zc) {
    const o = w + .56, card = '#43295c', b = new T.Group(), half = w / 2, gold = facetMat(METAL), tilt = Math.atan(.2 / .62); b.position.z = zc; g.add(b);
    b.add(moulding([[.004, -.3], [.02, -.27], [.15, -.27], [.18, -.3], [.18, -.39], [.13, -.42], [.13, -.46], [.075, -.52], [.075, -.6], [.275, -1.22]], half, walnut()), moulding([[.275, -1.22], [.275, -1.27], [.33, -1.32], [.36, -1.41], [.43, -1.45], [.43, -1.6], [.4, -1.63], [.1, -1.63]], half, walnut(.78)));
    for (const [d, y, h, q] of [[.186, -.33, .035, .012], [.081, -.575, .028, .012], [.282, -1.245, .03, .014]]) { const e = moulding([[d - .02, y + .004], [d + q, y], [d + q, y - h], [d - .02, y - h - .004]], half, gold), n = e.geometry.attributes.position.count, a = new Float32Array(n * 3), c = new T.Color('#e0a94e'); for (let i = 0; i < n; i++) c.toArray(a, i * 3); e.geometry.deleteAttribute('uv'); e.geometry.setAttribute('color', new T.BufferAttribute(a, 3)); b.add(e); }
    for (let s = 0; s < 4; s++) { // on each sloping side: a row of inlaid diamonds, fluted posts at the ends and bun feet
      const f = new T.Group(); f.rotation.y = s * Math.PI / 2; b.add(f); const face = (q, x, k, up = .006) => { const y = -.6 - .62 * k; q.position.set(x, y, half + .075 + .2 * k + up); q.rotation.x = -tilt; f.add(q); };
      const n = Math.round(w / .52), st = (w - .9) / n; for (let i = 0; i <= n; i++) { const x = -w / 2 + .45 + st * i; if (s === 0 && Math.abs(x) < 2.16) continue; const big = i % 2 === 0, q = facets(new T.OctahedronGeometry(1, 0), big ? '#e9c27c' : '#2f8f8a', {}, .16); q.scale.set(big ? .105 : .06, big ? .17 : .06, .02); face(q, x, .5); }
      for (const e of [-1, 1]) for (const k of [-.075, 0, .075]) { const q = facets(new T.CylinderGeometry(.024, .028, .5, 6), '#a8643a', { roughness: .4 }, .05); face(q, e * (half - .1) + k, .5, .012); }
    }
    for (const x of [-1, 1]) for (const z of [-1, 1]) { const c = half + .2, q = loft([[FLOOR, .15, .15], [FLOOR + .05, .21, .21], [FLOOR + .14, .22, .22], [FLOOR + .2, .16, .16], [FLOOR + .25, .15, .15]], 12, '#6f3a20', { roughness: .4 }, .05); q.position.set(x * c, 0, z * c); b.add(q); const k = facets(new T.OctahedronGeometry(.075, 0), '#f0bd5e', METAL); k.scale.y = .8; k.position.set(x * (half + .085), -.235, z * (half + .085)); b.add(k); }
    const label = plaque(title); label.position.set(0, -.91, half + .192); label.rotation.x = -tilt; b.add(label);
    { // a soft contact shadow, so that the heavy base sits on the floor
      const m = mats.under ||= (() => { const e = k => { k = Math.max(0, Math.min(1, (Math.min(k, 1 - k) - .02) / .22)); return k * k * (3 - 2 * k); }; return new T.MeshBasicMaterial({ map: Object.assign(thin(128, 128, (x, y) => [12, 5, 18, e(x) * e(y)]), { colorSpace: T.SRGBColorSpace }), transparent: true, opacity: .75, depthWrite: false }); })(), q = new T.Mesh(new T.PlaneGeometry((w + .86) * 1.36, (w + .86) * 1.36).rotateX(-Math.PI / 2), m); q.position.y = FLOOR + .008; b.add(q); }
    // Lid, picture up.
    const L = o + .2, lid = new T.Group(); lid.add(block(L, .62, L, card, 0, 0, 0, .02)); const art = mesh(new T.PlaneGeometry(L - .04, L - .04).rotateX(-Math.PI / 2), lidArt(), 0, .628, 0); art.castShadow = false; lid.add(art); lid.position.set(-.5, FLOOR, zc - o / 2 - L / 2 - .95); lid.rotation.y = .09; g.add(lid);
    // Bits from the box: story cards and a spare jug.
    const cardAt = (x, z, ry, k, i) => { const q = new T.Group(); q.add(block(1.05, .02, 1.5, '#f3e4cc', 0, 0, 0, .01), block(.86, .003, .86, k, 0, .021, -.2, .02), block(.6, .003, .05, '#8a6a7c', 0, .021, .42, 0), block(.44, .003, .05, '#8a6a7c', 0, .021, .54, 0), chunk(.17, 0, .03, -.2, '#ffcb6b', 1, .12, 1)); q.position.set(x, FLOOR + .01 + i * .022, z); q.rotation.y = ry; g.add(q); };
    const rx = o / 2 + 1.35; cardAt(rx, zc + 1.5, .3, '#7c5bd0', 0); cardAt(rx + .25, zc + 1.7, -.12, '#b8323f', 1); cardAt(rx + .1, zc + 1.6, .1, '#1fa39a', 2);
    const j = lpJug(); j.position.set(-rx - .4, FLOOR + .2, zc + 2); j.rotation.set(0, .4, 1.45); g.add(j); cardAt(-rx - .1, zc - 1.6, -.35, '#e0912f', 0);
  }
  // The air over the board: light bugs wander and blink, and butterflies fly by day.
  function air(g, live, w, zc, land, idx) {
    const q = rnd(idx * 71 + 9);
    const day = LAND[land].day, n = { grass: 30, mountain: 18, camp: 16, desert: 14, dusk: 30, wadi: 16, hills: 12, barley: 14, village: 20, palace: 0, elah: 14, coast: 10 }[land], bugs = motes(Math.max(1, n), true), B = Array.from({ length: n }, () => [(q() - .5) * (w + .8), .35 + q() * 1.3, (q() - .5) * (w + .8) + zc, q() * 6.28, .5 + q() * .7, q()]); g.add(bugs);
    // By day, butterflies: two bent wings each, all in one mesh.
    const nb = day ? 9 : 0, wings = new Float32Array(nb * 36), wc = new Float32Array(nb * 36), fly = Array.from({ length: nb }, () => [(q() - .5) * (w - 1.6), .45 + q() * .7, (q() - .5) * (w - 1.6) + zc, q() * 6.28, .5 + q() * .5]); let bf;
    if (nb) { const G = new T.BufferGeometry(); fly.forEach((_, i) => { const a = new T.Color(['#ff8a3c', '#fff1c9', '#7fb8ff', '#ffd23f'][i % 4]), b = a.clone().multiplyScalar(.62); for (let k = 0; k < 12; k++) (k % 6 > 2 ? b : a).toArray(wc, (i * 12 + k) * 3); }); G.setAttribute('position', new T.BufferAttribute(wings, 3).setUsage(T.DynamicDrawUsage)); G.setAttribute('color', new T.BufferAttribute(wc, 3)); bf = new T.Mesh(G, mats.wing ||= new T.MeshBasicMaterial({ vertexColors: true, side: T.DoubleSide })); bf.frustumCulled = false; g.add(bf); }
    const o = { userData: { tick(u) {
      if (nb) { fly.forEach(([x, y, z, p, v], i) => { const t = u * v, X = k => x + Math.sin(k * .8 + p) * .9 + Math.sin(k * 2.3 + p) * .18, Zz = k => z + Math.cos(k * .6 + p * 2) * .9 + Math.cos(k * 1.9) * .2, cx = X(t), cz = Zz(t), h = Math.atan2(X(t + .05) - cx, Zz(t + .05) - cz), cy = y + Math.sin(t * 2.2 + p) * .16 + Math.sin(u * 9 + i) * .025, f = Math.sin(u * 15 * v + p) * .95 + .25, c = Math.cos(h), s = Math.sin(h); let j = i * 36;
        for (const d of [-1, 1]) for (const [a, b] of [[[.075, .05], [.07, -.012]], [[.055, -.015], [.035, -.06]]]) for (const [l, e] of [[0, a === undefined ? 0 : .01], a, b]) { const lx = d * l * Math.cos(f), ly = l * Math.sin(f); wings[j++] = cx + (lx * c + e * s) * 1.25; wings[j++] = cy + ly * 1.25; wings[j++] = cz + (-lx * s + e * c) * 1.25; } }); bf.geometry.attributes.position.needsUpdate = true; }
      wind.value = u;
      B.forEach(([x, y, z, p, v, h], i) => { const t = u * v, on = Math.max(0, Math.sin(u * (.9 + v * .7) + p * 3)) ** .7, a = .12 + .88 * on; bugs.userData.set(i, x + Math.sin(t * .7 + p) * .55 + Math.sin(t * 1.9 + p * 2) * .16, y + Math.sin(t * 1.1 + p * 3) * .24 + Math.sin(t * 3.1) * .05, z + Math.cos(t * .6 + p * 1.7) * .55 + Math.sin(t * 1.6 + p) * .15, day ? .1 : .3 + h * .16, .82 + h * .18, 1 - h * .12, day ? .75 : .38, day ? a * .6 : a); }); bugs.userData.done();
    } } }; o.userData.tick(idx * 7 + 3); live.push(o);
  }
  // Dust that jumps up where a piece lands, and the slow breath of a sleeper.
  function dustPool(n = 48) {
    const o = motes(n, false), list = Array.from({ length: n }, () => null); let next = 0, was = false;
    o.userData.puff = (p, k = 1, c = [.86, .78, .7]) => { for (let i = 0; i < Math.round(8 * k); i++) { const a = i / Math.round(8 * k) * 6.28 + Math.random(); list[next++ % n] = { x: p.x, y: p.y, z: p.z, dx: Math.cos(a) * (.42 + Math.random() * .25) * k, dz: Math.sin(a) * (.42 + Math.random() * .25) * k, t0: null, c, s: .2 + Math.random() * .16 * k, a }; } };
    o.userData.tick = u => { let any = false; list.forEach((d, i) => { if (!d) return; d.t0 ??= u; const k = (u - d.t0) / .75; if (k >= 1) { list[i] = null; o.userData.set(i, 0, 0, 0, 0, 0, 0, 0, 0); any = true; return; } any = true; const e = 1 - (1 - k) ** 3; o.userData.set(i, d.x + d.dx * (.45 + e * .55), d.y + .05 + e * .14, d.z + d.dz * (.45 + e * .55), d.s * (1 + e * 1.3), ...d.c, (1 - k) * .42, d.a); }); if (any || was) o.userData.done(); was = any; };
    return o;
  }
  // A surface that mirrors what stands above it (light.js draws the picture). how: its strength in shader words; spread and soft: how blurred it is.
  function polish(m, how, spread, soft) {
    const u = { mir: { value: null }, mirM: { value: new T.Matrix4() }, mirOn: { value: 0 }, mirPx: { value: new T.Vector2() }, wind };
    m.onBeforeCompile = s => { Object.assign(s.uniforms, u); s.vertexShader = 'uniform mat4 mirM; varying vec4 vMir; varying vec3 vOn;\n' + s.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n vOn = (modelMatrix * vec4(transformed, 1.)).xyz; vMir = mirM * vec4(vOn, 1.);');
      s.fragmentShader = 'uniform sampler2D mir; uniform float mirOn, wind; uniform vec2 mirPx; varying vec4 vMir; varying vec3 vOn;\n' + s.fragmentShader.replace('#include <opaque_fragment>', `if (mirOn > 0.) { vec2 q = vMir.xy / vMir.w; ${m.userData.ripple ? 'q += vec2(sin(vOn.x * 9. + wind * 1.4) + sin(vOn.z * 14. - wind * 1.9 + vOn.x * 5.), sin(vOn.x * 7. - wind * 1.1 + vOn.z * 11.)) * .0035;' : ''} vec4 m = vec4(0.); for (int i = 0; i < 9; i++) { float a = float(i) * 2.39996, r = sqrt(float(i) / 9.); m += texture2D(mir, q + vec2(cos(a), sin(a) * 1.7) * r * mirPx * ${spread.toFixed(2)}, ${soft.toFixed(2)}); } m /= 9.;
        float low = pow(1. - max(0., dot(normalize(vViewPosition), normal)), 2.); outgoingLight = mix(outgoingLight, m.rgb / max(m.a, .001), min(1., m.a) * min(.85, ${how}) * mirOn); }
      #include <opaque_fragment>`); };
    m.customProgramCacheKey = () => 'polish' + how + spread + soft + !!m.userData.ripple; return u;
  }
  // Wide wooden floorboards.
  function floor() {
    const Q = 1024, cv = document.createElement('canvas'); cv.width = cv.height = Q; const x = cv.getContext('2d'), r = rnd(808), n = 6, h = Q / n;
    for (let i = 0; i < n; i++) { const off = r() * Q; for (const s of [0, 1]) { const k = .84 + r() * .26, x0 = (off + s * Q * .55) % Q, len = s ? Q * .45 : Q * .55; x.fillStyle = `rgb(${126 * k},${84 * k},${66 * k})`; for (const wr of [0, -Q]) { x.fillRect(x0 + wr, i * h, len, h); x.fillStyle = '#2a1720'; x.fillRect(x0 + wr, i * h, 3, h); x.fillStyle = `rgb(${126 * k},${84 * k},${66 * k})`; } }
      for (let q = 0; q < 26; q++) { x.strokeStyle = `rgba(48,24,26,${.05 + r() * .13})`; x.lineWidth = 1 + r() * 2.5; const y = i * h + r() * h, a = r() * 7; x.beginPath(); x.moveTo(0, y); x.bezierCurveTo(Q * .3, y + a, Q * .6, y - a, Q, y); x.stroke(); }
      x.fillStyle = '#25141d'; x.fillRect(0, i * h, Q, 4); }
    const map = new T.CanvasTexture(cv); map.wrapS = map.wrapT = T.RepeatWrapping; map.repeat.set(8, 8); map.colorSpace = T.SRGBColorSpace; map.anisotropy = 8;
    const o = new T.Mesh(new T.PlaneGeometry(84, 84).rotateX(-Math.PI / 2), new T.MeshStandardMaterial({ map, roughness: .7, envMapIntensity: .5 })); o.rotation.y = .06; o.position.y = FLOOR; o.receiveShadow = true;
    // Polish: a soft picture of the box, mirrored, lies in the boards. It is strongest at a low angle and weak in the gaps between boards.
    o.userData.polish = polish(o.material, 'smoothstep(.02, .10, diffuseColor.g) * (.13 + .95 * low)', 5, 1.5);
    return o;
  }
  // Whichever set has been chosen in Settings: the story figures, or the classic wooden pieces of classic.js.
  // The first figures, brought to the height of the carved ones (their eyes level with grown David's). Only what stands on the base grows, so the base still fits its circle.
  const taller = (g, f, foot = .125) => { if (f === 1) return g; g.updateMatrixWorld(true); const into = new T.Matrix4().copy(g.matrixWorld).invert(), m = new T.Matrix4(), back = new T.Matrix4(), v = new T.Vector3(), wide = Math.pow(f, .55);
    g.traverse(o => { if (!o.isMesh) return; m.multiplyMatrices(into, o.matrixWorld); back.copy(m).invert(); const G = o.geometry = o.geometry.clone(), p = G.attributes.position; for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).applyMatrix4(m); if (v.y > foot) { v.y = foot + (v.y - foot) * f; const w = 1 + (wide - 1) * Math.min(1, (v.y - foot) / .25); v.x *= w; v.z *= w; } v.applyMatrix4(back); p.setXYZ(i, v.x, v.y, v.z); } p.needsUpdate = true; G.computeVertexNormals(); G.computeBoundingSphere(); G.computeBoundingBox(); }); return g; };
  const grown = (name, story, f) => (...a) => taller(story(...a), typeof f === 'function' ? f(...a) : f);
  return { thin, companion: (k, i) => { if (k === 'men' && RobeKit.ready) return RobeKit.man(i); return grown('companion', companion, q => q === 'men' ? 1.22 : 1)(k, i); }, samuel: () => SamuelKit.ready ? samuel() : grown('samuel', samuel, 1.13)(), michal: () => MichalKit.ready ? michal() : grown('michal', michal, 1.15)(), brother: (...a) => RobeKit.ready ? brother(...a) : grown('brother', brother, 1.18)(...a), throne: throne, philistine, goliath: goliath, harp, loaves, gift, armourStand, den, gate, boat, court, terebinth, standard, rug, lambPiece: lambPiece, donkey, ibex, sheep, lamb, lion, bear, board, floor, motes, dustPool, px, FLOOR, pebble, rnd, david: (...a) => KingDavid.piece(...a) || david(...a), guard: (t, army, nth) => (army && (t === 's' || t === 'p' || t === 't') ? null : pawn(t)) || (army && t !== 'g' && t !== 'l' && t !== 'b' ? grown('guard', guard, 1.22) : guard)(t, army, nth), king: king, spear, mesh, mat, glow, ball, S };
})();
