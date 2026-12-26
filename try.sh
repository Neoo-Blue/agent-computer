sw_vers -productVersion; mkdir -p ~/.pc bin; echo no > ~/.pc/library-auto; ln -sf "$PC" bin/pc; export PATH=$PWD/bin:$PATH
lim() { perl -e 'alarm shift; exec @ARGV' "$@"; echo "   exit $?, second $SECONDS"; }
echo "== from when on"; lim 280 python -u finder5.py 2>&1 | grep -v "^option\|^treeitem\|^button" | cut -c1-300
