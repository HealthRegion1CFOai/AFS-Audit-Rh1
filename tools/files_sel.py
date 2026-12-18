# -*- coding: utf-8 -*-
"""เลือกไฟล์ที่ "มีปัญหา/ต้องให้คนตรวจซ้ำ" เพื่ออัปขึ้น KV (เปิดได้เฉพาะหลังล็อกอิน) → d['fileidx'], out/upload_list.json
กติกาความเป็นส่วนตัว: ไม่อัปเงินยืม (1102010101/02/08 — มีชื่อผู้กู้) · ลูกหนี้การค้าอัปเฉพาะ PDF ≤4 หน้า (แบบรายงาน/หนังสือเทียบยอด ไม่เอาทะเบียนรายตัวที่มีชื่อผู้ป่วย) · 0501 อัปทุกไฟล์ (รายงานบัญชี ไม่มีชื่อบุคคล)"""
import json,os,hashlib,fitz
P='out/doubts.json';d=json.load(open(P,encoding='utf-8'))
L='D:/AFS_ไฟล์เอกสารตรวจ/'
cells={}
for it in d['items']: cells.setdefault((it['code'],it['acc']),[]).extend(it.get('files') or [])
for k,c in d['checks'].items():
    if c['r']!='ผ่าน':
        a,b=k.split('|');cells.setdefault((a,b),[]).extend(c.get('files') or [])
LOAN=('1102010101','1102010102','1102010108')
idx={};up=[]
for (c,a),fs in cells.items():
    if a in LOAN: continue
    for f in fs:
        p=f['path']
        if p in idx: continue
        lp=L+p.split('AFS_ไฟล์เอกสารตรวจ\\')[1].replace('\\','/')
        if not lp.lower().endswith('.pdf') or not os.path.exists(lp): continue
        try: pg=len(fitz.open(lp))
        except Exception: continue
        if a!='1101020501' and not (0<pg<=4): continue
        if os.path.getsize(lp)>24*1024*1024: continue   # KV จำกัด 25 MiB
        k=hashlib.sha1(p.encode('utf-8')).hexdigest()[:16]
        idx[p]={'k':k,'pg':pg,'kb':os.path.getsize(lp)//1024};up.append({'k':k,'lp':lp})
d['fileidx']=idx
json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False)
json.dump(up,open('out/upload_list.json','w',encoding='utf-8'),ensure_ascii=False)
print('uploadable files',len(idx),round(sum(v['kb'] for v in idx.values())/1024,1),'MB')
# ดัชนีเล็กสำหรับ /public
json.dump({'items':[{k:it.get(k) for k in('id','code','acc','unit','prov','accName')} for it in d['items']]},open('out/doubts_idx.json','w',encoding='utf-8'),ensure_ascii=False)
