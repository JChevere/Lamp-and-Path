# Building sets: scenery, pots, Saul's palace and the Judean hills

Carved from Jorge's sheets. Pictures of everything are in `pictures/`; the scripts that carve, paint and pack the pieces are in `source/`.

| In the game | What it is |
| --- | --- |
| `landkit.js`, `carved/landkit.js` | Trees, tent, house, sheepfold, boulders, and the six clay pots |
| `roomkit.js`, `carved/roomkit.js` | The Music Chamber of Saul's house |
| `palacekit.js`, `carved/palacebricks.js` | Pieces 1-72, stacked from 42 carved bricks |
| `hillset.js`, `carved/hillbricks.js` | Pieces 73-90, in a green and a dry season |
| `wildset.js`, `carved/wildbricks.js` | The wilderness set |
| `villageset.js`, `carved/villagebricks.js` | The village and harvest set |
| `frontierset.js`, `carved/frontierbricks.js` | Caves, springs, garrison and strongholds |
| `beastkit.js`, `carved/beastkit.js` | Lions, bears, donkey, sheep and lamb, without eyes (`source/beasts4.py`) |

Each file in `carved/` is fetched only by a level that needs it.

## The rules of the grid

- One square is 48 units (1.6 in the game). David stands 43.
- Every piece covers whole squares, or stands on a line of the grid. It turns in quarter turns.
- Walls use only the outer 5 units of a square. The middle 38 stays free to walk.
- Floors lie at whole levels of 24. The landing of a stair lies halfway. A wall is 48 high and a doorway 72.
- `source/fit.py` sends the widest palace figure through every piece and reports what is in the way.

## Building a level

Give the level a `plan` in `levels.js`:

```js
plan: { ring: { back: [[1, 2], [8, 3], [1, 2]], front: 14 },   // walls round the edge: [piece, squares]
        lay: [[53, 1, 3, 1, { paint: true }]] }                // [piece, square across, square deep, quarter turns, options]
```

`hills: true` gives open ground, and `dry: true` the dry season. Options: `paint`, `L` (length in squares), `open` (0 to 1, for pieces that move). `PalaceKit.make(n).userData.open(t)` moves a piece. Nothing in the rules of the game moves them yet.

The last three levels (28 to 30) are practice boards. Take them out of `levels.js` before this goes live, unless they are wanted.

## The pieces

1. Straight wall
2. Corner wall
3. Open doorway
4. Staircase
5. Raised platform
6. Columned corridor
7. T-junction wall
8. Windowed wall
9. Secret entrance
10. Elevated walkway
11. Balcony
12. Connecting bridge
13. Curved wall
14. Half-height wall
15. Broken wall
16. Stone ramp
17. Corner staircase
18. Underground entrance
19. Crossroads
20. Corner walkway
21. Stair landing
22. Twin doorway
23. Gatehouse
24. Rooftop access
25. Defensive tower
26. Fortress wall
27. Guard post
28. Reinforced gate
29. Wall staircase
30. Breached rampart
31. Interior partition
32. Narrow corridor
33. Recessed doorway
34. Connecting archway
35. Concealed chamber
36. Underground tunnel
37. Courtyard corner
38. Double staircase
39. Sunken platform
40. Raised terrace
41. Covered walkway
42. Rooftop bridge
43. Underground chamber
44. Tunnel junction
45. Hidden staircase
46. Cellar entrance
47. Underground cistern
48. Passage exit
49. Straight channel
50. Channel bend
51. Sluice gate
52. Stepping stones
53. Footbridge
54. Spring basin
55. Pivot bridge
56. Lift gate
57. Sliding wall
58. Rope ferry
59. Counterweight lift
60. Drawbridge
61. Destructible wall
62. Collapsible bridge
63. Movable block
64. Pressure plate
65. Rotating pillar
66. Hidden floor hatch
67. Wooden barricade
68. Movable cart
69. Rope ladder
70. Suspended platform
71. Wooden crank
72. Retractable bridge
73. Rocky cliff
74. Narrow mountain pass
75. Cave entrance
76. Split boulder
77. Natural stone bridge
78. Elevated rocky ledge
79. Straight stream
80. Stream bend
81. Stepping stones
82. Shallow ford
83. Timber footbridge
84. Hidden spring
85. Stone sheepfold
86. Thorn fence
87. Shepherd’s shelter
88. Water trough
89. Olive grove
90. Watchtower
