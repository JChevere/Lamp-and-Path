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
    n=1;await pg.evaluate(f"document.querySelector('#b-levels').onclick();document.querySelector('#lv-{n}').click();document.querySelector('#b-begin').click()");await pg.wait_for_timeout(4500)
    import base64
    r=await pg.evaluate('''async ([W,H]) => { const {R,scene}=DBG,T=THREE,out=[]; scene.children.forEach(o=>{ if(!o.isLight&&o.visible)o.visible=false; });
      const fl=new T.Mesh(new T.CircleGeometry(6,48).rotateX(-Math.PI/2),new T.MeshStandardMaterial({color:'#8d87b5',roughness:.95})); fl.receiveShadow=true; scene.add(fl); scene.background=new T.Color('#4a3c5c'); scene.fog.near=200; scene.fog.far=400; R.setPixelRatio(1); R.setSize(W,H,false);
      const br=i=>{const g=Pieces.brother?Pieces.brother(i):RobeKit.brother(i);return g;}, mk=[()=>Pieces.michal()];
      for (const f of mk) { const g=f(); scene.add(g); for (const v of [[.35,.22,1],[1,.25,.3],[-.35,.3,-1],[.3,.2,1.001]]) { const c=new T.PerspectiveCamera(22,W/H,.1,200),t=new T.Vector3(0,.93,0); c.position.copy(t).add(new T.Vector3(...v).normalize().multiplyScalar(6.2)); c.lookAt(t); if (v[2]===1.001) { t.set(.05,.62,.3); c.position.copy(t).add(new T.Vector3(...v).normalize().multiplyScalar(1.6)); c.lookAt(t); } R.setRenderTarget(null); R.shadowMap.needsUpdate=true; R.render(scene,c); out.push(R.domElement.toDataURL('image/png')); } scene.remove(g); }
      return out; }''',[620,900])
    for k,u in enumerate(r): open(f'/tmp/mh_{k}.png','wb').write(base64.b64decode(u.split(',')[1]))
    await b.close()
asyncio.run(main())
