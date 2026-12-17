// ตารางผลตรวจ (เหมือนชีตกองคลัง เฉพาะเขต 1) — ใช้ร่วม index.html (สาธารณะ) และ admin.html (หลังบ้าน)
const API='https://afs-audit-rh1.pitaknan.workers.dev';
const AFS='https://finance-afs.moph.go.th/report/financial-audit-summary';
const AFSZ='https://finance-afs.moph.go.th/account/account-transaction-health-zone';
const AFSD='https://finance-afs.moph.go.th/account/finance-report-submission-admin';
function afsHelp(code,unit,acc,accName){return `<div class="mut" style="margin-top:8px"><b>ดูข้อมูลล่าสุดใน AFS</b> — AFS เปิดตรงไปหน่วยไม่ได้ (หน่วยเลือกผ่านตัวกรอง) ให้เปิดหน้าด้านล่าง (สลับกลุ่มผู้ใช้เป็น "สำนักงานเขต (ผู้ตรวจสอบ)") แล้วเลือก: <b>รอบบัญชี 2569</b> · <b>หน่วยเบิกจ่าย/ศูนย์ต้นทุน ${esc(code)} ${esc(unit||'')}</b> · <b>ค้นหา ${esc(acc)}</b>${accName?' ('+esc(accName)+')':''}</div><div class="row"><a class="btn" href="${AFSZ}" target="_blank" rel="noopener">① ตรวจสอบบันทึกรายงานการเงิน (ยอด NGF/รายละเอียดประกอบ/ไฟล์แนบ)</a><a class="btn" href="${AFSD}" target="_blank" rel="noopener">② เอกสารเซ็นรับรองที่หน่วยส่ง</a><a class="btn" href="${AFS}" target="_blank" rel="noopener">③ รายงานสรุปรายละเอียดประกอบ</a><button class="btn" data-copy="${esc(code)}">คัดลอกรหัสหน่วย ${esc(code)}</button><button class="btn" data-copy="${esc(acc)}">คัดลอกรหัสบัญชี ${esc(acc)}</button></div>`}
const $=s=>document.querySelector(s),esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const PRI=['1101020501','1102010101','1102010102','1102010108','1102050101','1102050102'];
const ADMIN=document.body.dataset.admin==='1';
let SH=null,PUB=[],DB=null,ANS={},TOK=sessionStorage.getItem('afs_tok')||'',showAll=false;
const cls=v=>!v?'':v==='ถูกต้องครบถ้วน'?'s-ok':v==='ไม่มีรายการบัญชี'?'s-no':v.startsWith('อื่น')?'s-ot':'s-bad';
const key=(r)=>r.cc||r.disb;
async function api(p,o={}){const r=await fetch(API+p,{...o,headers:{'content-type':'application/json',...(TOK?{authorization:'Bearer '+TOK}:{}),...(o.headers||{})}});const j=await r.json().catch(()=>({}));if(!r.ok)throw Object.assign(new Error(j.error||r.status),{status:r.status});return j}
async function init(){
 SH=await (await fetch('sheet.json?'+Date.now())).json();
 try{PUB=(await api('/public')).items}catch(e){PUB=[]}
 if(ADMIN){ if(TOK){try{await loadAdmin()}catch(e){TOK='';sessionStorage.removeItem('afs_tok');lockUI()}} else lockUI() } else build();
}
function lockUI(){$('#lock').style.display='';$('#main').style.display='none'}
async function loadAdmin(){DB=await api('/doubts');ANS=await api('/answers');$('#lock').style.display='none';$('#main').style.display='';build()}
async function login(){$('#err').textContent='กำลังตรวจสอบ…';try{const j=await api('/login',{method:'POST',body:JSON.stringify({pw:$('#pw').value})});TOK=j.token;sessionStorage.setItem('afs_tok',TOK);$('#pw').value='';$('#err').textContent='';await loadAdmin()}catch(e){$('#err').textContent=e.message=='429'?'ลองผิดหลายครั้ง กรุณารอ 15 นาที':e.message}}
function chkFor(r,code){return DB&&DB.checks?DB.checks[key(r)+'|'+code]:null}
function doubtsFor(r,code){if(!DB)return[];return DB.items.filter(x=>x.code===key(r)&&x.acc===code)}
function build(){
 const provs=[...new Set(SH.rows.map(r=>r.prov))],types=[...new Set(SH.rows.map(r=>r.type))],chks=[...new Set(SH.rows.map(r=>r.chk))];
 const o=(a,l)=>`<select id="f${l[0]}"><option value="">${l[1]}</option>${a.map(v=>`<option>${esc(v)}</option>`).join('')}</select>`;
 $('#bar').innerHTML=`<input id="fq" placeholder="ค้นหาชื่อหน่วย/รหัส" style="flex:1;min-width:160px">${o(provs,['p','ทุกจังหวัด'])}${o(types,['t','ทุกประเภท'])}${o(chks,['c','ทุกผู้ตรวจ'])}<select id="fs"><option value="">ทุกสถานะ</option><option value="done">ผ่านแล้ว (มี ถูกต้อง)</option><option value="fix">มีข้อแก้ไข</option>${ADMIN?'<option value="dbt">มีข้อสงสัย</option><option value="dbtopen">ข้อสงสัยที่ยังไม่ตอบ</option>':'<option value="pub">มีรายการแจ้งแก้ไข</option>'}</select><button class="btn" id="fall">แสดงทุกบัญชี (21)</button>${ADMIN?'<button class="btn" id="fprog">📊 ความคืบหน้าการตรวจ</button>':''}`;
 ['fq','fp','ft','fc','fs'].forEach(i=>$('#'+i).oninput=render);$('#fall').onclick=()=>{showAll=!showAll;$('#fall').classList.toggle('on',showAll);$('#fall').textContent=showAll?'แสดงเฉพาะ 6 บัญชีหลัก':'แสดงทุกบัญชี (21)';render()};
 if(ADMIN){$('#fprog').onclick=()=>{const p=$('#prog');p.style.display=p.style.display==='none'?'':'none';if(p.style.display==='')progress()}}
 render();
}
function pubFor(r,code){return PUB.filter(x=>x.code===key(r)&&x.acc===code)}
function render(){
 const q=$('#fq').value.trim(),p=$('#fp').value,t=$('#ft').value,c=$('#fc').value,s=$('#fs').value;
 const cols=SH.cols.filter(a=>showAll||PRI.includes(a.code));
 const rows=SH.rows.filter(r=>(!q||(r.name+r.cc+r.disb).includes(q))&&(!p||r.prov===p)&&(!t||r.type===t)&&(!c||r.chk===c)&&(!s||(s==='done'&&r.ok>0)||(s==='fix'&&r.fx>0)||(s==='pub'&&cols.some(a=>pubFor(r,a.code).length))||(s==='dbt'&&cols.some(a=>doubtsFor(r,a.code).length))||(s==='dbtopen'&&cols.some(a=>doubtsFor(r,a.code).some(d=>!(ANS[d.id]||{}).a)))));
 const tot={u:rows.length,ok:rows.reduce((a,r)=>a+r.ok,0),fx:rows.reduce((a,r)=>a+r.fx,0),no:rows.reduce((a,r)=>a+r.no,0)};
 let extra=ADMIN&&DB?`<div>ช่องที่ AI ตรวจแล้ว<b>${Object.values(DB.checks||{}).filter(c=>c.r==='ผ่าน'||c.r==='ผ่านมีข้อสังเกต').length+new Set(DB.items.map(x=>x.code+x.acc)).size}</b></div><div>ข้อสงสัย<b>${DB.items.length}</b></div><div>ตอบแล้ว<b>${DB.items.filter(d=>(ANS[d.id]||{}).a).length}</b></div>`:`<div>รายการแจ้งแก้ไข<b>${PUB.length}</b></div>`;
 $('#stats').innerHTML=`<div>หน่วยที่แสดง<b>${tot.u}</b></div><div>ถูกต้องครบถ้วน<b>${tot.ok}</b></div><div>มีข้อแก้ไข<b>${tot.fx}</b></div><div>ไม่มีรายการบัญชี<b>${tot.no}</b></div>${extra}<div style="flex:1;min-width:230px" class="legend"><span class="s-ok">ถูกต้องครบถ้วน</span><span class="s-no">ไม่มีรายการบัญชี</span><span class="s-bad">ข้อแก้ไข</span><span class="s-ot">อื่น ๆ</span>${ADMIN?'<span style="outline:2px solid #f1b400">ข้อสงสัย</span><span style="outline:2px solid #1E8449">ตอบแล้ว</span><span style="background:#1E8449;color:#fff">✓ AI ตรวจแล้ว ไม่พบประเด็น</span>':'<span style="outline:2px solid #d35400">แจ้งแก้ไขโดยเขต</span>'}<div style="margin-top:4px">ข้อมูลจากชีตกองคลัง อ่าน ${esc(SH.read)} · ว่าง = ยังไม่ได้ตรวจ</div></div>`;
 $('#tbl').innerHTML=`<thead><tr><th>จังหวัด</th><th>หน่วยเบิกจ่าย</th><th>ศูนย์ต้นทุน</th><th class="nm">ชื่อหน่วยงาน</th><th>ประเภท</th><th>ผู้ตรวจ</th><th>ผ่านรวม</th><th>แก้ไข</th><th>ไม่มีรายการบัญชี</th><th>คงตรวจ</th>${cols.map(a=>`<th>${a.code}<br><span class="mut">${esc(a.name)}</span></th>`).join('')}</tr></thead><tbody>${rows.map(r=>{
  const ss=r.type==='สสจ'||r.type==='สนข'||r.type==='รพศ'||r.type==='รพท';
  return `<tr class="${r.cc?'':'ss'}"><td>${esc(r.prov)}</td><td>${r.disb}</td><td>${r.cc}</td><td class="nm">${esc(r.name)}</td><td>${esc(r.type)}</td><td>${esc(r.chk)}</td><td class="num">${r.ok}</td><td class="num">${r.fx}</td><td class="num">${r.no}</td><td class="num">${r.todo}</td>${cols.map(a=>{
   const v=r.v[a.code]||'',d=doubtsFor(r,a.code),pb=pubFor(r,a.code);
   const done=d.length&&d.every(x=>(ANS[x.id]||{}).a);
   let k=cls(v),extra='';
   const ck=ADMIN&&!d.length?chkFor(r,a.code):null;
   if(ADMIN&&d.length){k+=' dbt'+(done?' done':'');extra=` data-d="1"`}
   else if(ck){k+=' chk'+(ck.r==='ผ่าน'||ck.r==='ผ่านมีข้อสังเกต'?'':ck.r==='พบข้อบกพร่อง'?' bad':' wait');extra=` data-c="1"`}
   else if(!ADMIN&&pb.length){k+=' pubm';extra=` data-p="1"`}
   return `<td class="st ${k}"${extra} data-k="${key(r)}" data-a="${a.code}">${esc(v)}${ADMIN&&d.length?`<span class="badge">✱${d.length}</span>`:''}${ck?`<span class="badge" style="background:${ck.r==='ผ่าน'?'#1E8449':ck.r==='ผ่านมีข้อสังเกต'?'#b9770e':ck.r==='พบข้อบกพร่อง'?'#C0392B':'#7f8c8d'};color:#fff">${ck.r==='ผ่าน'?'✓ ผ่าน':ck.r==='ผ่านมีข้อสังเกต'?'✓ ผ่าน (มีข้อสังเกต)':ck.r==='พบข้อบกพร่อง'?'✗ พบข้อบกพร่อง':ck.r==='ตรวจบางส่วน'?'◐ ตรวจบางส่วน':'⏳ ยังไม่ได้ตรวจ'}</span>`:''}${!ADMIN&&pb.length?'<span class="badge" style="background:#d35400;color:#fff">แจ้งแก้</span>':''}</td>`}).join('')}</tr>`}).join('')}</tbody>`;
 document.querySelectorAll('td[data-d],td[data-p],td[data-c]').forEach(td=>td.onclick=()=>openCell(td.dataset.k,td.dataset.a));
}
function openCell(k,a){const r=SH.rows.find(x=>key(x)===k);const col=SH.cols.find(x=>x.code===a);
 const head=`<div class="row"><span class="big">${esc(r.name)}</span><span class="tag">${esc(r.type)}</span><span class="tag">${a} ${esc(col.name)}</span></div><div class="mut">สถานะในชีตกองคลัง: <b>${esc(r.v[a]||'ว่าง (ยังไม่ได้ตรวจ)')}</b> · รหัส ${esc(key(r))}</div>`;
 let body='';
 if(ADMIN){const ds=doubtsFor(r,a);body=vbox(r,a)+(ds.length?ds.map(dq).join(''):chkBody(chkFor(r,a)))}
 else body=pubFor(r,a).map(x=>`<div class="dq"><b>${esc(x.id)}</b><p>${esc(x.text)}</p><div class="mut">กำหนดแก้ ${esc(x.due||'-')} · สถานะ <b>${esc(x.status)}</b></div></div>`).join('')+`<p class="mut">ให้แก้ไขในระบบ AFS (finance-afs.moph.go.th) แล้วแจ้งเจ้าหน้าที่เขตเพื่อปิดรายการ</p>`;
 $('#modal').innerHTML=`<div class="box">${head}${body}<div class="row"><button class="btn pri" id="mc">ปิด</button></div></div>`;$('#modal').style.display='block';$('#mc').onclick=()=>$('#modal').style.display='none';
 document.querySelectorAll('[data-save]').forEach(b=>b.onclick=()=>save(b.dataset.save));document.querySelectorAll('[data-copy]').forEach(b=>b.onclick=()=>{navigator.clipboard.writeText(b.dataset.copy);b.textContent='คัดลอกแล้ว ✓'});
}
function vbox(r,a){const v=DB&&DB.verdicts&&DB.verdicts[key(r)+'|'+a];if(!v)return'';
 const ic=x=>/^(ตรง|ครบ|ถูกต้อง|ไม่ต้องมี)$/.test(x)?'✅':/^ถูกต้องแต่/.test(x)?'🟡':x==='ไม่ได้ตรวจ'?'⚪':'❌';
 const f2=n=>Number(n).toLocaleString('th-TH',{minimumFractionDigits:2,maximumFractionDigits:2});
 const m=(DB.amts&&DB.amts[key(r)+'|'+a])||[0,0,0];
 const z=n=>Math.abs(n)<0.005;const val=n=>z(n)?'<b style="color:#b9770e">0.00 (ค่าเป็น 0)</b>':`<b>${f2(n)}</b>`;
 const zs=[];if(z(m[0]))zs.push('ยอด NGF = 0');if(z(m[1]))zs.push('ยอดที่หน่วยกรอก = 0');
 const zn=zs.length?`<div style="margin:4px 0 6px;padding:6px 10px;background:#fff6e0;border-left:4px solid #e0a000;font-size:14px"><b>${zs.join(' และ ')}</b>${zs.length===2?' → ไม่มียอดคงเหลือทั้งสองฝั่ง ไม่มีตัวเลขให้เทียบ':z(m[0])?' แต่หน่วยกรอกยอด ('+f2(m[1])+') — ตรวจว่ากรอกผิดบัญชีหรือไม่':' แต่ NGF มียอด ('+f2(m[0])+') — หน่วยยังไม่กรอก หรือกรอกเป็น 0 ใน AFS'}</div>`:'';
 const amt=`<table style="border-collapse:collapse;font-size:14px;margin:6px 0 4px"><tr><td style="padding:3px 10px">① ยอด NGF (งบทดลองระบบ)</td><td style="padding:3px 10px;text-align:right">${val(m[0])}</td></tr><tr><td style="padding:3px 10px">② ยอดที่หน่วยกรอก "รายละเอียดประกอบ" ใน AFS</td><td style="padding:3px 10px;text-align:right">${val(m[1])}</td></tr><tr><td style="padding:3px 10px">ผลต่าง ① − ②</td><td style="padding:3px 10px;text-align:right;${z(m[2])?'color:#1E8449':'color:#c0392b'}"><b>${z(m[2])?'0.00 (ไม่มีผลต่าง)':f2(m[2])}</b></td></tr></table>${zn}<div class="mut" style="margin-bottom:8px">ยอด ①② จากรายงานสรุปรายละเอียดประกอบ ดึงเมื่อ 15 ธ.ค. 69 · ตัวเลขในเอกสารแนบ/ทะเบียนคุมอยู่ในช่อง "ตัวเลขที่ AI อ่านได้" ด้านล่าง</div>`;
 const files=[...new Map([...(doubtsFor(r,a).flatMap(x=>x.files||[])),...((chkFor(r,a)||{}).files||[])].map(f=>[f.path,f])).values()];
 const fl=files.length?`<div class="mut" style="margin-top:8px"><b>เอกสารที่เกี่ยวข้อง (${files.length} ไฟล์)</b> — กดปุ่มเพื่อคัดลอกพาธ แล้ววางใน File Explorer / Win+R (ต้องต่อ VPN สนง.) หรือเปิดจาก D:\AFS_ไฟล์เอกสารตรวจ</div><div class="row">${files.map(f=>`<button class="btn" style="min-height:34px;font-weight:400;font-size:13px" data-copy="${esc(f.path)}">📄 ${esc(f.name.replace(/_[A-Za-z0-9_-]{8}(?=\.)/,''))}</button>`).join('')}</div>`:'<div class="mut" style="margin-top:8px">ไม่มีไฟล์แนบในสำเนาที่ AI ตรวจ</div>';
 const fh=afsHelp(key(r),r.name,a,(SH.cols.find(c=>c.code===a)||{}).name);
 const row=(t,val,n)=>`<tr><td style="white-space:nowrap;vertical-align:top;padding:4px 8px"><b>${t}</b></td><td style="white-space:normal;vertical-align:top;padding:4px 8px;min-width:260px"><span class="mut">ตัวเลขที่ AI อ่านได้:</span><br>${esc(n)}</td><td style="white-space:nowrap;vertical-align:top;padding:4px 8px"><span class="mut">สรุป:</span><br>${ic(val)} <b>${esc(val)}</b></td></tr>`;
 return `<div class="dq" style="background:#f7fafd"><div class="big" style="font-size:15px">สรุปตรงจุด (จากไฟล์ที่ดึง 16–17 ธ.ค. 69)</div>${amt}<table style="border-collapse:collapse;font-size:14px;width:100%">${row('ยอด NGF ↔ เอกสารที่หน่วยกรอก',v.ngf,v.ngf_note)}${row('ทะเบียนคุม / รายงานเคลื่อนไหว',v.reg,v.reg_note)}${row('ลายเซ็น (ผู้จัดทำ+ผู้รับรอง)',v.sign,v.sign_note)}${row('แบบฟอร์มตามแบบหลัก',v.form,v.form_note)}</table>${fl}${fh}</div>`}
