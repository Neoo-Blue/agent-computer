lim() { perl -e 'alarm shift; exec @ARGV' "$@"; echo "   exit $?, second $SECONDS"; }
form() { echo "== form $1"; lim 90 python -u test/test_form.py $1 2>&1 | cut -c1-900; python -c "
from probe_base import *; pic('form-$1')"; }
one() { n=$1; s=$2; shift 2; t=$SECONDS; perl -e 'alarm shift; exec @ARGV' $s python -u "$@" test/$n.py > log.txt 2>&1; c=$?; echo "== $n: exit $c, $((SECONDS - t)) s: $(grep -c '^ok' log.txt) ok, $(grep -c '^BAD' log.txt) bad; $(tail -1 log.txt | cut -c1-200)"; grep '^BAD' log.txt | cut -c1-500; [ $c != 0 ] && tail -12 log.txt | grep -v '^BAD\|^ok' | cut -c1-400; return 0; }
uname -m; sw_vers -productVersion; swiftc -O test/window_mac.swift -o window 2>&1 | grep -E "error" | head
mkdir -p ~/.pc bin; echo no > ~/.pc/library-auto; ln -sf "$PC" bin/pc; export PATH=$PWD/bin:$PATH
lim 60 python -u probe_t.py question
for i in 1 2 3; do echo "== basics $i"; lim 200 python -u test/basics.py; done
form chrome
lim 90 python -u probe_z.py page_
one test_steps 320
for t in rules read inside own awake play live; do one test_$t 120; done
