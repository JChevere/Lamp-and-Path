// The three Davids of the story, each in the first David's stance: the shepherd boy, the grown man before he was king, and the king.
// Nothing in the levels so far happens after his crowning, so the king stands on the title screen only.
(() => {
  const T = THREE, was = KingDavid.piece, all = { young: YoungFigure, grown: GrownFigure, king: KingFigure }; let metal;
  KingDavid.whole = () => all.young.ready && all.grown.ready && all.king.ready;
  KingDavid.loadAll = () => Promise.all(Object.values(all).map(f => f.load()));
  const part = (g, x, y, z, r = [0, 0, 0]) => { const m = new T.Mesh(g, metal ||= new T.MeshStandardMaterial({ color: '#d29a58', roughness: .5, metalness: .35, envMapIntensity: 1.5, flatShading: true, side: T.DoubleSide })); m.position.set(x, y, z); m.rotation.set(...r); m.castShadow = m.receiveShadow = true; return m; };
  // Goliath's sword, far too long for a boy.
  const sword = () => { const g = new T.Group(); g.add(part(new T.CylinderGeometry(.075, .085, .95, 4).scale(1, 1, .34), 0, .62, 0), part(new T.ConeGeometry(.075, .2, 4).scale(1, 1, .34), 0, 1.19, 0), part(new T.CylinderGeometry(.034, .034, .34, 6).rotateZ(Math.PI / 2), 0, .13, 0), part(new T.CylinderGeometry(.027, .027, .24, 6), 0, 0, 0), part(new T.IcosahedronGeometry(.05, 0), 0, -.14, 0)); g.position.set(-.262, .41, .185); g.rotation.set(.12, 0, .3); return [g]; };
  KingDavid.piece = (withSpear, how = '') => {
    if (!KingDavid.whole()) return was(withSpear, how === 'king' ? '' : how);
    const g = new T.Group(), b = new T.Group(), f = how === 'king' ? all.king : how === 'young' || how === 'armour' || how === 'sword' ? all.young : all.grown;
    b.add(f.pawn(), ...(how === 'sword' ? sword() : [])); b.scale.setScalar(1.1); b.position.y = .004; b.userData.front = true; g.add(b); return g;
  };
})();
