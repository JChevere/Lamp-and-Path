import asyncio
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--allow-file-access-from-files'])
    pg=await b.new_page(viewport={'width':390,'height':760},device_scale_factor=2);pg.on('pageerror',lambda e:print('ERR',e))
    await pg.route('**/*google*/**',lambda r:r.abort());s=open('/home/claude/game/try/game.js').read();i0=s.index('  const lens = Lens(R)');s=s[:i0]+'  window.DBG = { R, get scene() { return scene; } };\n'+s[i0:];a='  function place() {';s=s.replace(a,"  window.FALL = () => { const i = s.g.findIndex(g => g.t === 'g'); s.g[i].z = 9; s.over = 'won'; laid = null; place(); dress(); me.position.copy(onHim()); view.zoom = 1.9; view.free = false; look(); return [me.position.toArray(), laid.p.toArray()]; };\n"+a,1)
    await pg.route('**/game.js',lambda r:r.fulfill(body=s,content_type='text/javascript'))
    await pg.goto('file:///home/claude/game/try/index.html');await pg.evaluate("localStorage.setItem('lamp-and-path',JSON.stringify({set:'story',sound:false,music:false}))");await pg.reload();await pg.wait_for_timeout(6000)
    await pg.evaluate("document.querySelector('#b-levels').onclick();document.querySelector('#lv-24').click();document.querySelector('#b-begin').click()");await pg.wait_for_timeout(4000)
    print(await pg.evaluate("FALL()"))
    import base64
    r=await pg.evaluate('''()=>{const {R,scene}=DBG,T=THREE,out=[];R.setPixelRatio(1);R.setSize(800,700,false);scene.fog&&(scene.fog.near=300,scene.fog.far=600);for(const v of [[1,.6,.9],[-.9,.5,.8],[.2,.35,1]]){const c=new T.PerspectiveCamera(30,8/7,.1,300),t=new T.Vector3(-2.8,.7,-2.0);c.position.copy(t).add(new T.Vector3(...v).normalize().multiplyScalar(9));c.lookAt(t);R.setRenderTarget(null);R.shadowMap.needsUpdate=true;R.render(scene,c);out.push(R.domElement.toDataURL('image/png'))}return out}''')
    for k,u in enumerate(r): open(f'/tmp/fl_{k}.png','wb').write(base64.b64decode(u.split(',')[1]))
    await b.close()
asyncio.run(main())
