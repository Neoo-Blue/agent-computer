lim() { perl -e 'alarm shift; exec @ARGV' "$@"; echo "   exit $?, second $SECONDS"; }
uname -m; sw_vers -productVersion; mkdir -p ~/.pc; echo no > ~/.pc/library-auto
echo "== where the time goes"; lim 900 python -u macprof.py 2>&1 | cut -c1-1000
