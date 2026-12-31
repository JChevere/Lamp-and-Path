// Drawing, input, sound and menus. The rules live in engine.js and the levels in levels.js.
{
  const $ = id => document.getElementById(id), T = THREE;
  const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
  const LAMP = '<svg class="l" viewBox="0 0 26 20" aria-hidden="true"><path d="M2 11h15l6-2.500c1 0 1.500 1 .8 1.700C21 13 19 18 12 18 6 18 2 15 2 11z"/><path class="f" d="M23 7.500c-2-1.500-1.500-4 .3-6.500 1.500 2.500 2.200 5-.3 6.500z"/></svg>';

  // ---------- saved lamps ----------
  let save = { lamps: {}, last: 10, sound: true, music: true };
  try { save = { ...save, ...JSON.parse(localStorage.getItem('lamp-and-path') || '{}') }; } catch {}
  // The order of play and each level's number in its chapter.
  const ORDER = CHAPTERS.flatMap(c => c.levels), numOf = i => { const c = CHAPTERS.findIndex(c => c.levels.includes(i)); return `Box ${c + 1}, level ${CHAPTERS[c].levels.indexOf(i) + 1}`; }, after = i => ORDER[ORDER.indexOf(i) + 1], beast = t => t === 'l' || t === 'b';
  delete save.set;
  const keep = () => { try { localStorage.setItem('lamp-and-path', JSON.stringify(save)); } catch {} };

  // ---------- sound: wooden pieces on a board, with David's harp kept for cards and wins ----------
  let ac, out, wood;
  // The song plays quietly under the game and starts over when it ends. music.mp3 is already set to a low level, because iPhones ignore volume set from a page.
  const song = new Audio(); song.loop = true; song.preload = 'none'; song.volume = 1; let touched = false, dim = 0;
  try { if (navigator.audioSession) navigator.audioSession.type = 'ambient'; } catch {} // follow the phone's silent switch
  const music = () => { if (touched && save.music && !document.hidden) { if (!song.src) song.src = 'music.mp3'; if (song.paused) song.play().catch(() => {}); } else song.pause(); };
  const hush = s => { clearTimeout(dim); song.volume = .3; dim = setTimeout(() => { song.volume = 1; }, s * 1000); }; // step back while a chime plays
  document.addEventListener('visibilitychange', music);
  const wake = () => { if (!ac) { try { ac = new AudioContext(); out = ac.createGain(); out.gain.value = .5; const lim = ac.createDynamicsCompressor(); lim.threshold.value = -8; lim.ratio.value = 6; lim.attack.value = .002; lim.release.value = .12; out.connect(lim).connect(ac.destination); wood = Sound(ac, out); } catch {} } ac?.resume?.(); if (!touched) { touched = true; music(); } };
  addEventListener('click', () => wake(), { capture: true });
  const note = (f, at = 0, v = .3, len = 1.5) => {
    if (!ac || !save.sound) return;
    [[1, 'triangle', v], [2, 'sine', v * .35], [3, 'sine', v * .12]].forEach(([m, type, a]) => {
      const o = ac.createOscillator(), g = ac.createGain(), t = ac.currentTime + at;
      o.type = type; o.frequency.value = f * m; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(a, t + .006); g.gain.exponentialRampToValueAtTime(.0008, t + len / m);
      o.connect(g).connect(out); o.start(t); o.stop(t + len);
    });
  };
  const piece = (name, wait, o, v) => { if (wood && ac.state !== 'closed' && save.sound) { const q = o.position.clone().project(cam); wood[name](wait / 1000, q.x * .6, v); } }; // heard from where the piece stands
  const sfx = {
    sleep: () => [3, 0].forEach((n, i) => note(165 * 2 ** (n / 12), .42 + i * .16, .1, 1.3)),
    stone: () => { note(1250, .2, .22, .09); note(900, .27, .16, .08); },
    seen: () => { note(82, 0, .7, 1); note(87, .05, .5, 1); },
    item: () => { note(880, .06, .34); note(1320, .16, .34); note(1760, .26, .22); },
    won: () => { hush(3.2); [0, 7, 12, 15, 19, 24].forEach((n, i) => note(220 * 2 ** (n / 12), i * .11, .28, 2.4)); },
  };

  // ---------- stage ----------
  let R;
  try { R = new T.WebGLRenderer({ canvas: $('view'), antialias: true, alpha: true }); }
  catch { $('wait').innerHTML = '<p></p>'; $('wait').firstChild.textContent = 'This game needs 3D graphics (WebGL), which this browser has turned off.'; throw new Error('no webgl'); }
  R.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
  const lens = Lens(R), light = Light(R); R.shadowMap.enabled = true; R.shadowMap.type = T.PCFShadowMap;
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(24, 1, 1, 120);
  const air = new T.HemisphereLight('#b9a8ff', '#6d3f55', .95); scene.add(air);
  { // a soft window for the polished stone and brass to reflect
    const room = new T.Scene(), pane = (c, x, y, z, w, h) => { const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: c, side: T.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); room.add(m); };
    room.background = new T.Color('#3a2a55'); pane(new T.Color(3, 2.8, 3.6), -5, 6, 3, 4, 4); pane(new T.Color(2.4, 1.4, .9), 6, 3, 2, 2, 5);
    const pm = new T.PMREMGenerator(R); scene.environment = pm.fromScene(room, .05).texture; pm.dispose();
  }
  const moon = new T.DirectionalLight('#e6e0ff', 2.3); moon.position.set(-8, 15, 5); moon.castShadow = true;
  moon.shadow.mapSize.set(2048, 2048); Object.assign(moon.shadow.camera, { left: -11, right: 11, top: 11, bottom: -11, near: 1, far: 40 }); moon.shadow.bias = -.0008; moon.shadow.normalBias = .03; moon.shadow.radius = 5;
  scene.add(moon);
  // Fill: warm and low from the front, so that faces are never black. Rim: cool and strong from behind, so that every piece has a bright edge.
  const fill = new T.DirectionalLight('#ffb48c', .5), rim = new T.DirectionalLight('#7fa8ff', 1.7); fill.position.set(7, 4, 10); rim.position.set(6, 2.4, -12); scene.add(fill, rim);
  const MOOD = { desert: ['#e6e0ff', '#ffb27a', '#ff9d6b', 1.25], mountain: ['#dfe4ff', '#e0a6c8', '#7fb4ff', 2.1], grass: ['#e8ecff', '#ffc78f', '#78c8ff', 1.7], camp: ['#e6dcff', '#ffa874', '#9a8cff', 1.9],
    hills: ['#fff1d8', '#ffdca8', '#a9d4ff', .9, 2.35, .82, '#cfe2ff'], barley: ['#ffeccc', '#ffc98c', '#ffd9a0', 1, 2.2, .78, '#e6dcf0'], village: ['#dfe0ff', '#ffb27a', '#8fa8ff', 1.8], palace: ['#ffe2c8', '#ff9c6a', '#b08cff', 1.6, 1.7, .85, '#c9a8d8'], elah: ['#fff0d4', '#ffd0a0', '#b9d4ff', 1.1, 2.15, .82, '#d9daf2'], coast: ['#fff4e0', '#ffd4a8', '#9fdcff', 1, 2.15, .82, '#cfe6f5'], wadi: ['#ffe6d6', '#ffb08c', '#9a8cff', 1.9, 1.9, .9, '#bfa8ff'], dusk: ['#ffe0c4', '#ffb088', '#ff9a78', 1.5, 1.8, .9, '#b0a4ff'] }; // moon, fill, rim and its strength
  scene.fog = new T.Fog('#2a1c48', 30, 90); // distance falls away into violet; frame() keeps the board itself clear
  const planks = Pieces.floor(); scene.add(planks);

  const ANGLES = [[-.3, .9, 'front'], [-.78, .8, 'left'], [.7, .8, 'right'], [0, 1.48, 'above']]; // turn, tilt, name
  let stage, L, li = 0, s, trail = [], acts = [], me, men = [], flock = [], marks, tweens = [], hintAct = null, busyCard = 0, pick = -1, mode = 'title', crowned = null, now = null, goal = null;
  const view = { i: 0, zoom: 1, yaw: 0, tilt: 0, x: 0, z: 0, free: false }, clamp = (a, lo, hi) => Math.max(lo, Math.min(hi, a));

  // Everything that moves is a tween towards a place already decided by the rules,
  // so a new step never waits: it finishes the old movement at once and starts its own.
  const tween = (dur, delay, fn, end) => { if (calm) { fn(1); end?.(); return; } tweens.push({ t0: performance.now() + delay, dur, fn, end }); };
  const flush = () => { const a = tweens; tweens = []; a.forEach(t => { t.fn(1); t.end?.(); }); };
  const ease = k => 1 - (1 - k) ** 3;
  const slide = (o, to, dur, delay, hop = 0) => { let from; tween(dur, delay, k => { from ||= o.position.clone(); const e = ease(k); o.position.lerpVectors(from, to, e); o.position.y = to.y * e + from.y * (1 - e) + Math.sin(Math.PI * e) * hop; }); };
  // a ladder: over to its foot, straight up (or down), and over the edge
  const climb = (o, to, dur, delay) => { let from; tween(dur, delay, k => { from ||= o.position.clone(); const up = to.y > from.y, a = up ? .36 : .64, t = k < .22 ? k / .22 * a : k < .8 ? a : a + (k - .8) / .2 * (1 - a), v = Math.min(1, Math.max(0, (k - .2) / .62)); o.position.lerpVectors(from, to, t); o.position.y = from.y + (to.y - from.y) * v + Math.abs(Math.sin(v * Math.PI * 3)) * .03; }); };
  const facing = d => Math.PI - d * Math.PI / 2;
  const turn = (o, d, dur, delay) => { let a, b; tween(dur, delay, k => { if (a === undefined) { a = o.rotation.y; b = facing(d); while (b - a > Math.PI) b -= 6.2832; while (b - a < -3.15) b += 6.2832; } o.rotation.y = a + (b - a) * ease(k); }); };

  function spotFor(i, g, all) { // guards who share a place stand side by side
    const p = stage.pos(g.n); p.y += .05;
    if (!s.over && g.n === s.p) { p.x += .4; p.z -= .16; return p; } // passing through David's hiding place
    const same = all.map((h, k) => [h, k]).filter(([h]) => !h.z && h.n === g.n);
    if (same.length > 1) { const k = same.findIndex(([, q]) => q === i), a = k / same.length * 6.283 + .8; p.x += Math.cos(a) * .3; p.z += Math.sin(a) * .3; }
    return p;
  }
  // A soldier who falls asleep is lifted off the board and laid on the floor in front of it, like a taken piece.
  const TILT = Math.PI / 2 + .17, bed = i => { const n = s.g.length, gap = Math.min(1.85, (stage.w - .6) / n), big = s.g[i].t === 'g'; return new T.Vector3((i - (n - 1) / 2) * gap + (big ? 1.3 : .72), Pieces.FLOOR + (big ? .56 : .44), stage.zc + stage.w / 2 + (big ? 2.5 : 1.42)); };
  const lying = i => { const k = L.guards[i][0], side = k === 'p' || beast(k); return new T.Quaternion().setFromEuler(side ? new T.Euler(0, -.3, TILT, 'YXZ') : new T.Euler(k === 'g' ? -Math.PI / 2 - .06 : -TILT, 1.26, 0, 'YXZ')); };
  // Goliath falls on his face and lies where he stood, slanting between the paths. David has still to run to him and take his sword.
  const fallen = i => { const g = s.g[i], p = stage.pos(g.n), n = stage.B.nodes[g.n], w = stage.B.nodes; let best = -1, a = .785; [.785, 2.356, 3.927, 5.498].forEach(q => { const dx = Math.sign(Math.sin(q)), dz = Math.sign(Math.cos(q)), me0 = w[s.p]; const v = Math.hypot(n.x + dx - me0.x, n.y + dz - me0.y) + (w.some(m => m.x === n.x + dx && m.y === n.y + dz) ? 0 : .6) - (n.x + dx < 0 || n.x + dx >= stage.B.W || n.y + dz < 0 || n.y + dz >= stage.B.H ? 9 : 0); if (v > best) { best = v; a = q; } }); return { p: new T.Vector3(p.x - Math.sin(a) * .55, 0.6, p.z - Math.cos(a) * .55), q: new T.Quaternion().setFromEuler(new T.Euler(Math.PI / 2 + .13, a, 0, 'YXZ')), a }; };
  let zzz = [], dust, laid = null; // the sleepers' breath, and dust under a landing piece

  const ringG = new T.RingGeometry(.44, .54, 28).rotateX(-Math.PI / 2), discG = new T.CircleGeometry(.4, 24).rotateX(-Math.PI / 2), pawG = new T.CircleGeometry(.055, 7).rotateX(-Math.PI / 2), beamG = new T.PlaneGeometry(.34, Pieces.S - .5).rotateX(-Math.PI / 2);
  const flat = (g, c, o) => { const m = new T.Mesh(g, new T.MeshBasicMaterial({ color: c, transparent: true, opacity: o, depthWrite: false })); m.position.y = .075; return m; };

  function mark() { // steps you can take, and the one place each guard is watching
    marks.clear(); marks.userData.pulse = [];
    const B = stage.B;
    s.g.forEach(g => {
      if (g.q && !g.z) { const p = stage.pos(g.n), q = flat(ringG, '#c9a2ff', .95); q.position.set(p.x, p.y + .085, p.z); q.scale.setScalar(1.05); marks.add(q); }
      const seen = Engine.watch(B, g), side = g.t === 'b' && g.a < 0;
      seen.forEach((to, k) => {
        const a = stage.pos(side || !k ? g.n : seen[k - 1]), b = stage.pos(to), beam = flat(beamG, '#ff3d4f', .75), disc = flat(discG, '#ff3d4f', .7);
        beam.position.set((a.x + b.x) / 2, (a.y + b.y) / 2 + .06, (a.z + b.z) / 2); if (a.y !== b.y) beam.visible = false; if (Math.abs(a.x - b.x) > .1) beam.rotation.y = Math.PI / 2;
        disc.position.set(b.x, b.y + .065, b.z); marks.add(beam, disc);
      });
    });
    { const gm = stage.goal.userData; gm.on = !s.over && Engine.ready(L, s); gm.done = !!s.over; if (calm) gm.tick(0); } // the finish shines as soon as the way is open
    s.g.forEach((g, i) => { let a = stage.pos(g.n); Engine.route(L, s, i).forEach((n, k) => { const b = stage.pos(n); if (k) for (const [q, o] of [[.38, -.07], [.62, .07]]) { const m = flat(pawG, '#ff8a4c', .85), dx = b.x - a.x, dz = b.z - a.z, l = Math.hypot(dx, dz); m.position.set(a.x + dx * q - dz / l * o, .08, a.z + dz * q + dx / l * o); marks.add(m); } a = b; }); }); // the lion's tracks to come
    s.g.forEach(g => { if (!g.z && g.a >= 0) { const p = stage.pos(g.a), q = flat(ringG, '#ffffff', .9); q.position.x = p.x; q.position.z = p.z; marks.add(q); } });
    if (s.over || mode === 'title') return;
    if (s.hid || s.swift) { const p = stage.pos(s.p), q = flat(ringG, '#5dffe0', 1); q.position.set(p.x, .09, p.z); q.scale.setScalar(1.1); marks.add(q); }
    const list = s.aim ? Engine.targets(L, s) : B.nodes[s.p].n.filter(n => n >= 0);
    list.forEach(n => {
      const p = stage.pos(n), hot = hintAct && (hintAct.to === n || hintAct.cast === n), m = flat(ringG, hot ? '#5dffe0' : s.aim ? '#ffffff' : '#ffcb6b', 1);
      m.position.set(p.x, .085, p.z); if (hot) m.scale.setScalar(1.35); marks.add(m); marks.userData.pulse.push([m, hot ? 1.35 : 1]);
    });
  }
  const heard = o => { // a "!" over every guard who heard the stone
    const g = new T.Group(); g.add(Pieces.mesh(new T.CylinderGeometry(.07, .035, .3, 8), Pieces.glow('#ffffff'), 0, .3, 0, false), Pieces.mesh(Pieces.ball(.055), Pieces.glow('#ffffff'), 0, .03, 0, false));
    g.position.y = 1.4; o.add(g); tween(1100, 250, k => { g.visible = true; g.scale.setScalar(k < .15 ? k / .15 : 1); }, () => o.remove(g)); g.visible = calm;
  };

  const shared = () => !s.over && s.g.some(g => !g.z && g.n === s.p); // a guard is standing in the same bush
  const beside = p => { if (shared()) { p.x -= .34; p.z += .12; } return p; };
  function lambSpot(f, i) {
    if (f.k === -2) { const h = s.g.findIndex(g => g.c === i), a = facing(s.g[h].d), q = spotFor(h, s.g[h], s.g); return new T.Vector3(q.x + Math.sin(a) * .62, .24, q.z + Math.cos(a) * .62); }
    const p = stage.pos(f.n), ring = s.f.filter((q, k) => q.n === f.n && k < i).length; p.y += .05;
    if (s.over === 'won' && L.fold) { const a = 2.2 + i * 2.1; p.x += Math.sin(a) * .3; p.z += Math.cos(a) * .3; return p; }
    if (f.n === s.p) { p.x += .42 - ring * .8; p.z += .2 + ring * .1; } else if (ring) { p.x += .34; p.z += .2; } return p;
  }
  const lambTurn = (o, to, dur, delay) => { const a = o.position, b = Math.atan2(to.x - a.x, to.z - a.z); if (Math.hypot(to.x - a.x, to.z - a.z) < .3) return; let y0; tween(dur, delay, k => { y0 ??= o.rotation.y; let d = b - y0; while (d > Math.PI) d -= 6.2832; while (d < -Math.PI) d += 6.2832; o.rotation.y = y0 + d * ease(k); }); };
  const dress = () => { if (L.heavy) { me.children[0].visible = !s.heavy; me.children[1].visible = !!s.heavy; } if (L.giant) { me.children[0].visible = s.over !== 'won'; me.children[1].visible = s.over === 'won'; } };
  const onHim = () => new T.Vector3(laid.p.x + Math.sin(laid.a) * 1.25, GoliathW.ready ? 1.14 : 1.02, laid.p.z + Math.cos(laid.a) * 1.25); // standing over the giant
  function place() { // put every piece where the rules say, with no movement
    tweens = [];
    const p = beside(stage.pos(s.p)); me.position.set(p.x, p.y + .05, p.z); me.scale.setScalar(1);
    s.g.forEach((g, i) => { const o = men[i]; o.scale.setScalar(1); if (g.z && g.t === 'g') { laid ||= fallen(i); o.scale.setScalar(1); o.position.copy(laid.p); o.quaternion.copy(laid.q); o.userData.down = null; return; } if (g.t === 'g') laid = null; o.position.copy(g.z ? bed(i) : spotFor(i, g, s.g)); if (g.z) o.quaternion.copy(lying(i)); else o.rotation.set(0, facing(g.d), 0, 'YXZ'); o.userData.down = g.z ? 0 : null; });
    flock.forEach((o, i) => { o.position.copy(lambSpot(s.f[i], i)); });
    if (stage.jar) stage.jar.visible = !s.item;
    dress(); Object.entries(stage.fetch || {}).forEach(([n, o]) => { o.visible = !(s.got >> stage.B.fetch.indexOf(+n) & 1); o.scale.setScalar(1); o.rotation.y = 0; o.position.copy(stage.pos(+n)); o.position.y += .05; });
    Object.entries(stage.piles || {}).forEach(([n, o]) => o.visible = !(s.used >> stage.B.stones.indexOf(+n) & 1));
    mark(); hud();
  }

  function mood(land, lit) { // each country has its own sky; it is cooler and dimmer where a fire burns
    const [m, f, b, k, sun, sky, tint] = MOOD[land]; air.color.set(tint || '#b9a8ff'); moon.intensity = sun || (lit ? 1.5 : 2.1); air.intensity = sky || (lit ? .74 : .95); moon.color.set(m); fill.color.set(f); rim.color.set(b); rim.intensity = k;
  }
  let zTex; const zMat = () => { zTex ||= Pieces.thin(64, 64, (x, y) => { let d = 9; for (const [a, b, c, e] of [[18, 48, 46, 48], [46, 48, 18, 16], [18, 16, 46, 16]]) { const X = x * 64 - a, Y = y * 64 - b, p = c - a, q = e - b, k = Math.max(0, Math.min(1, (X * p + Y * q) / (p * p + q * q))); d = Math.min(d, Math.hypot(X - p * k, Y - q * k)); } return [255, 255, 255, 5 - d]; }); return new T.SpriteMaterial({ map: zTex, color: '#e6dcff', transparent: true, depthWrite: false, fog: false }); };
  function open(i, replay = []) {
    endIntro(); li = i; L = LEVELS[i]; save.last = i; keep();
    if (stage) { scene.remove(stage.g); stage.g.traverse(o => o.geometry?.dispose()); }
    stage = Pieces.board(L, i); scene.add(stage.g);
    mood(stage.land, stage.lit);
    me = new T.Group(); me.add(Pieces.david(L.spear, L.who === 'armour' ? 'young' : L.who)); if (L.heavy) me.add(Pieces.david(false, 'armour')); if (L.giant) me.add(Pieces.david(false, 'sword')); crowned = null; if (KingFigure.here) { crowned = Pieces.david(false, 'king'); crowned.visible = false; me.add(crowned); } me.rotation.y = -.3; stage.g.add(me); // he greets the player, then turns to go
    men = L.guards.map((g, i) => { const o = new T.Group(), w = Pieces.guard(g[0], L.army, (L.she ? 1 : 0) + L.guards.slice(0, i).filter(q => q[0] === g[0]).length); w.userData.whole = true; o.add(w); stage.g.add(o); return o; }); // the outer group is moved and turned; the piece inside leans
    dust = Pieces.dustPool(); stage.g.add(dust); zzz = men.map(() => [0, 1, 2].map(() => { const o = new T.Sprite(zMat().clone()); o.visible = false; stage.g.add(o); return o; }));
    flock = (L.flock || []).map((_, k) => { const o = Pieces.companion(L.follow, k); o.rotation.y = .5 + k * 1.9; stage.g.add(o); return o; });
     
    marks = new T.Group(); stage.g.add(marks); view.zoom = 1; view.yaw = view.x = view.z = 0; view.free = false; pane = null; lean = 0;
    s = Engine.init(L); trail = []; acts = []; hintAct = null;
    for (const a of replay) { if (a.back) { if (trail.length) s = { ...trail.pop(), cards: s.cards | 8 }; acts.push(a); continue; } const r = Engine.play(L, s, a); if (!r || r.s.over) break; trail.push(s); acts.push(a); s = r.s; }
    place(); if (mode !== 'title') { const g = aim(stage.whole); now = { ...g, dist: g.dist * 1.12 }; } look(); // start on the whole board, then glide in to the paths
  }

  // Something needed has been found: say what, and play a chime that climbs with the count and resolves when all is gathered.
  let said = '';
  function gather() {
    const n = s.f.filter(f => f.k >= 0).length + s.got.toString(2).replace(/0/g, '').length, all = s.f.length + stage.B.fetch.length, last = n === all, name = (L.things || [])[n - 1];
    said = last ? `That is everything! ${tally()}.` : `${L.fetch}: ${n} of ${all}.`; wood && save.sound && wood.pick(.08); hush(1.2);
    const base = 523.25 * 2 ** ([0, 2, 4, 7, 9][Math.min(4, n - 1)] / 12); [[0, .1], [7, .2], [12, .3]].forEach(([k, at]) => note(base * 2 ** (k / 12), at, .34, 1.1)); if (last) [0, 4, 7, 12].forEach((k, i) => note(523.25 * 2 ** (k / 12), .62 + i * .07, .32, 2)); try { navigator.vibrate?.(18); } catch {}
  }

  // ---------- one turn ----------
  function act(a) { endIntro();
    const r = Engine.play(L, s, a); if (!r) return;
    wake(); flush(); said = '';
    const was = s; trail.push(was); acts.push(a); s = r.s; hintAct = null;
    let wait = 0; pick = -1;
    if (a.to !== undefined) {
      const p = beside(stage.pos(s.p)); p.y += .05; const d = stage.B.nodes[was.p].n.indexOf(a.to);
      turn(me, d, 170, 0); Math.abs(p.y - me.position.y) > .7 ? climb(me, p, 620, 40) : slide(me, p, 270, 40, .12); wait = 215;
      const into = stage.B.nodes[s.p].k === 'b', from = stage.B.nodes[was.p].k === 'b'; if (into) piece('leaves', 70, me, 1); else { if (from) piece('leaves', 0, me, .5); piece('pawn', 0, me); }
      tween(1, 270, () => {}, () => { if (!into) dust.userData.puff({ x: p.x, y: p.y, z: p.z }, .8); });
    }
    for (const e of r.ev) {
      if (e.e === 'card') { [523, 784, 1047].forEach((f, i) => note(f, i * .07, .18, 1.4)); const q = flat(ringG, '#5dffe0', 1); q.position.set(me.position.x, .1, me.position.z); stage.g.add(q); tween(700, 0, k => { q.scale.setScalar(.8 + k * 3); q.material.opacity = 1 - k; }, () => stage.g.remove(q)); }
      if (e.e === 'cast') {
        const from = me.position.clone(), high = r.ev.some(q => q.e === 'fell' || q.e === 'block'); from.y = 1; const to = stage.pos(e.to), st = Pieces.pebble(.1, 0, 0, 0, '#9a958a', Pieces.rnd(505));
        stage.g.add(st); tween(260, 0, k => { st.position.lerpVectors(from, to, k); st.position.y = high ? 1 + k * 1.9 + Math.sin(Math.PI * k) * .5 : 1 - k + Math.sin(Math.PI * k) * 1.1; }, () => stage.g.remove(st));
        const w = flat(ringG, '#ffffff', 1); w.position.set(to.x, .09, to.z); w.visible = false; stage.g.add(w);
        tween(600, 250, k => { w.visible = true; w.scale.setScalar(1 + k * 4); w.material.opacity = 1 - k; }, () => stage.g.remove(w));
        stage.piles[s.p].visible = false; sfx.stone(); e.heard.forEach(i => heard(men[i])); wait = 420;
      }
      if (e.e === 'sleep') { // he topples where he stood, then an unseen hand carries him to the floor
        const o = men[e.i], b = bed(e.i), q1 = lying(e.i), wild = beast(s.g[e.i].t); let y0, q0; o.userData.down = null;
        if (wild) piece('growl', 60, o); tween(240, 90, k => { y0 ??= o.rotation.y; if (k < 1 || !q0) o.rotation.set(-1.1 * ease(k), y0, 0, 'YXZ'); });
        slide(o, b, calm ? 1 : 680, 400, 2.1); tween(calm ? 1 : 680, 400, k => { q0 ||= o.quaternion.clone(); o.quaternion.slerpQuaternions(q0, q1, ease(k)); }, () => { o.userData.down = performance.now() / 1000; dust.userData.puff({ x: b.x - .4, y: Pieces.FLOOR, z: b.z - .1 }, 1.4); });
        piece('topple', 150, o); if (!wild && !L.slain) sfx.sleep(); piece('pawn', 960, o, .8); }
      if (e.e === 'grab') { piece('growl', wait + 200, men[e.i], 1.1); piece('bleat', wait + 320, flock[e.j]); }
      if (e.e === 'free') note(988, .3, .08, 1);
      if (e.e === 'got') {
        const o = stage.fetch[e.n], y0 = o.position.clone(); let y1; tween(620, 120, k => { const q = ease(k); y1 = me.position; o.position.set(y0.x + (y1.x - y0.x) * q, .05 + Math.sin(k * Math.PI) * 1.5 + q * .5, y0.z + (y1.z - y0.z) * q); o.rotation.y = k * 5; o.scale.setScalar(1 + Math.sin(k * Math.PI) * .35 - q * .9); }, () => { o.visible = false; });
        for (let i = 0; i < 2; i++) { const q = flat(ringG, '#ffd36b', 1); q.position.set(y0.x, .1, y0.z); q.visible = false; stage.g.add(q); tween(620, 130 + i * 160, k => { q.visible = true; q.scale.setScalar(.8 + k * 1.7); q.material.opacity = 1 - k; }, () => stage.g.remove(q)); }
        gather(); }
      if (e.e === 'light') { tween(1, 200, () => {}, () => { dress(); dust.userData.puff({ x: me.position.x, y: .05, z: me.position.z }, 1.3); }); piece('clang', 200, me); note(523, .45, .1, 1.2); note(784, .55, .1, 1.2); }
      if (e.e === 'sing') { hush(2.4); [0, 4, 7, 12, 16, 19, 16, 12].forEach((n, i) => note(294 * 2 ** (n / 12), .2 + i * .15, .2, 1.8)); for (let i = 0; i < 3; i++) { const q = flat(ringG, '#d9b8ff', 1), p = stage.pos(s.p); q.position.set(p.x, .1, p.z); q.visible = false; stage.g.add(q); tween(1300, 180 + i * 260, k => { q.visible = true; q.scale.setScalar(.7 + k * 6.4); q.material.opacity = (1 - k) * .8; }, () => stage.g.remove(q)); } }
      if (e.e === 'block') { const o = men[e.i]; piece('clang', 250, o); tween(300, 250, k => { o.position.y = .05 + Math.sin(k * Math.PI) * .12; }); }
      if (e.e === 'fell') { // the giant sways, falls, and is laid beside the board
        const o = men[e.i], f = laid = fallen(e.i), p0 = o.position.clone(), y0 = o.rotation.y; o.userData.down = null; hush(3); piece('clang', 270, o); let q0;
        tween(1150, 330, k => { if (k < .42) { o.rotation.set(-Math.sin(k / .42 * Math.PI) * .13, y0, Math.sin(k * 16) * .035, 'YXZ'); q0 = o.quaternion.clone(); return; } const u = ((k - .42) / .58) ** 2.2; q0 ||= o.quaternion.clone(); o.quaternion.slerpQuaternions(q0, f.q, u); o.position.lerpVectors(p0, f.p, u); }, () => { for (let a = 0; a < 8; a++) dust.userData.puff({ x: f.p.x + Math.sin(f.a) * a * .34, y: .05, z: f.p.z + Math.cos(f.a) * a * .34 }, 1.7); shake = 1.4; });
        piece('thud', 1450, o); [0, 7, 12, 16].forEach((n, i) => note(196 * 2 ** (n / 12), 1.7 + i * .13, .26, 2.4)); said = 'He is down! Run to him and take his own sword.'; }
      if (e.e === 'join' && L.follow) gather();
      if (e.e === 'join') { const o = flock[e.i]; tween(420, 160, k => { o.position.y = .05 + Math.abs(Math.sin(k * Math.PI * 2)) * .22 * (1 - k * .4); }); if (!L.follow) piece('bleat', 160, o); note(784, .2, .08, .8); note(1175, .3, .07, .9); }
      if (e.e === 'taken') { const o = men[e.i], q = stage.pos(s.f[e.j].n); q.y = p.y + .05; slide(o, o.position.clone().lerp(q, .62).setY(.05), 220, wait + 40); piece('growl', wait, o, 1.2); piece('bleat', wait + 160, flock[e.j], .8); }
      if (e.e === 'item') { const j = stage.jar; tween(380, 120, k => { j.position.y = .05 + k * 1.3; j.scale.setScalar(1 - k * .9); }, () => { j.visible = false; j.scale.setScalar(1); j.position.y = .05; }); sfx.item(); }
      if (e.e === 'seen') { const o = men[e.i], p = stage.pos(s.p), q = o.position.clone().lerp(p, .62); q.y = p.y + .05; slide(o, q, 200, wait + 60, 0); piece('slide', wait + 60, o, 1.2); }
    }
    if (a.to !== undefined) s.f.forEach((f, i) => { const o = flock[i], w = was.f[i]; if (w.k < 0 && f.k === -1) return; const p = lambSpot(f, i), go = p.distanceTo(o.position); if (go < .02) return; if (f.k === -2) { lambTurn(o, p, 160, wait); slide(o, p, 230, wait, .1); return; } const d = 70 + (f.k + 1) * 55; lambTurn(o, p, 120, d); slide(o, p, 200, d, go > .8 ? .13 : 0); if (go > .8) piece('pawn', d + 40, o); });
    const walkers = s.over ? 0 : s.g.filter((g, i) => !g.z && g.n !== was.g[i].n).length, loud = 1 / Math.sqrt(walkers || 1); let turned = 0;
    s.g.forEach((g, i) => { const w = was.g[i]; if (g.z || s.over) return; if (g.n !== w.n) piece('slide', wait + i * 14, men[i], loud); else if (g.d !== w.d && turned++ < 2) { piece('swivel', wait, men[i], .8); if (g.t === 'b' && Math.random() < .3) piece('growl', wait + 80, men[i], .3); } if (g.d !== w.d) turn(men[i], g.d, 150, wait + (g.n !== w.n ? 110 : 0)); slide(men[i], spotFor(i, g, s.g), 250, wait, g.n !== w.n ? .09 : 0); }); // soldiers slide, they are not lifted
    if (a.to === undefined && !s.over) { const p = beside(stage.pos(s.p)); p.y = me.position.y; if (p.distanceTo(me.position) > .02) slide(me, p, 200, wait); }
    mark(); hud(); view.free = false; const side = lean; if (view.zoom > 1.25 || big() || sway() !== side || r.ev.some(e => e.e === 'sleep' || e.e === 'fell')) { if (r.ev.some(e => e.e === 'fell')) { view.zoom = 1; view.x = view.z = 0; } look(); }
    const mine = ++busyCard;
    if (s.over) setTimeout(() => mine === busyCard && (s.over === 'won' ? win() : lose()), calm ? 60 : L.giant && s.over === 'won' ? 3000 : 620);
    if (s.over === 'seen' || s.over === 'taken') setTimeout(() => sfx.seen(), wait);
    if (s.over === 'won' && L.giant && laid) { view.zoom = 1.9; view.free = false; look(); // he runs, stands upon the Philistine, and draws the giant's sword
      const b = onHim(), y = Math.atan2(cam.position.x - b.x, cam.position.z - b.z); slide(me, b, 480, 230, .7); let r0; tween(480, 230, k => { r0 ??= me.rotation.y; let d = y - r0; while (d > Math.PI) d -= 6.2832; while (d < -Math.PI) d += 6.2832; me.rotation.y = r0 + d * ease(k); }, () => { piece('pawn', 0, me); });
      tween(1, 860, () => {}, () => { dress(); piece('clang', 0, me); shake = .5; const q = flat(ringG, '#ffd36b', 1); q.position.copy(me.position); stage.g.add(q); tween(900, 0, k => { q.scale.setScalar(1 + k * 5); q.material.opacity = 1 - k; }, () => stage.g.remove(q)); });
    }
    if (s.over === 'won' && stage.host && !L.king && L.meet !== 'gate') { const h = stage.host, y = h.position.y; tween(620, 260, k => { h.position.y = y + Math.abs(Math.sin(k * Math.PI * 2)) * .16 * (1 - k * .5); }); piece('pawn', 420, me); } // whoever was waiting is glad to see him
    if (s.over === 'won') { if (L.giant) setTimeout(sfx.won, 950); else sfx.won(); const e = stage.exit?.userData; if (e && 'joy' in e) setTimeout(() => { e.joy = 1; }, wait); }
  }

  // The Restored card: takes back one step, once per try, and stays played.
  const canBack = () => trail.length > 0 && !(s.cards >> 3 & 1);
  function restore() { if (!canBack()) return; const used = s.cards | 8, was = s.over; busyCard++; s = { ...trail.pop(), cards: used }; acts.push({ back: 1 }); hintAct = null; show(''); place(); look(); [392, 523, 659, 784].forEach((f, k) => note(f, k * .08, .16, 1.5)); const q = flat(ringG, '#5dffe0', 1), p = stage.pos(s.p); q.position.set(p.x, .1, p.z); stage.g.add(q); tween(800, 0, k => { q.scale.setScalar(3.6 - k * 2.8); q.material.opacity = 1 - k; }, () => stage.g.remove(q)); const h = trail.at(-1); if (h && h.p !== s.p) me.rotation.y = facing(stage.B.nodes[h.p].n.indexOf(s.p)); }
  function hint() {
    if (s.over) return;
    const r = Engine.solve(L, s); hintAct = r && r.path[0]; mark();
    $('tip').textContent = r ? (s.aim ? 'Throw to the bright ring.' : 'Step to the bright ring.') : canBack() ? 'There is no way through from here. Play the Restored card, or start again.' : 'There is no way through from here. Start the level again.';
  }

  // ---------- cards ----------
  // Pictures for the cards are photographs of the real pieces, taken once and kept.
  const photos = {};
  function photo(key, make, { yaw = .35, tilt = .22, dist = 6, y = .78, z = 0, w = 300, h = 300 }) {
    if (photos[key]) return photos[key];
    const obj = make(), own = !obj.parent, hid = scene.children.filter(o => !o.isLight && o !== obj && o.visible), c = new T.PerspectiveCamera(24, w / h, .5, 200), pr = R.getPixelRatio();
    const scenic = key.startsWith('level') && LEVELS[+key.slice(5)]; mood(scenic ? scenic.land : 'grass', scenic && scenic.map.some(q => q.includes('F')));
    hid.forEach(o => o.visible = false); if (own) scene.add(obj); if (marks) marks.visible = false;
    c.position.set(Math.sin(yaw) * Math.cos(tilt) * dist, y + Math.sin(tilt) * dist, z + Math.cos(yaw) * Math.cos(tilt) * dist); c.lookAt(0, y, z);
    const fog = [scene.fog.near, scene.fog.far], px0 = Pieces.px.value; scene.fog.near = 200; scene.fog.far = 400; Pieces.px.value = h / 2 / Math.tan(Math.PI / 15); R.setPixelRatio(1); R.setSize(w, h, false); R.shadowMap.needsUpdate = true; R.render(scene, c); R.shadowMap.needsUpdate = true; [scene.fog.near, scene.fog.far] = fog; Pieces.px.value = px0;
    const cv = document.createElement('canvas'); cv.width = w; cv.height = h; cv.getContext('2d').drawImage(R.domElement, 0, 0); photos[key] = cv.toDataURL('image/png');
    if (own) { scene.remove(obj); obj.traverse(o => o.geometry?.dispose()); } hid.forEach(o => o.visible = true); if (marks) marks.visible = true; mood(stage.land, stage.lit);
    R.setPixelRatio(pr); R.setSize(innerWidth, innerHeight, false); if (now) ease3(1); R.render(scene, cam);
    return photos[key];
  }
  const portrait = k => (k === 'a' && GreenArcher.ready || k === 't' && VioletGuard.ready || k === 's' && Soldier.ready || k === 'p' && GoldGuard.ready) ? photo(k, () => Pieces.guard(k, k === 'a'), { yaw: k === 'a' ? -.55 : .5, tilt: .12, dist: k === 'a' ? 5.6 : 4.9, y: k === 'a' ? 1 : .86 }) : (k === 'david' || k === 'spear') ? photo(k, () => Pieces.david(k === 'spear'), { yaw: -.5, tilt: .1, dist: 5.4, y: .94 }) : storyFace(k);
  const storyFace = k => k === 'donkey' ? photo(k, () => Pieces.companion('donkey', 0), { yaw: .8, tilt: .2, dist: 4, y: .62 }) : k === 'men' ? photo(k, () => Pieces.companion('men', 0), { yaw: -.4, tilt: .12, dist: 3.3, y: 1 }) : k === 'g' ? photo(k, () => Pieces.goliath(), { yaw: -.35, tilt: .05, dist: GoliathW.ready ? 9.8 : 6, y: GoliathW.ready ? 1.95 : 1.75 }) : k === 'lamb' ? photo(k, () => Pieces.lambPiece(0), { yaw: .75, tilt: .2, dist: 3, y: .55 }) : beast(k) ? photo(k, () => Pieces.guard(k), { yaw: .72, tilt: .2, dist: 4.3, y: .56, z: .1 }) : k === 'king' ? photo(k, () => Pieces.king(), { yaw: .4, tilt: .95, dist: 3.4, y: .25, z: -.3 }) : k === 'spear' ? photo(k, () => Pieces.david(true), { dist: 5.6, y: .85 }) : photo(k, () => k === 'david' ? Pieces.david(false) : Pieces.guard(k), { yaw: -.45, tilt: .12, dist: k === 's' ? 3.5 : 3.2, y: k === 's' ? 1.14 : 1.04 }); // head and shoulders
  const scenePic = i => photo('level' + i, () => i === li && stage ? stage.g : Pieces.board(LEVELS[i], i).g, { yaw: -.35, tilt: .62, dist: 19, y: 0, z: -.6, w: 360, h: 300 });
  const pic = k => Cards.ICON[k] ? k : portrait(k);
  const goalCards = had => goals().map((g, i) => Cards.face({ suit: 'goal', art: [goalArt(), 'oil', L.goal === 'awake' ? 'awake' : 'steps'][i], text: g, lit: had >> i & 1, seal: LAMP })).join('');
  const helpCard = (h, i, tag = 'div') => Cards.face({ suit: 'help', title: h.title, art: h.icon, text: h.text, small: h.ref, tag, attr: `data-i="${i}"${tag === 'button' ? ` id="card-${i}"` : ''}` });

  function deal() { // the level's cards, laid out before play and whenever the goals are tapped
    $('d-name').textContent = L.name; $('d-cards').innerHTML = goalCards(save.lamps[li] || 0);
    const [title, art] = L.lesson; $('d-lesson').className = 'card long piece ' + art; $('d-lesson').innerHTML = Cards.win(pic(art)) + `<div><h3>${title}</h3>${L.tip}</div>`;
    $('d-more').hidden = !L.more; if (L.more) { const [t2, a2, x2] = L.more; $('d-more').className = 'card long piece ' + a2; $('d-more').innerHTML = Cards.win(pic(a2)) + `<div><h3>${t2}</h3>${x2}</div>`; }
    $('b-begin').textContent = s.moves ? 'Back to the board' : 'Begin'; show('deal'); $('b-begin').focus({ preventScroll: true });
  }
  let chosen = -1;
  function hand() {
    chosen = -1; const busy = s.aim || s.hid || s.swift;
    $('h-cards').innerHTML = Cards.HELP.map((h, i) => s.cards >> i & 1 ? Cards.back(LAMP, 'Played') : helpCard(h, i, 'button')).join('');
    $('h-note').textContent = s.aim ? 'Throw the stone first. Only Restored can be played now.' : busy ? 'A card is already at work. Take your step first.' : s.cards ? 'Each card works once per try.' : 'Each card works once per try. If you play one, the third lamp can’t be lit on this try.';
    $('b-use').hidden = true; show('hand');
  }
  $('h-cards').onclick = e => {
    const c = e.target.closest('button'); if (!c || (+c.dataset.i === 3 ? !canBack() : s.aim || s.hid || s.swift)) { if (c && +c.dataset.i === 3) $('h-note').textContent = 'There is no step to take back yet.'; return; } chosen = +c.dataset.i;
    $('h-cards').querySelectorAll('.card').forEach(o => o.classList.toggle('pick', o === c)); $('h-cards').classList.remove('dealt'); $('b-use').hidden = false; $('b-use').textContent = 'Play ' + Cards.HELP[chosen].title;
  };
  $('b-use').onclick = () => { show(''); $('h-cards').classList.add('dealt'); if (chosen === 3) restore(); else act({ card: chosen }); };
  $('b-keep').onclick = () => { $('h-cards').classList.add('dealt'); show(''); };
  $('b-hand').onclick = hand; $('goals').onclick = () => { if (!s.over) deal(); };
  $('b-begin').onclick = () => { wake(); show(''); };

  const won = i => (save.lamps[i] || 0) & 1;
  function deck() { // everything collected so far
    const n = LEVELS.filter((_, i) => won(i)).length;
    $('k-note').textContent = n === LEVELS.length ? 'You have every story card. Tap one to read it.' : `${n} of ${LEVELS.length} collected. Finish a level to win its card, then tap it to read.`;
    $('k-story').innerHTML = ORDER.map(i => [LEVELS[i], i]).map(([l, i]) => won(i) ? Cards.face({ suit: 'story', title: l.name, art: photos['level' + i], small: l.ref, tag: 'button', attr: `data-i="${i}" id="story-${i}"` }) : Cards.back(LAMP, numOf(i))).join('');
    const faces = () => { $('k-piece').innerHTML = Cards.PIECE.map(p => Cards.face({ suit: 'piece ' + p.k, title: p.title, art: !LESSON[p.k] || Cast.here([LESSON[p.k]]) ? portrait(p.k) : '', text: p.text })).join(''); }; faces(); if (!Cast.here(Cast.faces)) Cast.bring(Cast.faces, () => { if (mode === 'deck') faces(); });
    $('k-help').innerHTML = Cards.HELP.map((h, i) => helpCard(h, i, 'button')).join('');
    show('deck'); $('deck').scrollTop = 0;
    // Photograph the missing places one at a time, so that the page stays quick.
    const todo = LEVELS.map((_, i) => i).filter(i => won(i) && !photos['level' + i]); (function next() { const i = todo.shift(); if (i === undefined || mode !== 'deck' && mode !== 'one') return; Cast.bring(Cast.of(LEVELS[i])).then(() => { if (mode !== 'deck' && mode !== 'one') return; const src = scenePic(i), w = $('story-' + i)?.querySelector('.win'); if (w) w.innerHTML = `<img alt="" src="${src}">`; setTimeout(next, 60); }); })();
  }
  const read = html => { $('o-in').innerHTML = html + '<button class="big" id="b-put">Put it back</button>'; $('one').hidden = false; $('b-put').focus({ preventScroll: true }); };
  $('k-story').onclick = e => { const c = e.target.closest('button'); if (!c) return; const i = +c.dataset.i, l = LEVELS[i]; bring(Cast.of(l), () => read(Cards.face({ suit: 'story', title: l.name, art: scenePic(i), text: l.verse, small: l.ref }))); };
  $('k-help').onclick = e => { const c = e.target.closest('button'); if (!c) return; const h = Cards.HELP[+c.dataset.i]; read(Cards.face({ suit: 'help', title: h.title, art: h.icon, text: h.verse, small: h.ref })); };
  $('one').onclick = () => { $('one').hidden = true; };
  $('b-deck').onclick = deck; $('b-shut').onclick = () => levels();

  // ---------- words on screen ----------
  const aimText = () => L.king ? 'Reach the king' : L.giant ? 'Bring down Goliath' : L.all ? 'Leave no Philistine standing' : L.fold ? 'Bring the lambs home' : { samuel: 'Reach Samuel', throne: 'Play for the king', brothers: 'Feed your brothers', saultent: 'Reach King Saul', gate: L.follow === 'men' ? 'Lead your men to the gate' : 'Take the gifts to Saul' }[L.meet] || (L.fetchKind === 'stones' ? 'Gather five stones' : L.heavy ? 'Shed the armour' : L.fetch ? 'Gather supplies' : 'Reach the lamp');
  const tally = () => { const n = s.f.filter(f => f.k >= 0).length + s.got.toString(2).replace(/0/g, '').length, all = s.f.length + stage.B.fetch.length; return L.giant ? (s.g.some(g => g.t === 'g' && !g.z) ? 'Bring down Goliath' : 'Take his sword') : L.heavy && !s.heavy ? 'Now to the lamp' : L.all ? s.slept === s.g.length ? 'Now go to Michal' : `Struck down: ${s.slept} of ${s.g.length}` : all && !Engine.ready(L, s) ? `${L.fold ? 'Lambs' : L.fetch} found: ${n} of ${all}` : L.fold ? 'Now to the sheepfold' : all ? { brothers: 'Now to your brothers', gate: 'Now to the gate' }[L.meet] || 'Now to the lamp' : aimText(); };
  const goalArt = () => L.king || L.meet === 'throne' && 0 ? 'king' : L.giant ? 'giant' : L.all ? 'sword' : L.fold ? 'lamb' : { samuel: 'horn', throne: 'harp', brothers: 'bread', saultent: 'king', gate: L.follow === 'men' ? 'men' : 'bread' }[L.meet] || (L.fetchKind === 'stones' ? 'stones' : L.heavy ? 'helmet' : L.fetch ? 'bread' : 'lamp');
  const goals = live => [live ? tally() : aimText(), 'Take the oil', L.goal === 'awake' ? 'Put no one to sleep' : `${L.par} steps or fewer`];
  const count = n => n + (n === 1 ? ' step' : ' steps');
  function hud() {
    $('name').textContent = L.name; $('count').textContent = `Level ${numOf(li).split('level ')[1]}, ${count(s.moves)}`;
    const had = save.lamps[li] || 0;
    $('goals').innerHTML = goals(true).map((g, i) => (i === 1 && !stage.jar) ? '' : `<li class="${had >> i & 1 || (i === 1 && s.item) ? 'on' : ''}${i === 2 && s.cards && !(had >> 2 & 1) ? ' out' : ''}">${LAMP}${g}</li>`).join('');
    $('goals').classList.toggle('found', !!said);
    $('tip').textContent = said || (s.aim ? L.giant ? 'Throw at Goliath, or near the men beside him to draw them away.' : 'Pick a place to throw the stone. Anyone right beside it will go and look.' : s.hid ? 'Hidden: no one can see your next step.' : s.swift ? 'Swift feet: the others will wait for your next step.' : s.heavy ? 'The armour is heavy: the others move twice for each step.' : s.g.some(g => g.c >= 0) ? 'The lion has a lamb! Catch him before he reaches his den.' : s.g.some(g => g.q && !g.z) ? 'They are listening to the harp.' : stage.B.nodes[s.p].k === 'E' && !s.over ? (L.fold ? 'The fold is ready, but a lamb is still out there.' : 'You are not finished here yet.') : '');
  }
  function show(id) {
    ['title', 'levels', 'lost', 'won', 'deal', 'hand', 'deck', 'one', 'settings'].forEach(k => $(k).hidden = k !== id);
    const play = id !== 'title'; $('bar').hidden = $('foot').hidden = $('cam').hidden = !play || id === 'levels' || id === 'deck' || id === 'settings';
    mode = id || 'play'; if (id === 'won' || id === 'lost' || id === 'deal' || id === 'hand') $('foot').hidden = $('cam').hidden = true;
    if (stage) look();
  }
  function lose() {
    show('lost'); const taken = s.over === 'taken', w = s.g.find(g => Engine.watch(stage.B, g).includes(s.p)), k = w ? w.t : '', den = stage.B.den >= 0;
    $('l-title').textContent = taken ? 'A lamb was taken' : 'You were seen';
    $('why').textContent = taken ? (den ? 'The lion reached his den. Cut him off on the way there, or slow him with a stone.' : 'The lion reached a lamb first. Get between them, or come up beside him and strike.') : { b: 'You stepped in front of the bear. He turns a quarter to the right after every step, so count where he will look next.', l: 'You stepped into the lion’s red place. Come from behind or the side.', a: 'The archer saw you. He watches the whole straight path before him.', g: 'Goliath saw you. Keep out of his straight line, or behind something that hides you.' }[k] || (acts.at(-1)?.cast !== undefined ? 'The stone drew his eyes to you, or left him watching you.' : 'You stepped into the red place a guard was watching.');
    $('b-back').hidden = !canBack(); $('b-retry').className = canBack() ? '' : 'big'; $(canBack() ? 'b-back' : 'b-retry').focus({ preventScroll: true });
  }
  function win() {
    let got = 1; if (s.item) got |= 2; if (!s.cards && (L.goal === 'awake' ? !s.slept : s.moves <= L.par)) got |= 4;
    const all = (save.lamps[li] || 0) | got; save.lamps[li] = all; save.last = after(li) ?? li; keep();
    const n = [1, 2, 4].filter(b => all & b).length, last = after(li) === undefined;
    $('w-title').textContent = n === 3 ? 'All three lamps lit' : n === 2 ? 'Two lamps lit' : 'One lamp lit';
    $('w-story').textContent = L.story; $('w-verse').textContent = L.verse; $('w-ref').textContent = L.ref;
    $('w-cards').innerHTML = goalCards(all); $('w-art').innerHTML = `<img alt="" src="${scenePic(li)}">`;
    $('b-next').textContent = last ? 'Back to the levels' : CHAPTERS.some(c => c.levels.at(-1) === li) ? 'Open the next box' : 'Next level';
    show('won'); $('b-next').focus({ preventScroll: true }); $('won').scrollTop = 0;
  }
  function levels() {
    $('list').innerHTML = CHAPTERS.map((c, q) => `<section><h3>Box ${q + 1}: ${c.name}</h3>` + c.parts.map(p => `<h3 class="part">${p.name}<small>${p.ref}</small></h3>` + p.levels.map(i => [i, c.levels.indexOf(i)]).map(([i, n]) => `<button data-i="${i}" id="lv-${i}"><b>${n + 1}</b><span>${LEVELS[i].name}</span><i>${[0, 1, 2].map(k => `<em class="${(save.lamps[i] || 0) >> k & 1 ? 'on' : ''}">${LAMP}</em>`).join('')}</i></button>`).join('')).join('') + '</section>').join('');
    const n = LEVELS.filter((_, i) => won(i)).length; $('b-deck').textContent = `Your cards: ${n} of ${LEVELS.length} story cards`;
    show('levels'); $('levels').scrollTop = 0;
  }
  // Only the people of this level are fetched, the first time they are met; the next level's are fetched quietly while this one is played.
  const LESSON = { s: 'soldier', p: 'goldguard', t: 'violet', a: 'greenarcher', g: 'goliath', men: 'robekit', king: 'saulkit', david: 'grown', spear: 'grown' };
  const cast = i => { const l = LEVELS[i], q = new Set(Cast.of(l)); for (const c of [l.lesson, l.more]) if (c && !Cards.ICON[c[1]] && LESSON[c[1]]) q.add(LESSON[c[1]]); return [...q]; };
  const ahead = i => { const n = after(i); if (n !== undefined) setTimeout(() => Cast.bring(cast(n)), 1500); };
  let asked = 0;
  const bring = (names, then) => { const my = ++asked; if (Cast.here(names)) return then(); const w = $('wait'), bar = w.querySelector('i'); bar.style.transform = 'scaleX(.06)'; w.hidden = false; Cast.bring(names, (n, all) => { if (my === asked) bar.style.transform = `scaleX(${n / all})`; }).then(() => { if (my !== asked) return; w.hidden = true; then(); }); };
  const start = (i, cards) => bring(cast(i), () => { busyCard++; show(''); open(i); if (cards) { opening(); deal(); } ahead(i); });
  const sound = () => { [['b-sound', save.sound], ['b-music', save.music]].forEach(([id, on]) => { const b = $(id); b.setAttribute('aria-checked', on); b.querySelector('em').textContent = on ? 'On' : 'Off'; }); };

  // ---------- settings: sound and music ----------
  let backTo = 'title';
  function settings() {
    if (mode !== 'settings') backTo = mode; sound(); show('settings');
  }
  $('b-set').onclick = $('b-set2').onclick = () => { wake(); settings(); };
  $('b-done').onclick = () => show(backTo);

  $('b-play').onclick = () => { wake(); start(save.last || 0, true); };
  $('b-pick').onclick = $('b-levels').onclick = $('b-all').onclick = levels;
  $('b-close').onclick = () => { if (s.over || !acts.length) start(li); else show(''); };
  $('list').onclick = e => { const b = e.target.closest('button'); if (b) { wake(); start(+b.dataset.i, true); } };
  $('b-back').onclick = restore;
  $('b-again').onclick = $('b-retry').onclick = $('b-replay').onclick = () => start(li);
  $('b-hint').onclick = hint;
  $('b-next').onclick = () => after(li) === undefined ? levels() : start(after(li), true);
  $('b-sound').onclick = () => { save.sound = !save.sound; keep(); sound(); if (save.sound && wood) wood.pawn(); };
  $('b-music').onclick = () => { save.music = !save.music; keep(); sound(); music(); };

  // ---------- swipe, tap, keys ----------
  const v = new T.Vector3(), px = (n, mid) => { (mid ? v.set(0, 0, (stage.whole[0].z + stage.whole[1].z) / 2) : v.copy(stage.pos(n))).setY(.1).project(cam); return [(v.x + 1) / 2 * innerWidth, (1 - v.y) / 2 * innerHeight]; };
  // The step whose direction on screen is closest to a swipe or an arrow key, whichever way the board is turned.
  const towards = (dx, dy) => { const [x, y] = px(s.p), len = Math.hypot(dx, dy); let best = .6, to = -1; stage.B.nodes[s.p].n.forEach(n => { if (n < 0) return; const [a, b] = px(n), c = ((a - x) * dx + (b - y) * dy) / len / Math.hypot(a - x, b - y); if (c > best) { best = c; to = n; } }); if (to >= 0) act({ to }); };
  let down = null, grip = null; const fingers = new Map();
  const V = $('view'), two = () => { const [a, b] = [...fingers.values()]; return { d: Math.hypot(a[0] - b[0], a[1] - b[1]), r: Math.atan2(b[1] - a[1], b[0] - a[0]), x: (a[0] + b[0]) / 2, y: (a[1] + b[1]) / 2 }; };
  // Is this point of the screen on the floor, off the board and its box?
  const ray = new T.Raycaster(), hit = new T.Vector3(), ground = new T.Plane(new T.Vector3(0, 1, 0), 0);
  const offBoard = (x, y) => { ray.setFromCamera({ x: x / innerWidth * 2 - 1, y: 1 - y / innerHeight * 2 }, cam); if (!ray.ray.intersectPlane(ground, hit)) return true; const m = stage.w / 2 + .45, c = (stage.whole[0].z + stage.whole[1].z) / 2; return Math.abs(hit.x) > m || Math.abs(hit.z - c) > m; };
  let floor = null, held = 0;
  V.oncontextmenu = e => e.preventDefault();
  V.onpointerdown = e => {
    endIntro();
    fingers.set(e.pointerId, [e.clientX, e.clientY]); try { V.setPointerCapture(e.pointerId); } catch {}
    if (fingers.size === 2) { down = null; grip = two(); } else if (e.button === 2) grip = { mouse: 1, x: e.clientX, y: e.clientY }; else if (fingers.size === 1) { down = [e.clientX, e.clientY]; held = performance.now(); floor = offBoard(...down) ? { side: e.clientY > px(s.p, 1)[1] ? -1 : 1 } : null; }
  };
  V.onpointermove = e => {
    if (!fingers.has(e.pointerId)) return; fingers.set(e.pointerId, [e.clientX, e.clientY]); if (!stage) return;
    // One finger on the floor turns the board like a turntable; up and down tilts it.
    if (floor && down && !grip && Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 8) { grip = { mouse: 1, side: floor.side, x: e.clientX, y: e.clientY }; down = null; }
    // On the board a quick flick is a step; a slower drag that did not begin at David looks around.
    if (down && !grip && !floor && !s.aim && performance.now() - held > 260 && Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 10) { const [a, b] = px(s.p); if (Math.hypot(down[0] - a, down[1] - b) > 80) { grip = { mouse: 1, x: e.clientX, y: e.clientY }; down = null; } }
    if (!grip) return;
    if (grip.mouse) { const base = ANGLES[view.i][1]; view.yaw += (e.clientX - grip.x) * .0065 * (grip.side || -1); view.tilt = clamp(view.tilt + (e.clientY - grip.y) * .0045, .2 - base, 1.5 - base); grip.x = e.clientX; grip.y = e.clientY; look(); return; }
    if (fingers.size !== 2) return;
    const q = two(); let turn = q.r - grip.r; if (turn > Math.PI) turn -= 2 * Math.PI; if (turn < -Math.PI) turn += 2 * Math.PI;
    zoomTo(view.zoom * q.d / Math.max(20, grip.d)); view.yaw += turn; slidePx(q.x - grip.x, q.y - grip.y); grip = q; look();
  };
  const lift = e => { fingers.delete(e.pointerId); if (grip && !fingers.size) { grip = null; letGo(); } };
  V.onpointercancel = e => { lift(e); down = null; };
  V.onpointerup = e => {
    const was = down; down = null; lift(e); if (!was || mode !== 'play' || s.over) return;
    const dx = e.clientX - was[0], dy = e.clientY - was[1];
    if (Math.hypot(dx, dy) > 24 && !s.aim) return towards(dx, dy);
    const list = s.aim ? Engine.targets(L, s) : stage.B.nodes[s.p].n.filter(n => n >= 0); let best = Math.max(48, 34 * view.zoom), to = -1;
    list.forEach(n => { const [a, b] = px(n), d = Math.hypot(a - e.clientX, b - e.clientY); if (d < best) { best = d; to = n; } });
    if (to >= 0) return act(s.aim ? { cast: to } : { to });
    // Not a step: a tap on a piece says what it does.
    let near = 46, k = ''; const look1 = (o, name) => { v.copy(o.position).setY(o.position.y + .6).project(cam); const d = Math.hypot((v.x + 1) / 2 * innerWidth - e.clientX, (1 - v.y) / 2 * innerHeight - e.clientY); if (d < near) { near = d; k = name; } };
    men.forEach((o, i) => { if (!s.g[i].z) look1(o, s.g[i].t); }); if (!L.follow) flock.forEach(o => look1(o, 'lamb')); const c = Cards.PIECE.find(q => q.k === k); if (c) { $('tip').textContent = `${c.title}: ${c.text}`; piece('pawn', 0, me); }
  };
  V.addEventListener('wheel', e => { e.preventDefault(); zoomTo(view.zoom * Math.exp(-e.deltaY * .0015)); look(); }, { passive: false });
  addEventListener('keydown', e => {
    if (mode !== 'play' || s.over) return;
    const d = ['ArrowUp', 'ArrowRight', 'ArrowDown', 'ArrowLeft'].indexOf(e.key), k = e.key.toLowerCase();
    if (d >= 0) {
      e.preventDefault();
      if (!s.aim) return towards([0, 1, 0, -1][d], [-1, 0, 1, 0][d]);
      const t = Engine.targets(L, s); pick = (pick + (d === 1 || d === 2 ? 1 : t.length - 1) + t.length) % t.length; hintAct = { cast: t[pick] }; mark(); // arrows choose, Enter throws
    } else if (e.key === 'Enter' && s.aim && hintAct && document.activeElement?.tagName !== 'BUTTON') act(hintAct);
    else if (k === 'u') restore(); else if (k === 'r') start(li); else if (k === 'h') hint(); else if (k === 'v') nextAngle(); else if (k === '+' || k === '=') { zoomTo(view.zoom * 1.35); look(); } else if (k === '-') { zoomTo(view.zoom / 1.35); look(); }
  });

  // ---------- camera ----------
  // The camera stays close: it shows NEAR stops across, and travels with David without passing the edge of the board. Pinching out shows the whole board.
  const NEAR = 3.7; let pane = null, lean = 0;
  // The camera leans over the side of the board David is on, and swings across when he crosses. Let go of the board and it glides back to him.
  const sway = () => { const B = stage.B, x = B.nodes[s.p].x, m = (B.W - 1) / 2; if (!lean) lean = -1; if (x >= m + 1) lean = 1; else if (x <= m - 1) lean = -1; return lean; };
  const letGo = () => { view.yaw = view.tilt = view.x = view.z = 0; view.zoom = 1; view.free = false; if (stage && mode === 'play') look(); };
  const big = () => stage && mode !== 'title' && (stage.B.W > NEAR || stage.B.H > NEAR);
  function closeUp() {
    const B = stage.B, at = B.nodes[s.p], S = 1.6, w = Math.min(B.W, NEAR), h = Math.min(B.H, NEAR), go = (o, p, n, v) => { const m = (n - v) / 2, c = p - (n - 1) / 2, k = .35; return clamp(o === null ? c : clamp(o, c - k, c + k), -m, m); };
    pane = { x: go(pane && pane.x, at.x, B.W, w), y: go(pane && pane.y, at.y, B.H, h) };
    const cx = pane.x * S, cz = pane.y * S, a = (w - 1) / 2 * S + .68, b = (h - 1) / 2 * S + .68, up = Math.max(0, stage.pos(s.p).y), P = [];
    for (const q of [-1, 1]) P.push(new T.Vector3(cx + q * a, up * .5, cz + b), new T.Vector3(cx + q * a, up * .5, cz - b), new T.Vector3(cx + q * (a - .4), 1.6 + up * .5, cz - b + .7));
    return [P, cx];
  }
  // A level opens low and close on what David must reach, flies over the board to him, and then the path draws itself from his feet. A touch skips it.
  let intro = null;
  const drawPath = k => stage.road.forEach(o => { const q = o.geometry, n = q.index ? q.index.count : q.attributes.position.count; q.setDrawRange(0, k >= 1 ? Infinity : Math.floor(n * Math.max(0, k) / 3) * 3); });
  function opening() {
    const B = stage.B, gi = L.guards.findIndex(q => q[0] === 'g'), at = gi >= 0 ? men[gi].position : B.exit >= 0 ? stage.pos(B.exit) : null; if (calm || !at) return;
    const from = { yaw: 0, tilt: .4, dist: 15, x: at.x * .9, z: at.z + .2, h: at.y + .7, ox: 0, oy: 0 }, eye = new T.Vector3(at.x, at.y + .5, at.z), way = at.x > 0 ? .42 : -.42, look1 = new T.Raycaster(), solid = []; for (const o of stage.g.children) if (o !== marks && o !== men[gi]) o.traverse(q => { if (q.isMesh && q.visible && !q.material.transparent) solid.push(q); });
    stage.g.updateMatrixWorld(true); // the first of these views with nothing standing in front of the goal
    for (const [y, t] of [[way, .4], [-way, .4], [way, .62], [-way, .62], [0, .8], [way, 1.05]]) { from.yaw = y; from.tilt = t; setCam(from); look1.set(cam.position, eye.clone().sub(cam.position).normalize()); look1.far = cam.position.distanceTo(eye) - 1; if (!look1.intersectObjects(solid, false).length) break; }
    intro = { t: 0, from }; now = { ...from }; marks.visible = false; drawPath(0); ease3(1);
  }
  function endIntro() { if (!intro) return; intro = null; marks.visible = true; drawPath(1); }
  function playIntro(time) {
    if (mode !== 'play') return ease3(1); intro.t ||= time; marks.visible = false; const t = (time - intro.t) / 1000, k = clamp((t - 1) / 2.6, 0, 1), e = k * k * k * (k * (k * 6 - 15) + 10);
    for (const q in goal) now[q] = intro.from[q] + (goal[q] - intro.from[q]) * e; drawPath((t - 3) / 1.1); ease3(1); if (t > 4.1) endIntro();
  }
  function aim(points, x = 0) { // the closest view at this angle that keeps the given points clear of the words on screen
    const w = innerWidth, h = innerHeight, cover = mode === 'title', [y0, p0] = ANGLES[cover ? 0 : view.i], yaw = (cover || view.i ? y0 : Math.abs(y0) * sway()) + view.yaw, tilt = clamp(p0 + view.tilt, .2, 1.5);
    const topPx = cover ? h * .2 : h < 560 ? 60 : 116, botPx = cover ? 205 : h < 560 ? 90 : 175, lo = -1 + 2 * botPx / h, hi = 1 - 2 * topPx / h;
    const zs = points.filter(p => p.y > -1 || cover).map(p => p.z), z = (Math.min(...zs) + Math.max(...zs)) / 2; cam.aspect = w / h; cam.clearViewOffset();
    for (let dist = 7; ; dist *= 1.02) {
      setCam({ yaw, tilt, dist, x, z });
      const q = points.map(p => p.clone().project(cam)), xs = q.map(p => p.x), ys = q.map(p => p.y), a = Math.min(...xs), b = Math.max(...xs), c = Math.min(...ys), e = Math.max(...ys);
      if ((b - a < 1.97 && e - c < hi - lo) || dist > 110) return { yaw, tilt, dist, x, z, h: 0, ox: (a + b) / 4 * w, oy: -((c + e) / 2 - (hi + lo) / 2) / 2 * h };
    }
  }
  function setCam(v) { const c = Math.cos(v.tilt), h = v.h || 0; cam.position.set(v.x + Math.sin(v.yaw) * c * v.dist, h + Math.sin(v.tilt) * v.dist, v.z + Math.cos(v.yaw) * c * v.dist); cam.lookAt(v.x, h, v.z); cam.updateMatrixWorld(); }
  function look() { // where the camera should be heading; frame() eases it there
    const out = mode === 'title' ? [] : s.g.flatMap((g, i) => { if (!g.z || g.t === 'g') return []; const p = bed(i); return [new T.Vector3(p.x + .2, Pieces.FLOOR, p.z + .55), new T.Vector3(p.x - 1.7, Pieces.FLOOR + .5, p.z - .3)]; }); // keep the sleepers on the floor in view
    const near = big() && view.zoom > .8, g = near ? aim(...closeUp()) : aim(mode === 'title' ? stage.whole : [...stage.play, ...out]), lim = stage.w / 2;
    if (mode !== 'title') {
      g.dist /= big() && !near ? clamp(view.zoom / .8, .7, 1) : view.zoom;
      if (view.zoom > 1.25 && !view.free) { const p = stage.pos(s.p); view.x = p.x - g.x; view.z = p.z - g.z; } // close up, the camera stays with David
      else if (view.zoom <= 1.25 && !view.free) view.x = view.z = 0;
      view.x = clamp(view.x, -lim, lim); view.z = clamp(view.z, -lim, lim); g.x += view.x; g.z += view.z;
    }
    goal = g; if (!now || calm) now = { ...g }; if (!intro) ease3(1);
  }
  function ease3(k) { if (k < 1) for (const q in goal) now[q] += (goal[q] - now[q]) * k; setCam(now); scene.fog.near = now.dist * 1.15 + 3; scene.fog.far = now.dist * 1.7 + 24; cam.setViewOffset(innerWidth, innerHeight, now.ox, now.oy, innerWidth, innerHeight); cam.updateProjectionMatrix(); }
  const zoomTo = z => { view.zoom = clamp(z, .5, 2.8); };
  function slidePx(dx, dy) { const u = goal.dist * 2 * Math.tan(12 * Math.PI / 180) / innerHeight, c = Math.cos(goal.yaw), n = Math.sin(goal.yaw), f = dy * u / Math.sin(goal.tilt); view.x -= dx * u * c + f * n; view.z -= -dx * u * n + f * c; view.free = true; }
  function nextAngle() { view.i = (view.i + 1) % ANGLES.length; view.yaw = view.tilt = 0; view.zoom = Math.max(1, view.zoom); look(); }
  const size = () => { R.setSize(innerWidth, innerHeight, false); Pieces.px.value = R.domElement.height / 2 / Math.tan(Math.PI / 15); if (stage) { now = null; look(); } };
  addEventListener('resize', size);

  // Quiet life around the board: crickets by night, birds by day, the fire and the stream.
  setInterval(() => { if (!wood || !save.sound || document.hidden || mode !== 'play' || ac.state !== 'running') return; const pan = Math.random() * 1.2 - .6; if (Math.random() < (stage.day ? .16 : .34)) wood[stage.day ? 'bird' : 'cricket'](pan); if (stage.lit && Math.random() < .7) wood.crackle(0); if (L.brook) wood.brook(-.2); if (L.fold && Math.random() < .03) wood.bleat(0, pan, .3); }, 520);

  let shake = 0, last = 0, beat = 0, slow = 17, since = 0, gear = 0;
  function frame(time) {
    requestAnimationFrame(frame);
    if (document.hidden || mode === 'levels' || mode === 'deck') return;
    // If a phone can't keep up, draw a little less sharply, then without the glow, rather than stutter.
    if (time - last < 250 && mode === 'play') { slow = slow * .97 + (time - last) * .03; if (++since > 110 && slow > 25 && gear < 3) { gear++; since = 0; slow = 17; if (gear < 3) { R.setPixelRatio(Math.min(devicePixelRatio || 1, gear === 1 ? 1.6 : 1.25)); R.setSize(innerWidth, innerHeight, false); Pieces.px.value = R.domElement.height / 2 / Math.tan(Math.PI / 15); } } }
    for (const t of [...tweens]) { const k = Math.min(1, (time - t.t0) / t.dur); if (k < 0) continue; t.fn(k); if (k >= 1) { tweens.splice(tweens.indexOf(t), 1); t.end?.(); } }
    if (intro && goal) playIntro(time); else if (goal && !calm) { ease3(Math.min(.999, 1 - Math.exp(-Math.min(.1, (time - last) / 1000) * (grip ? 9 : 3.4)))); } last = time;
    if (!calm) {
      const u = time / 1000;
      stage.live.forEach((o, i) => { if (o.userData.tick) return o.userData.tick(u); const f = 1 + Math.sin(u * 9 + i * 2) * .06 + Math.sin(u * 23 + i) * .05; if (o.userData.flame) o.userData.flame.scale.setScalar(f); o.userData.base ??= o.userData.light.intensity; o.userData.light.intensity = o.userData.base * f; });
      if (stage.jar?.visible && !s.item) stage.jar.rotation.y = u; if (!tweens.length) for (const n in stage.fetch || {}) stage.fetch[n].position.y = .05 + (.5 + .5 * Math.sin(u * 2.4 + +n)) * .05;
      dust.userData.tick(u); if (tweens.length === 0) me.scale.y = 1 + Math.sin(u * 2.1) * .008;
      if (!tweens.length) flock.forEach((o, i) => { const f = s.f[i]; if (f.k === -2) return; const h = Math.max(0, Math.sin(u * 1.1 + i * 2.6) - .93) / .07; o.position.y = .05 + (f.k === -1 && s.over !== 'taken' ? Math.abs(Math.sin(u * 9)) * h * .12 : 0); o.scale.y = 1 + Math.sin(u * 3 + i) * .01; }); // a waiting lamb skips to be noticed
      men.forEach((o, i) => { if (s.g[i].t === 'g' && s.g[i].z) return; // awake: a small breath. Asleep: a slow deep one, with a few Zs drifting up
        const z = s.g[i].z && o.userData.down !== null; if (s.g[i].z) { const b = 1 + Math.sin(u * 1.5 + i) * .014; o.scale.set(1, 1, z ? b : 1); } else o.scale.set(1, 1 + Math.sin(u * 2.3 + i * 1.7) * .008, 1); // wood does not breathe
        zzz[i].forEach((q, j) => { q.visible = !!z && !beast(s.g[i].t) && !L.slain; if (!q.visible) return; const k = (u * .22 + j / 3 + i * .19) % 1; q.position.set(o.position.x - 1.35 + Math.sin(k * 5 + i) * .1 + k * .2, Pieces.FLOOR + .55 + k * 1.1, o.position.z - .42); q.scale.setScalar(.16 + k * .2); q.material.opacity = Math.sin(k * Math.PI) * .9; });
      });
      marks.userData.pulse?.forEach(([m, b]) => { m.scale.setScalar(b * (1 + Math.sin(u * 4) * .06)); });
    }
    if (shake > .01) { shake *= .9; cam.position.y += Math.sin(time * .09) * shake * .16; cam.position.x += Math.sin(time * .07) * shake * .1; }
    R.shadowMap.autoUpdate = false; R.shadowMap.needsUpdate = tweens.length > 0 || beat++ % 5 === 0; // shadows are redrawn every frame only while a piece moves
    if (crowned && crowned.visible !== (mode === 'title')) { const t = crowned.visible = mode === 'title'; me.children.forEach(o => { if (o !== crowned) o.visible = !t && o === me.children[0]; }); if (!t) dress(); } // the king greets you on the title screen only
    if (me) { KingDavid.move(me, time, calm); men.forEach((o, i) => KingDavid.move(o, time, calm || s.g[i].z || s.g[i].t === 'g', .25, .42)); }
    { if (stage.wet === undefined) { stage.wet = null; stage.g.traverse(o => { if (o.userData.polish) stage.wet = o; }); } if (stage.wet) planks.userData.polish.mirOn.value = 0; light.mirror(scene, cam, stage.wet || planks, tweens.length > 0, gear < 1); } // water when there is water, otherwise the polished floor
     R.render(scene, cam); if (gear < 2) { const fires = stage.live.filter(o => o.userData.light); light.update(scene, cam, moon, fires, tweens.length > 0); lens.apply(cam, fires, light); }
  }

  // ---------- begin; a new version of the page puts you back where you were ----------
  const begin = d => {
    R.setSize(innerWidth, innerHeight, false); Pieces.px.value = R.domElement.height / 2 / Math.tan(Math.PI / 15);
    sound(); show('title');
    if (d && d.mode && d.mode !== 'title' && d.mode !== 'levels' && d.mode !== 'deck' && LEVELS[d.li] && Cast.here(cast(d.li))) { show(''); open(d.li, d.acts || []); } else open(first);
    requestAnimationFrame(frame);
  };
  window.claude?.hot?.snapshot(() => ({ li, acts, mode }));
  const enter = () => window.claude?.hot?.ready ? window.claude.hot.ready(begin) : begin(window.claude?.hot?.data ?? {});
  const first = Math.min(save.last || 0, LEVELS.length - 1);
  bring(['king', ...cast(first)], () => { enter(); ahead(first); }); // the king for the title screen, and the people of the level that lies behind it
}
