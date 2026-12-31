import asyncio
from playwright.async_api import async_playwright
JS='''async () => { await PalaceKit.load(); await HillKit.load(); await WildKit.load(); await VillageKit.load(); await FrontierKit.load(); await LandKit.load(); const T=THREE,bad=[]; let n0=0;
 const V=48;
 for (const n of Object.keys(PalaceKit.names)) for (const paint of [false,true,2]) { if (paint===2&&!(+n>72||/^[PBVWCEUFOITSDHGNAKLXMZ]/.test(n))) continue; let log; const o=paint===2?{sand:true}:{paint,dry:paint}; try { log=PalaceKit.log(n,o); } catch(e) { bad.push(n+' FAIL '+e.stack.slice(0,200)); continue; }
  n0++; const [w,d]=PalaceKit.foot(n,o),hx=w*24,hz=d*24; const over={}; for (const [name,x0,y0,z0,x1,y1,z1] of log) { const e=Math.max(-hx-x0,x1-hx,-hz-z0,z1-hz); if (e>(d?7.1:8)&&!/^hill|rubble|cr[A-G]|sh[ABC]|peak|pad|acacia|dune|mound|ripple|fern|vine|fs|tuft|bush|leaf|blades|ears|thorn|limb|bole|sward|twig|fw|reed|dirt/.test(name)) over[name]=Math.max(over[name]||0,e); if (d===0||n==1) { const q=Math.max(-hx-x0,x1-hx); if(w&&q>.3) over[name+' end']=Math.max(over[name+' end']||0,q); } }
  if (Object.keys(over).length) bad.push(n+(paint?'p':'')+' OUT '+JSON.stringify(over,(k,v)=>typeof v==='number'?+v.toFixed(1):v));
  const g=PalaceKit.make(n,{...o,open:n==59?0:1}); g.updateMatrixWorld(true); const mv=[]; if (g.userData.move) for (const [p,m] of Object.entries(g.userData.move)) if (m.visible) m.traverse(c=>{ if(c.isMesh){ const P=c.geometry.attributes.position,v=new T.Vector3(); for(let i=0;i<P.count;i++){ v.fromBufferAttribute(P,i).applyMatrix4(c.matrixWorld).multiplyScalar(30); mv.push([p,v.x,v.y,v.z]); } } });
  const way=PalaceKit.way(n,o).map(([x,z,y])=>[x*V,z*V,y]); const hits={};
  const at=(x,z,y,r,lo)=>{ for (const [name,x0,y0,z0,x1,y1,z1] of log) { if (/^(pave|wheat|curl|hoof|plast|rail|fs3|linen|tuft|fw|sward|dirt|peb|fern|bush|leaf|blades|ears|mound|dune|ripple|crackle|vine|rug)/.test(name)) continue; if (y1<=y+lo||y0>=y+62) continue; const dx=Math.max(x0-x,0,x-x1),dz=Math.max(z0-z,0,z-z1),q=r-Math.hypot(dx,dz); if(q>1){ const k=name+'@'+[x,z,y].map(a=>a.toFixed(0)); hits[k]=Math.max(hits[k]||0,q); } } for (const [p,x1,y1,z1] of mv) if (y1>y+lo&&y1<y+62&&r-Math.hypot(x1-x,z1-z)>1) hits['~'+p+'@'+[x,z,y].map(a=>a.toFixed(0))]=r-Math.hypot(x1-x,z1-z); };
  for (const [x,z,y] of way) at(x,z,y,18,(''+y).match(/^-?(12|36)$/)?8.4:1.9);
  for (let i=1;i<way.length;i++) { const a=way[i-1],b=way[i]; if (Math.abs(a[0]-b[0])+Math.abs(a[1]-b[1])>1.1*V&&!/^(6|10|12|16|26|32|34|36|41|42|43|44|19|20|55|53)$/.test(n)) continue; const up=Math.abs(a[2]-b[2]); for (let t=0;t<=1;t+=.1) at(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t,18,up?14.6:2.5); }
  const K=Object.entries(hits).sort((a,b)=>b[1]-a[1]); if(K.length) bad.push(n+(paint?'p':'')+' BLOCK '+K.length+' '+K.slice(0,3).map(([k,v])=>k+' '+v.toFixed(1)).join(' ; ')); }
 return [n0,bad]; }'''
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader','--allow-file-access-from-files'])
    pg=await b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e));await pg.route('**/*google*/**',lambda r:r.abort())
    await pg.goto('file:///home/claude/game/try/index.html');await pg.wait_for_timeout(2500);r=await pg.evaluate(JS);print(r[0],'checked,',len(r[1]),'problems');print('\n'.join(r[1]));await b.close()
asyncio.run(main())
