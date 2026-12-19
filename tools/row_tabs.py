# จับคู่ แถวบัญชีย่อย (ตารางยอดแยกหมวดย่อย) -> ชีต (tab) ในไฟล์ Google Sheets ที่แนบกับแถวนั้น -> d['rowTab'][cell][rowcode]=[ลิงก์ที่,ชื่อชีต,gid]
import json,re,os
P='out/doubts.json';d=json.load(open(P,encoding='utf-8'));T=json.load(open('out/sheet_tabs.json',encoding='utf-8')) if os.path.exists('out/sheet_tabs.json') else {}
TOP=['ตรวจสุขภาพ','สิ่งส่งตรวจ','UC','ประกันสังคม|ปกส','ทดแทน','กรมบัญชีกลาง','เบิกต้นสังกัด|ต้นสังกัด','พรบ','อปท','ชำระเงิน','ฉุกเฉิน','บริการเฉพาะ|CR','นอกเครือข่าย|นอกสังกัด','เครือข่าย','หน่วยงานอื่น','รูปแบบพิเศษ|พิเศษ','วัสดุ','สินค้า','ใช้จ่ายสูง|อุบัติเหตุ|72']
def feat(s):
    s=s.replace(' ','');f=set()
    for i,p in enumerate(TOP):
        if re.search(p,s):f.add(i)
    return f,('OP' in s.upper() and 'IP' not in s.upper().replace('OPD','OP')),('IP' in s.upper())
def sc(rn,tn):
    a,aop,aip=feat(rn);b,bop,bip=feat(tn)
    s=2*len(a&b)-len(b-a)-(len(a-b)>0)*0.5
    if aop and bip and not bop:s-=4
    if aip and bop and not bip:s-=4
    if (aop and bop)or(aip and bip):s+=1
    return s
out={};n=0
for k,L in d['links'].items():
    code,a=k.split('|');rows={r[0]:r[1] for r in (d['subs'].get(k) or {}).get('rows',[])};m={}
    for i,x in enumerate(L):
        if x['k']!='sheet':continue
        mm=re.search(r'/d/([\w-]+)',x['u']);tabs=(T.get(mm.group(1)) or {}).get('tabs') if mm else None
        if not tabs:continue
        for q in x.get('r',[]):
            c=q[0]
            if c==a:
                t=[t for t in tabs if re.search('สรุป|รวม',t[0])]
                if t and 'TOP' not in m:m['TOP']=[i+1,t[0][0],t[0][1]]
                continue
            p1=c.rsplit('-',1)[0] if q[1]==2 else c
            nm=rows.get(p1) or ' '.join(x['n'])
            best=max(tabs,key=lambda t:sc(nm,t[0]));
            if sc(nm,best[0])>=2 and p1 not in m:m[p1]=[i+1,best[0],best[1]];n+=1
    if m:out[k]=m
d['rowTab']=out;json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False);print('cells',len(out),'rows matched',n)
k='2100200305|1102050101';print(json.dumps(out.get(k),ensure_ascii=False)[:700])
