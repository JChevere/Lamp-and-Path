rm -f /tmp/up_*.png; python3 beamview.py ${1:-1} 0 2>&1 | tail -4; python3 -c "
from PIL import Image
w=Image.new('RGB',(2000,980))
for i,f in enumerate(['up_0','up_1','up_2','t_board']): w.paste(Image.open(f'/tmp/{f}.png').convert('RGB').resize((500,974)),(i*500,0))
w.save('/tmp/m.png')"