function chkBody(c){if(!c)return'';return `<div class="dq"><div class="row"><b>ผลตรวจของ AI</b><span class="tag">${c.r==='ผ่าน'?'ตรวจแล้ว ไม่พบประเด็นที่ต้องถาม':'ยังไม่ได้ตรวจ'}</span></div><p>${c.r==='ผ่าน'?'AI เปิดตรวจเอกสารของหน่วยนี้แล้ว ยอดตรง NGF รูปแบบ/ลายเซ็นตามแบบฟอร์ม และ (ถ้ามียอด) มีทะเบียนคุมที่ยอดตรง — ตรวจจากไฟล์ที่ดึงไว้ 16–17 ธ.ค. 69 หน่วยอาจแก้ไขใหม่แล้ว จึงยังไม่ได้เทียบกับหน้าจอ AFS ล่าสุด':esc(c.note||'')}</p>${(c.files||[]).length?`<div class="mut"><b>ไฟล์ที่หน่วยแนบ (${c.files.length})</b> — คัดลอกพาธไปเปิดใน File Explorer (ต้องต่อ VPN สนง.)</div><div class="row">${c.files.map(f=>`<button class="btn" style="min-height:34px;font-weight:400;font-size:13px" data-copy="${esc(f.path)}">📄 ${esc(f.name.replace(/_[A-Za-z0-9_-]{8}(?=\.)/,''))}</button>`).join('')}</div>`:''}<div class="mut">ถ้าพบว่า AI ตรวจพลาด แจ้งให้ AI ตรวจซ้ำได้</div></div>`}
const OPT=['ยืนยันว่าผิด – แจ้งหน่วย','ไม่ใช่ข้อผิด','หน่วยแก้แล้ว (ให้ AI ตรวจซ้ำ)','ต้องถามหน่วยก่อน','ให้ AI ดูภาพใหม่','เป็นกติกาทั่วไป'];
function dq(x){const a=ANS[x.id]||{};return `<div class="dq" id="q${x.id}"><div class="row"><b>${x.id}</b><span class="tag">${esc(x.type)}</span><span class="tag">มั่นใจ${esc(x.conf)}</span>${x.diff?`<span class="tag">ยอดที่เกี่ยวข้อง ${Number(x.diff).toLocaleString('th-TH',{minimumFractionDigits:2})} บาท</span>`:''}</div>
 <p style="white-space:pre-line"><b>คำถามจาก AI:</b> ${esc(x.q)}</p><div class="mut">เหตุผลตามชีตกองคลัง: ${esc(x.reason)}</div>
 ${x.imgs.length?`<div class="thumbs">${x.imgs.map(i=>`<figure style="margin:0"><img src="${i.src||(DB.imgstore||{})[i.h]||''}" alt=""><figcaption class="mut" style="max-width:230px">${esc(i.cap)}</figcaption></figure>`).join('')}</div>`:'<div class="mut">ไม่แนบภาพ (เอกสารมีชื่อผู้ยืม/ผู้ป่วย) — เปิดดูใน AFS หรือไฟล์ในแชร์เขต</div>'}
 <div class="row"><button class="btn" data-copy="${esc(x.share)}">คัดลอกพาธโฟลเดอร์ในแชร์เขต</button></div>${(DB.verdicts&&DB.verdicts[x.code+'|'+x.acc])?'':afsHelp(x.code,x.unit,x.acc,x.accName)}
 ${(x.files||[]).length?`<div class="mut"><b>ไฟล์ที่หน่วยแนบ (${x.files.length}) — คัดลอกพาธแล้ววางใน File Explorer / Win+R (ต้องต่อ VPN สนง.):</b></div><div class="row">${x.files.map(f=>`<button class="btn" style="min-height:34px;font-weight:400;font-size:13px" data-copy="${esc(f.path)}">📄 ${esc(f.name.replace(/_[A-Za-z0-9_-]{8}(?=\.)/,''))}</button>`).join('')}</div>`:'<div class="mut">ไม่มีไฟล์แนบในแชร์เขตสำหรับบัญชีนี้</div>'}
 <hr><div class="row"><b>คำตอบเจ้าหน้าที่เขต</b></div><div class="row"><select id="a${x.id}"><option value="">— เลือกคำตอบ —</option>${OPT.map(o=>`<option ${a.a==o?'selected':''}>${o}</option>`).join('')}</select><input id="by${x.id}" placeholder="ชื่อผู้ตอบ" value="${esc(a.by||'')}"></div>
 <label class="mut">คำอธิบายให้ AI เข้าใจและนำไปประมวลผล (เหตุผล/เงื่อนไข/ใช้กับหน่วยอื่นด้วยหรือไม่)</label><textarea id="n${x.id}">${esc(a.n||'')}</textarea>
 <label class="mut">ข้อความแจ้งหน่วย (จะแสดงในหน้าสาธารณะเมื่อเลือก "ยืนยันว่าผิด – แจ้งหน่วย") — แก้ไขก่อนบันทึก</label><textarea id="p${x.id}">${esc(a.pub??'')}</textarea>
 <div class="row"><input id="d${x.id}" placeholder="กำหนดแก้ (เช่น 24 ธ.ค. 69)" value="${esc(a.due||'')}"><select id="s${x.id}">${['แจ้งแล้ว','หน่วยชี้แจงแล้ว','ปิด'].map(o=>`<option ${a.st==o?'selected':''}>${o}</option>`).join('')}</select><button class="btn" onclick="document.getElementById('p${x.id}').value=${esc(JSON.stringify(x.pubDefault))}">ใส่ข้อความตั้งต้นจาก AI</button><button class="btn pri" data-save="${x.id}">บันทึก</button><span class="mut" id="m${x.id}">${a.at?'บันทึกล่าสุด '+new Date(a.at).toLocaleString('th-TH'):''}</span></div></div>`}
