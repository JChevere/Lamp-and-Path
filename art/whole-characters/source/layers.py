import re
s=open('trygame.py').read()
i=s.index("    import base64");j=s.index("await b.close()")
s=s[:i]+"""    for k,n in((1,'ao'),(2,'air')):
        await pg.evaluate(f"window.SHOWL={k}");await pg.wait_for_timeout(900);await pg.screenshot(path=f'/tmp/l_{n}.png')
    """+s[j:]
s=s.replace("await pg.route('**/game.js'","ls=open('/home/claude/game/try/lens.js').read().replace(\"s.rgb += m * (1. - s.rgb); }\",\"s.rgb += m * (1. - s.rgb); if (dbg > 1.5) { gl_FragColor = vec4(m * 4., 1.); return; } if (dbg > .5) { gl_FragColor = vec4(vec3(k), 1.); return; } }\").replace('uniform float on;','uniform float on, dbg;').replace(\"on: { value: 0 }\",\"on: { value: 0 }, dbg: { value: 0 }\").replace('L.a.value = full;','L.a.value = full; L.dbg.value = window.SHOWL || 0;');await pg.route('**/lens.js',lambda r:r.fulfill(body=ls,content_type='text/javascript'))\n    await pg.route('**/game.js'",1)
open('trylayers.py','w').write(s)
