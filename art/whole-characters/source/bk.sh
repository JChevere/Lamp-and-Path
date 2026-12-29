# bk.sh part out colour const file
python3 bake.py /tmp/$2 2048 "[\"$1\"]" "$3" 8 2>&1 | grep "kept\|baked\|rror"; python3 pack.py /tmp/$2 x 84 ${6:-1536} ${7:-768} $4 $5
