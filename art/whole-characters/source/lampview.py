import asyncio,sys
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--allow-file-access-from-files'])
    pg=await b.new_page(viewport={'width':390,'height':760},device_scale_factor=3);pg.on('pageerror',lambda e:print('ERR',e));pg.on('console',lambda m:print('LOG',m.text) if m.type=='error' and 'net::' not in m.text else None)
    await pg.route('**/*google*/**',lambda r:r.abort());s=open('/home/claude/game/try/game.js').read().replace('gear < 3','gear < 0').replace('Math.min(devicePixelRatio || 1, 2)','devicePixelRatio')
    i0=s.index('  const lens = Lens(R)');s=s[:i0]+'  window.DBG = { R, get scene() { return scene; }, get cam() { return cam; }, get live() { return stage.live; }, get view() { return view; }, fit: () => look() };\n'+s[i0:]
    await pg.route('**/game.js',lambda r:r.fulfill(body=s,content_type='text/javascript'))
    await pg.goto('file:///home/claude/game/try/index.html');await pg.evaluate("localStorage.setItem('lamp-and-path',JSON.stringify({set:'story',sound:false,music:false}))");await pg.reload();await pg.wait_for_timeout(5000)
    if 0: print(await pg.evaluate("LEVELS.map((l,i)=>[i,l.name,l.land,(l.guards||[]).map(g=>g[0]).join('')]).filter(x=>x[3].includes('s')).map(x=>x.join(' ')).join(' | ')"))
    n=int(sys.argv[1]);await pg.evaluate(f"document.querySelector('#b-levels').onclick();document.querySelector('#lv-{n}').click();document.querySelector('#b-begin').click()");await pg.wait_for_timeout(5000);await pg.screenshot(path='/tmp/t_board.png')
    for n,(L,t,z) in enumerate(((sys.argv[2],0,2.8),(sys.argv[2],-.45,2.8))):
        await pg.evaluate("([t,z])=>{const g=DBG.live.find(o=>o.userData.light&&!o.userData.fire),p=new THREE.Vector3();g.getWorldPosition(p);Object.assign(DBG.view,{yaw:0,tilt:t,zoom:z,free:true,x:0,z:0});DBG.fit();const q=DBG.goalAt?DBG.goalAt():{x:0,z:0};Object.assign(DBG.view,{x:p.x-q.x,z:p.z-q.z});DBG.fit()}",[t,z]);await pg.wait_for_timeout(3000);await pg.screenshot(path=f'/tmp/{sys.argv[3]}_{n}.png')
    await b.close()
asyncio.run(main())
