"""What the menus of a program say that a shortcut does, and how long it takes to ask"""
import os, sys, time
os.environ['PC_ALONE'] = '1'; import pc
for app, ks in (('TextEdit', ['cmd+shift+s', 'cmd+s', 'cmd+p']), ('Finder', ['cmd+backspace', 'cmd+delete', 'cmd+shift+backspace', 'cmd+n']), ('Mail', ['cmd+shift+d', 'cmd+n', 'cmd+alt+j'])):
    try: print(app, str(pc.step(['open', app])[0])[:160].replace('\n', ' | ')); time.sleep(1.5); w = pc.window(app)
    except Exception as e: print('  ', type(e).__name__, str(e)[:300]); continue
    for k in ks:
        t = time.time()
        try: got = pc.command_of(w, k)
        except Exception as e: got = f'{type(e).__name__}: {str(e)[:200]}'
        print(f'   {k:20} {got!r}  {time.time() - t:.2f} s', flush=True)
os._exit(0)
