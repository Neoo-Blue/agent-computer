# The letter box

It stands between a computer and the phone of its person: `pc phone` sends them the questions of `pc`, and the answers come back this way. [What that is for](../docs/commands.md#your-phone-can-answer)

Computer and phone seal every letter with a key that only they have. The letter box cannot read any of it, cannot make up an answer, and does not write down who has sent something. Twelve hours after the last letter nothing is left.

| | |
|---|---|
| `POST https://pc.cooli.ai/box/TOPIC` | a letter, up to 4096 bytes. TOPIC: `pc` and 32 signs that only the two know, for the way back an `a` behind it |
| `GET .../TOPIC/json?poll=1&since=12h` | what lies there, one letter a line. Without `poll=1` the line stays open for a minute, and new ones follow |
| `GET .../TOPIC/ws?since=12h` | the same over a WebSocket |

These are the words of [ntfy](https://ntfy.sh), so a server of your own with that program can take its place: `pc phone new https://YOUR-ADDRESS`

## Run it yourself

It needs a free account at Cloudflare. In `wrangler.jsonc` put your own address in the place of the route, or `"workers_dev": true`, then:

1. `npx wrangler deploy`
2. on each computer `pc phone new https://YOUR-ADDRESS/box`

**To try a change here:** `npx wrangler dev --port 8787`, and in another terminal `PC_TEST_BOX=http://127.0.0.1:8787/box python ../test/test_phone.py`. Raise the `limit` in `wrangler.jsonc` for that: the test sends more in a minute than anybody else would.
