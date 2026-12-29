# -*- coding: utf-8 -*-
"""พิมพ์รายชื่อ 36 ช่องหมวด 7-19 ที่ไม่มียอดแต่เว้นไว้ (ไม่รวม รพ.แม่สาย) และเขียนคีย์ลง out/bulk1229c/list.json
D = มีเอกสารแนบใน AFS, S = บัญชีย่อยมียอด · ข้อมูล AFS รอบ 21 ธ.ค. (out/survey_r5)
ใช้: python tools/list36.py"""
import hashlib, json, os, sys
import openpyxl
from openpyxl.utils.cell import coordinate_from_string, column_index_from_string

sys.stdout.reconfigure(encoding='utf-8', newline='\n')
wb = openpyxl.load_workbook(r'D:\OneDrive\AI\AFS\2026-12-29_AFS_พร้อมวาง_AFS_Checklist_เติมไม่มีรายการบัญชี.xlsx', read_only=True)
T = [x for x in wb['ไม่มียอด_เว้นไว้'].iter_rows(min_row=2, values_only=True) if 'แม่สาย' not in x[3]]
f = lambda v: '-' if v is None else f'{v:.2f}'
total = lambda rows, k: sum(r[k] for r in rows if r.get(k) is not None) if any(r.get(k) is not None for r in rows) else None
lines, cells = [], []
for x in T:
    addr, unit, name, acc, why = x[0], x[2], x[3], x[4], x[7]
    col, row = coordinate_from_string(addr)
    j = json.load(open(f'out/survey_r5/{unit}.json', encoding='utf-8'))
    R = [r for r in (j if isinstance(j, list) else j.values()) if r['accountCode'].split('-')[0] == acc]
    parent = [r for r in R if r['accountCode'] == acc]
    subs = [r for r in R if r['accountCode'] != acc]
    nz = [r for r in subs if abs(r.get('amount') or 0) >= .005 or abs(r.get('gfmisAmount') or 0) >= .005]
    sub = ','.join(f"{r['accountCode'].split('-')[1]}={f(r.get('amount'))}" for r in nz) if nz else f(total(subs, 'amount'))
    g = 'S' if 'บัญชีย่อย' in why else 'D'
    assert (g == 'S') == bool(nz) and (g == 'S' or 'เอกสารแนบ' in why), (addr, why)
    lines.append(f"{row}|{col}|{name}|{acc}|{g}|{f(total(parent, 'amount'))}|{f(total(parent, 'gfmisAmount'))}|{sub}")
    cells.append({'a': addr, 'r': row, 'j': column_index_from_string(col), 'k': f'{unit}|{acc}', 'g': g})
assert len(cells) == 36 and sum(c['g'] == 'S' for c in cells) == 4
print('\n'.join(lines))
print('SHA256|' + hashlib.sha256('\n'.join(lines).encode('utf-8')).hexdigest())
os.makedirs('out/bulk1229c', exist_ok=True)
json.dump(cells, open('out/bulk1229c/list.json', 'w', encoding='utf-8'), ensure_ascii=False)
