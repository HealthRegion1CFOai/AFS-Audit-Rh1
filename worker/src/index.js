// Worker หลังบ้าน AFS-Audit-Rh1 — ล็อกอิน + ข้อสงสัย + คำตอบ
// ผลยืนยัน (marks) และคำตอบ (answers) เก็บรายรายการใน Durable Object `Store` ; KV คีย์ marks/answers เป็นสำเนาให้สคริปต์อ่าน (ช้ากว่าจริงไม่เกิน ~3 นาที ห้ามเขียนตรง)
import { DurableObject } from 'cloudflare:workers';
// Secrets: HASH (hex PBKDF2-SHA256), SALT (hex)  ·  KV: doubts, answers, sess:<token>, rl:<ip>
const ORIGIN = 'https://healthregion1cfoai.github.io';
const ITER = 100000;               // เพดานของ Workers WebCrypto
const MAX_FAIL = 5, WINDOW = 900;  // ผิดเกิน 5 ครั้ง/15 นาที/IP → ล็อก
const CM_GLOBAL_DAY = 100, CM_IP_DAY = 6, CM_CELL_DAY = 8, CM_FAIL_DAY = 10;   // โควตาความคิดเห็น/วัน (กันสแปม + กันโควตาเขียน KV ฟรี 1,000/วัน)
const GLOBAL_FAIL = 30;            // ผิดรวมทุก IP เกิน 30 ครั้ง/ชม. → ล็อกทั้งระบบชั่วคราว
const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join('');
const unhex = s => Uint8Array.from(s.match(/../g).map(h => parseInt(h, 16)));
const J = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { 'content-type': 'application/json; charset=utf-8', 'access-control-allow-origin': ORIGIN, 'cache-control': 'no-store', 'vary': 'origin' } });
async function pbkdf2(pw, salt) {
  const k = await crypto.subtle.importKey('raw', new TextEncoder().encode(pw), 'PBKDF2', false, ['deriveBits']);
  return hex(await crypto.subtle.deriveBits({ name: 'PBKDF2', salt, iterations: ITER, hash: 'SHA-256' }, k, 256));
}
function eq(a, b) { if (a.length !== b.length) return false; let r = 0; for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i); return r === 0; }
async function auth(req, env) {
  const t = (req.headers.get('authorization') || '').replace('Bearer ', '');
  if (!/^[a-f0-9]{48}$/.test(t)) return null;
  return await env.KV.get('sess:' + t);
}
async function logc(env, ...es) { if (!es.length) return; try { const L = JSON.parse(await env.KV.get('changelog') || '[]'); for (const e of es) L.push({ ...e, t: new Date().toISOString() }); await env.KV.put('changelog', JSON.stringify(L.slice(-1500))); } catch {} }
async function count(env, key, ttl) { const n = parseInt(await env.KV.get(key) || '0'); return n; }
async function bump(env, key, ttl) { const n = parseInt(await env.KV.get(key) || '0') + 1; await env.KV.put(key, String(n), { expirationTtl: ttl }); return n; }
const MIRROR_MS = 180000;                                  // เขียนสำเนาลง KV ไม่ถี่กว่านี้ (โควตาเขียน KV ฟรี 1,000/วัน)
const store = env => env.STORE.get(env.STORE.idFromName('main'));
const BULK_ID = 'bulk_20261229';     // ผลยืนยันเป็นชุด 29 ธ.ค. 2569 (tools/bulk_confirm.py ใส่ใน KV) นำเข้าครั้งเดียว เก็บแยกตาราง bulk : ย้อนกลับ = ใช้ Worker รุ่นก่อน
const BULK2_ID = 'bulk_20261229b';   // ชุดแก้ไขบ่าย 29 ธ.ค. ตามชีตจริง : เก็บตาราง bulk2 แยก เพื่อให้ Worker รุ่นก่อนไม่เห็น (ย้อนกลับได้)
const BULK3_ID = 'bulk_20261229c';   // 36 ช่องไม่มียอด (ยกเว้น รพ.แม่สาย) : ตาราง bulk3 แยก เหตุผลเดียวกับ bulk2
const BULK4_ID = 'bulk_20261229d';   // 469 ช่องกลุ่ม W+C ตามชีตจริง : ตาราง bulk4 แยก เหตุผลเดียวกับ bulk2
const BULK5_ID = 'bulk_20261229e';   // 439 ช่องหน่วยเบิกจ่ายใหม่ (แถว 119–121) : ตาราง bulk5 แยก เหตุผลเดียวกับ bulk2
const BULK6_ID = 'bulk_20261229f';   // 39 ช่องไม่มีลายเซ็น หมวด 7–19 นอกชุด 404 : ตาราง bulk6 แยก เหตุผลเดียวกับ bulk2
const BULK7_ID = 'bulk_20261229g';   // แก้ 6 ช่อง สสจ.เชียงใหม่ เป็น "ไม่แนบเอกสาร" : ตาราง bulk7 แยก เหตุผลเดียวกับ bulk2
const BULK8_ID = 'bulk_20261229h';   // 273 ช่องไม่มีไฟล์แนบ หมวด 7–19 นอกชุด 404 : ตาราง bulk8 แยก เหตุผลเดียวกับ bulk2
const BULK9_ID = 'bulk_20261229i';   // 258 ช่อง (อื่น ๆ 225 + ตรวจซ้ำความมั่นใจสูง 33) : ตาราง bulk9 แยก เหตุผลเดียวกับ bulk2
const BULK10_ID = 'bulk_20261230';   // 73 ช่องจากผลตรวจเอกสาร 210 ช่อง ที่ใส่ชีตแล้ว 30 ธ.ค. : ตาราง bulk10 แยก เหตุผลเดียวกับ bulk2
const BULK11_ID = 'bulk_20261230b';   // 42 ช่องไฟล์แนบ 0 จาก "อื่น ๆ" เป็น "ไม่แนบเอกสาร" : ตาราง bulk11 แยก เหตุผลเดียวกับ bulk2
const BULK12_ID = 'bulk_20261230c';   // คืน 30 ช่อง (AFS ศูนย์ NGF มียอด) เป็น "อื่น ๆ" : ตาราง bulk12 แยก เหตุผลเดียวกับ bulk2
const BULK13_ID = 'bulk_20261230d';   // 12 ช่องที่ใส่ชีตแล้ว 30 ธ.ค. : ตาราง bulk13 แยก เหตุผลเดียวกับ bulk2
const BULK14_ID = 'bulk_20270102';   // 16 ช่องตามชีตกลาง 2 ม.ค. 2570 : ตาราง bulk14 แยก เหตุผลเดียวกับ bulk2
const BULK15_ID = 'bulk_20270102b';  // 56 ช่องตามชีตกลาง 2 ม.ค. 2570 : ตาราง bulk15 แยก เหตุผลเดียวกับ bulk2
// 33 ช่องที่ยืนยันแล้ว 2 ม.ค. 2570 ไม่ส่งกล่องผล AI เก่าออกหน้าสาธารณะ (เจ้าของงานสั่ง) : ข้อมูลหลังบ้านยังอยู่ครบ
const AI_HIDE = new Set([
  '2100200372|2101020199', '2100201122|1206040101', '2100201122|1206100101', '2100201122|1206120101',
  '2100200155|1206010101', '2100200155|1206010103', '2100200155|1206020101', '2100200155|1206020103',
  '2100201088|1206010101', '2100201088|1206010103', '2100201088|1206020101', '2100201088|1206020103',
  '2100201088|1206030101', '2100201088|1206030103', '2100201088|1206040101', '2100201088|1206040103',
  '2100201088|1206060101', '2100201088|1206060103', '2100201088|1206070101', '2100201088|1206070103',
  '2100201088|1206090101', '2100201088|1206090103', '2100201088|1206100101', '2100201088|1206100103',
  '2100201088|1206120101', '2100201088|1206120103', '2100201088|1206170101', '2100201088|1206170102',
  '2100200155|1206020102', '2100200313|1206170102', '2100200369|1102050123', '2100200391|1206090101',
  '2100200391|1206090103',
]);
const FINAL = new Set(['ยืนยันว่าผิด – แจ้งหน่วย', 'ไม่ใช่ข้อผิด', 'เป็นกติกาทั่วไป']);

