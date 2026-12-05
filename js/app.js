"use strict";
(() => {
  const $=id=>document.getElementById(id), store=window.SecondLife;
  let state,view="home-view",timer,quoteItem=null,quoteNeed=null,busy=false,polling=false,epoch=0,loginNext="activity-view";
  const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const button=(act,txt,attrs,secondary=false)=>`<button type="button" class="btn btn-${secondary?"secondary":"primary"}" data-action="${act}" ${attrs}>${txt}</button>`;
  const empty=s=>`<div class="empty-state">${s}</div>`, badge=s=>`<span class="status-badge">${esc(s)}</span>`;
  const userName=id=>state.users.find(u=>u.id===id)?.name??"Unknown student";
  const title=id=>state.items.find(i=>i.id===id)?.name??"Unknown item";
  const completed=()=>state.transactions.filter(t=>Boolean(t.completedAt)).sort((a,b)=>a.completedAt.localeCompare(b.completedAt));
  function toast(s){clearTimeout(timer);$("toast-container").textContent=s; timer=setTimeout(()=>$("toast-container").textContent="",5500);}
  const art={
    Books:["#e8e5ce","#696b47",'<path fill="#b88a58" d="m11 44 47-7 20 10-49 9z"/><path fill="#fff4d5" d="m29 56 49-9v7l-49 9z"/><path fill="#72856a" d="m14 32 43-7 18 9-45 9z"/><path fill="#f5e8c6" d="m30 43 45-9v8l-45 8z"/><path fill="#a4b09a" d="m22 21 35-6 16 7-36 8z"/><path fill="#f6eed7" d="m37 30 36-8v7l-36 7z"/>'],
    Electronics:["#dce9e4","#3d685f",'<g transform="rotate(10 45 35)"><rect x="25" y="7" width="37" height="57" rx="5" fill="#71988a"/><rect x="30" y="14" width="27" height="11" rx="1" fill="#e5edc6"/><path d="M48 19h5m-14 2h4"/><path stroke="#f7ecd1" stroke-width="4" stroke-dasharray="4 4" d="M31 32h25M31 40h25M31 48h25M31 56h18"/><path stroke="#d79e62" stroke-width="4" d="M52 56h5"/></g>'],
    Stationery:["#f1dfca","#856744",'<g transform="rotate(-10 45 35)"><rect x="20" y="12" width="38" height="48" rx="2" fill="#c38e5c"/><path d="M25 12v48"/><rect x="30" y="21" width="22" height="13" rx="1" fill="#f6e8c9"/><path d="M34 26h14m-14 4h9"/><path fill="#71856b" d="m63 12 5 1-4 38-4 7-1-8z"/><path d="m60 51 4 1"/></g>'],
    Clothing:["#e6e1ef","#73677c",'<path fill="#ac99b1" d="m30 16-17 10 8 14 9-5v23h32V35l8 5 9-14-19-10q-15 12-30 0z"/><path d="M35 17q9 15 20 0"/>'],
    Other:["#e8e7d5","#65705a",'<path fill="#c1b58c" d="m24 25-3 35h48l-4-35z"/><path fill="none" d="M33 29v-9q0-18 13-16 12 0 12 17v8"/><path fill="#84966d" d="M39 48q0-12 14-12-1 13-14 12z"/>']
  };
  function illustration(cat){const [wash,color,shape]=art[cat]||art.Other;return `<div class="item-icon" style="--wash:${wash};--art:${color}"><span class="shelf-tag">${esc(cat)}</span><svg viewBox="0 0 90 72" aria-hidden="true"><ellipse cx="45" cy="63" rx="35" ry="3" fill="currentColor" opacity=".16"/><g fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round">${shape}</g></svg></div>`;}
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
    $("item-journey").innerHTML=ts.slice().reverse().map(t=>{const i=state.items.find(it=>it.id===t.itemId);return `<article class="activity-card"><h3>${esc(title(t.itemId))}</h3><p>${esc(userName(t.donorId))} → ${esc(userName(t.receiverId))}</p><p><span class="journey-step">Listed · ${esc(date(i.createdAt))}</span> → <span class="journey-step">Reserved · ${esc(date(t.createdAt))}</span> → <span class="journey-step">Pickup · ${esc(date(t.completedAt))}</span></p></article>`;}).join("")||empty("Completed exchanges will appear here.");
  }
  const money=p=>new Intl.NumberFormat("en-IN",{style:"currency",currency:"INR",minimumFractionDigits:p%100?2:0}).format(p/100);
  const terms=i=>i.mode==="free"?"Free to collect":i.mode==="rent"?money(i.price)+" / day":money(i.price)+" to buy";
  const label={free:"Giveaway",rent:"Rental",sale:"For sale"};
  const navButton=(id,txt,alt=false)=>`<button class="btn btn-${alt?"secondary":"primary"}" data-view="${id}">${txt}</button>`;
  const signin=(role,txt)=>`<button class="btn btn-secondary" data-login="${role}">${txt}</button>`;
  function card(i,n=null,score=null){const me=state.currentUserId;
    return `<article class="${n?"match-card":"item-card"}" data-offer="${esc(i.id)}">${illustration(i.category)}<div class="card-content">${badge(label[i.mode])} ${n?`<span class="match-score">${score}% match</span>`:""}<h3 class="card-title">${esc(i.name)}</h3><strong class="offer-price">${terms(i)}</strong>${n?`<p>For your need · ${esc(n.name)}</p>`:""}<p class="card-description">${esc(i.description)}</p><p class="card-meta">${esc(i.condition)} · ${esc(i.location)}</p>${me==="receiver"?button("reserve",i.mode==="rent"?"Calculate rent":"Reserve offer",`data-item-id="${esc(i.id)}" ${n?`data-need-id="${esc(n.id)}"`:""}`):me?badge("Your listing"):signin("receiver","Sign in to reserve")}</div></article>`;
  }
  function explore(){const q=$("search-input").value.trim().toLowerCase(),cat=$("category-filter").value,mode=$("mode-filter").value;
    const items=state.items.filter(i=>i.status==="available"&&(cat==="all"||i.category===cat)&&(mode==="all"||i.mode===mode)&&(i.name+" "+i.description).toLowerCase().includes(q));
    $("items-grid").innerHTML=items.map(i=>card(i)).join("")||empty("No available offers match your filters.");}
  function record(name,sub,status="",actions="",extra=""){return `<article class="activity-card ${extra}">${status?badge(status):""}<h3>${esc(name)}</h3><p>${esc(sub)}</p>${actions?`<div class="actions">${actions}</div>`:""}</article>`;}
  function txCard(t){const seller=state.currentUserId==="seller",i=state.items.find(x=>x.id===t.itemId),attr=`data-transaction-id="${esc(t.id)}"`;
    const detail=[label[t.mode],t.mode==="rent"?t.days+" days × "+money(t.rate)+" = "+money(t.total):terms(i),"Pickup at "+i.location];
    if(t.dueAt)detail.push("Return due "+new Date(t.dueAt).toLocaleDateString());
    const act=t.status==="reserved"?(seller?button("complete","Confirm handover",attr):"")+button("cancel","Cancel reservation",attr,true):seller&&t.status==="on loan"?button("return","Confirm return",attr):"";
    return record(i.name,detail.join(" · "),t.status,act);}
  function panels(){const s=state,me=s.currentUserId,own=s.needs.filter(n=>n.requestedBy===me),mine=s.items.filter(i=>i.ownerId===me),txs=s.transactions.filter(t=>[t.donorId,t.receiverId].includes(me));
    const seller=me==="seller";$("panel-title").textContent=seller?"Seller panel":me?"Receiver panel":"My panel";
    $("panel-intro").textContent=seller?"See what students need, publish an offer, and manage pickups and returns.":me?"Post what you need, review matching offers, and keep track of pickups.":"Choose a temporary account to join the campus exchange.";
    $("panel-actions").innerHTML=me?navButton(seller?"give-view":"needs-view",seller?"＋ List an offer":"＋ Post a need")+navButton(seller?"inbox-view":"explore-view",seller?"Open inbox":"Browse offers",true):signin("seller","Seller sign-in")+signin("receiver","Receiver sign-in");
    const needCard=n=>record(n.name,n.category,n.status,seller&&n.status==="open"?button("offer","List a matching offer",`data-need-id="${esc(n.id)}"`,true):"");
    const open=s.needs.filter(n=>n.status==="open"&&!s.transactions.some(t=>t.needId===n.id&&t.status==="reserved"));
    $("needs-list").innerHTML=own.map(needCard).join("")||empty("Your posted needs will appear here.");
    const matches=own.flatMap(n=>matchesFor(s,n).map(m=>card(m.item,n,m.score)));
    $("matches-list").innerHTML=matches.join("")||empty("No available matches yet. We’ll notify you when an offer fits.");
    $("activity-list").innerHTML=!me?"":(seller?"<h2>Campus requests</h2>"+(open.map(needCard).join("")||empty("New receiver requests will appear here.")):"<h2>Your needs</h2>"+(own.map(needCard).join("")||empty("Your first request starts here.")))+"<h2>Pickups and returns</h2>"+(txs.map(txCard).join("")||empty("Reservations and rental returns will appear here."))+(seller?"<h2>Your offers</h2>"+(mine.map(i=>record(i.name,terms(i)+" · "+i.location,i.status)).join("")||empty("Your offers will appear here.")):"");
    const unread=s.alerts.filter(a=>!a.read).length;$("unread-count").textContent=unread;$("unread-count").hidden=!unread;
    $("inbox-list").innerHTML=s.alerts.map(a=>record(a.message,new Date(a.createdAt).toLocaleString(),a.read?"Read":"New",button("alert",a.view==="give-view"?"View request":a.view==="needs-view"?"View matches":"View exchange",`data-id="${esc(a.id)}"`,true),a.read?"":"alert-new")).join("")||empty("No notifications yet. Matching offers and exchange updates will appear here.");}
  function render(){const s=state;$("account-button").textContent=s.currentUserId?(s.currentUserId==="seller"?"Seller":"Receiver")+" · Sign out":"Sign in";$("total-items").textContent=s.items.length;$("open-needs").textContent=s.openNeedCount??s.needs.filter(n=>n.status==="open").length;$("reused-items").textContent=completed().length;
    $("recent-items-grid").innerHTML=s.items.filter(i=>i.status==="available").slice(0,3).map(i=>card(i)).join("")||empty("New offers will appear here.");explore();panels();impact();}
  const requiredRole=id=>id==="give-view"?"seller":id==="needs-view"?"receiver":null;
  function login(role="receiver",next="activity-view"){loginNext=next;$("login-form").elements.role.value=role;$("login-error").textContent="";$("login-form").elements.code.value="";if(!$("login-dialog").open)$("login-dialog").showModal();}
  function go(next){if(!$(next)?.classList.contains("app-view"))next="home-view";const me=state?.currentUserId,role=requiredRole(next);
    if((role||next==="inbox-view")&&!me){login(role||"receiver",next);return;}
    if(role&&me!==role){toast("This action belongs to the "+role+" panel.");next="activity-view";}
    if(location.hash!=="#"+next)history.pushState(null,"","#"+next);view=next;document.querySelectorAll(".app-view").forEach(v=>v.hidden=v.id!==next);
    document.querySelectorAll("nav [data-view]").forEach(b=>{if(b.dataset.view===next)b.setAttribute("aria-current","page");else b.removeAttribute("aria-current");});$("main").focus({preventScroll:true});window.scrollTo(0,0);}
  function syncPrice(){const f=$("give-form"),mode=f.elements.mode.value;$("price-field").hidden=mode==="free";f.elements.price.disabled=mode==="free";f.elements.price.required=mode!=="free";$("price-label").textContent=mode==="rent"?"Daily rental rate (₹)":"Sale price (₹)";}
  function quote(){if(!quoteItem)return;const f=$("reserve-form"),rent=quoteItem.mode==="rent",days=rent?f.elements.days.valueAsNumber:1;$("quote").textContent=!Number.isInteger(days)||days<1||days>30?"Choose 1 to 30 whole days.":rent?days+" "+(days===1?"day":"days")+" × "+money(quoteItem.price)+" = "+money(quoteItem.price*days):"Total at pickup · "+money(quoteItem.price);}
  function reserve(itemId,needId){quoteItem=state.items.find(i=>i.id===itemId);quoteNeed=needId||null;if(!quoteItem)return;const rent=quoteItem.mode==="rent",f=$("reserve-form");f.elements.days.value=1;f.elements.days.disabled=!rent;f.elements.days.required=rent;$("days-field").hidden=!rent;$("reserve-title").textContent=quoteItem.name;$("reserve-detail").textContent=terms(quoteItem)+" · Pickup at "+quoteItem.location;$("reserve-error").textContent="";quote();$("reserve-dialog").showModal();}
  function offer(nid){const n=state.needs.find(n=>n.id===nid);if(n?.status!=="open"){go("activity-view");toast("This request is no longer open.");return;}go("give-view");$("give-form").elements.name.value=n.name;$("give-form").elements.category.value=n.category;}
  function connected(msg=""){$("connection").textContent=msg;$("connection").hidden=!msg;}
  async function perform(task,onSuccess,onError=toast){if(busy)return;busy=true;epoch++;try{state=await task();connected();render();onSuccess?.();}catch(e){onError(e.message);}finally{busy=false;}}
  async function refresh(first=false){if(polling||busy)return;polling=true;const gen=epoch;
    try{const s=await store.read();if(gen!==epoch)return;connected();const previous=state;if(!previous||s.revision!==previous.revision||s.currentUserId!==previous.currentUserId){state=s;render();if(previous?.currentUserId===s.currentUserId&&s.alerts[0]&&s.alerts[0].id!==previous.alerts[0]?.id)toast(s.alerts[0].message);if(previous?.currentUserId&&!s.currentUserId){$("reserve-dialog").close();go("home-view");toast("Your session expired. Sign in to continue.");}}if(first)go(location.hash.slice(1)||"home-view");}
    catch(e){connected(e.message+" Retrying automatically.");}finally{polling=false;}}
  document.addEventListener("click",e=>{const leaf=e.target.closest("[data-leaf]");if(leaf){const t=state.transactions.find(t=>t.id===leaf.dataset.leaf);if(t)$("leaf-detail").textContent=title(t.itemId)+" · "+userName(t.donorId)+" → "+userName(t.receiverId);return;}
    const b=e.target.closest("button");if(!b)return;const d=b.dataset;if(d.close){$(d.close).close();return;}if(d.view){go(d.view);return;}if(d.login){login(d.login,view==="explore-view"?"explore-view":"activity-view");return;}if(!state||!d.action)return;
    if(d.action==="reserve"){reserve(d.itemId,d.needId);return;}if(d.action==="offer"){offer(d.needId);return;}
    if(d.action==="alert"){const a=state.alerts.find(a=>a.id===d.id);if(a)perform(()=>store.change("read",{id:a.id}),()=>{if(a.view==="give-view"){offer(a.needId);return;}go(a.view);if(a.itemId){const el=[...$("matches-list").children].find(el=>el.dataset.offer===a.itemId);if(el)el.scrollIntoView({block:"center"});else toast("That offer is no longer available for this request.");}});return;}
    if(["cancel","complete","return"].includes(d.action))perform(()=>store.change(d.action,{transactionId:d.transactionId}),()=>toast(({cancel:"Reservation cancelled. The offer is available again.",complete:"Pickup confirmed. The community tree has a new leaf.",return:"Return confirmed. The item is available again."})[d.action]));});
  $("account-button").onclick=()=>{if(!state?.currentUserId){login();return;}perform(()=>store.logout(),()=>{$("give-form").reset();$("need-form").reset();syncPrice();go("home-view");toast("Signed out on this device.");});};
  $("login-form").onsubmit=e=>{e.preventDefault();const p=Object.fromEntries(new FormData(e.target));perform(()=>store.login(p),()=>{$("login-dialog").close();go(requiredRole(loginNext)&&requiredRole(loginNext)!==p.role?"activity-view":loginNext);},msg=>$("login-error").textContent=msg);};
  $("give-form").elements.mode.onchange=syncPrice;syncPrice();
  for(const [id,act] of [["give-form","give"],["need-form","need"]])$(id).onsubmit=e=>{e.preventDefault();const f=e.currentTarget;perform(()=>store.change(act,Object.fromEntries(new FormData(f))),()=>{f.reset();syncPrice();if(act==="give")go("activity-view");toast(act==="give"?"Offer published. Matching receivers have been notified.":"Need posted. Check the matches below.");});};
  $("reserve-form").elements.days.oninput=quote;$("reserve-form").onsubmit=e=>{e.preventDefault();perform(()=>store.change("reserve",{itemId:quoteItem.id,needId:quoteNeed,days:Number(e.target.elements.days.value)}),()=>{$("reserve-dialog").close();go("activity-view");toast("Reserved. Your pickup details are below.");},msg=>$("reserve-error").textContent=msg);};
  $("impact-tree").onkeydown=e=>{const el=e.target.closest("[data-leaf]");if(el&&["Enter"," "].includes(e.key)){e.preventDefault();el.dispatchEvent(new MouseEvent("click",{bubbles:true}));}};
  for(const id of ["mode-filter","category-filter","search-input"])$(id).addEventListener(id==="search-input"?"input":"change",()=>state&&explore());
  window.addEventListener("popstate",()=>go(location.hash.slice(1)));refresh(true);setInterval(refresh,2000);document.addEventListener("visibilitychange",()=>{if(!document.hidden)refresh();});
})();