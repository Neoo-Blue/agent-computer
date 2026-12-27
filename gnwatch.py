# beside pc: is GNOME's overview up, which window has the keys, and where is the pointer? Every change with its time
import os, sys, time
sys.path.insert(0, '/src'); os.environ['PC_ALONE'] = '1'
import pc; G = sys.modules['pc_gnome']; end = time.time() + float(sys.argv[1]); had = None; at = None
while time.time() < end:
    try: r = G.ask('Look'); x = r['over'], r['modal'], r['front'], [(w['h'] % 1000, (w['title'] or '')[:20], w['box']) for w in r['windows']]; p = tuple(r['pointer'])
    except BaseException as e: x = type(e).__name__; p = None
    if x != had or p != at: print(f'WATCH {time.time() % 1000:8.3f}', p, *((x if isinstance(x, tuple) else (x,)) if x != had else ()), flush=True); had, at = x, p
    time.sleep(.004)
