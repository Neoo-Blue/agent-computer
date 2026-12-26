lim() { perl -e 'alarm shift; exec @ARGV' "$@"; echo "   exit $?, second $SECONDS"; }
one() { n=$1; s=$2; shift 2; t=$SECONDS; perl -e 'alarm shift; exec @ARGV' $s python -u "$@" test/$n.py > log.txt 2>&1; c=$?; echo "== $n: exit $c, $((SECONDS - t)) s: $(grep -c '^ok' log.txt) ok, $(grep -c '^BAD' log.txt) bad; $(tail -1 log.txt | cut -c1-200)"; grep '^BAD' log.txt | cut -c1-500; [ $c != 0 ] && tail -12 log.txt | grep -v '^BAD\|^ok' | cut -c1-400; return 0; }
uname -m; sw_vers -productVersion; mkdir -p ~/.pc bin; echo no > ~/.pc/library-auto
killall TextEdit Preview "Disk Utility" "Activity Monitor" Safari 2>/dev/null; rm -rf ~/Library/"Saved Application State"/com.apple.TextEdit.savedState
ln -sf "$PC" bin/pc; export PATH=$PWD/bin:$PATH
echo "== the new core"; defaults write com.apple.dock autohide -bool false; killall Dock; sleep 3; export PC_TASK_LOG=1; lim 600 python -u test/task_play.py --show 2>&1 | cut -c1-420
echo "== the first job"; python first.py 1 | cut -c1-260 | head -150
echo "== the field of a page"; lim 100 python -u webfield.py . 2>&1 | cut -c1-700
echo "== what shortcuts do"; lim 120 python -u cmdprobe.py 2>&1 | cut -c1-300
echo "== cmd+delete"; lim 120 python -u delprobe.py 2>&1 | cut -c1-700
echo "== opening by a path"; killall TextEdit; sleep 1; lim 150 python -u openprobe.py 2>&1 | cut -c1-900
for t in world asks; do one test_$t 200; grep -iE "wrong|not right|FAIL|expected" log.txt | head -30 | cut -c1-400; grep -v "^ok" log.txt | head -60 | cut -c1-300; done
