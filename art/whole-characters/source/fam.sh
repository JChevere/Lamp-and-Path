G='kept\|baked\|rror\|materials'
SHARE=1 python3 bake.py /tmp/fb 2048 '["wholeSB"]' '[0.31034,0,0]' 8 2>&1 | grep "$G"
OCC='["wholeSB"]' python3 bake.py /tmp/fr 2048 '["wholeSR"]' '[0.39,0.041,0.015]' 8 2>&1 | grep "$G"
OCC='["wholeSB"]' python3 bake.py /tmp/fv 2048 '["wholeSV"]' '[0.17,0.06,0.50]' 8 2>&1 | grep "$G"
python3 packfam.py body /tmp/fb saulbody.js SaulBody 1536 768 84
python3 packfam.py own /tmp/fr soldier.js Soldier 1024 512 84 SaulBody '[.5655, .05125, .018]' '[1, 1, 1]' '[1, 1, 1]'
python3 packfam.py own /tmp/fv violet.js VioletGuard 1024 512 84 SaulBody '[.2465, .075, .6]' '[.46, .47, .83]' '[.5, .48, .55]'
echo ALLDONE
