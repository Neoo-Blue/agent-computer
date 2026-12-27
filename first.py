# the first job of this home, with its trace: what it waited for
import json, os, pathlib, sys
d = pathlib.Path(os.environ.get('PC_HOME') or pathlib.Path.home() / '.pc') / 'tasks'; fs = sorted(d.glob('*.json'))
for f in fs[:int(sys.argv[1]) if len(sys.argv) > 1 else 1]:
    j = json.loads(f.read_text()); print('##', j['job'][:100], {k: v for k, v in j.items() if k not in ('job', 'steps', 'talk', 'trace', 'said')})
    for s in j['steps']: print('  ', s['at'], s['ended'], s['ok'], s['order'][:120], s['why'][:200])
    for t, x in j.get('trace', []): print('    ', t, str(x)[:220])
