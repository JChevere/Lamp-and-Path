// The three Davids of the story, each in the first David's stance: the shepherd boy, the grown man before he was king, and the king.
// Nothing in the levels so far happens after his crowning, so the king stands on the title screen only.
const KingDavid = (() => {
  const T = THREE, me = {}, all = { young: YoungFigure, grown: GrownFigure, king: KingFigure }; let metal;
  me.which = how => how === 'king' ? all.king : how === 'young' || how === 'armour' || how === 'sword' ? all.young : all.grown;
  const part = (g, x, y, z, r = [0, 0, 0]) => { const m = new T.Mesh(g, metal ||= new T.MeshStandardMaterial({ color: '#d29a58', roughness: .5, metalness: .35, envMapIntensity: 1.5, flatShading: true, side: T.DoubleSide })); m.position.set(x, y, z); m.rotation.set(...r); m.castShadow = m.receiveShadow = true; return m; };
  // Goliath's sword, far too long for a boy.
  const sword = () => { const g = new T.Group(); g.add(part(new T.CylinderGeometry(.075, .085, .95, 4).scale(1, 1, .34), 0, .62, 0), part(new T.ConeGeometry(.075, .2, 4).scale(1, 1, .34), 0, 1.19, 0), part(new T.CylinderGeometry(.034, .034, .34, 6).rotateZ(Math.PI / 2), 0, .13, 0), part(new T.CylinderGeometry(.027, .027, .24, 6), 0, 0, 0), part(new T.IcosahedronGeometry(.05, 0), 0, -.14, 0)); g.position.set(-.262, .41, .185); g.rotation.set(.12, 0, .3); return [g]; };
  me.piece = (withSpear, how = '') => {
    const f = me.which(how); if (!f.ready) return null;
    const g = new T.Group(), b = new T.Group(); b.add(f.pawn(), ...(how === 'sword' ? sword() : [])); b.scale.setScalar(1.1); b.position.y = .004; b.userData.front = true; g.add(b); return g;
  };
  // The lean is a small spring: it follows his speed along the way he faces, and tips him about the rim of his foot so that he never sinks into the board.
  me.move = (at, now, still, most = .24, rim = .34) => {
    const u = at.userData, p = at.position, dt = Math.max(0, Math.min(50, now - (u.t || now))); u.t = now; u.x ??= p.x; u.z ??= p.z; const dx = p.x - u.x, dz = p.z - u.z; u.x = p.x; u.z = p.z; u.a ||= 0; u.va ||= 0; u.b ||= 0; u.vb ||= 0; if (!dt) return;
    const far = still || Math.hypot(dx, dz) > 1.2, s = Math.sin(at.rotation.y), c = Math.cos(at.rotation.y), lim = v => Math.max(-most, Math.min(most, v / dt * 30)), to = far ? 0 : lim(dx * s + dz * c), side = far ? 0 : lim(dx * c - dz * s);
    for (let i = 0, h = dt / 5 / 1000; i < 5; i++) { u.va += ((to - u.a) * 420 - u.va * 19) * h; u.a += u.va * h; u.vb += ((side - u.b) * 420 - u.vb * 19) * h; u.b += u.vb * h; }
    for (const k of at.children) { const b = k.userData.whole ? k : k.children[0]; if (b && (b.userData.front || b.userData.whole)) { b.rotation.set(u.a, 0, -u.b); b.position.y = Math.sin(Math.min(.3, Math.hypot(u.a, u.b))) * rim; } }
  };
  return me;
})();
