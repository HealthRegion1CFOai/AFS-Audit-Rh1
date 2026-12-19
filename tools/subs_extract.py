# อ่านผลสำรวจ AFS (transaction-v2 ต่อหน่วย) -> out/subs.json : แถวย่อยของ 6 หมวดบัญชี (เฉพาะแถวที่ยอด != 0 + แม่ของมัน)
# ใช้: python tools/subs_extract.py <โฟลเดอร์ survey> [YYYY-MM-DD ที่ดึง]
import json,sys,glob,os,base64,re
src=sys.argv[1];asof=sys.argv[2] if len(sys.argv)>2 else ''
A={'1101020501','1102010101','1102010102','1102010108','1102050101','1102050102'}
out={};tot=0;LK={}
for f in glob.glob(os.path.join(src,'*.json')):
    code=os.path.basename(f)[:-5];j=json.load(open(f,encoding='utf-8'));rows=j if isinstance(j,list) else list(j.values())
    for a in A:
        grp=[r for r in rows if r['accountCode']==a or r['accountCode'].startswith(a+'-')]
        if not grp:continue
        top=next((r for r in grp if r['accountCode']==a),None)
        nz=[r for r in grp if r['accountCode']!=a and abs(r['amount'] or 0)>=0.005]
        keep=set();
        for r in nz:
            keep.add(r['accountCode']);
            if r['depth']==2:keep.add(r['accountCode'].rsplit('-',1)[0])
        rs=[[r['accountCode'],' '.join(r['accountName'].split()),r['depth'],round(r['amount'] or 0,2)] for r in grp if r['accountCode'] in keep]
        out[f'{code}|{a}']={'top':round((top or {}).get('amount') or 0,2),'ngf':round((top or {}).get('gfmisAmount') or 0,2),'n0':len([r for r in grp if r['accountCode']!=a and r['depth']==1]),'rows':sorted(rs,key=lambda x:x[0])}
        tot+=len(rs)
        dx=' '.join(((top or {}).get('differenceExplanation') or '').split())
        dxr=[[r['accountCode'],' '.join(r['accountName'].split()),' '.join(r['differenceExplanation'].split())] for r in grp if r['accountCode']!=a and r.get('differenceExplanation')]
        if dx:out[f'{code}|{a}']['dx']=dx
        if dxr:out[f'{code}|{a}']['dxr']=dxr
        # ลิงก์เอกสารแนบทุกแถวของบัญชีนี้ (ไม่ซ้ำตาม id)
        seen={};
        for r in grp:
            if not r.get('attachmentLink'):continue
            for x in json.loads(r['attachmentLink']):
                try:u=base64.b64decode(x['url']).decode() if x.get('type')=='link' else x['url']
                except Exception:continue
                m=re.search(r'/(?:d|folders)/([\w-]{15,})',u);fid=m.group(1) if m else u
                kd='sheet' if 'spreadsheets' in u else 'folder' if '/folders/' in u else 'file' if 'drive.google.com/file' in u else 'doc' if 'document' in u else 'other'
                e=seen.setdefault(fid,{'u':u.split('?')[0] if kd!='other' else u,'k':kd,'n':[],'r':[]})
                nm=' '.join(r['accountName'].split())
                if nm not in e['n'] and len(e['n'])<3:e['n'].append(nm)
                if len(e['r'])<14 and r['accountCode'] not in [q[0] for q in e['r']]:e['r'].append([r['accountCode'],r['depth'],round(r['amount'] or 0,2)])
        if seen:LK[f'{code}|{a}']=list(seen.values())
json.dump({'asof':asof,'cells':out,'links':LK},open('out/subs.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print(len(out),'cells',tot,'rows',os.path.getsize('out/subs.json')//1024,'KB')
