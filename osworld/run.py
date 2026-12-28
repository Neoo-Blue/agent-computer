"""Tasks of OSWorld through `pc task`, judged by OSWorld's own checkers, on OSWorld's own machine with pc installed in it (bake.sh).

run.py sample PART PARTS     the tasks of sample.json whose place in the list, divided by PARTS, leaves PART. Those that have a result already are left out
run.py untouched PART PARTS  the same tasks, only prepared and judged, without pc: does that work here, and which are right although nobody has done anything? Into OUT/untouched.jsonl
run.py NAME..                single ones, like os/abc: only for trying the set-up, never one of the sample

One line of JSON for each task in OUT/results.jsonl, and a folder with its last picture, what pc said and its record. How an end is told to OSWorld: pc says that it is done = DONE. The model itself
gives up (its order "stop") = FAIL, which is what OSWorld wants to hear where a task cannot be done, and which counts as wrong everywhere else. Time over, or pc ended for another reason = neither: judged by what is there."""
import json, logging, os, pathlib, re, shlex, sys, time, traceback
import requests
HERE = pathlib.Path(__file__).resolve().parent; HOME = pathlib.Path.home(); REPO = HOME / 'osw/repo'; OUT = pathlib.Path(os.environ.get('OSW_OUT') or HOME / 'osw/out'); VM = str(HOME / 'osw/pc.qcow2')
sys.path.insert(0, str(REPO)); os.chdir(REPO)
from desktop_env.desktop_env import DesktopEnv
LIMIT = 1000   # seconds. pc task ends by itself after 900: this only catches one that hangs
PASSWORD = "My computer's password is 'password', feel free to use it when you need sudo rights."   # word for word what OSWorld's own agents are told (mm_agents/prompts.py)
START = '''set -a; eval "$(systemctl --user show-environment)"; set +a; cd ~   # as from a terminal of this desktop
date +%s.%N > /tmp/pcjob/began; PC_TASK_LOG=1 PC_TASK_WAIT=0 ~/.pc/bin/pc task "$(cat /tmp/pcjob/job)" > /tmp/pcjob/out 2>&1; c=$?; date +%s.%N > /tmp/pcjob/ended; echo $c > /tmp/pcjob/code
'''
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(name)s %(message)s'); logging.getLogger('urllib3').setLevel(logging.WARNING)

def sh(env, line, secs=60):  # a command in the machine, as its desktop's user
    r = requests.post(f'http://{env.vm_ip}:{env.server_port}/execute', json=dict(command=['bash', '-c', line], shell=False), timeout=secs + 10).json(); return r.get('output', '') if r.get('status') == 'success' else ''
def one(env, name, touch=True):
    task = json.loads((REPO / f'evaluation_examples/examples/{name}.json').read_text()); d = OUT / name.replace('/', '-'); d.mkdir(parents=True, exist_ok=True); r = dict(name=name, at=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), score=None, end='', seconds=None, said='', error='')
    try: env.reset(task_config=task)
    except Exception: r['error'] = 'setup: ' + traceback.format_exc()[-1500:]; return r
    if not touch:
        time.sleep(20)
        try: r['score'] = float(env.evaluate())
        except Exception: r['error'] = 'checker: ' + traceback.format_exc()[-1500:]
        return r
    time.sleep(60)   # as OSWorld's own runner does
    try: requests.get(f'http://{env.vm_ip}:{env.server_port}/terminal', timeout=60)   # it also looks at the machine once before the job begins (_get_obs), and by default asks the programs in it. Here that is the question with which the checker begins: see the README
    except requests.RequestException: pass
    job = f'{task["instruction"]}\n{PASSWORD}'
    sh(env, f'rm -rf /tmp/pcjob; mkdir -p /tmp/pcjob; printf %s {shlex.quote(job)} > /tmp/pcjob/job')
    t = time.time(); sh(env, f'printf %s {shlex.quote(START)} > /tmp/pcjob/start; (setsid nohup bash /tmp/pcjob/start > /tmp/pcjob/err 2>&1 < /dev/null &)')
    code = ''
    while not code and time.time() - t < LIMIT: time.sleep(2); code = sh(env, 'cat /tmp/pcjob/code 2>/dev/null').strip()
    if not code: sh(env, 'pkill -f "pc task"; pkill -f "[.]local/bin/claude"; true')
    out = sh(env, 'cat /tmp/pcjob/out'); log = sh(env, 'cat "$(ls -t ~/.pc/tasks/*.json | head -1)"'); began, ended = (float(sh(env, f'cat /tmp/pcjob/{n} 2>/dev/null').strip() or 0) for n in ('began', 'ended'))
    (d / 'out.txt').write_text(out); (d / 'pc.json').write_text(log); sh(env, '~/.pc/bin/pc sleep', 30)   # the agent has gone: only what it left is judged
    try: k = json.loads(log)
    except ValueError: k = {}
    gave_up = code != '0' and any(re.match(r'\s*stop\b', l) for l in ((k.get('talk') or [{}])[-1].get('wrote') or '').split('\n'))
    r.update(end='done' if code == '0' else 'gave up' if gave_up else 'time over' if not code or 'not done after' in out else 'ended', seconds=round((ended or time.time()) - (began or t), 1), said=k.get('said') or out.strip()[-300:], steps=len(k.get('steps') or ()), asked=k.get('turns'), first=k.get('first'), wrong=k.get('wrong'))
    try: (d / 'end.png').write_bytes(env.controller.get_screenshot() or b'')
    except Exception: pass
    if r['end'] in ('done', 'gave up'): env.step('DONE' if r['end'] == 'done' else 'FAIL')
    time.sleep(20)   # as OSWorld's own runner does
    try: r['score'] = float(env.evaluate())
    except Exception: r['error'] = 'checker: ' + traceback.format_exc()[-1500:]
    return r
def main():
    a = sys.argv[1:]; touch = a[:1] != ['untouched']; OUT.mkdir(parents=True, exist_ok=True); f = OUT / ('results.jsonl' if touch else 'untouched.jsonl'); drawn = [x if isinstance(x, str) else x['name'] for x in json.loads((HERE / 'sample.json').read_text())['sample']]
    if a[:1] in (['sample'], ['untouched']): had = {json.loads(l)['name'] for l in f.read_text().splitlines()} if f.exists() else set(); names = [n for i, n in enumerate(drawn) if i % int(a[2]) == int(a[1]) and n not in had]
    else: names = a; assert not set(a) & set(drawn), 'this one is in the sample: it runs only once, when everything counts'
    env = None
    for n in names:
        if (OUT / 'stop').exists(): break
        for again in range(3):   # only when the machine or OSWorld's own preparation has failed, before pc was started
            try: env = env or DesktopEnv(provider_name='docker', path_to_vm=VM, action_space='pyautogui', headless=True, require_a11y_tree=False, os_type='Ubuntu', client_password='password'); r = one(env, n, touch)
            except Exception: r = dict(name=n, score=None, end='', error='machine: ' + traceback.format_exc()[-1500:])
            r['tries'] = again + 1
            if not r['error'].startswith(('setup', 'machine')): break
            try: env and env.close()
            except Exception: pass
            env = None
        with open(f, 'a') as g: g.write(json.dumps(r, ensure_ascii=False) + '\n')
        print('RESULT', n, r['score'], r['end'], r.get('seconds'), r['error'][-100:].replace('\n', ' '), flush=True)
        if env: env.is_environment_used = True   # the next one begins on a fresh copy, also when this one changed nothing that OSWorld knows of
    env and env.close()
main()
