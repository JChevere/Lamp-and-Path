from PIL import Image,ImageDraw,ImageFont
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',38)
W=2340;w=Image.new('RGB',(W,3060),'#2b1c33');d=ImageDraw.Draw(w)
o=Image.open('/tmp/og_0.png').convert('RGB');o=o.resize((765,1118));w.paste(o.crop((0,60,765,1112)),(0,80))
for i,k in enumerate((0,4)): w.paste(Image.open(f'/tmp/c_{k}.png').convert('RGB').resize((765,1052)),(787*(i+1),80))
for i,t in enumerate(('Original','New','New, from behind')): d.text((787*i+382,40),t,font=f,fill='#ffd27a',anchor='mm')
b=Image.open('/tmp/t_board.png').convert('RGB');w.paste(b.crop((0,430,1170,1880)).resize((1530,1896)),(0,1160))
for i,k in enumerate((1,2)): w.paste(Image.open(f'/tmp/c_{k}.png').convert('RGB').resize((790,1086)).crop((0,60,790,1002)),(1552,1160+i*954))
w.save('Gold guard before and after.png');w.resize((1170,1530)).save('/tmp/m.png')
