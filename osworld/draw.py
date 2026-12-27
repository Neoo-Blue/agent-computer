"""Draws the sample of the original public OSWorld tasks, before anything is run.  python3 osworld/draw.py FOLDER_OF_OSWORLD > osworld/sample.json
All tasks of evaluation_examples/test_all.json, without those that sign in to a Google account (a step "login" or "googledrive" in their set-up, or a judge that reads Google Drive), sorted by name, then random.Random(SEED).sample"""
import json, pathlib, random, subprocess, sys
SEED, SIZE = 20261226, 50; R = pathlib.Path(sys.argv[1]); E = R / 'evaluation_examples'
every = sorted(f'{k}/{x}' for k, v in json.loads((E / 'test_all.json').read_text()).items() for x in v)
google = [n for n in every if any(w in (E / 'examples' / f'{n}.json').read_text().lower() for w in ('googledrive', '"type": "login"', 'google/settings'))]
rest = [n for n in every if n not in google]; assert {n for n in rest} == {f'{k}/{x}' for k, v in json.loads((E / 'test_nogdrive.json').read_text()).items() for x in v}   # the same as OSWorld's own list without Google Drive
print(json.dumps({'osworld': 'https://github.com/xlang-ai/OSWorld', 'commit': subprocess.run(['git', '-C', str(R), 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip(), 'tasks': len(every), 'left out, they need a Google account': google, 'seed': SEED, 'sample': random.Random(SEED).sample(rest, SIZE)}, indent=1))
