# -*- coding: utf-8 -*-
"""อ่านข้อความ PDF ที่ดาวน์โหลด (หมวด 7,8,9,16) แล้วเทียบยอด NGF/AFS -> out/g99_text.json"""
import json,re,os,glob,fitz,sys
d=json.load(open('out/g99.json',encoding='utf-8'))['cells'];R={}
num=re.compile(r'\(?-?\d{1,3}(?:,\d{3})+(?:\.\d{1,2})?\)?|\d+\.\d{2}')
for g in sys.argv[1:]:
    for k,v in d.items():
        u,gg=k.split('|')
        if gg!=g or v['auto']:continue
        fs=sorted(glob.glob(f'out/g99files/{g}/{u}/*'));info=[];found=False;txt=0
        for f in fs:
            if not f.endswith('.pdf'):info.append({'f':os.path.basename(f),'t':'nonpdf'});continue
            try:
                doc=fitz.open(f);pg=len(doc);t=''.join(doc[i].get_text() for i in range(min(pg,40)))
            except Exception as e:info.append({'f':os.path.basename(f),'t':'err'});continue
            nums={round(abs(float(x.strip('()-').replace(',',''))),2) for x in num.findall(t)}
            hit=[a for a in(abs(v['ngf']),abs(v['amt'])) if a and round(a,2) in nums]
            txt+=len(t.strip());found|=bool(hit)
            info.append({'f':os.path.basename(f),'pg':pg,'chars':len(t.strip()),'hit':bool(hit),'sig':bool(re.search(r'ผู้อำนวยการ|ผู้จัดทำ|ผู้รับรอง|ลงชื่อ',t))})
        R[k]={'amt':v['amt'],'ngf':v['ngf'],'diff':v['diff'],'nlinks':len(v['links']),'nfiles':len(fs),'files':info,'amt_in_doc':found,'text_chars':txt}
json.dump(R,open('out/g99_text.json','w',encoding='utf-8'),ensure_ascii=False)
import collections
for g in sys.argv[1:]:
    c=collections.Counter();
    for k,x in R.items():
        if k.endswith('|'+g):c['cells']+=1;c['hit']+=x['amt_in_doc'];c['scanned(no text)']+=(x['nfiles']>0 and x['text_chars']<50);c['nofile']+=(x['nfiles']==0);c['diff']+=(abs(x['diff'])>=.005)
    print(g,dict(c))
