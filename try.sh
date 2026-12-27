uname -m; sw_vers -productVersion; mkdir -p ~/.pc bin; echo no > ~/.pc/library-auto; ln -sf "$PC" bin/pc; export PATH=$PWD/bin:$PATH
defaults write com.apple.dock autohide -bool false; killall Dock; sleep 3
lim() { perl -e 'alarm shift; exec @ARGV' "$@"; }
for i in 1 2 3; do echo "== files $i"; lim 240 python -u test/basics.py files 2>&1 | cut -c1-600; done
for i in 1 2 3; do echo "== columns $i"; lim 300 python -u cols2.py; echo "exit $?"; done
