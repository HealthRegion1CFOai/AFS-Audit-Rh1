# -*- coding: utf-8 -*-
"""ใส่ผลตรวจซ้ำรอบที่ 2 (recheckA/B.json จาก scratchpad) ลงข้อสงสัย: conf ใหม่ + it['recheck'] + ต่อท้ายคำถาม"""
import json,os
S='C:/Users/LENOVO/AppData/Local/Temp/claude/s/529106065144/scratchpad/'
R={}
for f in('recheckA.json','recheckB.json'):
    if os.path.exists(S+f): R.update(json.load(open(S+f,encoding='utf-8')))
P='out/doubts.json';d=json.load(open(P,encoding='utf-8'))
LBL={'CONFIRMED':'ยืนยันตามรอบแรก','CHANGED':'ตัวเลขต่างจากรอบแรก — ใช้ตัวเลขใหม่นี้','UNCLEAR':'ยืนยันไม่ได้ — ต้องให้คนเปิดดู'}
n=0
for it in d['items']:
    r=R.get(it['id'])
    if not r: continue
    it['conf']=r.get('conf') or it['conf']
    it['recheck']={'v':r['verdict'],'label':LBL.get(r['verdict'],r['verdict']),'note':r.get('note',''),'sum_ok':r.get('rows_sum_ok'),'read':r.get('read_total')}
    it['q']=it['q']+'\n\nตรวจซ้ำรอบที่ 2 (อ่านภาพขยายและบวกรายแถวใหม่แบบอิสระ): '+LBL.get(r['verdict'],'')+' — '+r.get('note','')
    n+=1
json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False)
print('recheck applied',n)
