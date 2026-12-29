from PIL import Image,ImageDraw,ImageFont
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',40)
a=Image.open('/tmp/before_board.png').convert('RGB');b=Image.open('/tmp/t_board.png').convert('RGB');w=Image.new('RGB',(2360,2860),'#2b1c33');d=ImageDraw.Draw(w)
for i,(q,t) in enumerate(((a,'Before'),(b,'With the new light'))):
    x=i*1190;d.text((x+585,38),t,font=f,fill='#fff3e2',anchor='mm');w.paste(q.crop((0,330,1170,1840)),(x,76));w.paste(q.crop((760,620,1100,980)).resize((1170,1239),Image.LANCZOS),(x,1610))
w.save('New light before and after.png');w.resize((1652,2002)).save('/tmp/m.png')
