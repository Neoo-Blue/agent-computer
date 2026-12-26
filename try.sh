sw_vers -productVersion; mkdir -p ~/.pc bin; echo no > ~/.pc/library-auto; ln -sf "$PC" bin/pc; export PATH=$PWD/bin:$PATH
lim() { perl -e 'alarm shift; exec @ARGV' "$@"; echo "   exit $?, second $SECONDS"; }
echo "== files and a folder with 300"; lim 240 python -u test/basics.py crowd 2>&1 | cut -c1-900
echo "== the way to one file"; lim 240 python -u finder3.py 2>&1 | tail -30 | cut -c1-600
