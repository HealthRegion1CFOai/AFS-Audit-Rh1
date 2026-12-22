# -*- coding: utf-8 -*-
"""รวมผล AI ที่อ่านครบทุกหน้า (out/g99_res_full/res_*.json) -> DB.g99rev คีย์ 'หน่วย|รหัสบัญชี' (หมวด 7-17 = บัญชีเดียวต่อหมวด)
ช่องที่ยังไม่มีผลอ่านครบ จะใช้ผลรอบแรก (อ่านบางหน้า) และตั้งความมั่นใจ 'ต่ำ' · ช่องที่ AI อ่านไม่ครบทุกหน้า -> 'ต่ำ'
คีย์ผลบางไฟล์เป็นรหัสหน่วยล้วน -> แปลงเป็น หน่วย|หมวด ด้วยการจับคู่ batch/ตัวเลข"""
import json,glob,re,collections
G=json.load(open('tools/groups18.json',encoding='utf-8'));rep={g['no']:g['accs'][0][0] for g in G['g']}
T={};B={}
for i in range(24):
    for t in json.load(open(f'out/g99_full_{i:02d}.json',encoding='utf-8')):T[t['key']]=t;B[t['key']]=i
byunit=collections.defaultdict(list)
for k in T:byunit[k.split('|')[0]].append(k)
num=lambda s:[float(x.replace(',','')) for x in re.findall(r'\d[\d,]*\.?\d*',str(s)) if x.replace(',','').replace('.','').isdigit()]
R={};amb=[]
for f in sorted(glob.glob('out/g99_res_full/res_*.json')):
    bi=int(re.search(r'res_(\d+)',f).group(1));d=json.load(open(f,encoding='utf-8'))
    for k,v in d.items():
        if '|' in k:
            if k in T:R[k]=v
            continue
        c=byunit.get(k,[])
        cb=[x for x in c if B[x]==bi] if len(c)>1 else c
        if len(cb)==1:R[cb[0]]=v;continue
        sn=num(v.get('seen',''));hit=[x for x in c if any(abs(s-abs(T[x]['ngf']))<1 or abs(s-abs(T[x]['afs']))<1 for s in sn)]
        if len(hit)==1:R[hit[0]]=v
        else:amb.append(k)
P='out/doubts_main.json';DB=json.load(open(P,encoding='utf-8'));old=json.load(open('out/g99_review_all.json',encoding='utf-8'))
new={};stat=collections.Counter()
for k in T:
    u,g=k.split('|');code=f'{u}|{rep[int(g)]}'
    v=R.get(k)
    if v:
        rd=str(v.get('read',''));m=re.search(r'(\d+)\s*/\s*(\d+)',rd);part=bool(m and int(m.group(1))<int(m.group(2))) or bool(re.search('สุ่ม|บางหน้า|ไม่ครบ',rd))
        conf='ต่ำ' if (v.get('conf')=='ต่ำ' or part or v.get('v')=='อ่านไม่ได้') else 'สูง'
        new[code]=[v['v'],v.get('doc',''),v.get('seen',''),v.get('sign',''),v.get('note',''),conf,rd or 'อ่านครบทุกหน้า'];stat['full-'+conf]+=1
    elif k in old:
        o=old[k];new[code]=[o['v'],o.get('doc',''),o.get('seen',''),o.get('sign',''),o.get('note',''),'ต่ำ','อ่านเฉพาะหน้าแรก/ท้าย (รอบแรก) — รอการอ่านครบทุกหน้า'];stat['firstpass-low']+=1
DB['g99rev']=new;json.dump(DB,open(P,'w',encoding='utf-8'),ensure_ascii=False)
print(len(R),'full results; ambiguous',amb,dict(stat))
