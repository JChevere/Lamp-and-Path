# quick.sh KEY... : several parts in one contact sheet
rm -f /tmp/q_*.png; for n in $1; do bash vv.sh "[[\"whole_$n\"]]" "$2" $3 $4 >/dev/null; cp /tmp/m.png /tmp/q_$n.png; done
python3 - "$1" <<'E'
import sys
from PIL import Image
im=[Image.open(f'/tmp/q_{n}.png') for n in sys.argv[1].split()];w,h=im[0].size;c=3 if w<=1000 else 1;W=Image.new('RGB',(w*c,h*((len(im)+c-1)//c)))
for i,a in enumerate(im): W.paste(a,((i%c)*w,(i//c)*h))
k=min(1,1800/W.size[0]);W.resize((int(W.size[0]*k),int(W.size[1]*k))).save('/tmp/m.png')
E
