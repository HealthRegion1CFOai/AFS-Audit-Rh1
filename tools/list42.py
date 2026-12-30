# -*- coding: utf-8 -*-
"""ช่องในชุด "อื่น ๆ" 225 ช่อง (bulk_20261229i ชุด 1) ที่มีไฟล์แนบ 0 ไฟล์ : พิมพ์รายชื่อ และเขียน out/bulk1230b/list.json
ใช้: python tools/list42.py   (ต้องมี out/bulk1230b/sheet_live.xlsx)"""
import hashlib, json, sys
import openpyxl
from openpyxl.utils import column_index_from_string as CI
sys.stdout.reconfigure(encoding='utf-8', newline='\n')
one = set(json.load(open('out/bulk1229i/bulk.json', encoding='utf-8'))['sets'][0]['keys'])
assert len(one) == 225
L = [l.split('|') for l in open('out/list989/list989.txt', encoding='utf-8').read().split('\n') if l.count('|') == 8 and l[0].isdigit()]
W = openpyxl.load_workbook('out/bulk1230b/sheet_live.xlsx', data_only=True)['ตรวจทุกหน่วย']
s = lambda v: '' if v is None else str(v).strip()
NAME = {r['cc'] or r['disb']: r['name'] for r in json.load(open('sheet.json', encoding='utf-8'))['rows']}
out, lines, seen = [], [], 0
for x in sorted(L, key=lambda x: (int(x[0]), CI(x[1]))):
    r, j, acc = int(x[0]), CI(x[1]), x[2]
    u = s(W.cell(r, 4).value) or s(W.cell(r, 3).value)
    k = f'{u}|{acc}'
    if k not in one:
        continue
    seen += 1
    assert s(W.cell(5, j).value) == acc
    d = json.load(open(f'out/survey_r5/{u}.json', encoding='utf-8'))
    nf = sum(len(json.loads(y['attachmentLink'])) for y in (d if isinstance(d, list) else d.values()) if y['accountCode'].split('-')[0] == acc and y.get('attachmentLink'))
    assert str(nf) == x[6], (k, nf, x[6])
    if nf == 0:
        a = x[1] + x[0]
        lines.append(f"{a}|{NAME[u]}|{acc}|{nf}|{x[4]}|{s(W.cell(r, j).value) or '(ว่าง)'}")
        out.append({'a': a, 'k': k, 'afs': x[4], 'ngf': x[5], 'code': x[8]})
assert seen == 225
print('\n'.join(lines))
print('รวม', len(lines), 'ช่อง | SHA256', hashlib.sha256('\n'.join(lines).encode('utf-8')).hexdigest())
z = [c for c in out if c['afs'] in ('0.00', '-')]
print('ยอด AFS ศูนย์', len(z), '| ในนั้น NGF ไม่เป็นศูนย์', sum(c['ngf'] not in ('0.00', '-') for c in z), '| รหัสเดิม', {k: sum(c['code'] == k for c in out) for k in ('N01', 'P01')})
json.dump(out, open('out/bulk1230b/list.json', 'w', encoding='utf-8'), ensure_ascii=False)
