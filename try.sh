sw_vers -productVersion; mkdir -p ~/.pc bin; echo no > ~/.pc/library-auto; ln -sf "$PC" bin/pc; export PATH=$PWD/bin:$PATH
case $PART in
list*) perl -e 'alarm 400; exec @ARGV' python -u dragl.py 2>&1 | cut -c1-900; perl -e 'alarm 300; exec @ARGV' python -u finder10.py 2>&1 | grep -v "inside\|^   *[a-z]* AX" | cut -c1-500;;
head*) perl -e 'alarm 300; exec @ARGV' python -u header.py 2>&1 | cut -c1-1800;;
copy) perl -e 'alarm 700; exec @ARGV' python -u copydrag.py 2>&1 | cut -c1-900;;
settings) perl -e 'alarm 700; exec @ARGV' python -u macmix.py settings 2>&1 | cut -c1-1200;;
esac
