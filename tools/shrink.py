# -*- coding: utf-8 -*-
"""บีบภาพหลักฐานใน out/doubts.json (data URI) ให้ด้านยาว<=1000px, JPEG q60 — KV จำกัด 25MB/คีย์"""
import json,base64,io,sys
from PIL import Image
p='out/doubts.json';d=json.load(open(p,encoding='utf-8'))
store=d.get('imgstore',{})
for it in d['items']:
    for im in it.get('imgs') or []:
        if 'src' not in im: continue
        h,b=im['src'].split(',',1)
        x=Image.open(io.BytesIO(base64.b64decode(b))).convert('RGB')
        if max(x.size)>1000: x.thumbnail((1000,1000))
        o=io.BytesIO();x.save(o,'JPEG',quality=55,optimize=True)
        src='data:image/jpeg;base64,'+base64.b64encode(o.getvalue()).decode()
        import hashlib;k=hashlib.md5(src.encode()).hexdigest()[:12];store[k]=src;im['h']=k;del im['src']
d['imgstore']=store
json.dump(d,open(p,'w',encoding='utf-8'),ensure_ascii=False)
import os;print('size MB',os.path.getsize(p)/1e6)
