# -*- coding: utf-8 -*-
"""ตรวจสิทธิ์เปิดลิงก์ของหมวด 7-18 (out/g99.json) แบบไม่ล็อกอิน -> out/g99_link_status.json {url:code}"""
import json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
d=json.load(open('out/g99.json',encoding='utf-8'))['cells']
U={}
for k,x in d.items():
    if int(k.split('|')[1])<7:continue
    for l in x['links']:
        if l['k'] in('file','sheet','doc','folder'):U[l['u']]=l['k']
def probe(u):
    for _ in range(2):
        r=subprocess.run(['curl','-s','-o','/dev/null','-r','0-0','-w','%{http_code}','--max-time','25',u],capture_output=True,encoding='utf-8')
        c=r.stdout.strip()[-3:]
        if c in('200','206','401','403','404'):return u,c
    return u,c or '000'
import os
old=json.load(open('out/g99_link_status.json')) if os.path.exists('out/g99_link_status.json') else {}
U={u:k for u,k in U.items() if u not in old}  # ตรวจเฉพาะลิงก์ใหม่ ไม่ทับผลเดิม
with ThreadPoolExecutor(10) as ex:res=dict(ex.map(probe,U))
res={**old,**res}
json.dump(res,open('out/g99_link_status.json','w'),ensure_ascii=False)
import collections;print(len(U),collections.Counter(res.values()))
