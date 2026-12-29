# -*- coding: utf-8 -*-
"""ชุด 36 ช่องหมวด 7–19 ที่ไม่มียอด (ยกเว้น รพ.แม่สาย) เป็น "ไม่มีรายการบัญชี" สำหรับ KV คีย์ bulk_20261229c
ใช้: python tools/list36.py แล้ว python tools/bulk_confirm3.py out/bulk1229c [ไฟล์ marks.json ปัจจุบัน]
ข้ามช่องที่ชีตจริงมีค่าอื่น หรือยืนยันในหลังบ้านแล้ว"""
import json, sys
import openpyxl
sys.stdout.reconfigure(encoding='utf-8')
D, M = sys.argv[1], json.load(open(sys.argv[2], encoding='utf-8'))
ST = 'ไม่มีรายการบัญชี'
W = openpyxl.load_workbook(D + '/sheet_live.xlsx', data_only=True)['ตรวจทุกหน่วย']
s = lambda v: '' if v is None else str(v).strip()
keys, skip = {'D': [], 'S': []}, []
for c in json.load(open(D + '/list.json', encoding='utf-8')):
    u, acc = c['k'].split('|')
    assert s(W.cell(5, c['j']).value) == acc and (s(W.cell(c['r'], 4).value) or s(W.cell(c['r'], 3).value)) == u, c
    v = s(W.cell(c['r'], c['j']).value)
    if c['k'] in M:
        skip.append((c['a'], 'ยืนยันแล้ว ' + M[c['k']]['s']))
    elif v not in ('', ST):
        skip.append((c['a'], 'ชีตเป็น ' + v))
    else:
        keys[c['g']].append(c['k'])
B = {'by': 'เขตสุขภาพที่ 1 (ยืนยันเป็นชุด 29 ธ.ค. 2569)',
     'sets': [{'s': ST, 'n': 'มีเอกสารแนบใน AFS แต่ไม่มียอดในข้อมูล 21 ธ.ค.', 'keys': keys['D']},
              {'s': ST, 'n': 'ยอดบัญชีเป็นศูนย์ บัญชีย่อยมียอดบวกและลบหักกลบกัน (ข้อมูล 21 ธ.ค.)', 'keys': keys['S']}]}
json.dump(B, open(D + '/bulk.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('D', len(keys['D']), 'S', len(keys['S']), 'ข้าม', len(skip), skip)
