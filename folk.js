// The folk set: painted wooden busts made from Jorge's own carved pawns. Pictures and shapes come from folk-set.js.
// Every bust is a full round head. It turns with its piece, but never so far that the player loses sight of the face.
// The foot below shows the way exactly: guards stand on brass with a point in front, David on walnut and teal.
const Folk = (() => {
  const T = THREE, K = Classic.kit, bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)), W = 4096, H = 2304, CW = 768, CH = 448;
  let data = null, wait = null, M = null; const made = {};
  window.FolkSet = d => { data = d; };
  const load = () => M ? Promise.resolve() : wait ||= new Promise((ok, no) => { const e = document.createElement('script'); e.src = 'folk-set.js'; e.onload = () => { if (!data) return no(); const im = new Image(); im.onload = () => {
    const m = new T.Texture(im); m.flipY = false; m.colorSpace = T.SRGBColorSpace; m.anisotropy = 8; m.needsUpdate = true; M = new T.MeshStandardMaterial({ map: m, color: new T.Color(1.5, 1.46, 1.42), roughness: .72, envMapIntensity: .7 }); data.sheet = ''; ok(); }; im.onerror = no; im.src = data.sheet; }; e.onerror = no; document.head.append(e); }).catch(e => { wait = data = null; throw e; });
  const mesh = (G, m = M) => { const o = new T.Mesh(G, m); o.castShadow = o.receiveShadow = true; return o; };
  function bust(n) { // the head, on a joint at the neck
    const D = data.heads[n], q = data.heads[D.like] || D, G = made[n] ||= (() => { // outlines stacked round an upright axis, closed at the crown (or, under a crown or feathers, just inside the rim)
      const h = new Uint16Array(bytes(q.h).buffer), r = new Uint16Array(bytes(q.r).buffer), N = q.phi.length, L = q.v.length, k = .54 / 640 / 60, P = [], U = [], I = [], c = D.cell % 5, w = D.cell / 5 | 0, uv = (a, b) => U.push((c * CW + 1.5 + a * (CW - 3)) / W, (w * CH + 1.5 + b * (CH - 3)) / H), at = (j, i, m, up) => { const a = q.phi[i] - q.f, s = r[j * N + i] * k * m; P.push(Math.sin(a) * s, (38400 - h[j * N + i]) * k + up, Math.cos(a) * s); };
      for (let j = 0; j < L; j++) for (let i = 0; i < N; i++) { at(j, i, 1, 0); uv(q.u[i], q.v[j]); }
      const e = q.rim ? 6 : 0, V = P.length / 3; for (let i = 0; i < N; i++) { at(e, i, q.rim ? .93 : 1, q.rim ? .012 : 0); q.rim ? uv(.965, .62) : uv(q.u[i], .006); } P.push(0, (38400 - h[e * N]) * k + (q.rim ? .05 : .006), 0); q.rim ? uv(.965, .62) : uv(.62, .006);
      for (let i = 0; i < N - 1; i++) { I.push(V + N, V + i, V + i + 1); for (let j = 0; j < L - 1; j++) { const a = j * N + i, b = a + N; I.push(a, b, a + 1, a + 1, b, b + 1); } }
      const B = P.length / 3; for (let i = 0; i < N; i++) { at(L - 1, i, 1, 0); uv(q.u[i], .99); } P.push(0, (38400 - h[(L - 1) * N]) * k + .035, 0); uv(.62, .99); for (let i = 0; i < N - 1; i++) I.push(B + N, B + i + 1, B + i); // and closed below
      const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals();
      const m = g.attributes.normal; for (let j = 0; j < L; j++) { const a = j * N, b = a + N - 1, x = m.getX(a) + m.getX(b), y = m.getY(a) + m.getY(b), z = m.getZ(a) + m.getZ(b), l = Math.hypot(x, y, z) || 1; m.setXYZ(a, x / l, y / l, z / l); m.setXYZ(b, x / l, y / l, z / l); } return g; })();
    const o = mesh(G.clone()); o.rotation.order = 'YXZ'; o.userData = { bust: true, side: 0, near: n === 's' ? 1.3 : n === 'lion' || n === 'lamb' ? .62 : .34 };
    if (n === 'lamb') for (const s of [-1, 1]) { const g = new T.SphereGeometry(1, 12, 8), u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, ((D.cell % 5) * CW + 420 + u.getX(i) * 60) / W, ((D.cell / 5 | 0) * CH + 330 + u.getY(i) * 40) / H); const e = mesh(g); e.scale.set(.098, .026, .045); e.position.set(s * .155, .345, -.01); e.rotation.set(.25, s * .35, s * -.22); o.add(e); }
    return o;
  }
  function drum(n) { // the painted foot and its two dark rings, turned on a lathe
    const G = made['drum' + n] ||= (() => {
      const P = [], U = [], I = [], S = 40, row = (k, r, y, v) => { for (let i = 0; i <= S; i++) { const a = i / S * 6.28319 - Math.PI / 2, f = (i / S * 2) % 2, w = f > 1 ? 2 - f : f; P.push(Math.sin(a) * r, y, Math.cos(a) * r); U.push((k * 256 + 5 + w * 246) / W, (1792 + 6 + v * 500) / H); } }, k = data.drums[n], q = data.drums.ring;
      const runs = [[[0, 0, .3], [.196, 0, .22]], [[.196, 0, 1], [.202, .02, .97], [.202, .345, .06], [.19, .368, .01]], [[.19, .368, .02], [.12, .37, 0]]].map(a => a.map(b => [k, ...b])), tor = (y, r, b) => Array.from({ length: 9 }, (_, i) => { const a = i / 8 * Math.PI - Math.PI / 2; return [q, r + Math.cos(a) * b, y + Math.sin(a) * b * .92, .92 - i / 8 * .84]; });
      runs.push(tor(.405, .128, .042), tor(.472, .112, .04), [[q, .112, .508, .1], [q, 0, .512, .02]]);
      for (const t of runs) { const n0 = P.length / 3; t.forEach(a => row(...a)); for (let j = 0; j < t.length - 1; j++) for (let i = 0; i < S; i++) { const a = n0 + j * (S + 1) + i, b = a + S + 1; I.push(a, a + 1, b, a + 1, b + 1, b); } }
      const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals(); return g; })();
    return mesh(G.clone());
  }
  const foot = (parts, h) => { const g = K.join(parts); g.scale.set(1, h, 1); return g; }, pose = (o, x, y, z, s = 1, r = [0, 0, 0]) => { o.position.set(x, y, z); o.scale.setScalar(s); o.rotation.set(...r); return o; };
  const cut = n => { const q = made['cut' + n] ||= Carved.figure(data.cast[n], data.tones[n]).children[0]; const o = new T.Mesh(q.geometry.clone(), q.material); o.castShadow = o.receiveShadow = true; return o; };
  // S: size of the piece. base: what it stands on and how thick that is.
  function piece(who, paint, base, S = 1.36, add = []) {
    const g = new T.Group(), b = new T.Group(), [B, h, y, k = 1] = base; const f = foot(B, h); f.scale.multiplyScalar(1); f.scale.x = f.scale.z = k; g.add(f); const d = drum(paint); b.add(d); const o = who === 'donkey' ? pose(cut('donkeybust'), .02, .49, 0, .82, [0, -.0, 0]) : bust(who); o.position.y = .488; if (who !== 'donkey') o.rotation.x = -.12; else o.rotation.y = Math.PI / 2; b.add(o, ...add); b.position.y = y; b.scale.setScalar(S); g.add(b); return g;
  }
  const brass = k => [K.stand(.42), .55, .1, k], bare = r => [K.board(r), .7, .068];
  const me = {
    david(withSpear, how = '') { const add = []; if (withSpear) add.push(pose(cut('bigspear'), .275, 0, .02, .74)); if (how === 'sword') add.push(pose(cut('bigsword'), -.29, .22, .06, .7, [0, 0, .16]), ...K.join([K.rod([-.15, .31, .04], [-.31, .31, .06], .03, .03, 'brass'), K.orb(.05, 'brass', -.31, .31, .06)]).children);
      if (how === 'armour') add.push(...K.join([[.05, .216], [.13, .218], [.21, .22], [.29, .219]].map(([y, r]) => K.turned([[[r - .02, y], [r + .012, y + .012], [r + .014, y + .05], [r - .012, y + .075]]], 'brass')).concat([K.turned([[[.13, .37], [.19, .385], [.2, .43], [.13, .45]]], 'brass')])).children); return piece('david', 'teal', [K.plinth(), .55, .115], 1.4, add); },
    guard: (t, army) => t === 'g' ? me.goliath() : t === 'l' ? piece('lion', 'coal', brass(1.12), 1.4) : t === 'b' ? piece('bear', 'bear', brass(1.12), 1.4) : piece(army ? 'p' + t : t, { s: 'red', p: 'gold', t: 'violet', a: 'bow' }[t], brass(1.08)),
    goliath: () => piece('goliath', 'navy', [K.stand(.44), .8, .15, 1.45], 2.15),
    companion: (w, i) => w === 'men' ? piece(['man', 'man2', 'man1'][i % 3], 'teal', bare(.38), 1.3) : w === 'donkey' ? piece('donkey', 'brown', bare(.38), 1.3) : me.lambPiece(), lambPiece: () => piece('lamb', 'cream', bare(.36), 1.2),
    samuel: () => piece('samuel', 'cream', bare(.4), 1.46), michal: () => piece('woman', 'rose', bare(.4), 1.36), brother: i => piece(['man2', 'man', 'man1'][i % 3], 'brown', bare(.36), [1.36, 1.26, 1.3][i % 3]),
    throne() { const g = K.join([K.put(new T.BoxGeometry(1.12, .12, 1.06), '#6e3a20', 0, .06, 0), K.put(new T.BoxGeometry(.9, .1, .86), '#8a2f4a', 0, .17, 0), K.put(new T.BoxGeometry(1.02, 1.5, .1), '#7a4526', 0, .86, -.45), ...[-1, 1].map(s => K.orb(.075, 'brass', s * .46, 1.66, -.45))]), p = piece('saul', 'navy', bare(.3), 1.62); p.children[0].visible = false; p.position.set(0, .16, .02); g.add(p); return g; },
    king() { // Saul's piece laid down to sleep on his rug, with his spear and his jug by his head
      const g = K.join([K.put(new T.BoxGeometry(1.0, .07, 1.75), '#8a2f4a', 0, .035, .05), K.put(new T.BoxGeometry(.88, .05, 1.63), '#e3bd7c', 0, .06, .05), K.rod([-.32, .15, -.62], [.32, .15, -.62], .12, .12, '#c94a5c'), K.jug(-.84, -.42)]), b = new T.Group(), o = bust('saul'); o.userData.bust = false; o.position.y = .488; b.add(drum('navy'), o); b.position.set(0, .5, .84); b.scale.setScalar(1.5); b.rotation.x = -Math.PI / 2 + .06; g.add(b, pose(cut('bigspear'), .66, 0, -.55, .98));
      const light = new T.PointLight('#ffc766', 7, 4, 1.6); light.position.y = 1.5; g.add(light); g.userData = { light }; return g; },
  };
  // Head and foot are one piece of wood: they are joined at the neck and only ever turn together.
  for (const k of Object.keys(me)) { const turned = Classic[k]; Classic[k] = (...a) => Classic.folk && M ? me[k](...a) : turned(...a); }
  return { load, get ready() { return !!M; } };
})();
