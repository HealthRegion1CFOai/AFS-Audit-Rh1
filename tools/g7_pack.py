# -*- coding: utf-8 -*-
"""หมวด 7–19 ให้มีข้อมูลช่วยตรวจเหมือนหมวด 1–6 จากข้อมูลที่ดึงไว้แล้ว (ไม่ดาวน์โหลดเอกสาร)
ใช้: python tools/g7_pack.py <โฟลเดอร์ survey> <YYYY-MM-DD> [upload]
  -> DB.subsg (ตารางยอดแยกหมวดย่อย + คำชี้แจงผลต่าง) ใน out/doubts_main.json   (ไม่แตะ DB.subs ของหมวด 1–6)
  -> g7acc.json (หน้าสาธารณะใช้แยก "ไม่มีรายการบัญชี" กับ "ยังไม่ได้ตรวจ")
  -> out/pubg/<code>.json + out/pubgidx.json : กล่องอ่านอย่างเดียว subs + ai (ตัดลิงก์/พาธ/ชื่อบุคคล/คำชี้แจงของหน่วย)
  upload = อัป KV doubts_main, pubg:<code>, pubgidx  (หมวด 1–6 ใช้ key pub:/pubidx เดิม ไม่แตะ)
รันซ้ำได้ ; หลังรัน finalize.py/split_kv.py ต้องรัน g99_pack.py และไฟล์นี้ใหม่"""
import json, glob, os, re, sys, subprocess, shutil, time

sys.stdout.reconfigure(encoding='utf-8')
NS = '826e816bab1f4ef486eb4d52b115dbcf'
SRC, ASOF, UP = sys.argv[1], sys.argv[2], sys.argv[3:] == ['upload']
P = 'out/doubts_main.json'
W = json.load(open('groups18.json', encoding='utf-8'))
ACCS = {g['accs'][0][0] for g in W['g'] if g['no'] > 6} | {x[0] for x in W['fa']} | {x[0] for x in W.get('ex', [])}


def kv(*a):
    r = subprocess.run(['npx', 'wrangler', 'kv', *a, '--namespace-id', NS, '--remote'], cwd='worker', shell=os.name == 'nt', capture_output=True)
    assert r.returncode == 0, r.stderr.decode('utf-8', 'replace')[-500:]
    return r.stdout.decode('utf-8', 'replace')


def norm(s):
    return ' '.join(str(s or '').split())


subs = {}
for f in glob.glob(os.path.join(SRC, '*.json')):
    code = os.path.basename(f)[:-5]
    j = json.load(open(f, encoding='utf-8'))
    rows = j if isinstance(j, list) else list(j.values())
    G = {}
    for r in rows:
        a = r['accountCode'].split('-')[0]
        if a in ACCS:
            G.setdefault(a, []).append(r)
    for a, grp in G.items():
        top = next((r for r in grp if r['accountCode'] == a), None)
        keep = set()
        for r in grp:
            if r['accountCode'] != a and abs(r['amount'] or 0) >= 0.005:
                keep.add(r['accountCode'])
                if r['depth'] == 2:
                    keep.add(r['accountCode'].rsplit('-', 1)[0])
        rs = sorted([r['accountCode'], norm(r['accountName']), r['depth'], round(r['amount'] or 0, 2)] for r in grp if r['accountCode'] in keep)
        dx = norm((top or {}).get('differenceExplanation'))
        dxr = [[r['accountCode'], norm(r['accountName']), norm(r['differenceExplanation'])] for r in grp if r['accountCode'] != a and r.get('differenceExplanation')]
        if not (rs or dx or dxr):
            continue
        c = {'top': round((top or {}).get('amount') or 0, 2), 'ngf': round((top or {}).get('gfmisAmount') or 0, 2),
             'n0': len([r for r in grp if r['accountCode'] != a and r['depth'] == 1]), 'rows': rs, 'asof': ASOF}
        if any(re.search(r'\([+\-]\)', x[1]) for x in rs):
            c['ns'] = 1          # ตารางเคลื่อนไหว (ยกมา/เพิ่ม/ลด) ผลรวมแถวไม่เท่ายอดคงเหลือโดยธรรมชาติ
        if dx:
            c['dx'] = dx
        if dxr:
            c['dxr'] = dxr
        subs[f'{code}|{a}'] = c

D = json.load(open(P, encoding='utf-8'))
if UP:
    base = lambda x: {k: v for k, v in x.items() if k != 'subsg'}
    assert base(json.loads(kv('key', 'get', 'doubts_main'))) == base(D), 'ข้อมูลบนระบบต่างจากไฟล์ในเครื่อง ไม่อัป'
if not os.path.exists('out/doubts_main.bak_before_g7.json'):
    shutil.copy(P, 'out/doubts_main.bak_before_g7.json')
