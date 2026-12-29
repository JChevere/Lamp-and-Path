import asyncio
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--allow-file-access-from-files'])
    pg=await b.new_page(viewport={'width':390,'height':760},device_scale_factor=2);pg.on('pageerror',lambda e:print('ERR',e));await pg.route('**/*google*/**',lambda r:r.abort());s=open('/home/claude/game/try/game.js').read();a='  function place() {';s=s.replace(a,"  window.FACE = () => storyFace('g');\n"+a,1)
    await pg.route('**/game.js',lambda r:r.fulfill(body=s,content_type='text/javascript'));await pg.goto('file:///home/claude/game/try/index.html');await pg.wait_for_timeout(7000)
    r=await pg.evaluate("(()=>{const q=FACE();return typeof q==='string'?q:(q.src||q.toDataURL&&q.toDataURL()||String(q))})()");print(r[:60])
    import base64
    if r.startswith('data'): open('/tmp/face.png','wb').write(base64.b64decode(r.split(',')[1]))
    await b.close()
asyncio.run(main())
