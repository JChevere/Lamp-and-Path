import asyncio,base64,io,json,sys
from PIL import Image
from playwright.async_api import async_playwright
# views: yaw, elevation
V=json.loads(sys.argv[2]) if len(sys.argv)>2 else [[0,0],[1.5708,0],[3.14159,0],[.7,0]]
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']);pg=await b.new_page();pg.on('pageerror',lambda e:print('ERR',e));await pg.set_content('<canvas id=c></canvas>')
    for f in('three.min.js',): await pg.add_script_tag(path=f)
    await pg.add_script_tag(content='const Classic={kit:{}};V='+json.dumps(V));await pg.add_script_tag(path='kingdavid.js');await pg.add_script_tag(path='braided.js')
    r=await pg.evaluate('''async()=>{const T=THREE,W=460,H=860,R=new T.WebGLRenderer({canvas:document.getElementById('c'),antialias:true,preserveDrawingBuffer:true});R.setPixelRatio(1);R.setSize(W*2,H*2,false);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=1.05;const S=new T.Scene();S.background=new T.Color('#f7f1ea');S.add(new T.HemisphereLight('#fff6ea','#b98a68',2.1));const m=new T.DirectionalLight('#fff0dc',2.5);m.position.set(-2.2,3.4,4);m.castShadow=true;m.shadow.mapSize.set(2048,2048);Object.assign(m.shadow.camera,{left:-1.2,right:1.2,top:1.6,bottom:-1});m.shadow.normalBias=.012;m.shadow.radius=4;S.add(m);const l2=new T.DirectionalLight('#dfe6ff',.8);l2.position.set(4,2,-3);S.add(l2);const fl=new T.Mesh(new T.CircleGeometry(12,40).rotateX(-Math.PI/2),new T.ShadowMaterial({opacity:.22}));fl.receiveShadow=true;S.add(fl);
    const cam=new T.PerspectiveCamera(8.1,W/H,.1,60),o=(await KingDavid.load(),KingDavid.wood().forEach(m=>m.color.setScalar(1)),await Braided.load(),(q=>{q.traverse(o=>{if(o.isMesh&&o.material.map)o.material.color.setScalar(1)});return q})(Braided.pawn()));S.add(o);const out=document.createElement('canvas');out.width=W;out.height=H;const x=out.getContext('2d');x.imageSmoothingQuality='high';return V.map(([a,e,lie])=>{o.rotation.set(0,a,0);o.position.set(0,0,0);if(lie){o.rotation.set(-Math.PI/2+.0,0,a,'ZXY');o.position.set(0,.33,.75)}fl.visible=e>-.2;const d=12,cy=lie?.35:.8;cam.position.set(0,cy+Math.sin(e)*d,Math.cos(e)*d);cam.up.set(0,1,0);cam.lookAt(0,cy,0);R.render(S,cam);x.drawImage(R.domElement,0,0,W,H);return out.toDataURL('image/png')})}''');await b.close();return r
r=asyncio.run(main());w=Image.new('RGB',(460*len(r),860))
for i,u in enumerate(r): w.paste(Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB'),(i*460,0))
w.save(sys.argv[1])
