"""One line between two computers that survives a break: what was sent is kept until the other end says that it has it, and is sent again after a new connection. JSON over a WebSocket."""
import asyncio, collections, json, uuid
class Link:
    def __init__(s, got): s.got = got; s.n = 0; s.have = 0; s.out = collections.OrderedDict(); s.ws = None; s.loop = None; s.wake = None; s.me = uuid.uuid4().hex; s.peer = None
    def send(s, m):  # from any thread
        s.loop.call_soon_threadsafe(s._put, m)
    def _put(s, m): s.n += 1; s.out[s.n] = json.dumps({'n': s.n, 'm': m}); s.wake.set()
    async def serve(s, ws):  # one connection, until it ends
        s.wake = s.wake or asyncio.Event(); s.ws = ws; await ws.send(json.dumps({'have': s.have, 'me': s.me, 'peer': s.peer})); first = json.loads(await asyncio.wait_for(ws.recv(), 20))
        if s.peer and first['peer'] != s.me: s.n = 0; s.out.clear()  # the other end was started anew and knows nothing of what was said before
        if first['me'] != s.peer: s.have = 0; s.peer = first['me']
        sent = first['have'] if first['peer'] == s.me else 0; [s.out.pop(k) for k in list(s.out) if k <= sent]
        async def writer():
            nonlocal sent
            while True:
                s.wake.clear()
                for k in [k for k in s.out if k > sent]:
                    if k in s.out: await ws.send(s.out[k]); sent = k
                await s.wake.wait()
        async def reader():
            async for raw in ws:
                d = json.loads(raw)
                if 'have' in d: [s.out.pop(k) for k in list(s.out) if k <= d['have']]
                elif d['n'] == s.have + 1:
                    s.have += 1; s.got(d['m'])
                    if s.have % 20 == 0 or not s.out: await ws.send(json.dumps({'have': s.have}))
        t = [asyncio.create_task(writer()), asyncio.create_task(reader())]
        try: await asyncio.wait(t, return_when=asyncio.FIRST_COMPLETED)
        finally: [x.cancel() for x in t]; s.ws = None; await asyncio.gather(*t, return_exceptions=True)
