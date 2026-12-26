sw_vers -productVersion; mkdir -p ~/.pc bin; echo no > ~/.pc/library-auto; ln -sf "$PC" bin/pc; export PATH=$PWD/bin:$PATH
perl -e 'alarm shift; exec @ARGV' 240 python -u finder3.py 2>&1 | cut -c1-900
