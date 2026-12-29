s=open('trygame.py').read()
i=s.index("    n=int(sys.argv[1])");j=s.index("await b.close()")
s=s[:i]+"""    n=1;await pg.evaluate(f"document.querySelector('#b-levels').onclick();document.querySelector('#lv-{n}').click();document.querySelector('#b-begin').click()");await pg.wait_for_timeout(4500)
    import base64
    r=await pg.evaluate('''async ([W,H]) => { const {R,scene}=DBG,T=THREE,out=[]; scene.children.forEach(o=>{ if(!o.isLight&&o.visible)o.visible=false; });
      const fl=new T.Mesh(new T.CircleGeometry(6,48).rotateX(-Math.PI/2),new T.MeshStandardMaterial({color:'#8d87b5',roughness:.95})); fl.receiveShadow=true; scene.add(fl); scene.background=new T.Color('#4a3c5c'); scene.fog.near=200; scene.fog.far=400; R.setPixelRatio(1); R.setSize(W,H,false);
      const mk=[()=>Pieces.david(false,'young'),()=>Pieces.david(false),()=>Pieces.david(false,'king'),()=>Pieces.david(false,'armour'),()=>Pieces.david(false,'sword'),()=>Pieces.david(true),()=>Pieces.guard('p',false)];
      for (const f of mk) { const g=f(); scene.add(g); for (const v of [[-.45,.35,1],[.3,1.0,1.0],[-.6,.5,-1]]) { const c=new T.PerspectiveCamera(22,W/H,.1,200),t=new T.Vector3(0,.82,0); c.position.copy(t).add(new T.Vector3(...v).normalize().multiplyScalar(6.6)); c.lookAt(t); R.setRenderTarget(null); R.shadowMap.needsUpdate=true; R.render(scene,c); out.push(R.domElement.toDataURL('image/png')); } scene.remove(g); }
      return out; }''',[500,640])
    for k,u in enumerate(r): open(f'/tmp/w_{k}.png','wb').write(base64.b64decode(u.split(',')[1]))
    """+s[j:]
open('close3t.py','w').write(s)
