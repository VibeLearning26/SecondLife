"use strict";
window.SecondLife = (() => {
  const key = "secondlife_v3";
  const categories = ["Books", "Electronics", "Bags", "Stationery", "Clothing", "Plants", "Other"];
  const conditions = ["Like New", "Good", "Fair"];
  const now = () => new Date().toISOString();
  const uid = () => (crypto.randomUUID ? crypto.randomUUID() : "id" + Date.now().toString(36) + Math.random().toString(36).slice(2, 10));
  const check = (test, message) => { if (!test) throw new Error(message); };
  function field(value, max, optional) {
    const v = String(value ?? "").trim();
    if (optional && !v) return "";
    check(v && v.length <= max, "Please fill in each field within the character limit.");
    return v;
  }
  const category = v => { check(categories.includes(v), "Choose a listed category."); return v; };

  // Storage with an in-memory fallback (private mode / blocked storage), so the app never crashes.
  let mem = null;
  const get = () => { try { return localStorage.getItem(key); } catch { return mem; } };
  const set = v => { try { localStorage.setItem(key, v); } catch { mem = v; } };

  function seed() {
    const date = d => new Date(Date.now() - d * 86400000).toISOString();
    const it = (id, name, category, description, condition, location, ownerId, status, days, mode = "free", price = 0, art = "") => ({ id, name, category, description, condition, location, ownerId, status, mode, price, art, createdAt: date(days) });
    const items = [
      it("s1", "Organic Chemistry textbook", "Books", "Clayden, 2nd edition, light highlighting", "Good", "Science block", "ben", "reused", 12, "free", 0, "chembook"),
      it("s2", "Casio fx-991 scientific calculator", "Electronics", "Works perfectly, new batteries", "Like New", "Library entrance", "chloe", "reused", 10, "free", 0, "calculator"),
      it("s3", "Blue canvas backpack", "Bags", "Laptop sleeve, two zips", "Good", "Student union", "asha", "reused", 9, "free", 0, "backpack"),
      it("s4", "Calculus early transcendentals book", "Books", "Stewart, 8th edition, great for first-year maths", "Good", "Library entrance", "chloe", "available", 4, "free", 0, "textbook"),
      it("s5", "Drawing pencils and sketchbook", "Stationery", "12 graphite pencils, A4 sketchbook, barely used", "Like New", "Design studio", "ben", "available", 3, "free", 0, "sketchset"),
      it("s6", "Succulent in clay pot", "Plants", "Low maintenance desk plant", "Good", "Student union", "asha", "available", 2, "free", 0, "succulent"),
      it("s7", "Graphing calculator TI-84", "Electronics", "Allowed in most exams, scientific functions included", "Good", "Science block", "ben", "available", 1, "rent", 4000, "graphcalc"),
      it("s8", "Gaming headset", "Electronics", "With mic, good condition", "Good", "Student lounge", "chloe", "available", 5, "sale", 149900, "headset"),
      it("s9", "Novel collection", "Books", "3-book set, fantasy genre", "Like New", "Dorm room", "asha", "available", 3, "free", 0, "novels"),
      it("s10", "Python programming book", "Books", "Automate the Boring Stuff — a gentle introduction to Python", "Like New", "Library entrance", "chloe", "available", 2, "sale", 25000, "coding"),
      it("s11", "Badminton racket set", "Other", "Two rackets and three shuttles", "Good", "Sports room", "asha", "available", 1, "rent", 3000, "badminton")
    ];
    const tx = (id, i, donorId, receiverId, d) => ({ id, itemId: i, needId: null, donorId, receiverId, status: "completed", mode: "free", days: null, rate: 0, total: 0, dueAt: null, returnedAt: null, createdAt: date(d + 1), completedAt: date(d) });
    return {
      currentUserId: "asha",
      users: [{ id: "asha", name: "Asha" }, { id: "ben", name: "Ben" }, { id: "chloe", name: "Chloe" }],
      items,
      needs: [
        { id: "n1", name: "Calculus textbook", category: "Books", description: "For MATH201, any recent edition", requestedBy: "asha", status: "open", createdAt: date(2) },
        { id: "n2", name: "Scientific calculator", category: "Electronics", description: "For exams, needs scientific functions", requestedBy: "chloe", status: "open", createdAt: date(1) },
        { id: "n3", name: "Programming textbook", category: "Books", description: "Intro to Python or Java", requestedBy: "ben", status: "open", createdAt: date(0) }
      ],
      transactions: [tx("t1", "s1", "ben", "asha", 8), tx("t2", "s2", "chloe", "ben", 6), tx("t3", "s3", "asha", "chloe", 5)]
    };
  }

  function read() {
    const raw = get();
    if (raw === null) { const s = seed(); set(JSON.stringify(s)); return s; }
    let s; try { s = JSON.parse(raw); } catch {}
    check(s && ["users", "items", "needs", "transactions"].every(k => Array.isArray(s[k])) && s.users.some(u => u.id === s.currentUserId), "Cannot read saved data. Clear this site's data to start fresh.");
    return s;
  }

  async function change(actor, action, p = {}) {
    const write = () => {
      const s = read(), user = s.currentUserId;
      const item = s.items.find(i => i.id === p.itemId), need = s.needs.find(n => n.id === p.needId), tx = s.transactions.find(t => t.id === p.transactionId);
      const active = (k, v) => s.transactions.some(t => t.status === "reserved" && t[k] === v);
      check(actor === user, "The profile changed in another tab. Please try again.");
      if (action === "switch") { check(s.users.some(u => u.id === p.user), "Unknown profile."); s.currentUserId = p.user; }
      else if (action === "give") {
        check(conditions.includes(p.condition), "Choose an item condition.");
        const mode = p.mode || "free";
        check(["free", "sale", "rent"].includes(mode), "Choose an offer type: give away, sell, or rent out.");
        let price = 0;
        if (mode !== "free") {
          const rupees = Number(String(p.price ?? "").trim());
          check(Number.isFinite(rupees) && rupees > 0 && rupees <= 999999.99, mode === "rent" ? "Enter a daily rental rate above zero." : "Enter a price above zero.");
          price = Math.round(rupees * 100);
        }
        // Artwork: only store keys that exist in the vector library (auto-match covers the rest).
        const art = window.SLART && window.SLART.LIB[p.art] && p.art !== "auto" ? p.art : "";
        s.items.unshift({ id: uid(), name: field(p.name, 60), category: category(p.category), description: field(p.description, 200), condition: p.condition, location: field(p.location, 60), ownerId: user, status: "available", mode, price, art, createdAt: now() });
      } else if (action === "need") {
        s.needs.unshift({ id: uid(), name: field(p.name, 60), category: category(p.category), description: field(p.description, 200, true), requestedBy: user, status: "open", createdAt: now() });
      } else if (action === "withdraw") {
        check(need && need.requestedBy === user && need.status === "open", "This need cannot be withdrawn.");
        check(!active("needId", need.id), "Cancel the reservation for this need first.");
        need.status = "withdrawn";
      } else if (action === "reserve") {
        check(item && item.status === "available" && !active("itemId", item.id), "This item is no longer available.");
        check(item.ownerId !== user, "You cannot reserve your own item.");
        if (p.needId != null) {
          check(need && need.requestedBy === user && need.status === "open" && !active("needId", need.id), "This need cannot be reserved again.");
          check(window.findMatches(need, [item]).length, "This item does not match the need.");
        }
        const mode = item.mode || "free";
        let days = null, rate = 0, total = 0;
        if (mode === "rent") {
          days = Number(p.days);
          check(Number.isInteger(days) && days >= 1 && days <= 30, "Choose a rental between 1 and 30 whole days.");
          rate = item.price; total = rate * days;
        } else if (mode === "sale") { rate = item.price; total = item.price; }
        item.status = "reserved";
        s.transactions.unshift({ id: uid(), itemId: item.id, needId: need ? need.id : null, donorId: item.ownerId, receiverId: user, status: "reserved", mode, days, rate, total, dueAt: null, returnedAt: null, createdAt: now(), completedAt: null });
      } else if (action === "cancel" || action === "complete" || action === "return") {
        const want = action === "return" ? "on loan" : "reserved";
        check(tx && tx.status === want, action === "return" ? "This rental is not active." : "This reservation is already closed.");
        const li = s.items.find(i => i.id === tx.itemId), ln = s.needs.find(n => n.id === tx.needId);
        check(li && li.status === want && li.ownerId === tx.donorId, "This reservation no longer matches the listing.");
        if (action === "cancel") { check([tx.donorId, tx.receiverId].includes(user), "Only the exchange participants can cancel."); tx.status = "cancelled"; li.status = "available"; }
        else if (action === "return") {
          check(tx.mode === "rent", "Only rentals need a return.");
          check(tx.donorId === user, "Only the owner can confirm the return.");
          tx.status = "returned"; tx.returnedAt = now(); li.status = "available";
        }
        else {
          check(tx.donorId === user, "Only the donor can confirm the handover.");
          if (tx.needId !== null) { check(ln && ln.status === "open" && ln.requestedBy === tx.receiverId, "The linked need has changed."); ln.status = "fulfilled"; }
          if (tx.mode === "rent") {
            tx.status = "on loan"; tx.completedAt = now();
            tx.dueAt = new Date(Date.now() + (tx.days || 1) * 86400000).toISOString();
            li.status = "on loan";
          } else { tx.status = "completed"; tx.completedAt = now(); li.status = "reused"; }
        }
      } else throw new Error("Unknown action.");
      set(JSON.stringify(s)); return s;
    };
    // The async wrapper is essential: if `write` throws synchronously (validation errors),
    // Node's LockManager (Node 21+) never releases the lock and every later change() hangs forever.
    // An async callback turns the throw into a rejected promise, which releases the lock correctly.
    return (typeof navigator !== "undefined" && navigator.locks) ? navigator.locks.request(key, async () => write()) : write();
  }
  return { key, categories, conditions, read, change };
})();
