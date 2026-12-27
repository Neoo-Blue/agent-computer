# Trying the view in real 3D games

Scripts from the work on pull request #19. They are no part of `pc`, and this branch is not meant to be merged. They are quick tools: the paths are those of an Ubuntu with X11, and TREE is the folder with `pc.py`. No model is needed.

| script | what it tells |
|---|---|
| `doomview.py TREE GAME WAD` | Freedoom in Chocolate Doom, on Linux and on a Mac: how far the mouse turns the view at eight places, how well `aim` hits, and whether a small program gets the words for a view |
| `cube_places.py TREE` | the same measuring in AssaultCube (X11), where the mouse also looks up and down |
| `cubeview.py TREE` | AssaultCube once: measuring, `aim`, `level`, once round |
| `wayprobe.py TREE` | GNOME and KDE: where the pointer has to be for a turn to reach a game, and what the desktop tells of the pointer |
| `cube_rec.py TREE`, `doom_rec.py TREE` | record pictures before and after turns of known size, into /tmp |
| `side2.offline.py`, `side3.offline.py`, `updown4.offline.py`, `halves.offline.py` | compare ways of reading a turn on those recordings, in about a minute |
| `quests.py TREE FIRST LAST`, `homes.py TREE PC_LIVE FIRST LAST` | the building and the way home of `test_sight` with other beginnings |
| `levels.py TREE PC_LIVE TILT TIMES` | `level()` from a steep look, over and over, with every try of the measuring |

Games: `apt install chocolate-doom freedoom assaultcube`. The recordings are not here, they are made again in two minutes.
