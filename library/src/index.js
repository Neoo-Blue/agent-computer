// The shared shelf of learned programs. One group code = one person's computers; nothing is visible to anyone else.
// GET /v1/SYSTEM/APP -> { sequences, controls }     POST the same shape to add to it
import { DurableObject } from "cloudflare:workers";
const PERSONAL = /@|\d{3,}|https?:|www\.|[\\/~]|\.[A-Za-z]{2,4}\b|[$€£¥]\s*\d/;
const STEPS = new Set(["click", "double", "right", "type", "key", "wait"]);
const SHARED = new Set(["button", "menuitem", "menubutton", "menu", "checkbox", "radiobutton", "combobox", "textfield", "togglebutton", "splitbutton", "switch", "disclosure", "toolbar", "spinbutton", "incrementor", "slider", "searchfield"]);
const text = (s, max) => typeof s === "string" && s.length > 0 && s.length <= max && !PERSONAL.test(s);
// checked here again, whatever the sender claims: known steps only, typed text only as {blanks}, nothing that looks personal
export function clean(b) {
  const sequences = {}, controls = [];
  for (const [name, s] of Object.entries(b?.sequences ?? {}).slice(0, 200)) {
    if (!/^[\w-]{1,60}$/.test(name) || !text(s?.about, 160) || !Array.isArray(s.steps) || !s.steps.length || s.steps.length > 80) continue;
    const ok = s.steps.every((t, i) => Array.isArray(t) && STEPS.has(t[0]) && t.slice(1).every(q => text(q, 120)) && (t[0] === "key" || /^\{\w+\}$/.test(t[2]) || (t[0] !== "type" && SHARED.has(s.roles?.[i]))));
    if (ok) sequences[name] = { about: s.about, needs: (s.needs ?? []).filter(n => /^\w{1,40}$/.test(n)), steps: s.steps, roles: (s.roles ?? []).slice(0, s.steps.length).map(r => /^\w{1,20}$/.test(r) ? r : "") };
  }
  for (const c of (b?.controls ?? []).slice(0, 600)) if (text(c, 48)) controls.push(c);
  return { sequences, controls };
}
export class Shelf extends DurableObject {
  constructor(ctx, env) { super(ctx, env); ctx.storage.sql.exec("CREATE TABLE IF NOT EXISTS app (id TEXT PRIMARY KEY, body TEXT NOT NULL)"); }
  get(id) { const r = this.ctx.storage.sql.exec("SELECT body FROM app WHERE id = ?", id).toArray()[0]; return r ? JSON.parse(r.body) : { sequences: {}, controls: [] }; }
  add(id, b, forget) {
    const old = this.get(id); if (forget) delete old.sequences[forget];
    const gone = [...new Set([...(old.gone ?? []), ...(forget ? [forget.slice(0, 60)] : [])])].filter(n => !b.sequences[n]).slice(-500);
    const next = { gone, sequences: { ...old.sequences, ...b.sequences }, controls: [...new Set([...old.controls, ...b.controls])].slice(0, 1500) };
    this.ctx.storage.sql.exec("INSERT INTO app VALUES (?, ?) ON CONFLICT (id) DO UPDATE SET body = excluded.body", id, JSON.stringify(next));
    return next;
  }
}
const sha = async s => [...new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s)))].map(x => x.toString(16).padStart(2, "0")).join("");
export default {
  async fetch(req, env) {
    const m = new URL(req.url).pathname.match(/^\/v1\/(windows|mac|linux)\/([\w\u4e00-\u9fff-]{1,80})$/);
    if (!m) return new Response("Not found", { status: 404 });
    const group = await sha((req.headers.get("Authorization") ?? "").replace(/^Bearer /, ""));
    if (!(env.GROUPS ?? "").split(",").includes(group)) return new Response("Unknown code", { status: 401 });
    const shelf = env.SHELF.get(env.SHELF.idFromName(group)), id = `${m[1]}/${m[2]}`;
    if (req.method === "GET") return Response.json(await shelf.get(id));
    if (req.method !== "POST") return new Response("Method not allowed", { status: 405 });
    const raw = await req.text(); if (raw.length > 200_000) return new Response("Too large", { status: 413 });
    let b; try { b = JSON.parse(raw); } catch { return new Response("Bad request", { status: 400 }); }
    return Response.json(await shelf.add(id, clean(b), String(b?.forget ?? "")));
  },
};
