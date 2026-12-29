# -*- coding: utf-8 -*-
"""แก้ 6 ช่อง สสจ.เชียงใหม่ (BW7 CF7 CL7 CX7 DA7 DJ7) จาก "ไม่มีลายเซ็น" เป็น "ไม่แนบเอกสาร" สำหรับ KV คีย์ bulk_20261229g
ใช้: python tools/bulk_confirm7.py out/bulk1229g <marks.json ปัจจุบัน>   (ต้องมี sheet_live.xlsx ในโฟลเดอร์นั้น)"""
import json, sys
import openpyxl
from openpyxl.utils import column_index_from_string
sys.stdout.reconfigure(encoding='utf-8')
D, MF = sys.argv[1:3]
OLD, NEW, BY = 'เอกสารไม่มีลายเซ็นผู้จัดทำ/ผู้รับรอง', 'ไม่แนบเอกสาร', 'เขตสุขภาพที่ 1 (ยืนยันเป็นชุด 29 ธ.ค. 2569)'
M = json.load(open(MF, encoding='utf-8'))
W = openpyxl.load_workbook(D + '/sheet_live.xlsx', data_only=True)['ตรวจทุกหน่วย']
s = lambda v: '' if v is None else str(v).strip()
survey = json.load(open('out/survey_r5/2100200154.json', encoding='utf-8'))
survey = survey if isinstance(survey, list) else list(survey.values())
keys, skip = [], []
for c in 'BW CF CL CX DA DJ'.split():
    j = column_index_from_string(c)
    acc = s(W.cell(5, j).value)
    k = f"{s(W.cell(7, 4).value) or s(W.cell(7, 3).value)}|{acc}"
    assert k.startswith('2100200154|')
    att = sum(len(json.loads(r['attachmentLink'])) for r in survey if r['accountCode'].split('-')[0] == acc and r.get('attachmentLink'))
    m, v = M.get(k), s(W.cell(7, j).value)
    if not m or m['s'] != OLD or m['by'] != BY:
        skip.append((c + '7', 'หลังบ้านเป็น ' + (f"{m['s']} โดย {m['by']}" if m else '(ว่าง)')))
    elif v != NEW:
        skip.append((c + '7', 'ชีตเป็น ' + (v or '(ว่าง)')))
    elif att:
        skip.append((c + '7', f'มีไฟล์แนบ {att}'))
    else:
        keys.append(k)
json.dump({'by': BY, 'sets': [{'from': OLD, 's': NEW, 'n': 'ไม่มีเอกสารแนบใน AFS (ข้อมูล 21 ธ.ค.)', 'keys': keys}]},
          open(D + '/bulk.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('แก้ได้', len(keys), 'ข้าม', len(skip), skip)
