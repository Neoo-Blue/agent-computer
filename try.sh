lim() { perl -e 'alarm shift; exec @ARGV' "$@"; echo "   exit $?, second $SECONDS"; }
one() { n=$1; s=$2; shift 2; t=$SECONDS; perl -e 'alarm shift; exec @ARGV' $s python -u "$@" test/$n.py > log.txt 2>&1; c=$?; echo "== $n: exit $c, $((SECONDS - t)) s: $(grep -c '^ok' log.txt) ok, $(grep -c '^BAD' log.txt) bad; $(tail -1 log.txt | cut -c1-200)"; grep '^BAD' log.txt | cut -c1-500; [ $c != 0 ] && tail -12 log.txt | grep -v '^BAD\|^ok' | cut -c1-400; return 0; }
uname -m; sw_vers -productVersion; mkdir -p ~/.pc bin; echo no > ~/.pc/library-auto
killall TextEdit Preview "Disk Utility" "Activity Monitor" Safari 2>/dev/null; rm -rf ~/Library/"Saved Application State"/com.apple.TextEdit.savedState
ln -sf "$PC" bin/pc; export PATH=$PWD/bin:$PATH
echo "== the new core"; defaults write com.apple.dock autohide -bool false; killall Dock; sleep 3; lim 600 python -u test/task_play.py --show 2>&1 | cut -c1-420
for t in orders task world ways react asks reflex rules behind; do one test_$t 200; done
one test_steps 330
