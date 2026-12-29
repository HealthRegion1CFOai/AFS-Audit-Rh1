# -*- coding: utf-8 -*-
"""ชุด 469 ช่อง (กลุ่ม W + C ตามตารางสถานะ SHA256 592c97ec ยกเว้น DN41 DO41 ED19 M88) สำหรับ KV คีย์ bulk_20261229d
ใช้: python tools/bulk_confirm4.py out/bulk1229d <ok.json ผลอ่านของ AI> <marks.json ปัจจุบัน>
บันทึกเฉพาะช่องที่ชีตจริงตรงกับตาราง · หมายเหตุ = ข้อสังเกตของ AI (ตัดชื่อบุคคล/ลิงก์ เพราะแสดงหน้าสาธารณะ)"""
import ast, json, re, sys, collections
import openpyxl
sys.stdout.reconfigure(encoding='utf-8')
D, OKF, MF = sys.argv[1:4]
ST = {'0': 'ถูกต้องครบถ้วน', '1': 'แนบเอกสารไม่ครบถ้วน', '2': 'ไม่แนบเอกสาร', '3': 'เอกสารไม่มีลายเซ็นผู้จัดทำ/ผู้รับรอง', '8': 'อื่น ๆ'}
# ใช้กติกาตัดข้อความชุดเดียวกับกล่องสาธารณะ (tools/g7_pack.py)
src = ast.parse(open('tools/g7_pack.py', encoding='utf-8').read())
want_names = {'URL', 'CUT', 'LREF', 'B64', 'NAME', 'IDNO', 'hits', 'clean'}
body = [n for n in src.body if (isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') in want_names) or (isinstance(n, ast.FunctionDef) and n.name == 'clean')]
g = {'re': re}
exec(compile(ast.Module(body=body, type_ignores=[]), 'g7_pack', 'exec'), g)
status = json.load(open(D + '/status.json', encoding='utf-8'))
M = json.load(open(MF, encoding='utf-8'))
W = openpyxl.load_workbook(D + '/sheet_live.xlsx', data_only=True)['ตรวจทุกหน่วย']
s = lambda v: '' if v is None else str(v).strip()
sets, skip = [], []
for x in json.load(open(OKF, encoding='utf-8')):
    if x['a'] not in status:
        continue
    u, acc = x['k'].split('|')
    assert s(W.cell(5, x['j']).value) == acc and (s(W.cell(x['r'], 4).value) or s(W.cell(x['r'], 3).value)) == u, x['a']
    st, v = ST[status[x['a']]], s(W.cell(x['r'], x['j']).value)
    if x['k'] in M:
        skip.append((x['a'], 'ยืนยันแล้ว ' + M[x['k']]['s']))
        continue
    if v != st:
        skip.append((x['a'], 'ตาราง ' + st + ' / ชีต ' + (v or '(ว่าง)')))
        continue
    n = g['clean'](x['note'])
    if status[x['a']] == '2':
        n = 'ไม่มีเอกสารแนบใน AFS' + (' · ข้อสังเกต AI: ' + n if n else '')
    sets.append({'s': st, 'n': n[:500], 'keys': [x['k']]})
json.dump({'by': 'เขตสุขภาพที่ 1 (ยืนยันเป็นชุด 29 ธ.ค. 2569)', 'sets': sets}, open(D + '/bulk.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('บันทึกได้', len(sets), dict(collections.Counter(x['s'] for x in sets)), 'ตัดข้อความ', g['hits'])
print('ข้าม', len(skip), skip)
