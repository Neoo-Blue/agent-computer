# A shooting range: a view that the mouse turns, with things that stand, walk and run, and a field where things have to be clicked. A small program with nothing but the words of pc has to hit them. Windows only, in pc's own browser.
#   python test/range.py            all of it: how many were hit, how many shots that took, and how fast
import json, pathlib, subprocess, sys, tempfile, time; sys.stdout.reconfigure(encoding='utf-8')
PC = pathlib.Path.home() / '.pc/bin/pc.exe'; D = pathlib.Path(tempfile.mkdtemp(prefix='pcrange-')); import atexit, shutil; atexit.register(shutil.rmtree, D, True); bad = 0
def pc(*a, text=None): r = subprocess.run([str(PC), *a], input=text, capture_output=True, encoding='utf-8', errors='replace', timeout=150); return r.stdout + r.stderr
def check(name, ok, more=''): global bad; bad += not ok; print('ok  ' if ok else 'BAD ', name, more if more else '')
PAGE = r'''<!doctype html><title>Shooting range</title><body style="margin:0;background:#234;height:100vh;overflow:hidden"><canvas id=c style="display:block"></canvas><script>
const Q=new URLSearchParams(location.search),MODE=Q.get('mode')||'stand',FOV=+(Q.get('fov')||90),PER=+(Q.get('per')||.0022),c=document.getElementById('c'),g=c.getContext('2d');c.width=innerWidth;c.height=innerHeight;const W=c.width,H=c.height,F=W/2/Math.tan(FOV*Math.PI/360);
let yaw=0,pitch=0,held=false,hits=0,shots=0,left=+(Q.get('many')||12),t0=0,seed=11,flash=0,ups='';const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
const posts=[];for(let i=0;i<90;i++){const a=rnd()*Math.PI*2,r=9+rnd()*16;posts.push([Math.sin(a)*r,Math.cos(a)*r,.3+rnd()*.7,1.5+rnd()*3,`hsl(${120+rnd()*110|0} 35% ${22+rnd()*40|0}%)`])}
let T={};function next(){const near=MODE=='run'?.5:.9;T={a:yaw+(rnd()*2-1)*near,h:(rnd()*.5-.2),r:6+rnd()*3,v:MODE=='stand'?0:MODE=='walk'?(rnd()<.5?-1:1)*(.12+rnd()*.2):(rnd()<.5?-1:1)*(.5+rnd()*.5),at:performance.now(),b:rnd()*6};T.x=rnd()*(W-160)+80;T.y=rnd()*(H-160)+80;T.s=16+rnd()*26}
const say=()=>{document.title=`Shooting range ${MODE} hits ${hits} of ${shots} left ${left} ${held?'held':'free'} ms ${t0?Math.round((left?performance.now():tend)-t0):0}`};let tend=0;
function done(){hits++;left--;flash=8;if(!left)tend=performance.now();else next();say()}
document.addEventListener('pointerlockchange',()=>{held=document.pointerLockElement===c;if(held&&!t0){t0=performance.now()}say()});
c.addEventListener('mousedown',e=>{if(MODE=='click'){if(!t0){t0=performance.now();say();return}if(!left)return;shots++;if(Math.hypot(e.offsetX-T.x,e.offsetY-T.y)<=T.s)done();else say();return}
 if(!held){c.requestPointerLock();return}if(!left)return;shots++;const s=spot();if(s&&Math.hypot(s[0]-W/2,s[1]-H/2)<=s[2])done();else say()});
document.addEventListener('mousemove',e=>{if(held){yaw+=e.movementX*PER;pitch=Math.max(-1.3,Math.min(1.3,pitch+e.movementY*PER))}});document.addEventListener('keydown',e=>{if(!e.repeat){ups+='+'+e.key;window.ups=ups}});document.addEventListener('keyup',e=>{ups+='-'+e.key;window.ups=ups});
const see=(x,z)=>{const a=Math.sin(yaw),b=Math.cos(yaw);return[x*b-z*a,x*a+z*b]};
function spot(){const t=(performance.now()-T.at)/1000,a=T.a+T.v*t,h=T.h+(MODE=='stand'?0:Math.sin(t*2+T.b)*.06),[x,z]=see(Math.sin(a)*T.r,Math.cos(a)*T.r);if(z<.4)return null;return[W/2+x/z*F,H/2-(h/ T.r*8)*F/z*T.r/8-Math.tan(pitch)*F,.32*F/z]}
function draw(){requestAnimationFrame(draw);if(MODE=='click'){g.fillStyle='#234';g.fillRect(0,0,W,H);if(left){g.fillStyle='#ff00c8';g.beginPath();g.arc(T.x,T.y,T.s,0,7);g.fill()}return}
 g.fillStyle='#47586a';g.fillRect(0,0,W,H);const h=H/2-Math.tan(pitch)*F;g.fillStyle='#5a4632';g.fillRect(0,h,W,H);
 for(const[x,z,p]of posts.map(p=>[...see(p[0],p[1]),p]).filter(q=>q[1]>.4).sort((a,b)=>b[1]-a[1])){const k=F/z;g.fillStyle=p[4];g.fillRect(W/2+x*k-p[2]*k,h-(p[3]-1)*k,2*p[2]*k,p[3]*k);g.fillStyle='rgba(0,0,0,.35)';g.fillRect(W/2+x*k-p[2]*k,h-(p[3]-1)*k,.3*p[2]*k,p[3]*k)}
 const s=left&&spot();if(s){g.fillStyle='#ff00c8';g.beginPath();g.arc(s[0],s[1],s[2],0,7);g.fill()}
 g.strokeStyle=flash-->0?'#ff0':'#fff';g.lineWidth=2;g.beginPath();g.moveTo(W/2-12,H/2);g.lineTo(W/2+12,H/2);g.moveTo(W/2,H/2-12);g.lineTo(W/2,H/2+12);g.stroke()}
next();draw();say();setInterval(say,500)</script>'''
SHOOT = '''A = "Shooting range"; w = window_(); G = page_()
click(A, (G[0] + G[2] // 2, G[1] + G[3] // 2)); sleep(.7)
PINK = (255, 0, 200); v = aim(A); turn(A, degrees=1); last = 0; way = 1; lost = 0
for t in every(60, 40):
    p = pixels(A, G); b = blobs(p, PINK, near=70, least=60)
    if " left 0 " in title_(): break
    if not b:  # round once, and when nothing was there it looks too high or too low
        lost += 1; turn(A, degrees=5 * way) if lost % 80 else turn(A, 0, (G[3] // 3, -2 * G[3] // 3)[lost // 80 % 2]); continue
    lost = 0
    x, y, bw, bh, n = b[0]; off = aim(A, x, y, p); way = 1 if x > G[2] / 2 else -1
    if off < bw * .3 and p.at > last + v.lag + .02: hold(A, "mouse", .005); last = time.perf_counter()  # the picture shows by now what the last shot has done
print(title_())
'''
CLICKS = '''A = "Shooting range"; G = page_(); PINK = (255, 0, 200)
click(A, (G[0] + 30, G[1] + 30)); sleep(.2)
for t in every(60, 40):
    p = pixels(A, G); b = blobs(p, PINK, near=60, least=60)
    if " left 0 " in title_(): break
    if b: click(A, (G[0] + b[0][0], G[1] + b[0][1])); changed(A, (G[0] + b[0][0] - 4, G[1] + b[0][1] - 4, 8, 8), None, .1)
print(title_())
'''
HELP = '''import pc_hands as H, pc_eyes as E
def window_(): return next(w for w in see() if "Shooting range" in w["title"])
def title_(): return H.title(window_()["hwnd"]).split(" - ")[0] + " "
def page_():
    w = window_(); n = next(c for c in E.tree(w["hwnd"]) if c["role"] == "document"); b, f = n["bounds"], H.frame(w["hwnd"]); return b["x"] - f[0], b["y"] - f[1], b["width"], b["height"]
'''
if __name__ == '__main__':
    f = D / 'range.html'; f.write_text(PAGE, 'utf-8'); only = sys.argv[1:]
    for mode, more, most_ms, least in (('click', 'many=20', 5000, .95), ('stand', '', 9000, .7), ('walk', 'fov=75&per=.0011', 10000, .6), ('run', 'fov=100&per=.005', 14000, .4)):
        if only and mode not in only: continue
        out = pc('web', text=f'new_tab({(f.as_uri() + "?mode=" + mode + "&" + more)!r}); wait_for_load(); print(page_info()["title"])'); r = pc('py', text=HELP + (CLICKS if mode == 'click' else SHOOT)); t = r.split('hits ')[-1].split() if 'hits ' in r else None
        if not t: check(mode, False, out + r); continue
        hits, shots, left, ms = int(t[0]), int(t[2]), int(t[4]), int(t[7]); check(f'{mode}: {hits} hit with {shots} shots in {ms / 1000:.1f} s, {ms / max(hits, 1):.0f} ms each', left == 0 and ms < most_ms and hits / max(shots, 1) >= least, '' if left == 0 else r[-400:])
        pc('web', text='close_tab()')
    print(f'{bad} wrong' if bad else 'all right'); sys.exit(bool(bad))
