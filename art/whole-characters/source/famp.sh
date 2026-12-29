G='kept\|baked\|rror\|materials'
SHARE=1 python3 bake.py /tmp/ab 2048 '["wholePB"]' '[0.31034,0,0]' 8 2>&1 | grep "$G"
python3 packfam.py army /tmp/ab philbody.js PhilBody 1536 768 84
o() { OCC="[\"$2\"]" python3 bake.py /tmp/$1 2048 "[\"$3\"]" "$4" 8 2>&1 | grep "$G"; python3 packfam.py own /tmp/$1 $5 $6 1024 512 84 PhilBody "$7" "$8" "$9" "${10}" ${11}; }
W='[1, 1, 1]'
o aa wholePB wholePA '[0.03,0.36,0.14]' greenarcher.js GreenArcher '[.0435, .45, .168]' "$W" "$W" "$W"
o ar wholePB wholePR '[0.39,0.041,0.015]' philred.js PhilRed '[.5655, .05125, .018]' "$W" "$W" "$W"
o ag wholePL wholePG '[1.0,0.47,0.045]' philgold.js PhilGold '[1.45, .5875, .054]' "$W" "$W" "$W" true
o av wholePB wholePV '[0.17,0.06,0.50]' philviolet.js PhilViolet '[.2465, .075, .6]' '[.46, .47, .83]' '[.5, .48, .55]' '[.624, .603, 2.17]'
echo ALLDONE
