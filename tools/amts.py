# -*- coding: utf-8 -*-
"""ดึงยอด NGF / รายละเอียดประกอบ / ผลต่าง ต่อ (รหัสหน่วย|บัญชี) จากไฟล์ดิบ 15 ธ.ค. 69 ใส่ใน out/doubts.json['amts']"""
import json,openpyxl
X='D:/OneDrive/AI/AFS/ข้อมูลดิบ_รายงานสรุปรายละเอียดประกอบ_เขต1_15ธค69.xlsx'
ws=openpyxl.load_workbook(X,read_only=True,data_only=True).active
R=list(ws.iter_rows(values_only=True))
codes={j:str(R[5][j]) for j in range(3,len(R[5]),3) if R[5][j]}
A={}
for r in R[8:]:
    acc=r[1]
    if not acc: continue
    for j,c in codes.items():
        num=lambda x:x if isinstance(x,(int,float)) else 0
        n,dtl,df=num(r[j]),num(r[j+1]),num(r[j+2])
        if n or dtl or df: A[f'{c}|{acc}']=[n or 0,dtl or 0,df or 0]
p='out/doubts.json';d=json.load(open(p,encoding='utf-8'));d['amts']=A
json.dump(d,open(p,'w',encoding='utf-8'),ensure_ascii=False)
print('amts',len(A))

# ใส่ r.z = รายการบัญชีที่ NGF=0 และรายละเอียดประกอบ=0 ใน sheet.json (หน้าสาธารณะแสดง "0 ทั้งคู่" โดยไม่เปิดเผยยอด)
sh=json.load(open('sheet.json',encoding='utf-8'))
for r in sh['rows']:
    k=r.get('cc') or r.get('disb')
    r['z']=[c['code'] for c in sh['cols'] if not any(abs(x)>0.005 for x in A.get(f"{k}|{c['code']}",[0,0,0])[:2])]
json.dump(sh,open('sheet.json','w',encoding='utf-8'),ensure_ascii=False)
print('zero-both cells',sum(len(r['z']) for r in sh['rows']))
