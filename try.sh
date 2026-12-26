sw_vers -productVersion; mkdir -p ~/.pc bin; echo no > ~/.pc/library-auto; ln -sf "$PC" bin/pc; export PATH=$PWD/bin:$PATH
lim() { perl -e 'alarm shift; exec @ARGV' "$@"; echo "   exit $?, second $SECONDS"; }
echo "== last"; lim 280 python -u finder9.py 2>&1 | cut -c1-420
echo "== exam"; for i in 1 2; do lim 200 python -u test/basics.py files crowd 2>&1 | cut -c1-600; done
echo "== clicks"; lim 280 python -u finder7.py 2>&1 | cut -c1-420
