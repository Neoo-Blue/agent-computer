"""A button on a page that has just been turned to: does the press arrive? tabs.py CODE N"""
import contextlib, io, json, os, pathlib, subprocess, sys, tempfile, time
CODE, N = sys.argv[1], int(sys.argv[2]); sys.path.insert(0, CODE); os.environ['PC_ALONE'] = '1'
HERE = pathlib.Path(__file__).resolve().parent; D = pathlib.Path(tempfile.mkdtemp()); OUT = D / 'state.json'
src = (HERE / 'test/window_mac.swift').read_text(); a = 'w.makeKeyAndOrderFront(nil); app.activate'; assert src.count(a) == 1 and src.count('Array(log.suffix(200))') == 1
src = src.replace('Array(log.suffix(200))', 'Array(log)').replace(a, '''NSEvent.addLocalMonitorForEvents(matching: [.leftMouseDown, .leftMouseUp]) { e in let p = e.locationInWindow, v = w.contentView!.superview!.hitTest(p); log.append("\\(e.type == .leftMouseDown ? "down" : "up") \\(Int(p.x)),\\(Int(w.frame.height - p.y)) \\(v.map { String(describing: type(of: $0)) } ?? "nothing") n\\(e.clickCount) t\\(Int(e.timestamp * 1000) % 100000)"); return e }
''' + a)
(D / 'w.swift').write_text(src); subprocess.run(['swiftc', '-O', str(D / 'w.swift'), '-o', str(D / 'window')], check=True, stderr=subprocess.DEVNULL); p = subprocess.Popen([str(D / 'window'), str(OUT)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def state():
    for _ in range(100):
        try: return json.loads(OUT.read_text())
        except (OSError, ValueError): time.sleep(.02)
def until(f, secs=3):
    end = time.time() + secs
    while time.time() < end:
        if f(): return True
        time.sleep(.03)
    return False
end = time.time() + 25
while not OUT.exists() and time.time() < end: time.sleep(.1)
time.sleep(1); import pc; H = pc.H; real, did = H.click, []
def click(h, x, y, *a, **k): t = time.perf_counter(); did.append([x, y, t]); r = real(h, x, y, *a, **k); did[-1].append(time.perf_counter() - t); return r
H.click = click
def do(text):
    b = io.StringIO()
    with contextlib.redirect_stdout(b), contextlib.redirect_stderr(b):
        try: pc.main(['do'], text)
        except SystemExit: pass
        except Exception as e: print('fell over', type(e).__name__, e)
    return b.getvalue()
A = 'Basics Exam'; wrong = 0; took = []
for i in range(N):
    do(f'click "{A}" "First page"'); first = until(lambda: state()['tab'] == 0); n = state()['log'].count('second'); at = len(state()['log']); did.clear(); t = time.time()
    said = do(f'click "{A}" "Second page"\nclick "{A}" "On the second page"'); took.append(time.time() - t); ok = until(lambda: state()['tab'] == 1 and state()['log'].count('second') > n)
    if not ok:
        wrong += 1; s = state(); print(f'  round {i}: tab {s["tab"]}, first page {first}, presses', [(x, y, round(q - did[0][2], 3), round(r, 3)) for x, y, q, r in did], '| the window saw', s['log'][at:], '| pc said', said.strip()[:160].replace('\n', ' / '), flush=True)
print(f'#### {CODE}: {wrong} of {N} presses on a page just turned to did not arrive; {sorted(took)[N // 2]:.2f} s in the middle', flush=True); p.kill(); os._exit(0)
