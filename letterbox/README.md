# The letter box, and the page beside it

They stand between a computer and the phone of its person: `pc phone` sends them the questions of `pc`, and the answers come back this way. [What that is for](../docs/commands.md#your-phone-can-answer)

Computer and phone seal every letter with a key that only they have. The letter box cannot read any of it, cannot make up an answer, and does not write down who has sent something. After twelve hours a letter is gone.

The page that the phone shows is the folder [`phone`](../phone). It goes up together with the letter box, under a name that belongs to these two alone: any other page under the same name could use the key with which the phone signs. So never put anything else there.

| | |
|---|---|
| `https://ask.cooli.ai/` | the page |
| `POST https://ask.cooli.ai/box/TOPIC` | a letter, up to 4096 bytes. TOPIC: `pc` and 32 signs that only the two know, for the way back an `a` behind it |
| `GET .../TOPIC/json?poll=1&since=12h` | what lies there, one letter a line. Without `poll=1` the line stays open for a minute, and new ones follow |
| `GET .../TOPIC/ws?since=12h` | the same over a WebSocket |

These are the words of [ntfy](https://ntfy.sh), so a server of your own with that program can take the place of the letter box: `pc phone new https://YOUR-ADDRESS`. The page still comes from here then.

## Run it yourself

It needs a free account at Cloudflare, and is the page as well as the letter box. In `wrangler.jsonc` put a name of your own in the place of `ask.cooli.ai`, or take the whole line with `routes` out and set `"workers_dev": true`. Then:

1. `npx wrangler deploy` in this folder, with the folder `phone` beside it
2. on each computer `pc phone new https://YOUR-ADDRESS/box`

**To try a change here:** `npx wrangler dev --port 8787`, and in another terminal `PC_TEST_BOX=http://127.0.0.1:8787/box python ../test/test_phone.py`. Raise the `limit` in `wrangler.jsonc` for that: the test sends more in a minute than anybody else would. A change that is merged is not up yet: `npx wrangler deploy`.
