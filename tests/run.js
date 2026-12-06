"use strict";
const assert = require("node:assert/strict");
const mem = {}; global.window = global;
global.localStorage = { getItem: k => (k in mem ? mem[k] : null), setItem: (k, v) => { mem[k] = String(v); } };
require("../js/matching.js"); require("../js/storage.js");
const S = window.SecondLife, me = () => S.read().currentUserId;
// Safety net: if a change() promise ever hangs (e.g. a wedged lock), fail loudly instead of exiting 0 silently.
const watchdog = setTimeout(() => { console.error("Tests did not finish within 15s — a change() call probably hung."); process.exit(1); }, 15000);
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
  // --- selling and renting ---
  s = S.read();
  assert.equal(s.items.find(i => i.id === "s7").mode, "rent");            // seeded rental offer
  assert.equal(s.items.find(i => i.id === "s8").mode, "sale");            // seeded sale offer
  await assert.rejects(S.change("chloe", "give", { name: "Bike", category: "Other", condition: "Good", description: "x", location: "Gate", mode: "sale", price: "" }), /price/i);
  await assert.rejects(S.change("chloe", "give", { name: "Bike", category: "Other", condition: "Good", description: "x", location: "Gate", mode: "nonsense" }), /offer type/i);
  await S.change("chloe", "give", { name: "Bike", category: "Other", condition: "Good", description: "x", location: "Gate", mode: "sale", price: "1500" });
  let bike = S.read().items[0];
  assert.equal(bike.mode, "sale"); assert.equal(bike.price, 150000);      // ₹1,500 stored as paise
  await S.change("chloe", "give", { name: "Cordless drill", category: "Other", condition: "Good", description: "x", location: "Gate", mode: "rent", price: "40" });
  const drill = S.read().items[0];
  assert.equal(drill.mode, "rent"); assert.equal(drill.price, 4000);      // ₹40/day stored as paise
  await S.change("chloe", "switch", { user: "ben" });
  await assert.rejects(S.change("ben", "reserve", { itemId: drill.id }), /1 and 30/);        // rentals need a duration
  await assert.rejects(S.change("ben", "reserve", { itemId: drill.id, days: 31 }), /1 and 30/);
  await S.change("ben", "reserve", { itemId: drill.id, days: 3 });
  let rtx = S.read().transactions[0];
  assert.equal(rtx.mode, "rent"); assert.equal(rtx.days, 3); assert.equal(rtx.rate, 4000); assert.equal(rtx.total, 12000);
  await S.change("ben", "switch", { user: "chloe" });
  await S.change("chloe", "complete", { transactionId: rtx.id });          // handover starts the loan
  s = S.read(); rtx = s.transactions.find(t => t.id === rtx.id);
  assert.equal(rtx.status, "on loan"); assert.ok(rtx.dueAt); assert.ok(rtx.completedAt);
  assert.equal(s.items.find(i => i.id === drill.id).status, "on loan");
  const leaves = s.transactions.filter(t => t.completedAt).length;         // the rental handover grew the tree
  await S.change("chloe", "switch", { user: "ben" });
  await assert.rejects(S.change("ben", "return", { transactionId: rtx.id }), /Only the owner/); // borrower cannot confirm
  await S.change("ben", "switch", { user: "chloe" });
  await S.change("chloe", "return", { transactionId: rtx.id });
  s = S.read();
  assert.equal(s.items.find(i => i.id === drill.id).status, "available"); // back on the shelf
  assert.equal(s.transactions.find(t => t.id === rtx.id).status, "returned");
  assert.equal(s.transactions.filter(t => t.completedAt).length, leaves); // leaf count stays the same
  await S.change("chloe", "switch", { user: "ben" });
  await S.change("ben", "reserve", { itemId: drill.id, days: 2 });         // can be rented again
  await S.change("ben", "reserve", { itemId: bike.id });                   // sale flow
  const stx = S.read().transactions[0];
  assert.equal(stx.mode, "sale"); assert.equal(stx.total, 150000);
  await S.change("ben", "switch", { user: "chloe" });
  await S.change("chloe", "complete", { transactionId: stx.id });
  s = S.read();
  assert.equal(s.items.find(i => i.id === bike.id).status, "reused");
  assert.equal(s.transactions.find(t => t.id === stx.id).status, "completed");
  await assert.rejects(S.change("chloe", "return", { transactionId: stx.id }), /rental is not active/); // only rentals return
  console.log("all tests passed");
  clearTimeout(watchdog);
})().catch(e => { console.error(e); process.exit(1); });
