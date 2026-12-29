# all twelve, five views each, two renders at a time
T='[[0.03,0.13,0.125],[0.24,0.10,0.035],[0.39,0.055,0.022],[0.50,0.23,0.045],[0.40,0.045,0.018],[0.045,0.12,0.085],[0.42,0.07,0.025]]'
V='[[0,4],[40,8],[90,4],[180,8],[25,40]]'
TEAM="$T" python3 show3.py '[["reed"],["israel"],["crest"],["moab"],["ammon"],["aram"],["hood"]]' "$V" 12 '[400,440]' /tmp/h 1.4 0.0385 > /tmp/log 2>&1
TEAM='[[0.39,0.041,0.015],[0.20,0.17,0.06],[0.035,0.07,0.13],[0.10,0.12,0.045],[0.33,0.022,0.018]]' python3 show3.py '[["rivet"],["leather2"],["feathers"],["patina"],["royal"]]' "$V" 12 '[400,440]' /tmp/g 1.4 0.0385 > /tmp/log2 2>&1
grep Error /tmp/log /tmp/log2|head -3; python3 sheet.py /tmp/h 5 7 400 440 /tmp/m.png; python3 sheet.py /tmp/g 5 5 400 440 /tmp/m2.png
