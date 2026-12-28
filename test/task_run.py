"""One sentence, one job, the new way or the old one, without installing anything. For whoever wants to compare the two with jobs of their own. Real mouse, real keyboard.

  python test/task_run.py "sentence"            the new way, pc task, with the code of this folder
  python test/task_run.py "sentence" --old      the old way: a fresh agent with the pc that is installed, and its guide
  python test/task_run.py --forget              the new way forgets everything it has learned

What it prints last is one line of JSON: done (what it says itself, never the proof), seconds, and what a watch saw from the outside, the same for both: first (seconds until something moved), longest (the
longest standstill), still (the part of the time in which nothing moved). The new way has a home of its own, ~/.pc-new, and keeps there what it learns; steps and times of every job lie in ~/.pc-new/tasks.
Python: ~/.pc/py/Scripts/python.exe, the one that comes with pc."""
import json, os, pathlib, shutil, subprocess, sys, time; sys.stdout.reconfigure(encoding='utf-8')
from task_watch import Watch
HERE = pathlib.Path(__file__).resolve().parent.parent; HOME = pathlib.Path(os.environ.get('PC_HOME') or pathlib.Path.home() / '.pc-new'); PY = str(pathlib.Path.home() / '.pc/py/Scripts/python.exe'); a = [x for x in sys.argv[1:] if not x.startswith('--')]
if '--forget' in sys.argv: [shutil.rmtree(HOME / d, True) for d in ('ways', 'tasks')]; print('forgotten')
if not a: sys.exit()
if '--old' in sys.argv: cmd = ['claude', '-p', a[0], '--model', 'opus', '--effort', 'low', '--allowedTools', 'Bash(pc *)', 'Skill', '--permission-prompts', 'none', '--no-session-persistence']; env = {k: v for k, v in os.environ.items() if not k.startswith(('CLAUDE', 'ANTHROPIC'))}
else:
    code = HOME / 'code'; code.mkdir(parents=True, exist_ok=True); new = {p.name: p.read_bytes() for p in HERE.glob('pc*.py')}; env = {**os.environ, 'PC_HOME': str(HOME), 'PC_TASK_WAIT': '0'}; cmd = [PY, str(code / 'pc_go.py'), 'task', a[0]]
    if any(not (code / n).exists() or (code / n).read_bytes() != b for n, b in new.items()): subprocess.run([*cmd[:2], 'sleep'], capture_output=True, env=env) if (code / 'pc_go.py').exists() else None; [(code / n).write_bytes(b) for n, b in new.items()]
    subprocess.run([*cmd[:2], 'see'], capture_output=True, env=env, timeout=60); time.sleep(2)   # it is awake in the background, as the installed one is
w = Watch(); t = time.perf_counter(); p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, encoding='utf-8', errors='replace', env=env); said = []
for l in p.stdout: said.append(l); print(l, end='', flush=True)
p.wait(); secs = time.perf_counter() - t; print(json.dumps(dict(done=p.returncode == 0, seconds=round(secs, 1), **w.stop())))
