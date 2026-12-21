# -*- coding: utf-8 -*-
"""ดาวน์โหลดไฟล์แนบของหมวดที่ระบุ (Drive แชร์ลิงก์) -> out/g99files/<หมวด>/<หน่วย>/  ใช้: python tools/g99_dl.py 7 8 9 16"""
import json,re,sys,os,subprocess
from concurrent.futures import ThreadPoolExecutor
d=json.load(open('out/g99.json',encoding='utf-8'))['cells'];G=set(sys.argv[1:])
jobs=[]
for k,v in d.items():
    u,g=k.split('|')
    if g not in G or v['auto']:continue
    for i,l in enumerate(v['links']):
        m=re.search(r'/d/([\w-]+)|[?&]id=([\w-]+)',l['u'])
        if not m or 'drive.google' not in l['u'] and 'docs.google' not in l['u']:jobs.append((k,i,l['u'],None));continue
        jobs.append((k,i,l['u'],m.group(1) or m.group(2)))
def run(j):
    k,i,url,fid=j;u,g=k.split('|');dd=f'out/g99files/{g}/{u}';os.makedirs(dd,exist_ok=True);p=f'{dd}/{i}'
    if any(x.startswith(str(i)+'.') for x in os.listdir(dd)):return k,i,'have'
    if not fid:return k,i,'nolink'
    kind='sheet' if 'spreadsheets' in url else 'doc' if '/document/' in url else 'file'
    if kind=='sheet':dl=f'https://docs.google.com/spreadsheets/d/{fid}/export?format=xlsx'
    elif kind=='doc':dl=f'https://docs.google.com/document/d/{fid}/export?format=pdf'
    else:dl=f'https://drive.usercontent.google.com/download?id={fid}&export=download&confirm=t'
    r=subprocess.run(['curl','-sL','-m','90','-D',p+'.h','-o',p+'.bin',dl],capture_output=True)
    h=open(p+'.h','rb').read().decode('latin1').lower();b=open(p+'.bin','rb').read(400)
    ct=re.findall(r'content-type: ([^\r\n;]+)',h);ct=ct[-1] if ct else ''
    if b'<html' in b.lower() or 'text/html' in ct:os.rename(p+'.bin',p+'.html');return k,i,'html'
    ext={'application/pdf':'pdf'}.get(ct) or ('xlsx' if b[:2]==b'PK' else 'pdf' if b[:4]==b'%PDF' else 'bin')
    os.rename(p+'.bin',f'{p}.{ext}');return k,i,ext
with ThreadPoolExecutor(6) as ex:R=list(ex.map(run,jobs))
import collections;print(len(jobs),collections.Counter(r[2] for r in R))
json.dump(R,open('out/g99_dl_result.json','w'))
