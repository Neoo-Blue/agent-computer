// The letter box between a computer and the phone of its person (pc phone). It keeps sealed letters for twelve hours, and hands new ones to whoever is listening at once.
// It cannot read them: only the computer and the phone have the key, and it does not write down who has sent them. The words are those of ntfy, so a server of one's own with that program does as well:
// POST /box/TOPIC                      a letter, up to 4096 bytes  -> { id, time, event: "message", topic, message }
// GET  /box/TOPIC/json?since=T&poll=1  what lies there, one in a line. Without poll=1 the line stays open for a minute, and new ones follow     T: a time in seconds, or 12h, 10m
// GET  /box/TOPIC/ws?since=T           the same over a WebSocket, which costs nothing while nothing comes
import { DurableObject } from "cloudflare:workers";
const STAYS = 43200, MOST = 4096, MANY = 300, LINE = 55, FOR_ALL = { "Access-Control-Allow-Origin": "*" }, no = (status, why) => new Response(why, { status, headers: FOR_ALL });
const now = () => Math.floor(Date.now() / 1000), says = event => JSON.stringify({ id: crypto.randomUUID().slice(0, 13), time: now(), event });
const from = t => { const m = /^(\d{1,11})([smh]?)$/.exec(t ?? ""); return m ? (m[2] ? now() - m[1] * { s: 1, m: 60, h: 3600 }[m[2]] : +m[1]) : 0; };

export class Box extends DurableObject { // one for each topic
  constructor(ctx, env) { super(ctx, env); this.lines = new Set(); ctx.setWebSocketAutoResponse(new WebSocketRequestResponsePair("ping", "pong")); }
  async put(topic, message) {
    const sql = this.ctx.storage.sql, m = { id: crypto.randomUUID().slice(0, 13), time: now(), event: "message", topic, message }, line = JSON.stringify(m);
    sql.exec("CREATE TABLE IF NOT EXISTS letter (n INTEGER PRIMARY KEY, id TEXT, time INTEGER, message TEXT)"); sql.exec("INSERT INTO letter (id, time, message) VALUES (?, ?, ?)", m.id, m.time, message);
    sql.exec("DELETE FROM letter WHERE time < ? OR n <= (SELECT MAX(n) FROM letter) - ?", m.time - STAYS, MANY); await this.ctx.storage.setAlarm(Date.now() + STAYS * 1000);
    for (const say of [...this.lines, ...this.ctx.getWebSockets().map(s => line => s.send(line))]) try { say(line); } catch { }
    return m;
  }
  old(topic, since) { // whoever only looks leaves nothing behind, not even an empty table
    const sql = this.ctx.storage.sql; if (!sql.exec("SELECT 1 FROM sqlite_master WHERE name = 'letter'").toArray().length) return [];
    return sql.exec("SELECT id, time, message FROM letter WHERE time >= ? ORDER BY n", Math.max(since, now() - STAYS)).toArray().map(m => JSON.stringify({ ...m, event: "message", topic }));
  }
  async fetch(req) {
    const url = new URL(req.url), [, , topic, how] = url.pathname.split("/");
    if (!how) { const message = await req.text(); return !message || message.length > MOST ? no(413, "Too large") : Response.json(await this.put(topic, message), { headers: FOR_ALL }); }
    const old = this.old(topic, from(url.searchParams.get("since")));
    if (how === "ws") {
      if (req.headers.get("Upgrade") !== "websocket") return no(426, "This is for a WebSocket");
      const [theirs, mine] = Object.values(new WebSocketPair()); this.ctx.acceptWebSocket(mine); for (const line of [says("open"), ...old]) mine.send(line); return new Response(null, { status: 101, webSocket: theirs });
    }
    const kind = { ...FOR_ALL, "Content-Type": "application/x-ndjson; charset=utf-8", "Cache-Control": "no-store" };
    if (url.searchParams.get("poll")) return new Response(old.map(line => line + "\n").join(""), { headers: kind });
    let say, end; const e = new TextEncoder(), ends = () => { this.lines.delete(say); clearTimeout(end); }; // it ends by itself, and whoever still listens takes it up again: nobody tells this side when the other one has gone, and an open line keeps the box awake, which costs
    return new Response(new ReadableStream({ start: c => { say = line => c.enqueue(e.encode(line + "\n")); for (const line of [says("open"), ...old]) say(line); this.lines.add(say); end = setTimeout(() => { ends(); c.close(); }, LINE * 1000); }, cancel: ends }), { headers: kind });
  }
  webSocketMessage() { } // nobody has anything to say here
  webSocketClose(s) { try { s.close(); } catch { } }
  alarm() { return this.ctx.storage.deleteAll(); } // twelve hours after the last letter nothing of it is left
}

export default {
  async fetch(req, env) {
    const m = new URL(req.url).pathname.match(/^\/box\/(pc[0-9a-f]{32}a?)(\/json|\/ws)?$/); // only what pc and its page make up: this is no box for everybody
    if (!m) return no(404, "Not found");
    if (req.method === "OPTIONS") return new Response(null, { headers: { ...FOR_ALL, "Access-Control-Allow-Methods": "GET, POST", "Access-Control-Allow-Headers": "*", "Access-Control-Max-Age": "86400" } });
    if (req.method !== (m[2] ? "GET" : "POST")) return no(405, "Method not allowed");
    const ip = req.headers.get("CF-Connecting-IP") ?? "", net = ip.includes(":") ? ip.split(":").slice(0, 4).join(":") : ip;
    if (env.LIMIT && !(await env.LIMIT.limit({ key: net })).success) return no(429, "Too many");
    if (!m[2] && !(Number(req.headers.get("Content-Length") ?? NaN) <= MOST)) return no(413, "Too large");
    return env.BOX.get(env.BOX.idFromName(m[1])).fetch(req);
  },
};
