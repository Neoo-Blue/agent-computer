# beside pc: is GNOME's overview up, and which window has the keys? Every change with its time
import os, sys, time
sys.path.insert(0, '/src'); os.environ['PC_ALONE'] = '1'
import pc; G = sys.modules['pc_gnome']; end = time.time() + float(sys.argv[1]); had = None
while time.time() < end:
    try: r = G.ask('Look'); x = r['over'], r['modal'], r['front'], [(w['h'] % 1000, (w['title'] or '')[:20], w['box']) for w in r['windows']]
    except BaseException as e: x = type(e).__name__
    if x != had: print(f'WATCH {time.time() % 1000:8.3f}', *(x if isinstance(x, tuple) else (x,)), flush=True); had = x
    time.sleep(.01)
