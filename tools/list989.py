# -*- coding: utf-8 -*-
"""พิมพ์ช่องว่างในชีตจริงที่ AI ยังสรุปไม่ได้ พร้อมรหัสสาเหตุ (อ่านอย่างเดียว ข้อมูล AFS 21 ธ.ค. + ผลเดิม)
ใช้: python tools/list989.py            (เขียนผลเต็มลง out/list989/list989.txt และสรุปจำนวน)
     python tools/list989.py A B        (พิมพ์บรรทัดตารางที่ A ถึง B-1)
ต้องมี out/list989/sheet_live.xlsx"""
import collections, hashlib, json, os, sys
import openpyxl
from openpyxl.utils import get_column_letter as CL
sys.stdout.reconfigure(encoding='utf-8', newline='\n')
W = openpyxl.load_workbook('out/list989/sheet_live.xlsx', data_only=True)['ตรวจทุกหน่วย']
s = lambda v: '' if v is None else str(v).strip()
wb = openpyxl.load_workbook(r'D:\OneDrive\AI\AFS\2026-12-29_AFS_พร้อมวาง_AFS_Checklist_เติมไม่มีรายการบัญชี.xlsx', read_only=True)
AI = {x[0] for x in wb['AIเลือก_ยังไม่ยืนยัน'].iter_rows(min_row=2, values_only=True)}
NS = {x[0]: str(x[7] or '') for x in wb['ยังไม่มีสถานะ'].iter_rows(min_row=2, values_only=True)}
G = json.load(open('out/day1229/g7set.json', encoding='utf-8'))
S404 = set(G['h']) | set(G['c'])
R66 = {c['a'] for c in json.load(open('out/bulk1229g/cells66.json', encoding='utf-8'))}
WG = json.load(open('groups18.json', encoding='utf-8'))
NO = {a: i for i, a in enumerate(('1101020501', '1102010101', '1102010102', '1102010108', '1102050101', '1102050102'), 1)}
for g in WG['g']:
    if g['no'] > 6:
        NO[g['accs'][0][0]] = g['no']
for no, k in ((18, 'fa'), (19, 'ex')):
    for c, _ in WG[k]:
        NO[c] = no
LEGEND = {
    'P01': 'ยังไม่มีผล AI ของช่องนี้ และข้อมูล 21 ธ.ค. ไม่มีไฟล์แนบในบัญชีนี้ (สาเหตุที่ไม่มีผล AI: ไม่ทราบ)',
    'P02': 'ยังไม่มีผล AI ของช่องนี้ แม้ข้อมูล 21 ธ.ค. มีไฟล์แนบ (สาเหตุ: ไม่ทราบ)',
    'P03': 'ยังไม่มีข้อเสนอของช่องนี้ (สาเหตุ: ไม่ทราบ)',
    'N01': 'เอกสารตรง AFS แต่ AFS ต่างจาก NGF ต้องกระทบยอด',
    'N02': 'AFS ตรง NGF แต่เอกสารของหน่วยแสดงยอดอื่น',
    'S01': 'ยอดตรง แต่ยังยืนยันลายมือชื่อไม่ได้',
    'U01': 'AI ไม่มั่นใจ (ผลเบื้องต้น: ผ่านมีข้อสังเกต)',
    'U02': 'AI ไม่มั่นใจ (ผลเบื้องต้น: พบข้อบกพร่อง)',
    'U03': 'พบข้อบกพร่อง แต่จัดเข้าสถานะใดสถานะหนึ่งยังไม่ได้',
    'U04': 'AI อ่านแต่ละรอบได้ผลไม่ตรงกัน',
    'D01': 'รอบก่อนไม่พบไฟล์ แต่ข้อมูลล่าสุดมีลิงก์ รอตรวจ',
    'D02': 'ข้อมูลเปลี่ยนหลังตรวจ',
    'O01': 'เปิดเอกสารไม่ได้: มีแต่ลิงก์ชนิดอื่น/ไฟล์ในระบบ AFS',
    'O02': 'เปิดเอกสารไม่ได้: ต้องมีสิทธิ์ / ไม่พบไฟล์ / โฟลเดอร์เปิดไม่ได้',
    'O03': 'บางลิงก์เปิดได้แต่ไม่พบยอด และบางลิงก์เปิดไม่ได้',
    'X01': 'เอกสารที่พบไม่ใช่ยอดคงเหลือของบัญชีนี้โดยตรง',
    'X02': 'เอกสารอาจไม่ใช่ของงวดหรือบัญชีนี้',
    'Q01': 'รอสอบถามกองคลัง',
}
PREFIX = (('เอกสารตรง AFS แต่ AFS ต่างจาก NGF', 'N01'), ('AFS ตรง NGF แต่เอกสาร', 'N02'), ('ยอดตรง แต่ยังยืนยันลายมือชื่อไม่ได้', 'S01'),
          ('AI ไม่มั่นใจ (ผลเบื้องต้น: ผ่าน', 'U01'), ('AI ไม่มั่นใจ (ผลเบื้องต้น: พบ', 'U02'), ('พบข้อบกพร่อง แต่จัดเข้า', 'U03'), ('AI อ่านแต่ละรอบ', 'U04'),
          ('รอบก่อนไม่พบไฟล์', 'D01'), ('ข้อมูลเปลี่ยนหลังตรวจ', 'D02'), ('เอกสารที่พบไม่ใช่ยอด', 'X01'), ('เอกสารอาจไม่ใช่', 'X02'), ('รอสอบถามกองคลัง', 'Q01'),
          ('ยังไม่มีข้อเสนอ', 'P03'))
