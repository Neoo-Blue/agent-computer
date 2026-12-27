lim() { perl -e 'alarm shift; exec @ARGV' "$@"; echo "   exit $?, second $SECONDS"; }
one() { n=$1; s=$2; shift 2; t=$SECONDS; perl -e 'alarm shift; exec @ARGV' $s python -u "$@" test/$n.py > log.txt 2>&1; c=$?; echo "== $n: exit $c, $((SECONDS - t)) s: $(grep -c '^ok' log.txt) ok, $(grep -c '^BAD' log.txt) bad; $(tail -1 log.txt | cut -c1-200)"; grep '^BAD\|^WRONG' log.txt | cut -c1-700; [ $c != 0 ] && tail -12 log.txt | grep -v '^BAD\|^ok' | cut -c1-400; return 0; }
uname -m; sw_vers -productVersion; mkdir -p ~/.pc bin; echo no > ~/.pc/library-auto
killall TextEdit Preview "Disk Utility" "Activity Monitor" Safari 2>/dev/null; rm -rf ~/Library/"Saved Application State"/com.apple.TextEdit.savedState
ln -sf "$PC" bin/pc; export PATH=$PWD/bin:$PATH
defaults write com.apple.dock autohide -bool false; killall Dock; sleep 3
echo "== basics"; lim 330 python -u test/basics.py
echo "== jobs"; lim 420 python -u test/jobs_mac.py 2>&1 | cut -c1-600
echo "== the new core"; export PC_TASK_LOG=1; lim 400 python -u test/task_play.py --show 2>&1 | cut -c1-420; unset PC_TASK_LOG
echo "== a 3D game"; brew install -q chocolate-doom > /tmp/brew.txt 2>&1 || tail -3 /tmp/brew.txt; curl -sSLo /tmp/fd.zip https://github.com/freedoom/freedoom/releases/download/v0.13.0/freedoom-0.13.0.zip && unzip -qo /tmp/fd.zip -d /tmp/fd; lim 200 python -u doomview.py $PWD "$(command -v chocolate-doom)" /tmp/fd/freedoom-0.13.0/freedoom1.wad 2>&1 | cut -c1-400
one test_steps 400
for t in names rules read inside own live save behind world asks shell task trouble react orders ways hand view; do one test_$t 120; done
