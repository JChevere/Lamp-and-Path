import asyncio,sys
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--allow-file-access-from-files'])
    pg=await b.new_page(viewport={'width':390,'height':760},device_scale_factor=3);pg.on('pageerror',lambda e:print('ERR',e));pg.on('console',lambda m:print('LOG',m.text) if m.type=='error' and 'net::' not in m.text else None)
    await pg.route('**/*google*/**',lambda r:r.abort());s=open('/home/claude/game/try/game.js').read().replace('gear < 3','gear < 0').replace('Math.min(devicePixelRatio || 1, 2)','devicePixelRatio')
    i0=s.index('  const lens = Lens(R)');s=s[:i0]+'  window.DBG = { R, get scene() { return scene; }, get cam() { return cam; } };\n'+s[i0:]
    await pg.route('**/game.js',lambda r:r.fulfill(body=s,content_type='text/javascript'))
    await pg.goto('file:///home/claude/game/try/index.html');await pg.evaluate("localStorage.setItem('lamp-and-path',JSON.stringify({set:'story',sound:false,music:false}))");await pg.reload();await pg.wait_for_timeout(5000)
    if 0: print(await pg.evaluate("LEVELS.map((l,i)=>[i,l.name,l.land,(l.guards||[]).map(g=>g[0]).join('')]).filter(x=>x[3].includes('s')).map(x=>x.join(' ')).join(' | ')"))
    n=int(sys.argv[1]);await pg.evaluate(f"document.querySelector('#b-levels').onclick();document.querySelector('#lv-{n}').click();document.querySelector('#b-begin').click()");await pg.wait_for_timeout(5000);await pg.screenshot(path="/tmp/t_board.png");await pg.evaluate("document.querySelector(\"#b-hand\").click()");await pg.wait_for_timeout(2500);await pg.screenshot(path="/tmp/z2.png");await b.close();return
    import base64
    r=await pg.evaluate('''async ([W,H]) => { const {R,scene,cam}=DBG,T=THREE,out=[]; let ms=[]; scene.traverse(o=>{ if(o.isMesh && Array.isArray(o.material) && o.material[0]===Soldier.M[0]) ms.push(o); });
      const fog=[scene.fog.near,scene.fog.far]; const bg=scene.background; scene.background=new T.Color('#2b1c33'); scene.fog.near=200; scene.fog.far=400; const pr=R.getPixelRatio(); R.setPixelRatio(1); R.setSize(W,H,false);
      const V=[[.35,.12,1],[.75,.35,1],[-1,.15,.35],[-.3,.75,.9],[-.6,.2,-1]];
      for (const v of V) { const m=ms[ms.length-1]; m.updateWorldMatrix(true,false); const c=new T.PerspectiveCamera(22,W/H,.1,200), t=m.localToWorld(new T.Vector3(0,.8,0)), d=new T.Vector3(...v).normalize().multiplyScalar(6.1); const q=new T.Quaternion(); m.getWorldQuaternion(q); d.applyQuaternion(q); c.position.copy(t).add(d); c.lookAt(t); c.updateMatrixWorld(); R.setRenderTarget(null); R.shadowMap.needsUpdate=true; R.render(scene,c); out.push(R.domElement.toDataURL('image/png')); }
      R.setPixelRatio(pr); R.setSize(innerWidth,innerHeight,false); scene.background=bg; [scene.fog.near,scene.fog.far]=fog; return out; }''',[800,1100])
    for k,u in enumerate(r): open(f'/tmp/c_{k}.png','wb').write(base64.b64decode(u.split(',')[1]))
    await b.close()
asyncio.run(main())
