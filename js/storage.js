"use strict";
window.SecondLife = (() => {
  const key = "secondlife_v1", categories = ["Books","Electronics","Stationery","Clothing","Other"];
  const now = () => new Date().toISOString();
  const uid = () => crypto.randomUUID();
  function check(test, message) { if (!test) throw new Error(message); }
  function field(value, max) { const v = String(value ?? "").trim(); check(v && v.length <= max, "Please fill in each field within the character limit."); return v; }
  function category(v) { check(categories.includes(v), "Choose a listed category."); return v; }
  function seed() {
    const date = (days) => new Date(Date.now() - days * 86400000).toISOString();
    const entries = [
      ["Field notes sketchbook","Stationery","Unlined A5 pages. Only the first sheet was used.","Like New","Design studio","student_2"],
      ["Scientific calculator","Electronics","A working scientific calculator with its slide cover.","Good","Library entrance","student_1"],
      ["Introduction to Botany","Books","An illustrated first-year guide, with a few pencil notes.","Good","Science block","student_2"],
      ["Canvas book bag","Other","Sturdy handles and room for a semester of books.","Good","Student union","student_1"]
    ];
    const items = entries.map(([name,category,description,condition,location,ownerId],i) => ({id:"sample_item_"+i,name,category,description,condition,location,ownerId,status:i===3?"reused":"available",createdAt:date(i+2)}));
    return {currentUserId:"student_1",users:[{id:"student_1",name:"Student A"},{id:"student_2",name:"Student B"}],items,needs:[],transactions:[{id:"sample_exchange",itemId:items[3].id,needId:null,donorId:"student_1",receiverId:"student_2",status:"completed",createdAt:date(2),completedAt:date(1)}]};
  }
  function read() {
    const raw = localStorage.getItem(key);
    if (raw === null) { const s=seed(); localStorage.setItem(key,JSON.stringify(s)); return s; }
    let s; try { s=JSON.parse(raw); } catch {}
    check(s && ["users","items","needs","transactions"].every(k=>Array.isArray(s[k])) && s.users.some(u=>u.id===s.currentUserId),"Cannot read saved campus data. The original data has been left untouched.");
    return s;
  }
  async function change(actor, action, p={}) {
    const write = () => {
      const s=read(), user=s.currentUserId, item=s.items.find(i=>i.id===p.itemId), need=s.needs.find(n=>n.id===p.needId);
      const tx=s.transactions.find(t=>t.id===p.transactionId), active=(k,v)=>s.transactions.some(t=>t.status==="reserved" && t[k]===v);
      check(actor===user,"The demo profile changed. Please try again.");
      if (action==="switch") { check(s.users.some(u=>u.id===p.user),"Unknown profile."); s.currentUserId=p.user; }
      else if (action==="give") {
        check(["Like New","Good","Fair"].includes(p.condition),"Choose an item condition.");
        s.items.unshift({id:uid(),name:field(p.name,80),category:category(p.category),description:field(p.description,400),condition:p.condition,location:field(p.location,80),ownerId:user,status:"available",createdAt:now()});
      } else if (action==="need") {
        s.needs.unshift({id:uid(),name:field(p.name,80),category:category(p.category),requestedBy:user,status:"open",createdAt:now()});
      } else if (action==="reserve") {
        check(item && item.status==="available" && !active("itemId",item.id),"This item is no longer available.");
        check(item.ownerId!==user,"You cannot reserve your own item.");
        if (p.needId!=null) {
          check(need && need.requestedBy===user && need.status==="open" && !active("needId",need.id),"This need cannot be reserved again.");
          check(window.findMatches(need,[item]).length,"This item does not match the need.");
        }
        item.status="reserved";
        s.transactions.unshift({id:uid(),itemId:item.id,needId:need?.id??null,donorId:item.ownerId,receiverId:user,status:"reserved",createdAt:now(),completedAt:null});
      } else if (action==="cancel" || action==="complete") {
        check(tx && tx.status==="reserved","This reservation is already closed.");
        const linkedItem=s.items.find(i=>i.id===tx.itemId), linkedNeed=s.needs.find(n=>n.id===tx.needId);
        check(linkedItem?.status==="reserved" && linkedItem.ownerId===tx.donorId,"This reservation no longer matches the listing.");
        if(action==="cancel") {check([tx.donorId,tx.receiverId].includes(user),"Only the exchange participants can cancel."); tx.status="cancelled"; linkedItem.status="available";}
        else {check(tx.donorId===user,"Only the donor can confirm handover."); if(tx.needId!==null){check(linkedNeed?.status==="open" && linkedNeed.requestedBy===tx.receiverId,"The linked need has changed.");linkedNeed.status="fulfilled";} tx.status="completed";tx.completedAt=now();linkedItem.status="reused";}
      } else throw new Error("Unknown action.");
      localStorage.setItem(key,JSON.stringify(s)); return s;
    };
    return navigator.locks ? navigator.locks.request(key,write) : write();
  }
  return {key,read,change};
})();