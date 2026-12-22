# -*- coding: utf-8 -*-
"""เตรียมอ่านครบทุกหน้า: เรนเดอร์ทุกหน้าสแกนเป็น JPG, ดึงข้อความหน้าที่มี text layer -> out/g99_full_tasks.json"""
import json,glob,fitz,os,sys
fitz.TOOLS.mupdf_display_errors(False)
T=json.load(open('out/g99_tasks.json',encoding='utf-8'));out=[]
for t in T:
    u=t['key'].split('|')[0];g=t['group'];files=[];npg=0
    for f in sorted(glob.glob(f'out/g99files/{g}/{u}/*.pdf')):
        try:d=fitz.open(f)
        except Exception:files.append({'file':os.path.basename(f),'error':'เปิดไฟล์ไม่ได้'});continue
        imgs=[];txt=[]
        for i,p in enumerate(d):
            try:
                s=p.get_text().strip()
                if len(s)>40:txt.append({'page':i+1,'text':s[:6000]})
                else:
                    ip=f'out/g99img_full/{g}/{u}/{os.path.basename(f)[:-4]}_p{i+1:03d}.jpg';os.makedirs(os.path.dirname(ip),exist_ok=True)
                    if not os.path.exists(ip):p.get_pixmap(dpi=80).save(ip,jpg_quality=65)
                    imgs.append({'page':i+1,'img':os.path.abspath(ip)})
            except Exception:pass
        npg+=len(d);files.append({'file':os.path.basename(f),'pages':len(d),'scan_images':imgs,'text_pages':txt})
    if files:out.append({**{k:t[k] for k in('key','prov','unit','group','account','ngf','afs','diff')},'pages_total':npg,'files':files})
json.dump(out,open('out/g99_full_tasks.json','w',encoding='utf-8'),ensure_ascii=False)
print(len(out),sum(x['pages_total'] for x in out))
