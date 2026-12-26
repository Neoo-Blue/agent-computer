. /home/mo/env; cd /home/mo; pc library off > /dev/null; export PC_PICS=/tmp/pics
busctl --user call org.kde.KWin /KWin org.kde.KWin supportInformation | sed 's/\\n/\n/g' | grep -iE 'compositing type|opengl (vendor|renderer|version)'
pc check; pc windows; echo 'one two three' > a.txt; (setsid kate a.txt > /tmp/kate.txt 2>&1 &); sleep 4; pc windows; time pc see kate | head -30
cat > /tmp/shots.py <<'PY'
import os, sys, time
os.environ['PC_ALONE'] = '1'; sys.path.insert(0, '/src')
import pc_linux as S, pc_kde as K, pc_gnome as G
w = next(w for w in S.stack() if 'Kate' in w.title)
for i in range(4):
    t = time.time(); im = K.shot(w.h, ()); a = time.time() - t; t = time.time(); full = K.shot(0, (0, 0, 1280, 800)); print(f'a window {im.size} in {a * 1000:.0f} ms, the screen {full.size} in {(time.time() - t) * 1000:.0f} ms', w.box)
im.save('/tmp/pics/kate.png'); full.save('/tmp/pics/screen.png')
t = time.time(); r = S.picture(w.h); print('picture', r and (r[0], r[1], len(r[2])), f'{(time.time() - t) * 1000:.0f} ms')
PY
~/.pc/py/bin/python /tmp/shots.py
pc look kate | tail -3
for p in ${W:-controls mouse keys drops windows files pages system}; do echo "#### $p"; timeout 150 ~/.pc/py/bin/python -u /src/test/basics.py $p 2>&1 | cut -c1-600; done
tail -3 /tmp/kwin.txt
