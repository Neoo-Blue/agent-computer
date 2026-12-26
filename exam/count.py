"""Counts what stands in results.jsonl: python count.py results.jsonl. Written before the first run that counts, so that how it is counted was fixed before anybody saw a number.
Only runs that count are counted (counts: true); the others were broken off by the line to the model or by the exam itself, and are named at the end."""
import collections, json, statistics, sys
def count(rows):
    out = []; say = out.append; runs = [r for r in rows if r['counts']]; ways = ('old', 'new'); of = lambda **k: [r for r in runs if all(r[a] == b for a, b in k.items())]
    right = lambda x: f'{sum(r["right"] for r in x)} of {len(x)}'; mid = lambda x: f'{statistics.median(r["seconds"] for r in x):.1f} s' if x else '-'; good = lambda x: [r for r in x if r['right']]
    say('| | right | median time, all runs | median time, right runs | over 300 s |'); say('|---|---|---|---|---|')
    for w in ways: x = of(core=w); say(f'| **{w}** | **{right(x)}** | **{mid(x)}** | {mid(good(x))} | {sum(r["over"] for r in x)} |')
    say(''); say('| round | old, right | old, median | new, right | new, median |'); say('|---|---|---|---|---|')
    for n in sorted({r['round'] for r in runs}): say(f'| {n} | ' + ' | '.join(f'{right(x)} | {mid(x)}' for x in (of(core=w, round=n) for w in ways)) + ' |')
    kinds = {r['job']: r.get('kind', '') for r in runs}
    if any(kinds.values()):
        say(''); say('| kind | old, right | old, median | new, right | new, median |'); say('|---|---|---|---|---|')
        for k in dict.fromkeys(kinds[j] for j in sorted(kinds)): say(f'| {k} | ' + ' | '.join(f'{right(x)} | {mid(x)}' for x in ([r for r in of(core=w) if kinds[r['job']] == k] for w in ways)) + ' |')
    say(''); say('| job | old, right | old, median | new, right | new, median |'); say('|---|---|---|---|---|')
    for j in sorted(kinds): say(f'| {j} | ' + ' | '.join(f'{right(x)} | {mid(x)}' for x in (of(core=w, job=j) for w in ways)) + ' |')
    pairs = collections.Counter(); at = {(r['round'], r['job'], r['core']): r for r in runs}
    for (n, j, w), r in at.items():
        if w == 'old' and (o := at.get((n, j, 'new'))): pairs[('both right' if o['right'] else 'only old right') if r['right'] else 'only new right' if o['right'] else 'both wrong'] += 1; pairs['new faster, both right'] += r['right'] and o['right'] and o['seconds'] < r['seconds']
    say(''); say('The same job in the same round: ' + ', '.join(f'{k} {pairs[k]}' for k in ('both right', 'only old right', 'only new right', 'both wrong')) + f'. Where both were right, the new one was the faster one {pairs["new faster, both right"]} times.')
    lost = [r for r in rows if not r['counts']]; say(f'Runs that do not count: {len(lost)}' + (': ' + ', '.join(f'{r["name"]} ({"an error of the exam itself" if "error" in r else "the line broke"})' for r in lost) if lost else '') + '.'); return '\n'.join(out)
def demo():
    row = lambda r, j, c, ok, s, counts=True: dict(round=r, job=j, core=c, right=ok, seconds=s, over=s >= 300, counts=counts, name=f'{r}-{j}-{c}', kind='game' if j == 2 else 'system')
    t = count([row(1, 1, 'old', True, 10), row(1, 1, 'new', True, 4), row(1, 2, 'old', False, 300), row(1, 2, 'new', True, 20), row(1, 2, 'new', False, 1, False)])
    assert '| **old** | **1 of 2** | **155.0 s** | 10.0 s | 1 |' in t and '| **new** | **2 of 2** | **12.0 s** | 12.0 s | 0 |' in t and 'only new right 1' in t and 'faster one 1 times' in t and 'do not count: 1: 1-2-new' in t, t
if __name__ == '__main__': demo(); print(count([json.loads(l) for l in open(sys.argv[1], encoding='utf-8')]))
