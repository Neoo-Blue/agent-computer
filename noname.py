# how long it takes to say that a window or a control is not there, and where the time goes
import cProfile, contextlib, io, os, pstats, sys, time
sys.path.insert(0, sys.argv[1] if len(sys.argv) > 1 else '.'); os.environ['PC_ALONE'] = '1'
import pc
for w in (['drag', 'old0folder', 'a.txt', 'box', 'ctrl'], ['click', 'old0folder', 'OK'], ['see', 'old0folder'], ['key', 'old0folder', 'ctrl+c'], ['type', 'old0folder', 'x', 'Name'], ['close', 'old0folder']):
    p = cProfile.Profile(); b = io.StringIO(); t = time.time()
    try:
        with contextlib.redirect_stdout(b): p.runcall(pc.main, list(w)); r = 'ok'
    except BaseException as e: r = f'{type(e).__name__} {str(e)[:140]}'
    d = time.time() - t; print(f'{d:6.2f} s  {" ".join(w)}: {r}', flush=True)
    if d > .6:
        o = io.StringIO(); pstats.Stats(p, stream=o).sort_stats('cumulative').print_stats(22); print('\n'.join('      ' + q[:170] for q in o.getvalue().split('\n')[6:] if q.strip()))
