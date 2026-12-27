. /src/gnome-env.sh; export PC=/home/mo/.local/bin/pc PC_PICS=/tmp/pics; PY="$HOME/.pc/py/bin/python -u"; pc library off > /dev/null; pc check | head -12
case $1 in
view) timeout 150 $PY /src/wayprobe.py /src 2>&1 | cut -c1-400; echo; timeout 200 $PY /src/doomview.py /src /usr/games/chocolate-doom /usr/share/games/doom/freedoom1.wad 2>&1 | cut -c1-400; pc shot | head -1 | xargs -I{} cp {} /tmp/pics/doom.png;;
pages) for b in 'google-chrome --ozone-platform=wayland --no-first-run --no-default-browser-check' firefox; do echo "== a long page: ${b%% *}"; timeout 120 $PY -u /src/longpages.py /src "$b" 2>&1 | cut -c1-600; done; for b in google-chrome firefox; do echo "== lists over a page: $b"; timeout 120 $PY -u /src/chk3.py /src $b click 2>&1 | cut -c1-600; done;;
late2) printf '<title>Shop</title><h1>Fruit</h1><p>Three apples</p><button>Buy</button><a href=x>More</a><input aria-label=Name>' > /tmp/shop.html; export QT_QPA_PLATFORM=wayland; timeout 400 $PY /src/late.py /src kate gnome-text-editor gnome-calculator mousepad 'google-chrome --ozone-platform=wayland --no-first-run --no-default-browser-check /tmp/shop.html' 2>&1 | cut -c1-420;;
reader) printf '<title>Shop</title><h1>Fruit</h1><p>Three apples</p><button>Buy</button><a href=x>More</a><input aria-label=Name>' > /tmp/shop.html; export QT_QPA_PLATFORM=wayland; timeout 200 $PY /src/reader.py /src 'kate' 'gnome-text-editor' 'google-chrome --ozone-platform=wayland --no-first-run --no-default-browser-check /tmp/shop.html' 'libreoffice --calc --norestore' 'nautilus /src' 2>&1 | cut -c1-420;;
basics) for p in controls mouse keys drops windows files crowd pages system; do echo "== $p"; timeout 240 $PY /src/test/basics.py $p 2>&1 | cut -c1-700; done;;
sub*) timeout 200 $PY /src/subsep.py /src 12 2>&1 | cut -c1-900; for b in 0 4 8; do timeout 260 $PY /src/submenu.py /src 40 $b 2>&1 | cut -c1-1500; done;;
typo2*) for b in 0 4 8; do timeout 420 $PY /src/typo2.py /src 40 $b 2>&1 | cut -c1-900; done;;
lines*) for b in 0 4 8; do timeout 300 $PY /src/typo3.py /src 40 $b 2>&1 | cut -c1-900; done; for b in 0 4 8; do timeout 300 $PY /src/typo3.py /src 25 $b core 2>&1 | cut -c1-900; done;;
typ*) for b in 0 4 8; do timeout 400 $PY /src/typo.py /src 40 $b long 2>&1 | cut -c1-900; done;;
ways*) timeout 330 $PY /src/subways.py /src 250 ${1#ways} 2>&1 | cut -c1-400;;
race*) timeout 330 $PY /src/subrace.py /src 12 2>&1 | cut -c1-900;;
core) export PC_TASK_LOG=1; timeout 600 $PY /src/test/task_play.py --show 2>&1 | cut -c1-420; $PY /src/first.py 1 | cut -c1-260 | head -150;;
boxold|boxnew) T=/tmp/tree_$1; rm -rf $T; cp -r /src $T; [ $1 = boxold ] && cp /src/before61.py $T/pc_world.py; sed -i 's/^            a.ok = False; a.why = str(e) if isinstance/            isinstance(e, ValueError) and __import__("traceback").print_exc()\n&/' $T/pc_task.py; grep -c 'print_exc()' $T/pc_task.py; sed -i '4s/shutil\.rmtree/print/' $T/test/basics.py; sed -n 4p $T/test/basics.py | grep -c 'print, D\|print(D'; for i in $(seq 24); do echo "##### round $i"; timeout 70 $PY $T/test/task_play.py editor --show 2>&1 | grep -a "^BAD\|^ok\|box can\|File \"\|all right" | cut -c1-330; pkill -f gnome-text-editor; sleep .5; rm -rf ~/.local/share/org.gnome.TextEditor ~/.cache/org.gnome.TextEditor ~/.local/state/org.gnome.TextEditor; done;;
field) timeout 200 $PY /src/webfield.py /src 2>&1 | cut -c1-700;;
path) timeout 400 $PY /src/gnpath.py 2>&1 | cut -c1-700;;
late) timeout 200 $PY /src/gnlate.py 2>&1 | cut -c1-1500;;
jobs) timeout 900 $PY /src/test/jobs.py kate gnumeric inkscape audacity gimp 2>&1 | cut -c1-900;;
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
bash /src/reader-state.sh 'after the exam'; pc shot | head -1 | xargs -I{} cp {} /tmp/pics/end.png; tail -3 /tmp/shell.txt
