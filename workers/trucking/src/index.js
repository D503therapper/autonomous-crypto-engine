// D503 Trucking's shared board. GET /board is open to anyone; every change needs the driver's token,
// which a phone gets by entering the driver's code (made up by the driver in the app, stored here only as a salted hash).
const SITE = "https://d503therapper.github.io";
const DAY = /^\d{4}-\d\d-\d\d$/, ID = /^[\w-]{1,40}$/;
const cents = (n) => Number.isInteger(n) && n > 0 && n <= 1e9;
const CHECK = {
  trips: (v) => DAY.test(v.leave) && (v.back == null || (DAY.test(v.back) && v.back >= v.leave)) && { leave: v.leave, back: v.back ?? null },
  loads: (v) => cents(v.rate) && v.pct > 0 && v.pct <= 100 && DAY.test(v.date) && { rate: v.rate, pct: v.pct, date: v.date, trip: ID.test(v.trip ?? "") ? v.trip : null },
  pays: (v) => cents(v.amt) && DAY.test(v.date) && { amt: v.amt, date: v.date },
};
const MAX = 5000, TRIES = 10, HOUR = 3600e3;
const hex = (b) => [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, "0")).join("");
const rnd = (n) => hex(crypto.getRandomValues(new Uint8Array(n)));
const sha = async (s) => hex(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s)));
async function hash(code, salt) {
  const k = await crypto.subtle.importKey("raw", new TextEncoder().encode(code), "PBKDF2", false, ["deriveBits"]);
  return hex(await crypto.subtle.deriveBits({ name: "PBKDF2", hash: "SHA-256", salt: new TextEncoder().encode(salt), iterations: 10000 }, k, 256));
}
const same = (a, b) => { let d = a.length ^ b.length; for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i); return d === 0; };
const reply = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: {
  "Content-Type": "application/json", "Cache-Control": "no-store", "Access-Control-Allow-Origin": SITE,
  "Access-Control-Allow-Headers": "Content-Type", "Access-Control-Allow-Methods": "GET, POST", "Access-Control-Max-Age": "86400" } });

export class Board {
  constructor(ctx, env) { this.s = ctx.storage; this.env = env; this.q = Promise.resolve(); }
  // one request at a time, so two phones can never overwrite each other
  fetch(req) { const r = this.q.then(() => this.handle(req)); this.q = r.catch(() => {}); return r; }
  async handle(req) {
    const path = new URL(req.url).pathname, owner = await this.s.get("owner"), board = (await this.s.get("board")) || { rev: 0, trips: [], loads: [], pays: [] };
    const view = (x) => ({ claimed: !!owner, ...board, ...x });
    if (req.method === "GET" && path === "/board") return reply(view());
    if (req.method !== "POST") return reply({ error: "not found" }, 404);
    let b; try { const t = await req.text(); if (t.length > 600000) throw 0; b = JSON.parse(t); if (!b || typeof b !== "object") throw 0; } catch { return reply({ error: "bad request" }, 400); }

    if (path === "/reset") {      // the driver forgot the code: clears the code, never the log (deploy_trucking.yml, reset = d503 or 20)
      if (!this.env.ADMIN_KEY || !same(String(b.key || ""), this.env.ADMIN_KEY)) return reply({ error: "no" }, 403);
      await this.s.delete("owner"); await this.s.delete("tokens"); return reply({ ok: true });
    }
    if (path === "/signin") {
      const code = String(b.code || "").trim(), now = Date.now();
      if (code.length < 4 || code.length > 60) return reply({ error: "short" }, 400);
      const bad = ((await this.s.get("bad")) || []).filter((t) => now - t < HOUR);
      if (bad.length >= TRIES) return reply({ error: "wait" }, 429);
      if (owner) {
        if (!same(await hash(code, owner.salt), owner.hash)) { bad.push(now); await this.s.put("bad", bad); return reply({ error: "wrong" }, 403); }
      } else { const salt = rnd(16); await this.s.put("owner", { salt, hash: await hash(code, salt) }); }
      const token = rnd(32), tokens = (await this.s.get("tokens")) || [];
      await this.s.put("tokens", [...tokens, await sha(token)].slice(-20));
      return reply({ claimed: true, ...board, token });
    }
    if (path === "/ops") {
      const tokens = (await this.s.get("tokens")) || [], h = await sha(String(b.token || ""));
      if (!owner || !tokens.includes(h)) return reply({ error: "signin" }, 401);
      if (!Array.isArray(b.ops) || b.ops.length > 1000) return reply({ error: "bad request" }, 400);
      let n = 0;
      for (const o of b.ops) {
        if (!o || !Object.hasOwn(CHECK, o.c) || !ID.test(o.id || "")) continue;
        const rest = board[o.c].filter((x) => x.id !== o.id);
        if (o.v == null) board[o.c] = rest;
        else { const v = typeof o.v === "object" && CHECK[o.c](o.v); if (!v || rest.length >= MAX) continue; board[o.c] = [...rest, { id: o.id, ...v }]; }
        n++;
      }
      if (n) { board.rev++; await this.s.put("board", board); }
      return reply(view());
    }
    return reply({ error: "not found" }, 404);
  }
}
// one board a driver, each with its own code: /board is D503's, /20/board is 20's
export const BOARDS = { "": "gold-trans", "/20": "gold-trans-20", "/test": "deploy-check" };
export const boardOf = (path) => { const m = /^(\/\w+)?(\/(?:board|signin|ops|reset))$/.exec(path), n = m && BOARDS[m[1] ?? ""]; return n ? { name: n, path: m[2] } : null; };
export default {
  async fetch(req, env) {
    if (req.method === "OPTIONS") return reply({});
    const u = new URL(req.url), at = boardOf(u.pathname);
    if (!at) return reply({ error: "not found" }, 404);
    u.pathname = at.path;
    try { return await env.BOARD.get(env.BOARD.idFromName(at.name)).fetch(new Request(u, req)); } catch (e) { console.error(e); return reply({ error: "server" }, 500); }
  },
};
