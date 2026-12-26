// Small wooden parts cut offline (a spear, a sword, the donkey), unpacked here: points, faces, and the stain in the cuts.
const Carved = (() => {
  const T = THREE, bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)); let M;
  const rnd = s => () => ((s = Math.imul(s ^ s >>> 15, 2246822519) + 0x9e3779b9 | 0) >>> 0) / 4294967296;
  const wood = () => M ||= (() => {
    const W = 512, cv = document.createElement('canvas'), q = rnd(31); cv.width = cv.height = W; const x = cv.getContext('2d'); x.fillStyle = '#eeeae6'; x.fillRect(0, 0, W, W);
    for (let i = 0; i < 34; i++) { const a = i / 34 * W + q() * 7, b = (q() - .5) * 20; x.strokeStyle = `rgba(96,58,34,${.05 + q() * .1})`; x.lineWidth = 2 + q() * 5; x.beginPath(); for (const o of [-W, 0, W]) { x.moveTo(a + o, 0); x.bezierCurveTo(a + b + o, W * .33, a - b + o, W * .66, a + o, W); } x.stroke(); }
    for (let i = 0; i < 260; i++) { const a = q() * W, y = q() * W, l = 6 + q() * 26; x.strokeStyle = q() > .45 ? `rgba(60,32,20,${.08 + q() * .2})` : `rgba(255,250,240,${.1 + q() * .25})`; x.lineWidth = .6 + q() * .9; x.beginPath(); x.moveTo(a, y); x.lineTo(a + (q() - .5) * 2, y + l); x.stroke(); }
    const map = new T.CanvasTexture(cv); map.wrapS = map.wrapT = T.RepeatWrapping; map.colorSpace = T.SRGBColorSpace; map.anisotropy = 8;
    return new T.MeshStandardMaterial({ map, vertexColors: true, color: new T.Color(1.32, 1.3, 1.28), roughness: .66, envMapIntensity: .75 });
  })();
  // Sanded edges: broad flats keep their own light, and only the narrow facets along an edge roll from one to the next.
  function soft(P, I, n) {
    const F = new Float32Array(n), at = new Map(), N = new Float32Array(n * 3);
    for (let f = 0; f < n; f += 3) { const p = f * 3, ax = P[p + 3] - P[p], ay = P[p + 4] - P[p + 1], az = P[p + 5] - P[p + 2], bx = P[p + 6] - P[p], by = P[p + 7] - P[p + 1], bz = P[p + 8] - P[p + 2]; F[f] = ay * bz - az * by; F[f + 1] = az * bx - ax * bz; F[f + 2] = ax * by - ay * bx; for (let j = 0; j < 3; j++) { const k = I[f + j]; at.has(k) ? at.get(k).push(f) : at.set(k, [f]); } }
    for (let f = 0; f < n; f += 3) { const x = F[f], y = F[f + 1], z = F[f + 2], l = Math.hypot(x, y, z) || 1; for (let j = 0; j < 3; j++) { let a = 0, b = 0, c = 0; for (const g of at.get(I[f + j])) { const L = Math.hypot(F[g], F[g + 1], F[g + 2]) || 1; if ((F[g] * x + F[g + 1] * y + F[g + 2] * z) / l / L > .8) { a += F[g]; b += F[g + 1]; c += F[g + 2]; } } const m = Math.hypot(a, b, c) || 1, e = (f + j) * 3; N[e] = a / m; N[e + 1] = b / m; N[e + 2] = c / m; } }
    return N;
  }
  function figure(d, tones, dark = '#2a130c') { // tones: the main stain, bare wood, hair, trim
    const v = new Uint16Array(bytes(d.v).buffer), I = new Uint16Array(bytes(d.i).buffer), S = bytes(d.s), m = bytes(d.m), n = I.length, P = new Float32Array(n * 3), C = new Float32Array(n * 3), U = new Float32Array(n * 2), c = tones.map(t => new T.Color(t)), D = new T.Color(dark), k = new T.Color(), A = new T.Vector3(), B = new T.Vector3(), q = rnd(9);
    for (let f = 0; f < n; f += 3) {
      for (let j = 0; j < 3; j++) for (let a = 0; a < 3; a++) P[(f + j) * 3 + a] = v[I[f + j] * 3 + a] / 16000 - 1;
      const p = f * 3; A.set(P[p + 3] - P[p], P[p + 4] - P[p + 1], P[p + 5] - P[p + 2]); B.set(P[p + 6] - P[p], P[p + 7] - P[p + 1], P[p + 8] - P[p + 2]); A.cross(B).normalize(); const ax = Math.abs(A.x), ay = Math.abs(A.y), az = Math.abs(A.z);
      for (let j = 0; j < 3; j++) { const e = (f + j) * 3, s = S[I[f + j]] / 180; k.copy(c[m[f / 3]]); if (s < 1) k.lerp(D, (1 - s) * .92); else k.lerp(new T.Color('#fff0d8'), Math.min(.3, (s - 1) * .8)); C[e] = k.r; C[e + 1] = k.g; C[e + 2] = k.b;
        const x = P[e], y = P[e + 1], z = P[e + 2]; U[(f + j) * 2] = (ay > .8 ? x : ax > az ? z : x) * 1.15 + .3; U[(f + j) * 2 + 1] = (ay > .8 ? z * 2.4 : y * .8); }
    }
    const G = new T.BufferGeometry(); G.setAttribute('position', new T.BufferAttribute(P, 3)); G.setAttribute('color', new T.BufferAttribute(C, 3)); G.setAttribute('uv', new T.BufferAttribute(U, 2)); G.setAttribute('normal', new T.BufferAttribute(soft(P, I, n), 3)); const o = new T.Mesh(G, wood()); o.castShadow = o.receiveShadow = true; const g = new T.Group(); g.add(o); return g;
  }
  return { figure };
})();
