rm -f /tmp/a_*; TEAM='[[0.10,0.035,0.33]]' timeout 500 python3 showfull.py '[["wholeV"]]' '[[20,10],[-40,10],[180,8],[140,8],[75,20],[230,15]]' 14 '[500,600]' /tmp/a 1.0 .026 2>&1 | grep -i "error\|Trace"; python3 -c "
from PIL import Image
w=Image.new('RGB',(3000,600),'#b9a99c')
for i in range(6): m=Image.open(f'/tmp/a_0_{i}.png').convert('RGBA');w.paste(m,(i*500,0),m)
w.save('/tmp/m.png')"
