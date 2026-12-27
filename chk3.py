# a list of earlier entries over a button, a box, a link and a second field: what the page gets when each is pressed by pc's own hand. chk3.py CODE PROGRAM
import sys, os, time
CODE, WHO = sys.argv[1:3]; sys.path.insert(0, CODE + '/test'); sys.path.insert(0, CODE); os.environ['PC_ALONE'] = '1'
import task_pages as P, pc
H, E, S = pc.H, pc.E, pc.H.S; T = time.monotonic
if os.environ.get('AS_ONE'): real_ = S.under; S.under = lambda x, y: S.owner(u) if (u := real_(x, y)) and (s := S.win(u)) and s.kind == 'tool' and S.owner(u) else u  # as on Wayland, where the desktop tells nothing of such a list
LOG = '<script>' + P.SEND + 'for(const q of ["mousedown","click","change","input"])addEventListener(q,e=>send({log:q+" "+(e.target.id||e.target.tagName||"page")+" "+(e.target.value||"")}),true)</script>'
body = '<title>Form Trial %s</title><form id=f action=/real%s><label>Colour<br><input id=one name=colour></label><p id=under>%s</form>' + LOG
under = {'button': '<button id=b>Go on</button>', 'box': '<label><input type=checkbox id=box>Send me news</label>', 'link': '<a href="#there" id=link>More about it</a>', 'field': '<input id=two name=second aria-label="Second">', 'menu': '<select id=sel aria-label="Size"><option>small<option>large</select>'}
web, url = P.serve({k: P.STYLE + body % (k + WHO, '', v) for k, v in under.items()} | {'real': P.STYLE + '<title>Form Trial done</title><h1>Thank you</h1>' + LOG})
def page(k): pc.step(['open', WHO, url + k]); end = T() + 8; time.sleep(1.2)
def win(k):
    end = T() + 8
    while T() < end:
        if w := next((v for v in pc.windows() if f'Form Trial {k}{WHO}' in v['title']), None): return w
        time.sleep(.1)
def one(h, name, role):
    end = T() + 5
    while T() < end:
        if n := next((n for n in E.find(h, name) if n.get('ref_id') and n['role'] in role), None): return n
        time.sleep(.1)
def typed(w, t='vio'):
    h = w['hwnd']; f = one(h, 'Colour', ('textfield', 'combobox')); b = f['bounds']; H.click(h, int(b['x'] + 60), int(b['y'] + 10)); time.sleep(.3); H.press(h, 'ctrl+a'); H.signs(h, t); time.sleep(.8)
page('button'); w = win('button'); typed(w, 'violet'); H.press(w['hwnd'], 'enter'); time.sleep(1.5); print('sent once:', [v['title'][:40] for v in pc.windows()][:1])
for k, (name, role) in {'button': ('Go on', ('button',)), 'box': ('Send me news', ('checkbox',)), 'link': ('More about it', ('link',)), 'field': ('Second', ('textfield', 'combobox')), 'menu': ('Size', ('combobox',))}.items():
    page(k); w = win(k); h = w['hwnd']; typed(w); n = one(h, name, role); b = n['bounds']; at = int(b['x'] + min(b['width'] / 2, 30)), int(b['y'] + b['height'] / 2); u = S.under(*at); s = S.win(u); P.SENT.clear()
    print(f'== {k}: at {at} lies', 'the page' if u == h else (s.kind, s.title, s.box, S.owner(u) == h, 'tops', S.tops(u)), 'popups', E.popups(w['pid']), 'hits', E.hits(n['ref_id'], *at), flush=True)
    for how in sys.argv[3:]:
        t = T()
        try: r = E.act(n['ref_id'], how) if how in ('press', 'focus') else pc.own_press('click', w, n, {})
        except Exception as e: r = repr(e)
        took = T() - t; time.sleep(.6); f = E.focused(); print('  ', how, r, f'{took:.2f} s', '| page heard', [x['log'] for x in P.sent(k)], '| cursor in', f and (f['role'], f.get('name'), f.get('value')), '| list still there', S.win(u) is not None and u != h, '|', [v['title'][:30] for v in pc.windows()][:1], flush=True)
os._exit(0)
