# only this: does the press on a page that has just been turned to arrive? The next branch against the core before it
uname -m; sw_vers -productVersion; mkdir -p ~/.pc; echo no > ~/.pc/library-auto; export PC_SOLO=1
for round in 1 2; do for c in core .; do perl -e 'alarm shift; exec @ARGV' 420 python -u tabs.py "$PWD/$c" 40 2>&1 | cut -c1-900; done; done
