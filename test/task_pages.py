"""Pages and little games of our own for the whole jobs (task_jobs.py), and the server that tells what truly arrived. Everything on them is made up."""
import http.server, json, random, threading, time, urllib.parse
SENT = []      # (when, page, what was sent)
STYLE = '<!doctype html><meta charset=utf-8><style>body{font:16px sans-serif;margin:36px;max-width:900px}label{display:block;margin:12px 0 4px}td,th{padding:6px 14px;text-align:left}</style>'
SEND = "const send=o=>fetch(location.pathname,{method:'POST',body:new URLSearchParams(o)});"
def board(cards):
    """Cards that are pulled from one column into another, as many a page does it: with the pointer, nothing the browser itself would call drag and drop."""
    return STYLE + '''<title>Garden board</title><style>.col{display:inline-block;vertical-align:top;width:230px;min-height:420px;background:#e8ecf8;margin-right:14px;padding:10px;border-radius:8px}.card{background:#fff;border:1px solid #99a;border-radius:6px;padding:12px;margin:8px 0;cursor:grab;user-select:none;touch-action:none}</style>
<h1>Garden board</h1><div class=col><h3>To do</h3></div><div class=col><h3>Doing</h3></div><div class=col><h3>Done</h3></div><script>''' + SEND + f'''
const cols=[...document.querySelectorAll('.col')];for(const [t,c] of {json.dumps(cards)}){{const d=document.createElement('div');d.className='card';d.textContent=t;cols[c].append(d);
d.onpointerdown=e=>{{const x=e.clientX,y=e.clientY;d.setPointerCapture(e.pointerId);d.onpointermove=m=>d.style.transform=`translate(${{m.clientX-x}}px,${{m.clientY-y}}px)`;
d.onpointerup=u=>{{d.onpointermove=d.onpointerup=null;d.style.transform='';d.style.pointerEvents='none';const to=document.elementFromPoint(u.clientX,u.clientY)?.closest('.col');d.style.pointerEvents='';if(to){{to.append(d);send({{board:JSON.stringify(cols.map(c=>[...c.querySelectorAll('.card')].map(k=>k.textContent)))}})}}}}}}}}</script>'''
def people(rows, whom):
    """Three hundred people in one long list. The number of each stands behind a button, the field for it at the very end."""
    return STYLE + '<title>Address book</title><h1>Address book</h1><table>' + ''.join(f'<tr><td>{n}<td>{c}<td><button onclick="this.replaceWith(\'Number {k}\')">Details</button>' for n, c, k in rows) + f'''</table><form id=f><label>Number of {whom}<br><input name=number></label><p><button>Check</button></form><p id=said></p><script>{SEND}f.onsubmit=e=>{{e.preventDefault();send({{number:f.number.value}});said.textContent='Thank you, it was sent.'}}</script>'''
def shop(things):
    return STYLE + '<title>Lamp shop</title><h1>Lamp shop</h1>' + ''.join(f'<p>{n}, {p} \u20ac <button onclick="cart.push(\'{n}\');count.textContent=cart.length">Add to cart</button>' for n, p in things) + f'''<p>In the cart: <span id=count>0</span><p><button onclick="till.hidden=false">Go to the till</button><div id=till hidden><h2>Till</h2><label>Name<br><input id=who></label><p><button onclick="send({{paid:cart.join(', '),who:who.value}});till.textContent='Thank you for your order.'">Pay now</button></div><script>const cart=[];{SEND}</script>'''
