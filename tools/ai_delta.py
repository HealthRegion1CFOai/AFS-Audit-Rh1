# ติดป้าย New!! เมื่อ "ผลตรวจของ AI" ของช่องเปลี่ยนจากฐานเทียบ (out/ai_base.json)
# ใช้: python tools/ai_delta.py         -> เทียบกับฐาน แล้วใส่ d['aiDelta'] (ไม่แก้ฐาน)
#      python tools/ai_delta.py --reset -> ถือว่าเห็นทั้งหมดแล้ว (ฐาน=ปัจจุบัน, ล้างป้าย)
import json,sys,hashlib,os
P='out/doubts.json';d=json.load(open(P,encoding='utf-8'))
def sig(k):
    parts={'recon':d.get('recon',{}).get(k),'age':d.get('age',{}).get(k),'v':d.get('verdicts',{}).get(k)}
    for n in ('recon','age'):
        if isinstance(parts[n],dict):parts[n]={a:b for a,b in parts[n].items() if a not in ('files_used','on_30sep')}
    return hashlib.md5(json.dumps(parts,ensure_ascii=False,sort_keys=True).encode()).hexdigest()[:12]
keys=set(d.get('recon',{}))|set(d.get('age',{}))|set(d.get('verdicts',{}))
cur={k:sig(k) for k in keys}
B='out/ai_base.json'
if '--reset' in sys.argv or not os.path.exists(B):
    json.dump(cur,open(B,'w'),ensure_ascii=False);d['aiDelta']={};print('ตั้งฐานใหม่',len(cur),'ช่อง (ไม่มีป้าย)')
else:
    base=json.load(open(B));d['aiDelta']={k:1 for k,v in cur.items() if base.get(k)!=v};print('ช่องที่ผล AI เปลี่ยน/ใหม่จากฐาน:',len(d['aiDelta']))
json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False)
