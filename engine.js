// Rules of the game, with no drawing in it. Used by the page and by the level solver.
// Directions: 0 up, 1 right, 2 down, 3 left.
const Engine = (() => {
  const DX = [0, 1, 0, -1], DY = [-1, 0, 1, 0];
  const cache = new WeakMap();

  // Map text: even rows/columns are places, odd ones are the links between them.
  // S start, E goal, o plain, r stones, b brush, j treasure, h harp, c something that must be fetched, a where the armour comes off, d a lion's den. T tent, F fire, P palm, K rocks are scenery.
  function parse(L) {
    if (cache.has(L)) return cache.get(L);
    const rows = L.map, H = (rows.length + 1) / 2, W = Math.max(...rows.map(r => (r.length + 1) >> 1));
    const at = (r, c) => (rows[r] || '')[c] || ' ';
    const nodes = [], id = {}, props = [];
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const k = at(y * 2, x * 2);
      if ('SEorbjhcad'.includes(k)) { id[x + ',' + y] = nodes.length; nodes.push({ x, y, k, n: [-1, -1, -1, -1] }); }
      else if (k !== ' ' && k !== '.') props.push({ x, y, k });
    }
    nodes.forEach(o => {
      for (let d = 0; d < 4; d++) {
        const c = at(o.y * 2 + DY[d], o.x * 2 + DX[d]);
        const to = id[(o.x + DX[d]) + ',' + (o.y + DY[d])];
        if ((c === '-' || c === '|') && to !== undefined) o.n[d] = to;
      }
    });
    const B = { W, H, nodes, id, props, start: nodes.findIndex(n => n.k === 'S'), exit: nodes.findIndex(n => n.k === 'E'),
      den: nodes.findIndex(n => n.k === 'd'), fetch: nodes.map((n, i) => n.k === 'c' ? i : -1).filter(i => i >= 0), harps: nodes.map((n, i) => n.k === 'h' ? i : -1).filter(i => i >= 0),
      flock: (L.flock || []).map(([x, y]) => id[x + ',' + y]), stones: nodes.map((n, i) => n.k === 'r' ? i : -1).filter(i => i >= 0) };
    // Distance tables, for guards walking to a noise.
    B.dist = nodes.map((_, s) => {
      const D = nodes.map(() => 99), q = [s]; D[s] = 0;
      while (q.length) { const a = q.shift(); for (const b of nodes[a].n) if (b >= 0 && D[b] === 99) { D[b] = D[a] + 1; q.push(b); } }
      return D;
    });
    cache.set(L, B);
    return B;
  }

  // Beasts are guards too. 'l' is a lion: he walks towards the nearest lamb, one step for each of yours, along his red place.
  // 'b' is a bear: he stands his ground and turns a quarter to the right after every step, watching the place in front of him.
  // Lambs (f) wait where they are (k -1) until David reaches them, then follow in his footsteps, one behind the other.
  // Where the board has a den, a lion who reaches a lamb carries it off (c is the lamb he holds, k -2). Strike him before he gets home and the lamb is free.
  // 'a' is an archer: he stands still and sees along the whole straight path in front of him. 'g' is Goliath: he sees the same way,
  // turns to face David after every step, and falls only to a stone, and only when nobody stands beside him.
  // q: turns a guard goes on listening to the harp, neither moving nor watching.
  // Guard: t = 's' stands still, 'p' walks a beat, 't' turns about every step.
  // n place, d facing, a place he is walking to check (-1 none), z asleep
  function init(L) {
    const B = parse(L);
    const s = { p: B.start, f: B.flock.map(n => ({ n, k: -1, w: 0 })), h: [B.start], g: L.guards.map(([t, x, y, d, c = -1]) => ({ t, n: B.id[x + ',' + y], d, a: -1, z: 0, c, q: 0 })), got: 0, sung: 0, heavy: L.heavy ? 1 : 0,
      used: 0, cards: 0, hid: 0, swift: 0, item: 0, slept: 0, moves: 0, aim: 0, over: '' };
    s.g.forEach(g => { if (g.c >= 0) { s.f[g.c].k = -2; s.f[g.c].n = g.n; } stalk(B, s, g); if (g.t === 'g') face(B, s, g); }); return s;
  }
  const clone = s => ({ ...s, h: s.h.slice(), f: s.f.map(f => ({ ...f })), g: s.g.map(g => ({ ...g })) });
  const near = (B, a, b, r) => Math.max(Math.abs(B.nodes[a].x - B.nodes[b].x), Math.abs(B.nodes[a].y - B.nodes[b].y)) <= r;
  const targets = (L, s) => { const B = parse(L); return B.nodes.map((_, i) => i).filter(i => i !== s.p && near(B, i, s.p, 2)); };

  function step(B, from, to) { // first direction on a shortest way
    for (let d = 0; d < 4; d++) { const b = B.nodes[from].n[d]; if (b >= 0 && B.dist[to][b] === B.dist[to][from] - 1) return d; }
    return -1;
  }

  function stalk(B, s, g) { // a lion turns towards the nearest lamb
    if (g.t !== 'l' || g.z || g.a >= 0) return; if (g.c >= 0) { const d = step(B, g.n, B.den); if (d >= 0) g.d = d; return; } let best = 99;
    s.f.forEach(f => { const q = f.k === -2 ? 0 : B.dist[f.n][g.n]; if (q && q < best) { best = q; g.d = step(B, g.n, f.n); } });
  }
  function face(B, s, g) { const dx = B.nodes[s.p].x - B.nodes[g.n].x, dy = B.nodes[s.p].y - B.nodes[g.n].y; if (Math.abs(dx) > Math.abs(dy)) g.d = dx > 0 ? 1 : 3; else if (Math.abs(dy) > Math.abs(dx)) g.d = dy > 0 ? 2 : 0; }
  // The places a guard is watching.
  function watch(B, g) {
    if (g.z || g.q || g.c >= 0) return []; const n = B.nodes[g.n].n;
    if (g.t === 'a' || g.t === 'g') { const out = []; for (let v = n[g.d]; v >= 0; v = B.nodes[v].n[g.d]) out.push(v); return out; }
    return n[g.d] >= 0 ? [n[g.d]] : [];
  }
  const prey = (B, s, ev) => {
    if (s.over) return true;
    for (let i = 0; i < s.g.length; i++) {
      const g = s.g[i]; if (g.t !== 'l' || g.z) continue;
      if (g.c < 0) { const j = s.f.findIndex(f => f.n === g.n && f.k !== -2); if (j >= 0) { if (B.den < 0) { s.over = 'taken'; ev.push({ e: 'taken', i, j }); return true; } g.c = j; g.a = -1; s.f[j].k = -2; s.f[j].w = 0; ev.push({ e: 'grab', i, j }); } }
      if (g.c >= 0) { s.f[g.c].n = g.n; if (g.n === B.den) { s.over = 'taken'; ev.push({ e: 'taken', i, j: g.c }); return true; } }
    }
    return false;
  };

  function route(L, s, i) { // the places a lion will cross on his way to the nearest lamb
    const B = parse(L), g = s.g[i], out = []; if (g.t !== 'l' || g.z || g.a >= 0) return out; let f = null, best = 99; if (g.c >= 0) f = { n: B.den }; else s.f.forEach(q => { const d = q.k === -2 ? 0 : B.dist[q.n][g.n]; if (d && d < best) { best = d; f = q; } });
    for (let n = g.n; f && n !== f.n;) { n = B.nodes[n].n[step(B, n, f.n)]; out.push(n); } return out;
  }

  function guardsAct(B, s, ev) {
    if (s.swift) { s.swift = 0; return; } // Swift feet: the guards miss this turn
    const hidden = B.nodes[s.p].k === 'b' || s.hid; s.hid = 0;
    if (!hidden) for (let i = 0; i < s.g.length; i++) {
      const g = s.g[i];
      if (watch(B, g).includes(s.p)) { s.over = 'seen'; ev.push({ e: 'seen', i }); return; }
    }
    s.g.forEach((g, i) => {
      if (g.z) return; if (g.q) { g.q--; return; }
      if (g.t === 'g') return face(B, s, g);
      if (g.a >= 0) {
        const d = step(B, g.n, g.a);
        g.d = d; g.n = B.nodes[g.n].n[d];
        if (g.n === g.a) { g.a = -1; if (g.t === 'p' && B.nodes[g.n].n[g.d] < 0) g.d = (g.d + 2) % 4; }
        else g.d = step(B, g.n, g.a);
      } else if (g.t === 'p') {
        if (B.nodes[g.n].n[g.d] >= 0) g.n = B.nodes[g.n].n[g.d];
        if (B.nodes[g.n].n[g.d] < 0) g.d = (g.d + 2) % 4;
      } else if (g.t === 'b') g.d = (g.d + 1) % 4;
      else if (g.t === 't') g.d = (g.d + 2) % 4;
      else if (g.t === 'l') { const to = B.nodes[g.n].n[g.d]; if (to >= 0 && to !== s.p) g.n = to; }
    });
    if (!prey(B, s, ev)) s.g.forEach(g => stalk(B, s, g));
  }

  // Help cards, each once per try: 0 Be still (the guards move, you wait), 1 Hidden (unseen for one step), 2 Swift feet (a free step).
  // act: { to } to walk, { cast } to throw a stone, { card } to play a help card. Returns null if not allowed, else { s, ev }.
  function play(L, s0, act) {
    const B = parse(L), s = clone(s0), ev = [];
    if (s.over) return null;
    if (act.card !== undefined) {
      if (s.aim || s.hid || s.swift || s.cards >> act.card & 1) return null;
      s.cards |= 1 << act.card; ev.push({ e: 'card', k: act.card });
      if (act.card === 0) guardsAct(B, s, ev); else if (act.card === 1) s.hid = 1; else s.swift = 1;
      return { s, ev };
    }
    if (s.aim) {
      if (act.cast === undefined || !targets(L, s).includes(act.cast)) return null;
      s.aim = 0;
      s.used |= 1 << B.stones.indexOf(s.p);
      const heard = [], giant = s.g.find(g => g.t === 'g' && !g.z && g.n === act.cast);
      if (giant) { const by = s.g.findIndex(g => g.t !== 'g' && !g.z && near(B, g.n, giant.n, 1)); if (by < 0) { giant.z = 1; s.slept++; } ev.push({ e: by < 0 ? 'fell' : 'block', i: by < 0 ? s.g.indexOf(giant) : by }); }
      s.g.forEach((g, i) => { if (!g.z && g.t !== 'g' && !g.q && g.c < 0 && !giant && g.n !== act.cast && near(B, g.n, act.cast, 1)) { g.a = act.cast; g.d = step(B, g.n, act.cast); heard.push(i); } });
      ev.push({ e: 'cast', to: act.cast, heard });
      guardsAct(B, s, ev);
      return { s, ev };
    }
    if (act.to === undefined || !B.nodes[s.p].n.includes(act.to) || s.g.some(g => g.t === 'g' && !g.z && g.n === act.to)) return null;
    s.p = act.to; s.moves++; s.h = [s.p, ...s.h].slice(0, s.f.length + 2);
    s.f.forEach(f => { if (f.k >= 0) { if (f.w) f.w--; else f.n = s.h[f.k + 1]; } });
    s.g.forEach((g, i) => { if (!g.z && g.n === s.p) { g.z = 1; g.a = -1; g.q = 0; if (g.c >= 0) { s.f[g.c].k = -1; s.f[g.c].n = s.p; g.c = -1; ev.push({ e: 'free', i }); } s.slept++; ev.push({ e: 'sleep', i }); } });
    if (prey(B, s, ev)) return { s, ev };
    s.f.forEach((f, i) => { if (f.k === -1 && f.n === s.p) { let k = 0; while (s.f.some(q => q.k === k)) k++; f.k = f.w = k; ev.push({ e: 'join', i }); } });
    const k = B.nodes[s.p].k;
    if (k === 'j' && !s.item) { s.item = 1; ev.push({ e: 'item' }); }
    if (k === 'c' && !(s.got >> B.fetch.indexOf(s.p) & 1)) { s.got |= 1 << B.fetch.indexOf(s.p); ev.push({ e: 'got', n: s.p }); }
    if (k === 'a' && s.heavy) { s.heavy = 0; ev.push({ e: 'light' }); }
    if (k === 'h' && !(s.sung >> B.harps.indexOf(s.p) & 1)) { s.sung |= 1 << B.harps.indexOf(s.p); const heard = []; s.g.forEach((g, i) => { if (!g.z && near(B, g.n, s.p, 2)) { g.q = 4; g.a = -1; heard.push(i); } }); ev.push({ e: 'sing', heard }); }
    if (k === 'E' && ready(L, s)) { s.over = 'won'; ev.push({ e: 'won' }); return { s, ev }; }
    if (k === 'r' && !(s.used >> B.stones.indexOf(s.p) & 1)) { s.aim = 1; ev.push({ e: 'aim' }); return { s, ev }; }
    guardsAct(B, s, ev); if (s.heavy && !s.over) guardsAct(B, s, ev); // in the king's armour he is slow: the others move twice
    return { s, ev };
  }

  // Has everything been done that opens the way out?
  const ready = (L, s) => s.f.every(f => f.k >= 0) && s.got === (1 << parse(L).fetch.length) - 1 && (!L.all || s.g.every(g => g.z)) && s.g.every(g => g.t !== 'g' || g.z || g.n !== parse(L).exit); // Goliath must fall if he stands in the way out

  const actions = (L, s) => s.aim ? targets(L, s).map(cast => ({ cast })) : parse(L).nodes[s.p].n.filter(b => b >= 0).map(to => ({ to }));
  const key = s => s.p + '|' + '|' + s.used + s.item + s.aim + s.hid + s.swift + s.aim + s.g.map(g => g.z ? 'z' : g.n + '.' + g.d + '.' + g.a + (g.c >= 0 ? 'c' + g.c : '') + (g.q ? 'q' + g.q : '')).join() + '/' + s.got + '.' + s.sung + '.' + s.heavy + (s.f.length ? '|' + s.f.map(f => f.n + '.' + f.k + '.' + f.w).join() + '|' + (s.f.some(f => f.k >= 0) ? s.h.slice(0, s.f.length + 1).join() : '') : '');

  // Fewest moves to the goal. want: '' any way, 'item' with the treasure, 'awake' with nobody put to sleep.
  function solve(L, s0, want = '', cap = 60000) {
    let layer = [{ s: s0, up: null, act: null }], seen = new Set([key(s0)]), caught = 0;
    while (layer.length) {
      const next = [];
      for (let qi = 0; qi < layer.length; qi++) {
        const q = layer[qi];
        for (const act of actions(L, q.s)) {
          const r = play(L, q.s, act);
          if (!r) continue;
          if (r.s.over && r.s.over !== 'won') { caught++; continue; }
          if (want === 'awake' && r.s.slept) continue;
          const node = { s: r.s, up: q, act };
          if (r.s.over === 'won') {
            if (want === 'item' && !r.s.item) continue;
            const path = []; for (let a = node; a.up; a = a.up) path.unshift(a.act);
            return { moves: r.s.moves, path, seen: seen.size, caught };
          }
          const k = key(r.s);
          if (seen.has(k)) continue;
          seen.add(k);
          if (seen.size > cap) return null;
          (act.cast !== undefined ? layer : next).push(node); // a throw costs no move
        }
      }
      layer = next;
    }
    return null;
  }
  return { watch, ready, route, parse, init, play, solve, targets, actions, DX, DY };
})();
if (typeof module !== 'undefined') module.exports = Engine;
