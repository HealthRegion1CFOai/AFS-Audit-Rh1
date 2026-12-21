# -*- coding: utf-8 -*-
"""ขั้นสุดท้ายก่อนอัปขึ้น KV: เขียนคำถามเฉพาะราย + สร้างผลตรวจรายช่อง (checks) ใส่ out/doubts.json"""
import json,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));P=os.path.join(ROOT,'out','doubts.json')
d=json.load(open(P,encoding='utf-8'))
def q(it):
    h=f"{it['unit']} · {it['acc']} {it['accName']}\n(ข้อมูลจากไฟล์ที่ดึง 16–17 ธ.ค. 69 — ถ้าหน่วยแก้ไขแล้วให้ตอบ 'หน่วยแก้แล้ว')\nสิ่งที่ AI พบ: {it['obs']}\n"
    t=it['type']
    if t=='ไฟล์ไม่มี':
        return h+"คำถาม:\n1) ใน AFS ตอนนี้หน่วยนี้แนบเอกสารของบัญชีนี้แล้วหรือยัง (ที่ AI ตรวจคือชุดที่ดึงไว้ 16–17 ธ.ค. 69 หน่วยอาจแก้ไขใหม่แล้ว)?\n2) ถ้ายังไม่แนบหรือแนบไม่ครบ ให้แจ้งหน่วยแนบ/แก้ไขภายในวันที่เท่าไร?\nตอบด้วย: แจ้งหน่วย (ระบุกำหนด) / หน่วยแนบแล้ว (ให้ AI ดึงใหม่) / ไม่ต้องมีเอกสาร"
    if t=='ยอด':
        return h+"คำถาม:\n1) ยอด/ผลต่างตามที่ AI อ่านจากไฟล์ตรงกับที่เห็นใน AFS หรือไม่?\n2) ถ้าตรง ถือเป็นข้อผิดที่ต้องให้หน่วยแก้ไข หรือให้หน่วยชี้แจงผลต่างในช่อง 'ชี้แจงผลต่าง' ก็พอ?\nตอบด้วย: แจ้งหน่วยให้แก้ / ชี้แจงผลต่างพอ / ไม่ใช่ข้อผิด / ให้ AI ดูภาพใหม่"
    if t=='ลายเซ็น':
        return h+"คำถาม:\n1) ป้ายผู้ลงนามแบบนี้ ถือว่าไม่ตรงแบบ (ต้องมี ผู้จัดทำ + ผู้รับรอง) และต้องแจ้งให้แก้หรือไม่?\n2) ถ้าใช้ตำแหน่งอื่นแทนผู้รับรองได้ ขอให้ระบุตำแหน่งที่ยอมรับเป็นกติกากลาง\nตอบด้วย: แจ้งหน่วยให้แก้ / ยอมรับ (ระบุตำแหน่งใน 'คำอธิบาย') / ต้องถามหน่วยก่อน"
    return h+"คำถาม:\n1) ไฟล์ที่ AI เปิดดู (ดูภาพ/รายชื่อไฟล์ด้านล่าง) คือชุดเดียวกับที่หน่วยแนบใน AFS หรือไม่?\n2) ประเด็นรูปแบบนี้ไม่ตรงแบบฟอร์มหลักในระดับใด — ต้องแจ้งหน่วยแก้ (ร้ายแรง) หรือเล็กน้อยไม่ต้องแจ้ง (ระบุเป็นกติกากลางถ้าใช้กับทุกหน่วย)?\nตอบด้วย: แจ้งหน่วยให้แก้ / เล็กน้อยไม่ต้องแจ้ง / ต้องถามหน่วยก่อน"
