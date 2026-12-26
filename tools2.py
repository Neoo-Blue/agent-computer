# what the tools of a program are called now, with their keys and what they are for: tools2.py CODE "PROGRAM[|FILE]" [WINDOW]
import os, re, sys, time
CODE, APP = sys.argv[1], sys.argv[2]
sys.path.insert(0, CODE); os.environ['PC_ALONE'] = '1'; import pc; H, E, S = pc.H, pc.E, pc.H.S
print('####', APP, pc.step(['open', *APP.split('|')])[0][:90].replace('\n', ' | ')); time.sleep(.7); w = pc.window(sys.argv[3] if len(sys.argv) > 3 else os.path.basename(APP.split('|')[0]).lower())
def took(full, f=getattr(S, 'remarks', None)):
    ts = []
    for _ in range(7): t = time.time(); ns = E.tree(w['hwnd'], full=full); ts.append(time.time() - t)
    return ns, sorted(ts)[3] * 1000
ns, a = took(False); x = E._tools if hasattr(E, '_tools') else None
if x: E._tools = lambda *a: None
_, b = took(False)
if x: E._tools = x
fs, c = took(True); t = [n for n in fs if n.get('ref_id') and n['role'] in ('button', 'switch', 'combobox', 'checkbox', 'incrementor', 'menubutton', 'radiobutton', 'slider', 'textfield', 'tab')]
print(f'{len(ns)} parts, read in {a:.0f} ms, without the names of tools {b:.0f} ms, with all keys {c:.0f} ms; {len(t)} controls, {sum(not n["name"] for n in t)} without a name, {sum(bool(n.get("keys")) for n in t)} with keys, {sum(bool(n.get("says")) for n in t)} that say more')
for n in t:
    if n['role'] not in ('tab',): print(f"  {n['role'][:9]:9} {str(n['name'])[:52]!r:54} {str(n.get('keys') or ''):14} {(n.get('says') or '')[:150]}")
os._exit(0)
