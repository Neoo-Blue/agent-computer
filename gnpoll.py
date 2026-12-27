# beside pc save: what stands in the field for the name, looked at a hundred times a second
import os, sys, time
sys.path.insert(0, '/src'); os.environ['PC_ALONE'] = '1'
import pc, pc_save as V; E = pc.E; end = time.time() + float(sys.argv[1]); had = None; f = None; seen = set()
say = lambda *a: print(f'{time.time() % 1000:8.3f}', *a, flush=True)
while time.time() < end:
    try:
        if not f:
            for v in pc.windows():
                if 'ave' in v['title']:
                    c = V.field_for(pc.controls(v))
                    if c: f = c['ref_id']; say('the field is there', v['title'], repr(c.get('value')))
            if not f: time.sleep(.01); continue
        m = E.now(f)
        if not m: say('the field is gone'); f = None; had = None; continue
        x = m.get('value')
        if x != had: say(repr(x), m.get('states')); had = x
    except BaseException as x:
        if type(x).__name__ not in seen: seen.add(type(x).__name__); say(type(x).__name__, str(x)[:120])
        f = None
    time.sleep(.002)
