sw_vers -productVersion; mkdir -p ~/.pc bin; echo no > ~/.pc/library-auto
perl -e 'alarm shift; exec @ARGV' 400 python -u maclong.py monitor 2>&1 | cut -c1-420
killall "Activity Monitor" 2>/dev/null; ln -sf "$PC" bin/pc; export PATH=$PWD/bin:$PATH
perl -e 'alarm shift; exec @ARGV' 420 python -u macprof.py settings calculator preview 2>&1 | grep '^#####' | cut -c1-160
perl -e 'alarm shift; exec @ARGV' 420 python -u test/jobs_mac.py 2>&1 | cut -c1-600
