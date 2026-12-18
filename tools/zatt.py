# -*- coding: utf-8 -*-
"""นับไฟล์แนบของช่อง '0 ทั้งคู่' (NGF=0 และหน่วยกรอก=0) ในสำเนา D: -> d['zatt'] {code|acc: จำนวนไฟล์, -1=ไม่พบโฟลเดอร์หน่วย}"""
import json,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));P=os.path.join(ROOT,'out','doubts.json')
LOC='D:/AFS_ไฟล์เอกสารตรวจ/'
ACC=['1101020501','1102010101','1102010102','1102010108','1102050101','1102050102']
d=json.load(open(P,encoding='utf-8'));sh=json.load(open(os.path.join(ROOT,'sheet.json'),encoding='utf-8'))
names=os.listdir(LOC);z={};n0=n1=nf=0
for r in sh['rows']:
    k=r['cc'] or r['disb']
    fol=[n for n in names if n.startswith(k+'_')]
    for a in ACC:
        if a not in (r.get('z') or []): continue
        if not fol: z[k+'|'+a]=-1;r.setdefault('za',{})[a]=-1;nf+=1;continue
        ad=[n for n in os.listdir(LOC+fol[0]) if n.startswith(a+'_')]
        c=len(os.listdir(LOC+fol[0]+'/'+ad[0])) if ad else 0
        z[k+'|'+a]=c;r.setdefault('za',{})[a]=c
        if c: n1+=1
        else: n0+=1
for r in sh['rows']: r.pop('za',None) if not r.get('za') else None
json.dump(sh,open(os.path.join(ROOT,'sheet.json'),'w',encoding='utf-8'),ensure_ascii=False)
d['zatt']=z;json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False)
print('zatt: มีไฟล์',n1,'ไม่มีไฟล์',n0,'ไม่พบโฟลเดอร์หน่วย',nf)
