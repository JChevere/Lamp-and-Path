import sys
from PIL import Image
o,c,r,W,H,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),*map(int,sys.argv[4:6]),sys.argv[6];w=Image.new('RGB',(c*W,r*H),'#fbf1e4')
for j in range(r):
  for i in range(c): q=Image.open(f'{o}_{j}_{i}.png').convert('RGBA');w.paste(q,(i*W,j*H),q)
w.save(out)
