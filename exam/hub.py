"""The meeting point of two computers that can both only connect outwards: what one end says, the other one hears. Nothing is kept, nothing is read.
hub.py PORT FILE    FILE holds two long random words: the first is the path of the far ends, the second the one of the near ends. WORD-1 of both belong together, WORD-2 as well"""
import asyncio, hmac, pathlib, sys
import websockets
FAR, NEAR = pathlib.Path(sys.argv[2]).read_text().split(); S = {}
async def came(ws):
    word, _, n = ws.request.path.strip('/').rpartition('-'); side = next((k for k, w in (('far', FAR), ('near', NEAR)) if hmac.compare_digest(word.encode(), w.encode())), '')
    if not side or not n.isdigit(): await ws.close(1008); return
    me, other = (side, n), ('near' if side == 'far' else 'far', n)
    if old := S.get(me): await old.close()
    S[me] = ws; print(*me, 'is here', flush=True)
    try:
        async for m in ws:
            for _ in range(80):
                if other in S: break
                await asyncio.sleep(.1)
            else: break  # nobody on the other side: both begin anew
            await S[other].send(m)
    except websockets.ConnectionClosed: pass
    finally:
        print(*me, 'has gone', flush=True)
        if S.get(me) is ws:
            del S[me]
            if o := S.pop(other, None): await o.close()
        await ws.close()
async def main():
    async with websockets.serve(came, '0.0.0.0', int(sys.argv[1]), max_size=2 ** 25, compression=None, ping_interval=15, ping_timeout=40): print('stands', flush=True); await asyncio.Future()
asyncio.run(main())
