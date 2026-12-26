lim() { perl -e 'alarm shift; exec @ARGV' "$@"; echo "   exit $?, second $SECONDS"; }
one() { n=$1; s=$2; shift 2; t=$SECONDS; perl -e 'alarm shift; exec @ARGV' $s python -u "$@" test/$n.py > log.txt 2>&1; c=$?; echo "== $n: exit $c, $((SECONDS - t)) s: $(grep -c '^ok' log.txt) ok, $(grep -c '^BAD' log.txt) bad; $(tail -1 log.txt | cut -c1-200)"; grep '^BAD' log.txt | cut -c1-500; [ $c != 0 ] && tail -12 log.txt | grep -v '^BAD\|^ok' | cut -c1-400; return 0; }
uname -m; sw_vers -productVersion; mkdir -p ~/.pc bin; echo no > ~/.pc/library-auto
echo "== where the time goes"; lim 420 python -u macprof.py 2>&1 | cut -c1-1000
killall TextEdit Preview "Disk Utility" "Activity Monitor" Safari 2>/dev/null; rm -rf ~/Library/"Saved Application State"/com.apple.TextEdit.savedState
ln -sf "$PC" bin/pc; export PATH=$PWD/bin:$PATH
echo "== basics"; defaults write com.apple.dock autohide -bool false; killall Dock; sleep 3; lim 330 python -u test/basics.py
echo "== jobs"; lim 420 python -u test/jobs_mac.py 2>&1 | cut -c1-600
one test_steps 320
for t in rules read inside own awake live save behind; do one test_$t 120; done
echo "== explanations"; for p in TextEdit Finder Preview Safari; do lim 60 python -u tipsall.py . $p 3 2>&1 | cut -c1-420; done
echo "== drags in the list view"; lim 200 python -u dragl.py 2>&1 | cut -c1-400
