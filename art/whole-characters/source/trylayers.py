import asyncio,sys
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--allow-file-access-from-files'])
    pg=await b.new_page(viewport={'width':390,'height':760},device_scale_factor=3);pg.on('pageerror',lambda e:print('ERR',e));pg.on('console',lambda m:print('LOG',m.text) if m.type=='error' and 'net::' not in m.text else None)
    await pg.route('**/*google*/**',lambda r:r.abort());s=open('/home/claude/game/try/game.js').read().replace('gear < 3','gear < 0').replace('Math.min(devicePixelRatio || 1, 2)','devicePixelRatio')
    i0=s.index('  const lens = Lens(R)');s=s[:i0]+'  window.DBG = { R, get scene() { return scene; }, get cam() { return cam; } };\n'+s[i0:]
    ls=open('/home/claude/game/try/lens.js').read().replace("s.rgb += m * (.25 + s.rgb * 1.1) * (1. - s.rgb * .6); }","s.rgb += m * (1. - s.rgb); if (dbg > 1.5) { gl_FragColor = vec4(m * 4., 1.); return; } if (dbg > .5) { gl_FragColor = vec4(vec3(k), 1.); return; } }").replace('uniform float on;','uniform float on, dbg;').replace("on: { value: 0 }","on: { value: 0 }, dbg: { value: 0 }").replace('L.a.value = full;','L.a.value = full; L.dbg.value = window.SHOWL || 0;');await pg.route('**/lens.js',lambda r:r.fulfill(body=ls,content_type='text/javascript'))
    await pg.route('**/game.js',lambda r:r.fulfill(body=s,content_type='text/javascript'))
    await pg.goto('file:///home/claude/game/try/index.html');await pg.evaluate("localStorage.setItem('lamp-and-path',JSON.stringify({set:'story',sound:false,music:false}))");await pg.reload();await pg.wait_for_timeout(5000)
    if 0: print(await pg.evaluate("LEVELS.map((l,i)=>[i,l.name,l.land,(l.guards||[]).map(g=>g[0]).join('')]).filter(x=>x[3].includes('s')).map(x=>x.join(' ')).join(' | ')"))
    n=int(sys.argv[1]);await pg.evaluate(f"document.querySelector('#b-levels').onclick();document.querySelector('#lv-{n}').click();document.querySelector('#b-begin').click()");await pg.wait_for_timeout(5000);await pg.screenshot(path='/tmp/t_board.png')
    for k,n in((1,'ao'),(2,'air')):
        await pg.evaluate(f"window.SHOWL={k}");await pg.wait_for_timeout(900);await pg.screenshot(path=f'/tmp/l_{n}.png')
    await b.close()
asyncio.run(main())
