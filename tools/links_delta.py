# เทียบ out/subs_prev.json (รอบก่อน) กับ out/subs.json (รอบนี้) -> out/links_delta.json
# ต่อช่อง: new=ลิงก์ใหม่, gone=ลิงก์ที่ถูกเอาออก, amt=[ยอดเก่า,ยอดใหม่] ถ้ายอดรายละเอียดประกอบเปลี่ยน
import json,os,re
def fid(u):
    m=re.search(r'/(?:d|folders)/([\w-]{15,})',u);return m.group(1) if m else u
D={}
if os.path.exists('out/subs_prev.json') and os.path.exists('out/subs.json'):
    a=json.load(open('out/subs_prev.json',encoding='utf-8'));b=json.load(open('out/subs.json',encoding='utf-8'))
    for k in set(a.get('links',{}))|set(b.get('links',{})):
        o={fid(x['u']):x['u'] for x in a.get('links',{}).get(k,[])};n={fid(x['u']):x['u'] for x in b.get('links',{}).get(k,[])}
        new=[n[i] for i in n if i not in o];gone=[o[i] for i in o if i not in n]
        if new or gone:D.setdefault(k,{}).update(new=new,gone=gone)
    for k,v in b['cells'].items():
        ov=a['cells'].get(k)
        if ov and abs(ov['top']-v['top'])>=0.005:D.setdefault(k,{})['amt']=[ov['top'],v['top']]
    print('เทียบ',a.get('asof'),'→',b.get('asof'),': ช่องที่เปลี่ยน',len(D))
else:print('ยังไม่มีรอบก่อน (out/subs_prev.json) — ยังไม่เทียบ')
json.dump(D,open('out/links_delta.json','w',encoding='utf-8'),ensure_ascii=False)
