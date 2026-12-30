# -*- coding: utf-8 -*-
"""12 ช่องจากผลตรวจเอกสาร 210 ช่อง ที่ใส่ในชีตแล้ว 30 ธ.ค. สำหรับ KV คีย์ bulk_20261230d
ใช้: python tools/bulk_confirm13.py out/bulk1230d <marks.json>"""
import ast, collections, hashlib, json, re, sys
import openpyxl
from openpyxl.utils import column_index_from_string as CI
sys.stdout.reconfigure(encoding='utf-8')
WANT = {'ถูกต้องครบถ้วน': 'L33 L46 L96', 'แนบเอกสารไม่ครบถ้วน': 'AD11 AE11 AD12 AE12 AE13 AD25 AE25 AE28', 'อื่น ๆ': 'AB24'}
want = {a: st for st, t in WANT.items() for a in t.split()}
assert len(want) == 12
L = [l for l in open('out/list210/list210.txt', encoding='utf-8').read().split('\n') if l]
assert L[-1] == 'SHA256|' + hashlib.sha256('\n'.join(L[:-1]).encode('utf-8')).hexdigest() and L[-1].startswith('SHA256|c3f0be9d')
rows = {x[1] + x[0]: x for x in (l.split('|') for l in L[:-1])}
diff = [(a, st, rows[a][5] if a in rows else '(ไม่อยู่ใน 210)') for a, st in want.items() if a not in rows or rows[a][5] != st]
print('12 ช่อง เทียบผล 210 ช่อง ต่าง', len(diff), diff)
if diff:
    sys.exit(1)
src = ast.parse(open('tools/g7_pack.py', encoding='utf-8').read())      # กติกาตัดข้อความชุดเดียวกับกล่องสาธารณะ
names = {'URL', 'CUT', 'LREF', 'B64', 'NAME', 'IDNO', 'hits', 'clean'}
body = [n for n in src.body if (isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') in names) or (isinstance(n, ast.FunctionDef) and n.name == 'clean')]
g = {'re': re}
exec(compile(ast.Module(body=body, type_ignores=[]), 'g7_pack', 'exec'), g)
note = {a: (g['clean']('AI เปิดเอกสารตรวจซ้ำ: ' + rows[a][8]) + (' · ผอ. ลงนาม นับว่ามีผู้รับรอง (เกณฑ์ 30 ธ.ค.)' if 'ไม่มีป้ายผู้รับรอง' in rows[a][8] else ''))[:500] for a in want}
if sys.argv[1] == 'check':
    for a in sorted(want, key=lambda a: (int(rows[a][0]), CI(rows[a][1]))):
        print(a, rows[a][6], rows[a][7], note[a][26:])
    print('ตัดข้อความ', g['hits'])
    sys.exit(0)
D, MF = sys.argv[1:3]
M = json.load(open(MF, encoding='utf-8'))
W = openpyxl.load_workbook(D + '/sheet_live.xlsx', data_only=True)['ตรวจทุกหน่วย']
s = lambda v: '' if v is None else str(v).strip()
sets, skip = [], []
for a, st in want.items():
    r, j, acc = int(rows[a][0]), CI(rows[a][1]), rows[a][3]
    assert s(W.cell(5, j).value) == acc
    k = f'{s(W.cell(r, 4).value) or s(W.cell(r, 3).value)}|{acc}'
    v = s(W.cell(r, j).value)
    if k in M:
        skip.append((a, 'ยืนยันแล้ว ' + M[k]['s']))
    elif v != st:
        skip.append((a, 'รายการ ' + st + ' / ชีต ' + (v or '(ว่าง)')))
    else:
        sets.append({'s': st, 'n': note[a], 'keys': [k]})
json.dump({'by': 'เขตสุขภาพที่ 1 (ยืนยันเป็นชุด 29 ธ.ค. 2569)', 'sets': sets}, open(D + '/bulk.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('บันทึกได้', len(sets), dict(collections.Counter(x['s'] for x in sets)), '| ข้าม', len(skip), skip)
