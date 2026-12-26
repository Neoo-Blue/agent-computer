"""Counts the results of the sample: python count.py results.jsonl .. [--untouched untouched.jsonl]. Written before the first task of the sample ran. Every task of sample.json gets a line, also one without a result, which counts as 0.
OSWorld's checkers give 1, 0 or a part of 1. The score is their sum over all tasks, as OSWorld counts; "right" is a full 1."""
import collections, json, pathlib, statistics, sys
def count(names, rows, untouched=()):
    at = {}
    for r in rows: at.setdefault(r['name'], r)   # the first result counts
    was = {r['name']: r.get('score') for r in untouched}; out = []; say = out.append; mine = [at.get(n) or dict(name=n, score=None, end='', seconds=None, error='no result') for n in names]; points = [r['score'] or 0 for r in mine]; secs = [r['seconds'] for r in mine if r.get('seconds') is not None]; full = [r for r in mine if r['score'] == 1]
    say(f'**{len(full)} of {len(names)} right. Score {sum(points):.2f} of {len(names)} = {100 * sum(points) / len(names):.1f} %.** Median time {statistics.median(secs):.0f} s over all {len(secs)}' + (f', {statistics.median(r["seconds"] for r in full):.0f} s over the right ones.' if full else '.') if secs else 'no results')
    say(''); say('| program | tasks | right | score | median time |'); say('|---|---|---|---|---|'); by = collections.defaultdict(list); [by[r['name'].split('/')[0]].append(r) for r in mine]
    for k in sorted(by): x = by[k]; t = [r['seconds'] for r in x if r.get('seconds') is not None]; say(f'| {k} | {len(x)} | {sum(r["score"] == 1 for r in x)} | {sum(r["score"] or 0 for r in x):.2f} | ' + (f'{statistics.median(t):.0f} s |' if t else '- |'))
    say(''); say('How they ended: ' + ', '.join(f'{k or "without a result"} {n}' for k, n in collections.Counter(r['end'] for r in mine).most_common()) + '.')
    say(''); say('| | task | result | time | how it ended | ' + ('before anything was done | ' if was else '')); say('|---|---|---|---|---|' + ('---|' if was else ''))
    for i, r in enumerate(mine, 1): say(f'| {i} | `{r["name"]}` | {"-" if r["score"] is None else f"{r["score"]:g}"} | ' + (f'{r["seconds"]:.0f} s' if r.get('seconds') is not None else '-') + f' | {r["end"] or (r.get("error") or "")[:60]} | ' + (f'{"-" if was.get(r["name"]) is None else format(was[r["name"]], "g")} | ' if was else ''))
    return '\n'.join(out)
def demo():
    t = count(['a/1', 'a/2', 'b/3'], [dict(name='a/1', score=1.0, end='done', seconds=10), dict(name='b/3', score=.5, end='time over', seconds=900), dict(name='a/1', score=0.0, end='done', seconds=5)], [dict(name='a/1', score=0.0)])
    assert '**1 of 3 right. Score 1.50 of 3 = 50.0 %.** Median time 455 s over all 2, 10 s over the right ones.' in t and '| a | 2 | 1 | 1.00 | 10 s |' in t and '| 2 | `a/2` | - | - | no result | - | ' in t, t
if __name__ == '__main__':
    demo(); a = sys.argv[1:]; u = a.index('--untouched') if '--untouched' in a else len(a); load = lambda fs: [json.loads(l) for f in fs for l in open(f, encoding='utf-8')]
    print(count(json.loads((pathlib.Path(__file__).parent / 'sample.json').read_text())['sample'], load(a[:u]), load(a[u + 1:])))
