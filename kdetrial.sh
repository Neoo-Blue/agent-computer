. /home/mo/env; cd /home/mo; pc library off > /dev/null; export PC_PICS=/tmp/pics XDG_DATA_HOME=/home/mo/.local/share; PY=~/.pc/py/bin/python; mkdir -p ~/.local/share
busctl --user call org.kde.KWin /KWin org.kde.KWin supportInformation | sed 's/\\n/\n/g' | grep -iE 'compositing type|opengl renderer'
pc check; what=$1; shift
case "$*" in *controls*) $PY /src/kpanel.py;; esac
case $what in
view) timeout 150 $PY -u /src/wayprobe.py /src 2>&1 | cut -c1-400; echo; timeout 200 $PY -u /src/doomview.py /src /usr/games/chocolate-doom /usr/share/games/doom/freedoom1.wad 2>&1 | cut -c1-400;;
pages) for b in 'google-chrome --ozone-platform=wayland --no-first-run --no-default-browser-check' firefox; do echo "== a long page: ${b%% *}"; timeout 120 $PY -u /src/longpages.py /src "$b" 2>&1 | cut -c1-600; done; for b in google-chrome firefox; do echo "== lists over a page: $b"; timeout 120 $PY -u /src/chk3.py /src $b click 2>&1 | cut -c1-600; done;;
late2) timeout 400 $PY -u /src/late.py /src kate kcalc mousepad gnumeric 2>&1 | cut -c1-420;;
reader) printf '<title>Shop</title><h1>Fruit</h1><p>Three apples</p><button>Buy</button><a href=x>More</a><input aria-label=Name>' > /tmp/shop.html; timeout 200 $PY -u /src/reader.py /src kate kcalc 'dolphin /src' okular 'google-chrome --ozone-platform=wayland --no-first-run --no-default-browser-check /tmp/shop.html' gnumeric 2>&1 | cut -c1-420;;
basics) for p in $*; do echo "#### $p"; timeout 240 $PY -u /src/test/basics.py $p 2>&1 | cut -c1-900; done;;
marks) timeout 900 $PY -u /src/marklate.py /src 10 old new old new old- 2>&1 | cut -c1-260;;
lines) for b in 0 4 8; do timeout 300 $PY -u /src/typo3.py /src 40 $b 2>&1 | cut -c1-900; done; for b in 0 4 8; do timeout 300 $PY -u /src/typo3.py /src 15 $b core 2>&1 | cut -c1-900; done;;
core) timeout 600 $PY -u /src/test/task_play.py --show 2>&1 | cut -c1-420;;
jobs) timeout 900 $PY -u /src/test/jobs.py $* 2>&1 | cut -c1-900;;
saves) timeout 900 $PY -u /src/test/saves.py $* 2>&1 | cut -c1-900;;
esac
bash /src/reader-state.sh 'after the exam'; pc shot | head -1 | xargs -I{} cp {} /tmp/pics/end.png; tail -3 /tmp/kwin.txt
