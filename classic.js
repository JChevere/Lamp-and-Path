// The classic set: turned wooden pawns and toy-box animals, painted by dipping, so that bare wood shows at the foot.
// It can be chosen in Settings in place of the story figures. pieces.js asks for these whenever Classic.on is true.
// David's side stands on bare wood. Guards stand on brass, with a brass point that shows which way they look.
const Classic = (() => {
  const T = THREE, me = { on: false }, BARE = '#d8ab72', BRASS = 'brass';
  const rnd = s => () => ((s = Math.imul(s ^ s >>> 15, 2246822519) + 0x9e3779b9 | 0) >>> 0) / 4294967296;
  let woodM, brassM;
  const wood = () => woodM ||= (() => { // long grain with a few dark pores under a coat of paint
    const W = 512, cv = document.createElement('canvas'), q = rnd(77); cv.width = cv.height = W; const x = cv.getContext('2d'); x.fillStyle = '#ececec'; x.fillRect(0, 0, W, W);
    for (let i = 0; i < 260; i++) { const a = q() * W, b = (q() - .5) * 16, d = q() > .5; x.strokeStyle = d ? `rgba(255,255,255,${.06 + q() * .2})` : `rgba(70,45,30,${.04 + q() * .11})`; x.lineWidth = .8 + q() * 3.4; x.beginPath(); for (const o of [-W, 0, W]) { x.moveTo(a + o, 0); x.bezierCurveTo(a + b + o, W * .33, a - b + o, W * .66, a + o, W); } x.stroke(); }
    for (let i = 0; i < 90; i++) { const a = q() * W, y = q() * W, l = 14 + q() * 70; x.strokeStyle = `rgba(48,26,18,${.16 + q() * .26})`; x.lineWidth = .7 + q() * 1.1; x.beginPath(); x.moveTo(a, y); x.lineTo(a + (q() - .5) * 3, y + l); x.stroke(); }
    const map = new T.CanvasTexture(cv); map.wrapS = map.wrapT = T.RepeatWrapping; map.colorSpace = T.SRGBColorSpace; map.anisotropy = 8;
    return new T.MeshStandardMaterial({ map, bumpMap: map, bumpScale: .9, vertexColors: true, roughness: .4, envMapIntensity: .95, side: T.DoubleSide });
  })();
  const brass = () => brassM ||= new T.MeshStandardMaterial({ vertexColors: true, metalness: .82, roughness: .24, envMapIntensity: 1.25, side: T.DoubleSide });

  // A part is a shape in one colour. Parts are joined by material, so a whole piece costs only two draws.
  const M = new T.Matrix4(), E = new T.Euler(), Qn = new T.Quaternion();
  const put = (g, c, x = 0, y = 0, z = 0, { r = [0, 0, 0], s = [1, 1, 1] } = {}) => { g.applyMatrix4(M.compose(new T.Vector3(x, y, z), Qn.setFromEuler(E.set(...r)), new T.Vector3(...(s.length ? s : [s, s, s])))); return { g, c }; };
  const orb = (r, c, x, y, z, o) => put(new T.SphereGeometry(r, r < .09 ? 14 : 26, r < .09 ? 10 : 18), c, x, y, z, o);
  // Turned on a lathe. pts: [radius, height] from the foot up; a run given as one array is smooth, and an edge falls between two runs.
  const turned = (runs, c, x, y, z, o) => runs.map(p => put(new T.LatheGeometry(p.map(([a, b]) => new T.Vector2(a, b)), 40), c, x, y, z, o));
  const smooth = (pts, n = 26) => new T.CatmullRomCurve3(pts.map(([a, b]) => new T.Vector3(a, b, 0)), false, 'centripetal').getPoints(n).map(p => [Math.max(0, p.x), p.y]);
  const rod = (a, b, r0, r1, c) => { const A = new T.Vector3(...a), D = new T.Vector3(...b).sub(A), g = new T.CylinderGeometry(r1, r0, D.length(), 14); g.applyQuaternion(new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 1, 0), D.clone().normalize())); D.multiplyScalar(.5).add(A); g.translate(D.x, D.y, D.z); return { g, c }; };
  function join(parts, scale = 1) {
    const out = new T.Group(); parts = parts.flat(9);
    for (const metal of [false, true]) {
      const list = parts.filter(p => (p.c === BRASS) === metal); if (!list.length) continue; const P = [], N = [], U = [], C = [], I = []; let n = 0;
      for (const { g, c, dip } of list) { const p = g.attributes.position, k = new T.Color(metal ? '#e2b45e' : c), bare = new T.Color(BARE); for (let i = 0; i < p.count; i++) { const q = dip !== undefined && p.getY(i) < dip ? bare : k; C.push(q.r, q.g, q.b); } P.push(...p.array); N.push(...g.attributes.normal.array); U.push(...g.attributes.uv.array); for (const i of g.index ? g.index.array : p.array.slice(0, p.count).map((_, i) => i)) I.push(i + n); n += p.count; g.dispose(); }
      const G = new T.BufferGeometry(); G.setAttribute('position', new T.Float32BufferAttribute(P, 3)); G.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); G.setAttribute('uv', new T.Float32BufferAttribute(U, 2)); G.setAttribute('color', new T.Float32BufferAttribute(C, 3)); G.setIndex(I);
      const o = new T.Mesh(G, metal ? brass() : wood()); o.castShadow = o.receiveShadow = true; o.scale.setScalar(scale); out.add(o);
    }
    return out;
  }

  // ---------- feet ----------
  const foot = (c, r = .4, seed = 3) => { // bare wood below, paint above, meeting in the uneven line that dipping leaves
    const q = rnd(seed), g = new T.LatheGeometry([[r + .005, .15], [r + .003, .222], [r - .034, .25]].map(a => new T.Vector2(...a)), 44), p = g.attributes.position; let w = 0; for (let i = 0; i <= 44; i++) { w = i === 44 ? 0 : w * .5 + (q() - .5) * .042; p.setY(i * 3, .15 + w); } p.setY(44 * 3, p.getY(0));
    return [turned([[[0, 0], [r - .02, 0]], [[r - .02, 0], [r, .02], [r, .19]]], BARE), { g, c }];
  };
  const stand = (r = .42) => { // brass, with a groove, and the point in front
    const s = new T.Shape(); s.moveTo(-.16, r - .06); s.lineTo(.16, r - .06); s.lineTo(0, r + .17); s.closePath(); const g = new T.ExtrudeGeometry(s, { depth: .05, bevelEnabled: true, bevelSize: .015, bevelThickness: .015, bevelSegments: 2 }); g.rotateX(Math.PI / 2); g.translate(0, .075, 0);
    return [turned([[[0, 0], [r, 0]], [[r, 0], [r + .015, .02], [r + .015, .05], [r, .07]], [[r - .03, .07], [r - .03, .13]], [[r, .13], [r + .012, .15], [r + .012, .175], [r - .01, .195]], [[r - .01, .195], [0, .195]]], BRASS), { g, c: BRASS }];
  };
  const collar = (y, r, h = .05) => turned([smooth([[r - .02, y], [r + .022, y + h * .5], [r - .02, y + h]], 8)], BRASS);
  const crown = (y, r) => [turned([[[r, y], [r + .02, y + .1]]], BRASS), ...Array.from({ length: 7 }, (_, i) => { const a = i / 7 * 6.2832; return [put(new T.ConeGeometry(.05, .13, 10), BRASS, Math.sin(a) * (r + .012), y + .14, Math.cos(a) * (r + .012)), orb(.024, BRASS, Math.sin(a) * (r + .012), y + .215, Math.cos(a) * (r + .012))]; })];
  const spear = (x, z, h = 1.5, r = .02) => [rod([x, 0, z], [x, h, z], r, r, BRASS), put(new T.ConeGeometry(r * 3, r * 11, 12), BRASS, x, h + r * 5, z)];
  const sword = (x, y, z, l, r) => { const g = new T.BoxGeometry(.075, l, .022), t = new T.ConeGeometry(.053, .13, 4).rotateY(.785).scale(1, 1, .3); return [put(g, BRASS, 0, l / 2, 0), put(t, BRASS, 0, l + .06, 0), put(new T.BoxGeometry(.24, .04, .05), BRASS, 0, 0, 0), rod([0, -.15, 0], [0, 0, 0], .024, .024, BRASS), orb(.037, BRASS, 0, -.17, 0)].map(p => put(p.g, p.c, x, y, z, { r })); };

  // ---------- people ----------
  // The plain pawn: a cone, a slim neck and a ball.
  const pawn = (c, { r = .4, tall = 1, ball = .255, seed } = {}) => { const h = y => .22 + (y - .22) * tall; return [foot(c, r, seed), turned([smooth([[r - .028, .235], [r - .075, .36], [r - .145, h(.52)], [r - .205, h(.68)], [r - .222, h(.79)], [r - .2, h(.86)]])], c), orb(ball, c, 0, h(.84) + ball * .8, 0)]; };
  // The horn of oil hangs on his front from a brass band.
  const horn = () => { const c = new T.CatmullRomCurve3([[-.17, .5, .24], [-.06, .43, .33], [.07, .47, .325], [.16, .6, .24]].map(a => new T.Vector3(...a))), P = c.getPoints(9); return [P.slice(1).map((b, i) => rod(P[i].toArray(), b.toArray(), .022 + i * .0062, .022 + (i + 1) * .0062, BRASS)), P.slice(1, -1).map((b, i) => orb(.028 + i * .0062, BRASS, b.x, b.y, b.z)), orb(.024, BRASS, -.17, .5, .24)]; };
  const worn = (x, y, l, lean) => sword(0, 0, 0, l, [0, Math.PI / 2, 0]).map(p => put(p.g, p.c, x, y, 0, { r: [0, 0, lean] })); // a sword flat against the pawn's side
  // David's own stand: polished walnut turned in two steps, with a brass band, a ring of brass beads and a teal inlay.
  const plinth = () => { const w = '#6e3a20', n = 16; return [
    turned([[[0, 0], [.425, 0]], smooth([[.425, 0], [.446, .018], [.446, .05], [.425, .07]], 10)], w), turned([smooth([[.415, .068], [.43, .08], [.415, .092]], 8)], BRASS),
    turned([smooth([[.41, .09], [.372, .108], [.362, .14], [.378, .165]], 14), smooth([[.378, .165], [.404, .176], [.404, .2], [.386, .214]], 10), [[.386, .214], [0, .214]]], w), turned([[[.386, .2145], [.383, .222], [.374, .222], [.371, .2145]]], BRASS), turned([[[.371, .2155], [.3, .2155]]], '#1fb0a4'),
    Array.from({ length: n }, (_, i) => { const a = (i + .5) / n * 6.2832; return orb(.0215, BRASS, Math.sin(a) * .374, .13, Math.cos(a) * .374); })]; };
  function david(withSpear, how = '') {
    const c = '#138f86', clad = how === 'armour' || how === 'captain';
    const man = [pawn(c, { r: .41, seed: 5 }), withSpear ? [spear(.43, .02), collar(.7, .205, .06), rod([.18, .73, 0], [.43, .73, .02], .02, .02, BRASS), orb(.036, BRASS, .43, .73, .02)] : [], clad ? [collar(.72, .2, .09), collar(.3, .355, .06)] : [], how === 'armour' ? turned([smooth([[.285, 1.06], [.275, 1.16], [.2, 1.3], [.06, 1.37], [0, 1.38]], 16)], BRASS) : [], how === 'captain' ? worn(.36, .4, .5, .36) : [], how === 'sword' ? [collar(.7, .205, .06), rod([.18, .73, 0], [.4, .73, 0], .022, .022, BRASS), sword(.4, .84, 0, .95, [0, 0, -.12])] : []];
    return join([plinth(), man.flat(9).map(p => put(p.g, p.c, 0, .213, 0, { s: .86 }))], how === 'young' || how === 'sword' ? 1.06 : 1.14);
  }
  const men = i => join(pawn(['#3f86c2', '#5a9bd0', '#2f6fa8'][i % 3], { seed: 11 + i }), 1.02);
  const samuel = () => join([pawn('#efe6d2', { r: .41, tall: 1.12, seed: 21 }), horn(), collar(.8, .2, .05)], 1.12);
  const michal = () => join([pawn('#c9406b', { r: .43, seed: 23 }), collar(.8, .2, .05)], 1.06);
  const brother = i => join(pawn(['#c96a35', '#5c8a4a', '#4a7fa8'][i % 3], { tall: [1.12, 1, 1.05][i % 3], seed: 31 + i }), 1);
  const kingParts = () => [pawn('#6d3b98', { r: .42, tall: 1.16, seed: 41 }), collar(.86, .2, .06), crown(1.27, .215)];
  const throne = () => join([put(new T.BoxGeometry(1.06, .12, 1.0), '#7a4526', 0, .06, 0), put(new T.BoxGeometry(.98, 1.3, .13), '#8f5530', 0, .77, -.42), orb(.085, BRASS, -.42, 1.47, -.42), orb(.085, BRASS, .42, 1.47, -.42), kingParts().flat(9).map(p => put(p.g, p.c, 0, .12, .06)), spear(.56, .3, 1.35)], 1.06);
  function king() { // the king's pawn laid down to sleep, his spear and his jug by his head
    const g = join([put(new T.BoxGeometry(.98, .07, 1.7), '#8a2f4a', 0, .035, .05), put(new T.BoxGeometry(.86, .05, 1.58), '#e3bd7c', 0, .06, .05), rod([-.3, .13, -.6], [.3, .13, -.6], .1, .1, '#c94a5c'), kingParts().flat(9).map(p => put(p.g, p.c, 0, .43, .76, { r: [-Math.PI / 2 + .1, 0, 0] })), spear(.6, -.55, 1.35), turned([smooth([[0, 0], [.1, .02], [.15, .13], [.1, .25], [.06, .3], [.085, .36]], 20)], '#c9653a', -.66, 0, -.5)]);
    const light = new T.PointLight('#ffc766', 7, 4, 1.6); light.position.y = 1.5; g.add(light); g.userData = { light }; return g;
  }

  // Guards: a round bulb and a slim stem on brass. The colour says what each does, and so does the shape of the top.
  const bulb = (c, top) => [stand(), turned([smooth([[.37, .195], [.4, .3], [.37, .43], [.26, .56], [.155, .68], [.115, .82], [.105, .95]], 34)], c), top];
  const KIND = {
    s: () => bulb('#b3202e', [orb(.2, '#b3202e', 0, 1.1, 0), collar(.9, .115)]), // stands: a plain ball
    p: () => bulb('#e08e1b', [turned([smooth([[.105, .94], [.2, 1.02], [.105, 1.1], [.16, 1.19], [.17, 1.26], [.1, 1.36], [0, 1.39]], 40)], '#e08e1b')]), // walks: two beads
    t: () => bulb('#6a3fb5', [turned([smooth([[.105, .93], [.13, .98], [.29, 1.05], [.3, 1.1], [.14, 1.17], [.07, 1.25], [0, 1.28]], 36)], '#6a3fb5'), collar(.9, .115)]), // turns: a spinning top
    a: () => bulb('#1f7a4a', [turned([smooth([[.105, .93], [.2, 1.02], [.185, 1.12], [.09, 1.32], [.03, 1.5], [0, 1.52]], 36)], '#1f7a4a'), collar(.9, .115)]), // shoots far: an arrow's point
  };
  const goliath = () => join([stand(.44), turned([smooth([[.4, .195], [.43, .34], [.4, .56], [.29, .78], [.225, 1.0], [.2, 1.2]], 40)], '#5a1a24'), collar(.62, .37, .07), collar(1.18, .205, .09), orb(.29, '#5a1a24', 0, 1.47, 0), turned([smooth([[.312, 1.52], [.3, 1.63], [.2, 1.77], [.07, 1.84], [.05, 1.92], [0, 1.95]], 24)], BRASS), spear(.52, .0, 2.0, .034), rod([.3, .655, 0], [.52, .655, 0], .03, .03, BRASS), orb(.055, BRASS, .52, .655, 0)], 1.55);

  // ---------- animals: a rounded block, four pegs and a ball ----------
  const body = (r, l, c, x, y, z, o = {}) => put(new T.CapsuleGeometry(r, l, 10, 26), c, x, y, z, { ...o, r: [Math.PI / 2 + (o.tilt || 0), 0, 0] });
  const pegs = (c, x, z0, z1, h, r, y0) => [[-x, z0], [x, z0], [-x, z1], [x, z1]].map(([a, b]) => turned([smooth([[0, 0], [r, .005], [r, h * .5], [r * 1.05, h], [r * .5, h + .1], [0, h + .12]], 26)], c, a, y0, b).map(p => ({ ...p, dip: y0 + h * .36 })));
  const board = r => turned([[[0, 0], [r - .012, 0]], [[r - .012, 0], [r, .014], [r, .085], [r - .015, .1]], [[r - .015, .1], [0, .1]]], BARE);
  function lamb(i) {
    const c = '#f3ead6', dk = '#5a4336', rib = ['#c8344a', '#2f86ad', '#e08e1b'][i % 3];
    return join([board(.37), pegs(c, .11, -.14, .14, .24, .05, .09), orb(.235, c, 0, .47, -.02, { s: [.92, .88, 1.16] }), orb(.135, dk, 0, .66, .27, { s: [.88, 1, 1.12] }), orb(.115, c, 0, .77, .2), [-1, 1].map(s => orb(.07, dk, s * .145, .69, .21, { s: [1.15, .5, .6], r: [0, 0, s * -.4] })), orb(.06, c, 0, .5, -.31), put(new T.TorusGeometry(.125, .03, 12, 30), rib, 0, .55, .185, { r: [.75, 0, 0] })], 1.05);
  }
  function donkey() {
    const c = '#8d7a70', dk = '#4c3b36';
    return join([board(.42), pegs(c, .13, -.24, .22, .34, .055, .09), body(.2, .32, c, 0, .57, -.02), rod([0, .62, .2], [0, .98, .4], .135, .1, c), body(.105, .16, c, 0, 1.0, .5, { tilt: .55 }), orb(.1, '#e6dccd', 0, .93, .61), [-1, 1].map(s => orb(.05, c, s * .085, 1.23, .38, { s: [.8, 3.1, .55], r: [-.15, 0, s * -.2] })), body(.035, .3, dk, 0, .93, .24, { tilt: -.98 }), rod([0, .66, -.36], [0, .38, -.45], .02, .02, dk), orb(.045, dk, 0, .36, -.455, { s: [1, 1.5, 1] }), [-1, 1].map(s => put(new T.CylinderGeometry(.13, .13, .13, 26), '#c8344a', s * .245, .58, -.04, { r: [0, 0, Math.PI / 2] })), [-1, 1].map(s => orb(.04, BRASS, s * .31, .58, -.04, { s: [.5, 1, 1] })), put(new T.CylinderGeometry(.216, .216, .26, 30, 1, true), '#e0a63f', 0, .575, -.04, { r: [Math.PI / 2, 0, 0] })], 1.08);
  }
  const mane = (c, y, z) => [put(new T.TorusGeometry(.2, .115, 16, 12), c, 0, y, z, { s: [1, 1.04, .95] }), Array.from({ length: 11 }, (_, i) => { const a = i / 11 * 6.2832; return orb(.082, c, Math.sin(a) * .295, y + Math.cos(a) * .3, z - .02); })];
  function lion() { // the round mane says it all
    const c = '#e0a045', m = '#a3501f', dk = '#4a2414';
    return join([stand(), pegs(c, .15, -.24, .2, .3, .075, .19), body(.205, .32, c, 0, .62, -.06), mane(m, .84, .3), orb(.205, c, 0, .84, .36), orb(.1, '#f3d9a6', 0, .785, .53, { s: [1.2, .8, .8] }), orb(.043, dk, 0, .835, .6, { s: [1.3, .8, .8] }), [-1, 1].map(s => [orb(.026, dk, s * .085, .905, .535), orb(.062, c, s * .185, 1.06, .33)]), rod([0, .68, -.4], [0, .93, -.55], .032, .026, c), orb(.075, m, 0, .98, -.57, { s: [1, 1.3, 1] })], 1.14);
  }
  function bear() { // broad, low and brown, with round ears
    const c = '#7a4a2c', lt = '#c99b6b', dk = '#2c1a14';
    return join([stand(), pegs(c, .15, -.2, .2, .24, .1, .19), body(.265, .26, c, 0, .66, -.06, { s: [1.05, 1, 1] }), orb(.18, c, 0, .84, .08), orb(.225, c, 0, .86, .36), orb(.115, lt, 0, .79, .54, { s: [1.05, .85, 1] }), orb(.045, dk, 0, .835, .64, { s: [1.3, .85, .8] }), [-1, 1].map(s => [orb(.027, dk, s * .09, .925, .555), orb(.08, c, s * .17, 1.06, .32, { s: [1, 1, .6] }), orb(.045, lt, s * .172, 1.062, .36, { s: [1, 1, .5] })]), orb(.06, c, 0, .7, -.47)], 1.14);
  }
  const guard = t => t === 'g' ? goliath() : t === 'l' ? lion() : t === 'b' ? bear() : join(KIND[t](), 1.12);
  const companion = (what, i) => what === 'men' ? men(i) : what === 'donkey' ? donkey() : lamb(i);
  const jug = (x, z) => turned([smooth([[0, 0], [.1, .02], [.15, .13], [.1, .25], [.06, .3], [.085, .36]], 20)], '#c9653a', x, 0, z);
  me.kit = { join, put, rod, orb, turned, plinth, stand, board, jug };
  return Object.assign(me, { david, guard, goliath, companion, lambPiece: lamb, samuel, michal, brother, throne, king });
})();
