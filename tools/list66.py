# -*- coding: utf-8 -*-
"""พิมพ์ผลตรวจซ้ำ 66 ช่อง (ข้อเสนอ ยังไม่บันทึกเป็นผลยืนยัน) จาก out/list66/res_*.json
ใช้: python tools/list66.py"""
import collections, glob, hashlib, json, sys
sys.stdout.reconfigure(encoding='utf-8', newline='\n')
C = json.load(open('out/bulk1229g/cells66.json', encoding='utf-8'))
NAME = {r['cc'] or r['disb']: r['name'] for r in json.load(open('sheet.json', encoding='utf-8'))['rows']}
R = {}
for f in glob.glob('out/list66/res_*.json'):
    for x in json.load(open(f, encoding='utf-8')):
        assert x['a'] not in R
        R[x['a']] = x
NONE = 'ไม่มีลิงก์เอกสารในข้อมูล 21 ธ.ค. จึงไม่มีไฟล์ให้เปิด'
for c in C:
    if not c['links']:
        assert c['a'] not in R
        R[c['a']] = {'a': c['a'], 'status': 'ไม่แนบเอกสาร', 'conf': 'สูง' if c['rows'] else 'ต่ำ', 'all': 'N',
                     'why': NONE if c['rows'] else 'ไม่มีแถวบัญชีนี้ในข้อมูลหน่วย และรายงานกลาง 15 ธ.ค. ไม่มียอด อาจเป็นไม่มีรายการบัญชี'}
assert len(C) == 66 and set(R) == {c['a'] for c in C}
lines = []
for c in sorted(C, key=lambda c: (c['r'], len(c['c']), c['c'])):
    x = R[c['a']]
    why = ' '.join(str(x['why']).replace('|', '/').split())
    lines.append(f"{c['r']}|{c['c']}|{NAME[c['u']]}|{c['acc']}|{c['old']}|{x['status']}|{x['conf']}|{x['all']}|{why}")
print('\n'.join(lines))
print('SHA256|' + hashlib.sha256('\n'.join(lines).encode('utf-8')).hexdigest())
open('out/list66/list66.txt', 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\nSHA256|' + hashlib.sha256('\n'.join(lines).encode('utf-8')).hexdigest() + '\n')
n = collections.Counter(R[c['a']]['status'] for c in C)
print('--- สรุป', file=sys.stderr)
print(dict(n.most_common()), file=sys.stderr)
print('เปลี่ยนจากที่เสนอเดิม', sum(R[c['a']]['status'] != c['old'] for c in C), '| เห็นครบ', sum(R[c['a']]['all'] == 'Y' for c in C),
      '| ความมั่นใจ', dict(collections.Counter(R[c['a']]['conf'] for c in C)), file=sys.stderr)
