# Whole carved characters

The full-body wooden characters, 29 December 2026. They are the only characters in the game.

- `pictures/` – the sheets shown for each character.
- `source/` – the carving, painting and packing scripts. `helm4.pkl.xz` holds the carved shapes (unpack with `xz -dk`). The scripts are working files with paths from the machine they were made on.

| Characters | Files in the main folder |
| --- | --- |
| Young, grown and King David | `young.js` `grown.js` `king.js` `davids.js` |
| Saul's red and violet guards (one shared body) | `saulbody.js` `soldier.js` `violet.js` |
| Saul's gold guard | `goldguard.js` |
| Four Philistines (one shared body) | `philbody.js` `greenarcher.js` `philred.js` `philgold.js` `philviolet.js` |
| Goliath | `goliath.js` |
| David's men and his brothers (one shared robed body) | `robekit.js` |
| King Saul, on the throne and asleep | `saulkit.js` |
| Samuel | `samuelkit.js` (uses `robekit.js`) |
| Michal | `michalkit.js` (uses `robekit.js`) |

The approved pawn (`base.glb`) is untouched. The first red and gold guards stay in `art/guards` for the record; `soldier.js` and `goldguard.js` are newer. The older pawns and the Classic and Folk sets were taken out of the game on 29 December 2026; they remain in the history of this repository.
