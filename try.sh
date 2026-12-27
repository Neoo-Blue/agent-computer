uname -m; sw_vers -productVersion; mkdir -p ~/.pc bin; echo no > ~/.pc/library-auto; ln -sf "$PC" bin/pc; export PATH=$PWD/bin:$PATH
defaults write com.apple.dock autohide -bool false; killall Dock; sleep 3
lim() { perl -e 'alarm shift; exec @ARGV' "$@"; }
echo "== where a file lies"; lim 90 python -u urls.py; echo "exit $?"
echo "== with the mend"; N=6 lim 500 python -u back3.py; echo "exit $?"
echo "== without any key"; N=4 lim 400 python -u back2.py; echo "exit $?"
