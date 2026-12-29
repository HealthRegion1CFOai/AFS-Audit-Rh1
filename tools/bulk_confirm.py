# -*- coding: utf-8 -*-
"""สร้างไฟล์ผลยืนยันเป็นชุด 29 ธ.ค. 2569 สำหรับ KV คีย์ bulk_20261229 (Worker นำเข้าครั้งเดียว ข้ามช่องที่ยืนยันแล้ว)
ใช้: python tools/bulk_confirm.py out/bulk1229   (อ่าน keys.json ที่เทียบกับชีตจริงแล้ว -> bulk.json)"""
import json, sys
D = sys.argv[1]
K = json.load(open(D + '/keys.json', encoding='utf-8'))
B = {'by': 'เขตสุขภาพที่ 1 (ยืนยันเป็นชุด 29 ธ.ค. 2569)',
     'sets': [{'s': 'ไม่มีรายการบัญชี', 'n': 'ไม่มียอดในข้อมูล 21 ธ.ค.', 'keys': K['n']},
              {'s': 'ถูกต้องครบถ้วน', 'n': 'AI อ่านเอกสาร ไม่มีข้อสังเกต', 'keys': K['A']}]}
all_ = K['n'] + K['A']
assert len(K['n']) == 12881 and len(K['A']) == 2025 and len(set(all_)) == len(all_)
json.dump(B, open(D + '/bulk.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(K['n']), len(K['A']))
