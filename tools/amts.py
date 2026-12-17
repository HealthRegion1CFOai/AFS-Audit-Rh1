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
        n,dtl,df=r[j],r[j+1],r[j+2]
        if n or dtl or df: A[f'{c}|{acc}']=[n or 0,dtl or 0,df or 0]
p='out/doubts.json';d=json.load(open(p,encoding='utf-8'));d['amts']=A
json.dump(d,open(p,'w',encoding='utf-8'),ensure_ascii=False)
print('amts',len(A))
