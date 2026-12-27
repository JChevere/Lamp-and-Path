# Soldier kit · 46 mm master

[Design brief](BRIEF.md) · [Master GLB](base.glb) · [Ten views](sheets/base.png) · [Blender source](source/soldier-kit.blend)

Jorge selected the 46 mm soldier. The level shirt ends 7 mm above the sole, leaving 5.5 mm of visible pants above the bronze foot. The face, neck width and bronze foot stay fixed. The upper edge of the shirt curves inward beneath the bronze collar ring on a 1.42 mm radius. The ring retains its rounded edges and the shape of the wooden collar stays fixed. All accessories share the sole pivot, Y up and +Z forward. Use metres and identity transforms. The review folder records the earlier height comparison.

## Assets by category

| Category | Available for review | Still to model |
|---|---|---|
| [Hair](hair/) | Braid, swept-back with low bun, curly, topknot | Short hair with side curl, further designs in Claude |
| [Beards](beard/) | Full, short | Pointed |
| Moustaches | — | Straight, drooping |
| [Headgear](headgear/) | Headband, veiled helmet, strapped cap, round bronze helmet | Reed crown, leather cap |
| Armour | — | Scale vest, shoulder guards, chest strap |
| Weapons | — | Round shield, short sword, spear, bow |

## Hair fitting

![Hair parts on the approved master](sheets/hair-parts.png)

Jorge approved four hairstyles. Ten views of the three new ones: [swept-back](sheets/hair-swept-back.png), [curly](sheets/hair-curly.png), [topknot](sheets/hair-topknot.png). Load the files of a style together at identity. The [braid](hair/braid.glb) stays one file, with its tassel and bronze tie, 3,164 triangles.

| Style | File | Triangles | Under a helmet |
|---|---|---:|---|
| Swept-back | [top](hair/swept-back-top.glb) | 2,754 | leave out |
| | [lower](hair/swept-back-lower.glb) | 2,140 | keep if the helmet ends at the headband line |
| | [bun](hair/swept-back-bun.glb) | 700 | keep under a short helmet, leave out if the neck is covered |
| Curly | [top](hair/curly-top.glb) | 2,664 | leave out |
| | [lower](hair/curly-lower.glb) | 1,974 | keep if the helmet ends at the headband line |
| Topknot | [cap](hair/topknot-cap.glb) | 2,600 | keep if the helmet leaves 1 mm of room, or leave out |
| | [knot, with cord](hair/topknot-knot.glb) | 2,418 | leave out |

Top and lower hair are cut along the middle of the headband: y = 38.55 + 0.215 z, in millimetres. Worn together they show no seam. Never show the lower hair alone without a helmet, because its flat cut edge would be seen. **Helmets should put their rim on this line and reach at least 2.7 mm out from the head there**, so that one rim height suits every hairstyle.

Tallest with hair: 50 mm (topknot). Widest: 21.5 mm. The low bun reaches 15.5 mm behind the centre of the sole. New hair uses the Hair material and carries soft contact shade in its vertex colours, like the other parts.

## Headband

The [headband](headgear/headband.glb) has 1,400 triangles and fits the bare head, the curly hair and the topknot. It uses a paler Wood, marked `extras.role: headband`, so that it stands out from the face. It is not made for the swept-back hair.

## Helmets

Jorge approved three helmets. Load one at a time at identity. All sit on the headband line.

| Helmet | Triangles | Height, assembled | Materials | Wear with |
|---|---:|---:|---|---|
| [Veiled](headgear/veiled-helmet.glb) ([ten views](sheets/headgear-veiled-helmet.png)) | 2,742 | 54 mm | dark Wood, Paint band and eye edge | no hair and no beard |
| [Strapped cap](headgear/strapped-cap.glb) ([ten views](sheets/headgear-strapped-cap.png)) | 3,894 | 48.1 mm | dark Wood, linen Wood | either beard, braid |
| [Round bronze](headgear/bronze-helmet.glb) ([ten views](sheets/headgear-bronze-helmet.png)) | 3,946 | 50 mm | Bronze dome, Paint band | either beard, swept-back lower or curly lower hair |

**The veiled helmet is an approved exception to the 50 mm height limit.** Jorge chose the tall point on 27 December 2026.

The round bronze helmet replaced one with hanging cheek guards, which looked Roman, about 1,000 years too late for David. The old one is in commit `6d87125`.

Paint on the helmets has `extras.role: shirt`, so it takes the team colour. The two tinted woods are marked `dark-wood` and `linen`; both are named Wood, so tell them apart by role. Soft contact shade is stored in the second vertex colour set (`COLOR_1`), which viewers ignore by default. Each closed piece inside a helmet file is watertight.

## Beard fitting

![Two walnut beards on the approved master](sheets/beards.png)

| Attachment | Form | Triangles | Lowest point above collar top |
|---|---|---:|---:|
| [Full](beard/full.glb) | Broad, squared chin and high sideburns | 1,778 | 0.62 mm |
| [Short](beard/short.glb) | Close to the jaw with lower sideburns | 1,670 | 2.62 mm |

Each GLB contains one closed walnut carving with a nominal 0.5 mm radial seat at the jaw. Each uses the Hair material and 512 × 512 colour and normal maps. Load one at a time alongside the master. The Blender file opens with every beard, hair and headgear collection hidden. Enable the viewport and render switches on one beard collection for a preview.

## Fixed measurements

| Measurement | mm |
|---|---:|
| Sole diameter | 20 |
| Shirt hem above sole | 7 |
| Bronze ring diameter | 15 |
| Bronze ring height | 1.5 |
| Collar top above sole | 24 |
| Neck diameter | 11.04 |
| Chin above collar | 3.26 |
| Bare crown above sole | 46 |
| Available headgear height | 4 |

The base is a single closed solid with 19,916 triangles. Wood covers the face and neck. Bronze covers the foot and narrow ring. The two Paint materials use separate roles to keep the shirt and collar in one team colour while allowing independent pants colours.

| GLB material | Material extras.role | Default colour | Blender material |
|---|---|---|---|
| Paint | shirt | Brick red #A83921 | Paint |
| Paint | pants | Charcoal #4C4851 | Paint.001 |

In Three.js, check `material.userData.role` before applying a colour. Clone both paint materials for each independently coloured pawn. Keep the geometry and the remaining materials shared.
