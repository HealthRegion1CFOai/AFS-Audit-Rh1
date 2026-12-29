# -*- coding: utf-8 -*-
"""ชุดแก้ไขบ่าย 29 ธ.ค. 2569 สำหรับ KV คีย์ bulk_20261229b (แก้ 49 ช่อง + เพิ่มหมวด 1–6 ไม่มีรายการบัญชี 230 ช่อง)
ใช้: python tools/bulk_confirm2.py out/bulk1229b   (อ่าน keys.json ที่เทียบกับชีตจริงแล้ว -> bulk.json)"""
import json, sys
D = sys.argv[1]
K = json.load(open(D + '/keys.json', encoding='utf-8'))['ok']
OLD = 'ถูกต้องครบถ้วน'
B = {'by': 'เขตสุขภาพที่ 1 (ยืนยันเป็นชุด 29 ธ.ค. 2569)',
     'sets': [{'from': OLD, 's': 'ไม่แนบเอกสาร', 'n': 'ไม่มีเอกสารแนบใน AFS (ข้อมูล 21 ธ.ค.)', 'keys': list(K['na'].values())},
              {'from': OLD, 's': 'เอกสารไม่มีลายเซ็นผู้จัดทำ/ผู้รับรอง', 'n': 'AI อ่านเอกสาร ผู้จัดทำและผู้ตรวจสอบลงนาม ไม่มีลายเซ็น ผอ.', 'keys': [K['sg']['AH33']]},
              {'from': OLD, 's': 'เอกสารไม่มีลายเซ็นผู้จัดทำ/ผู้รับรอง', 'n': 'AI อ่านเอกสาร มีผู้จัดทำและผู้สอบทาน ไม่มีผู้รับรอง (แบบฟอร์มไม่มีช่อง)', 'keys': [K['sg']['EB61']]},
              {'from': '', 's': 'ไม่มีรายการบัญชี', 'n': 'ยอดเป็นศูนย์หรือว่าง และไม่มีไฟล์แนบ ในข้อมูล 21 ธ.ค.', 'keys': list(K['pa'].values())}]}
a = [k for x in B['sets'] for k in x['keys']]
assert [len(x['keys']) for x in B['sets']] == [47, 1, 1, 230] and len(set(a)) == 279
json.dump(B, open(D + '/bulk.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print([len(x['keys']) for x in B['sets']])
