uname -m; sw_vers -productVersion; mkdir -p ~/.pc bin; echo no > ~/.pc/library-auto; ln -sf "$PC" bin/pc; export PATH=$PWD/bin:$PATH
defaults write com.apple.dock autohide -bool false; killall Dock; sleep 3
lim() { perl -e 'alarm shift; exec @ARGV' "$@"; }
echo "== held too long, the first time only"; N=12 lim 700 python -u back3.py; echo "exit $?"
echo "== copies"; lim 200 python -u copyway.py; echo "exit $?"
