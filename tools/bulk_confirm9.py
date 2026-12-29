# -*- coding: utf-8 -*-
"""258 ช่อง สำหรับ KV คีย์ bulk_20261229i
ชุด 1 = 225 ช่อง "อื่น ๆ" จาก out/list989/list989.txt (นอกชุด 404 · รหัส N01 หรือ P01 ที่ยอด AFS เป็นศูนย์)
ชุด 2 = 33 ช่องจาก out/list66/list66.txt (ความมั่นใจ "สูง" ยกเว้น M88)
ใช้: python tools/bulk_confirm9.py check
     python tools/bulk_confirm9.py out/bulk1229i <marks.json ปัจจุบัน>   (ต้องมี sheet_live.xlsx ในโฟลเดอร์นั้น)"""
import ast, hashlib, json, re, sys, collections
import openpyxl
from openpyxl.utils import column_index_from_string as CI
sys.stdout.reconfigure(encoding='utf-8')


def verified(path, prefix):
    L = [l for l in open(path, encoding='utf-8').read().split('\n') if l]
    rows = [l for l in L[:-1] if l[0].isdigit() and l.count('|') == 8]
    assert L[-1] == 'SHA256|' + hashlib.sha256('\n'.join(rows).encode('utf-8')).hexdigest() and L[-1].startswith('SHA256|' + prefix), path
    return [l.split('|') for l in rows]


A = [x for x in verified('out/list989/list989.txt', '8248bcf8') if x[7] == 'N' and (x[8] == 'N01' or (x[8] == 'P01' and x[4] != '-' and float(x[4]) == 0))]
B = [x for x in verified('out/list66/list66.txt', 'f7eec83c') if x[6] == 'สูง' and not (x[0] == '88' and x[1] == 'M')]
items = [(int(x[0]), x[1], x[2], 'อื่น ๆ', 1, x[8], '') for x in A] + [(int(x[0]), x[1], x[3], x[5], 2, '', x[8]) for x in B]
items.sort(key=lambda x: (x[0], CI(x[1])))
h = hashlib.sha256('\n'.join(f'{x[0]}|{x[1]}|{x[2]}|{x[3]}' for x in items).encode('utf-8')).hexdigest()
ok = len(items) == 258 and h == '370ceb924e9dff4254aebdfe4fb8ef504acfe3789a2f829f98f26daa7eeab5d0'
print('ชุด 1', len(A), dict(collections.Counter(x[8] for x in A)), '| ชุด 2', len(B), dict(collections.Counter(x[5] for x in B)))
print('รวม', len(items), '| SHA256', h, '| ตรง' if ok else '| ไม่ตรง — หยุด')
if not ok:
    sys.exit(1)
if sys.argv[1] == 'check':
    sys.exit(0)
D, MF = sys.argv[1:3]
src = ast.parse(open('tools/g7_pack.py', encoding='utf-8').read())      # กติกาตัดข้อความชุดเดียวกับกล่องสาธารณะ
names = {'URL', 'CUT', 'LREF', 'B64', 'NAME', 'IDNO', 'hits', 'clean'}
body = [n for n in src.body if (isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') in names) or (isinstance(n, ast.FunctionDef) and n.name == 'clean')]
g = {'re': re}
exec(compile(ast.Module(body=body, type_ignores=[]), 'g7_pack', 'exec'), g)
M = json.load(open(MF, encoding='utf-8'))
W = openpyxl.load_workbook(D + '/sheet_live.xlsx', data_only=True)['ตรวจทุกหน่วย']
s = lambda v: '' if v is None else str(v).strip()
one, sets, skip = [], [], []
for r, c, acc, st, grp, code, why in items:
    j = CI(c)
    assert s(W.cell(5, j).value) == acc
    k = f'{s(W.cell(r, 4).value) or s(W.cell(r, 3).value)}|{acc}'
    v = s(W.cell(r, j).value)
    if k in M:
        skip.append((c + str(r), 'ยืนยันแล้ว ' + M[k]['s']))
    elif v != st:
        skip.append((c + str(r), 'รายการ ' + st + ' / ชีต ' + (v or '(ว่าง)')))
    elif grp == 1:
        one.append(k)
    else:
        pre = '' if why.startswith(('ไม่มีลิงก์', 'ไม่มีแถว')) else 'AI เปิดเอกสารตรวจซ้ำ: '
        sets.append({'s': st, 'n': g['clean'](pre + why)[:500], 'keys': [k]})
sets.insert(0, {'s': 'อื่น ๆ', 'n': 'ยอด AFS ไม่ตรงกับ NGF ต้องกระทบยอดก่อน', 'keys': one})
json.dump({'by': 'เขตสุขภาพที่ 1 (ยืนยันเป็นชุด 29 ธ.ค. 2569)', 'sets': sets}, open(D + '/bulk.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('บันทึกได้ ชุด 1', len(one), 'ชุด 2', len(sets) - 1, '| ข้าม', len(skip), skip[:30], '| ตัดข้อความ', g['hits'])
