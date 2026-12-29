from PIL import Image,ImageDraw,ImageFont
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',32)
w=Image.new('RGB',(1560,2560),'#2b1c33');d=ImageDraw.Draw(w)
for r,(p,t) in enumerate((('o','The first red guard'),('n','The new red guard'))):
    y=r*820;d.text((780,y+30),t,font=f,fill='#fff3e2',anchor='mm')
    for i,k in enumerate((0,3,4)): w.paste(Image.open(f'/tmp/{p}_{k}.png').convert('RGB'),(i*520,y+60))
d.text((780,1670),'On the board',font=f,fill='#fff3e2',anchor='mm');b=Image.open('/tmp/t_board.png').convert('RGB');b=b.crop((0,560,1170,1200));b=b.resize((1560,int(640*1560/1170)));w.paste(b,(0,1700));w.save('Red guard before and after.png')
a=Image.new('RGB',(1600,1100));a.paste(Image.open('/tmp/c_1.png').convert('RGB'),(0,0));a.paste(Image.open('/tmp/c_3.png').convert('RGB'),(800,0));a.save('/tmp/m.png')
