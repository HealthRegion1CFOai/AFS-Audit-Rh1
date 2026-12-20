# -*- coding: utf-8 -*-
"""ใส่ผล out/loc_diffs.json ลง d['recon'][k]['lines'][i]['loc'] (+ ['scan'] รายชื่อไฟล์สแกน) พร้อมลิงก์ไฟล์ (จับคู่ด้วยรหัสไฟล์ 8 ตัว)"""
import json,re,os
P='out/doubts.json';d=json.load(open(P,encoding='utf-8'));LD=json.load(open('out/loc_diffs.json',encoding='utf-8'))
n=0
for k,v in LD.items():
    c=d['recon'].get(k)
    if not c:continue
    ul={}
    for x in d['links'].get(k,[]):
        m=re.search(r'/d/([\w-]+)',x['u'])
        if m:ul[m.group(1)[:8]]=x['u']
    for i,l in enumerate(c.get('lines',[])):
        h=v['hits'].get(str(i))
        l.pop('loc',None)
        if h:
            l['loc']=[{'f':x['f'],'at':x['at'],'n':x['n'],'u':ul.get(x['k8'],'')} for x in h[:6]];n+=1
    c['scan']=v['scan'];c['skip']=v['skip']
json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False);print('lines with location',n)
