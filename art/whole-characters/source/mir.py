import re
s=open('upview.py').read()
s=s.replace("get scene()","get mir() { return planks.userData.polish.mir.value; }, get scene()")
i=s.index("await b.close()")
s=s[:i]+"""r=await pg.evaluate('''()=>{const {R}=DBG,T=THREE,q=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({uniforms:{m:{value:DBG.mir}},vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'varying vec2 u;uniform sampler2D m;void main(){vec4 c=texture2D(m,vec2(u.x,u.y));gl_FragColor=vec4(u.x<.0?vec3(c.a):c.rgb,1.);if(c.a<.01)gl_FragColor=vec4(0.,1.,0.,1.);}'}));const s=new T.Scene();s.add(q);R.setRenderTarget(null);R.render(s,new T.Camera());return R.domElement.toDataURL('image/jpeg')}''')
    import base64;open('/tmp/mir.jpg','wb').write(base64.b64decode(r.split(',')[1]))
    """+s[i:]
open('/tmp/mirt.py','w').write(s)
