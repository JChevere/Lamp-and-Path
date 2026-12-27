import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

// Load once, then clone the returned group for additional pieces.
// Defaults to physical meters. Supply a diameter in world units for a scaled board.
export async function loadBraidedPawn(url, baseDiameter = 0.020) {
  if (!Number.isFinite(baseDiameter) || baseDiameter <= 0) {
    throw new RangeError('Pawn base diameter must be a positive number.');
  }
  const { scene: pawn } = await new GLTFLoader().loadAsync(url);
  pawn.name = 'BraidedPawn';
  pawn.scale.setScalar(baseDiameter / 0.020);
  pawn.traverse(child => {
    if (!child.isMesh) return;
    child.castShadow = true;
    child.receiveShadow = true;
  });
  return pawn; // +Y up, +Z forward, origin at sole center
}