// ตัวเก็บกลางตัวเดียว ทำงานทีละคำสั่ง -> บันทึกพร้อมกันไม่ทับกัน ; ช่องเดียวกันต้องส่ง base = เวลา (at) ของข้อมูลที่ผู้บันทึกเห็น
export class Store extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    this.sql = ctx.storage.sql;
    this.sql.exec('CREATE TABLE IF NOT EXISTS rec(kind TEXT, id TEXT, val TEXT, PRIMARY KEY(kind,id))');
    this.sql.exec('CREATE TABLE IF NOT EXISTS log(n INTEGER PRIMARY KEY AUTOINCREMENT, e TEXT)');
    this.sql.exec('CREATE TABLE IF NOT EXISTS meta(k TEXT PRIMARY KEY, v TEXT)');
    this.sql.exec('CREATE TABLE IF NOT EXISTS bulk(id TEXT PRIMARY KEY, val TEXT)');
    this.sql.exec('CREATE TABLE IF NOT EXISTS bulk2(id TEXT PRIMARY KEY, val TEXT)');
    this.sql.exec('CREATE TABLE IF NOT EXISTS bulk3(id TEXT PRIMARY KEY, val TEXT)');
    this.sql.exec('CREATE TABLE IF NOT EXISTS bulk4(id TEXT PRIMARY KEY, val TEXT)');
    this.sql.exec('CREATE TABLE IF NOT EXISTS bulk5(id TEXT PRIMARY KEY, val TEXT)');
    this.sql.exec('CREATE TABLE IF NOT EXISTS bulk6(id TEXT PRIMARY KEY, val TEXT)');
    this.sql.exec('CREATE TABLE IF NOT EXISTS bulk7(id TEXT PRIMARY KEY, val TEXT)');
    this.sql.exec('CREATE TABLE IF NOT EXISTS bulk8(id TEXT PRIMARY KEY, val TEXT)');
    this.sql.exec('CREATE TABLE IF NOT EXISTS bulk9(id TEXT PRIMARY KEY, val TEXT)');
    this.sql.exec('CREATE TABLE IF NOT EXISTS bulk10(id TEXT PRIMARY KEY, val TEXT)');
    this.sql.exec('CREATE TABLE IF NOT EXISTS bulk11(id TEXT PRIMARY KEY, val TEXT)');
    this.sql.exec('CREATE TABLE IF NOT EXISTS bulk12(id TEXT PRIMARY KEY, val TEXT)');
    this.sql.exec('CREATE TABLE IF NOT EXISTS bulk13(id TEXT PRIMARY KEY, val TEXT)');
    this.sql.exec('CREATE TABLE IF NOT EXISTS bulk14(id TEXT PRIMARY KEY, val TEXT)');
    this.sql.exec('CREATE TABLE IF NOT EXISTS bulk15(id TEXT PRIMARY KEY, val TEXT)');
    ctx.blockConcurrencyWhile(async () => { await this.init(); await this.importBulk(BULK_ID, 'bulk'); await this.importBulk(BULK2_ID, 'bulk2'); await this.importBulk(BULK3_ID, 'bulk3'); await this.importBulk(BULK4_ID, 'bulk4'); await this.importBulk(BULK5_ID, 'bulk5'); await this.importBulk(BULK6_ID, 'bulk6'); await this.importBulk(BULK7_ID, 'bulk7'); await this.importBulk(BULK8_ID, 'bulk8'); await this.importBulk(BULK9_ID, 'bulk9'); await this.importBulk(BULK10_ID, 'bulk10'); await this.importBulk(BULK11_ID, 'bulk11'); await this.importBulk(BULK12_ID, 'bulk12'); await this.importBulk(BULK13_ID, 'bulk13'); await this.importBulk(BULK14_ID, 'bulk14'); await this.importBulk(BULK15_ID, 'bulk15'); });
  }
  meta(k) { return this.sql.exec('SELECT v FROM meta WHERE k=?', k).toArray()[0]?.v; }
  setMeta(k, v) { this.sql.exec('INSERT OR REPLACE INTO meta VALUES(?,?)', k, String(v)); }
  async init() {
    if (!this.meta('migrated')) {                          // ย้ายครั้งเดียวจาก KV ; อ่านไม่ได้ = ล้มทั้งก้อน ไม่เริ่มด้วยข้อมูลว่าง
      const m = await this.env.KV.get('marks'), a = await this.env.KV.get('answers');
      if (m === null || a === null) throw new Error('ไม่พบ marks/answers ใน KV');
      const M = JSON.parse(m), A = JSON.parse(a);
      this.ctx.storage.transactionSync(() => {
        for (const k in M) this.sql.exec('INSERT OR REPLACE INTO rec VALUES(?,?,?)', 'mark', k, JSON.stringify(M[k]));
        for (const k in A) this.sql.exec('INSERT OR REPLACE INTO rec VALUES(?,?,?)', 'answer', k, JSON.stringify(A[k]));
        this.setMeta('migrated', JSON.stringify({ at: new Date().toISOString(), marks: Object.keys(M).length, answers: Object.keys(A).length }));
      });
      this.load();                                          // ให้เทียบก่อน-หลังย้ายได้ครบทุกรายการ: สิ่งที่อ่านได้จากที่เก็บใหม่ ; marks/answers ใน KV ยังไม่ถูกแตะ
      await this.env.KV.put('marks_do_check', JSON.stringify(this.data.mark));
      await this.env.KV.put('answers_do_check', JSON.stringify(this.data.answer));
      return;
    }
    this.load();
  }
  load() {                                                  // ชุดยืนยันก่อน แล้วทับด้วยรายการรายช่อง (val ว่าง = ยกเลิกแล้ว)
    this.data = { mark: {}, answer: {} };
    for (const t of ['bulk', 'bulk2', 'bulk3', 'bulk4', 'bulk5', 'bulk6', 'bulk7', 'bulk8', 'bulk9', 'bulk10', 'bulk11', 'bulk12', 'bulk13', 'bulk14', 'bulk15']) for (const r of this.sql.exec('SELECT val FROM ' + t)) { const b = JSON.parse(r.val); for (const x of b.sets) for (const k of x.keys) this.data.mark[k] = { s: x.s, n: x.n, by: b.by, at: b.at }; }
    for (const r of this.sql.exec('SELECT kind, id, val FROM rec')) { if (r.val === null) delete this.data[r.kind][r.id]; else this.data[r.kind][r.id] = JSON.parse(r.val); }
    this.cache = {};
  }
  // นำเข้าครั้งเดียว : ข้ามช่องที่เคยมีการบันทึกรายช่อง (รวมที่ยกเลิก) หรือมีคำตอบข้อยุติ — ทำในคำสั่งเดียว จึงไม่ชนกับการบันทึกของเจ้าหน้าที่
  // ชุดที่ระบุ from = แก้ได้เฉพาะช่องที่สถานะปัจจุบันตรงกับ from (ไม่ระบุ = เฉพาะช่องที่ยังไม่ยืนยัน)
  async importBulk(id, table) {
    if (this.meta(id)) return;
    const raw = await this.env.KV.get(id); if (!raw) return;
    const B = JSON.parse(raw), at = new Date().toISOString(), taken = new Set();
    for (const r of this.sql.exec("SELECT id FROM rec WHERE kind='mark'")) taken.add(r.id);
    for (const a in this.data.answer) if (/^G\d{10}_\d{10}$/.test(a) && FINAL.has(this.data.answer[a].a)) taken.add(a.slice(1).replace('_', '|'));
    const sets = B.sets.map(x => ({ s: x.s, n: x.n, keys: x.keys.filter(k => !taken.has(k) && (this.data.mark[k]?.s || '') === (x.from || '')) }));
    const n = sets.map(x => x.keys.length);
    this.ctx.storage.transactionSync(() => {
      this.sql.exec('INSERT OR REPLACE INTO ' + table + ' VALUES(?,?)', id, JSON.stringify({ by: B.by, at, sets }));
      this.sql.exec('INSERT INTO log(e) VALUES(?)', JSON.stringify({ y: 'mark_bulk', id, n, skipped: B.sets.reduce((a, x) => a + x.keys.length, 0) - n.reduce((a, b) => a + b, 0), by: B.by, t: at }));
      this.setMeta(id, at); this.setMeta('dirty', 1);
    });
    this.load();
    await this.ctx.storage.setAlarm(Date.now() + 5000);
  }
  str(kind) { return this.cache[kind] ||= JSON.stringify(this.data[kind]); }
  dump() { return { marks: this.str('mark'), answers: this.str('answer') }; }
  answers() { return this.str('answer'); }
  // ข้อมูลก้อนใหญ่ประกอบที่นี่แล้วส่งเป็นสตรีม : Worker แผนฟรีมีเวลา CPU 10 มิลลิวินาที/คำขอ จึงห้ามแปลงผลยืนยันทั้งก้อนใน Worker
  async fetch(req) {
    const p = new URL(req.url).pathname;
    if (p === '/marks') return new Response(this.str('mark'));
    const b = await req.json();
    if (p === '/public') {
      if (!this.cache.pub) { const m = {}, M = this.data.mark; for (const k in M) m[k] = { s: M[k].s, at: M[k].at, n: M[k].n || '' }; this.cache.pub = JSON.stringify(m); }   // สาธารณะเห็นสถานะ+เวลา+หมายเหตุ (ไม่เห็นชื่อผู้ยืนยัน)
      return new Response('{"items":' + JSON.stringify(b.items) + ',"marks":' + this.cache.pub + ',"pubsel":' + JSON.stringify(b.pubsel) + ',"cm":' + b.cm + '}');
    }
    return new Response(JSON.stringify(execStat(this.data.mark, this.data.answer, JSON.parse(b.base), JSON.parse(b.set))));
  }
  cell(k) { return { m: this.data.mark[k] || null, a: this.data.answer['G' + k.replace('|', '_')] || null }; }
  logs() { return this.sql.exec('SELECT e FROM log ORDER BY n DESC LIMIT 1500').toArray().reverse().map(r => JSON.parse(r.e)); }
  // val = null คือยกเลิก ; base ไม่ตรงกับของปัจจุบัน -> ไม่บันทึก คืน current
  async save(kind, id, val, base, log) {
    const cur = this.data[kind][id], curAt = cur?.at || '';
    if (base !== curAt) return { ok: false, current: cur || null };
    let at = new Date().toISOString(); if (at <= curAt) at = new Date(Date.parse(curAt) + 1).toISOString();
    const rec = val && { ...val, at };
    this.ctx.storage.transactionSync(() => {
      this.sql.exec('INSERT OR REPLACE INTO rec VALUES(?,?,?)', kind, id, rec ? JSON.stringify(rec) : null);
      this.sql.exec('INSERT INTO log(e) VALUES(?)', JSON.stringify({ ...log, from: (kind === 'mark' ? cur?.s : cur?.a) || '', t: at }));
      this.setMeta('dirty', 1);
    });
    if (rec) this.data[kind][id] = rec; else delete this.data[kind][id];
    this.cache = {};
    if (await this.ctx.storage.getAlarm() === null) await this.ctx.storage.setAlarm(Math.max(Date.now(), +(this.meta('mirrored') || 0) + MIRROR_MS));
    return { ok: true, at: rec ? at : null };
  }
  async alarm() {
    if (this.meta('dirty') !== '1') return;
    this.setMeta('dirty', 0); this.setMeta('mirrored', Date.now());
    try { const d = this.dump(); await this.env.KV.put('marks', d.marks); await this.env.KV.put('answers', d.answers); }
    catch (e) { this.setMeta('dirty', 1); await this.ctx.storage.setAlarm(Date.now() + 600000); }
  }
}
const raw = body => new Response(body, { headers: { 'content-type': 'application/json; charset=utf-8', 'access-control-allow-origin': ORIGIN, 'cache-control': 'no-store', 'vary': 'origin' } });
const fromStore = async (env, path, body) => raw((await store(env).fetch('https://store' + path, body && { method: 'POST', body: JSON.stringify(body) })).body);
const conflict = cur => J({ error: cur ? 'ช่องนี้มีผู้บันทึกไปก่อนแล้ว จึงไม่ได้บันทึกทับ' : 'รายการนี้ถูกยกเลิกไปแล้ว จึงไม่ได้บันทึก', current: cur }, 409);
const STALE = 'หน้าเว็บเป็นรุ่นเก่า กรุณาโหลดหน้าใหม่ (Ctrl+F5) แล้วบันทึกอีกครั้ง';

