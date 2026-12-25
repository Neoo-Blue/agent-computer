sw_vers -productVersion; mkdir -p ~/.pc; echo no > ~/.pc/library-auto
perl -e 'alarm shift; exec @ARGV' 900 python -u macmix.py drag settings calc 2>&1 | cut -c1-1600
