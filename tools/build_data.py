# -*- coding: utf-8 -*-
"""สร้าง out/doubts.json (อัปขึ้น Worker KV — ห้ามขึ้น git) + sheet.json (สาธารณะ) จากไฟล์ร่างข้อสงสัย"""
import os,re,io,glob,json,base64,secrets,hashlib,sys
from openpyxl import load_workbook
import fitz
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XLSX=sys.argv[1] if len(sys.argv)>1 else r'D:\OneDrive\AI\AFS\29_ข้อสงสัย_ร่างสำหรับชีตศูนย์กลาง_17ธค69.xlsx'
SRC='D:/AFS_ไฟล์เอกสารตรวจ'
ITER=250000
ws=load_workbook(XLSX).worksheets[0]
hdr=[c.value for c in ws[1]]
def pick(code,acc,n=None):
    d=glob.glob(f'{SRC}/{code}_*/{acc}*/')
    if not d: return None
    fs=glob.glob(d[0]+(f'ไฟล์{n}_*.pdf' if n else '*.pdf'))
    fs=sorted(fs,key=lambda x:int(re.search(r'ไฟล์(\d+)_',x).group(1)))
    return fs[0] if fs else None
def img(f,pg,w=760):
    d=fitz.open(f); p=d[pg]; pm=p.get_pixmap(matrix=fitz.Matrix(w/p.rect.width,w/p.rect.width))
    im=Image.frombytes('RGB',(pm.width,pm.height),pm.samples)
    if im.width>im.height: im=im.rotate(-90,expand=True) if False else im
    im=im.crop((0,0,im.width,int(im.height*0.72)))  # ตัดส่วนล่างว่าง
    b=io.BytesIO(); im.save(b,'JPEG',quality=58); return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
SPECIAL={(2100200341,'1102050101'):3,(2100200342,'1102050101'):8,(2100200342,'1102050102'):17}
ACCNAME={'1101020501':'เงินฝากคลัง','1102010101':'ลูกหนี้เงินยืม ในงบ','1102010102':'ลูกหนี้เงินยืม นอกงบ','1102010108':'ลูกหนี้เงินยืม นอกงบ ฝากธนาคารพาณิชย์','1102050101':'ลูกหนี้การค้า-ภาครัฐ','1102050102':'ลูกหนี้การค้า-ภายนอก'}
items=[];cache={}
for r in ws.iter_rows(min_row=2,values_only=True):
    d=dict(zip(hdr,r)); code=int(d['รหัสศูนย์ต้นทุน']); acc=d['รหัสบัญชี']
    imgs=[]
    if str(code).startswith('21002003'):   # เฉพาะ รพช. (ไม่รวมงานเงินยืม/สสจ. ที่มีชื่อผู้ยืม)
        f=pick(code,acc,SPECIAL.get((code,acc)))
        if f:
            pages=[0]
            if acc=='1101020501' and code in (2100200330,2100200331): pages=[0,1]
            for pg in pages:
                k=(f,pg)
                if k not in cache: cache[k]=img(f,pg)
                imgs.append({'src':cache[k],'cap':f'{d["ชื่อหน่วยงาน"]} · {os.path.basename(os.path.dirname(f)).split("_")[0]} · {os.path.basename(f).split("_")[0]} หน้า {pg+1}'})
    items.append({'id':d['รหัสเรื่อง'],'prov':d['จังหวัด'],'disb':d['รหัสหน่วยเบิกจ่าย'],'code':str(code),'unit':d['ชื่อหน่วยงาน'],'acc':acc,'accName':ACCNAME.get(acc,acc),
      'type':d['ประเภท'],'reason':d['เหตุผลข้อแก้ไข (ตามชีตกองคลัง)'],'obs':d['ข้อสังเกตของ AI'],'diff':d['ผลต่าง/ยอดที่เกี่ยวข้อง (บาท)'],
      'share':d['พาธไฟล์บนแชร์เขต (ภายใน)'],'conf':d['ความมั่นใจ'],'imgs':imgs})
rules=[[c.value for c in row] for row in load_workbook(XLSX).worksheets[2].iter_rows(min_row=2)]

Q={'ยอด':'ช่วยตรวจใน AFS ว่ายอด/ผลต่างนี้ถูกต้องหรือไม่ และกรณีนี้ต้องให้หน่วยแก้ไข ชี้แจงผลต่าง หรือไม่ใช่ข้อผิด? ถ้าต้องแจ้งหน่วย โปรดระบุสิ่งที่ต้องแก้',
'รูปแบบ':'รูปแบบ/หัวรายงานนี้ถือว่าไม่ตรงแบบฟอร์มหลักที่ต้องให้หน่วยแก้หรือไม่ (ร้ายแรง / เล็กน้อยไม่ต้องแจ้ง)?',
'ไฟล์ไม่มี':'ยืนยันสถานะล่าสุดใน AFS ว่าหน่วยยังไม่ได้แนบเอกสารนี้จริงหรือไม่ และต้องแจ้งให้แนบหรือไม่?',
'ลายเซ็น':'ป้ายผู้ลงนามแบบนี้ถือว่าไม่ตรงแบบ (ผู้จัดทำ + ผู้รับรอง) และต้องแจ้งให้แก้หรือไม่?'}
for it in items:
    it['q']=Q.get(it['type'],Q['ยอด']); it['pubDefault']=it['obs']
sys.path.insert(0,os.path.join(ROOT,'tools'))
import sheet_rows as SR
rows=[]
for prov,disb,cc,name,typ,chk,P,Z in SR.D:
    v={}
    if P: v['1101020501']=SR.ST[P]
    if Z: v['1102010101']=SR.ST[Z]
    vals=list(v.values()); ok=sum(x==SR.ST['ok'] for x in vals); no=sum(x==SR.ST['no'] for x in vals); fx=len(vals)-ok-no
    rows.append({'prov':prov,'disb':disb,'cc':str(cc) if cc else '','name':name,'type':typ,'chk':chk,'ok':ok,'fx':fx,'no':no,'todo':153-ok-fx-no,'v':v})
import datetime
json.dump({'rows':rows,'cols':[{'code':c,'name':n} for c,n in SR.ACC],'read':'17 ธ.ค. 2569','src':'ชีตกองคลัง AFS_Checklist_สำหรับตรวจสอบ_2569.Ver2 แท็บ ตรวจทุกหน่วย (เขต 1)'},open(os.path.join(ROOT,'sheet.json'),'w',encoding='utf-8'),ensure_ascii=False)
os.makedirs(os.path.join(ROOT,'out'),exist_ok=True)
rules=[[c.value for c in row] for row in load_workbook(XLSX).worksheets[2].iter_rows(min_row=2)]
json.dump({'items':items,'rules':rules,'built':'2569-12-17'},open(os.path.join(ROOT,'out','doubts.json'),'w',encoding='utf-8'),ensure_ascii=False)
print(len(items),'items',len(rows),'rows')
