# -*- coding: utf-8 -*-
"""ชุด 39 ช่อง: ข้อเสนอ "เอกสารไม่มีลายเซ็น" หมวด 7–19 นอกชุด 404 จากตาราง 110 ช่อง (tools/list110.py, SHA256 6c8e4b1f)
ใช้: python tools/bulk_confirm6.py out/bulk1229f <marks.json ปัจจุบัน>   (ต้องมี sheet_live.xlsx ในโฟลเดอร์นั้น และ out/list110.txt)
บันทึกเฉพาะช่องที่ชีตจริงตรงกัน · หมายเหตุ = ข้อสังเกตของ AI (ตัดชื่อบุคคล/ลิงก์ เพราะแสดงหน้าสาธารณะ)"""
import ast, hashlib, json, re, sys
import openpyxl
from openpyxl.utils import column_index_from_string
sys.stdout.reconfigure(encoding='utf-8')
D, MF = sys.argv[1:3]
ST = 'เอกสารไม่มีลายเซ็นผู้จัดทำ/ผู้รับรอง'
PRI = {'1101020501', '1102010101', '1102010102', '1102010108', '1102050101', '1102050102'}
L = open('out/list110.txt', encoding='utf-8').read().rstrip('\n').split('\n')
assert L[-1] == 'SHA256|' + hashlib.sha256('\n'.join(L[:-1]).encode('utf-8')).hexdigest() and L[-1].startswith('SHA256|6c8e4b1f')
T = [x for x in (l.split('|') for l in L[:-1]) if x[4] == ST and x[3] not in PRI and x[5] == 'N']
if len(T) != 39:
    sys.exit(f'หยุด: ได้ {len(T)} ช่อง ไม่ใช่ 39')
src = ast.parse(open('tools/g7_pack.py', encoding='utf-8').read())      # กติกาตัดข้อความชุดเดียวกับกล่องสาธารณะ
want_names = {'URL', 'CUT', 'LREF', 'B64', 'NAME', 'IDNO', 'hits', 'clean'}
body = [n for n in src.body if (isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') in want_names) or (isinstance(n, ast.FunctionDef) and n.name == 'clean')]
g = {'re': re}
exec(compile(ast.Module(body=body, type_ignores=[]), 'g7_pack', 'exec'), g)
DB = json.load(open('out/day1229/doubts_main.json', encoding='utf-8'))
M = json.load(open(MF, encoding='utf-8'))
W = openpyxl.load_workbook(D + '/sheet_live.xlsx', data_only=True)['ตรวจทุกหน่วย']
s = lambda v: '' if v is None else str(v).strip()
sets, skip = [], []
for r, c, name, acc, *_ in T:
    r, j = int(r), column_index_from_string(c)
    assert s(W.cell(5, j).value) == acc
    k = f'{s(W.cell(r, 4).value) or s(W.cell(r, 3).value)}|{acc}'
    v = s(W.cell(r, j).value)
    if k in M:
        skip.append((c + str(r), 'ยืนยันแล้ว ' + M[k]['s']))
    elif v != ST:
        skip.append((c + str(r), 'ชีตเป็น ' + (v or '(ว่าง)')))
    else:
        note = re.sub(r'\s*·\s*(หน้า/ชีต|ลิงก์ต้นฉบับ|หน้า |ชีต ).*$', '', str(DB['g99rev'][k][4]), flags=re.S)
        sets.append({'s': ST, 'n': g['clean'](re.sub(r'https?://\S+', '', note))[:500], 'keys': [k]})
json.dump({'by': 'เขตสุขภาพที่ 1 (ยืนยันเป็นชุด 29 ธ.ค. 2569)', 'sets': sets}, open(D + '/bulk.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('บันทึกได้', len(sets), '| ตัดข้อความ', g['hits'], '| ข้าม', len(skip), skip)
