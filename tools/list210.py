# -*- coding: utf-8 -*-
"""รวมผลตรวจเอกสาร 210 ช่อง (ข้อเสนอ ยังไม่บันทึกเป็นผลยืนยัน) จาก out/list210/res_*.json
ใช้: python tools/list210.py            (เขียน out/list210/list210.txt และสรุปจำนวน)
     python tools/list210.py A B        (พิมพ์บรรทัดที่ A ถึง B-1 ; ถึงบรรทัดสุดท้ายจะพิมพ์ SHA256 ด้วย)"""
import collections, glob, hashlib, json, sys
from openpyxl.utils import column_index_from_string as CI
sys.stdout.reconfigure(encoding='utf-8', newline='\n')
T = json.load(open('out/list210/cells210.json', encoding='utf-8'))
R = {}
for f in glob.glob('out/list210/res_*.json'):
    for x in json.load(open(f, encoding='utf-8')):
        assert x['a'] not in R
        R[x['a']] = x
assert set(R) == {c['a'] for c in T} and len(T) == 210
lines = []
for c in sorted(T, key=lambda c: (c['r'], CI(c['c']))):
    x = R[c['a']]
    why = ' '.join(str(x['why']).replace('|', '/').split())
    lines.append(f"{c['r']}|{c['c']}|{c['name']}|{c['acc']}|{c['code']}|{x['status']}|{x['conf']}|{x['all']}|{why}")
sha = 'SHA256|' + hashlib.sha256('\n'.join(lines).encode('utf-8')).hexdigest()
if len(sys.argv) > 2:
    a, b = int(sys.argv[1]), int(sys.argv[2])
    print('\n'.join(lines[a:b]))
    if b >= len(lines):
        print(sha)
else:
    open('out/list210/list210.txt', 'w', encoding='utf-8', newline='\n').write('\n'.join(lines + [sha]) + '\n')
    print(len(lines), sha)
    st = collections.defaultdict(collections.Counter)
    for c in T:
        st[R[c['a']]['status']][R[c['a']]['conf']] += 1
    for k, v in sorted(st.items(), key=lambda kv: -sum(kv[1].values())):
        print(k, sum(v.values()), '| สูง', v['สูง'], 'กลาง', v['กลาง'], 'ต่ำ', v['ต่ำ'])
    print('ความมั่นใจ', dict(collections.Counter(x['conf'] for x in R.values())), '| เห็นครบ', dict(collections.Counter(x['all'] for x in R.values())))
    print('ตามรหัสเดิม', {k: dict(collections.Counter(R[c['a']]['status'][:12] for c in T if c['code'] == k)) for k in ('S01', 'D01', 'P02', 'P03', 'D02')})
    print('ไม่มีป้ายผู้รับรอง', sum('ไม่มีป้ายผู้รับรอง' in x['why'] for x in R.values()))