async function save(id){const g=s=>document.getElementById(s+id).value;try{const j=await api('/answer',{method:'POST',body:JSON.stringify({id,a:g('a'),n:g('n'),pub:g('p'),due:g('d'),st:g('s'),by:g('by')})});ANS[id]={a:g('a'),n:g('n'),pub:g('p'),due:g('d'),st:g('s'),by:g('by'),at:j.at};document.getElementById('m'+id).textContent='บันทึกแล้ว ✓';render()}catch(e){document.getElementById('m'+id).textContent='บันทึกไม่สำเร็จ: '+e.message;if(e.status===401){TOK='';lockUI()}}}
document.addEventListener('click',e=>{if(e.target.matches('.thumbs img')){$('#zoom img').src=e.target.src;$('#zoom').style.display='flex'}else if(e.target.closest('#zoom'))$('#zoom').style.display='none';else if(e.target.id==='modal')$('#modal').style.display='none'});
if(ADMIN){document.addEventListener('DOMContentLoaded',()=>{$('#go').onclick=login;$('#pw').onkeydown=e=>{if(e.key==='Enter')login()};$('#out').onclick=async()=>{try{await api('/logout',{method:'POST'})}catch(e){}TOK='';sessionStorage.removeItem('afs_tok');location.reload()}})}
document.addEventListener('DOMContentLoaded',init);

