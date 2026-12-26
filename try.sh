lim() { perl -e 'alarm shift; exec @ARGV' "$@"; echo "   exit $?, second $SECONDS"; }
uname -m; sw_vers -productVersion; mkdir -p ~/.pc bin pics; echo no > ~/.pc/library-auto; ln -sf "$PC" bin/pc; export PATH=$PWD/bin:$PATH
echo "== the program over and over"; lim 420 python -u adminprobe.py 6 2>&1 | cut -c1-900
for i in 1 2 3; do echo "== the job, $i"; lim 120 python -u test/jobs_mac.py "as an administrator" 2>&1 | cut -c1-600; done
