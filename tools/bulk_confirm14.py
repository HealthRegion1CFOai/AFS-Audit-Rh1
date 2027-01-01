# -*- coding: utf-8 -*-
"""16 ช่องที่ผู้ใช้สั่งให้แสดงตามชีตกลาง 2 ม.ค. 2570 สำหรับ KV คีย์ bulk_20270102
ใช้: python tools/bulk_confirm14.py out/bulk0102 <public.json ปัจจุบัน>   (ต้องมี sheet_live.xlsx ในโฟลเดอร์นั้น)"""
import json, sys
import openpyxl
from openpyxl.utils.cell import coordinate_from_string as CS
from openpyxl.utils import column_index_from_string as CI
sys.stdout.reconfigure(encoding='utf-8')
D, PF = sys.argv[1:3]
WANT = {'ถูกต้องครบถ้วน': 'AB21 AB26 AD103 DO16 AB18 AB53 AH80 ER93 AB94 AQ113 AR113 CP121',
        'แนบเอกสารไม่ครบถ้วน': 'AE103 AE65', 'เอกสารไม่มีลายเซ็นผู้จัดทำ/ผู้รับรอง': 'CP72 CR72'}
M = json.load(open(PF, encoding='utf-8'))['marks']
W = openpyxl.load_workbook(D + '/sheet_live.xlsx', data_only=True)['ตรวจทุกหน่วย']
s = lambda v: '' if v is None else str(v).strip()
sets, skip = [], []
for st, t in WANT.items():
    keys = []
    for a in t.split():
        c, r = CS(a); j = CI(c)
        k = f'{s(W.cell(r, 4).value) or s(W.cell(r, 3).value)}|{s(W.cell(5, j).value)}'
        v = s(W.cell(r, j).value)
        if k in M: skip.append((a, 'หลังบ้านมีแล้ว ' + M[k]['s']))
        elif v != st: skip.append((a, 'ชีตเป็น ' + (v or '(ว่าง)')))
        else: keys.append(k)
    sets.append({'s': st, 'n': 'ยืนยันตามผลในชีตกลาง (2 ม.ค. 2570)', 'keys': keys})
json.dump({'by': 'เขตสุขภาพที่ 1 (ยืนยันเป็นชุด 2 ม.ค. 2570)', 'sets': sets}, open(D + '/bulk.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('บันทึกได้', sum(len(x['keys']) for x in sets), '| ข้าม', len(skip), skip)
