# Braided pawn · Game handoff

Use [Braided-Pawn-53mm.glb](game/Braided-Pawn-53mm.glb) as the master. It is a single closed solid with one mesh and five material groups. The file uses metres, +Y up, +Z forward and a pivot at the centre of the sole. It contains 19,528 triangles and four embedded 512 × 512 textures. Keep the vertex shading, wood grain and normal maps when displaying the GLB.

## Lamp and Path

The game runs [braided.js](../../braided.js) directly. To regenerate it, install NumPy and run the following command from the repository root.

```sh
python3 carve/braided.py
```

The [converter](../../carve/braided.py) packs the geometry and vertex shading for the game's shared wood materials. It uses 0.03 game units per millimetre and adds 0.01 inside the plain wooden cylinder between 2 and 6 mm. This puts the top of the collar at 0.70 and the crown at 1.60 while keeping the foot at 0.60. Four triangles collapse during coordinate packing, leaving 19,524 triangles. The game places the sole directly on the coloured stand. The stand has its own height.

Keep the pawn at unit scale. Load King David's wood before calling Braided.load(). Use Braided.pawn() for the carving alone and Braided.piece(foot) for the board. The separate V2 example loader sets the diameter only.

## Inspect the model

Download [the self-contained viewer](Braided-Pawn-53mm.html) and open it in a WebGL 2 browser. Drag to turn, pinch or scroll to zoom, or use the angle buttons. The [ten views](Braided-Pawn-53mm-Views.png) come from this same model. The studio lights and the game's board lighting give different highlights.