for i in d['items']: i['q']=q(i)
# ---- ผลตรวจรายช่อง ----
B='\\\\10.0.0.247\\cfo_รวม\\#กองบริหารการคลัง (กค.)\\2570\\AFS_ไฟล์เอกสารตรวจ\\'
ACCF={'1101020501':'1101020501_เงินฝากคลัง','1102010101':'1102010101_ลูกหนี้เงินยืม-ในงบ','1102010102':'1102010102_ลูกหนี้เงินยืม-นอกงบ','1102010108':'1102010108_ลูกหนี้เงินยืม-นอก รพ.','1102050101':'1102050101_ลูกหนี้การค้า-ภาครัฐ','1102050102':'1102050102_ลูกหนี้การค้า-ภายนอก'}
SSJ=[2100200154,2100200156,2100200158,2100200162,2100200164,2100200166,2100200169,2100200171]
SCOPE=SSJ+list(range(2100200326,2100200343))+list(range(2100200368,2100200375))
doubt={(i['code'],i['acc']) for i in d['items']}
chk={}
LOC='D:/AFS_ไฟล์เอกสารตรวจ/'
def lst(code,acc):
    try:
        f=[n for n in os.listdir(LOC) if n.startswith(code+'_')][0];a=[n for n in os.listdir(LOC+f) if n.startswith(acc+'_')][0]
        return [{'name':x,'path':B+f+'\\'+a+'\\'+x} for x in sorted(os.listdir(LOC+f+'/'+a))]
    except Exception: return []
d['checks']={}
S='C:/Users/LENOVO/AppData/Local/Temp/claude/s/529106065144/scratchpad/'
V={}
for f in ('verdictA.json','verdictB.json','verdictC.json'):
    if os.path.exists(S+f): V.update(json.load(open(S+f,encoding='utf-8')))
for f in ('resultPhrae.json','resultNan.json','resultMhs.json','resultCnx.json','resultLpn.json','resultLpg.json','resultHosB.json','resultHosC.json','resultHosD.json','resultHosA.json'):
    if os.path.exists(S+f): V.update(json.load(open(S+f,encoding='utf-8'))['verdicts'])
d['verdicts']=V

# --- กติกาลายเซ็น ทางเลือก ข. (ผู้ใช้ตัดสิน 17 ธ.ค. 69) ---
import re
EXC=re.compile(r'คนเดียว|เฉพาะ|เพียง ?1|ไม่มีช่อง|ไม่มีรายงาน|ไม่ครอบคลุม|ไม่เห็นหน้า|ไม่มีเอกสาร|ไม่พบ|ไม่มีป้าย ?ผู้จัดทำ|ไม่ใช่ลายเซ็นรับรอง')
REASON=' || ⚠ ยังไม่ผ่าน มีข้อสงสัย (รอเจ้าหน้าที่เขตสอบถามกองคลัง): ผู้จัดทำมีชื่อและลายเซ็นครบ และมีผู้ลงนามอีกช่องหนึ่งซึ่งเป็นผู้มีอำนาจ (ผอ./หัวหน้าส่วนราชการ/นพ.สสจ.) แต่คำกำกับในแบบไม่ใช่ "ผู้รับรอง" ตามแบบหลัก — ต้องให้กองคลังยืนยันว่าหัวหน้าส่วนราชการลงนามแทนผู้รับรองได้หรือไม่ ถ้าไม่ได้ ให้หน่วยแก้เป็นผู้รับรอง'
SIGNQ=[]
for k,x in V.items():
    if x['sign']=='ไม่ครบ' and 'ป้าย' in x['sign_note'] and ('ผู้จัดทำ' in x['sign_note'] or 'ผู้รายงาน' in x['sign_note']) and not EXC.search(x['sign_note']):
        x['sign']='ยังไม่ผ่าน มีข้อสงสัย';x['sign_note']=x['sign_note']+REASON;SIGNQ.append(k)
SIGNQ+=[k for k,x in V.items() if x['sign'].startswith('ยังไม่ผ่าน') and k not in SIGNQ]  # ชุด รพ. ตั้งค่านี้มาเอง
d['signq']=SIGNQ
print('sign rule B applied to',len(SIGNQ),'cells')
OK={'ตรง','ครบ','ถูกต้อง','ไม่ต้องมี','ถูกต้องครบถ้วน','ไม่มี'}   # 'ไม่มี' = NGF 0 ไม่มียอด (ไม่ใช่ข้อบกพร่อง)
for k in V:
    if tuple(k.split('|')) in doubt: continue
    d['checks'][k]={'r':'ผ่าน','files':lst(*k.split('|'))}
