"""cmd+delete in the real Finder: a file goes to the Trash, delete alone leaves it, and the new core asks before it"""
import os, pathlib, sys, time
os.environ['PC_ALONE'] = '1'; import pc, pc_world, pc_asks
d = pathlib.Path('/tmp/delprobe'); d.mkdir(exist_ok=True); f = [d / n for n in ('one apple.txt', 'two pears.txt', 'three plums.txt')]; [x.write_text(x.stem) for x in f]
print(str(pc.step(['open', str(d)])[0])[:200].replace('\n', ' | ')); time.sleep(1.5)
def there(): return [x.name for x in f if x.exists()]
for name, key in (('two pears.txt', 'delete'), ('two pears.txt', 'cmd+delete'), ('three plums.txt', 'command+delete')):
    a = str(pc.step(['click', 'finder', name])[0])[:120].replace('\n', ' | '); t = time.time(); b = str(pc.step(['key', 'finder', key])[0])[:160].replace('\n', ' | '); time.sleep(1.2); print(f'   {name:16} {key:15} click: {a} | key: {b} | still there: {there()} ({time.time() - t:.1f} s)', flush=True)
asked = []; pc.ask = lambda q, *yes: asked.append(q) or (yes[0] if 0 else False); pc.ask.silent = False
W = pc_world.World(pc, 'x'); w = next(x for x in W.windows() if 'finder' in W.raw[x.id]['app_name'].lower() and 'delprobe' in x.title.lower()); W.to_front(w); pc.step(['click', 'finder', 'one apple.txt']); time.sleep(.4)
try: W.keys(['cmd+delete']); r = 'pressed'
except Exception as e: r = f'{type(e).__name__}: {str(e)[:200]}'
time.sleep(1); print('   the new core:', r, '| asked:', asked, '| still there:', there()); print('#### right' if there() == ['one apple.txt'] and asked else '#### NOT AS EXPECTED')
os._exit(0)
