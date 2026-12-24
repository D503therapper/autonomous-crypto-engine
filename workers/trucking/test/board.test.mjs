import { test } from "node:test";
import assert from "node:assert/strict";
import { Board, boardOf } from "../src/index.js";
const make = () => { const m = new Map(); return new Board({ storage: { get: async (k) => structuredClone(m.get(k)), put: async (k, v) => void m.set(k, structuredClone(v)), delete: async (k) => m.delete(k) } }, { ADMIN_KEY: "adm" }); };
const go = async (b, path, body) => { const r = await b.fetch(new Request("https://x" + path, body ? { method: "POST", body: JSON.stringify(body) } : {})); return { s: r.status, ...(await r.json()) }; };
test("anyone can read, nobody can change it without the driver's token", async () => {
  const b = make(); assert.equal((await go(b, "/board")).claimed, false);
  assert.equal((await go(b, "/ops", { ops: [] })).s, 401);
  const { token } = await go(b, "/signin", { code: "road-dog" });
  assert.equal((await go(b, "/ops", { token: "nope", ops: [{ c: "pays", id: "a", v: { amt: 1, date: "2026-12-23" } }] })).s, 401);
  const r = await go(b, "/ops", { token, ops: [{ c: "pays", id: "a", v: { amt: 20000, date: "2026-12-23" } }] });
  assert.deepEqual(r.pays, [{ id: "a", amt: 20000, date: "2026-12-23" }]);
  const v = await go(b, "/board"); assert.equal(v.pays.length, 1); assert.equal(JSON.stringify(v).includes(token), false); assert.equal("hash" in v, false);
});
test("a wrong code is refused, ten wrong tries lock it for an hour, the right code works on a second phone", async () => {
  const b = make(); await go(b, "/signin", { code: "road-dog" });
  assert.ok((await go(b, "/signin", { code: "road-dog" })).token);
  for (let i = 0; i < 10; i++) assert.equal((await go(b, "/signin", { code: "guess" + i })).s, 403);
  assert.equal((await go(b, "/signin", { code: "road-dog" })).s, 429);
});
test("bad rows never get in, two phones at once both land, resending is harmless", async () => {
  const b = make(), { token } = await go(b, "/signin", { code: "road-dog" });
  await go(b, "/ops", { token, ops: [{ c: "loads", id: "x", v: { rate: -5, pct: 30, date: "2026-12-23" } }, { c: "trips", id: "y", v: { leave: "2027-01-05", back: "2027-01-01" } }, { c: "__proto__", id: "z", v: {} }, { c: "pays", id: "<b>", v: { amt: 5, date: "2026-12-23" } }] });
  assert.equal((await go(b, "/board")).rev, 0);
  const op = (id) => ({ token, ops: [{ c: "loads", id, v: { rate: 250000, pct: 30, date: "2026-12-23", trip: "t1" } }] });
  await Promise.all([go(b, "/ops", op("a")), go(b, "/ops", op("b")), go(b, "/ops", op("a"))]);
  assert.equal((await go(b, "/board")).loads.length, 2);
});
test("reset clears the code and keeps the log", async () => {
  const b = make(), { token } = await go(b, "/signin", { code: "road-dog" });
  await go(b, "/ops", { token, ops: [{ c: "pays", id: "a", v: { amt: 5, date: "2026-12-23" } }] });
  assert.equal((await go(b, "/reset", { key: "x" })).s, 403); assert.equal((await go(b, "/reset", { key: "adm" })).ok, true);
  const v = await go(b, "/board"); assert.equal(v.claimed, false); assert.equal(v.pays.length, 1);
});
test("each driver has their own board, and an unknown one is nobody's", () => {
  assert.deepEqual(boardOf("/board"), { name: "gold-trans", path: "/board" }); assert.deepEqual(boardOf("/20/ops"), { name: "gold-trans-20", path: "/ops" });
  for (const p of ["/21/board", "/constructor/board", "/20", "/", "/20/20/board"]) assert.equal(boardOf(p), null);
});
