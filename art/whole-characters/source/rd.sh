TEAM='[[0.02,0.30,0.28],[0.018,0.045,0.24]]' python3 showfull.py '[["wholeY"],["wholeK"]]' '[[25,12],[-45,12],[90,8],[180,12]]' ${1:-12} '[560,720]' /tmp/v .84 .027 2>&1 | grep -i "error\|Trace"; python3 -c "
from PIL import Image
w=Image.new('RGB',(2240,1440),'#b9a99c')
for j in range(2):
  for i in range(4):
    m=Image.open(f'/tmp/v_{j}_{i}.png').convert('RGBA');w.paste(m,(i*560,j*720),m)
w.save('/tmp/m.png')"
