# -*- coding: utf-8 -*-
"""สร้างสำเนา "กล่องที่เจ้าหน้าที่เขตเลือกให้หน่วยดูอย่างเดียว" แยกรายหน่วย → out/pub/<code>.json (ตัดลิงก์/พาธ/ชื่อบุคคลที่ต้นทาง ไม่ใช่แค่ซ่อนใน JS)
กล่องที่เผยแพร่ได้ 3 ชนิด: subs (ตารางยอดแยกหมวดย่อย) · recon (ผลเทียบเอกสาร+📍ตำแหน่ง) · age (ตรวจอายุเงินยืม)
ไม่มี: links, URL ไฟล์ (loc.u), พาธ D:/ หรือ \\\\10.0.0.247, aiDelta/New!!, files_used, ข้อสงสัย/รูป
แล้วรัน tools/pub_upload.py เพื่ออัปเฉพาะรายหน่วยที่เปลี่ยน (KV key pub:<code>)"""
import json,os,re,hashlib
d=json.load(open('out/doubts.json',encoding='utf-8'))
URL=re.compile(r'https?://\S+|(?:[A-Za-z]:[\\/]|\\\\)\S+|\S*(?:drive|docs)\.google\S*',re.I)
TITLE=re.compile(r'(?:นางสาว|นาย|นาง|น\.ส\.|ด\.ช\.|ด\.ญ\.)\s?[ก-๙]+(?:\s[ก-๙]+)?')
hits={'url':0,'name':0}
def clean(s):
    if not isinstance(s,str):return s
    n=URL.sub('[ตัดลิงก์]',s)
    if n!=s:hits['url']+=1
    m=TITLE.sub('[ตัดชื่อ]',n)
    if m!=n:hits['name']+=1
    return m
def walk(o):
    if isinstance(o,str):return clean(o)
    if isinstance(o,list):return [walk(x) for x in o]
    if isinstance(o,dict):return {k:walk(v) for k,v in o.items()}
    return o
PRI=('1101020501','1102010101','1102010102','1102010108','1102050101','1102050102')
out={}
for k in set(d.get('subs',{}))|set(d.get('recon',{}))|set(d.get('age',{})):
    code,acc=k.split('|')
    if acc not in PRI:continue
    b={}
    s=d['subs'].get(k)
    if s:b['subs']={'top':s['top'],'ngf':s['ngf'],'n0':s.get('n0'),'rows':s['rows']}
    c=d['recon'].get(k)
    if c:
        lines=[]
        for l in c.get('lines',[]):
            x={q:l.get(q) for q in('row','name','afs','doc','diff')}
            if l.get('loc'):x['loc']=[{'f':o['f'],'at':o['at'],'n':o['n']} for o in l['loc']]
            lines.append(x)
        b['recon']={'status':c['status'],'reg':c.get('reg'),'doc_total':c.get('doc_total'),'matched':c.get('matched'),'mismatch':c.get('mismatch'),'age_ok':c.get('age_ok'),'lines':lines,'note':c.get('note',''),'scan':c.get('scan',[]),'skip':c.get('skip',[])}
    a=d['age'].get(k)
    if a:b['age']={q:a.get(q) for q in('status','n_contracts','calc','afs','doc_total','unit_age_calc_ok','wrong_rows','note')}
    if b:out.setdefault(code,{})[k]=walk(b)
os.makedirs('out/pub',exist_ok=True)
H=json.load(open('out/pub_hash.json')) if os.path.exists('out/pub_hash.json') else {}
new={};chg=[]
for code,v in out.items():
    s=json.dumps(v,ensure_ascii=False,separators=(',',':'));h=hashlib.md5(s.encode()).hexdigest()
    open(f'out/pub/{code}.json','w',encoding='utf-8').write(s);new[code]=h
    if H.get(code)!=h:chg.append(code)
json.dump(new,open('out/pub_hash.new.json','w'));json.dump(chg,open('out/pub_changed.json','w'))
print('units',len(out),'cells',sum(len(v) for v in out.values()),'changed',len(chg),'sanitized',hits)
