import { test } from "node:test";
import assert from "node:assert/strict";
import { Board, boardOf } from "../src/index.js";
const SITE = "https://d503therapper.github.io";
const make = () => { const m = new Map(); return new Board({ storage: { get: async (k) => structuredClone(m.get(k)), put: async (k, v) => void m.set(k, structuredClone(v)), delete: async (k) => m.delete(k) } }, { ADMIN_KEY: "adm" }); };
const go = async (b, path, body, o = SITE) => { const r = await b.fetch(new Request("https://x" + path, body ? { method: "POST", body: JSON.stringify(body), headers: { Origin: o } } : {})); return { s: r.status, ...(await r.json()) }; };
const pay = (id, amt = 20000) => ({ ops: [{ c: "pays", id, v: { amt, date: "2026-12-23" } }] });
test("open the link and use it: no code, everyone sees the change, only our own page can send one", async () => {
  const b = make(); assert.deepEqual((await go(b, "/ops", pay("a"))).pays, [{ id: "a", amt: 20000, date: "2026-12-23" }]);
  assert.equal((await go(b, "/board")).pays.length, 1);
  assert.equal((await go(b, "/ops", pay("b"), "https://evil.example")).s, 403);
});
test("bad rows never get in, two phones at once both land, resending is harmless", async () => {
  const b = make();
  await go(b, "/ops", { ops: [{ c: "loads", id: "x", v: { rate: -5, pct: 30, date: "2026-12-23" } }, { c: "trips", id: "y", v: { leave: "2027-01-05", back: "2027-01-01" } }, { c: "__proto__", id: "z", v: {} }, { c: "pays", id: "<b>", v: { amt: 5, date: "2026-12-23" } }] });
  assert.equal((await go(b, "/board")).rev, 0);
  await Promise.all([go(b, "/ops", pay("a")), go(b, "/ops", pay("b")), go(b, "/ops", pay("a"))]);
  assert.equal((await go(b, "/board")).pays.length, 2);
});
test("a wiped board can be put back, only with the key", async () => {
  const b = make(), day = new Date().toISOString().slice(0, 10); await b.s.put("board", { rev: 4, trips: [], loads: [], pays: [{ id: "a", amt: 5, date: "2026-12-22" }] });
  await go(b, "/ops", { ops: [{ c: "pays", id: "a", v: null }] }); assert.equal((await go(b, "/board")).pays.length, 0);
  assert.equal((await go(b, "/restore", { key: "x", day })).s, 403);
  assert.equal((await go(b, "/restore", { key: "adm", day })).pays.length, 1);
});
test("each driver has their own board, and an unknown one is nobody's", () => {
  assert.deepEqual(boardOf("/board"), { name: "gold-trans", path: "/board" }); assert.deepEqual(boardOf("/20/ops"), { name: "gold-trans-20", path: "/ops" });
  for (const p of ["/21/board", "/constructor/board", "/20", "/", "/20/20/board"]) assert.equal(boardOf(p), null);
});
