. /home/mo/env; cd /home/mo; pc library off > /dev/null; export PC_PICS=/tmp/pics
pc check; pc windows; (setsid kate > /tmp/kate.txt 2>&1 &); sleep 4; pc windows; time pc see kate | head -30; pc look kate | tail -3
for p in ${W:-controls mouse keys drops windows}; do echo "#### $p"; timeout 150 ~/.pc/py/bin/python -u /src/test/basics.py $p 2>&1 | cut -c1-600; done
