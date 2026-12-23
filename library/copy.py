# writes the public library into library/know, one file per program or website. Run every day by .github/workflows/library.yml
import json, pathlib, re, shlex, shutil, urllib.request
here = pathlib.Path(__file__).parent / 'know'; shutil.rmtree(here, ignore_errors=True); here.mkdir()
all_ = json.loads(urllib.request.urlopen(urllib.request.Request('https://pc.cooli.ai/v1/all', headers={'User-Agent': 'pc'}), timeout=60).read()); lines = []
for app, k in sorted(all_.items()):
    system, name = app.split('/', 1)
    if system not in ('windows', 'mac', 'linux', 'web') or not re.fullmatch(r'[\w\u4e00-\u9fff-]+(\.[\w-]+)*', name): continue
    f = here / system / f'{name}.json'; f.parent.mkdir(exist_ok=True); f.write_text(json.dumps(k, ensure_ascii=False, indent=1) + '\n', 'utf-8')
    lines += [f'\n## [{name}]({system}/{f.name}) ({system})\n'] + [f"- `{n}`: {q['about']}  \n  `{'; '.join(shlex.join([t[0], *t[2:]]) for t in q['steps'])}`" for n, q in sorted(k['sequences'].items())] + ([f"- {len(k['controls'])} names of buttons and menus"] if k['controls'] else [])
(here / 'README.md').write_text('# What is known\n' + '\n'.join(lines) + '\n', 'utf-8')
