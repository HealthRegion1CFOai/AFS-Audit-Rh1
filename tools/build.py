# -*- coding: utf-8 -*-
"""สร้าง data.enc.json (เข้ารหัส AES-GCM) จากไฟล์ร่างข้อสงสัย + ภาพหลักฐานที่ไม่มีข้อมูลผู้ป่วย
ใช้: python tools/build.py   (รหัสผ่านอ่านจาก .secret บรรทัดแรก ถ้าไม่มีจะสร้างใหม่)"""
import os,re,io,glob,json,base64,secrets,hashlib,sys
from openpyxl import load_workbook
import fitz
from PIL import Image
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XLSX=sys.argv[1] if len(sys.argv)>1 else r'D:\OneDrive\AI\AFS\29_ข้อสงสัย_ร่างสำหรับชีตศูนย์กลาง_17ธค69.xlsx'
SRC='D:/AFS_ไฟล์เอกสารตรวจ'
ITER=250000
sec=os.path.join(ROOT,'.secret')
if os.path.exists(sec): pw=open(sec,encoding='utf-8').read().split()[0]
else:
    pw='-'.join(secrets.token_hex(2) for _ in range(4)); open(sec,'w').write(pw+'\n')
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
payload=json.dumps({'items':items,'rules':rules,'built':'2569-12-17'},ensure_ascii=False).encode()
salt=os.urandom(16); iv=os.urandom(12)
key=hashlib.pbkdf2_hmac('sha256',pw.encode(),salt,ITER,32)
ct=AESGCM(key).encrypt(iv,payload,None)
out={'v':1,'iter':ITER,'salt':base64.b64encode(salt).decode(),'iv':base64.b64encode(iv).decode(),'ct':base64.b64encode(ct).decode()}
json.dump(out,open(os.path.join(ROOT,'data.enc.json'),'w'))
print(len(items),'items',sum(len(i['imgs']) for i in items),'images',len(payload)//1024,'KB plain')
