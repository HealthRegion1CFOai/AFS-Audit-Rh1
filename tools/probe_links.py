# -*- coding: utf-8 -*-
"""ตรวจว่าลิงก์เอกสารแนบ (Google Drive/Sheets/Docs) เปิดได้แบบไม่ล็อกอินหรือไม่ → เติมลง out/link_status.json (why=เหตุผล) แล้ว subs.py จะติดป้าย * แดง
401/403 = หน่วยไม่ได้แชร์ · 404 = ไม่พบ/ถูกลบ · อื่น ๆ/หมดเวลา = ตรวจไม่ได้ (ไม่ติดป้าย) · อ่านอย่างเดียว (GET 1 ไบต์)"""
import json,re,subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
d=json.load(open('out/doubts.json',encoding='utf-8'));P='out/link_status.json'
ST=json.load(open(P,encoding='utf-8')) if os.path.exists(P) else {}
U={}
for L in d['links'].values():
    for x in L:
        if x['k'] in('file','sheet','doc','folder'):U[x['u'].split('?')[0]]=x['k']
def probe(a):
    u,k=a
    for _ in range(2):
        r=subprocess.run(['curl','-s','-o','/dev/null','-r','0-0','-w','%{http_code}','--max-time','25',u],capture_output=True,encoding='utf-8')
        c=r.stdout.strip()[-3:]
        if c in('200','206','401','403','404'):return u,k,c
    return u,k,c or '000'
with ThreadPoolExecutor(10) as ex:res=list(ex.map(probe,U.items()))
n={'ok':0,'bad':0,'unk':0}
for u,k,c in res:
    old=ST.get(u,{})
    if c in('401','403'):ST[u]={'k':k,'code':c,'why':'ไม่ได้รับสิทธิ์เข้าถึง — หน่วยไม่ได้แชร์ลิงก์ (ต้องขอสิทธิ์ หรือให้หน่วยเปิดแชร์เป็น "ทุกคนที่มีลิงก์")'};n['bad']+=1
    elif c=='404':ST[u]={'k':k,'code':c,'why':'ไม่พบไฟล์ — ลิงก์ผิดหรือไฟล์ถูกลบ'};n['bad']+=1
    elif c in('200','206'):
        if u in ST and ST[u].get('why') and ST[u].get('k')!='other':ST[u]['why']=None
        n['ok']+=1
    else:n['unk']+=1
json.dump(ST,open(P,'w',encoding='utf-8'),ensure_ascii=False)
json.dump({u:c for u,k,c in res},open('out/link_probe.json','w'),ensure_ascii=False)
print(n,len(U))
