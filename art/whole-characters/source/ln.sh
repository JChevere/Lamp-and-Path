rm -f /tmp/z_*.png; python3 line.py; python3 -c "
from PIL import Image,ImageDraw
import json
L=json.load(open('/tmp/size.json'));w=Image.new('RGB',(9*230,900));d=ImageDraw.Draw(w)
import os
for k,(n,c) in enumerate(L):
    if os.path.exists(f'/tmp/z_{k}.png'):
        x,y=k%9*230,k//9*450;w.paste(Image.open(f'/tmp/z_{k}.png').convert('RGB').crop((55,0,285,450)),(x,y));d.text((x+8,y+8),n,fill='white')
        for f,col in((1.0,'#ff0'),):
            pass
for r in range(2):
    for h,col in((1.31,'#66ffcc'),): yy=int(r*450+450*(1-(h+.125)/2.25));d.line((0,yy,2070,yy),fill=col)
w.save('/tmp/m.png')"
