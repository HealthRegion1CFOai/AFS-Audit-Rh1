# -*- coding: utf-8 -*-
"""ตรวจลิงก์ "เปิดไม่ได้" ใหม่ (อ่านอย่างเดียว: GET หน้า viewer ของ Drive ไม่ขอไฟล์จริง ไม่แตะสิทธิ์แชร์)
ผล: out/link_reprobe.json {url:{c:open|login|nf|tmp, code, final, note}}"""
import json,re,sys,time,requests
from concurrent.futures import ThreadPoolExecutor
D=json.load(open('out/doubts_main.json',encoding='utf-8'));acc=D['g99acc'];lk=D['g99lk']
U={}
for k,v in acc.items():
    if v[0]=='badlink':
        for u in lk.get(k,[]):U[u]='g99'
for k,v in D['links'].items():
    for x in v:
        if x.get('bad'):U[x['u']]='g16'
H={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36','Accept-Language':'th,en;q=0.8'}
def once(u):
    try:
        r=requests.get(u,headers=H,allow_redirects=True,stream=True,timeout=25)
        body=next(r.iter_content(60000),b'').decode('utf8','ignore');r.close()
        f=r.url;c=r.status_code
        if 'accounts.google.com' in f or 'ServiceLogin' in f:return 'login',c,f,''
        if '/sorry/' in f or c==429 or c>=500:return 'tmp',c,f,''
        if c in(401,403):return 'login',c,f,''
        if c==404:return 'nf',c,f,''
        if c==200:
            t=re.search(r'<title>(.*?)</title>',body,re.S);t=(t.group(1).strip() if t else '')[:80]
            if re.search(r'sign in|ลงชื่อเข้าใช้',t,re.I):return 'login',c,f,t
            return 'open',c,f,t
        return 'tmp',c,f,''
    except Exception as e:return 'tmp',0,'',type(e).__name__
def probe(u):
    for i in range(3):
        c,code,f,n=once(u)
        if c!='tmp':break
        time.sleep(2+3*i)
    res=dict(c=c,code=code,final=f[:120],note=n)
    # โฟลเดอร์/ลิงก์ที่มี /u/0/ : ลองรูปแบบมาตรฐานเพิ่ม (ไม่ผูกบัญชี)
    if c!='open' and '/u/0/' in u:
        c2,code2,f2,n2=once(u.replace('/u/0/','/'));res['alt']=dict(c=c2,code=code2)
        if c2=='open':res['c']='open';res['note']='เปิดได้เมื่อตัด /u/0/ ออก '+n2
    return u,res
if __name__=='__main__':
    print(len(U),'urls')
    with ThreadPoolExecutor(8) as ex:R=dict(ex.map(probe,U))
    json.dump(dict(urls=R,kind={u:('folder' if '/folders/' in u else 'file') for u in U}),open('out/link_reprobe.json','w',encoding='utf-8'),ensure_ascii=False)
    import collections;print(collections.Counter((v['c'],'folder' if '/folders/' in u else 'file') for u,v in R.items()))