// ร้อยละความสำเร็จ : อ่านเฉพาะแถวเขต 1 คอลัมน์ F–K ของแท็บ "ภาพรวม" ในชีตกลาง (อ่านอย่างเดียว ใช้ค่าตามชีต) แคชในหน่วยความจำ 10 นาที ไม่ใช้โควตา KV
// รหัสชีตเป็น secret OVSHEET ห้ามใส่ในหน้าเว็บหรือคลังโค้ด เพราะชีตเปิดให้ผู้มีลิงก์แก้ไขได้
const OV_MS = 600000;
let OV = null;
const csvRows = t => t.split(/\r?\n/).map(l => [...l.matchAll(/("(?:[^"]|"")*"|[^,]*)(,|$)/g)].map(m => m[1].replace(/^"|"$/g, '').replace(/""/g, '"')));
async function overview(env) {
  const now = Date.now();
  if (OV && now - Date.parse(OV.at) < OV_MS) return OV;
  try {
    const r = await fetch(`https://docs.google.com/spreadsheets/d/${env.OVSHEET}/gviz/tq?tqx=out:csv&gid=714216894`, { signal: AbortSignal.timeout(8000) });
    if (!r.ok) throw 0;
    const R = csvRows(await r.text()), h = R[0] || [];
    const want = ['ผ่านครั้งแรก', 'รอแก้ไข', 'ไม่มีรายการ', 'คงตรวจ', 'แก้ไขเรียบร้อย', 'ร้อยละความสำเร็จ'];   // หัวคอลัมน์ F–K ต้องตรง ไม่งั้นไม่แสดง
    if (!want.every((w, i) => (h[5 + i] || '').includes(w))) throw 0;
    const x = R.find(y => y[0] === '1' && /^[\d.,]+%$/.test(y[10] || ''));
    if (!x) throw 0;
    OV = { at: new Date(now).toISOString(), first: x[5], fix: x[6], none: x[7], left: x[8], fixed: x[9], pct: x[10] };
  } catch (e) { }                                             // อ่านไม่ได้ = ใช้ค่าล่าสุดที่มี (พร้อมเวลาของค่านั้น)
  return OV;
}

export default {
  async fetch(req, env) {
    const u = new URL(req.url), p = u.pathname;
    if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: { 'access-control-allow-origin': ORIGIN, 'access-control-allow-headers': 'authorization,content-type', 'access-control-allow-methods': 'GET,POST,OPTIONS', 'access-control-max-age': '86400' } });
    if (p === '/public' && req.method === 'GET') {            // ผลแจ้งหน่วย (ทุกหน่วยเห็น) — เฉพาะที่เจ้าหน้าที่ยืนยัน+เขียนข้อความแจ้งแล้ว
      const A = JSON.parse(await store(env).answers()), D = JSON.parse(await env.KV.get('doubts_idx') || '{"items":[]}');   // ดัชนีเล็ก (ไม่มีรูป) — กัน CPU เกินบนแผนฟรี
      const items = D.items.filter(x => A[x.id] && A[x.id].a && !['', '-', '–'].includes((A[x.id].pub || '').trim()))     // ทุกคำตอบที่เลือก ถ้ามีข้อความแจ้งหน่วย (ผู้ใช้สั่ง 20 ธ.ค.)
        .map(x => ({ id: x.id, code: x.code, acc: x.acc, unit: x.unit, prov: x.prov, accName: x.accName, ans: A[x.id].a, text: A[x.id].pub, due: A[x.id].due || '', status: A[x.id].st || 'แจ้งแล้ว', at: A[x.id].at }));
      for (const id in A) {        // หมวด 7–19: คำตอบผูกกับช่องโดยตรง (รหัส G<หน่วย>_<บัญชี>) เงื่อนไขเดียวกัน = ต้องเลือกคำตอบและมีข้อความแจ้งหน่วย
        const m = /^G(\d{10})_(\d{10})$/.exec(id); if (!m || !A[id].a || ['', '-', '–'].includes((A[id].pub || '').trim())) continue;
        items.push({ id, code: m[1], acc: m[2], ans: A[id].a, text: A[id].pub, due: A[id].due || '', status: A[id].st || 'แจ้งแล้ว', at: A[id].at });
      }
      return fromStore(env, '/public', { items, pubsel: (await effSel(env)).eff, cm: await env.KV.get('cmidx') || '{}' });      // cm = ดัชนีไอคอนความคิดเห็น {k: เวลาล่าสุด} (ไม่มีเนื้อหา/ชื่อ/เบอร์)
    }
    if (p === '/pubcell' && req.method === 'GET') {            // กล่องที่เจ้าหน้าที่เขตเลือกให้หน่วยดูอย่างเดียว (สำเนาตัดลิงก์/พาธแล้ว) — ส่งเฉพาะกล่องที่ได้รับเลือก
      const k = u.searchParams.get('k') || ''; if (!/^\d{10}\|\d{10}$/.test(k)) return J({ error: 'key' }, 400);
      const g7 = !PRI.has(k.slice(11)), sel = await effSel(env);
      let want = sel.eff[k] || (g7 ? null : []);      // ค่าเริ่มต้น = ทุกกล่องที่มีข้อมูล (ผู้ใช้สั่ง 20 ธ.ค.) · เจ้าหน้าที่เขตปิดรายช่องได้
      if (want && !want.length) return J({ boxes: {} });
      const S = JSON.parse(await env.KV.get('pub:' + k.slice(0, 10)) || '{}'), G = JSON.parse(await env.KV.get('pubg:' + k.slice(0, 10)) || '{}'), c = { ...G[k], ...S[k] }, boxes = {};   // pub: = หมวด 1–6 · pubg: = หมวด 7–19
      for (const t of want || Object.keys(c)) if (c[t]) boxes[t] = c[t];
      if (g7 && boxes.ai && (AI_HIDE.has(k) || !(await staffConfirmed(env, k)))) delete boxes.ai;   // ล็อก (เจ้าของงานสั่ง 28 ธ.ค.): ผล AI หมวด 7–19 ที่เจ้าหน้าที่ยังไม่ยืนยัน ไม่ออกหน้าสาธารณะ แม้ pubsel จะเปิด
      return J({ boxes });
    }
    if (p === '/overview' && req.method === 'GET') { const o = await overview(env); return o ? J(o) : J({ error: 'อ่านชีตไม่สำเร็จ' }, 503); }
    if (p === '/stat' && req.method === 'GET') return fromStore(env, '/stat', { base: await env.KV.get('g1base') || '[]', set: await env.KV.get('g7set') || '{"h":[],"c":[]}' });   // ยอดรวมสำหรับหน้าผู้บริหาร — ไม่ส่งผลรายช่องที่ยังไม่ยืนยัน
    // ===== ความคิดเห็นจากหน่วยบริการ (ส่งต่อท้ายได้หลายครั้ง · เห็นเนื้อหา/ชื่อ/เบอร์เฉพาะเจ้าหน้าที่ที่ใส่รหัสหลังบ้าน) =====
    if (p === '/cmt' && req.method === 'POST') {
      let b; try { b = await req.json(); } catch { return J({ error: 'bad' }, 400); }
      const k = String(b.k || ''); if (!/^\d{10}\|\d{10}$/.test(k)) return J({ error: 'key' }, 400);
      if (b.hp) return J({ ok: true });                                   // honeypot (บอท)
      const t = String(b.t || '').trim().slice(0, 1500), name = String(b.name || '').trim().slice(0, 80), phone = String(b.phone || '').trim().slice(0, 20);
      if (t.length < 3) return J({ error: 'กรุณาพิมพ์ความคิดเห็น' }, 400);
      if (name.length < 2) return J({ error: 'กรุณาใส่ชื่อผู้ติดต่อ' }, 400);
      if (!/^[0-9+\-\s]{8,20}$/.test(phone)) return J({ error: 'กรุณาใส่เบอร์โทรเป็นตัวเลข (เช่น 081-234-5678)' }, 400);
      const day = new Date(Date.now() + 7 * 3600e3).toISOString().slice(0, 10), ip = req.headers.get('cf-connecting-ip') || 'x';
      if (await count(env, 'cm:g:' + day) >= CM_GLOBAL_DAY) return J({ error: 'วันนี้มีผู้ส่งความคิดเห็นเต็มโควตาของระบบแล้ว กรุณาส่งใหม่พรุ่งนี้ หรือติดต่อเจ้าหน้าที่เขตโดยตรง' }, 429);
      if (await count(env, 'cm:i:' + ip + ':' + day) >= CM_IP_DAY) return J({ error: 'ส่งความคิดเห็นจากเครื่องนี้ครบจำนวนต่อวันแล้ว' }, 429);
      const C = JSON.parse(await env.KV.get('cm:' + k) || '{"m":[]}'), dd = C.d && C.d.day === day ? C.d : { day, n: 0 };
      const live = C.m.filter(x => !x.del), ph = normPh(phone);
      if (live.length) {      // ช่องนี้มีความคิดเห็นปัจจุบันแล้ว → แก้ไขได้เฉพาะผู้ที่ใส่เบอร์โทรเดิมที่เคยแจ้งไว้ (เบอร์ไม่แสดงสาธารณะ)
        if (!live.some(x => normPh(x.phone) === ph)) {
          if (await count(env, 'cm:f:' + ip + ':' + day) >= CM_FAIL_DAY) return J({ error: 'ใส่เบอร์ไม่ตรงหลายครั้งเกินกำหนดของวันนี้' }, 429);
          await bump(env, 'cm:f:' + ip + ':' + day, 172800);
          return J({ error: 'ช่องนี้มีความคิดเห็นอยู่แล้ว การแก้ไขต้องใส่ "เบอร์โทรเดียวกับที่เคยแจ้งไว้" หากเบอร์เปลี่ยนหรือผู้ประสานงานเปลี่ยน กรุณาติดต่อเจ้าหน้าที่เขตเพื่อให้ปลดล็อก' }, 403);
        }
      }
      if (dd.n >= CM_CELL_DAY) return J({ error: 'ช่องนี้ได้รับความคิดเห็นครบจำนวนต่อวันแล้ว' }, 429);
      if (C.m.length >= 60) return J({ error: 'ช่องนี้มีความคิดเห็นครบจำนวนสูงสุดแล้ว กรุณาติดต่อเจ้าหน้าที่เขต' }, 429);
      const at = new Date().toISOString();
      C.m.push({ id: hex(crypto.getRandomValues(new Uint8Array(4))), t, name, phone, at, ed: live.length > 0 }); dd.n++; C.d = dd;
      await env.KV.put('cm:' + k, JSON.stringify(C));
      const I = JSON.parse(await env.KV.get('cmidx') || '{}'); I[k] = at; await env.KV.put('cmidx', JSON.stringify(I));
      await bump(env, 'cm:g:' + day, 172800); await bump(env, 'cm:i:' + ip + ':' + day, 172800);
      return J({ ok: true, at });
    }
    if (p === '/cmpub' && req.method === 'GET') {            // ข้อความความคิดเห็นปัจจุบัน (สาธารณะ) — ไม่มีชื่อ/เบอร์/ประวัติ
      const k = u.searchParams.get('k') || ''; if (!/^\d{10}\|\d{10}$/.test(k)) return J({ error: 'key' }, 400);
      const live = JSON.parse(await env.KV.get('cm:' + k) || '{"m":[]}').m.filter(x => !x.del), c = live[live.length - 1];
      return J(c ? { t: c.t, at: c.at, n: live.length } : {});
    }
    if ((p === '/cmview' || p === '/cmdel') && req.method === 'POST') {     // ต้องใส่รหัสหลังบ้านทุกครั้ง (ตรวจแบบเดียวกับ /login + ล็อกร่วม)
      let b; try { b = await req.json(); } catch { return J({ error: 'bad' }, 400); }
      const k = String(b.k || ''); if (!/^\d{10}\|\d{10}$/.test(k)) return J({ error: 'key' }, 400);
      const bad = await checkPw(req, env, b.pw); if (bad) return bad;
      const C = JSON.parse(await env.KV.get('cm:' + k) || '{"m":[]}');
      if (p === '/cmview') return J({ msgs: C.m.map(m => ({ id: m.id, t: m.t, name: m.name, phone: m.phone, at: m.at, ed: !!m.ed, del: !!m.del, delAt: m.delAt || '' })).reverse() });
      const live0 = C.m.filter(x => !x.del); if (!live0.length) return J({ error: 'ไม่มีความคิดเห็นที่ใช้งานอยู่' }, 404);
      const now = new Date().toISOString(); for (const m of live0) { m.del = true; m.delAt = now; }          // soft delete ทั้งความคิดเห็นปัจจุบัน (ทุกฉบับแก้ไข) — เก็บเนื้อหาไว้เป็นประวัติ
      await env.KV.put('cm:' + k, JSON.stringify(C));
      const I = JSON.parse(await env.KV.get('cmidx') || '{}'); delete I[k]; await env.KV.put('cmidx', JSON.stringify(I));
      await logc(env, { y: 'cmdel', k, n: live0.length });
      return J({ ok: true });
    }
    if (p === '/login' && req.method === 'POST') {
      const ip = req.headers.get('cf-connecting-ip') || 'x';
      if (await count(env, 'rl:' + ip) >= MAX_FAIL || await count(env, 'rl:all') >= GLOBAL_FAIL) return J({ error: 'พยายามผิดหลายครั้ง กรุณารอ 15 นาที' }, 429);
      let b; try { b = await req.json(); } catch { return J({ error: 'bad' }, 400); }
      const pw = String(b.pw || '').replace(/[\s-]/g, '').slice(0, 64);
      const ok = eq(await pbkdf2(pw, unhex(env.SALT)), env.HASH);
      if (!ok) { await bump(env, 'rl:' + ip, WINDOW); await bump(env, 'rl:all', 3600); await new Promise(r => setTimeout(r, 800)); return J({ error: 'รหัสผ่านไม่ถูกต้อง' }, 401); }
      const t = hex(crypto.getRandomValues(new Uint8Array(24)));
      await env.KV.put('sess:' + t, '1', { expirationTtl: 8 * 3600 });
      return J({ token: t, ttl: 8 * 3600 });
    }
    const s = await auth(req, env);
    if (!s) return J({ error: 'unauthorized' }, 401);
    if (p === '/imgstore' && req.method === 'GET') return new Response(await env.KV.get('imgstore') || '{}', { headers: { 'content-type': 'application/json; charset=utf-8', 'access-control-allow-origin': ORIGIN, 'cache-control': 'no-store', 'vary': 'origin' } });
    if (p === '/doubts' && req.method === 'GET') return new Response(await env.KV.get('doubts_main') || await env.KV.get('doubts'), { headers: { 'content-type': 'application/json; charset=utf-8', 'access-control-allow-origin': ORIGIN, 'cache-control': 'no-store', 'vary': 'origin' } });
    if (p === '/answers' && req.method === 'GET') return raw(await store(env).answers());
    if (p === '/answer' && req.method === 'POST') {
      let b; try { b = await req.json(); } catch { return J({ error: 'bad' }, 400); }
      const id = String(b.id || ''); if (!/^(T\d{3}|G\d{10}_\d{10})$/.test(id)) return J({ error: 'id' }, 400);
      if (typeof b.base !== 'string') return J({ error: STALE }, 409);
      const cl = (v, n) => String(v ?? '').slice(0, n);
      const val = { a: cl(b.a, 60), n: cl(b.n, 2000), pub: cl(b.pub, 1500), due: cl(b.due, 40), st: cl(b.st, 40), by: cl(b.by, 60) };
      const r = await store(env).save('answer', id, val, b.base, { y: 'answer', id, to: val.a, st: val.st, by: val.by });
      return r.ok ? J({ ok: true, at: r.at }) : conflict(r.current);
    }
    if (p === '/changelog' && req.method === 'GET') return J([...JSON.parse(await env.KV.get('changelog') || '[]'), ...await store(env).logs()].sort((x, y) => String(x.t).localeCompare(String(y.t))).slice(-1500));
    if (p === '/marks' && req.method === 'GET') return fromStore(env, '/marks');
    if (p === '/g7set' && req.method === 'GET') return J(JSON.parse(await env.KV.get('g7set') || '{"h":[],"c":[]}'));   // รายช่องในไฟล์ Excel 404 — ต้องล็อกอินเท่านั้น
    if (p === '/pubsel' && req.method === 'GET') return J((await effSel(env)).eff);
    if (p === '/pubsel' && req.method === 'POST') {            // เจ้าหน้าที่เขตเลือกกล่องที่แสดงในหน้าสาธารณะ: {set:{ "code|acc": ["subs","recon","age"] }} ([] = ปิด)
      let b; try { b = await req.json(); } catch { return J({ error: 'bad' }, 400); }
      const BOX = ['subs', 'recon', 'age', 'ai'], { PS, idx } = await effSel(env, true), set = b.set || {}, logs = []; let n = 0;
      for (const k of Object.keys(set).slice(0, 600)) {
        if (!/^\d{10}\|\d{10}$/.test(k)) continue;
        const v = BOX.filter(x => (Array.isArray(set[k]) ? set[k] : []).includes(x)), df = (idx[k] || []).join(','), pv = (k in PS ? PS[k] : (idx[k] || [])).join(',');
        if (v.join(',') === pv) continue;
        if (v.join(',') === df) delete PS[k]; else PS[k] = v; n++;       // เท่าค่าเริ่มต้น = ลบ override · ปิดหมด = เก็บ [] ไว้ชัดเจน
        logs.push({ y: 'pub', k, from: pv, to: v.join(','), by: String(b.by || '').slice(0, 60) });
      }
      await logc(env, ...logs);        // เขียนประวัติครั้งเดียว (เปลี่ยนทีละหลายร้อยช่องจะไม่กินโควตาเขียน KV)
      await env.KV.put('pubsel', JSON.stringify(PS));
      return J({ ok: true, changed: n });
    }
    if (p === '/mark' && req.method === 'POST') {            // เจ้าหน้าที่เขตยืนยันผลตรวจรายช่อง (หน่วย×บัญชี)
      let b; try { b = await req.json(); } catch { return J({ error: 'bad' }, 400); }
      const k = String(b.k || ''); if (!/^\d{10}\|\d{10}$/.test(k)) return J({ error: 'key' }, 400);
      const st = String(b.s || ''); if (st && !['ถูกต้องครบถ้วน','แนบเอกสารไม่ครบถ้วน','ไม่แนบเอกสาร','เอกสารไม่มีลายเซ็นผู้จัดทำ/ผู้รับรอง','ไม่แนบแบบสรุป (สสจ.)','ไม่แนบแบบสรุปรายละเอียดประกอบรายงานการเงิน','กรอกจำนวนเงินไม่ถูกต้อง','ไม่มีรายการบัญชี','อื่น ๆ','แก้ไขเรียบร้อยแล้ว'].includes(st)) return J({ error: 'status' }, 400);
      if (typeof b.base !== 'string') return J({ error: STALE }, 409);
      const cl = (v, n) => String(v ?? '').slice(0, n);
      const r = await store(env).save('mark', k, st ? { s: st, n: cl(b.n, 500), by: cl(b.by, 60) } : null, b.base, { y: 'mark', k, to: st, by: cl(b.by, 60) });
      return r.ok ? J({ ok: true, at: r.at }) : conflict(r.current);
    }
    if (p.startsWith('/file/') && req.method === 'GET') {      // เปิดเอกสารที่อัปไว้ (ต้องล็อกอินเท่านั้น)
      const k = p.slice(6); if (!/^[0-9a-f]{16}$/.test(k)) return J({ error: 'bad' }, 400);
      const buf = await env.KV.get('f:' + k, 'arrayBuffer'); if (!buf) return J({ error: 'ไม่มีไฟล์นี้' }, 404);
      return new Response(buf, { headers: { 'content-type': 'application/pdf', 'content-disposition': 'inline', 'cache-control': 'private, no-store', 'access-control-allow-origin': ORIGIN, 'vary': 'origin', 'x-content-type-options': 'nosniff' } });
    }
    if (p === '/logout' && req.method === 'POST') { const t = (req.headers.get('authorization') || '').replace('Bearer ', ''); await env.KV.delete('sess:' + t); return J({ ok: true }); }
    return J({ error: 'not found' }, 404);
  }
};

