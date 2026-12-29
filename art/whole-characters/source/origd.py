import asyncio,sys,base64
from playwright.async_api import async_playwright
# close views of a guard on the live game's own board
SRC=sys.argv[1];KIND=sys.argv[2];OUT=sys.argv[3];LV=int(sys.argv[4])
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--allow-file-access-from-files'])
    pg=await b.new_page(viewport={'width':390,'height':760},device_scale_factor=2);pg.on('pageerror',lambda e:print('ERR',e));await pg.route('**/*google*/**',lambda r:r.abort())
    s=open(SRC+'/game.js').read().replace('gear < 3','gear < 0');i0=s.index('  const lens = Lens(R)');s=s[:i0]+'  window.DBG = { R, get scene() { return scene; } };\n'+s[i0:]
    await pg.route('**/game.js',lambda r:r.fulfill(body=s,content_type='text/javascript'));await pg.goto(f'file://{SRC}/index.html');await pg.evaluate("localStorage.setItem('lamp-and-path',JSON.stringify({set:'story',sound:false,music:false}))");await pg.reload();await pg.wait_for_timeout(4500)
    await pg.evaluate(f"document.querySelector('#b-levels').onclick();document.querySelector('#lv-{LV}').click();document.querySelector('#b-begin').click()");await pg.wait_for_timeout(4000);await pg.screenshot(path=OUT+'_board.png')
    r=await pg.evaluate('''async ([W,H,k]) => { const {R,scene}=DBG,T=THREE,out=[]; KingDavid.on=false;const g=Pieces.david(false,k); g.traverse(o=>{if(o.isMesh)o.castShadow=o.receiveShadow=true;}); const S2=scene; const hide=[]; S2.children.forEach(o=>{ if(!o.isLight&&o.visible&&!o.isDirectionalLight){hide.push(o);o.visible=false;} });
      const fl=new T.Mesh(new T.CircleGeometry(6,48).rotateX(-Math.PI/2),new T.MeshStandardMaterial({color:'#8d87b5',roughness:.95})); fl.receiveShadow=true; scene.add(fl,g); const bg=scene.background; scene.background=new T.Color('#4a3c5c'); scene.fog.near=200; scene.fog.far=400; R.setPixelRatio(1); R.setSize(W,H,false);
      const bb=new T.Box3().setFromObject(g); const size=bb.getSize(new T.Vector3());
      for (const v of [[.45,.18,1],[-.8,.2,.8],[1,.1,0],[0,.12,-1],[.35,.95,1]]) { const c=new T.PerspectiveCamera(22,W/H,.1,200),t=new T.Vector3(0,size.y*.47,0); c.position.copy(t).add(new T.Vector3(...v).normalize().multiplyScalar(size.y*3.3)); c.lookAt(t); R.setRenderTarget(null); R.shadowMap.needsUpdate=true; R.render(scene,c); out.push(R.domElement.toDataURL('image/png')); }
      return [out,size.toArray()]; }''',[520,760,KIND]);print('size',r[1])
    for k,u in enumerate(r[0]): open(f'{OUT}_{k}.png','wb').write(base64.b64decode(u.split(',')[1]))
    await b.close()
asyncio.run(main())