GAME = '<!doctype html><meta charset=utf-8><title>%s</title><body style="margin:0;background:#101418;overflow:hidden"><canvas id=c width=900 height=560 style="display:block;margin:20px auto;background:%s"></canvas><script>' + SEND + '''
const g=c.getContext('2d'),W=900,H=560,down={};let seed=%d,good=0,bad=0,on=%s,t0=performance.now(),last=t0,begun=0;const rnd=()=>(seed=(seed*16807)%%2147483647)/2147483647;
onkeydown=e=>{if(!on&&(e.key===' '||e.key==='Enter')){on=true;begun=performance.now();return}down[e.key.toLowerCase()]=true;if([' ','ArrowUp','ArrowDown'].includes(e.key))e.preventDefault()};onkeyup=e=>down[e.key.toLowerCase()]=false;
setInterval(()=>send({t:((performance.now()-t0)/1000).toFixed(1),good,bad}),1000);const box=(x,y,w,h,f)=>{g.fillStyle=f;g.fillRect(x,y,w,h)},say=(s,x,y,z=28)=>{g.fillStyle='#e8eef4';g.font=z+'px sans-serif';g.fillText(s,x,y)};
'''
def catch(seed):
    """What falls has to be caught, but not the wrong colour. Keys, colours and speeds are other ones for every number."""
    r = random.Random(seed); keys = r.choice((('arrowleft', 'arrowright'), ('a', 'd'))); a, b, me = r.sample(['#ffcc22', '#33ddaa', '#ff5566', '#66aaff', '#dd77ff'], 3)
    return GAME % ('Orchard', '#1c2530', seed + 7, 'true') + f'''let x=400,items=[],next=0;const V={r.randint(430, 560)},S={r.randint(150, 210)};
function step(n){{const d=Math.min(.05,(n-last)/1000);last=n;if(down['{keys[0]}'])x-=V*d;if(down['{keys[1]}'])x+=V*d;x=Math.max(0,Math.min(W-110,x));
if(n>next){{items.push({{x:20+rnd()*(W-60),y:-20,v:S*(1+rnd()*.5),ok:rnd()<.75}});next=n+850+rnd()*500}}for(const i of items)i.y+=i.v*d;
items=items.filter(i=>{{if(i.y>H-58&&i.y<H-30&&i.x>x-24&&i.x<x+110){{i.ok?good++:bad++;return false}}if(i.y>H){{if(i.ok)bad++;return false}}return true}});
g.clearRect(0,0,W,H);for(const i of items){{g.fillStyle=i.ok?'{a}':'{b}';g.beginPath();g.arc(i.x+12,i.y,14,0,7);g.fill()}}box(x,H-40,110,16,'{me}');say('Score '+(good*10-bad*5),20,36);requestAnimationFrame(step)}}requestAnimationFrame(step)</script>'''
def jump(seed):
    """Something runs, and what comes has to be jumped over. It begins with a key, as such games do."""
    r = random.Random(seed); me, it = r.sample(['#ffcc22', '#33ddaa', '#ff5566', '#66aaff', '#dd77ff'], 2)
    return GAME % ('Night run', '#20202c', seed + 7, 'false') + f'''let y=0,v=0,items=[],next=1200;const S={r.randint(300, 400)},G=2300,J=820;
function step(n){{const d=Math.min(.05,(n-last)/1000);last=n;g.clearRect(0,0,W,H);box(0,H-90,W,4,'#8890a0');if(!on){{say('PRESS SPACE TO START',270,250,30);box(120,H-140,34,50,'{me}');return requestAnimationFrame(step)}}
if((down[' ']||down['arrowup'])&&y===0)v=J;y+=v*d;v-=G*d;if(y<=0){{y=0;v=0}}
if(n-begun>next){{items.push({{x:W,h:28+rnd()*30,w:20+rnd()*20}});next=n-begun+1000+rnd()*1100}}for(const i of items)i.x-=S*d;
items=items.filter(i=>{{if(i.x<154&&i.x+i.w>120&&y<i.h){{bad++;return false}}if(i.x+i.w<100){{good++;return false}}return true}});
for(const i of items)box(i.x,H-90-i.h,i.w,i.h,'{it}');box(120,H-140-y,34,50,'{me}');say('Score '+good+'   Hits '+bad,20,36);requestAnimationFrame(step)}}requestAnimationFrame(step)</script>'''

