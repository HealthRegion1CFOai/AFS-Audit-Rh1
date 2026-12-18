import json,os
P='out/doubts.json'
if os.path.exists('out/subs.json'):
    d=json.load(open(P,encoding='utf-8'));s=json.load(open('out/subs.json',encoding='utf-8'))
    d['subs']=s['cells'];d['subsAsof']=s['asof'];d['links']=s.get('links',{});ST={}
    if os.path.exists('out/link_status.json'):
        for u,v in json.load(open('out/link_status.json',encoding='utf-8')).items():ST[u.split('?')[0] if v['k']!='other' else u]=v
    nb=0
    for L in d['links'].values():
        for x in L:
            v=ST.get(x['u'])
            if v and v.get('why'):x['bad']=v['why'];nb+=1
            elif v and v['k']=='folder':x['note']='โฟลเดอร์ — เปิดได้ แต่ AI ยังไม่ได้อ่านไฟล์ข้างใน (ให้เจ้าหน้าที่เปิดดู)'
    dl=json.load(open('out/links_delta.json',encoding='utf-8')) if os.path.exists('out/links_delta.json') else {}
    d['linkDelta']=dl
    for k,v in dl.items():
        for x in d['links'].get(k,[]):
            if x['u'] in v.get('new',[]):x['isnew']=True
    print('bad links',nb,'delta cells',len(dl))
    json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False);print('subs',len(s['cells']),'cells asof',s['asof'])
