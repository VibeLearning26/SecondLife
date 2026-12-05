"use strict";
(() => {
  const $=id=>document.getElementById(id), store=window.SecondLife;
  let state,view="home-view",timer;
  const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const button=(act,txt,attrs,secondary=false)=>`<button type="button" class="btn btn-${secondary?"secondary":"primary"}" data-action="${act}" ${attrs}>${txt}</button>`;
  const empty=s=>`<div class="empty-state">${s}</div>`, badge=s=>`<span class="status-badge">${esc(s)}</span>`;
  const userName=id=>state.users.find(u=>u.id===id)?.name??"Unknown student";
  const title=id=>state.items.find(i=>i.id===id)?.name??"Unknown item";
  const completed=()=>state.transactions.filter(t=>t.status==="completed").sort((a,b)=>a.completedAt.localeCompare(b.completedAt));
  function toast(s){clearTimeout(timer);$("toast-container").textContent=s; timer=setTimeout(()=>$("toast-container").textContent="",5500);}
  const art={
    Books:["#e8e5ce","#696b47",'<path fill="#b88a58" d="m11 44 47-7 20 10-49 9z"/><path fill="#fff4d5" d="m29 56 49-9v7l-49 9z"/><path fill="#72856a" d="m14 32 43-7 18 9-45 9z"/><path fill="#f5e8c6" d="m30 43 45-9v8l-45 8z"/><path fill="#a4b09a" d="m22 21 35-6 16 7-36 8z"/><path fill="#f6eed7" d="m37 30 36-8v7l-36 7z"/>'],
    Electronics:["#dce9e4","#3d685f",'<g transform="rotate(10 45 35)"><rect x="25" y="7" width="37" height="57" rx="5" fill="#71988a"/><rect x="30" y="14" width="27" height="11" rx="1" fill="#e5edc6"/><path d="M48 19h5m-14 2h4"/><path stroke="#f7ecd1" stroke-width="4" stroke-dasharray="4 4" d="M31 32h25M31 40h25M31 48h25M31 56h18"/><path stroke="#d79e62" stroke-width="4" d="M52 56h5"/></g>'],
    Stationery:["#f1dfca","#856744",'<g transform="rotate(-10 45 35)"><rect x="20" y="12" width="38" height="48" rx="2" fill="#c38e5c"/><path d="M25 12v48"/><rect x="30" y="21" width="22" height="13" rx="1" fill="#f6e8c9"/><path d="M34 26h14m-14 4h9"/><path fill="#71856b" d="m63 12 5 1-4 38-4 7-1-8z"/><path d="m60 51 4 1"/></g>'],
    Clothing:["#e6e1ef","#73677c",'<path fill="#ac99b1" d="m30 16-17 10 8 14 9-5v23h32V35l8 5 9-14-19-10q-15 12-30 0z"/><path d="M35 17q9 15 20 0"/>'],
    Other:["#e8e7d5","#65705a",'<path fill="#c1b58c" d="m24 25-3 35h48l-4-35z"/><path fill="none" d="M33 29v-9q0-18 13-16 12 0 12 17v8"/><path fill="#84966d" d="M39 48q0-12 14-12-1 13-14 12z"/>']
  };
  function illustration(cat){const [wash,color,shape]=art[cat]||art.Other;return `<div class="item-icon" style="--wash:${wash};--art:${color}"><span class="shelf-tag">${esc(cat)}</span><svg viewBox="0 0 90 72" aria-hidden="true"><ellipse cx="45" cy="63" rx="35" ry="3" fill="currentColor" opacity=".16"/><g fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round">${shape}</g></svg></div>`;}
  function card(i,n=null,score=null){const own=i.ownerId===state.currentUserId;
    return `<article class="${n?"match-card":"item-card"}">${illustration(i.category)}<div class="card-content">${badge(own?"Your listing":i.status)} ${n?`<span class="match-score">${score}% match</span>`:""}<h3 class="card-title">${esc(i.name)}</h3>${n?`<p class="card-meta">For your need · ${esc(n.name)}</p>`:""}<p class="card-description">${esc(i.description)}</p><p class="card-meta">${esc(i.condition)} · ${esc(i.location)}</p>${!own && i.status==="available"?button("reserve","Reserve item",`data-item-id="${esc(i.id)}" ${n?`data-need-id="${esc(n.id)}"`:""}`):""}</div></article>`;}
  const note=(label,text,status="")=>`<article class="activity-card">${status?badge(status):""}<h3>${esc(label)}</h3><p>${esc(text)}</p></article>`;
  function explore(){const q=$("search-input").value.trim().toLowerCase(),cat=$("category-filter").value;const found=state.items.filter(i=>i.status==="available" && (cat==="all"||cat===i.category) && (i.name+" "+i.description).toLowerCase().includes(q));$("items-grid").innerHTML=found.map(i=>card(i)).join("")||empty("No available items match these filters.");}
  const coords=[[113,116],[247,116],[137,78],[222,72],[159,49],[194,35]];
  function impact(){const ts=completed(),latest=ts.slice(-30);
    $("impact-count").textContent=ts.length;$("leaf-detail").textContent=ts.length>30?"Showing the latest 30 handovers.":"";
    let branches="",leaves="";
    coords.forEach(([x,y],j)=>{const side=j%2?1:-1;const start=183-j*15;branches+=`<path d="M180 ${start} Q${x-side*14} ${start-18} ${x} ${y}"/>`;
      for(let k=0;k<5;k++){const index=j+k*6,tx=latest[index]; if(!tx)continue;
        const dx=x-side*k*5,dy=y+k*8,dir=k%2?-side:side;const label=title(tx.itemId)+" from "+userName(tx.donorId)+" to "+userName(tx.receiverId);
        leaves+=`<g class="tree-leaf" tabindex="0" role="button" data-leaf="${esc(tx.id)}" aria-label="${esc(label)}" transform="translate(${dx} ${dy})"><title>${esc(label)}</title><circle r="13" fill="transparent"/><path d="M0 1q${dir*19} 0 ${dir*23} -18Q${dir*2} -19 0 1Z" fill="${["#438650","#83984e","#588973"][k%3]}" stroke="#355e3c"/></g>`;
      }
    });
    $("impact-tree").innerHTML=`<ellipse cx="180" cy="200" rx="90" ry="8" fill="#d4dfbd"/><circle cx="180" cy="97" r="88" fill="#e1e9ce"/><path d="M169 199q12-52 10-140 8 55 8 90t8 50Z" fill="#725e45"/><g fill="none" stroke="#725e45" stroke-width="5" stroke-linecap="round">${branches}</g>${leaves}`;
    const date=s=>new Date(s).toLocaleDateString(undefined,{month:"short",day:"numeric"});
    $("item-journey").innerHTML=ts.slice().reverse().map(t=>{const i=state.items.find(it=>it.id===t.itemId);return `<article class="activity-card"><h3>${esc(title(t.itemId))}</h3><p>${esc(userName(t.donorId))} → ${esc(userName(t.receiverId))}</p><p><span class="journey-step">Listed · ${esc(date(i.createdAt))}</span> → <span class="journey-step">Reserved · ${esc(date(t.createdAt))}</span> → <span class="journey-step">Reused · ${esc(date(t.completedAt))}</span></p></article>`;}).join("")||empty("Completed exchanges will appear here.");
  }
  function render(){const s=state,me=s.currentUserId,ownNeeds=s.needs.filter(n=>n.requestedBy===me),mine=s.items.filter(i=>i.ownerId===me),txs=s.transactions.filter(t=>[t.receiverId,t.donorId].includes(me));
    $("user-switch").value=me;$("total-items").textContent=s.items.length;$("open-needs").textContent=s.needs.filter(n=>n.status==="open").length;$("reused-items").textContent=completed().length;
    $("recent-items-grid").innerHTML=s.items.filter(i=>i.status==="available").slice(0,3).map(i=>card(i)).join("")||empty("The shelf is clear. Give an item to start a new story.");explore();
    $("needs-list").innerHTML=ownNeeds.map(n=>note(n.name,n.category,n.status)).join("")||empty("You haven’t posted a need yet.");
    const matches=ownNeeds.filter(n=>!s.transactions.some(t=>t.needId===n.id && t.status==="reserved")).flatMap(n=>findMatches(n,s.items).map(m=>card(m.item,n,m.score)));
    $("matches-list").innerHTML=matches.join("")||empty(ownNeeds.length?"No available matches right now. New listings are checked automatically.":"Post a need to see matching donations.");
    $("activity-list").innerHTML="<h2>Reservations &amp; handovers</h2>"+(txs.map(t=>{const donor=t.donorId===me,attr=`data-transaction-id="${esc(t.id)}"`;return `<article class="activity-card">${badge(t.status)}<h3>${esc(title(t.itemId))}</h3><p>${donor?"Giving to":"Receiving from"} ${esc(userName(donor?t.receiverId:t.donorId))} · ${esc(s.items.find(i=>i.id===t.itemId)?.location)}</p>${t.status==="reserved"?`<div class="actions">${donor?button("complete","Confirm handover",attr):""}${button("cancel","Cancel reservation",attr,true)}</div>`:""}</article>`;}).join("")||empty("Your reservations and handovers will appear here."))+"<h2>Your listings</h2>"+(mine.map(i=>note(i.name,i.location,i.status)).join("")||empty("You haven’t listed an item yet."));impact();
  }
  function navigate(next,focus=true){if(!$(next)?.classList.contains("app-view"))next="home-view";view=next;
    document.querySelectorAll(".app-view").forEach(v=>v.hidden=v.id!==next);document.querySelectorAll("nav [data-view]").forEach(b=>{if(b.dataset.view===next)b.setAttribute("aria-current","page");else b.removeAttribute("aria-current");});if(focus){$("main").focus({preventScroll:true});window.scrollTo(0,0);}}
  async function mutate(action,p,success,after){try{state=await store.change(state.currentUserId,action,p);render();if(after)after();if(success)toast(success);}catch(e){try{state=store.read();render();}catch{}toast(e.message);}}
  function showLeaf(el){const t=state.transactions.find(t=>t.id===el?.dataset.leaf);if(t)$("leaf-detail").textContent=title(t.itemId)+" · "+userName(t.donorId)+" gave this to "+userName(t.receiverId)+".";}
  document.addEventListener("click",e=>{const leaf=e.target.closest("[data-leaf]");if(leaf){showLeaf(leaf);return;}const b=e.target.closest("button");if(!b)return;
    if(b.dataset.view){if(location.hash==="#"+b.dataset.view)navigate(b.dataset.view);else location.hash=b.dataset.view;return;}
    const {action,itemId,needId,transactionId}=b.dataset;if(!action||!state)return;
    const t=state.transactions.find(t=>t.id===transactionId),success=action==="complete"?"One less item wasted."+(t?.needId?" One more need fulfilled.":""):action==="reserve"?"Reserved. See My activity for the handover.":"Reservation cancelled. The item is available again.";
    mutate(action,{itemId,needId,transactionId},success);
  });
  $("impact-tree").addEventListener("keydown",e=>{if(["Enter"," "].includes(e.key)&&e.target.closest("[data-leaf]")){e.preventDefault();showLeaf(e.target.closest("[data-leaf]"));}});
  window.addEventListener("hashchange",()=>navigate(location.hash.slice(1)));
  for(const [formId,act] of [["give-form","give"],["need-form","need"]]) $(formId).addEventListener("submit",async e=>{e.preventDefault();const f=e.currentTarget,submit=f.querySelector("button");if(submit.disabled||!state)return;submit.disabled=true;await mutate(act,Object.fromEntries(new FormData(f)),act==="give"?"Donation listed. Your item is ready to match.":"Need posted. Available matches are shown below.",()=>{f.reset();if(act==="give")location.hash="activity-view";});submit.disabled=false;});
  $("user-switch").addEventListener("change",e=>mutate("switch",{user:e.target.value},"Demo profile switched.",()=>{ $("give-form").reset();$("need-form").reset(); }));
  $("search-input").addEventListener("input",()=>state&&explore());$("category-filter").addEventListener("change",()=>state&&explore());
  function load(){try{state=store.read();render();}catch(e){state=null;document.querySelectorAll("form button, [data-action], #user-switch").forEach(b=>b.disabled=true);$("toast-container").textContent=e.message;}}
  window.addEventListener("storage",e=>{if(e.key===store.key||e.key===null)load();});load();navigate(location.hash.slice(1),false);
})();