def report(seed):
    """A long report. Somewhere in it stands what is asked for, beside much that sounds alike. (page, answers)"""
    r = random.Random(seed); things = ['the toll house', 'the north pier', 'the old crane', 'the ferry', 'the boat shed', 'the railing', 'the lamp posts', 'the keeper\u2019s garden', 'the east stairs', 'the workshop']; r.shuffle(things); facts = {t: (r.randint(1861, 1968), r.randrange(300, 9800, 50)) for t in things}; fill = ['The river was high that spring and the work stood still for weeks.', 'Nobody had counted the planks before, and the first list was wrong.', 'Letters from that time speak of fog, of late boats and of good bread.', 'The council met eleven times and agreed on nothing but the colour.', 'A photograph shows nine men, a dog and a great many ropes.', 'What was left over was used for the fence behind the school.', 'The minutes of the meeting are lost, but a copy lies in the archive.', 'In the end the smith did it in two days and asked for little.']
    parts = [f'<h2>{t[4:].capitalize()}</h2><p>' + ' '.join(r.choices(fill, k=5)) + f' In {y} {t} was sold for {p} crowns.' + ' ' + ' '.join(r.choices(fill, k=5)) + '</p><p>' + ' '.join(r.choices(fill, k=9)) + '</p>' for t, (y, p) in facts.items()]
    return STYLE + '<title>The bridge at Holm</title><h1>The bridge at Holm</h1><p>' + ' '.join(fill) + '</p>' + ''.join(parts), {t: v for t, v in facts.items()}
def hit(seed):
    """Things come up somewhere and are gone again after a moment. They have to be clicked, but not the ones of the other colour."""
    r = random.Random(seed); a, b = r.sample(['#ffcc22', '#33ddaa', '#ff5566', '#66aaff', '#dd77ff'], 2)
    return GAME % ('Meadow', '#1d2b20', seed + 7, 'true') + f'''let items=[],next=0;const LIFE={r.randint(1300, 1700)};
c.onpointerdown=e=>{{const q=c.getBoundingClientRect(),x=e.clientX-q.left,y=e.clientY-q.top;const i=items.findIndex(i=>Math.hypot(i.x-x,i.y-y)<i.r+3);if(i>=0){{items[i].ok?good++:bad++;items.splice(i,1)}}}};
function step(n){{if(n>next){{items.push({{x:60+rnd()*(W-120),y:90+rnd()*(H-150),r:18+rnd()*12,ok:rnd()<.7,end:n+LIFE}});next=n+650+rnd()*500}}
items=items.filter(i=>{{if(n>i.end){{if(i.ok)bad++;return false}}return true}});g.clearRect(0,0,W,H);for(const i of items){{g.fillStyle=i.ok?'{a}':'{b}';g.beginPath();g.arc(i.x,i.y,i.r,0,7);g.fill()}}
say('Score '+(good*10-bad*5),20,36);requestAnimationFrame(step)}}requestAnimationFrame(step)</script>'''

def serve(pages):
    """{name: html} on a port of its own: http://127.0.0.1:PORT/name. What is sent from a page stands in SENT."""
    class Site(http.server.BaseHTTPRequestHandler):
        def do_GET(s):
            b = pages.get(s.path.strip('/').split('?')[0]); b = b and b.encode(); s.send_response(200 if b else 404); s.send_header('Content-Type', 'text/html; charset=utf-8'); s.send_header('Content-Length', str(len(b or b''))); s.end_headers(); b and s.wfile.write(b)
        def do_POST(s): SENT.append((time.time(), s.path.strip('/'), dict(urllib.parse.parse_qsl(s.rfile.read(int(s.headers['Content-Length'])).decode())))); s.send_response(204); s.end_headers()
        def log_message(s, *a): pass
    web = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Site); threading.Thread(target=web.serve_forever, daemon=True).start(); return web, f'http://127.0.0.1:{web.server_port}/'
def sent(page): return [x for _, p, x in SENT if p == page]
