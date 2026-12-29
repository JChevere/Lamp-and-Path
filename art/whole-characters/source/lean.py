import asyncio
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--allow-file-access-from-files'])
    pg=await b.new_page(viewport={'width':200,'height':320},device_scale_factor=1);pg.on('pageerror',lambda e:print('ERR',e));await pg.route('**/*google*/**',lambda r:r.abort())
    s=open('/home/claude/game/try/game.js').read();i0=s.index('  const lens = Lens(R)');s=s[:i0]+'  window.DBG={get scene(){return scene;},get st(){return s;},get L(){return L;},get act(){return typeof act==="function"?act:null;}};\n'+s[i0:];await pg.route('**/game.js',lambda r:r.fulfill(body=s,content_type='text/javascript'))
    await pg.goto('file:///home/claude/game/try/index.html');await pg.evaluate("localStorage.setItem('lamp-and-path',JSON.stringify({set:'story',sound:false,music:false}))");await pg.reload();await pg.wait_for_timeout(4500)
    await pg.evaluate("document.querySelector('#b-levels').onclick();document.querySelector('#lv-0').click();document.querySelector('#b-begin').click()");await pg.wait_for_timeout(2500)
    await pg.evaluate("window.LOG={};(function f(){DBG.scene.traverse(o=>{if(o.userData.whole&&o.parent&&Math.abs(o.rotation.x)>.002)(LOG[o.uuid]??=[]).push([Math.round(performance.now()),+o.rotation.x.toFixed(3),+o.parent.position.y.toFixed(3)])});requestAnimationFrame(f)})()")
    for k in('ArrowUp','ArrowRight','ArrowLeft','ArrowDown'): await pg.keyboard.press(k);await pg.wait_for_timeout(1600)
    r=await pg.evaluate("Object.values(LOG).map(a=>[a.length,Math.max(...a.map(q=>q[1])),Math.min(...a.map(q=>q[1])),Math.max(...a.map(q=>q[2]))])");print('steps',await pg.evaluate("DBG.st.moves"),'guards leaning [frames, forward, back, lift]:',r);await b.close()
asyncio.run(main())
