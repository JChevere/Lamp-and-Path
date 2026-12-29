OCC='["wholeSamB"]' python3 bake.py /tmp/sam 2048 '["wholeSam"]' '[0.17,0.06,0.50]' 8 2>&1 | grep 'kept\|baked\|rror:'
python3 packfam.py own /tmp/sam samuelkit.js SamuelKit 1024 512 84 RobeKit '[0,0,0]' '[0,0,0]' '[0,0,0]'
python3 - <<'E'
o=open('/tmp/bak/samuelkit_wavy.js').read();p='/home/claude/game/try/samuelkit.js';t=open(p).read()
ex=lambda s:(s.index("body = "),s.index("me.M = M"));a,b=ex(o);i,j=ex(t);t=t[:i]+o[a:b]+t[j:];t=o[:o.index('\n')]+t[t.index('\n'):];open(p,'w').write(t)
E
node --check ../try/samuelkit.js; rm -f /tmp/w_*.png /tmp/dv_17.png
python3 samc.py; for i in 0 3 4; do cp /tmp/w_$i.png /tmp/csa_$i.png; done; python3 davt.py 17
python3 - <<'E'
from PIL import Image,ImageDraw,ImageFont
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',32);O=lambda p:Image.open(p).convert('RGB')
w=Image.new('RGB',(2130,1930),'#1b2136');d=ImageDraw.Draw(w);T=lambda x,y,t:d.text((x,y),t,font=f,fill='#ffd27a',anchor='mm')
for i,(p,t) in enumerate((('/tmp/cold.png','Before'),('/tmp/csa_0.png','Lower and rounder'))): w.paste(O(p).resize((1055,1356)).crop((0,150,1055,1130)),(1075*i,62));T(1075*i+527,31,t)
for i,(p,t) in enumerate((('/tmp/csa_3.png','Right side'),('/tmp/csa_4.png','Left side'))): w.paste(O(p).resize((700,900)).crop((0,40,700,870)),(715*i,1100));T(715*i+350,1072,t)
a=O('/tmp/dv_17.png');w.paste(a.crop((520,430,900,880)).resize((700,830),3),(1430,1100));T(1780,1072,'On the board');w.save('Samuel.png');w.resize((1420,1287)).save('/tmp/m.png')
E
