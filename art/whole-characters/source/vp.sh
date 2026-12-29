# vr.sh parts-json yaws out-count samples
rm -f /tmp/a_*; TEAM='[[0.24,0.012,0.010],[0.62,0.24,0.02],[0.10,0.035,0.33]]' timeout 500 python3 showfull.py "$1" "$2" 12 '[500,640]' /tmp/a ${3:-.95} ${4:-.029} 2>&1 | grep -i "error\|Trace"; python3 -c "
from PIL import Image
import glob
L=sorted(glob.glob('/tmp/a_*.png'));n=min(5,len(L));w=Image.new('RGB',(500*n,640*((len(L)+n-1)//n)),'#b9a99c')
for i,f in enumerate(L): m=Image.open(f).convert('RGBA');w.paste(m,(i%n*500,i//n*640),m)
w.save('/tmp/m.png')"
