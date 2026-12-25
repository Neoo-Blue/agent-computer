sw_vers -productVersion; mkdir -p ~/.pc; echo no > ~/.pc/library-auto
perl -e 'alarm shift; exec @ARGV' 400 python -u macsave.py 2>&1 | cut -c1-700
