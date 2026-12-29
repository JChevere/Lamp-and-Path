# For any AI helper working in this repository

Read `README.md` first. It holds the design rules, who does what, and what each file does.

- Never push to `main`. Work on a branch and open a pull request, so that Jorge can approve it.
- Put new character sheets in `art/<character-name>/`. Do not change the files in `carved/` by hand; `art/whole-characters/source/slim.py` writes them. The tools in `carve/` made the earlier pawns, which are no longer in the game.
- Remove nothing from the game unless Jorge asked for it.
- Original work only: no code, levels, names or art from other games.
- Before you finish, run `node carve/check-levels.js`. Every level must be solvable.
