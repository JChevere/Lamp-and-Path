// The sounds of the pieces, built from scratch: wood, felt and leaves. No recordings.
// Sound(ac, out) returns players. at: seconds from now. pan: -1 left to 1 right. v: loudness.
const Sound = (ac, out) => {
  const len = ac.sampleRate * 2, buf = ac.createBuffer(1, len, ac.sampleRate), d = buf.getChannelData(0); for (let i = 0; i < len; i++) d[i] = Math.random() * 2 - 1;
  const R = (a, b) => a + Math.random() * (b - a);
  const side = pan => { if (!pan || !ac.createStereoPanner) return out; const p = ac.createStereoPanner(); p.pan.value = Math.max(-.6, Math.min(.6, pan)); p.connect(out); return p; };
  function tone(to, t, f0, f1, v, dur, type = 'sine') { const o = ac.createOscillator(), g = ac.createGain(); o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + dur); g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(.0005, t + dur); o.connect(g).connect(to); o.start(t); o.stop(t + dur + .02); }
  function hiss(to, t, dur, kind, freq, q, shape) { const s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain(); s.buffer = buf; f.type = kind; f.frequency.setValueAtTime(Array.isArray(freq) ? freq[0] : freq, t); if (Array.isArray(freq)) f.frequency.linearRampToValueAtTime(freq[1], t + dur); f.Q.value = q; g.gain.setValueAtTime(.0001, t); shape.forEach(([k, v]) => g.gain.linearRampToValueAtTime(Math.max(.0001, v), t + dur * k)); s.connect(f).connect(g).connect(to); s.start(t, R(0, 1.4), dur + .05); }

  // One knock of a wooden piece on the board: a click, a few short wood resonances, and the board's low thud.
  function knock(to, t, v, size = 1) {
    const k = R(.96, 1.05) / size;
    hiss(to, t, .012, 'highpass', 1800, .5, [[.1, v * .5], [1, 0]]);
    hiss(to, t, .05, 'bandpass', 1150 * k, 5, [[.04, v * 1.5], [1, 0]]);
    [[430, .5, .075], [905, .3, .045], [1630, .13, .028]].forEach(([f, a, l]) => tone(to, t, f * k, f * k * .97, v * a, l * size));
    tone(to, t, 165 * k, 95 * k, v * .75, .1 * size);
  }
  // A voice: a buzzing tone shaped by two throat resonances, with a shake in it.
  function voice(to, t, f0, f1, dur, v, forms, shake, depth) {
    const o = ac.createOscillator(), w = ac.createOscillator(), wg = ac.createGain(), g = ac.createGain(); o.type = 'sawtooth'; o.frequency.setValueAtTime(f0, t); o.frequency.linearRampToValueAtTime(f1, t + dur); w.frequency.value = shake; wg.gain.value = depth; w.connect(wg).connect(o.frequency);
    g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(v, t + dur * .14); g.gain.setValueAtTime(v, t + dur * .55); g.gain.exponentialRampToValueAtTime(.0005, t + dur);
    forms.forEach(([f, q, a]) => { const b = ac.createBiquadFilter(), k = ac.createGain(); b.type = 'bandpass'; b.frequency.value = f; b.Q.value = q; k.gain.value = a; o.connect(b).connect(k).connect(g); }); g.connect(to); o.start(t); w.start(t); o.stop(t + dur + .05); w.stop(t + dur + .05);
  }
  return {
    bleat(at = 0, pan = 0, v = 1) { const t = ac.currentTime + at, k = R(.94, 1.08); voice(side(pan), t, 470 * k, 420 * k, R(.42, .55), .26 * v, [[900, 4, 1], [2300, 5, .5]], 9, 26); },
    growl(at = 0, pan = 0, v = 1) { const t = ac.currentTime + at, to = side(pan); voice(to, t, 92, 58, .95, .55 * v, [[240, 2, 1], [620, 3, .5]], 24, 16); hiss(to, t, .9, 'bandpass', [420, 260], .8, [[.2, .2 * v], [.6, .12 * v], [1, 0]]); },
    pick(at = 0, pan = 0) { const t = ac.currentTime + at, to = side(pan); for (let i = 0; i < 6; i++) hiss(to, t + i * .035, .05, 'bandpass', R(1400, 3600), 2, [[.2, R(.25, .5)], [1, 0]]); knock(to, t + .06, .5, .7); }, // lifted from the ground into the bag
    clang(at = 0, pan = 0) { const t = ac.currentTime + at, to = side(pan); [[640, .2, .5], [1010, .16, .42], [1730, .1, .3], [2660, .06, .2]].forEach(([f, v, d]) => tone(to, t, f, f * .995, v, d, 'triangle')); hiss(to, t, .03, 'highpass', 2500, .5, [[.1, .3], [1, 0]]); },
    thud(at = 0, pan = 0) { const t = ac.currentTime + at, to = side(pan); knock(to, t, 1, 2.2); knock(to, t + .22, .8, 1.8); tone(to, t, 75, 38, .8, .5); hiss(to, t, .5, 'lowpass', [500, 120], .6, [[.05, .4], [1, 0]]); },
    // The world around the board, very quiet.
    cricket(pan) { const t = ac.currentTime, to = side(pan), f = R(4100, 4700); for (let i = 0; i < 3; i++) tone(to, t + i * .055, f, f * .99, .014, .04); },
    bird(pan) { const t = ac.currentTime, to = side(pan), f = R(2300, 3300), n = 2 + Math.floor(R(0, 3)); for (let i = 0; i < n; i++) tone(to, t + i * R(.1, .14), f * R(.9, 1.1), f * R(1.15, 1.4), .022, .08); },
    crackle(pan) { const t = ac.currentTime, to = side(pan); for (let i = 0; i < 3; i++) hiss(to, t + R(0, .35), R(.006, .02), 'bandpass', R(900, 3800), 2, [[.1, R(.05, .2)], [1, 0]]); hiss(to, t, .6, 'lowpass', 240, .5, [[.4, .05], [1, 0]]); },
    brook(pan) { const t = ac.currentTime, to = side(pan); hiss(to, t, 1.1, 'bandpass', [R(700, 1100), R(700, 1100)], .7, [[.4, .035], [1, 0]]); tone(to, t + R(0, .4), R(500, 900), R(900, 1300), .008, .06); },
    // David is picked up and set down.
    pawn(at = 0, pan = 0) { const t = ac.currentTime + at, to = side(pan); hiss(to, t, .05, 'bandpass', 1500, 1.2, [[.3, .045], [1, 0]]); knock(to, t + .165, .62); },
    // A soldier is pushed along the path: felt under wood, with a small stop at the end.
    slide(at = 0, pan = 0, v = 1) {
      const t = ac.currentTime + at, to = side(pan), dur = R(.23, .27);
      hiss(to, t, dur, 'bandpass', [520, 760], 1.1, [[.18, .72 * v], [.7, .56 * v], [1, 0]]); hiss(to, t, dur, 'bandpass', [1700, 2300], .8, [[.2, .19 * v], [.75, .14 * v], [1, 0]]);
      for (let i = 0; i < 5; i++) hiss(to, t + dur * (.12 + i * .16) + R(0, .012), .016, 'bandpass', R(700, 1100), 3, [[.2, .26 * v], [1, 0]]); // the grain of the wood
      knock(to, t + dur - .015, .17 * v, 1.15);
    },
    // A soldier turns on the spot.
    swivel(at = 0, pan = 0, v = 1) { const t = ac.currentTime + at, to = side(pan); hiss(to, t, .13, 'bandpass', [900, 620], 1.4, [[.3, .38 * v], [1, 0]]); knock(to, t + .115, .09 * v, 1.1); },
    // A soldier is knocked over: the hit, the fall, then he rocks to a stop.
    topple(at = 0, pan = 0) {
      const t = ac.currentTime + at, to = side(pan); knock(to, t, .8, .85); hiss(to, t + .04, .2, 'bandpass', [900, 400], .8, [[.5, .1], [1, 0]]); knock(to, t + .25, .95, 1.35);
      [[.36, .4], [.44, .26], [.505, .16], [.555, .09], [.595, .05]].forEach(([q, v]) => knock(to, t + q, v, 1.15)); hiss(to, t + .3, .36, 'bandpass', 480, 1.5, [[.1, .09], [1, 0]]);
    },
    // Leaves brushed aside. Going in is full, coming out is lighter.
    leaves(at = 0, pan = 0, v = 1) {
      const t = ac.currentTime + at, to = side(pan); hiss(to, t, .42, 'bandpass', [3200, 2300], .6, [[.12, .3 * v], [.35, .13 * v], [.55, .22 * v], [1, 0]]);
      for (let i = 0; i < 16; i++) { const q = i / 16, h = R(.02, .05); hiss(to, t + q * .38 + R(0, .02), h, 'bandpass', R(2400, 6200), R(1.5, 4), [[.25, R(.25, .75) * v * (1 - q * .65)], [1, 0]]); }
      for (let i = 0; i < 2; i++) hiss(to, t + R(.05, .25), .01, 'bandpass', R(1300, 1900), 6, [[.2, .3 * v], [1, 0]]); // a twig or two
    },
  };
};
