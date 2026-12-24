// The shared trucking boards. No codes (the owner, 12/23: "he opens his and it's his, I open mine and it's mine"):
// whoever has a driver's link can see and change that board. So the board as it stood before each day's first change is
// kept for 60 days, and /restore (deploy_trucking.yml) puts one back.
const SITE = "https://d503therapper.github.io";
const DAY = /^\d{4}-\d\d-\d\d$/, ID = /^[\w-]{1,40}$/;
const cents = (n) => Number.isInteger(n) && n > 0 && n <= 1e9;
const CHECK = {
  trips: (v) => DAY.test(v.leave) && (v.back == null || (DAY.test(v.back) && v.back >= v.leave)) && { leave: v.leave, back: v.back ?? null },
  loads: (v) => cents(v.rate) && v.pct > 0 && v.pct <= 100 && DAY.test(v.date) && { rate: v.rate, pct: v.pct, date: v.date, trip: ID.test(v.trip ?? "") ? v.trip : null },
  pays: (v) => cents(v.amt) && DAY.test(v.date) && { amt: v.amt, date: v.date },
};
const MAX = 5000, KEEP = 60;
const same = (a, b) => { let d = a.length ^ b.length; for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i); return d === 0; };
const reply = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: {
  "Content-Type": "application/json", "Cache-Control": "no-store", "Access-Control-Allow-Origin": SITE,
  "Access-Control-Allow-Headers": "Content-Type", "Access-Control-Allow-Methods": "GET, POST", "Access-Control-Max-Age": "86400" } });

export class Board {
  constructor(ctx, env) { this.s = ctx.storage; this.env = env; this.q = Promise.resolve(); }
  // one request at a time, so two phones can never overwrite each other
  fetch(req) { const r = this.q.then(() => this.handle(req)); this.q = r.catch(() => {}); return r; }
  async keep(board) {
    const day = new Date().toISOString().slice(0, 10), days = (await this.s.get("days")) || [];
    if (days.includes(day)) return;
    await this.s.put("was:" + day, board); const all = [...days, day];
    while (all.length > KEEP) await this.s.delete("was:" + all.shift());
    await this.s.put("days", all);
  }
  async handle(req) {
    const path = new URL(req.url).pathname, board = (await this.s.get("board")) || { rev: 0, trips: [], loads: [], pays: [] };
    if (req.method === "GET" && path === "/board") return reply(board);
    if (req.method !== "POST") return reply({ error: "not found" }, 404);
    let b; try { const t = await req.text(); if (t.length > 600000) throw 0; b = JSON.parse(t); if (!b || typeof b !== "object") throw 0; } catch { return reply({ error: "bad request" }, 400); }

    if (path === "/restore") {
      if (!this.env.ADMIN_KEY || !same(String(b.key || ""), this.env.ADMIN_KEY)) return reply({ error: "no" }, 403);
      const old = await this.s.get("was:" + b.day); if (!old) return reply({ error: "no copy", days: (await this.s.get("days")) || [] }, 404);
      await this.keep(board); const back = { ...old, rev: board.rev + 1 }; await this.s.put("board", back); return reply(back);
    }
    if (path === "/ops") {
      if (req.headers.get("Origin") !== SITE) return reply({ error: "no" }, 403);
      if (!Array.isArray(b.ops) || b.ops.length > 1000) return reply({ error: "bad request" }, 400);
      const before = structuredClone(board); let n = 0;
      for (const o of b.ops) {
        if (!o || !Object.hasOwn(CHECK, o.c) || !ID.test(o.id || "")) continue;
        const rest = board[o.c].filter((x) => x.id !== o.id);
        if (o.v == null) board[o.c] = rest;
        else { const v = typeof o.v === "object" && CHECK[o.c](o.v); if (!v || rest.length >= MAX) continue; board[o.c] = [...rest, { id: o.id, ...v }]; }
        n++;
      }
      if (n) { await this.keep(before); board.rev++; await this.s.put("board", board); }
      return reply(board);
    }
    return reply({ error: "not found" }, 404);
  }
}
// one board a driver: /board is D503's, /20/board is 20's
export const BOARDS = { "": "gold-trans", "/20": "gold-trans-20", "/test": "deploy-check" };
export const boardOf = (path) => { const m = /^(\/\w+)?(\/(?:board|ops|restore))$/.exec(path), n = m && BOARDS[m[1] ?? ""]; return n ? { name: n, path: m[2] } : null; };
export default {
  async fetch(req, env) {
    if (req.method === "OPTIONS") return reply({});
    const u = new URL(req.url), at = boardOf(u.pathname);
    if (!at) return reply({ error: "not found" }, 404);
    u.pathname = at.path;
    try { return await env.BOARD.get(env.BOARD.idFromName(at.name)).fetch(new Request(u, req)); } catch (e) { console.error(e); return reply({ error: "server" }, 500); }
  },
};
