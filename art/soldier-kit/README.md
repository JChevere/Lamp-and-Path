# Soldier kit · 46 mm master

[Design brief](BRIEF.md) · [Master GLB](base.glb) · [Ten views](sheets/base.png) · [Blender source](source/soldier-kit.blend)

Jorge selected the 46 mm soldier. The level shirt ends 7 mm above the sole, leaving 5.5 mm of visible pants above the bronze foot. The face, neck width and bronze foot stay fixed. The upper edge of the shirt curves inward beneath the bronze collar ring on a 1.42 mm radius. The ring retains its rounded edges and the shape of the wooden collar stays fixed. All accessories share the sole pivot, Y up and +Z forward. Use metres and identity transforms. The review folder records the earlier height comparison.

## Assets by category

| Category | Available for review | Still to model |
|---|---|---|
| [Hair](hair/) | Short, long, topknot, braid | — |
| [Beards](beard/) | Full, short | Pointed |
| Moustaches | — | Straight, drooping |
| Headgear | — | Reed crown, bronze helmet, leather cap, headband |
| Armour | — | Scale vest, shoulder guards, chest strap |
| Weapons | — | Round shield, short sword, spear, bow |

## Hair fitting

![Four hair options on the same head, from three angles](sheets/hair.png)

| Attachment | Triangles | Height with base |
|---|---:|---:|
| [Short](hair/short.glb) | 3,136 | 47.24 mm |
| [Long](hair/long.glb) | 3,136 | 47.08 mm |
| [Topknot](hair/topknot.glb) | 3,920 | 49.88 mm |
| [Braid](hair/braid.glb) | 3,164 | 46.00 mm |

Choose one hairstyle or leave the base bare. Load the attachment as a sibling of the base with the same transform. The Blender file opens with each hair collection hidden. Enable one at a time. Each file is a closed solid with a nominal 0.5 mm seat and 512 × 512 textures. The topknot and braid have bronze ties. The braid, tassel and tie come from the original V2 Blender file, fitted to the raised head and simplified for the attachment budget. The four hairstyles have been checked on the bare master. Test the gold soldier's headband against the short cut when the headband is available.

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
