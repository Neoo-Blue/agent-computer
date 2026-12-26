. /src/gnome-env.sh; export PC=/home/mo/.local/bin/pc PC_PICS=/tmp/pics; PY="$HOME/.pc/py/bin/python -u"; pc library off > /dev/null; pc check | head -12
case $1 in
basics) for p in controls mouse keys drops windows files crowd pages system; do echo "== $p"; timeout 240 $PY /src/test/basics.py $p 2>&1 | cut -c1-700; done;;
jobs) timeout 900 $PY /src/test/jobs.py kate gnumeric inkscape audacity gimp 2>&1 | cut -c1-900;;
far) timeout 300 $PY /src/gnfar.py 2>&1 | cut -c1-420;;
list) timeout 300 $PY /src/gnlist.py 2>&1 | cut -c1-520;;
list2) timeout 300 $PY /src/gnlist2.py 2>&1 | cut -c1-900;;
saves) timeout 900 $PY /src/test/saves.py kate gnumeric inkscape audacity gimp mousepad editor 2>&1 | cut -c1-400;;
esac
pc shot | head -1 | xargs -I{} cp {} /tmp/pics/end.png; tail -3 /tmp/shell.txt
