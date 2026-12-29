# -*- coding: utf-8 -*-
"""พิมพ์ช่องที่ AI เสนอสถานะที่ต้องแก้ไขและยังไม่ยืนยัน (อ่านอย่างเดียว)
ใช้: python tools/list110.py"""
import hashlib, json, re, sys
import openpyxl
from openpyxl.utils.cell import coordinate_from_string
sys.stdout.reconfigure(encoding='utf-8', newline='\n')
wb = openpyxl.load_workbook(r'D:\OneDrive\AI\AFS\2026-12-29_AFS_พร้อมวาง_AFS_Checklist_เติมไม่มีรายการบัญชี.xlsx', read_only=True)
G = json.load(open('out/day1229/g7set.json', encoding='utf-8'))
S404 = set(G['h']) | set(G['c'])
lines = []
for x in wb['AIเลือก_ยังไม่ยืนยัน'].iter_rows(min_row=2, values_only=True):
    if x[7] in ('ถูกต้องครบถ้วน', 'ไม่มีรายการบัญชี'):
        continue
    col, row = coordinate_from_string(x[0])
    why = ' '.join(str(x[8] or '').replace('|', '/').split())
    lines.append(f"{row}|{col}|{x[3]}|{x[4]}|{x[7]}|{'Y' if f'{x[2]}|{x[4]}' in S404 else 'N'}|{x[9] or '-'}|{why[:140]}")
print('\n'.join(lines))
print('SHA256|' + hashlib.sha256('\n'.join(lines).encode('utf-8')).hexdigest())
