# Soldier kit

One base soldier, and separate parts that fit on him. Every soldier has the same face, body and size. Only the paint, hair, beard, headgear, armour and weapon change.

## Start from the braided pawn

`art/braided-pawn/source/Braided-Pawn-v2.blend` already has separate objects. Keep the head, eyes, nose, mouth, neck, collar, mantle, base and foot. Remove `WalnutBraid`, `WalnutTassel` and `BronzeTie` from the base soldier and save them as the first hair part.

## Sizes

| Part | Size |
|---|---|
| Foot, across | 20 mm |
| Base soldier, bare head | 46 mm tall |
| Soldier with any headgear | 53 mm tall at most |
| Widest point with any part on | 25 mm |

The braided pawn is 42 mm tall. Reach 46 mm by making the body and neck taller. Do not stretch the head or face.

## Rules for the parts

1. Model each part in its place on the base soldier. Do not move it to the centre. Every file has the same origin (centre of the sole), Y up and face toward +Z, so any part fits when it is loaded with the soldier.
2. One GLB for each part, and one object in each GLB with a clear name.
3. Each part is a closed solid that sinks 0.5 mm into the soldier, so that no gap shows.
4. Do not change the base soldier to make a part fit. Change the part.
5. Any headgear must work with any beard and any armour, with nothing poking through.
6. Weapons and shields are carved close against the body, thick and rounded. Nothing thin sticks out.
7. Materials are named `Paint`, `Wood`, `Hair` or `Bronze`. `Paint` is the only one the game recolours.
8. Base soldier under 12,000 triangles, each part under 4,000. Pictures 512 pixels or smaller.
9. Style: hand-whittled, clean, flat, sanded planes, like King David and the Reed-Crest Archer. Original designs only.

## Files

```
art/soldier-kit/base/soldier.glb
art/soldier-kit/hair/       braid.glb, short.glb
art/soldier-kit/beard/      full.glb, short.glb
art/soldier-kit/headgear/   reed-crown.glb (Philistine), bronze-helmet.glb (Saul's men), headband.glb
art/soldier-kit/armour/     scale-vest.glb, shoulder-guards.glb
art/soldier-kit/weapon/     round-shield.glb, short-sword.glb, bow.glb
art/soldier-kit/source/     soldier-kit.blend, with every part in its own collection
art/soldier-kit/sheets/     one ten-view sheet for the base, one picture of every part, one of the finished soldiers
```

## The four soldiers to show together

| Soldier | Paint | What he does in the game |
|---|---|---|
| Red | deep red | stands still and watches one place |
| Gold | ochre gold | walks back and forth |
| Violet | muted violet | turns round every step |
| Green | teal green | archer, sees far |

Goliath, King David, Saul, women, children and animals are not made from this kit.
