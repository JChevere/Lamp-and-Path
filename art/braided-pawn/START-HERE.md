# David puzzle game · Braided pawn V2

Replace the first braided pawn with `game/Braided-Pawn-v2.glb`. The new version follows the approved ten-view art. Use its complete carved head, recessed eyes, nose, braid, bronze tie, tassel, collar, mantle and foot as a single rigid piece. It has a smooth forehead and an unmarked wooden body. Keep this character unarmed.

## Game integration

The scene uses meters with +Y up and +Z forward. The origin is at the center of the sole. The pawn is 42 mm tall with a 20 mm diameter base. Set the board footprint from the base, since the braid extends slightly beyond the foot. Keep one uniform scale across the entire scene. Rotate and move the root, with the base at tile height. Cache the model and clone it for each instance.

Use the game's existing GLB loader or copy the two included JavaScript modules into your Three.js project. Place the GLB under public/assets. This example uses a base diameter of one world unit. Use the diameter of the other board pieces in the game.

```js
import { loadBraidedPawn } from './loadBraidedPawn.js';
import { addPawnLighting } from './pawnLighting.js';

const diameter = 1;
const template = await loadBraidedPawn('/assets/Braided-Pawn-v2.glb', diameter);
const pawn = template.clone(true);
scene.add(pawn);

// Dedicated character preview with the sole centered at the origin.
const removeLights = addPawnLighting(renderer, scene, diameter);
// Call removeLights() when closing the preview.
```

## Matching the supplied preview

The model contains its color and normal textures, metallic and roughness values, and vertex colors for contact shadows. Preserve all of these. The lighting module supplies the same key, fill, rim, bounce and reflection environment that created the viewer images. Install it once in a clean preview scene. For the full board, apply the same lighting directions and colors at scene level, fitting the shadow camera to the board. Adding another rig for each piece would overexpose the scene.

The viewer uses Three.js r180, sRGB output, no tone mapping, an orthographic camera, and a soft ground shadow. For the hero view use 22 degrees of azimuth and 3 degrees elevation. Aim at the midpoint of the pawn. Test a move and turn at normal board zoom, then inspect the top and three-quarter views. Scene lights, tone mapping and game exposure can change the finish.

## Review

Open Braided-Pawn-v2.html offline in a WebGL 2 browser. The PNGs in renders were captured from the GLB. The reference folder contains the approved artwork. This is a new sculpt fitted to the artwork, with the original board dimensions. The reference varies slightly in proportions across views. The game model uses one physical shape at every angle.

The source folder contains the editable Blender model with packed textures. The game needs only the GLB and the project's loading and lighting code.