// ค่าเริ่มต้นการแสดงกล่องในหน้าสาธารณะ = ทุกกล่องที่มีข้อมูล (pubidx สร้างโดย tools/pub_upload.py) · pubsel = ค่าที่เจ้าหน้าที่เขตแก้ทับรายช่อง (มี [] = ปิด)
// หมวด 7–19: ค่าเริ่มต้นอยู่ในไฟล์ g7box.json ของหน้าเว็บ (ไม่โหลดดัชนีใหญ่ที่นี่ กัน CPU เกินบนแผนฟรี) · ส่งเฉพาะช่องที่เจ้าหน้าที่แก้ทับ ([] = ปิด) · withG ใช้ตอนบันทึกเท่านั้น
const PRI = new Set(['1101020501', '1102010101', '1102010102', '1102010108', '1102050101', '1102050102']);
async function effSel(env, withG) {
  const PS = JSON.parse(await env.KV.get('pubsel') || '{}'), idx = { ...(withG ? JSON.parse(await env.KV.get('pubgidx') || '{}') : {}), ...JSON.parse(await env.KV.get('pubidx') || '{}') }, eff = {};
  for (const k in idx) { const v = k in PS ? PS[k] : idx[k]; if (v && v.length) eff[k] = v; }
  for (const k in PS) if (!(k in idx) && (PS[k].length || !PRI.has(k.slice(11)))) eff[k] = PS[k];
  return { PS, idx, eff };
}

