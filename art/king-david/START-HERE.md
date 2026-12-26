# King David — 3D game pawn implementation
Use the included original character sheet as the master visual reference. Rebuild it as actual 3D geometry, not a billboard or image texture. Preserve the hand-whittled wooden board-game aesthetic, proportions, crown, angular beard, hair, eyes, nose, two indigo collar rings, curved indigo band and honeywood base. Do not redesign the character.

## Numbered construction regions (proposed, not measured CAD cuts)
01 closed circular bottom cap; 02 cylindrical wooden foot with small edge bevel; 03 curved indigo upper base band; 04 lower rounded collar ring; 05 upper rounded collar ring; 06 neck; 07 faceted head core; 08 angular cheeks; 09 projecting wedge nose; 10 recessed-looking eyes and brows; 11 faceted pointed beard; 12 ears; 13 rear and side hair mass; 14 crown rim; 15 raised crown tier; 16 crown top block. Preserve the two small decorative marks on the front base.

## Scale and geometry
Suggested starting dimensions, normalized to board tile width 1.0: base diameter 0.60; total height 1.60; base plus rings height 0.70; head and crown height 0.90. These are estimates, not measurements from a physical model. Adjust silhouette against the image. Use flat shading on carved facets, selective bevels on turned wood, and subtle grain. Keep the mesh efficient; avoid excessive subdivisions. Use consistent scale across characters. Y-up for Unity, origin at bottom center, front +Z (adapt explicitly if existing project uses another convention).

## Mandatory underside and knockdown behavior
All visible mesh components must be closed, outward-facing and free of unintended holes. Cap the bottom with actual geometry and honeywood material, not a double-sided shader. No see-through surfaces when the pawn rotates 90 degrees or 180 degrees. Use a separate simplified collider or compound colliders and test side-resting pose without clipping through board. Do not assume the reference shows the underside: it does not.

## Deliverables for Claude
Inspect the existing game engine and asset conventions first. Produce a reusable pawn mesh/prefab, material assignments, and front/back/left/right/top/bottom/three-quarter validation renders. Supply numbered geometry diagrams and actual measured dimensions from the resulting mesh. Test upright and fallen poses at gameplay camera distance. Export in the project's native format and optionally GLB. Do not claim validation until performed. Keep this reference unchanged.

## Limitations
The supplied image has four views only; no top, bottom or right orthographic view. Hidden geometry and exact dimensions must be inferred and verified. No existing 3D mesh is included. This package is a reference and implementation brief, not a completed 3D asset.
