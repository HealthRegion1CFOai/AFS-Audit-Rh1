# -*- coding: utf-8 -*-
"""273 ช่องเป็น "ไม่แนบเอกสาร" สำหรับ KV คีย์ bulk_20261229h : จาก out/list989/list989.txt (SHA256 8248bcf8)
แถวรหัส P01 · ไฟล์แนบ 0 · นอกชุด 404 · ยอด AFS ไม่เป็นศูนย์
ใช้: python tools/bulk_confirm8.py check                               (ตรวจรายการอย่างเดียว)
     python tools/bulk_confirm8.py out/bulk1229h <marks.json ปัจจุบัน>   (ต้องมี sheet_live.xlsx ในโฟลเดอร์นั้น)"""
import hashlib, json, sys
import openpyxl
from openpyxl.utils import column_index_from_string
sys.stdout.reconfigure(encoding='utf-8')
L = [l for l in open('out/list989/list989.txt', encoding='utf-8').read().split('\n') if l]
rows = [l.split('|') for l in L if l.count('|') == 8 and l[0].isdigit()]
assert L[-1] == 'SHA256|' + hashlib.sha256('\n'.join('|'.join(x) for x in rows).encode('utf-8')).hexdigest() and L[-1].startswith('SHA256|8248bcf8')
T = sorted((x for x in rows if x[8] == 'P01' and x[6] == '0' and x[7] == 'N' and x[4] not in ('-', '') and float(x[4]) != 0),
           key=lambda x: (int(x[0]), column_index_from_string(x[1])))
h = hashlib.sha256('\n'.join(f'{x[0]}|{x[1]}|{x[2]}' for x in T).encode('utf-8')).hexdigest()
ok = len(T) == 273 and h == 'f84530711a8459bb8f8e3d9706e9603deade6af34c2228f2735491337801ddd5'
print('ช่อง', len(T), '| SHA256', h, '| ตรง' if ok else '| ไม่ตรง — หยุด')
if not ok:
    sys.exit(1)
if sys.argv[1] == 'check':
    sys.exit(0)
D, MF = sys.argv[1:3]
ST = 'ไม่แนบเอกสาร'
M = json.load(open(MF, encoding='utf-8'))
W = openpyxl.load_workbook(D + '/sheet_live.xlsx', data_only=True)['ตรวจทุกหน่วย']
s = lambda v: '' if v is None else str(v).strip()
keys, skip = [], []
for x in T:
    r, j = int(x[0]), column_index_from_string(x[1])
    assert s(W.cell(5, j).value) == x[2]
    k = f'{s(W.cell(r, 4).value) or s(W.cell(r, 3).value)}|{x[2]}'
    v = s(W.cell(r, j).value)
    if k in M:
        skip.append((x[1] + x[0], 'ยืนยันแล้ว ' + M[k]['s']))
    elif v != ST:
        skip.append((x[1] + x[0], 'ชีตเป็น ' + (v or '(ว่าง)')))
    else:
        keys.append(k)
json.dump({'by': 'เขตสุขภาพที่ 1 (ยืนยันเป็นชุด 29 ธ.ค. 2569)', 'sets': [{'s': ST, 'n': 'ไม่มีเอกสารแนบใน AFS (ข้อมูล 21 ธ.ค.)', 'keys': keys}]},
          open(D + '/bulk.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('บันทึกได้', len(keys), '| ข้าม', len(skip), skip[:20])
