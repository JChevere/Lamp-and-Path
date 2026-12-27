# Soldier kit

Every soldier in the game is the same carved man. Only the parts put on him are different: hair, beard, moustache, headgear, armour, weapon and paint colour.

## The body is finished. Do not change it.

The approved master is `art/soldier-kit/base.glb`. It is 46 mm tall with a bare head and has a 20 mm foot. Use the Base collection in `source/soldier-kit.blend`. The original V2 face, eyes, nose and mouth are unchanged. The approved level shirt hem sits 7 mm above the sole. The upper edge of the shirt curves into the seat beneath the bronze ring with a 1.42 mm radius. The bronze collar ring is 15 mm across and 1.5 mm tall with rounded upper and lower edges. The collar and shirt share one paint colour. The pants have a separate paint colour. Do not resize, remodel or smooth the master. Keep the original braid, tassel and tie together as a separate part fitted to this height.

## Rules for the parts

1. Model each part in its place on the body. Every file has the body's own origin (centre of the sole), Y up and face toward +Z, so any part fits when it is loaded with the body and nothing has to be moved.
2. One GLB for each part. It holds only the part, never the body.
3. Each part is a closed solid that sinks 0.5 mm into the body, so that no gap shows.
4. If a part does not fit, change the part, never the body.
5. Any headgear must work with any beard, moustache and armour. Hair may be hidden by a helmet, but must not poke through it.
6. Eyes and nose stay visible under all headgear.
7. With any part on: 50 mm tall at most, 25 mm wide at most.
8. The pawn has no arms. Weapons and shields are carved close against the body or across the back, thick and rounded. Nothing thin sticks out.
9. Materials are named `Paint`, `Wood`, `Hair` or `Bronze`. `Paint` is the only one the game recolours.
10. Under 4,000 triangles for each part. Pictures 512 pixels or smaller.
11. Style: hand-whittled, clean, flat, sanded planes, like the body itself. Original designs only.

## Parts

| Folder in `art/soldier-kit/` | Files |
|---|---|
| `hair/` | `short.glb`, `long.glb`, `topknot.glb`, `braid.glb` (the present braid, tassel and tie) |
| `beard/` | `short.glb`, `full.glb`, `pointed.glb` |
| `moustache/` | `straight.glb`, `drooping.glb` |
| `headgear/` | `reed-crown.glb` (Philistine), `bronze-helmet.glb`, `leather-cap.glb`, `headband.glb` |
| `armour/` | `scale-vest.glb`, `shoulder-guards.glb`, `chest-strap.glb` |
| `weapon/` | `round-shield.glb`, `short-sword.glb`, `spear.glb` (short and thick, along the back), `bow.glb` (across the back) |
| `source/` | `soldier-kit.blend`, the body and every part in its own collection |
| `sheets/` | `parts.png`, `soldiers.png` |

## The four soldiers to show together

| Soldier | Paint | What he does in the game | Parts |
|---|---|---|---|
| Red | deep red | stands still and watches one place | bronze helmet, full beard, round shield |
| Gold | ochre gold | walks back and forth | headband, short hair, short beard, spear |
| Violet | muted violet | turns round every step | braid, drooping moustache, short sword |
| Green | teal green | archer, sees far | reed crown, pointed beard, bow |

Goliath, King David, Saul, women, children and animals are not made from this kit.
