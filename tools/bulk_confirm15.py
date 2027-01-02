# -*- coding: utf-8 -*-
"""56 ช่องจากชุดอ่านเอกสาร 75 ช่อง ที่ผู้ใช้ใส่ชีตกลางแล้ว 2 ม.ค. 2570 สำหรับ KV คีย์ bulk_20270102b
ใช้: python tools/bulk_confirm15.py out/bulk0102b <public.json ปัจจุบัน>   (ต้องมี sheet_live.xlsx ในโฟลเดอร์นั้น)"""
import json, sys
import openpyxl
from openpyxl.utils.cell import coordinate_from_string as CS
from openpyxl.utils import column_index_from_string as CI
sys.stdout.reconfigure(encoding='utf-8')
D, PF = sys.argv[1:3]
WANT = {'ถูกต้องครบถ้วน': 'AD73 AE73 EL83 ET33 AD104 AE104 AD90 AE90 AE92 AD102 AD97 AE97 AD99 AE99 AE100 CA118 CS118 CY118 AD10 AE10 BR29 BT29 BU29 BW29 BR115 BT115 BU115 BW115 BX115 BZ115 CA115 CC115 CG115 CI115 CJ115 CL115 CP115 CR115 CS115 CU115 CY115 DA115 DN115 DO115 AD8 AE8 AD59 AE60',
        'เอกสารไม่มีลายเซ็นผู้จัดทำ/ผู้รับรอง': 'AJ38 AD23 AE23 AD20 AE20', 'แนบเอกสารไม่ครบถ้วน': 'AD65 AE9', 'ไม่มีรายการบัญชี': 'BV29'}
HOLD = 'AD100 AD64 AE94 AD95 AE55 AE64 AE59 CD30 AD17 AJ37 DX16 DY16 EO45 AE95 AE98 AD55 AD60 AJ59 AD18'
assert {k: len(v.split()) for k, v in WANT.items()} == dict(zip(WANT, (48, 5, 2, 1))) and len(HOLD.split()) == 19
assert not set(HOLD.split()) & {a for v in WANT.values() for a in v.split()}
M = json.load(open(PF, encoding='utf-8'))['marks']
W = openpyxl.load_workbook(D + '/sheet_live.xlsx', data_only=True)['ตรวจทุกหน่วย']
s = lambda v: '' if v is None else str(v).strip()
def key(a):
    c, r = CS(a); j = CI(c)
    return f'{s(W.cell(r, 4).value) or s(W.cell(r, 3).value)}|{s(W.cell(5, j).value)}', s(W.cell(r, j).value)
sets, skip = [], []
for st, t in WANT.items():
    keys = []
    for a in t.split():
        k, v = key(a)
        if k in M: skip.append((a, 'หลังบ้านมีแล้ว ' + M[k]['s']))
        elif v != st: skip.append((a, 'ชีตเป็น ' + (v or '(ว่าง)')))
        else: keys.append(k)
    sets.append({'s': st, 'n': 'ยืนยันตามผลในชีตกลาง (2 ม.ค. 2570)', 'keys': keys})
json.dump({'by': 'เขตสุขภาพที่ 1 (ยืนยันเป็นชุด 2 ม.ค. 2570)', 'sets': sets}, open(D + '/bulk.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
json.dump({a: key(a)[0] for a in HOLD.split()}, open(D + '/hold.json', 'w', encoding='utf-8'))
print('บันทึกได้', sum(len(x['keys']) for x in sets), '| ข้าม', len(skip), skip)
print('19 ช่องที่ไม่แสดง: ในชีต', {a: key(a)[1] or '(ว่าง)' for a in HOLD.split()}, '| บนเว็บแล้ว', [a for a in HOLD.split() if key(a)[0] in M])
