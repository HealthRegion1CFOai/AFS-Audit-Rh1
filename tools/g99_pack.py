# -*- coding: utf-8 -*-
"""สรุปสถานะหมวด 7-18 ต่อ (หน่วย|หมวด) -> ใส่ DB.g99 ใน out/doubts_main.json ให้หลังบ้านแสดงในตาราง
สถานะ: no=ไม่มียอดและไม่มีเอกสาร · pass1=ยอดตรง+ลิงก์เปิดได้ (รอตรวจเนื้อหา) · diff=ยอด AFS≠NGF · nolink=มียอดไม่มีเอกสาร · badlink=ลิงก์เปิดไม่ได้
ใช้หลัง g99_build.py + g99_probe.py :  python tools/g99_pack.py"""
import json
d=json.load(open('out/g99.json',encoding='utf-8'))['cells'];S=json.load(open('out/g99_link_status.json'))
G={}
for k,x in d.items():
    u,g=k.split('|')
    if int(g)<7:continue
    bad=[l for l in x['links'] if S.get(l['u']) not in(None,'200','206')]
    s='no' if x['auto'] else 'diff' if abs(x['diff'])>=.005 else 'nolink' if (x['rows'] and not x['links']) else 'badlink' if bad else 'pass1'
    G[k]=[s,round(x['amt']),round(x['ngf'])]
P='out/doubts_main.json';DB=json.load(open(P,encoding='utf-8'));DB['g99']=G
json.dump(DB,open(P,'w',encoding='utf-8'),ensure_ascii=False)
import collections;print(len(G),collections.Counter(v[0] for v in G.values()))
