# -*- coding: utf-8 -*-
"""คืน 30 ช่อง (AFS เป็นศูนย์ แต่ NGF มียอด) จาก "ไม่แนบเอกสาร" เป็น "อื่น ๆ" สำหรับ KV คีย์ bulk_20261230c
ใช้: python tools/bulk_confirm12.py out/bulk1230c <marks.json ปัจจุบัน>   (ต้องมี sheet_live.xlsx ในโฟลเดอร์นั้น)"""
import json, sys
import openpyxl
from openpyxl.utils.cell import coordinate_from_string
from openpyxl.utils import column_index_from_string as CI
sys.stdout.reconfigure(encoding='utf-8')
D, MF = sys.argv[1:3]
OLD, NEW, BY = 'ไม่แนบเอกสาร', 'อื่น ๆ', 'เขตสุขภาพที่ 1 (ยืนยันเป็นชุด 29 ธ.ค. 2569)'
ROWS = {30: 'EG EK EW FE FF', 36: 'AY BA BB BD BU BW CP CR DN DO ED', 38: 'AG AL AT EG EJ EL EM EO ET EU EW FE FF', 121: 'CR'}
want = [c + str(r) for r, t in ROWS.items() for c in t.split()]
L = {c['a']: c for c in json.load(open('out/bulk1230b/list.json', encoding='utf-8'))}
zero = {a for a, c in L.items() if c['afs'] in ('0.00', '-')}
assert len(want) == 30 and set(want) == zero, ('รายชื่อไม่ตรงกับช่อง AFS ศูนย์', set(want) ^ zero)
assert all(L[a]['ngf'] not in ('0.00', '-') for a in want)
M = json.load(open(MF, encoding='utf-8'))
W = openpyxl.load_workbook(D + '/sheet_live.xlsx', data_only=True)['ตรวจทุกหน่วย']
s = lambda v: '' if v is None else str(v).strip()
keys, skip = [], []
for a in want:
    col, r = coordinate_from_string(a)
    k, m, v = L[a]['k'], M.get(L[a]['k']), s(W.cell(r, CI(col)).value)
    if not m or m['s'] != OLD or m.get('by') != BY:
        skip.append((a, 'หลังบ้านเป็น ' + (m['s'] if m else '(ว่าง)')))
    elif v != NEW:
        skip.append((a, 'ชีตเป็น ' + (v or '(ว่าง)')))
    else:
        keys.append(k)
rest = [a for a in L if a not in zero]
sv = {a: s(W.cell(coordinate_from_string(a)[1], CI(coordinate_from_string(a)[0])).value) for a in rest}
json.dump({'by': BY, 'sets': [{'from': OLD, 's': NEW, 'n': 'ยอด AFS ไม่ตรงกับ NGF ต้องกระทบยอดก่อน', 'keys': keys}]},
          open(D + '/bulk.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('คืนได้', len(keys), '| ข้าม', len(skip), skip)
print('อีก 12 ช่อง: หลังบ้าน', sorted({M[L[a]['k']]['s'] for a in rest}), '| ชีต', {v: sum(x == v for x in sv.values()) for v in set(sv.values())})
