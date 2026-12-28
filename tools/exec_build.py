# -*- coding: utf-8 -*-
"""สรุปผลการตรวจ AFS สำหรับหน้าผู้บริหาร (exec.html) — รวมตัวเลขอย่างเดียว ไม่ระบุชื่อหน่วย/เจ้าหน้าที่
ใช้: python tools/exec_build.py  → เขียน out/exec_data.json แล้วฝังลง exec.html (บล็อก /*EXEC_DATA*/)"""
import json,re,os,collections,datetime
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J=lambda p:json.load(open(os.path.join(R,p),encoding='utf-8'))
SH=J('sheet.json');DB=J('out/doubts_main.json');MK=J('out/fb/marks.json');AN=J('out/fb/answers.json')
PRI=['1101020501','1102010101','1102010102','1102010108','1102050101','1102050102']
OKS=['ถูกต้องครบถ้วน','แก้ไขเรียบร้อยแล้ว']
key=lambda r:r.get('cc') or r['disb']
dub=collections.defaultdict(list)
for i in DB['items']:dub[(i['code'],i['acc'])].append(i)
def zn(r,c):return DB.get('zatt',{}).get(key(r)+'|'+c)
def st(r,c,nomk=False):
    m=((MK.get(key(r)+'|'+c) or {}).get('s') if not nomk else '') or (r['v'].get(c) if r['v'].get(c) in OKS else '')
    if m:return 'no' if m=='ไม่มีรายการบัญชี' else 'mk' if m in OKS else 'mf'
    if c in (r.get('z') or []) and zn(r,c)==0:return 'no'
    if c in (r.get('z') or []) and zn(r,c)==-1:
        q=DB['subs'].get(key(r)+'|'+c)
        unit_has=any(k.startswith(key(r)+'|') for k in DB['subs'])
        if not DB['links'].get(key(r)+'|'+c) and ((q and q['top']==0 and q['ngf']==0) or (not q and unit_has)):return 'no'
    if r['v'].get(c)=='ไม่มีรายการบัญชี':return 'no'
    d=dub.get((key(r),c),[])
    if d:return 'ans' if all((AN.get(x['id']) or {}).get('a') for x in d) else 'dbt'
    k=DB['checks'].get(key(r)+'|'+c)
    if k:
        if k['r'] in('ผ่าน','ผ่านมีข้อสังเกต'):return 'ok'
        if k['r'] in('พบข้อบกพร่อง','รอสอบถามกองคลัง'):return 'dbt'
    return ''
names={c['code']:c['name'] for c in SH['cols']}
Z=lambda:{k:0 for k in('mk','mf','no','ok','ans','dbt','none')}
byacc={c:Z() for c in PRI};byprov={};pend=[]
for r in SH['rows']:
    p=byprov.setdefault(r['prov'],{'units':0,**Z()});p['units']+=1
    for c in PRI:
        s=st(r,c) or 'none';byacc[c][s]+=1;p[s]+=1
        if s=='none':pend.append([c,r['prov'],r['name']])
tot=Z()
for c in PRI:
    for k,v in byacc[c].items():tot[k]+=v
types=collections.Counter(i['type'] for i in DB['items']);ans=sum(1 for i in DB['items'] if (AN.get(i['id']) or {}).get('a'))
links=sum(len(v) for v in DB['links'].values());bad=sum(1 for v in DB['links'].values() for x in v if x.get('bad'))
BASE=[[r['prov'],r['name'],key(r),c,st(r,c,True) or 'none'] for r in SH['rows'] for c in PRI]
json.dump(BASE,open(os.path.join(R,'out/g1base.json'),'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))   # อัปขึ้น KV g1base ; ห้ามฝังลงหน้าเว็บ
D={'pending':pend,'asof':DB.get('subsAsof'),'marksAsof':datetime.datetime.fromtimestamp(os.path.getmtime(os.path.join(R,'out/fb/marks.json'))).strftime('%Y-%m-%d %H:%M'),
 'units':len(SH['rows']),'cells':len(SH['rows'])*6,'tot':tot,'byacc':[{'code':c,'name':names.get(c,''),**byacc[c]} for c in PRI],
 'byprov':[{'prov':p,**v} for p,v in byprov.items()],'doubts':len(DB['items']),'answered':ans,'types':types.most_common(8),
 'links':links,'badlinks':bad,'badunits':len({k.split('|')[0] for k,v in DB['links'].items() if any(x.get('bad') for x in v)})}
json.dump(D,open(os.path.join(R,'out/exec_data.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(json.dumps(D,ensure_ascii=False)[:1800])
