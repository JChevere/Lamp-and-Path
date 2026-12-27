# Soldier kit · 46 mm master

[Design brief](BRIEF.md) · [Master GLB](base.glb) · [Ten views](sheets/base.png) · [Blender source](source/soldier-kit.blend)

Jorge selected the 46 mm soldier. The level shirt ends 7 mm above the sole, leaving 5.5 mm of visible pants above the bronze foot. The face, neck width and bronze foot stay fixed. The upper edge of the shirt curves inward beneath the bronze collar ring on a 1.42 mm radius. The ring retains its rounded edges and the shape of the wooden collar stays fixed. All accessories share the sole pivot, Y up and +Z forward. Use metres and identity transforms. The review folder records the earlier height comparison.

## Assets by category

| Category | Available for review | Still to model |
|---|---|---|
| [Hair](hair/) | Braid | Further designs in Claude |
| [Beards](beard/) | Full, short | Pointed |
| Moustaches | — | Straight, drooping |
| Headgear | — | Reed crown, bronze helmet, leather cap, headband |
| Armour | — | Scale vest, shoulder guards, chest strap |
| Weapons | — | Round shield, short sword, spear, bow |

## Hair fitting

The [braid](hair/braid.glb) is the only approved hairstyle. It includes the tassel and bronze tie in one closed part with 3,164 triangles. Enable the Hair • Braid collection in Blender or load the GLB alongside the master at identity. The assembled height is 46 mm. Future hair designs will be developed in Claude on the locked master.

## Beard fitting

![Two walnut beards on the approved master](sheets/beards.png)

| Attachment | Form | Triangles | Lowest point above collar top |
|---|---|---:|---:|
| [Full](beard/full.glb) | Broad, squared chin and high sideburns | 1,778 | 0.62 mm |
| [Short](beard/short.glb) | Close to the jaw with lower sideburns | 1,670 | 2.62 mm |

Each GLB contains one closed walnut carving with a nominal 0.5 mm radial seat at the jaw. Each uses the Hair material and 512 × 512 colour and normal maps. Load one at a time alongside the master. The Blender file opens with both beard collections hidden. Enable the viewport and render switches on one beard collection for a preview.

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
