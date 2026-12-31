"""Only a trial: the three jobs in Notepad one after the other, as in the exam, until the third goes wrong. What lies there then?"""
import os, pathlib, re, shutil, sys, time
sys.path.insert(0, 'test'); sys.argv = ['parts.py', 'notepad_save', 'notepad_long_text', 'notepad_replace', 'notepad_append']; import parts as B
E, H = B.E, B.H; k = [0]
def photo(name): k[0] += 1; m = re.search(r'[A-Z]:\\[^\n]+\.(jpg|png)', B.ask('shot')); m and shutil.copy(m[0], f'pics/{k[0]:02}-{name}{pathlib.Path(m[0]).suffix}')
def look(when):
    for w in B.of('notepad'):
        t = E.tree(w['hwnd']); f = E.focused(); g = H.focus().focus; print(f'      {when}: {w["title"]!r} text {next((c.get("value") for c in t if str(c.get("cls")).startswith("RichEdit")), None)!r:.90} fields {[n["name"] for n in t if n["role"] == "textfield"]} focus {(f or {}).get("role")}:{(f or {}).get("name")} {H.cls(g) if g else "-"} tabs {[n["name"][:16] + ("+" if "selected" in n["states"] else "") for n in t if n["role"] == "tab" and n.get("cls") == "ListViewItem"]}', flush=True)
def notepad_replace():
    ok = B.notepad_replace.__wrapped__() if hasattr(B.notepad_replace, '__wrapped__') else B.notepad_replace()
    if not ok:
        photo('bad'); look('as it lies there'); w = B.of('notepad')[0]
        for i in range(3): H.press(w['hwnd'], 'ctrl+h'); time.sleep(.8); look(f'ctrl+h once more, {i + 1}')
        photo('then')
    return ok
end = time.time() + 460; n = 0; bad = 0
while time.time() < end: [(B.T / x).unlink(missing_ok=True) for x in ('list.txt', 'long.txt', 'pets.txt', 'diary.txt')]; n += 1; bad += B.run([B.notepad_save, B.notepad_long_text, notepad_replace, B.notepad_append], 'again')
print(f'{bad} of {n} rounds had something wrong')
