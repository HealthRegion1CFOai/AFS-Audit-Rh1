# -*- coding: utf-8 -*-
"""รวมผล AI หมวด 18 (ช่องยอดต่าง NGF) out/g18_res/res_*.json -> DB.g99rev (คีย์ หน่วย|รหัสบัญชี)
เอกสารตรง AFS -> ผ่านมีข้อสังเกต (ยังต่างจาก NGF) · ตรง NGF/ไม่ตรงทั้งคู่/ไม่พบบัญชี -> พบข้อบกพร่อง · อ่านไม่ได้ -> อ่านไม่ได้(ไม่มั่นใจ)"""
import json,glob,collections
M={'เอกสารตรง AFS':'ผ่านมีข้อสังเกต','เอกสารตรง NGF':'พบข้อบกพร่อง','ไม่ตรงทั้งคู่':'พบข้อบกพร่อง','ไม่พบบัญชีในเอกสาร':'พบข้อบกพร่อง','อ่านไม่ได้':'อ่านไม่ได้'}
P='out/doubts_main.json';DB=json.load(open(P,encoding='utf-8'));rv=DB['g99rev'];A=DB['g99acc']
for k in [k for k,v in rv.items() if len(v)>6 and str(v[1]).startswith('ทะเบียน/รายงานสินทรัพย์')]:rv.pop(k)
n=collections.Counter()
for f in sorted(glob.glob('out/g18_res/res_*.json')):
    for k,v in json.load(open(f,encoding='utf-8')).items():
        if k not in A or A[k][0]!='diff':print('skip',k);continue
        vd=v['verdict'];low=v.get('conf')!='สูง' or vd=='อ่านไม่ได้'
        amt=v.get('doc_amt')
        rv[k]=[M[vd],'ทะเบียน/รายงานสินทรัพย์ (ช่องยอดต่าง NGF)',('ยอดในเอกสาร '+f'{amt:,.2f}' if isinstance(amt,(int,float)) else ''),'-',f'[{vd}] '+v.get('note',''),'ต่ำ' if low else 'สูง',v.get('read','')]
        n[(vd,'ต่ำ' if low else 'สูง')]+=1
json.dump(DB,open(P,'w',encoding='utf-8'),ensure_ascii=False)
print(sum(n.values()),dict(n))
