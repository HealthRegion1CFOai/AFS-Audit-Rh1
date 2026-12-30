# -*- coding: utf-8 -*-
"""42 ช่องไฟล์แนบ 0 จาก "อื่น ๆ" เป็น "ไม่แนบเอกสาร" สำหรับ KV คีย์ bulk_20261230b (ต้องรัน tools/list42.py ก่อน)
ใช้: python tools/bulk_confirm11.py out/bulk1230b <marks.json ปัจจุบัน>"""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')
D, MF = sys.argv[1:3]
OLD, NEW, BY = 'อื่น ๆ', 'ไม่แนบเอกสาร', 'เขตสุขภาพที่ 1 (ยืนยันเป็นชุด 29 ธ.ค. 2569)'
L = json.load(open(D + '/list.json', encoding='utf-8'))
assert len(L) == 42
M = json.load(open(MF, encoding='utf-8'))
keys, skip = [], []
for c in L:
    m = M.get(c['k'])
    if not m or m['s'] != OLD or m.get('by') != BY:
        skip.append((c['a'], 'หลังบ้านเป็น ' + (m['s'] + (' (เจ้าหน้าที่บันทึกเอง)' if m.get('by') != BY else '') if m else '(ว่าง)')))
    else:
        keys.append(c['k'])
json.dump({'by': BY, 'sets': [{'from': OLD, 's': NEW, 'n': 'ไม่มีเอกสารแนบใน AFS (ข้อมูล 21 ธ.ค.)', 'keys': keys}]},
          open(D + '/bulk.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('แก้ได้', len(keys), '| ข้าม', len(skip), skip)
