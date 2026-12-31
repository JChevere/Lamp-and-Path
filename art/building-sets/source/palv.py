# palv.py out n,n,.. [paint] [W H] : palace pieces rendered with the game's own renderer
import asyncio,sys,json,base64
from playwright.async_api import async_playwright
out=sys.argv[1];jobs=json.loads(sys.argv[2])
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--allow-file-access-from-files'])
    pg=await b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e));pg.on('console',lambda m:print('LOG',m.text) if m.type=='error' and 'net::' not in m.text else None)
    await pg.route('**/*google*/**',lambda r:r.abort());s=open('/home/claude/game/try/game.js').read().replace('gear < 3','gear < 0')
    i0=s.index('  const lens = Lens(R)');s=s[:i0]+'  window.DBG = { R, get scene() { return scene; }, get cam() { return cam; } };\n'+s[i0:]
    await pg.route('**/game.js',lambda r:r.fulfill(body=s,content_type='text/javascript'))
    await pg.goto('file:///home/claude/game/try/index.html');await pg.evaluate("localStorage.setItem('lamp-and-path',JSON.stringify({set:'story',sound:false,music:false}))");await pg.reload();await pg.wait_for_timeout(4000)
    await pg.evaluate("document.querySelector('#b-levels').onclick();document.querySelector('#lv-10').click()");await pg.wait_for_timeout(4000)
    await pg.evaluate('Promise.all([PalaceKit.load(),HillKit.load(),WildKit.load(),VillageKit.load(),FrontierKit.load(),LandKit.load()])')
    for j in range(0,len(jobs),6):
      r=await pg.evaluate('''async ([jobs,W,H]) => { const {R,scene}=DBG,T=THREE,out=[]; scene.children.forEach(o=>{ if(!o.isLight&&o.visible)o.visible=false; });
      scene.background=new T.Color('#4a3c5c'); if(scene.fog){scene.fog.near=200; scene.fog.far=400;} R.setPixelRatio(1); R.setSize(W,H,false); const mat=new T.MeshStandardMaterial({color:'#8d87b5',roughness:.95}), HM=[['#7f8347',0],['#b48a55',1]].map(([color])=>new T.MeshStandardMaterial({color,roughness:.97}));
      const D=Pieces.david(false,'young');
      for (const [n,o,yaw,el] of jobs) { let g; try { g=PalaceKit.make(n,o||{}); } catch(e) { out.push([n,String(e.stack).slice(0,300)]); continue; } scene.add(g); const bb=new T.Box3().setFromObject(g),h=g.userData.hole; const sh=new T.Shape([[-9,-9],[9,-9],[9,9],[-9,9]].map(a=>new T.Vector2(...a))); if(h) sh.holes.push(new T.Path([[h[0],-h[3]],[h[1],-h[3]],[h[1],-h[2]],[h[0],-h[2]]].map(a=>new T.Vector2(...a))));
        const fl=new T.Mesh(new T.ShapeGeometry(sh).rotateX(-Math.PI/2).translate(0,-.012,0),n>=73||/^[PBVWCEUFOITSDHGNAKLXMZ]/.test(n)?(o&&o.sand?new T.MeshStandardMaterial({color:'#d39a4c'}):HM[o&&o.dry?1:0]):mat); fl.receiveShadow=true; scene.add(fl); let wy=PalaceKit.way(n,o||{}),q0=wy.find(q=>q[2]&&Math.abs(q[0])<PalaceKit.foot(n,o||{})[0]/2)||wy[0]; if(q0&&!(n>=61&&n<=66)&&!o.nodave) D.position.set(q0[0]*1.6,q0[2]/30+.05,q0[1]*1.6); else D.position.set(bb.min.x-.55,0,bb.min.z-.1); scene.add(D); if(h) bb.min.y=0; const c=bb.getCenter(new T.Vector3()),s=bb.getSize(new T.Vector3()),r=s.length()/2; const a=(yaw??-28)*Math.PI/180,e=(el??30)*Math.PI/180,cam=new T.PerspectiveCamera(22,W/H,.1,200); cam.position.copy(c).add(new T.Vector3(Math.sin(-a)*Math.cos(e),Math.sin(e),Math.cos(a)*Math.cos(e)).multiplyScalar(r/Math.sin(11*Math.PI/180)*.86)); cam.lookAt(c);
        R.setRenderTarget(null); R.shadowMap.needsUpdate=true; R.render(scene,cam); let t=0; g.traverse(m=>{ if(m.isMesh) t+=m.geometry.index.count/3; }); out.push([n,R.domElement.toDataURL('image/png'),t]); scene.remove(g,fl); }
      return out; }''',[jobs[j:j+6],640,560])
      for k,u in enumerate(r):
        if u[1].startswith('data'): open(f'{out}_{j+k}.png','wb').write(base64.b64decode(u[1].split(',')[1]));print(u[0],int(u[2]),end=' | ')
        else: print('\nFAIL',u)
    await b.close()
asyncio.run(main())
from PIL import Image
import os
w=Image.new('RGB',(1920,560*((len(jobs)+2)//3)))
for i in range(len(jobs)):
    if os.path.exists(f'{out}_{i}.png'): w.paste(Image.open(f'{out}_{i}.png').convert('RGB'),((i%3)*640,(i//3)*560))
w.resize((1440,int(w.height*.75))).save('/tmp/m.png')
