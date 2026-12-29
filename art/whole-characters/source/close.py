from PIL import Image
a=[Image.open(f'/tmp/c_{k}.png').convert('RGB') for k in range(5)];w=Image.new('RGB',(2400,2200))
for i,q in enumerate(a): w.paste(q,(i%3*800,i//3*1100))
b=Image.open('/tmp/t_board.png').convert('RGB');b=b.crop((0,300,b.width,1500));b.thumbnail((800,1100));w.paste(b,(1600,1100));w.save('/tmp/m.png')