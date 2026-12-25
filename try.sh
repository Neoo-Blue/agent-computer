sw_vers -productVersion; mkdir -p ~/.pc; echo no > ~/.pc/library-auto
perl -e 'alarm shift; exec @ARGV' 600 python -u maclong.py monitor 2>&1 | cut -c1-420
perl -e 'alarm shift; exec @ARGV' 400 python -u maclong.py safari 2>&1 | cut -c1-420
