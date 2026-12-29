# quick look: rg.sh samples
TEAM='[[0.62,0.27,0.03]]' python3 showfull.py '[["wholeG"]]' '[[30,14],[-50,12],[90,8],[180,12],[-150,18],[0,50]]' ${1:-12} '[560,720]' /tmp/g ${2:-.82} .026 2>&1 | grep -i "error\|Trace" ; python3 -c "
from PIL import Image
w=Image.new('RGB',(1680,1440),'#b9a99c')
for i in range(6):
    m=Image.open(f'/tmp/g_0_{i}.png').convert('RGBA');w.paste(m,(i%3*560,i//3*720),m)
w.save('/tmp/m.png')"
