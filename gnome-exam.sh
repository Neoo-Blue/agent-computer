. /src/gnome-env.sh; export PC=/home/mo/.local/bin/pc PC_PICS=/tmp/pics; PY="$HOME/.pc/py/bin/python -u"; pc library off > /dev/null; pc check | head -12
case $1 in
basics) for p in controls mouse keys drops windows files crowd pages system; do echo "== $p"; timeout 240 $PY /src/test/basics.py $p 2>&1 | cut -c1-700; done;;
jobs) timeout 900 $PY /src/test/jobs.py kate gnumeric inkscape audacity gimp 2>&1 | cut -c1-900;;
tips) for p in gnome-text-editor gnumeric inkscape gimp nautilus kate; do timeout 100 $PY /src/tipsall.py /src $p 4 2>&1 | cut -c1-420; done;;
tools) for p in gimp inkscape gnumeric gnome-text-editor; do timeout 100 $PY /src/tools2.py /src $p 2>&1 | grep -v onnxruntime | cut -c1-420; done; pc sleep; for x in "gimp|draw a round badge with a word on it" "inkscape|draw a round badge with a word on it"; do a="${x%%|*}"; echo "######## $a"; rm -f ~/.pc/maps/$a.json; timeout 90 pc study $a "${x#*|}" 2>&1 | cut -c1-1500; done;;
again) timeout 400 $PY /src/gnagain.py 24 2>&1 | cut -c1-420;;
againbusy) timeout 400 $PY /src/gnagain.py 24 busy 2>&1 | cut -c1-420;;
crowds) for i in 1 2 3 4 5 6 7 8; do timeout 200 $PY /src/test/basics.py crowd 2>&1 | grep -a "BAD\|list view\|wrong\|all right" | cut -c1-900; done;;
far) timeout 300 $PY /src/gnfar.py 2>&1 | cut -c1-420;;
list) timeout 300 $PY /src/gnlist.py 2>&1 | cut -c1-520;;
list2) timeout 300 $PY /src/gnlist2.py 2>&1 | cut -c1-900;;
false) python3 /src/gnlog.py; pc sleep; for i in 1 2 3; do rm -f /tmp/pclog.txt; timeout 200 $PY /src/test/basics.py crowd 2>&1 | cut -c1-1200; echo "--- log"; tail -90 /tmp/pclog.txt | cut -c1-420; done;;
crowd2) timeout 300 $PY /src/gncrowd.py 2>&1 | cut -c1-900;;
editor2) ls -a /home/mo | tr "\n" " "; for i in 1 2 3 4 5 6 7 8 9 10; do echo "##### round $i"; timeout 40 $PY /src/gnpoll.py 22 2> /dev/null & timeout 60 $PY /src/test/saves.py editor 2>&1 | cut -c1-420; wait; done;;
first*) for i in 1 2 3 4; do rm -f /tmp/acts.log; echo "##### round $i"; timeout 60 $PY /src/test/saves.py editor > /tmp/ed.txt 2>&1; cut -c1-420 /tmp/ed.txt; grep -q BAD /tmp/ed.txt && grep -a "" /tmp/acts.log | cut -c1-700 | tail -70; done;;
ink*) timeout 900 $PY /src/gnink.py 7 2>&1 | cut -c1-900;;
hold*) timeout 300 $PY /src/gnhold.py 2>&1 | cut -c1-420;;
drag5) timeout 200 $PY /src/gnnote.py 2>&1 | cut -c1-700;;
drag6*) timeout 500 $PY /src/gndrag6.py 2>&1 | cut -c1-700;;
drag7) timeout 500 $PY /src/gndrag6.py icons 2>&1 | cut -c1-700;;
drag4*) timeout 500 $PY /src/gndrag42.py 2>&1 | cut -c1-900;;
portal) timeout 300 $PY /src/gnportal.py gnome-text-editor 2>&1 | cut -c1-420;;
portal3|slow) timeout 200 $PY -u /src/gnslow.py 2>&1 | cut -c1-420;;
far2) timeout 200 $PY -u /src/gnraw.py 2>&1 | cut -c1-1500;;
over*) timeout 30 $PY /src/gnwatch.py 22 2>&1 & sleep 1.5; timeout 60 $PY /src/gnover.py 2>&1 | cut -c1-420; wait;;
portal2) timeout 200 $PY /src/gnportal2.py 2>&1 | cut -c1-520;;
drag3) timeout 300 $PY /src/gndrag.py 2>&1 | cut -c1-420;;
editor) timeout 400 $PY /src/gnsave.py 2>&1 | cut -c1-420;;
saves) timeout 900 $PY /src/test/saves.py kate gnumeric inkscape audacity gimp mousepad editor 2>&1 | cut -c1-400;;
esac
pc shot | head -1 | xargs -I{} cp {} /tmp/pics/end.png; tail -3 /tmp/shell.txt
