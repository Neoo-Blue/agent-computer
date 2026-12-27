uname -m; sw_vers -productVersion; mkdir -p ~/.pc bin; echo no > ~/.pc/library-auto; ln -sf "$PC" bin/pc; export PATH=$PWD/bin:$PATH
defaults write com.apple.dock autohide -bool false; killall Dock; sleep 3
lim() { perl -e 'alarm shift; exec @ARGV' "$@"; }
for i in 1 2 3 4 5 6; do echo "== files $i"; lim 100 python -u test/basics.py files 2>&1 | cut -c1-600; done
echo "== held too long, the first time only"; N=12 lim 540 python -u back3.py; echo "exit $?"
echo "== copies"; lim 120 python -u copyway.py; echo "exit $?"
echo "== columns"; lim 120 python -u cols.py; echo "exit $?"
