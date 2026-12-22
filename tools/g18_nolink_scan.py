# -*- coding: utf-8 -*-
"""ช่องหมวด 18 'มียอดแต่ไม่มีลิงก์ระบุบัญชี': ค้นรหัสบัญชีในข้อความของไฟล์แนบอื่นของหน่วย -> out/g18_nolink_scan.json"""
import json,glob,os,re,collections,fitz,openpyxl
DB=json.load(open('out/doubts_main.json',encoding='utf-8'));A=DB['g99acc']
fa=dict(json.load(open('groups18.json',encoding='utf-8'))['fa'])
nl=collections.defaultdict(list)
for k,v in A.items():
    u,c=k.split('|')
    if c in fa and v[0]=='nolink':nl[u].append(c)
out={}
for u,cs in nl.items():
    files=sorted(glob.glob(f'out/g99files/18/{u}/*'));txt={};scan=0
    for f in files:
        t=''
        try:
            if f.lower().endswith('.pdf'):
                d=fitz.open(f);t=' '.join(p.get_text() for p in d)
                if len(t.strip())<50*max(1,len(d)):scan+=1
            elif f.lower().endswith(('.xlsx','.xlsm')):
                wb=openpyxl.load_workbook(f,read_only=True,data_only=True);t=' '.join(str(c) for ws in wb for r in ws.iter_rows(values_only=True) for c in r if c is not None)
        except Exception:scan+=1
        txt[f]=t
    res={}
    for c in cs:
        hit=[os.path.basename(f) for f,t in txt.items() if c in t or c[:6]+' '+c[6:] in t]
        res[c]=hit
    out[u]={'files':len(files),'scanned_or_unreadable':scan,'cells':res}
json.dump(out,open('out/g18_nolink_scan.json','w',encoding='utf-8'),ensure_ascii=False)
tot=sum(len(v['cells']) for v in out.values());found=sum(1 for v in out.values() for h in v['cells'].values() if h)
print(len(out),'units',tot,'cells; code found in other file text:',found)
