import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

// Apply once to a dedicated preview scene. Center the pawn at the origin.
// baseDiameter is in scene units, matching loadBraidedPawn's second parameter.
export function addPawnLighting(renderer, scene, baseDiameter = 0.020) {
  const oldEnv = scene.environment;
  const oldIntensity = scene.environmentIntensity;
  const oldShadows = renderer.shadowMap.enabled;
  const oldType = renderer.shadowMap.type;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;

  const room = new RoomEnvironment();
  const generator = new THREE.PMREMGenerator(renderer);
  const reflections = generator.fromScene(room, 0.03);
  scene.environment = reflections.texture;
  scene.environmentIntensity = 0.25;
  room.dispose();
  generator.dispose();

  const key = new THREE.DirectionalLight(0xfff1df, 2.52);
  key.position.set(-2.9, 4.8, 4.85).multiplyScalar(baseDiameter);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  const camera = key.shadow.camera;
  camera.left = -1.8 * baseDiameter;
  camera.right = 1.8 * baseDiameter;
  camera.top = 2.6 * baseDiameter;
  camera.bottom = -baseDiameter;
  camera.near = 0.2 * baseDiameter;
  camera.far = 14 * baseDiameter;
  camera.updateProjectionMatrix();
  key.shadow.normalBias = 0.0016 * baseDiameter;
  key.shadow.bias = -0.00008;

  const rim = new THREE.DirectionalLight(0xffeaca, 1.85);
  rim.position.set(2, 3, -3).multiplyScalar(baseDiameter);
  const bounce = new THREE.HemisphereLight(0xfff7ec, 0xffdebc, 0.32);
  const fill = new THREE.DirectionalLight(0xffe9cf, 1.02);
  fill.position.set(4.5, 1.35, 3).multiplyScalar(baseDiameter);
  scene.add(key, rim, bounce, fill);

  return function removePawnLighting() {
    scene.remove(key, rim, bounce, fill);
    key.shadow.dispose();
    scene.environment = oldEnv;
    scene.environmentIntensity = oldIntensity;
    renderer.shadowMap.enabled = oldShadows;
    renderer.shadowMap.type = oldType;
    reflections.dispose();
  };
}
