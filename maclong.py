# what a step does while it takes long: the way pc is in, whenever it changes
import collections, os, subprocess, sys, threading, time
os.environ['PC_ALONE'] = '1'
import pc; H = pc.H; E = pc.E; S = H.S
def trace(words, text=None, over=2.5):
    main = threading.get_ident(); log = []; stop = []; t0 = time.time()
    def look():
        last = None
        while not stop:
            f = sys._current_frames().get(main); st = []
            while f:
                b = os.path.basename(f.f_code.co_filename)
                if b.startswith('pc') and b != 'pc_go.py': st.append(f'{b[:-3].replace("pc_", "")}.{f.f_code.co_name}:{f.f_lineno}')
                f = f.f_back
            st = st[::-1]; st = [x for x in st if not x.startswith(('pc.main', 'pc.go', 'pc.lend', 'pc.do_', 'pc.perform', 'pc.play', 'eyes_else.asked', 'pc.<'))]; st = [x[3:] if x.startswith('pc.') else x for x in st][:9]; k = ' > '.join(st)
            for i, g in sys._current_frames().items():  # and what is being read beside it
                if i in (main, threading.get_ident()): continue
                while g:
                    if g.f_code.co_name in ('seen_in', 'reads', 'again_read'): k += f'   || {g.f_code.co_name}'; break
                    g = g.f_back
            if k != last: log.append([time.time() - t0, k]); last = k
            time.sleep(.02)
    w = threading.Thread(target=look, daemon=True); w.start()
    try: pc.main(list(words), text) if text else pc.main(list(words)); r = 'ok'
    except BaseException as e: r = f'{type(e).__name__} {str(e)[:200]}'
    secs = time.time() - t0; stop.append(1); w.join(); print(f'\n##### {" ".join(words)[:90]}: {secs:.2f} s {r}', flush=True)
    log.append([secs, '']); rows = [(a, b[0] - a, k) for (a, k), b in zip(log, log[1:])]; [print(f'   {a:6.2f} +{d:.2f}  {k[:260]}') for a, d, k in rows if d > .09]
    return secs
which = sys.argv[1:]
if 'monitor' in which:
    for i in range(5):
        print('\n========== round', i + 1); p = subprocess.Popen(['sleep', '98765'])
        trace(['do'], 'open "Activity Monitor"\ntype "activity monitor" sleep Search\nclick "activity monitor" sleep\nclick "activity monitor" "View > Quit Process"\nclick "activity monitor" "Force Quit"')
        print('   it has ended' if p.poll() is not None or not time.sleep(1.5) and p.poll() is not None else '   it is still there'); p.poll() is None and p.kill(); trace(['close', 'activity monitor']); subprocess.run(['killall', 'Activity Monitor'], capture_output=True); time.sleep(4)
if 'safari' in which:
    import http.server
    PAGE = '<title>Lamp orders</title><h1>Lamps</h1><label>Name <input id=a></label><p><label>Lamp <select><option>Desk<option>Floor</select></label><p><label>Day <input type=date></label><p><label><input type=checkbox> Gift</label><p><button onclick="document.title=document.getElementById(\'a\').value">Find lamps</button>'
    class Q(http.server.BaseHTTPRequestHandler):
        def do_GET(s): s.send_response(200); s.send_header('Content-Type', 'text/html'); s.end_headers(); s.wfile.write(PAGE.encode())
        def log_message(s, *a): pass
    v = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Q); threading.Thread(target=v.serve_forever, daemon=True).start()
    for i in range(4):
        print('\n========== page', i + 1); trace(['do'], f'open Safari http://127.0.0.1:{v.server_address[1]}/?{i}\nwait safari "Find lamps" 20\ntype safari "Ann Miller" Name\ntype safari Floor Lamp\nclick safari "Find lamps"'); time.sleep(.5); trace(['close', 'safari']); time.sleep(1.5)
