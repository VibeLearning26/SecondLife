"use strict";
(() => {
const {$,$$,esc,CATS,CC,PD,RM,burst,toast,count,reveal}=window.SLFX, store=window.SecondLife;
let state=null,filter="All",query="",pick=null,matchOn=false,rendered=[];
const ico=c=>`<svg viewBox="0 0 64 64" aria-hidden="true"><path d="${PD[c]||PD.Other}"/></svg>`;
const uname=id=>(state.users.find(u=>u.id===id)||{}).name||"Unknown";
const completed=()=>state.transactions.filter(t=>t.status==="completed").sort((a,b)=>a.completedAt.localeCompare(b.completedAt));
const liveTx=itemId=>state.transactions.find(t=>t.itemId===itemId&&(t.status==="reserved"||t.status==="completed"));
const needReserved=id=>state.transactions.some(t=>t.needId===id&&t.status==="reserved");
const date=s=>new Date(s).toLocaleDateString(undefined,{month:"short",day:"numeric"});
function stTxt(i){const t=liveTx(i.id);return i.status==="available"?"Available":i.status==="reserved"&&t?"Reserved for "+uname(t.receiverId):t?"Passed forward to "+uname(t.receiverId):i.status}
const B=(act,label,attrs,cls="")=>`<button class="rq ${cls}" data-act="${act}" ${attrs} type="button">${label}</button>`;
function btn(i,needId){const me=state.currentUserId,t=liveTx(i.id);
 if(i.status==="available")return i.ownerId===me?'<button class="rq dim" type="button">Your item</button>':B("reserve",'Request <b>→</b>',`data-item="${esc(i.id)}"${needId?` data-need="${esc(needId)}"`:""}`);
 if(i.status==="reserved"&&t){if(t.donorId===me)return B("complete",'Confirm handover <b>→</b>',`data-tx="${esc(t.id)}"`)+" "+B("cancel","Cancel",`data-tx="${esc(t.id)}"`,"sec");if(t.receiverId===me)return B("cancel","Cancel reservation",`data-tx="${esc(t.id)}"`,"sec");return'<button class="rq dim" type="button">Reserved</button>'}
 return'<button class="rq dim" type="button">Passed forward</button>'}
function renderChips(){$("#chips").innerHTML=["All",...CATS].map(c=>`<button class="chip${c===filter?" on":""}" style="--c:${CC[c]||"var(--ac)"}" data-f="${c}" type="button" aria-pressed="${c===filter}">${c}</button>`).join("")}
function renderGrid(){const q=query.toLowerCase(),L=state.items.filter(i=>(filter==="All"||i.category===filter)&&(i.name+" "+i.description).toLowerCase().includes(q));
 $("#grid").innerHTML=L.length?L.map((i,k)=>`<article class="card rv" style="--c:${CC[i.category]};--d:${k%6}"><div class="sh"></div><div class="art">${ico(i.category)}</div><span class="tag">${esc(i.category)} · ${esc(i.condition)}</span><h3>${esc(i.name)}</h3><p>${esc(i.description)}</p><small>${esc(i.location)} · Shared by ${esc(uname(i.ownerId))} · ${esc(stTxt(i))}</small>${btn(i)}</article>`).join(""):'<p class="lead">Nothing matches. Be the first to give.</p>';reveal()}
function renderSelects(){const me=state.currentUserId,sel=$("#userSelect");
 sel.innerHTML=state.users.map(u=>`<option value="${esc(u.id)}"${u.id===me?" selected":""}>${esc(u.name)}</option>`).join("");
 const o=CATS.map(c=>`<option>${c}</option>`).join("");for(const id of["#gCat","#nCat"]){const e=$(id),v=e.value;e.innerHTML=o;if(CATS.includes(v))e.value=v}
 const mine=state.needs.filter(n=>n.requestedBy===me&&n.status==="open");if(!mine.find(n=>n.id===pick))pick=mine[0]?mine[0].id:null;
 $("#needPick").innerHTML=mine.length?mine.map(n=>`<option value="${esc(n.id)}"${n.id===pick?" selected":""}>${esc(n.name)}</option>`).join(""):'<option value="">Post a need first</option>'}
function renderMatch(anim){const out=$("#matchOut"),n=state.needs.find(x=>x.id===pick&&x.status==="open");if(!n||!matchOn){out.innerHTML="";return}
 const tx=state.transactions.find(t=>t.needId===n.id&&t.status==="reserved");
 if(tx){const it=state.items.find(i=>i.id===tx.itemId);out.innerHTML=`<p class="lead" style="margin-top:30px">You reserved “${esc(it?it.name:"an item")}” for this need. ${esc(uname(tx.donorId))} confirms the handover in <a href="#activity">My activity</a>.</p>`;return}
 const m=window.findMatches(n,state.items).slice(0,3);
 if(!m.length){out.innerHTML='<p class="lead" style="margin-top:30px">No match yet for “'+esc(n.name)+'”. New items are checked the moment they’re given.</p>';return}
 out.innerHTML=`<div class="mrow ${anim?"":"still"}" id="mrow"><div class="chipN" id="mneed"><small>Your need</small><div class="serif" style="font-size:24px;font-weight:800;margin-top:4px">${esc(n.name)}</div></div><div><p class="found">Your missing piece has been found.</p>${m.map((x,k)=>{const r=26,c=2*Math.PI*r,col=CC[x.item.category];return`<div class="mc${x.score>=70?" strong":""}" style="--i:${k};--c:${col}" data-mc><div class="sc"><svg width="64" height="64" aria-hidden="true"><circle cx="32" cy="32" r="${r}" fill="none" stroke="rgba(16,36,26,.12)" stroke-width="6"/><circle cx="32" cy="32" r="${r}" fill="none" stroke="${col}" stroke-width="6" stroke-linecap="round" stroke-dasharray="${c}" stroke-dashoffset="${c}" data-ring="${c*(1-x.score/100)}" style="transition:stroke-dashoffset 1.4s ${1+k*.35}s"/></svg><b>${x.score}%</b></div><div><span class="tag">${esc(x.item.category)}</span><div class="serif" style="font-size:21px;font-weight:800">${esc(x.item.name)}</div><small style="opacity:.6">${esc(x.item.location)} · Shared by ${esc(uname(x.item.ownerId))}</small></div>${btn(x.item,n.id).replace('class="rq ','class="rq acc ')}</div>`}).join("")}</div><svg class="lines" id="lines" aria-hidden="true"></svg></div>`;
 requestAnimationFrame(()=>{$$("[data-ring]",out).forEach(c=>c.style.strokeDashoffset=c.dataset.ring);lines();if(anim)setTimeout(()=>{const b=$(".found");if(b){const r=b.getBoundingClientRect();burst(r.left+60,r.top+20,26)}},1100)})}
function lines(){const row=$("#mrow"),nd=$("#mneed");if(!row||!nd)return;const R=row.getBoundingClientRect(),a=nd.getBoundingClientRect(),v=innerWidth<=820;let h="";
 $$("[data-mc]",row).forEach((c,k)=>{const b=c.getBoundingClientRect(),x1=(v?a.left+a.width/2:a.right)-R.left,y1=(v?a.bottom:a.top+a.height/2)-R.top,x2=(v?b.left+b.width/2:b.left)-R.left,y2=(v?b.top:b.top+b.height/2)-R.top,d=v?`M${x1} ${y1}C${x1} ${(y1+y2)/2} ${x2} ${(y1+y2)/2} ${x2} ${y2}`:`M${x1} ${y1}C${(x1+x2)/2} ${y1} ${(x1+x2)/2} ${y2} ${x2} ${y2}`;h+=`<path d="${d}" style="--i:${k};--l:${Math.hypot(x2-x1,y2-y1)*1.3}"/>`});$("#lines").innerHTML=h}
function renderAct(){const me=state.currentUserId;$("#actH").textContent=uname(me)+"’s activity.";
 const none='<p class="lead">Nothing yet.</p>',row=(t,s,b)=>`<div class="row"><div><b>${esc(t)}</b><br><small style="opacity:.6">${esc(s)}</small></div>${b||""}</div>`;
 const gave=state.items.filter(i=>i.ownerId===me).map(i=>row(i.name,stTxt(i)+" · "+i.location,i.status==="reserved"?btn(i):""));
 const got=state.transactions.filter(t=>t.receiverId===me&&t.status!=="cancelled").map(t=>{const i=state.items.find(x=>x.id===t.itemId);return i?row(i.name,stTxt(i)+" · "+i.location,t.status==="reserved"?B("cancel","Cancel","data-tx=\""+esc(t.id)+"\"","sec"):""):""});
 const needs=state.needs.filter(n=>n.requestedBy===me&&n.status!=="withdrawn").map(n=>row(n.name,n.status==="open"?(needReserved(n.id)?"Reserved, awaiting handover":window.findMatches(n,state.items).length+" possible matches"):"Fulfilled",n.status==="open"&&!needReserved(n.id)?B("withdraw","Withdraw",`data-need="${esc(n.id)}"`):""));
 $("#acts").innerHTML=`<div><h3>Items you gave</h3>${gave.join("")||none}</div><div><h3>Items you requested</h3>${got.join("")||none}</div><div><h3>Your needs</h3>${needs.join("")||none}</div>`}
/* tree */
let sd=7;const rnd=()=>(sd=(sd*16807)%2147483647)/2147483647,SL=[],BK=["#4a2f1d","#5b3a24","#6b4429","#7a5030","#8a5f3b","#9a6f48","#a98058"],LG=["#2d6a4f","#40916c","#52b788","#74c69d","#95d5b2","#6abf40","#8fd14f"];
function buildTree(){let h="";for(let k=0;k<50;k++){const x=60+rnd()*280,g=6+rnd()*13;h+=`<path d="M${x} 397q${(rnd()-.5)*5} ${-g/2} ${(rnd()-.5)*9} ${-g}" stroke="${k%3?"#2f9e44":"#74c69d"}" stroke-width="1.6" fill="none" stroke-linecap="round"/>`}
 h+='<path d="M174 398Q192 384 195 350L205 350Q208 384 228 398Z" fill="#4a2f1d"/>';
 (function br(x,y,a,len,w,d){const x2=x+Math.cos(a)*len,y2=y+Math.sin(a)*len,cx=(x+x2)/2+(rnd()-.5)*len*.3,cy=(y+y2)/2+(rnd()-.5)*len*.15;
  h+=`<path d="M${x} ${y}Q${cx} ${cy} ${x2} ${y2}" stroke="${BK[d]}" stroke-width="${w}" stroke-linecap="round" fill="none"/>`;
  if(d<2)h+=`<path d="M${x-w*.2} ${y}Q${cx-w*.2} ${cy} ${x2-w*.15} ${y2}" stroke="#c9a077" stroke-opacity=".35" stroke-width="${w*.22}" stroke-linecap="round" fill="none"/>`;
  if(d>=3)for(const t of d>=5?[.4,.8,1]:[.6,1])SL.push({x:(1-t)*(1-t)*x+2*(1-t)*t*cx+t*t*x2,y:(1-t)*(1-t)*y+2*(1-t)*t*cy+t*t*y2,r:Math.round(a*57.3+(rnd()-.5)*160),s:+(.8+rnd()*.55).toFixed(2),c:LG[rnd()*LG.length|0]});
  if(d===6)h+=`<circle cx="${x2}" cy="${y2}" r="2" fill="#95d5b2" opacity=".7"/>`;
  if(d<6){const k=d<2&&rnd()<.5?3:2;for(let j=0;j<k;j++){const off=k===3?(j-1)*.6:(j?1:-1)*(.3+rnd()*.4);br(x2,y2,a+off+(rnd()-.5)*.15,len*(.74+rnd()*.06),w*.68,d+1)}}})(200,396,-Math.PI/2,82,19,0);
 for(let i=SL.length-1;i>0;i--){const j=rnd()*(i+1)|0;[SL[i],SL[j]]=[SL[j],SL[i]]}SL.length=Math.min(SL.length,240);$("#branches").innerHTML=h}
function renderTree(grow){const ts=completed().slice(-SL.length),ids=ts.map(t=>t.id),g=$("#canopy"),NS="http://www.w3.org/2000/svg";
 if(rendered.some((id,k)=>id!==ids[k])){g.innerHTML="";rendered=[]}
 for(let k=rendered.length;k<ids.length;k++){const s=SL[k],t=ts[k],q=document.createElementNS(NS,"g"),p=document.createElementNS(NS,"path"),dl=grow?0:k*.03,label=`${(state.items.find(i=>i.id===t.itemId)||{}).name||"Item"}, from ${uname(t.donorId)} to ${uname(t.receiverId)}`;
  q.setAttribute("transform",`translate(${s.x} ${s.y}) rotate(${s.r}) scale(${s.s})`);q.setAttribute("class","tree-leaf");q.setAttribute("tabindex","0");q.setAttribute("role","button");q.setAttribute("aria-label",label);q.dataset.leaf=t.id;
  const c=document.createElementNS(NS,"circle");c.setAttribute("cx","12");c.setAttribute("r","14");c.setAttribute("fill","transparent");
  p.setAttribute("d","M0 0C5-9 17-8 24 0C17 8 5 9 0 0Z");p.setAttribute("fill",s.c);p.setAttribute("class","lf");p.style.animationDelay=`${dl}s,${dl+1.5+(k%7)*.3}s`;q.append(c,p);g.appendChild(q);
  if(grow)setTimeout(()=>{const b=p.getBoundingClientRect();burst(b.left+b.width/2,b.top+b.height/2,40,1.3)},400)}
 rendered=ids}
function renderStats(){const done=completed().length;count($("#cHand"),done);count($("#cAvail"),state.items.filter(i=>i.status==="available").length);count($("#cNeed"),state.needs.filter(n=>n.status==="open").length);count($("#cKg"),Math.round(done*1.4))}
function renderJourneys(){$("#journeys").innerHTML=completed().slice().reverse().slice(0,30).map(t=>{const i=state.items.find(x=>x.id===t.itemId);return i?`<div class="jc"><b>${esc(i.name)}</b><span>${esc(uname(t.donorId))} → ${esc(uname(t.receiverId))} · Listed ${esc(date(i.createdAt))} → Reserved ${esc(date(t.createdAt))} → Reused ${esc(date(t.completedAt))}</span></div>`:""}).join("")||'<p class="lead">Completed handovers will appear here.</p>'}
function renderAll(){renderChips();renderSelects();renderGrid();renderAct();renderMatch(false);renderStats();renderJourneys()}
const refresh=()=>{renderAll();renderTree(false)};
async function mutate(action,p,ok,after){try{state=await store.change(state.currentUserId,action,p);refresh();if(after)after();if(ok)toast(ok)}catch(e){try{state=store.read();refresh()}catch{}toast(e.message||"Something went wrong.")}}
const growTo=()=>{$("#impact").scrollIntoView({behavior:RM?"auto":"smooth"});setTimeout(()=>renderTree(true),RM?0:700)};
document.addEventListener("click",e=>{
 const leaf=e.target.closest("[data-leaf]");if(leaf&&state){showLeaf(leaf);return}
 const b=e.target.closest("[data-act]");
 if(b&&state){burst(e.clientX,e.clientY,18);const a=b.dataset.act,tx=state.transactions.find(t=>t.id===b.dataset.tx);
  if(a==="reserve")mutate("reserve",{itemId:b.dataset.item,needId:b.dataset.need||null},"Reserved. The donor confirms the handover in My activity.",()=>{if(b.dataset.need)renderMatch(false)});
  else if(a==="complete")mutate("complete",{transactionId:b.dataset.tx},"One small act. Another new beginning."+(tx&&tx.needId?" A need was fulfilled.":""),growTo);
  else if(a==="cancel")mutate("cancel",{transactionId:b.dataset.tx},"Reservation cancelled. The item is available again.");
  else if(a==="withdraw")mutate("withdraw",{needId:b.dataset.need},"Need withdrawn.");
  return}
 const c=e.target.closest("[data-f]");if(c){filter=c.dataset.f;renderChips();renderGrid()}else if(e.target.closest(".btn,.chip"))burst(e.clientX,e.clientY,12)});
function showLeaf(el){const t=state.transactions.find(t=>t.id===el.dataset.leaf),i=t&&state.items.find(x=>x.id===t.itemId);if(i)$("#leafDetail").textContent=`${i.name}: ${uname(t.donorId)} gave this to ${uname(t.receiverId)} on ${date(t.completedAt)}.`}
$("#tree").addEventListener("keydown",e=>{const l=e.target.closest("[data-leaf]");if(l&&(e.key==="Enter"||e.key===" ")){e.preventDefault();showLeaf(l)}});
$("#userSelect").addEventListener("change",e=>{matchOn=false;mutate("switch",{user:e.target.value},"Switched profile.")});
$("#needPick").addEventListener("change",e=>{pick=e.target.value;matchOn=false;renderMatch(false)});
$("#findMatch").addEventListener("click",()=>{if(!state)return;if(!pick){toast("Post a need first");return}matchOn=true;renderMatch(true)});
$("#q").addEventListener("input",e=>{query=e.target.value.trim();if(state)renderGrid()});
function form(id,action,ok,after){$(id).addEventListener("submit",async e=>{e.preventDefault();const f=e.currentTarget,sb=f.querySelector("button[type=submit]");if(!state||sb.disabled)return;sb.disabled=true;
 await mutate(action,Object.fromEntries(new FormData(f)),ok,()=>{f.reset();after()});sb.disabled=false})}
form("#giveForm","give","Listed. Someone out there needs this.",()=>{query="";$("#q").value="";filter="All";renderChips();renderGrid();$("#explore").scrollIntoView({behavior:RM?"auto":"smooth"})});
form("#needForm","need","Need posted. Checking available items.",()=>{pick=state.needs[0].id;matchOn=true;renderSelects();renderMatch(true);$("#match").scrollIntoView({behavior:RM?"auto":"smooth"})});
addEventListener("resize",lines);
addEventListener("storage",e=>{if(e.key===store.key||e.key===null)load()});
function load(){try{state=store.read();refresh()}catch(e){state=null;$$("form button,[data-act],#userSelect,#findMatch").forEach(b=>b.disabled=true);toast(e.message)}}
buildTree();load();reveal();
})();
