"use strict";
// The server owns accounts, matching, exchange transitions, and monetary totals.
window.SecondLife = (() => {
  async function request(path,payload) {
    const opts={credentials:"same-origin",cache:"no-store"};
    if (payload) Object.assign(opts,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
    let r;
    try {r=await fetch("/api/"+path,{...opts,signal:AbortSignal.timeout(8000)});}
    catch {throw Error("Cannot reach the demo host. Check your Wi-Fi and try again.");}
    if (!(r.headers.get("Content-Type")||"").includes("application/json")) throw Error("Open the shared SecondLife server. A static file preview cannot connect the two accounts.");
    const data=await r.json(); if(!r.ok)throw Error(data.error||"The request could not be completed."); return data;
  }
  return {read:()=>request("state"),change:(action,p)=>request("action",{...p,action}),login:p=>request("login",p),logout:()=>request("logout",{})};
})();