cache = {}


def rows_of(u, acc):
    if u not in cache:
        p = f'out/survey_r5/{u}.json'
        d = None
        if os.path.exists(p):
            j = json.load(open(p, encoding='utf-8'))
            d = collections.defaultdict(list)
            for r in (j if isinstance(j, list) else j.values()):
                d[r['accountCode'].split('-')[0]].append(r)
        cache[u] = d
    return cache[u]


def amt(rows, acc, f):
    base = [r for r in rows if r['accountCode'] == acc and r.get(f) is not None]
    src = base or [r for r in rows if r['accountCode'] != acc and r.get(f) is not None]
    return f'{sum(r[f] for r in src):.2f}' if src else '-'


lines, in404 = [], collections.Counter()
for r in range(7, 122):
    u = s(W.cell(r, 4).value) or s(W.cell(r, 3).value)
    for j in range(12, 165):
        if s(W.cell(r, j).value):
            continue
        a, acc = f'{CL(j)}{r}', s(W.cell(5, j).value)
        k = f'{u}|{acc}'
        if (k in S404 and a in AI) or a in R66:
            continue
        d = rows_of(u, acc)
        rows = (d or {}).get(acc, [])
        nf = '-' if d is None else sum(len(json.loads(x['attachmentLink'])) for x in rows if x.get('attachmentLink'))
        t = NS.get(a)
        if t is None:
            code = 'ไม่ทราบ'
        elif t.startswith('ยังไม่มีผล AI'):
            code = 'P02' if nf not in ('-', 0) else 'P01'
        elif t.startswith('เปิดเอกสารไม่ได้'):
            code = 'O03' if 'ไม่พบยอด' in t else 'O01' if 'ในระบบ AFS' in t else 'O02'
        else:
            code = next((c for p, c in PREFIX if t.startswith(p)), 'ไม่ทราบ')
        y = 'Y' if k in S404 else 'N'
        in404[(code, y)] += 1
        lines.append(f"{r}|{CL(j)}|{acc}|{NO[acc]}|{amt(rows, acc, 'amount')}|{amt(rows, acc, 'gfmisAmount')}|{nf}|{y}|{code}")
sha = 'SHA256|' + hashlib.sha256('\n'.join(lines).encode('utf-8')).hexdigest()
legend = ['รหัสสาเหตุ (ตามข้อความในผลเดิม):'] + [f'{k} = {v}' for k, v in LEGEND.items()] + ['คอลัมน์: เลขแถว|คอลัมน์|รหัสบัญชี|หมวด|ยอด AFS|ยอด NGF|จำนวนไฟล์แนบ|อยู่ในชุด 404|รหัสสาเหตุ']
if len(sys.argv) > 2:
    a, b = int(sys.argv[1]), int(sys.argv[2])
    if a == 0:
        print('\n'.join(legend))
    print('\n'.join(lines[a:b]))
    if b >= len(lines):
        print(sha)
else:
    open('out/list989/list989.txt', 'w', encoding='utf-8', newline='\n').write('\n'.join(legend + lines + [sha]) + '\n')
    print('ช่อง', len(lines), '| อยู่ในชุด 404', sum(v for (c, y), v in in404.items() if y == 'Y'), '|', sha)
    for c in list(LEGEND) + ['ไม่ทราบ']:
        n = in404[(c, 'Y')] + in404[(c, 'N')]
        if n:
            print(c, n, '| ใน 404', in404[(c, 'Y')])
    print('หมวด 1–6', sum(int(l.split('|')[3]) <= 6 for l in lines))
