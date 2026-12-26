sw_vers -productVersion; mkdir -p ~/.pc bin; echo no > ~/.pc/library-auto; ln -sf "$PC" bin/pc; export PATH=$PWD/bin:$PATH
lim() { perl -e 'alarm shift; exec @ARGV' "$@"; echo "   exit $?, second $SECONDS"; }
echo "== files and a folder with 300"; lim 240 python -u test/basics.py files crowd 2>&1 | cut -c1-900
echo "== 60 files and twenty drags"; lim 400 python -u finder.py 2>&1 | cut -c1-1500
