python3 close3t.py; python3 -c "
from PIL import Image
w=Image.new('RGB',(2100,1155))
for k in range(21): w.paste(Image.open(f'/tmp/w_{k}.png').convert('RGB').resize((300,385)),(k//3*300,k%3*385))
w.save('/tmp/m.png')"
