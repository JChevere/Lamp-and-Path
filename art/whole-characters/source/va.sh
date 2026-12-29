rm -f /tmp/a_*; TEAM='[[0.10,0.035,0.33]]' timeout 500 python3 showfull.py '[["wholeV"]]' '[[180,8],[140,8],[-140,8],[70,8],[5,6]]' 14 '[500,600]' /tmp/a 1.75 .035 2>&1 | grep -i "error\|Trace"; python3 -c "
from PIL import Image
w=Image.new('RGB',(2500,600),'#b9a99c')
for i in range(5): m=Image.open(f'/tmp/a_0_{i}.png').convert('RGBA');w.paste(m,(i*500,0),m)
w.save('/tmp/m.png')"
