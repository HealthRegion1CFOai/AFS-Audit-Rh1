# รวมผลกระทบยอด AFS (ยอดแยกหมวดย่อย) ↔ ไฟล์แนบ จาก scratchpad/recon/*.json -> d['recon'] + เตือนข้อสงสัยเดิมที่ขัดกัน
import json,glob,os,re
S='C:/Users/LENOVO/AppData/Local/Temp/claude/s/529106065144/scratchpad/recon/'
P='out/doubts.json';d=json.load(open(P,encoding='utf-8'));R={}
for f in glob.glob(S+'*.json'):
    try:R.update(json.load(open(f,encoding='utf-8')))
    except Exception as e:print('skip',f,e)
for f in sorted(glob.glob(S.replace('/recon/','/recon_r2/')+'*.json')):   # ตรวจซ้ำรอบ 2 (20 ธ.ค.) ทับผลเดิม
    try:R.update(json.load(open(f,encoding='utf-8')))
    except Exception as e:print('skip',f,e)
d['recon']=R;n=0
for it in d['items']:
    r=R.get(it['code']+'|'+it['acc'])
    if r and r.get('reg')=='พบทะเบียนคุม' and 'ทะเบียนคุม' in (it['reason']+it['obs']) and not it.get('aiNote'):
        it['aiNote']='AI ตรวจซ้ำจากไฟล์แนบครบทุกลิงก์: พบทะเบียนคุมแล้ว ('+(r.get('note') or '')[:160]+') — ข้อสงสัยนี้อาจไม่เป็นจริงแล้ว ดูกล่อง "ผลเทียบกับเอกสารแนบ"';n+=1
json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False)
import collections;print('recon cells',len(R),dict(collections.Counter(v.get('status') for v in R.values())),'items warned',n)

# คำชี้แจงผลต่างที่หน่วยกรอกใน AFS -> แนบกับข้อสงสัยชนิด 'ยอด'
import json as _j
_P='out/doubts.json';_d=_j.load(open(_P,encoding='utf-8'));_n=0
for _it in _d['items']:
    _s=_d.get('subs',{}).get(f"{_it['code']}|{_it['acc']}") or {}
    _x=_s.get('dx') or '; '.join(r[2] for r in _s.get('dxr',[]))
    if _x and _it['type'] in ('ยอด','ข้อสังเกต'):_it['dxNote']=_x[:600];_n+=1
_j.dump(_d,open(_P,'w',encoding='utf-8'),ensure_ascii=False);print('dxNote items',_n)