function progress(){
 const accs=PRI.map(c=>SH.cols.find(x=>x.code===c));
 const st=(r,c)=>{const d=doubtsFor(r,c);if(d.length)return d.every(x=>(ANS[x.id]||{}).a)?'ans':'dbt';const k=chkFor(r,c);return k?(k.r==='ผ่าน'||k.r==='ผ่านมีข้อสังเกต'?'ok':k.r==='พบข้อบกพร่อง'?'dbt':''):''};
 const provs=[...new Set(SH.rows.map(r=>r.prov))];const T={};accs.forEach(a=>T[a.code]={ok:0,dbt:0,ans:0});
 let rowsH=provs.map(p=>{const rs=SH.rows.filter(r=>r.prov===p);return `<tr><td>${esc(p)}</td><td class="num">${rs.length}</td>${accs.map(a=>{let o=0,d=0,n=0;rs.forEach(r=>{const s=st(r,a.code);if(s==='ok')o++;else if(s==='dbt')d++;else if(s==='ans')n++});T[a.code].ok+=o;T[a.code].dbt+=d;T[a.code].ans+=n;return `<td class="num">${o||d||n?`<span style="color:#1E8449">✓${o}</span> <span style="color:#b9770e">✱${d}</span>${n?` <span style="color:#1E8449">ตอบ${n}</span>`:''}`:'<span class="mut">—</span>'}</td>`}).join('')}</tr>`}).join('');
 const tot=`<tr style="font-weight:600;background:#e9eff6"><td>รวมเขต 1</td><td class="num">${SH.rows.length}</td>${accs.map(a=>`<td class="num"><span style="color:#1E8449">✓${T[a.code].ok}</span> <span style="color:#b9770e">✱${T[a.code].dbt}</span>${T[a.code].ans?` ตอบ${T[a.code].ans}`:''}</td>`).join('')}</tr>`;
 const unrev=SH.rows.filter(r=>!accs.some(a=>st(r,a.code)));const g={};unrev.forEach(r=>{const k=(r.cc?'รพช.':r.type)+' '+r.prov;g[k]=(g[k]||0)+1});
 $('#prog').innerHTML=`<div class="big">ความคืบหน้าการตรวจ 6 หมวดบัญชี (ข้อมูล ณ ไฟล์ที่ดึง 16–17 ธ.ค. 69)</div><div class="mut">✓ = AI ตรวจแล้วไม่พบประเด็นที่ต้องถาม · ✱ = มีข้อสงสัยรอเจ้าหน้าที่เขตตอบ · ตอบ = เจ้าหน้าที่ตอบแล้ว · — = ยังไม่ได้ตรวจ หรือไม่มีเอกสาร/ไม่มียอด · ช่องในตารางคือจำนวนหน่วย</div><div class="wrap" style="max-height:none;margin:8px 0"><table><thead><tr><th>จังหวัด</th><th>หน่วย</th>${accs.map(a=>`<th>${a.code}<br><span class="mut">${esc(a.name)}</span></th>`).join('')}</tr></thead><tbody>${rowsH}${tot}</tbody></table></div><div><b>ยังไม่ได้ตรวจเลย ${unrev.length} หน่วย:</b> ${Object.entries(g).map(([k,v])=>esc(k)+' '+v).join(' · ')||'—'}</div>`;
}
