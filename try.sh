sw_vers -productVersion; mkdir -p ~/.pc bin; echo no > ~/.pc/library-auto; ln -sf "$PC" bin/pc; export PATH=$PWD/bin:$PATH
lim() { perl -e 'alarm shift; exec @ARGV' "$@"; echo "   exit $?, second $SECONDS"; }
echo "== back up"; lim 240 python -u finder4.py 2>&1 | cut -c1-420
echo "== what ScrollTo does"; lim 240 python -u finder4.py --show 2>&1 | cut -c1-420 | head -60
