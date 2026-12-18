import {connect} from './afs.mjs';import fs from 'fs';
const codes=JSON.parse(fs.readFileSync(new URL('./afs_codes.json',import.meta.url),'utf8'));const OUT=process.argv[2]||'survey_new';fs.mkdirSync(OUT,{recursive:true});const lim=+(process.argv[3]||999);
const c=await connect();await c.send('Network.enable');
let n=0;
for(const code of codes){
 if(n>=lim)break;if(fs.existsSync(OUT+'/'+code+'.json'))continue;
 c.ev.length=0;
 await c.E(`(()=>{const x=document.querySelector('.ant-select-clear, [class*=clear]');})()`);
 await c.E(`(()=>{const i=[...document.querySelectorAll('input')].find(x=>/หน่วยเบิกจ่าย|^\\d{10}/.test((x.placeholder||'')+(x.value||'')));i.click();i.focus();i.select&&i.select();return 1})()`);
 await c.sleep(400);await c.send('Input.dispatchKeyEvent',{type:'keyDown',key:'a',modifiers:2});await c.send('Input.dispatchKeyEvent',{type:'keyUp',key:'a',modifiers:2});
 await c.send('Input.insertText',{text:code});await c.sleep(1300);
 const o=await c.E(`(()=>{const o=[...document.querySelectorAll('*')].filter(x=>x.children.length===0&&/^${code} - /.test(x.innerText||''));if(!o.length)return 'no';o[o.length-1].click();return 'ok'})()`);
 if(o!=='ok'){console.log(code,'option?',o);continue}
 await c.sleep(600);
 await c.E(`[...document.querySelectorAll('button')].find(x=>x.innerText.trim()==='ค้นหา').click()`);
 let rq=null;for(let t=0;t<30&&!rq;t++){await c.sleep(500);rq=c.ev.find(m=>m.method==='Network.responseReceived'&&/transaction-v2\?/.test(m.params.response.url)&&m.params.response.url.includes(code))}
 if(!rq){console.log(code,'no response');continue}
 await c.sleep(600);
 const b=await c.send('Network.getResponseBody',{requestId:rq.params.requestId});
 if(!b.result||!b.result.body){console.log(code,'nobody',rq.params.response.status);continue}
 fs.writeFileSync(OUT+'/'+code+'.json',b.result.body);n++;
 console.log(code,rq.params.response.status,b.result.body.length);
 await c.sleep(1500);
}
c.close();
