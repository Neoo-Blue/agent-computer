sw_vers -productVersion; perl -e 'alarm shift; exec @ARGV' 200 python -u cmdprobe.py 2>&1 | cut -c1-600
