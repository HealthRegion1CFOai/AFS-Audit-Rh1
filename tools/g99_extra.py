# -*- coding: utf-8 -*-
"""เพิ่มสถานะรายบัญชีของหมวด 19 'อื่นๆ ที่เหลือ' (54 บัญชีที่อยู่ในชีตแต่ไม่อยู่หมวด 1-18) -> DB.g99acc / DB.g99lk (ไม่แตะหมวด 7-18 เดิม)
ใช้หลัง g99_build.py + g99_probe.py :  python tools/g99_extra.py"""
import json,collections
G=json.load(open('tools/groups18.json',encoding='utf-8'));ex=[c for c,_ in G['ex']]
d=json.load(open('out/g99.json',encoding='utf-8'))['cells'];S=json.load(open('out/g99_link_status.json'))
ok=lambda u:S.get(u) in(None,'200','206')
P='out/doubts_main.json';DB=json.load(open(P,encoding='utf-8'));acc=DB['g99acc'];lk=DB['g99lk']
for k in [k for k in acc if k.split('|')[1] in ex]:acc.pop(k);lk.pop(k,None)
for k,x in d.items():
    u,g=k.split('|')
    if int(g)!=19:continue
    byc={c:[a or 0,n or 0] for c,_,a,n in x['rows']}
    for c in ex:
        a,n=byc.get(c,[0,0]);L=[l for l in x['links'] if c in l['c']]
        if not L and c not in byc:continue
        urls=[l['u'] for l in L];good=[u2 for u2 in urls if ok(u2)]
        s='no' if not a and not n and not urls else 'diff' if abs(a-n)>=.5 else 'nolink' if not urls else 'badlink' if not good else 'pass1'
        acc[f'{u}|{c}']=[s,round(a,2),round(n,2)]
        if urls:lk[f'{u}|{c}']=urls
json.dump(DB,open(P,'w',encoding='utf-8'),ensure_ascii=False)
m=[v for k,v in acc.items() if k.split('|')[1] in ex]
print(len(acc),'extra cells',len(m),collections.Counter(v[0] for v in m),'codes with data',len({k.split('|')[1] for k in acc if k.split('|')[1] in ex}))
