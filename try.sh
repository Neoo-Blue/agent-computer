uname -m; sw_vers -productVersion; mkdir -p ~/.pc bin; echo no > ~/.pc/library-auto; ln -sf "$PC" bin/pc; export PATH=$PWD/bin:$PATH
defaults write com.apple.dock autohide -bool false; killall Dock; sleep 3
lim() { perl -e 'alarm shift; exec @ARGV' "$@"; }
echo "== copies"; lim 200 python -u copy.py; echo "exit $?"
echo "== columns"; lim 200 python -u cols.py; echo "exit $?"
