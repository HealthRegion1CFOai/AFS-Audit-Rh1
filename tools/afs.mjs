export async function connect(port=9230){
 const tabs=await (await fetch(`http://127.0.0.1:${port}/json`)).json();
 const t=tabs.find(t=>t.type==='page'&&/finance-afs/.test(t.url))||tabs.find(t=>t.type==='page');
 const ws=new WebSocket(t.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);
 let id=0;const pend={},ev=[];ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id&&pend[m.id]){pend[m.id](m);delete pend[m.id]}else ev.push(m)};
 const send=(method,params={})=>new Promise(r=>{const i=++id;pend[i]=r;ws.send(JSON.stringify({id:i,method,params}))});
 const E=async x=>{const r=await send('Runtime.evaluate',{expression:x,awaitPromise:true,returnByValue:true});return r.result.result?.value??r.result.exceptionDetails?.text};
 const sleep=ms=>new Promise(r=>setTimeout(r,ms));
 return {send,E,sleep,ev,close:()=>ws.close()};
}