// ยืนยันแล้ว = เจ้าหน้าที่บันทึกผลรายช่อง (marks) หรือตอบช่องนั้นแบบได้ข้อยุติ ; "ให้ AI ดูใหม่ / ต้องถามหน่วยก่อน / หน่วยแก้แล้ว" ยังไม่นับ
async function staffConfirmed(env, k) {
  const { m, a } = await store(env).cell(k);
  return !!m || FINAL.has(a?.a);
}

// หน้าผู้บริหาร: หมวด 1–6 นับจากสถานะตั้งต้นรายช่อง (KV g1base สร้างโดย tools/exec_build.py — อยู่หลัง Worker ไม่อยู่ในหน้าเว็บ) ทับด้วย marks
// หมวด 7–19: ส่งเฉพาะช่องที่ยืนยันแล้ว + ยอดรวมของช่องในไฟล์ Excel (KV g7set = {h: ต้องให้คนตัดสิน, c: AI เห็นว่าผ่าน}) ไม่ส่งว่าช่องไหนอยู่กลุ่มใด
function execStat(M, A, base, set) {
  const Z = () => ({ mk: 0, mf: 0, no: 0, ok: 0, ans: 0, dbt: 0, none: 0 }), tot = Z(), byacc = {}, byprov = {}, pending = [];
  for (const [pv, nm, u, c, b] of base) {
    const m = M[u + '|' + c]?.s, s = !m ? b : m === 'ไม่มีรายการบัญชี' ? 'no' : (m === 'ถูกต้องครบถ้วน' || m === 'แก้ไขเรียบร้อยแล้ว') ? 'mk' : 'mf';
    (byacc[c] ||= Z())[s]++; (byprov[pv] ||= Z())[s]++; tot[s]++; if (s === 'none') pending.push([c, pv, nm]);
  }
  const done = new Set(Object.keys(M).filter(k => !PRI.has(k.slice(11))));
  for (const id in A) { const x = /^G(\d{10})_(\d{10})$/.exec(id); if (x && !PRI.has(x[2]) && FINAL.has(A[id].a)) done.add(x[1] + '|' + x[2]); }
  const n = a => a.filter(k => done.has(k)).length, at = Object.values(M).reduce((a, x) => (x.at > a ? x.at : a), '');
  return { at, g1: base.length ? { tot, byacc, byprov, pending } : null, g7: { done: [...done], h: set.h.length, hd: n(set.h), c: set.c.length, cd: n(set.c) } };
}

// ตรวจรหัสหลังบ้านสำหรับ endpoint ที่อยู่ก่อนด่านล็อกอิน — ใช้ตัวนับ/ล็อกเดียวกับ /login (ห้ามเป็นช่องทางเดารหัสเลี่ยงการล็อก)
async function checkPw(req, env, pwRaw) {
  const ip = req.headers.get('cf-connecting-ip') || 'x';
  if (await count(env, 'rl:' + ip) >= MAX_FAIL || await count(env, 'rl:all') >= GLOBAL_FAIL) return J({ error: 'พยายามผิดหลายครั้ง กรุณารอ 15 นาที' }, 429);
  const pw = String(pwRaw || '').replace(/[\s-]/g, '').slice(0, 64);
  if (!pw || !eq(await pbkdf2(pw, unhex(env.SALT)), env.HASH)) { await bump(env, 'rl:' + ip, WINDOW); await bump(env, 'rl:all', 3600); await new Promise(r => setTimeout(r, 800)); return J({ error: 'รหัสผ่านไม่ถูกต้อง' }, 401); }
  return null;
}
function normPh(x) { let d = String(x || '').replace(/\D/g, ''); if (d.startsWith('66') && d.length === 11) d = '0' + d.slice(2); return d; }
