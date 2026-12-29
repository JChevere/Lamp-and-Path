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
    import base64,json
    r=await pg.evaluate('''async ([W,H]) => { const {R,scene}=DBG,T=THREE,out=[]; scene.children.forEach(o=>{ if(!o.isLight&&o.visible)o.visible=false; });
      const fl=new T.Mesh(new T.CircleGeometry(6,48).rotateX(-Math.PI/2),new T.MeshStandardMaterial({color:'#8d87b5',roughness:.95})); fl.receiveShadow=true; scene.add(fl); scene.background=new T.Color('#4a3c5c'); scene.fog.near=200; scene.fog.far=400; R.setPixelRatio(1); R.setSize(W,H,false);
      const A=[['king',()=>Pieces.david(false,'king')],['grown',()=>Pieces.david(false)],['young',()=>Pieces.david(false,'young')],['red',()=>Pieces.guard('s',false)],['gold',()=>Pieces.guard('p',false)],['violet',()=>Pieces.guard('t',false)],['archer',()=>Pieces.guard('a',false)],['phil s',()=>Pieces.guard('s',true)],['phil p',()=>Pieces.guard('p',true)],['phil t',()=>Pieces.guard('t',true)],['goliath',()=>Pieces.guard('g',true)],['saul',()=>Pieces.king()],['abishai',()=>Pieces.companion('abishai',0)],['men',()=>Pieces.companion('men',0)],['samuel',()=>Pieces.samuel()],['michal',()=>Pieces.michal()],['brother',()=>Pieces.brother()],['throne',()=>Pieces.throne()]];
      const c=new T.OrthographicCamera(-.85,.85,1.125,-1.125,.1,200);c.position.set(0,1.0,8);c.lookAt(0,1.0,0);
      for(const [n,f] of A){ let g; try{ g=f(); }catch(e){ out.push([n,'',String(e)]); continue; } scene.add(g); g.updateMatrixWorld(true); const b=new T.Box3().setFromObject(g); R.setRenderTarget(null); R.shadowMap.needsUpdate=true; R.render(scene,c); out.push([n,R.domElement.toDataURL('image/png'),[b.max.y,b.max.x-b.min.x,b.max.z-b.min.z].map(v=>+v.toFixed(2)).join(' ')]); scene.remove(g);} return out; }''',[680,900])
    json.dump([(a,c) for a,b,c in r],open('/tmp/size.json','w'))
    for k,(a,u,c) in enumerate(r):
        print(k,a,c)
        if u: open(f'/tmp/z_{k}.png','wb').write(base64.b64decode(u.split(',')[1]))
    await b.close()
asyncio.run(main())
