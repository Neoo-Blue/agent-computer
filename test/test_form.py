"""A web form with every kind of field, filled in through pc and read back from the page itself: what the page says counts, not what pc says.
python test/test_form.py chrome|firefox|msedge|safari   PC = the command, pc by itself"""
import os, pathlib, re, subprocess, sys, time
PC = os.environ.get('PC', 'pc'); B = sys.argv[1] if len(sys.argv) > 1 else 'chrome'; bad = []
page = (pathlib.Path(__file__).parent / 'form.html').resolve().as_uri()
def pc(*a, text=None): r = subprocess.run([PC, *a], input=text, capture_output=True, encoding='utf-8', errors='replace', timeout=90); return r.stdout + r.stderr
def told(): m = re.search(r'statictext:.*?(\S+ ; .*)', pc('see', B, ';')); return m[1].strip() if m else ''
if B == 'chrome': pc('web', text=f'new_tab("{page}"); wait_for_load()')
else: pc('open', B, page); time.sleep(2)
for date, both, month, volume, count, town, word, many, fruit in (('2027-03-14', '2027-04-05 21:20', '2027-08', 25, 7, 'Bergen', 's3cret', 'two', 'Pear'), ('2031-12-31', '2030-01-02 00:05', '2029-12', 50, 12, 'Oslo', 'ab', 'three', 'Apple')):
    t = time.time(); out = pc('do', text='\n'.join(f'type {B} "{v}" "{f}"' for v, f in ((date, 'Date'), (both, 'Both'), (month, 'Month'), (volume, 'Volume'), (count, 'Count'), (town, 'Town'), (word, 'Password'), (many, 'Many'), (fruit, 'Fruit'))) + f'\nclick {B} Tell'); t = time.time() - t
    want = ' ; '.join(map(str, (date, both.replace(' ', 'T'), month, volume, count, town, len(word), many, fruit))); got = told(); ok = got == want
    print('ok  ' if ok else 'BAD ', B, f'{t:.1f} s', got if ok else f'wanted {want}\n     got    {got}\n{out}'); ok or bad.append(want)
sys.exit(print('all right' if not bad else f'{len(bad)} wrong') or bool(bad))
