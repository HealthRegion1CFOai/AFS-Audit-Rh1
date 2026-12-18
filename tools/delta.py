# -*- coding: utf-8 -*-
"""หาสิ่งที่เปลี่ยนตั้งแต่รอบตรวจล่าสุด (ไม่ใช้ AI) → out/delta_report.json + out/recheck_queue.md
  python tools/delta.py --init                    สร้าง snapshot ฐาน (ยอดดิบปัจจุบัน + รายการไฟล์ใน D:)
  python tools/delta.py [--raw ไฟล์.xlsx] [--answers answers.json]   เทียบกับ snapshot
  python tools/delta.py --commit                  หลัง AI ตรวจซ้ำเสร็จ: ให้สถานะปัจจุบันเป็น snapshot ใหม่
สิ่งที่นับว่าเปลี่ยน (เฉพาะ 6 บัญชี): ยอด NGF/ที่หน่วยกรอกเปลี่ยน · ไฟล์ใหม่/หาย/ถูกแทนในโฟลเดอร์บัญชี · ข้อสงสัยที่ตอบ 'หน่วยแก้แล้ว'/'ให้ AI ดูภาพใหม่'"""
import json,os,sys,glob,openpyxl
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));OUT=os.path.join(ROOT,'out');SNAP=os.path.join(OUT,'snap.json')
LOC='D:/AFS_ไฟล์เอกสารตรวจ/';ACC=['1101020501','1102010101','1102010102','1102010108','1102050101','1102050102']
def arg(n):
    return sys.argv[sys.argv.index(n)+1] if n in sys.argv else None
def read_raw(x):
    ws=openpyxl.load_workbook(x,read_only=True,data_only=True).active;R=list(ws.iter_rows(values_only=True))
    codes={j:str(R[5][j]) for j in range(3,len(R[5]),3) if R[5][j]};A={}
    num=lambda v:v if isinstance(v,(int,float)) else 0
    for r in R[8:]:
        acc=r[1]
        if not acc or str(acc) not in ACC: continue
        for j,c in codes.items():
            n,dt=num(r[j]),num(r[j+1])
            if n or dt: A[f'{c}|{acc}']=[round(n,2),round(dt,2)]
    return A
def list_files():
    F={}
    for f in os.listdir(LOC):
        p=LOC+f
        if f.startswith('_') or not os.path.isdir(p): continue
        for a in os.listdir(p):
            if a[:10] in ACC and os.path.isdir(p+'/'+a):
                for x in os.listdir(p+'/'+a): F[f'{f}/{a}/{x}']=os.path.getsize(p+'/'+a+'/'+x)
    return F
def latest_raw():
    c=glob.glob('D:/OneDrive/AI/AFS/ข้อมูลดิบ_*.xlsx');return max(c,key=os.path.getmtime) if c else None
raw=arg('--raw') or latest_raw()
if '--init' in sys.argv or '--commit' in sys.argv:
    json.dump({'raw':raw,'amts':read_raw(raw),'files':list_files()},open(SNAP,'w',encoding='utf-8'),ensure_ascii=False)
    print('snapshot saved from',raw);sys.exit()
S=json.load(open(SNAP,encoding='utf-8'));cur_a=read_raw(raw);cur_f=list_files()
cells={}
def add(k,why): cells.setdefault(k,[]).append(why)
for k in set(S['amts'])|set(cur_a):
    o=S['amts'].get(k,[0,0]);n=cur_a.get(k,[0,0])
    if abs(o[0]-n[0])>0.005: add(k,f'ยอด NGF เปลี่ยน {o[0]:,.2f} → {n[0]:,.2f}')
    if abs(o[1]-n[1])>0.005: add(k,f'ยอดที่หน่วยกรอกเปลี่ยน {o[1]:,.2f} → {n[1]:,.2f}')
def cell_of(path):
    f,a,_=path.split('/');return f.split('_')[0]+'|'+a[:10]
for p in set(S['files'])|set(cur_f):
    if p not in S['files']: add(cell_of(p),'ไฟล์ใหม่/ถูกแทน: '+p.split('/')[-1])
    elif p not in cur_f: add(cell_of(p),'ไฟล์หายไป: '+p.split('/')[-1])
    elif S['files'][p]!=cur_f[p]: add(cell_of(p),'ขนาดไฟล์เปลี่ยน: '+p.split('/')[-1])
ans=arg('--answers')
if ans and os.path.exists(ans):
    A=json.load(open(ans,encoding='utf-8'));d=json.load(open(os.path.join(OUT,'doubts.json'),encoding='utf-8'))
    for it in d['items']:
        a=(A.get(it['id']) or {}).get('a','')
        if a in('หน่วยแก้แล้ว (ให้ AI ตรวจซ้ำ)','ให้ AI ดูภาพใหม่'): add(it['code']+'|'+it['acc'],f"เจ้าหน้าที่เขตขอให้ตรวจซ้ำ ({it['id']}: {a})")
sh=json.load(open(os.path.join(ROOT,'sheet.json'),encoding='utf-8'));nm={(r['cc'] or r['disb']):r['name'] for r in sh['rows']}
json.dump(cells,open(os.path.join(OUT,'delta_report.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
L=['# รายการที่ AI ต้องตรวจซ้ำ (เฉพาะที่เปลี่ยน)\n',f'ยอดดิบ: {raw}\n',f'จำนวนช่อง: {len(cells)}\n']
for k,w in sorted(cells.items()):
    c,a=k.split('|');L.append(f'## {c} {nm.get(c,"")} · {a}');L+=['- '+x for x in w];L.append('')
open(os.path.join(OUT,'recheck_queue.md'),'w',encoding='utf-8').write('\n'.join(L))
print('ช่องที่เปลี่ยน',len(cells),'→ out/recheck_queue.md')
