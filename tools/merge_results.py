# -*- coding: utf-8 -*-
"""รวมผลตรวจจังหวัดใหม่ (resultPhrae/Nan/Mhs.json) เข้า out/doubts.json — idempotent (ตัดข้อ >T075 ทิ้งก่อน)
ไฟล์/ภาพอ่านจากสำเนา D:\\AFS_ไฟล์เอกสารตรวจ ; พาธที่แสดงยังเป็น UNC ของแชร์เขต"""
import json,os,io,sys,fitz
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));P=os.path.join(ROOT,'out','doubts.json')
S='C:/Users/LENOVO/AppData/Local/Temp/claude/s/529106065144/scratchpad/'
LOC='D:/AFS_ไฟล์เอกสารตรวจ/';UNC='\\\\10.0.0.247\\cfo_รวม\\#กองบริหารการคลัง (กค.)\\2570\\AFS_ไฟล์เอกสารตรวจ\\'
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import finalize_q as FQ
d=json.load(open(P,encoding='utf-8'));d['items']=[i for i in d['items'] if int(i['id'][1:])<=75]
sh=json.load(open(os.path.join(ROOT,'sheet.json'),encoding='utf-8'))
nm={};pv={}
for r in sh['rows']:
    k=r['cc'] or r['disb'];nm[k]=r['name'];pv[k]=(r['prov'],r['disb'])
ACCN={'1101020501':'เงินฝากคลัง','1102010101':'ลูกหนี้เงินยืม ในงบ','1102010102':'ลูกหนี้เงินยืม นอกงบ','1102010108':'ลูกหนี้เงินยืม-นอก รพ.','1102050101':'ลูกหนี้การค้า-ภาครัฐ','1102050102':'ลูกหนี้การค้า-ภายนอก'}
def folder(code):
    for n in os.listdir(LOC):
        if n.startswith(code+'_'): return n
def accdir(fol,acc):
    for n in os.listdir(LOC+fol):
        if n.startswith(acc+'_'): return n
def files(code,acc):
    f=folder(code)
    if not f: return None,[],''
    a=accdir(f,acc)
    if not a: return f,[],''
    return f,[{'name':x,'path':UNC+f+'\\'+a+'\\'+x} for x in sorted(os.listdir(LOC+f+'/'+a))],UNC+f+'\\'+a+'\\'
def imgs(it,fl,fol,a):
    out=[]
    if it['acc'] in('1102010101','1102010102','1102010108'): return out   # เงินยืมมีชื่อผู้ยืม
    for f in fl:
        if len(out)>=3 or not f['name'].lower().endswith('.pdf'):continue
        try: doc=fitz.open(LOC+fol+'/'+a+'/'+f['name'])
        except Exception: continue
        if len(doc)>3: continue
        for pg in range(min(len(doc),2)):
            if len(out)>=3:break
            im=Image.open(io.BytesIO(doc[pg].get_pixmap(dpi=90).tobytes('png'))).convert('RGB')
            if im.width>760: im=im.resize((760,int(im.height*760/im.width)))
            fn=S+'ev2/'+it['id']+'_'+f['name'][:6]+'_%d.jpg'%(pg+1);os.makedirs(S+'ev2',exist_ok=True);im.save(fn,quality=62)
            out.append((fn,f['name'].split('_')[0],pg+1))
    return out
n=max(int(i['id'][1:]) for i in d['items']);newv={};cand=[]
for rf in ('resultPhrae.json','resultNan.json','resultMhs.json','resultCnx.json','resultLpn.json','resultLpg.json','resultHosB.json','resultHosC.json','resultHosD.json','resultHosA.json','resultShare.json','resultForm.json'):
    if not os.path.exists(S+rf): print('ข้าม',rf);continue
    R=json.load(open(S+rf,encoding='utf-8'));newv.update(R['verdicts'])
    for x in R['doubts']:
        n+=1;code=str(x['code']);acc=str(x['acc']);fol,fl,sharep=files(code,acc)
        prov,disb=pv.get(code,('',''))
        it={'id':'T%03d'%n,'prov':prov,'disb':disb,'code':code,'unit':nm.get(code,code),'acc':acc,'accName':ACCN.get(acc,acc),'type':x['type'],'reason':x['reason'],'obs':x['obs'],'diff':x.get('diff'),'share':sharep or (UNC+'(ไม่พบโฟลเดอร์ในสำเนา D: — ยังไม่ทราบว่าหน่วยส่งหรือไม่)'),'conf':x['conf'],'imgs':[],'files':fl,'pubDefault':x['obs']}
        it['q']=FQ.q(it)
        if fol:
            a=accdir(fol,acc)
            for fn,nme,pg in imgs(it,fl,fol,a) if a else []:
                import base64
                it['imgs'].append({'src':'data:image/jpeg;base64,'+base64.b64encode(open(fn,'rb').read()).decode(),'cap':f"{it['unit']} · {acc} · {nme} หน้า {pg}"})
        d['items'].append(it)
d['verdicts'].update(newv)
json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False)
print('items',len(d['items']),'verdicts',len(d['verdicts']))
