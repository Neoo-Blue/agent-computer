uname -m; sw_vers -productVersion; mkdir -p ~/.pc bin; echo no > ~/.pc/library-auto; ln -sf "$PC" bin/pc; export PATH=$PWD/bin:$PATH
defaults write com.apple.dock autohide -bool false; killall Dock; sleep 3
echo "== a file onto a folder"; N=8 perl -e 'alarm shift; exec @ARGV' 700 python -u spring.py; echo "exit $?"
