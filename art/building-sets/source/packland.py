# packland.py: the painted land kit -> landkit.js (code) and carved/landkit.js (data), through packkit.py and slim.py
import subprocess,re
ROOM=len(__import__('sys').argv)>1
N='olive,tree,bush,rockA,rockB,rockC,step,tent,house,leafy,palm,wall3,wall2,post,fold,jar,jug,juglet,cookpot,krater,bowl'
if ROOM: N='wall,wallN,low,corner,curb,hangB,hangR,chair,spear,lyre,rug,column'
PAL='palace' in __import__('sys').argv
if PAL: import palace;N=','.join(n for n,_ in palace.parts3())
NAT='nature' in __import__('sys').argv
if NAT: import nature;N=','.join(n for n,_ in nature.parts4())
WLD='wild' in __import__('sys').argv
if WLD: import wild;N=','.join(n for n,_ in wild.parts5())
VLG='village' in __import__('sys').argv
if VLG: import village;N=','.join(n for n,_ in village.parts6())
BST='beasts' in __import__('sys').argv
if BST: import beasts4 as beasts;N=','.join(n for n,_ in beasts.parts8())
FRO='frontier' in __import__('sys').argv
if FRO: import frontier;N=','.join(n for n,_ in frontier.parts7())
V,F_,DIR=('BeastKit','beastkit','/tmp/beasts') if BST else ('FrontierBricks','frontierbricks','/tmp/frontier') if FRO else ('VillageBricks','villagebricks','/tmp/village') if VLG else ('WildBricks','wildbricks','/tmp/wild') if WLD else ('HillBricks','hillbricks','/tmp/nature') if NAT else ('PalaceBricks','palacebricks','/tmp/palace') if PAL else ('RoomKit','roomkit','/tmp/room') if ROOM else ('LandKit','landkit','/tmp/land')
subprocess.run(['python3','packkit.py',DIR,'../../../../tmp/heavy/'+F_+'.js',V,'2048','1024','90','90',N],check=True)
s=open('/tmp/heavy/'+F_+'.js').read();i=s.index('const '+V);j=s.index("  // parts: names from D.parts.") if "  // parts: names from D.parts." in s else None
a=s.index("maps = { map, normalMap");a=s.index("\n  })();\n",a)+len("\n  })();\n")
code='''  // Every tree, tent and house on every board shares these shapes. leaf, cloth: how much lighter or darker than the carved colour.
  me.wind = { value: 0 }; const geos = {}, mats = {};
  const geo = name => geos[name] ||= (() => { const g = new T.BufferGeometry(), r = D.parts[name], I = [...base.index.subarray(r[0], r[0] + r[1]), ...base.index.subarray(r[2], r[2] + r[3])]; for (const a of ['position', 'normal', 'uv', 'zone']) g.setAttribute(a, base[a]); g.setIndex(new T.BufferAttribute(base.index.constructor.from(I), 1)); g.addGroup(0, r[1], 0); if (r[3]) g.addGroup(r[1], r[3], 1);
    const p = base.position, b = new T.Box3(), v = new T.Vector3(); for (const i of I) b.expandByPoint(v.fromBufferAttribute(p, i)); g.boundingBox = b; g.boundingSphere = b.getBoundingSphere(new T.Sphere()); g.dispose = () => {}; return g; })();
  const wood = (leaf, cloth, sway) => mats[leaf + '|' + cloth + sway] ||= (() => { const m = new T.MeshStandardMaterial({ ...maps, roughness: .78, envMapIntensity: 1.1 });
    m.onBeforeCompile = s => { s.uniforms.uLeaf = { value: new T.Vector3(...leaf) }; s.uniforms.uCloth = { value: new T.Vector3(...cloth) }; s.uniforms.wind = me.wind;
      s.vertexShader = 'attribute float zone; varying float vZone; uniform float wind;\\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\\n vZone = zone;' + (sway ? ' { float h = max(0., position.y - .3), ph = modelMatrix[3].x * 1.7 + modelMatrix[3].z; h = h * h * .009; transformed.x += h * (sin(wind * 1.3 + ph) + .4 * sin(wind * 2.9 + ph * 2. + position.x * 2.)); transformed.z += h * .6 * sin(wind * 1.7 + ph * 1.3); }' : ''));
      s.fragmentShader = 'uniform vec3 uLeaf, uCloth; varying float vZone;\\n' + s.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\\n diffuseColor.rgb *= vZone > 1.5 ? uCloth : vZone > .5 ? uLeaf : vec3(1.);'); };
    m.customProgramCacheKey = () => 'land' + sway; return m; })();
  let bronze = null; const GROWS = new Set(['olive', 'tree', 'bush', 'leafy', 'palm']);
  me.part = (name, { s = 1, at = [0, 0, 0], turn = 0, leaf = [1.12, 1.38, 1.05], cloth = [1, 1, 1] } = {}) => { const o = new T.Mesh(geo(name), [wood(leaf, cloth, GROWS.has(name)), bronze ||= new T.MeshStandardMaterial({ ...maps, roughness: .5, metalness: .6, envMapIntensity: 1.6 })]); o.castShadow = o.receiveShadow = true; o.scale.setScalar(1.1 * s); o.position.set(...at); o.rotation.y = turn; const g = new T.Group(); g.add(o); g.userData.carved = true; return g; };
  return me;
})();
'''
s=("// The room kit: walls, beams and furniture of Saul's house, carved from Jorge's sheet. Made by hair/room.py, bake.py, packland.py and slim.py.\n" if ROOM else "// The land kit: trees, rocks, tent and house, carved from Jorge's sheets and painted in one picture. Made by hair/land.py, bake.py, packland.py and slim.py.\n")+s[i:a]+code
if BST: s="// The lions, bears, donkey, sheep and lamb, carved from the sheets. Made by hair/beasts4.py, bake.py, packland.py and slim.py.\n"+s[s.index("\n")+1:]
s=s.replace('index: new Uint16Array(bytes(D.t).buffer)','index: new (D.big ? Uint32Array : Uint16Array)(bytes(D.t).buffer)')
open('/tmp/heavy/'+F_+'.js','w').write(s)
subprocess.run(['python3','slim.py','/tmp/heavy','../try',F_],check=True)
