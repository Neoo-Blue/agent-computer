"""OSWorld's own machine with pc installed in it, the way its user would: ~/osw/repo/docker_vm_data/Ubuntu.qcow2 -> ~/osw/pc.qcow2. Nothing else in it is changed, but for three things:
what stands in for Claude Code (nobody is signed in there: standin.py hands the questions on), pc asks nobody before paying, sending or deleting (nobody is there to answer) and stays the version that is measured, and what its desktop's packages lacked.

bake.py            all of it
bake.py up | in | down     one step after the other"""
import io, os, pathlib, subprocess, sys, tarfile, time
import requests
HOME = pathlib.Path.home(); OSW = HOME / 'osw'; IMAGE = OSW / 'repo/docker_vm_data/Ubuntu.qcow2'; DONE = OSW / 'pc.qcow2'; HERE = pathlib.Path(__file__).resolve().parent; AT = 'http://127.0.0.1:5000'
do = lambda *a, **k: subprocess.run(a, check=True, **k)
def sh(line, secs=110):  # a command in the machine, as its desktop's user
    r = requests.post(f'{AT}/execute', json=dict(command=['bash', '-c', line], shell=False), timeout=secs + 15).json(); return r.get('returncode', -1), (r.get('output') or '') + (r.get('error') or '') + (r.get('message') or '')
def long(line, secs=900):  # one that takes longer than its server waits
    sh(f'rm -f /tmp/long.*; (setsid nohup bash -c {__import__("shlex").quote("(" + line + "); echo $? > /tmp/long.code")} > /tmp/long.out 2>&1 < /dev/null &)'); t = time.time()
    while time.time() - t < secs:
        time.sleep(3); c = sh('cat /tmp/long.code 2>/dev/null')[1].strip()
        if c: return int(c), sh('cat /tmp/long.out')[1]
    return -1, sh('cat /tmp/long.out')[1]
def put(there, data): r = requests.post(f'{AT}/setup/upload', data={'file_path': there}, files={'file_data': ('f', io.BytesIO(data))}, timeout=120); r.raise_for_status()
def up():
    subprocess.run(['docker', 'rm', '-f', 'bake'], capture_output=True)
    do('docker', 'run', '-d', '--name', 'bake', '-e', 'DISK_SIZE=32G', '-e', 'RAM_SIZE=4G', '-e', 'CPU_CORES=4', '-e', 'USER_PORTS=5000,9222,8080', '--cap-add', 'NET_ADMIN', '--device', '/dev/kvm', '-v', f'{IMAGE}:/System.qcow2:ro', '-p', '5000:5000', 'happysixd/osworld-docker')
    t = time.time()
    while True:
        try:
            if requests.get(f'{AT}/screenshot', timeout=10).content[:4] == b'\x89PNG': break
        except requests.RequestException: pass
        assert time.time() - t < 400, 'the machine does not start'; time.sleep(2)
    print(f'the machine is up after {time.time() - t:.0f} s', flush=True); time.sleep(20)
def into():
    b = io.BytesIO(); top = HERE.parent
    with tarfile.open(fileobj=b, mode='w:gz') as t: [t.add(p, 'src/' + p.relative_to(top).as_posix()) for p in [*top.glob('pc*.py'), top / 'pyproject.toml', top / 'install.sh', top / 'skill/SKILL.md', top / 'skill/steps.md', top / 'README.md', top / 'LICENSE'] if p.exists()]
    put('/tmp/pcsrc.tgz', b.getvalue()); print(sh('cd /tmp && rm -rf src && tar xzf pcsrc.tgz && ls src | wc -l'), flush=True)
    c, out = long('cd /tmp/src && echo password | sudo -S -v && sh install.sh'); print(c, out[-3000:], flush=True); assert c == 0, 'pc was not installed'
    put('/home/user/.pc/standin.py', (HERE / 'standin.py').read_bytes()); put('/home/user/.local/bin/claude', b'#!/bin/sh\nFAR_HOST=172.17.0.1 exec /home/user/.pc/py/bin/python /home/user/.pc/standin.py "$@"\n')
    print(sh('chmod 755 ~/.local/bin/claude; touch ~/.pc/yolo ~/.pc/update-off; ~/.local/bin/claude --version; ~/.pc/bin/pc see 2>&1 | head -40; sleep 4; ~/.pc/bin/pc sleep; rm -rf /tmp/src /tmp/pcsrc.tgz /tmp/long.*'), flush=True)
def down():
    sh('echo password | sudo -S sync; (sleep 1; echo password | sudo -S systemctl poweroff) > /dev/null 2>&1 &'); t = time.time()
    while subprocess.run(['docker', 'inspect', '-f', '{{.State.Running}}', 'bake'], capture_output=True, text=True).stdout.strip() == 'true': assert time.time() - t < 200, 'it does not end'; time.sleep(2)
    do('docker', 'cp', 'bake:/boot.qcow2', str(OSW / 'boot.qcow2')); do('docker', 'rm', '-v', 'bake')   # what the machine has written lies in a file of its own, on top of the image
    do('qemu-img', 'rebase', '-u', '-f', 'qcow2', '-b', str(IMAGE), '-F', 'qcow2', str(OSW / 'boot.qcow2')); do('qemu-img', 'commit', '-q', str(OSW / 'boot.qcow2')); (OSW / 'boot.qcow2').unlink(); IMAGE.rename(DONE); do('qemu-img', 'check', str(DONE))
if __name__ == '__main__':
    for step in sys.argv[1:] or ('up', 'in', 'down'): {'up': up, 'in': into, 'down': down}[step]()
