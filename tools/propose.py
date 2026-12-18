# -*- coding: utf-8 -*-
"""เสนอ 'สถานะที่ควรลงชีตกองคลัง' ต่อช่อง (หน่วย×บัญชี) ตามรายการ 10 สถานะทางการ (FJ6:FJ15) → d['prop']
เป็นข้อเสนอของ AI เท่านั้น ไม่เขียนชีต · ช่องที่เป็นข้อสงสัยรอกองคลัง (ลายเซ็นผู้รับรอง) ไม่เสนอสถานะ"""
import json,os,collections
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));P=os.path.join(ROOT,'out','doubts.json')
d=json.load(open(P,encoding='utf-8'));sh=json.load(open(os.path.join(ROOT,'sheet.json'),encoding='utf-8'))
ACC=['1101020501','1102010101','1102010102','1102010108','1102050101','1102050102']
S_OK,S_INC,S_NOF,S_SIG,S_NOSUM_SS,S_NOSUM,S_AMT,S_NOACC,S_OTH='ถูกต้องครบถ้วน','แนบเอกสารไม่ครบถ้วน','ไม่แนบเอกสาร','เอกสารไม่มีลายเซ็นผู้จัดทำ/ผู้รับรอง','ไม่แนบแบบสรุป (สสจ.)','ไม่แนบแบบสรุปรายละเอียดประกอบรายงานการเงิน','กรอกจำนวนเงินไม่ถูกต้อง','ไม่มีรายการบัญชี','อื่น ๆ'
typ={(r['cc'] or r['disb']):r['type'] for r in sh['rows']};zs={(r['cc'] or r['disb']):set(r.get('z') or []) for r in sh['rows']}
sq=set(d.get('signq',[]));by=collections.defaultdict(list)
for i in d['items']: by[i['code']+'|'+i['acc']].append(i)
prop={}
for r in sh['rows']:
    c=r['cc'] or r['disb']
    for a in ACC:
        k=c+'|'+a;its=[i for i in by.get(k,[]) if i['type'] not in('ข้อสังเกต','หน่วยเบิกจ่าย')];v=d['verdicts'].get(k);ck=d['checks'].get(k)
        cand=[]
        def add(s,w,i=None):cand.append((s,w,i['id'] if i else None))
        for i in its:
            t=i['type'];txt=i['reason']+' '+i['obs']
            if t=='ยอด' and (i.get('diff') or 0): add(S_AMT,'ยอดต่างจาก NGF/หลักฐาน',i)
            elif t in('ไฟล์ไม่มี','ไม่พบเอกสาร'): add(S_NOF,'ไม่พบไฟล์แนบ (ต้องยืนยันกับ AFS ล่าสุดก่อน)',i)
            elif 'แบบสรุป' in txt and t!='ลายเซ็น': add(S_NOSUM_SS if typ.get(c)=='สสจ' else S_NOSUM,'ไม่แนบ/ไม่ใช่แบบสรุปตามแบบ',i)
            elif t=='ลายเซ็น':
                if k not in sq: add(S_SIG,'ลายเซ็นผู้จัดทำ/ผู้รับรองไม่ครบ',i)
            elif t in('ทะเบียนคุม','ทะเบียน') or 'ไม่มีทะเบียน' in i['reason'] or 'ช่อง (2)' in txt: add(S_INC,'ไม่มีทะเบียนคุม/ช่อง (2) ว่าง',i)
            else: add(S_OTH,i['reason'][:60],i)
        if v and v['ngf']=='ไม่ตรง' and not any(x[0]==S_AMT for x in cand): add(S_AMT,'ยอดไม่ตรงตามผลตรวจ')
        if v and v['sign']=='ไม่ครบ' and not any(x[0]==S_SIG for x in cand): add(S_SIG,'ลายเซ็นไม่ครบ')
        order=[S_AMT,S_NOF,S_NOSUM_SS,S_NOSUM,S_SIG,S_INC,S_OTH]
        if cand:
            cand.sort(key=lambda x:order.index(x[0]));s=cand[0][0]
            prop[k]={'s':s,'why':sorted({x[1] for x in cand if x[0]==s}),'also':sorted({x[0] for x in cand if x[0]!=s}),'ids':sorted({x[2] for x in cand if x[2]})}
        elif k in sq: prop[k]={'s':'','why':['ผู้รับรองเป็นหัวหน้าส่วนราชการ/ไม่มีป้าย — รอสอบถามกองคลัง ยังไม่เสนอสถานะ'],'also':[],'ids':[i['id'] for i in by.get(k,[])]}
        elif a in zs.get(c,set()) and not by.get(k): prop[k]={'s':S_NOACC,'why':['NGF และยอดที่หน่วยกรอก = 0'],'also':[],'ids':[]}
        elif ck and ck['r'] in('ผ่าน','ผ่านมีข้อสังเกต'): prop[k]={'s':S_OK,'why':['AI ตรวจแล้ว'+(' (มีข้อสังเกต)' if ck['r']!='ผ่าน' else '')],'also':[],'ids':[]}
d['prop']=prop;json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False)
print('prop',len(prop),dict(collections.Counter(v['s'] or '(รอกองคลัง)' for v in prop.values())))
