// What is printed on the cards. The rules behind the help cards are in engine.js.
const Cards = (() => {
  const svg = inner => `<svg viewBox="0 0 64 64" aria-hidden="true">${inner}</svg>`;
  const ICON = {
    lamp: svg('<path class="fill" d="M8 36h34l13-6c2 0 3 2 1.500 3.500C50 40 46 50 30 50 17 50 8 45 8 36z"/><path class="fill" d="M53 27c-4-4-3-9 1-15 3 6 5 11-1 15z"/><path d="M8 36c-5-6 3-12 7-6"/>'),
    king: svg('<path class="fill" d="M12 44 8 20l13 10 11-16 11 16 13-10-4 24z"/><path d="M13 51h38"/>'),
    oil: svg('<path class="fill" d="M26 14h12v7c10 5 13 12 11 20-2 8-8 11-17 11s-15-3-17-11c-2-8 1-15 11-20z"/><path d="M22 14h20M21 24c-8-2-12 5-6 11M43 24c8-2 12 5 6 11"/>'),
    steps: svg('<path d="M12 52 26 40 20 26l18-4 14-10"/><g class="fill"><circle class="fill" cx="12" cy="52" r="5"/><circle class="fill" cx="26" cy="40" r="5"/><circle class="fill" cx="20" cy="26" r="5"/><circle class="fill" cx="38" cy="22" r="5"/><circle class="fill" cx="52" cy="12" r="5"/></g>'),
    awake: svg('<path class="fill" d="M41 46A19 19 0 1 1 33 12a15 15 0 0 0 8 34z"/><path d="M44 14h10L44 26h10M10 56 56 8"/>'),
    still: svg('<path class="fill" d="M14 12h36M14 52h36"/><path class="fill" d="M18 12c0 12 10 14 10 20S18 40 18 52h28c0-12-10-14-10-20s10-8 10-20z"/><path d="M24 46h16M32 32v8"/>'),
    wings: svg('<path class="fill" d="M29 50V25C24 13 14 9 4 10c0 7 2 12 6 15-1 5 2 9 7 11 1 7 6 12 12 14z"/><path class="fill" d="M35 50V25c5-12 15-16 25-15 0 7-2 12-6 15 1 5-2 9-7 11-1 7-6 12-12 14z"/><path d="M10 25c5 2 10 2 14 0M17 36c4 1 7 0 10-2M54 25c-5 2-10 2-14 0M47 36c-4 1-7 0-10-2"/>'),
    hind: svg('<path class="fill" d="M13 31h23l7-12 10 4-2 5-6 2-5 13H15c-3-3-4-8-2-12z"/><path d="M17 43 13 58M23 43l2 15M34 43l-1 15M39 43l7 14M13 31l-4 4M44 19c-5-3-6-8-4-14M39 11l-5-2M48 20c-1-6 2-10 7-13M49 13l7 1"/>'),
    brush: svg('<circle class="fill" cx="20" cy="38" r="12"/><circle class="fill" cx="44" cy="38" r="12"/><circle class="fill" cx="32" cy="27" r="13"/><path d="M8 52h48M26 34h.1M38 34h.1"/>'),
    lamb: svg('<path class="fill" d="M18 24c3-6 10-7 14-4 5-4 13-2 15 4 5 2 6 9 2 12-1 5-7 7-11 5-4 3-10 3-13 0-5 1-10-2-10-7-5-3-3-9 3-10z"/><path class="fill" d="M8 21c4-5 11-3 13 2 0 6-5 11-10 9-4-2-6-7-3-11z"/><path d="M22 41v14M29 43v12M38 43v12M45 40v15M20 20l5-3M11 25h.1"/>'),
    horn: svg('<path class="fill" d="M12 20c2 20 14 32 36 32 2-8-2-12-8-13C30 37 26 30 26 18z"/><path d="M11 20c4 3 12 2 16-2-4-4-12-3-16 2zM18 8v5M27 6l-2 6M10 9l3 5"/>'),
    harp: svg('<path class="fill" d="M16 12c-6 12-4 24 6 34h20c10-10 12-22 6-34l-6 3c4 9 3 17-4 24H26c-7-7-8-15-4-24z"/><path d="M12 16h40M26 18v20M32 18v20M38 18v20M22 52h20"/>'),
    bread: svg('<path class="fill" d="M8 34c0-10 10-16 24-16s24 6 24 16c0 4-2 6-5 6H13c-3 0-5-2-5-6z"/><path d="M22 24l4 8M32 22l4 9M42 24l4 8M12 40l4 12h32l4-12"/>'),
    men: svg('<circle class="fill" cx="20" cy="20" r="7"/><circle class="fill" cx="44" cy="20" r="7"/><circle class="fill" cx="32" cy="26" r="8"/><path class="fill" d="M8 48c0-12 6-18 12-18s6 3 6 3M56 48c0-12-6-18-12-18s-6 3-6 3M18 56c0-14 6-20 14-20s14 6 14 20z"/>'),
    sword: svg('<path class="fill" d="M32 4l6 10v26H26V14z"/><path d="M18 42h28M32 42v14M28 58h8M32 14v24"/>'),
    helmet: svg('<path class="fill" d="M12 40c0-18 8-30 20-30s20 12 20 30v6H40V36H24v10H12z"/><path d="M32 10V4M12 38h40M18 46v10M46 46v10"/>'),
    giant: svg('<path class="fill" d="M20 24h24l4 22H16z"/><circle class="fill" cx="32" cy="16" r="8"/><path d="M24 10l-3-7M29 8l-1-6M35 8l1-6M40 10l3-7M54 4v52M26 46v12M38 46v12"/>'),
    turn: svg('<path class="fill" d="M14 46c0-14 10-22 24-22v-9l16 15-16 15v-9c-9 0-15 2-24 10z" transform="matrix(-1 0 0 1 66 0)"/><path d="M12 55h40"/>'),
    stones: svg('<ellipse class="fill" cx="20" cy="45" rx="12" ry="9"/><ellipse class="fill" cx="44" cy="45" rx="12" ry="9"/><ellipse class="fill" cx="32" cy="29" rx="12" ry="9"/><path d="M40 14c5-4 10-4 14 0M54 14l-1-6M54 14l-6 0"/>'),
  };
  const HELP = [
    { icon: 'still', title: 'Be still', text: 'Wait in place while the others take a turn.', ref: 'Psalm 46:10', verse: 'Be still, and know that I am God.' },
    { icon: 'wings', title: 'Hidden', text: 'No one can see you on your next step.', ref: 'Psalm 17:8', verse: 'Keep me as the apple of the eye, hide me under the shadow of thy wings.' },
    { icon: 'hind', title: 'Swift feet', text: 'Take your next step before the others move.', ref: 'Psalm 18:33', verse: 'He maketh my feet like hinds’ feet, and setteth me upon my high places.' },
    { icon: 'turn', title: 'Restored', text: 'Take back your last step, even if you were caught.', ref: 'Psalm 23:3', verse: 'He restoreth my soul: he leadeth me in the paths of righteousness for his name’s sake.' },
  ];
  const PIECE = [
    { k: 'david', title: 'David', text: 'Moves one step along the path.' },
    { k: 'lamb', title: 'Lamb', text: 'Follows David once he finds it.' },
    { k: 'l', title: 'Lion', text: 'Stalks the nearest lamb, step by step.' },
    { k: 'b', title: 'Bear', text: 'Turns a quarter to the right after every step.' },
    { k: 's', title: 'Red guard', text: 'Stands and watches one place.' },
    { k: 'p', title: 'Gold guard', text: 'Walks one step each time you do.' },
    { k: 't', title: 'Violet guard', text: 'Turns right round every step.' },
    { k: 'a', title: 'Archer', text: 'Sees the whole straight path before him.' },
    { k: 'g', title: 'Goliath', text: 'Always turns to face you. Only a stone can fell him.' },
    { k: 'king', title: 'King Saul', text: 'Fast asleep. Do him no harm.' },
  ];
  // suit: goal, help, story or piece. art: an icon name or a picture. Everything here is our own text.
  const win = art => `<div class="win">${ICON[art] || (art ? `<img alt="" src="${art}">` : '')}</div>`;
  const face = ({ suit, title = '', art, text = '', small = '', lit, seal = '', attr = '', tag = 'div' }) => `<${tag} class="card ${suit}${lit ? ' lit' : ''}" ${attr}>${title ? `<h3>${title}</h3>` : ''}${win(art)}${text ? `<span>${text}</span>` : ''}${small ? `<small>${small}</small>` : ''}${seal ? `<i class="seal">${seal}</i>` : ''}</${tag}>`;
  const back = (lamp, text = '') => `<div class="card back">${lamp}${text ? `<span>${text}</span>` : ''}</div>`;
  return { ICON, HELP, PIECE, face, back, win };
})();