for k,c in d['checks'].items():
    v=V.get(k)
    if not v or c['r']=='ยังไม่ได้ตรวจ': continue
    # กติกา 18 ธ.ค.69 (ผู้ใช้): แบบฟอร์มไม่ตรงมาตรฐาน = ให้ จนท.เขตพิจารณา ปีแรกอนุโลมได้ -> เป็นข้อสังเกต ไม่ใช่ข้อบกพร่อง
    if v['form'] not in OK and v['form'] not in ('ไม่ได้ตรวจ','ถูกต้องแต่มีข้อสังเกต','ยังไม่ผ่าน มีข้อสงสัย'):
        v['form_note']='[แบบฟอร์มไม่ตรงมาตรฐาน — ให้ จนท.สำนักงานเขตพิจารณา (ปีแรก อาจอนุโลมได้)] '+str(v['form'])+' '+str(v.get('form_note',''));v['form']='ถูกต้องแต่มีข้อสังเกต'
    vals=[v['ngf'],v['reg'],v['sign'],v['form']]
    if v['ngf']=='ไม่มี' and all(x=='ไม่ได้ตรวจ' for x in vals[1:]): c['r']='ผ่าน';c['note']='NGF = 0 ไม่มียอดคงเหลือ จึงไม่ต้องมีเอกสาร (ไม่ใช่ข้อบกพร่อง)'
    elif all(x=='ไม่ได้ตรวจ' for x in vals): c['r']='ยังไม่ได้ตรวจ';c['note']='ยังไม่มีผลตรวจบัญชีนี้ของหน่วยนี้ (ไฟล์ผลตรวจเดิมไม่ครอบคลุม)'
    elif any(x not in OK and x not in('ไม่ได้ตรวจ','ถูกต้องแต่มีข้อสังเกต','ยังไม่ผ่าน มีข้อสงสัย') for x in vals): c['r']='พบข้อบกพร่อง';c['note']='AI พบข้อบกพร่องตามสรุปด้านบน แต่ยังไม่ได้ตั้งเป็นคำถามให้เจ้าหน้าที่เขต'
    elif any(x.startswith('ยังไม่ผ่าน') for x in vals): c['r']='รอสอบถามกองคลัง';c['note']='ผู้รับรองเป็นหัวหน้าส่วนราชการ/ไม่มีคำกำกับ "ผู้รับรอง" — รอเจ้าหน้าที่เขตสอบถามกองคลัง (ดูเหตุผลในข้อ "ลายเซ็น")'
    elif any(x=='ไม่ได้ตรวจ' for x in vals): c['r']='ตรวจบางส่วน';c['note']='บางข้อยังไม่ได้ตรวจ ดูสรุปด้านบน'
    elif 'ถูกต้องแต่มีข้อสังเกต' in vals: c['r']='ผ่านมีข้อสังเกต'
json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False)
print(len(d['items']),'items;',len(chk),'ช่องตรวจแล้ว ไม่มีข้อสงสัย')
import subprocess,sys;subprocess.run([sys.executable,'tools/amts.py'],check=True)
subprocess.run([sys.executable,'tools/signq_items.py'],check=True)
subprocess.run([sys.executable,'tools/apply_recheck.py'],check=True)
subprocess.run([sys.executable,'tools/shrink.py'],check=True)
subprocess.run([sys.executable,'tools/files_sel.py'],check=True)
subprocess.run([sys.executable,'tools/zatt.py'],check=True)
subprocess.run([sys.executable,'tools/learn.py'],check=True)
subprocess.run([sys.executable,'tools/propose.py'],check=True)

subprocess.run([sys.executable,'tools/subs.py'],check=True)
subprocess.run([sys.executable,'tools/row_tabs.py'],check=True)
subprocess.run([sys.executable,'tools/recon_apply.py'],check=True)
subprocess.run([sys.executable,'tools/age_apply.py'],check=True)
subprocess.run([sys.executable,'tools/ai_delta.py'],check=True)
subprocess.run([sys.executable,'tools/releases_apply.py'],check=True)
subprocess.run([sys.executable,'tools/pub_build.py'],check=True)   # สำเนากล่องที่เปิดให้หน่วยดู (ต้องรัน tools/pub_upload.py ต่อเพื่ออัป KV)
subprocess.run([sys.executable,'tools/split_kv.py'],check=True)
