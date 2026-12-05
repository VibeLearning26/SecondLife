"use strict";
const assert = require("node:assert/strict");
const mem = {}; global.window = global;
global.localStorage = { getItem: k => (k in mem ? mem[k] : null), setItem: (k, v) => { mem[k] = String(v); } };
require("../js/matching.js"); require("../js/storage.js");
const S = window.SecondLife, me = () => S.read().currentUserId;
(async () => {
  let s = S.read();
  assert.equal(s.transactions.filter(t => t.status === "completed").length, 3);
  const need = s.needs.find(n => n.id === "n1");
  assert.equal(window.findMatches(need, s.items)[0].item.id, "s4");           // seeded match
  await assert.rejects(S.change("asha", "reserve", { itemId: "s6" }), /own item/);
  await S.change("asha", "reserve", { itemId: "s4", needId: "n1" });
  await assert.rejects(S.change("asha", "reserve", { itemId: "s4" }), /no longer available/);
  await S.change("asha", "cancel", { transactionId: S.read().transactions[0].id });
  assert.equal(S.read().items.find(i => i.id === "s4").status, "available");  // cancel restores
  await S.change("asha", "reserve", { itemId: "s4", needId: "n1" });
  await S.change("asha", "switch", { user: "chloe" });
  const tx = S.read().transactions[0].id;
  await assert.rejects(S.change("asha", "complete", { transactionId: tx }), /changed in another tab/);
  await S.change("chloe", "complete", { transactionId: tx });
  s = S.read();
  assert.equal(s.needs.find(n => n.id === "n1").status, "fulfilled");
  assert.equal(s.transactions.filter(t => t.status === "completed").length, 4);
  await assert.rejects(S.change("chloe", "complete", { transactionId: tx }), /already closed/);
  await assert.rejects(S.change("chloe", "give", { name: "", category: "Books", condition: "Good", description: "x", location: "y" }), /fill in/);
  await assert.rejects(S.change("chloe", "give", { name: "x", category: "Nope", condition: "Good", description: "x", location: "y" }), /category/);
  await S.change("chloe", "need", { name: "Biology textbook", category: "Books" });
  const n = S.read().needs[0]; await S.change("chloe", "withdraw", { needId: n.id });
  assert.equal(S.read().needs[0].status, "withdrawn");
  console.log("all tests passed");
})().catch(e => { console.error(e); process.exit(1); });
