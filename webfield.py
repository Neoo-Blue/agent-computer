# pull request 11: where in its window does the page of pc's own browser begin, and where on it is the field of a game? Checked against the picture of the window
import contextlib, io, os, pathlib, sys, time
sys.path.insert(0, sys.argv[1]); os.environ['PC_ALONE'] = '1'
import pc, numpy as np
out = lambda *a: print(*a, file=sys.__stdout__, flush=True)
def quiet(*a, text=None):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        try:
            if text is not None: sys.stdin = io.StringIO(text)
            pc.main(list(a))
        except BaseException as x: print(type(x).__name__, str(x)[:300])
    return f.getvalue().replace('\n', ' / ')[:300]
PAGE = "<!doctype html><title>field check</title><body style='margin:0;background:#ff00ff;overflow:hidden'><canvas id=c width=300 height=200 style='position:absolute;left:100px;top:50px'></canvas><script>const g=c.getContext('2d');g.fillStyle='#00ff00';g.fillRect(0,0,300,200);addEventListener('mousedown',e=>document.title='pressed '+e.clientX+' '+e.clientY)</script>"
p = pathlib.Path(os.environ.get('TMPDIR', '/tmp')) / 'field.html'; p.write_text(PAGE)
out('opened', quiet('web', text=f'new_tab("file://{p}"); wait_for_load(); print(page_info())')); time.sleep(1.5)
def where(q, rgb):  # left, top, right, bottom of that colour in the picture of the window
    m = (abs(q[..., :3].astype(int) - np.array(rgb)) < 40).all(2); ys, xs = np.where(m); return (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1, int(m.sum())) if len(xs) else None
for how in ('as it is', 'left', 'restore', 'full'):
    w = next((w for w in pc.windows() if w['pid'] == pc.browser_pid()), None)
    if not w: out('no window of the own browser', [(x['app_name'], x['title'][:40], x['pid']) for x in pc.windows()], pc.browser_pid()); break
    if how != 'as it is': out('place', how, quiet('place', w['id'], how)); time.sleep(1.2); w = pc.window(w['id'])
    a, b, buf = pc.H.picture(w['hwnd']); im = np.frombuffer(bytes(buf), np.uint8).reshape(b, a, 4)[..., 2::-1]; b_ = w['bounds']; z = a / b_['width']
    t = pc.own_tab(w); f = pc.own_field(w); c = pc.page_corner(w, t) if t else None
    mag, gre = where(im, (255, 0, 255)), where(im, (0, 255, 0)); sc = lambda r: r and tuple(round(x / z) for x in r[:4])
    out(how, '| window', tuple(b_.values()), 'picture', (a, b), 'scale', round(z, 2), '| own_tab', bool(t), '| page corner told', c, 'seen', sc(mag) and sc(mag)[:2], '| field told', f, 'seen', sc(gre) and (sc(gre)[0], sc(gre)[1], sc(gre)[2] - sc(gre)[0], sc(gre)[3] - sc(gre)[1]))
