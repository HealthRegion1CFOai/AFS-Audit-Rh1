# -*- coding: utf-8 -*-
"""สถานะรายบัญชีของหมวด 7-18 (หมวด 7-17 = 1 บัญชี/หมวด, หมวด 18 = 82 บัญชี) -> DB.g99acc / DB.g99lk (คีย์ 'หน่วย|รหัสบัญชี') และย้ายคีย์ g99rev เป็นรายบัญชี
ใช้หลัง g99_build.py + g99_probe.py :  python tools/g99_acc.py"""
import json,collections
G=json.load(open('tools/groups18.json',encoding='utf-8'));rep={g['no']:g['accs'][0][0] for g in G['g']};fa=[c for c,_ in G['fa']]
d=json.load(open('out/g99.json',encoding='utf-8'))['cells'];S=json.load(open('out/g99_link_status.json'))
ok=lambda u:S.get(u) in(None,'200','206')
acc={};lk={}
for k,x in d.items():
    u,g=k.split('|');g=int(g)
    if g<7:continue
    byc=collections.defaultdict(lambda:[0,0]);
    for c,_,a,n in x['rows']:byc[c]=[a or 0,n or 0]
    codes=fa if g==18 else [rep[g]]
    for c in codes:
        a,n=byc.get(c,[0,0]) if c in byc else (0,0)
        L=[l for l in x['links'] if c in l['c']] if g==18 else x['links']
        if g==18 and not L and c not in byc:continue          # ไม่มีบัญชีนี้ใน AFS ของหน่วยนี้
        if g!=18 and not x['rows'] and not L:continue
        urls=[l['u'] for l in L];good=[u2 for u2 in urls if ok(u2)]
        if not a and not n and not urls:s='no'
        elif abs(a-n)>=.5:s='diff'
        elif not urls:s='nolink'
        elif not good:s='badlink'
        else:s='pass1'
        acc[f'{u}|{c}']=[s,round(a,2),round(n,2)]
        if urls:lk[f'{u}|{c}']=urls
P='out/doubts_main.json';DB=json.load(open(P,encoding='utf-8'))
DB['g99acc']=acc;DB['g99lk']=lk
rv=DB.get('g99rev',{});new={}
for k,v in rv.items():
    u,g=k.split('|');g=int(g)
    if g==18:continue
    new[f'{u}|{rep[g]}']=v
DB['g99rev']=new
json.dump(DB,open(P,'w',encoding='utf-8'),ensure_ascii=False)
print(len(acc),collections.Counter(v[0] for v in acc.values()),'g18',sum(1 for k in acc if k.split('|')[1] in fa))
print('g18 by status',collections.Counter(v[0] for k,v in acc.items() if k.split('|')[1] in fa))
