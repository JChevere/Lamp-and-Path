import asyncio,sys
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--allow-file-access-from-files'])
    pg=await b.new_page(viewport={'width':390,'height':760},device_scale_factor=3);pg.on('pageerror',lambda e:print('ERR',e));pg.on('console',lambda m:print('LOG',m.text) if m.type=='error' and 'net::' not in m.text else None)
    await pg.route('**/*google*/**',lambda r:r.abort());s=open('/home/claude/game/try/game.js').read().replace('gear < 3','gear < 0').replace('Math.min(devicePixelRatio || 1, 2)','devicePixelRatio')
    i0=s.index('  const lens = Lens(R)');s=s[:i0]+'  window.DBG = { R, get mir() { return planks.userData.polish.mir.value; }, get scene() { return scene; }, get cam() { return cam; }, get view() { return view; }, fit: () => look() };\n'+s[i0:]
    await pg.route('**/game.js',lambda r:r.fulfill(body=s,content_type='text/javascript'))
    await pg.goto('file:///home/claude/game/try/index.html');await pg.evaluate("localStorage.setItem('lamp-and-path',JSON.stringify({set:'story',sound:false,music:false}))");await pg.reload();await pg.wait_for_timeout(5000)
    if 0: print(await pg.evaluate("LEVELS.map((l,i)=>[i,l.name,l.land,(l.guards||[]).map(g=>g[0]).join('')]).filter(x=>x[3].includes('s')).map(x=>x.join(' ')).join(' | ')"))
    n=int(sys.argv[1]);await pg.evaluate(f"document.querySelector('#b-levels').onclick();document.querySelector('#lv-{n}').click();document.querySelector('#b-begin').click()");await pg.wait_for_timeout(5000);await pg.screenshot(path='/tmp/t_board.png')
    for n,(ty,tilt) in enumerate(((0,-9),(-.5,-9),(.6,-9))):
        await pg.evaluate(f"Object.assign(DBG.view,{{yaw:{ty},tilt:{tilt},free:true}});DBG.fit()");await pg.wait_for_timeout(3500);await pg.screenshot(path=f'/tmp/up_{n}.png')
    r=await pg.evaluate('''()=>{const {R}=DBG,T=THREE,q=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({uniforms:{m:{value:DBG.mir}},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'varying vec2 u;uniform sampler2D m;void main(){vec4 c=texture2D(m,vec2(u.x,u.y));gl_FragColor=vec4(u.x<.0?vec3(c.a):c.rgb,1.);if(c.a<.01)gl_FragColor=vec4(0.,1.,0.,1.);}'}));const s=new T.Scene();s.add(q);R.setRenderTarget(null);R.render(s,new T.Camera());return R.domElement.toDataURL('image/jpeg')}''')
    import base64;open('/tmp/mir.jpg','wb').write(base64.b64decode(r.split(',')[1]))
    await b.close()
asyncio.run(main())
