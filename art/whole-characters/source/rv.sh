# rv.sh '["a"],["b"]' teams
rm -f /tmp/v_* /tmp/m.png; TEAM="$2" python3 showfull.py "$1" '[[10,10],[-50,14],[60,14],[-140,22]]' ${3:-12} '[560,720]' /tmp/v .86 .027 2>&1 | grep -i "error\|Trace"; python3 -c "
from PIL import Image,glob" 2>/dev/null; python3 -c "
from PIL import Image
import glob
n=len(glob.glob('/tmp/v_*_0.png'));w=Image.new('RGB',(2240,720*n),'#b9a99c')
for j in range(n):
  for i in range(4): m=Image.open(f'/tmp/v_{j}_{i}.png').convert('RGBA');w.paste(m,(i*560,j*720),m)
w.save('/tmp/m.png')"
