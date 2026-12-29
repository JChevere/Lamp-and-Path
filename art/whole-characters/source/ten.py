from PIL import Image,ImageDraw,ImageFont
L=['FRONT','FRONT LEFT 3/4','LEFT PROFILE','BACK LEFT 3/4','BACK','BACK RIGHT 3/4','RIGHT PROFILE','FRONT RIGHT 3/4','TOP','UNDERSIDE'];f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22);t=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34)
for j,n in enumerate(['Swept-back hair with low bun','Curly hair with headband','Topknot with headband']):
    w=Image.new('RGB',(2000,1390),'#fbf1e4');d=ImageDraw.Draw(w);d.text((1000,38),n,font=t,fill='#3a2318',anchor='mm')
    for i in range(10): q=Image.open(f'/tmp/s_{j}_{i}.png').convert('RGBA');x,y=i%5*400,70+i//5*660;w.paste(q,(x,y),q);d.text((x+200,y+634),L[i],font=f,fill='#3a2318',anchor='mm')
    w.save(n+'.png')
