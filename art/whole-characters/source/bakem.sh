for i in 0 1 2; do bash bk.sh wholeM$i pm$i '[0.03,0.46,0.42]' DavidMan$i man$i.js 1280 640; sed -i "1s/.*/\/\/ Test: one of David's men, whole figure in smooth wood, as a single piece. Made by hair\/men.py, bake.py and pack.py./" ../try/man$i.js; done
echo ALLDONE
