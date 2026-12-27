uname -m; sw_vers -productVersion; mkdir -p ~/.pc bin; echo no > ~/.pc/library-auto; ln -sf "$PC" bin/pc; export PATH=$PWD/bin:$PATH
defaults write com.apple.dock autohide -bool false; killall Dock; sleep 3
lim() { perl -e 'alarm shift; exec @ARGV' "$@"; }
echo "== files"; lim 100 python -u test/basics.py files 2>&1 | cut -c1-600
echo "== columns"; lim 200 python -u cols2.py; echo "exit $?"
echo "== and once more"; lim 200 python -u cols2.py; echo "exit $?"
