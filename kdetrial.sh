. /home/mo/env; cd /home/mo; pc library off > /dev/null; export PC_PICS=/tmp/pics XDG_DATA_HOME=/home/mo/.local/share; PY=~/.pc/py/bin/python; mkdir -p ~/.local/share
busctl --user call org.kde.KWin /KWin org.kde.KWin supportInformation | sed 's/\\n/\n/g' | grep -iE 'compositing type|opengl renderer'
pc check; what=$1; shift
case "$*" in *controls*) $PY /src/kpanel.py;; esac
case $what in
basics) for p in $*; do echo "#### $p"; timeout 240 $PY -u /src/test/basics.py $p 2>&1 | cut -c1-900; done;;
tips) for p in $*; do timeout 100 $PY -u /src/tipsall.py /src $p 4 2>&1 | cut -c1-420; done;;
jobs) timeout 900 $PY -u /src/test/jobs.py $* 2>&1 | cut -c1-900;;
saves) timeout 900 $PY -u /src/test/saves.py $* 2>&1 | cut -c1-900;;
esac
pc shot | head -1 | xargs -I{} cp {} /tmp/pics/end.png; tail -3 /tmp/kwin.txt
