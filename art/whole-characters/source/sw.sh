TEAM='[[0.39,0.041,0.015],[0.39,0.041,0.015],[0.39,0.041,0.015]]' python3 showfull.py '[["wholeA"],["wholeB"],["wholeC"]]' '[[0,6],[28,8],[-50,8],[180,8],[20,48]]' 14 '[480,680]' /tmp/k .84 0.0285 > /tmp/log 2>&1; grep Error /tmp/log | head -3; python3 -c "
from PIL import Image
w=Image.new('RGB',(2400,2040),'#fbf1e4')
for j in range(3):
    for i in range(5): q=Image.open(f'/tmp/k_{j}_{i}.png').convert('RGBA');w.paste(q,(i*480,j*680),q)
w.save('/tmp/m.png')"
