uname -m; sw_vers -productVersion; mkdir -p ~/.pc bin; echo no > ~/.pc/library-auto; ln -sf "$PC" bin/pc; export PATH=$PWD/bin:$PATH
defaults write com.apple.dock autohide -bool false; killall Dock; sleep 3
echo "== the way back out of a folder"; N=7 perl -e 'alarm shift; exec @ARGV' 900 python -u back2.py; echo "exit $?"
