# -*- coding: utf-8 -*-
"""หาตำแหน่งในไฟล์แนบ (ชื่อไฟล์ · ชีต/เซลล์ · ลำดับหน้า) ของยอดในเอกสารที่ AI รายงานว่า "ต่าง" ใน d['recon'][k]['lines'] — ไม่ใช้ AI
ค้นเลขจาก xlsx (ทุกชีต) และ PDF ที่มีข้อความ (ภาพสแกนค้นไม่ได้ → ระบุเป็นรายชื่อไฟล์สแกน) · เก็บเฉพาะพิกัด ไม่เก็บชื่อบุคคล
python tools/locate_diffs.py → out/loc_diffs.json แล้ว tools/loc_apply.py ใส่ลง doubts.json"""
import json,os,re,sys,time,fitz,openpyxl
from openpyxl.utils import get_column_letter as CL
from multiprocessing import Pool
root='D:/AFS_ไฟล์เอกสารตรวจ'
d=json.load(open('out/doubts.json',encoding='utf-8'));R=d['recon']
cells=[k for k,v in R.items() if v['status']!='ตรง' or v.get('mismatch')]
NUM=re.compile(r'\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?')
def files_of(k):
    code,acc=k.split('|');out=[]
    for u in os.listdir(root):
        if u.startswith(code):
            for a in os.listdir(root+'/'+u):
                if a.startswith(acc):
                    for f in sorted(os.listdir(root+'/'+u+'/'+a),key=lambda s:int(re.search(r'ไฟล์(\d+)_',s).group(1)) if re.search(r'ไฟล์(\d+)_',s) else 0):
                        if re.search(r'ไฟล์\d+_',f) and f.rsplit('.',1)[-1].lower() in('xlsx','pdf'):out.append(f'{root}/{u}/{a}/{f}')
    return out
def do(k):
    want={}
    for i,l in enumerate(R[k].get('lines',[])):
        if l.get('doc') not in(None,0):want.setdefault(round(abs(float(l['doc'])),2),[]).append(i)
    hits={i:[] for l in want.values() for i in l};scan=[];skip=[];n=0
    for p in files_of(k):
        lab='ไฟล์'+re.search(r'ไฟล์(\d+)_',p).group(1);key8=re.search(r'_([\w-]{8})\.',p).group(1)
        t0=time.time();loc={}
        try:
            if p.lower().endswith('.xlsx'):
                wb=openpyxl.load_workbook(p,read_only=True,data_only=True)
                for ws in wb.worksheets:
                    for ri,row in enumerate(ws.iter_rows(values_only=True),1):
                        if time.time()-t0>40:skip.append(lab);break
                        for ci,v in enumerate(row,1):
                            if isinstance(v,(int,float)):
                                a=round(abs(v),2)
                                if a in want:loc.setdefault(a,[]).append(f"ชีต '{ws.title}' เซลล์ {CL(ci)}{ri}")
                    else:continue
                    break
            else:
                doc=fitz.open(p);txt=0
                for pg in range(len(doc)):
                    t=doc[pg].get_text();txt+=len(t)
                    for m in NUM.findall(t):
                        a=round(float(m.replace(',','')),2)
                        if a in want:loc.setdefault(a,[]).append(f'หน้า {pg+1}')
                if txt<100:scan.append(lab)
        except Exception as e:skip.append(lab)
        for a,ls in loc.items():
            for i in want[a]:hits[i].append({'f':lab,'k8':key8,'at':ls[:3],'n':len(ls)})
    return k,{'hits':{str(i):h for i,h in hits.items()},'scan':scan,'skip':skip}
if __name__=='__main__':
    with Pool(4) as pl:res=dict(pl.map(do,cells,chunksize=1))
    json.dump(res,open('out/loc_diffs.json','w',encoding='utf-8'),ensure_ascii=False)
    tl=sum(len(v['hits']) for v in res.values());fd=sum(1 for v in res.values() for h in v['hits'].values() if h)
    print('cells',len(res),'lines searched',tl,'located',fd,'scan files',sum(len(v['scan']) for v in res.values()),'skipped',sum(len(v['skip']) for v in res.values()))