before = {k: v for k, v in D.items() if k != 'subsg'}
D['subsg'] = subs
assert {k: v for k, v in D.items() if k != 'subsg'} == before
json.dump(D, open(P, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# ---- ไฟล์สาธารณะ: บัญชีที่มียอดของแต่ละหน่วย
acc = {}
for k, v in D['g99acc'].items():
    u, a = k.split('|')
    if a in ACCS:
        acc.setdefault(u, [])
        if v[0] != 'no':
            acc[u].append(a)
json.dump({u: sorted(v) for u, v in sorted(acc.items())}, open('g7acc.json', 'w', encoding='utf-8'), separators=(',', ':'))

# ---- กล่องอ่านอย่างเดียวสำหรับหน่วย
URL = re.compile(r'https?://\S+|(?:[A-Za-z]:[\\/]|\\\\)\S+|\S*(?:drive|docs)\.google\S*', re.I)
CUT = [re.compile(r' · ลิงก์ต้นฉบับ:\s*\S+'), re.compile(r'\((?:อีกลิงก์|ลิงก์)[^()]*\)'),
       ]
LREF = re.compile(r'(?:ลิงก์\s*)?\(?\bL\d+(?:\s*[-,]\s*L?\d+)*\b\)?')                 # เลขอ้างอิงลิงก์ภายในของ AI
B64 = re.compile(r'(?<![A-Za-z0-9+/_-])(?=[A-Za-z0-9+/_-]*[A-Za-z])(?=[A-Za-z0-9+/_-]*\d)[A-Za-z0-9+/_-]{16,}={0,2}')   # รหัสไฟล์แนบ
NAME = re.compile(r'(?:นางสาว|นาง|นาย(?!แพทย์|ช่าง|อำเภอ|ก)|น\.ส\.|ด\.ช\.|ด\.ญ\.|ว่าที่\s*ร\.?ต\.?)\s?[ก-๙]{2,}(?:\s[ก-๙]{2,})?')
IDNO = re.compile(r'\b\d{13}\b|\b\d{3}-\d-\d{5}-\d\b|\b0\d{1,2}-\d{3}-\d{4}\b')
hits = {'url': 0, 'name': 0, 'id': 0}


def clean(s):
    if not isinstance(s, str):
        return s
    for x in CUT:
        s = x.sub('', s)
    s = LREF.sub('บางลิงก์', s)
    s = B64.sub('', s)
    for key, rx, rep in (('url', URL, '[ตัดลิงก์]'), ('name', NAME, '[ตัดชื่อ]'), ('id', IDNO, '[ตัดเลข]')):
        s, n = rx.subn(rep, s)
        hits[key] += n
    return s.strip(' ·;')


out = {}
for k, c in subs.items():
    if c['rows']:
        code = k.split('|')[0]
        out.setdefault(code, {}).setdefault(k, {})['subs'] = {
            'top': c['top'], 'ngf': c['ngf'], 'n0': c['n0'], 'asof': ASOF, 'ns': c.get('ns', 0),
            'rows': [[r[0], clean(r[1]), r[2], r[3]] for r in c['rows']]}
for k, v in D['g99rev'].items():
    code, a = k.split('|')
    if a not in ACCS:
        continue
    g = D['g99acc'].get(k) or [None, None, None]
    out.setdefault(code, {}).setdefault(k, {})['ai'] = {
        'v': v[0], 'conf': v[5], 'doc': clean(v[1]), 'found': clean(str(v[2])), 'sign': clean(v[3]), 'note': clean(v[4]), 'afs': g[1], 'ngf': g[2]}

old = {os.path.basename(f) for f in glob.glob('out/pubg/*.json')}
prev = {f: open('out/pubg/' + f, encoding='utf-8').read() for f in old} if os.path.exists('out/pubg_uploaded') else {}
os.makedirs('out/pubg', exist_ok=True)
idx, changed = {}, []
for code, v in out.items():
    s = json.dumps(v, ensure_ascii=False, separators=(',', ':'))
    assert not re.search(r'https?://|drive\.google|[A-Z]:\\\\', s), 'ยังมีลิงก์/พาธใน ' + code
    open(f'out/pubg/{code}.json', 'w', encoding='utf-8').write(s)
    if prev.get(code + '.json') != s:
        changed.append(code)
    for k, b in v.items():
        idx[k] = [t for t in ('subs', 'ai') if t in b]
json.dump(idx, open('out/pubgidx.json', 'w', encoding='utf-8'), separators=(',', ':'))
box = {}          # ค่าเริ่มต้นกล่องที่หน้าเว็บโหลดครั้งเดียว: 1=ตารางยอด 2=ผล AI
for k, v in sorted(idx.items()):
    u, a = k.split('|')
    box.setdefault(u, {})[a] = ('subs' in v) | (('ai' in v) << 1)
json.dump(box, open('g7box.json', 'w', encoding='utf-8'), separators=(',', ':'))
print('subsg', len(subs), '| คำชี้แจง', sum(bool(c.get('dx') or c.get('dxr')) for c in subs.values()),
      '| กล่องสาธารณะ', len(idx), 'ช่อง', len(out), 'หน่วย | ตัดออก', hits, '| doubts_main', os.path.getsize(P) // 1024, 'KB')

if UP:
    if os.path.exists('out/pubg_uploaded'):
        os.remove('out/pubg_uploaded')
    json.dump([{'key': 'pubg:' + c, 'value': open(f'out/pubg/{c}.json', encoding='utf-8').read()} for c in changed],
              open('out/pubg_bulk.json', 'w', encoding='utf-8'), ensure_ascii=False)
    kv('key', 'put', 'doubts_main', '--path', '../out/doubts_main.json')
    if changed:
        kv('bulk', 'put', '../out/pubg_bulk.json')
    kv('key', 'put', 'pubgidx', '--path', '../out/pubgidx.json')
    time.sleep(45)
    ok = json.loads(kv('key', 'get', 'doubts_main')) == D
    ok2 = json.loads(kv('key', 'get', 'pubgidx')) == idx
    c0 = sorted(out)[0]
    ok3 = json.loads(kv('key', 'get', 'pubg:' + c0)) == out[c0]
    print('อัปแล้ว', len(changed), 'หน่วย | ตรวจกลับ doubts_main', ok, 'pubgidx', ok2, 'ตัวอย่าง', c0, ok3)
    if ok and ok2 and ok3:
        open('out/pubg_uploaded', 'w').write('1')
