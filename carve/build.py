# Rebuilds kingdavid.js after a change to the pawn's shape (pawn.py) or paint (woods.py). Run from the project folder:
#   pip install numpy scipy scikit-image fast-simplification trimesh pillow opencv-python-headless
#   python3 carve/build.py
import subprocess,sys
for f in('pawn.py','pawnpack.py'): subprocess.run([sys.executable,'carve/'+f],check=True)
s=open('kingdavid.js').read();t=s[s.index('// King David stands in'):];a,b=t.index('D = {'),t.index(', me = { on: true')
open('kingdavid.js','w').write(open('carve/pawn.js').read()+'\n'+t[:a]+'D = '+open('pawns.json').read()+t[b:]);print('kingdavid.js rebuilt')
