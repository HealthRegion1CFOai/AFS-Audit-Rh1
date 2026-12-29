# -*- coding: utf-8 -*-
"""ช่องหมวด 7–19 ของหน่วยเบิกจ่ายใหม่ (แถว 119–121) : พิมพ์ช่องว่างแถว 121 ที่อยู่นอก 145 ช่อง และคัดช่องที่บันทึก "ไม่มีรายการบัญชี" ได้
ใช้: python tools/list439.py <marks.json ปัจจุบัน>   (ต้องมี out/bulk1229e/sheet_live.xlsx)"""
import collections, json, os, sys
import openpyxl
from openpyxl.utils import get_column_letter as CL
from openpyxl.utils.cell import coordinate_from_string, column_index_from_string
sys.stdout.reconfigure(encoding='utf-8', newline='\n')
D = 'out/bulk1229e'
M = json.load(open(sys.argv[1], encoding='utf-8'))
W = openpyxl.load_workbook(D + '/sheet_live.xlsx', data_only=True)['ตรวจทุกหน่วย']
s = lambda v: '' if v is None else str(v).strip()
PRI = {'1101020501', '1102010101', '1102010102', '1102010108', '1102050101', '1102050102'}
G = json.load(open('out/day1229/g7set.json', encoding='utf-8'))
S404 = set(G['h']) | set(G['c'])
DB = json.load(open('out/day1229/doubts_main.json', encoding='utf-8'))
wb = openpyxl.load_workbook(r'D:\OneDrive\AI\AFS\2026-12-29_AFS_พร้อมวาง_AFS_Checklist_เติมไม่มีรายการบัญชี.xlsx', read_only=True)
held = set()
for x in wb['ไม่มียอด_เว้นไว้'].iter_rows(min_row=2, values_only=True):
    if 'แม่สาย' in x[3]:
        held.add(column_index_from_string(coordinate_from_string(x[0])[0]))
assert len(held) == 145
C = openpyxl.load_workbook('D:/OneDrive/AI/AFS/ข้อมูลดิบ_รายงานสรุปรายละเอียดประกอบ_เขต1_15ธค69.xlsx', read_only=True, data_only=True).worksheets[0]
R = [list(r) for r in C.iter_rows(values_only=True)]
col = {str(v).strip(): j for j, v in enumerate(R[5]) if v and str(v).strip().isdigit()}
row = {str(r[1]).strip(): r for r in R[8:] if r[1]}
num = lambda v: 0 if v in (None, '', '—', '-') else float(str(v).replace(',', ''))

def info(u, acc):
    amt = ngf = None
    att = 0
    for sv in ('survey_r2', 'survey_r3', 'survey_r4b', 'survey_r5'):
        p = f'out/{sv}/{u}.json'
        if not os.path.exists(p):
            continue
        j = json.load(open(p, encoding='utf-8'))
        rows = [r for r in (j if isinstance(j, list) else j.values()) if r['accountCode'].split('-')[0] == acc]
        att += sum(len(json.loads(r['attachmentLink'])) for r in rows if r.get('attachmentLink'))
        if sv == 'survey_r5':                                    # ยอดใช้ข้อมูลรอบล่าสุด 21 ธ.ค.
            for r in rows:
                for f in ('amount', 'gfmisAmount'):
                    v = r.get(f)
                    if v is None:
                        continue
                    big = abs(v) >= .005
                    if f == 'amount' and (amt is None or big):
                        amt = v
                    if f == 'gfmisAmount' and (ngf is None or big):
                        ngf = v
    cen = bool(u in col and acc in row and (abs(num(row[acc][col[u]])) >= .005 or abs(num(row[acc][col[u] + 1])) >= .005))
    return amt, ngf, att, cen

keys, skip = [], []
for r, unit in ((119, '2100201142'), (120, '2100201144'), (121, '2100201145')):
    assert (s(W.cell(r, 4).value) or s(W.cell(r, 3).value)) == unit, (r, s(W.cell(r, 3).value), s(W.cell(r, 4).value))
    cols = [j for j in range(12, 165) if s(W.cell(5, j).value) not in PRI]
    assert len(cols) == 147
    if r == 121:
        blank = [j for j in cols if not s(W.cell(r, j).value)]
        print(f'แถว 121 ช่องว่างหมวด 7–19 = {len(blank)} | อยู่นอก 145 ช่อง = {len([j for j in blank if j not in held])}')
        f = lambda v: '-' if v is None else f'{v:.2f}'
        for j in blank:
            if j in held:
                continue
            acc = s(W.cell(5, j).value)
            k = f'{unit}|{acc}'
            a, n, att, cen = info(unit, acc)
            now = M[k]['s'] if k in M else (f"ผล AI {DB['g99rev'][k][0]} (ยังไม่ยืนยัน)" if k in DB['g99rev'] else '-')
            print(f"{CL(j)}|{acc}|{f(a)}|{f(n)}|{'Y' if att else 'N'}|{now}|{'Y' if k in S404 else 'N'}")
        cols = [j for j in cols if j in held]
    for j in cols:
        acc = s(W.cell(5, j).value)
        k = f'{unit}|{acc}'
        a, n, att, cen = info(unit, acc)
        v = s(W.cell(r, j).value)
        why = []
        if abs(a or 0) >= .005 or abs(n or 0) >= .005:
            why.append(f'มียอด AFS {a} NGF {n}')
        if cen:
            why.append('รายงานกลาง 15 ธ.ค. มียอด')
        if att:
            why.append(f'มีเอกสารแนบ {att}')
        if v not in ('', 'ไม่มีรายการบัญชี'):
            why.append('ชีตเป็น ' + v)
        if k in M:
            why.append('ยืนยันแล้ว ' + M[k]['s'])
        if why:
            skip.append((r, CL(j), acc, ' · '.join(why)))
        else:
            keys.append(k)
    print(f'แถว {r} บันทึกได้ {sum(k.startswith(unit) for k in keys)} | ชีตมีค่าแล้ว {sum(bool(s(W.cell(r, j).value)) for j in cols)} | ใน 404 {sum(f"{unit}|{s(W.cell(5, j).value)}" in S404 for j in cols)}')
print('ข้าม', len(skip))
for x in skip:
    print(*x, sep='|')
json.dump({'by': 'เขตสุขภาพที่ 1 (ยืนยันเป็นชุด 29 ธ.ค. 2569)',
           'sets': [{'s': 'ไม่มีรายการบัญชี', 'n': 'ปี 2569 บันทึกบัญชีที่ศูนย์ต้นทุนเดิม', 'keys': keys}]},
          open(D + '/bulk.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('รวมบันทึกได้', len(keys))
