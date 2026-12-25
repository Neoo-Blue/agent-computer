sw_vers -productVersion; perl -e 'alarm shift; exec @ARGV' 200 python -u barprobe.py 2>&1 | cut -c1-900
