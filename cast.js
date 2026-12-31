// The cast: every carved character's shape and picture lives in its own file in carved/, and is fetched only when a level needs it.
const Cast = (() => {
  const me = { missed: new Set() }, box = {};
  const raw = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
  // Numbers are stored as small steps from the one before, high and low halves apart, because that packs far smaller. (hair/slim.py writes them.)
  const steps = (s, w, wide) => { const b = raw(s), n = wide ? b.length / 2 : b.length, o = wide ? new Uint16Array(n) : new Uint8Array(n); for (let i = 0; i < n; i++) { const z = wide ? b[i] << 8 | b[n + i] : b[i]; o[i] = (z >> 1 ^ -(z & 1)) + (i < w ? 0 : o[i - w]); } if (wide) for (let i = 0; i < n; i++) o[i] <<= 3; return new Uint8Array(o.buffer); };
  const faces = (s, big) => { const b = raw(s), n = b.length / 2, o = new (big ? Uint32Array : Uint16Array)(n); let top = 0; for (let i = 0; i < n; i++) { const z = b[i] << 8 | b[n + i]; o[i] = top - z; if (!z) top++; } return new Uint8Array(o.buffer); };
  me.give = (name, d) => { box[name] = d; };
  me.bytes = b => b;
  const fetchOne = name => new Promise((ok, no) => { const e = document.createElement('script'); e.src = 'carved/' + name + '.js'; e.onload = () => { e.remove(); const d = box[name]; delete box[name]; d ? ok({ ...d, p: steps(d.p, 3, true), n: steps(d.n, 3), u: steps(d.u, 2, true), t: faces(d.t, d.big), ...(d.m ? { m: steps(d.m, 1) } : {}) }) : no(); }; e.onerror = () => { e.remove(); no(new Error('not fetched: ' + name)); }; document.head.append(e); });
  me.get = name => fetchOne(name).catch(() => new Promise(r => setTimeout(r, 900)).then(() => fetchOne(name))); // a weak signal gets a second chance
  me.piece = name => { let on = false; return { get ready() { if (!on) me.missed.add(name); return on; }, set ready(v) { on = v; }, get here() { return on; } }; };
  me.once = (load, D) => { let going = null; return () => going ||= load().then(() => { D.col = D.nor = ''; }, e => { going = null; throw e; }); };
  const all = () => ({ young: YoungFigure, grown: GrownFigure, king: KingFigure, soldier: Soldier, goldguard: GoldGuard, violet: VioletGuard, greenarcher: GreenArcher, philred: PhilRed, philgold: PhilGold, philviolet: PhilViolet, goliath: GoliathW, robekit: RobeKit, saulkit: SaulKit, samuelkit: SamuelKit, michalkit: MichalKit, landkit: LandKit, roomkit: RoomKit, palacekit: PalaceKit, hillkit: HillKit, wildkit: WildKit, villagekit: VillageKit, frontierkit: FrontierKit, beastkit: BeastKit });
  // Who stands on a level's board.
  me.of = L => { const q = new Set(['landkit', L.who === 'young' || L.who === 'armour' || L.giant ? 'young' : 'grown']), kind = { s: L.army ? 'philred' : 'soldier', p: L.army ? 'philgold' : 'goldguard', t: L.army ? 'philviolet' : 'violet', a: 'greenarcher', g: 'goliath' };
    L.guards.forEach(g => kind[g[0]] && q.add(kind[g[0]])); const at = { samuel: 'samuelkit', michal: 'michalkit', throne: 'saulkit', saultent: 'saulkit', brothers: 'robekit' }[L.meet]; if (at) q.add(at); if (L.king) q.add('saulkit'); if (L.plan) { q.add('palacekit'); if (L.plan.hills) q.add('hillkit'); if (L.plan.village || L.plan.frontier) q.add('villagekit'); if (L.plan.frontier) q.add('frontierkit'); if (L.plan.wild || L.plan.village || L.plan.frontier) { q.add('hillkit'); q.add('wildkit'); q.add('landkit'); } } else if (L.land === "palace") q.add('roomkit'); if (L.follow === 'men') q.add('robekit'); if (L.fold || L.follow === 'donkey' || L.back?.includes('donkey') || L.guards.some(g => g[0] === 'l' || g[0] === 'b') || L.plan && /\b(K[1349]|G9)\b/.test(JSON.stringify(L.plan))) q.add('beastkit'); return [...q]; };
  me.faces = ['grown', 'soldier', 'goldguard', 'violet', 'greenarcher', 'goliath', 'robekit', 'saulkit', 'beastkit']; // the piece cards
  me.here = names => names.every(n => all()[n].here);
  me.bring = (names, tell) => { let n = 0; return Promise.all(names.map(k => all()[k].load().catch(e => console.warn(e?.message || 'a piece could not be fetched')).then(() => tell?.(++n, names.length)))); };
  return me;
})();
