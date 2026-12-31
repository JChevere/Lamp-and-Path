# Lamp and Path

A Bible stealth puzzle game, played in the browser like a board game. The player moves David one step at a time and every guard moves after him. 28 levels.

**To play it:** open `index.html` from a web server. There is nothing to build or install.

## Who does what

| Job | Who |
|---|---|
| Character sheets, 3D models, pictures | ChatGPT |
| Code, fitting the art into the game, testing | Claude |
| Direction and the final say | Jorge |

This repository is the one true copy. Work on a branch or send files to Jorge; do not keep a second version of the game elsewhere.

## Rules of the design

- Original work only. It may learn from other board-style puzzle games, but copies nothing from them.
- True to the Bible. What is imagined for the game is said to be imagined.
- Every pawn is one solid piece. The head never turns on its base.
- No pictures wrapped on shapes to look like a face: noses, beards, hair and hats are real shapes.
- Clean, flat, sanded planes. No chipped roughness.
- Worn paint shows wood at the edges and corners, not all over.
- New work adds to the game. Nothing is removed unless Jorge says so.
- Levels grow harder in order, and every level must be solvable.

## What each file does

| File | What is in it |
|---|---|
| `index.html` | The page, its buttons and styles |
| `engine.js` | The rules: moves, guards, hints. No graphics |
| `levels.js` | All the levels, drawn as text maps |
| `game.js` | Turns, camera, movement, menus, saving |
| `pieces.js` | Story figures, boards and scenery |
| `soldier.js`, `violet.js`, `goldguard.js`, `greenarcher.js`, `phil*.js`, `saulbody.js`, `davids.js`, `goliath.js`, `young.js`, `grown.js`, `king.js`, `robekit.js`, `saulkit.js`, `samuelkit.js`, `michalkit.js` | The full-body carved characters. See `art/whole-characters/README.md` |
| `cast.js`, `carved/` | The shapes and pictures of the carved characters, one file each, fetched only when a level needs them. `art/whole-characters/source/slim.py` writes them from a packed character |
| `landkit.js`, `roomkit.js`, `palacekit.js`, `hillset.js`, `wildset.js`, `villageset.js`, `frontierset.js`, `beastkit.js` | Scenery sets and animals. See `art/building-sets/README.md` |
| `light.js` | Light beams, reflections and soft shade |
| `cards.js` | Card art and words |
| `lens.js` | The glow of flames |
| `sound.js`, `music.mp3` | Sounds and music |
| `three.min.js` | three.js r160 (MIT licence) |
| `carve/` | Tools that build the solid pawns |
| `art/` | Character sheets and finished models |

## Asking ChatGPT for a new character

`art/king-david/` and `art/reed-crest-archer/` are complete examples. The picture is what matters: Claude carves the 3D pawn from it, so no 3D file is needed.

1. **One picture with ten views** on a plain background, all the same size and height: front, front three-quarter left and right, left side, right side, rear three-quarter left and right, back, top, underneath. Hats, hair and ears must agree from view to view.
2. **A short brief** naming each part and its colour.

Sizes, for a grown man. Keep every character on this scale:

| Part | Size | In game units |
|---|---|---|
| Foot, across | 20 mm | 0.60 |
| Total height, with hat or crown | 53 mm | 1.60 |
| Widest part above the foot | 25 mm at most | 0.75 |
| Foot, painted band and collar rings together | 23 mm high | 0.70 |
| Neck, head and hat | 30 mm high | 0.90 |

Goliath, animals and children are the exceptions. If a GLB is made: Y up, facing +Z, origin at the centre of the sole, closed underneath, under 20,000 triangles, pictures no larger than 512 pixels.

Paste this to start:

> Make a design sheet for a hand-whittled wooden board-game pawn of **[character]**, in exactly the same style as the attached King David and Reed-Crest Archer pawns: round honey-wood foot, painted band with a curved edge and two collar rings, large faceted head, clean flat sanded planes, paint worn to the wood at the edges, no thin parts that could break. Show ten views at the same scale on a plain background: front, both front three-quarters, both sides, both rear three-quarters, back, top and underneath. All views must show the same pawn. Then name each part and its colour. This must be an original design.

Guard colours tell the player how each guard behaves, so keep them: **red** stands still, **gold** walks, **violet** turns around, **green** is the archer.

## Before the game earns any money

- [ ] Replace `music.mp3`. The current track, "Harps in the Shadows", was made on Suno without a paid plan and is a placeholder for free, non-commercial play only. Subscribing later does not cover this older track. Make a new one and download it while on a paid Suno plan, save it under the same file name, and keep a record of the plan and date.

## Checks before a change goes in

- `node carve/check-levels.js` confirms every level can be solved.
- Play the levels you touched. After adding a character to a level, check that `Cast.of` in `cast.js` brings it.

## When a character is approved

`art/archer-full-draw/` is the first one done this way.

1. The full master is kept, never edited: every part separate, every carved point, every pose, and the script that carves him.
2. The game gets a copy locked in the approved pose.
3. A lighter copy may replace it only if nobody can see the difference.
