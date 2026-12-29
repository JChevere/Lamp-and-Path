from PIL import Image,ImageDraw,ImageFont
b='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf';f=ImageFont.truetype(b,30);h=ImageFont.truetype(b,26)
S1=[('h',0,'01  Philistine reed crown'),('f',0,'02  Israelite helmet'),('h',2,'03  Philistine crested helmet'),('f',1,'04  Moabite reinforced helmet'),('h',4,'07  Ammonite gate guard'),('h',5,'08  Aramean cone helmet'),('h',6,'09  Desert hood')]
S2=[('g',0,'13  Riveted helmet'),('g',1,'14  Reinforced leather helmet'),('f',2,'15  Philistine feathered war crown'),('g',3,'16  Green guard helmet'),('g',4,'17  Royal commander helmet'),('g',5,'Round helmet (from the soldier kit)')]
for n,L in(('Helmet collection 1',S1),('Helmet collection 2',S2)):
    R=440+46-20;w=Image.new('RGB',(2000,50+R*len(L)),'#fbf1e4');d=ImageDraw.Draw(w)
    for i,t in enumerate(['FRONT','FRONT 3/4','PROFILE','BACK','FROM ABOVE']): d.text((i*400+200,28),t,font=h,fill='#3a2318',anchor='mm')
    for j,(p,k,t) in enumerate(L):
        y=50+j*R
        for i in range(5): q=Image.open(f'/tmp/{p}_{k}_{i}.png').convert('RGBA').crop((0,20,400,440));w.paste(q,(i*400,y+46),q)
        d.rectangle((0,y,2000,y+44),fill='#eddcc6');d.text((24,y+22),t,font=f,fill='#3a2318',anchor='lm')
    w.save(n+'.png')
w=Image.new('RGB',(2000,1320),'#fbf1e4')
for i in range(13): q=Image.open(f'/tmp/b_{i}_0.png').convert('RGBA');w.paste(q,(i%5*400,i//5*440),q)
w.save('/tmp/m.png')
