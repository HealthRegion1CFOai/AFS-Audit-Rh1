import json,os
P='out/doubts.json'
if os.path.exists('out/subs.json'):
    d=json.load(open(P,encoding='utf-8'));s=json.load(open('out/subs.json',encoding='utf-8'))
    d['subs']=s['cells'];d['subsAsof']=s['asof'];d['links']=s.get('links',{});json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False);print('subs',len(s['cells']),'cells asof',s['asof'])
