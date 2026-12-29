TEAM='[[0.62,0.27,0.03],[0.39,0.041,0.015]]' python3 showfull.py '[["wholeG2"],["wholeB2"]]' '[[180,12],[-140,16],[90,6],[30,12]]' ${1:-12} '[460,600]' /tmp/h .9 .028 2>&1 | grep -i "error\|Trace"; python3 -c "
from PIL import Image
w=Image.new('RGB',(1840,1200),'#b9a99c')
for j in range(2):
  for i in range(4):
    m=Image.open(f'/tmp/h_{j}_{i}.png').convert('RGBA');w.paste(m,(i*460,j*600),m)
w.save('/tmp/m.png')"
