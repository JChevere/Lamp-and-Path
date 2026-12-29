TEAM='[[0.39,0.041,0.015]]' python3 showfull.py '[["full","beard/full","hair/swept-back-lower"]]' '[[0,6],[25,8],[-50,8],[90,5],[180,8],[20,48]]' 16 '[560,760]' /tmp/k .82 0.0285 > /tmp/log 2>&1; grep Error /tmp/log | head -3; python3 -c "
from PIL import Image
w=Image.new('RGB',(1680,1520),'#fbf1e4')
for i in range(6): q=Image.open(f'/tmp/k_0_{i}.png').convert('RGBA');w.paste(q,(i%3*560,i//3*760),q)
w.save('/tmp/m.png')"
