"use strict";
window.SLFX=(()=>{
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const CATS=window.SecondLife.categories,HERO=["Books","Electronics","Bags","Stationery","Plants"],RM=matchMedia("(prefers-reduced-motion:reduce)").matches;
const CC={Books:"#FF5C7A",Electronics:"#4CC9FF",Bags:"#FFC933",Stationery:"#B79BFF",Clothing:"#FF9E6D",Plants:"#B6F23A",Other:"#7FD6C2"};
const PD={Books:"M12 10h30a6 6 0 016 6v34H18a6 6 0 01-6-6z",Electronics:"M20 8h24a6 6 0 016 6v36a6 6 0 01-6 6H20a6 6 0 01-6-6V14a6 6 0 016-6z",Bags:"M12 28a10 10 0 0110-10h20a10 10 0 0110 10v24a6 6 0 01-6 6H18a6 6 0 01-6-6z",Stationery:"M46 8l10 10-30 30-14 4 4-14z",Clothing:"M20 8l-14 8 6 12 8-4v28h24V24l8 4 6-12-14-8q-6 6-12 6t-12-6z",Plants:"M8 56C8 24 28 8 56 8c0 28-16 48-48 48z",Other:"M8 20L32 8l24 12v26L32 58 8 46z"};
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
let tt;const toast=m=>{const t=$("#toast");t.textContent=m;t.classList.add("on");clearTimeout(tt);tt=setTimeout(()=>t.classList.remove("on"),3800)};
function count(el,to){const from=+el.dataset.v||0;el.dataset.v=to;if(RM||from===to){el.textContent=to;return}const t0=performance.now();(function f(t){const p=Math.min(1,(t-t0)/1100);el.textContent=Math.round(from+(to-from)*(1-Math.pow(1-p,3)));p<1&&requestAnimationFrame(f)})(t0)}
/* FX particles + ambient */
const fx=$("#fx"),fc=fx.getContext("2d"),dpr=Math.min(devicePixelRatio||1,1.5);let W,H,P=[],FX=[];
function fsize(){W=innerWidth;H=innerHeight;fx.width=W*dpr;fx.height=H*dpr;fc.setTransform(dpr,0,0,dpr,0,0);P=Array.from({length:W<700?22:44},(_,k)=>({hx:Math.random()*W,hy:Math.random()*H,x:0,y:0,vx:0,vy:0,r:1+Math.random()*2,leaf:k%4===0,a:Math.random()*6,sp:.15+Math.random()*.3}));P.forEach(p=>{p.x=p.hx;p.y=p.hy})}
fsize();addEventListener("resize",fsize);
const COLS=["#B6F23A","#FF5C7A","#FFC933","#4CC9FF","#9B6BFF","#F4FFF0"];
function burst(x,y,n=22,pw=1){if(RM)return;for(let k=0;k<n&&FX.length<220;k++){const a=Math.random()*6.283,s=(2+Math.random()*6)*pw;FX.push({x,y,vx:Math.cos(a)*s,vy:Math.sin(a)*s-2,l:1,d:.012+Math.random()*.014,c:COLS[k%6],r:2+Math.random()*4,leaf:k%3===0,a})}}
/* reveal, nav, section accent colour */
const io=new IntersectionObserver(es=>es.forEach(x=>{if(x.isIntersecting){x.target.classList.add("in");io.unobserve(x.target)}}),{threshold:.12});
const reveal=()=>$$(".rv:not(.in)").forEach(el=>io.observe(el));
const AC={home:"#B6F23A",story:"#FF7A3D",explore:"#FF5C7A",give:"#FFC933",need:"#4CC9FF",match:"#9B6BFF",activity:"#34F5B5",impact:"#B6F23A"};
const sec=new IntersectionObserver(es=>es.forEach(x=>{if(x.isIntersecting){document.documentElement.style.setProperty("--ac",AC[x.target.id]);$$("#lk a").forEach(a=>a.classList.toggle("on",a.getAttribute("href")==="#"+x.target.id))}}),{rootMargin:"-45% 0px -50% 0px"});
$$("main section[id]").forEach(s=>sec.observe(s));new IntersectionObserver(es=>es.forEach(x=>x.isIntersecting&&x.target.classList.add("in")),{threshold:.3}).observe($(".pl"));
/* headline letters */
let wi=0;const lt=(t)=>t.split("").map(c=>`<span class="l"><i style="--i:${wi++}">${c}</i></span>`).join("");
$("#h1").innerHTML=$("#h1").innerHTML.replace(/<em>(.*?)<\/em>|([^<\s]+)/g,(m,e,w)=>e?`<em class="wd">${lt(e)}</em>`:`<span class="wd">${lt(w)}</span> `);
let LT=[];const lay=()=>{LT=$$(".l").map(e=>{const r=e.getBoundingClientRect();return{e,x:r.left+r.width/2,y:r.top+r.height/2+scrollY}})};
(document.fonts?document.fonts.ready:Promise.resolve()).then(()=>setTimeout(lay,1200));addEventListener("resize",lay);
$("#mqt").textContent=("GIVE ✦ FIND ✦ REUSE ✦ REPEAT ✦ ").repeat(8);
/* pointer + cursor */
const fine=matchMedia("(pointer:fine)").matches&&!RM;let mx=innerWidth/2,my=innerHeight/2,rx=mx,ry=my,dot,ring,lastT=0;
addEventListener("pointermove",e=>{mx=e.clientX;my=e.clientY},{passive:true});
if(fine){const amb=$("#amb");
addEventListener("pointermove",e=>{amb.style.setProperty("--lx",e.clientX+"px");amb.style.setProperty("--ly",e.clientY+"px");const t=e.target;
const mg=t.closest&&t.closest(".mag");$$(".mag").forEach(m=>{if(m!==mg)m.style.transform=""});if(mg){const r=mg.getBoundingClientRect();mg.style.transform=`translate(${(e.clientX-r.left-r.width/2)*.3}px,${(e.clientY-r.top-r.height/2)*.4}px)`}
const n=performance.now();if(e.clientY<$("#home").offsetHeight-scrollY&&n-lastT>40&&FX.length<150){lastT=n;FX.push({x:e.clientX,y:e.clientY,vx:(Math.random()-.5)*2,vy:Math.random()*2,l:1,d:.03,c:COLS[Math.random()*5|0],r:2+Math.random()*3,leaf:Math.random()<.4,a:Math.random()*6})}},{passive:true})}
/* tilt */
const grid=$("#grid");grid.addEventListener("pointermove",e=>{const c=e.target.closest(".card");if(!c||e.pointerType==="touch")return;const r=c.getBoundingClientRect(),px=(e.clientX-r.left)/r.width,py=(e.clientY-r.top)/r.height;c.style.setProperty("--ry",((px-.5)*16).toFixed(1)+"deg");c.style.setProperty("--rx",((.5-py)*16).toFixed(1)+"deg");c.style.setProperty("--mx",px*100+"%");c.style.setProperty("--my",py*100+"%")});
grid.addEventListener("pointerout",e=>{const c=e.target.closest(".card");if(c&&!c.contains(e.relatedTarget)){c.style.setProperty("--rx","0deg");c.style.setProperty("--ry","0deg")}});
/* hero physics: drag, throw, collide, drop into ring */
const hc=$("#hc"),hx=hc.getContext("2d"),HD=Math.min(devicePixelRatio||1,1.5),home=$("#home"),PP={};HERO.forEach(c=>PP[c]=new Path2D(PD[c]));let HW,HH,O=[],hp={x:-999,y:-999,px:0,py:0,o:null},hvis=true;
function hs(){HW=home.clientWidth;HH=home.clientHeight;hc.width=HW*HD;hc.height=HH*HD;hx.setTransform(HD,0,0,HD,0,0);if(!O.length)O=HERO.concat(HERO.slice(0,4)).map((c,k)=>({c,x:80+Math.random()*(HW-160),y:80+Math.random()*(HH-160),vx:(Math.random()-.5)*1.4,vy:(Math.random()-.5)*1.4,r:HW<700?34:50,rot:Math.random()*6,vr:(Math.random()-.5)*.012,ph:Math.random()*6,dp:.1+Math.random()*.4,sc:1,k}))}
hs();addEventListener("resize",hs);new IntersectionObserver(es=>hvis=es[0].isIntersecting).observe(home);
const hpos=e=>{const r=hc.getBoundingClientRect();return[e.clientX-r.left,e.clientY-r.top]};
hc.addEventListener("pointerdown",e=>{const[x,y]=hpos(e);let b=null;O.forEach(o=>{if(Math.hypot(o.x-x,o.y-y)<o.r*1.1)b=o});if(b){hp.o=b;hp.x=x;hp.y=y;hc.setPointerCapture(e.pointerId);e.preventDefault()}});
hc.addEventListener("pointermove",e=>{const[x,y]=hpos(e);hp.x=x;hp.y=y});
const rel=e=>{const o=hp.o;if(!o)return;hp.o=null;const R=Math.min(HW,HH)*.3;if(Math.hypot(o.x-HW/2,o.y-HH/2)<R){const r=hc.getBoundingClientRect();burst(r.left+o.x,r.top+o.y,36,1.2);toast("Passed forward.");o.x=-60;o.y=Math.random()*HH;o.vx=2;o.vy=0}};
hc.addEventListener("pointerup",rel);hc.addEventListener("pointercancel",rel);hc.addEventListener("pointerleave",()=>{if(!hp.o){hp.x=hp.y=-999}});
function hstep(t){const R=Math.min(HW,HH)*.3,cx=HW/2,cy=HH/2;hx.clearRect(0,0,HW,HH);hx.save();hx.translate(cx,cy);hx.rotate(t*.0002);hx.setLineDash([10,16]);hx.lineWidth=3;hx.strokeStyle="#14532D";hx.globalAlpha=hp.o&&Math.hypot(hp.o.x-cx,hp.o.y-cy)<R?1:.5;hx.beginPath();hx.arc(0,0,R,0,6.283);hx.stroke();hx.restore();hx.globalAlpha=1;
O.forEach(o=>{if(o===hp.o){o.vx=(hp.x-o.x)*.3;o.vy=(hp.y-o.y)*.3;o.sc+=(1.25-o.sc)*.2}else{o.sc+=(1-o.sc)*.1;if(!RM){o.vx+=Math.sin(t*.0006+o.ph)*.012;o.vy+=Math.cos(t*.0005+o.ph)*.012;const dx=o.x-hp.x,dy=o.y-hp.y,d=Math.hypot(dx,dy);if(d<o.r+90&&d>0){o.vx+=dx/d*.35;o.vy+=dy/d*.35}const rx=o.x-cx,ry=o.y-cy,rd=Math.hypot(rx,ry);if(rd>0&&Math.abs(rd-R)<30){o.vx+=-ry/rd*.03;o.vy+=rx/rd*.03}o.vx*=.992;o.vy*=.992}}
o.x+=o.vx;o.y+=o.vy;o.rot+=o.vr+o.vx*.004;if(o.x<o.r){o.x=o.r;o.vx=Math.abs(o.vx)}if(o.x>HW-o.r&&o.x>0){o.x=Math.max(o.r,HW-o.r);o.vx=-Math.abs(o.vx)}if(o.y<o.r){o.y=o.r;o.vy=Math.abs(o.vy)}if(o.y>HH-o.r){o.y=HH-o.r;o.vy=-Math.abs(o.vy)}});
for(let i=0;i<O.length;i++)for(let j=i+1;j<O.length;j++){const a=O[i],b=O[j],dx=b.x-a.x,dy=b.y-a.y,d=Math.hypot(dx,dy),m=a.r+b.r;if(d<m&&d>0){const nx=dx/d,ny=dy/d,p=(m-d)/2;a.x-=nx*p;a.y-=ny*p;b.x+=nx*p;b.y+=ny*p;const k=(a.vx-b.vx)*nx+(a.vy-b.vy)*ny;if(k>0){a.vx-=k*nx;a.vy-=k*ny;b.vx+=k*nx;b.vy+=k*ny}}}
O.forEach(o=>{hx.save();hx.translate(o.x,o.y+scrollY*o.dp*.2);hx.rotate(o.rot);const s=o.r/32*o.sc;hx.scale(s,s);hx.translate(-32,-32);hx.shadowColor=CC[o.c];hx.shadowBlur=o===hp.o?50:24;hx.fillStyle=CC[o.c];hx.fill(PP[o.c]);hx.shadowBlur=0;hx.strokeStyle="rgba(7,20,13,.45)";hx.lineWidth=3;hx.lineCap="round";hx.beginPath();if(o.c==="Books"){hx.moveTo(20,20);hx.lineTo(40,20);hx.moveTo(20,28);hx.lineTo(34,28)}else if(o.c==="Electronics"){hx.rect(21,14,22,10);hx.moveTo(24,34);hx.lineTo(24,34);hx.moveTo(32,34);hx.lineTo(32,34);hx.moveTo(40,34);hx.lineTo(40,34);hx.moveTo(24,44);hx.lineTo(40,44)}else if(o.c==="Bags"){hx.rect(22,38,20,10)}else if(o.c==="Stationery"){hx.moveTo(40,14);hx.lineTo(50,24)}else{hx.moveTo(12,52);hx.lineTo(40,24)}hx.stroke();hx.restore()})}
/* story */
const story=$("#story"),flat=matchMedia("(max-width:719px),(prefers-reduced-motion:reduce)"),lerp=(a,b,t)=>a+(b-a)*t,cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),itp=(a,p)=>{const t=p*(a.length-1),i=Math.min(a.length-2,Math.floor(t));return lerp(a[i],a[i+1],t-i)};
const rgb=h=>[1,3,5].map(k=>parseInt(h.substr(k,2),16)),BGC=["#3d4750","#FF7A3D","#6D3BFF","#B6F23A"].map(rgb),ORC=["#6b7680","#FFC933","#FF5C7A","#07140d"].map(rgb);
const mixc=(A,p)=>{const t=p*3,i=Math.min(2,Math.floor(t)),f=t-i;return A[i].map((v,k)=>Math.round(lerp(v,A[i+1][k],f)))};
let ps=0,first=true,chap=0;
function storyTick(){if(flat.matches)return;const r=story.getBoundingClientRect(),tot=story.offsetHeight-innerHeight;if(r.top>innerHeight||r.bottom<0)return;const p=cl(-r.top/tot);ps+=(p-ps)*(first?1:.1);first=false;const bg=mixc(BGC,ps),lum=(bg[0]*299+bg[1]*587+bg[2]*114)/1000,pin=$("#pin");
pin.style.background=`rgb(${bg})`;pin.style.color=lum>150?"#07140d":"#F4FFF0";$("#track").style.transform=`translate3d(${-ps*75}%,0,0)`;const t=ps*3;$$(".pan").forEach((el,k)=>el.style.opacity=cl(1.2-Math.abs(t-k)*1.1,.1,1));
const vh=innerHeight/100,y=itp([68,42,50,46],ps)*vh+Math.sin(ps*30)*8,sc=itp([.75,1,1.15,1.3],ps),rt=itp([-15,-8,360,720],ps),o=mixc(ORC,ps);
$("#orb").style.transform=`translate3d(0,${y-200}px,0) scale(${sc}) rotate(${itp([0,-12,10,0],ps)}deg)`;$("#ob").setAttribute("fill",`rgb(${o})`);$("#bk").setAttribute("opacity",cl(1-(ps-.62)*6));$("#bk").setAttribute("transform",`translate(-60 -60) scale(2) rotate(${rt/8} 32 32)`);$("#lfg").setAttribute("opacity",cl((ps-.66)*6));$("#lfg").setAttribute("transform",`translate(-58 -58) scale(${1.8*cl((ps-.6)*3,.2,1)})`);
$("#box").setAttribute("opacity",itp([0,1,.2,0],ps));$("#orbit").setAttribute("opacity",itp([0,0,1,.4],ps));$("#orbit").setAttribute("transform",`rotate(${ps*700})`);$("#pbar").style.width=ps*100+"%";const c=Math.round(ps*3);$$("#prog span").forEach((s,k)=>s.classList.toggle("on",k===c));
if(c!==chap){chap=c;const b=$("#orb").getBoundingClientRect();burst(b.left+b.width/2,b.top+b.height/2,34,1.2)}}
/* main loop */
let sy=0,mqx=0,lastS=scrollY;
function tick(t){if(!document.hidden){rx+=(mx-rx)*.17;ry+=(my-ry)*.17;
const v=scrollY-lastS;lastS=scrollY;mqx-=.6+v*.5;if(mqx<-1200)mqx=0;$("#mqt").style.transform=`translateX(${mqx}px) skewX(${cl(-v*.4,-14,14)}deg)`;
if(hvis){hstep(t);if(fine&&LT.length){const sy=scrollY;LT.forEach(l=>{const dx=mx-l.x,dy=my-(l.y-sy),d=Math.hypot(dx,dy),k=cl(1-d/170);l.e.style.transform=k>.02?`translate(${-dx*k*.22}px,${-dy*k*.22-k*14}px) rotate(${dx*k*.05}deg) scale(${1+k*.35})`:"";l.e.classList.toggle("hot",k>.45)})}}
storyTick();
if(!RM){fc.clearRect(0,0,W,H);fc.fillStyle="rgba(20,83,45,.22)";P.forEach(p=>{p.a+=.004;p.hy-=p.sp*.25;if(p.hy<-10){p.hy=H+10;p.hx=Math.random()*W}const dx=p.x-mx,dy=p.y-my,d=Math.hypot(dx,dy);if(d<140&&d>0){const f=(140-d)/140*1.8;p.vx+=dx/d*f;p.vy+=dy/d*f}p.vx+=(p.hx-p.x)*.02;p.vy+=(p.hy-p.y)*.02;p.vx*=.88;p.vy*=.88;p.x+=p.vx;p.y+=p.vy;if(p.leaf){fc.save();fc.translate(p.x,p.y);fc.rotate(p.a*2);fc.beginPath();fc.ellipse(0,0,7,3,0,0,6.3);fc.fill();fc.restore()}else{fc.beginPath();fc.arc(p.x,p.y,p.r,0,6.3);fc.fill()}});
FX=FX.filter(p=>p.l>0);FX.forEach(p=>{p.x+=p.vx;p.y+=p.vy;p.vy+=.12;p.vx*=.98;p.l-=p.d;fc.globalAlpha=Math.max(0,p.l);fc.fillStyle=p.c;if(p.leaf){fc.save();fc.translate(p.x,p.y);fc.rotate(p.a+p.l*6);fc.beginPath();fc.ellipse(0,0,p.r*1.8,p.r*.8,0,0,6.3);fc.fill();fc.restore()}else{fc.beginPath();fc.arc(p.x,p.y,p.r,0,6.3);fc.fill()}});fc.globalAlpha=1}}
requestAnimationFrame(tick)}
requestAnimationFrame(tick);
return{$,$$,esc,CATS,CC,PD,RM,burst,toast,count,reveal};
})();
