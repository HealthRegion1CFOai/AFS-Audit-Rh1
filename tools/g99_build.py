# -*- coding: utf-8 -*-
"""ช่อง (หน่วย × หมวด 1-18) จาก 99 รหัสบัญชีตามไฟล์ 21 ธ.ค. -> out/g99.json
ใช้: python tools/g99_build.py <โฟลเดอร์ survey> [YYYY-MM-DD]   (ไม่แตะ out/subs.json ของ 6 หมวดเดิม)
ต่อช่อง: amt/ngf=ผลรวมยอด AFS/NGF ของรหัสในหมวด, diff=ยอดต่าง, rows=รหัสที่มียอด, links=ลิงก์แนบ, auto=no ถ้าไม่มียอดและไม่มีลิงก์"""
import json,sys,glob,os,base64,re
src=sys.argv[1];asof=sys.argv[2] if len(sys.argv)>2 else ''
W=json.load(open(os.path.join(os.path.dirname(__file__),'groups18.json'),encoding='utf-8'))
G={};NM={}
for g in W['g']:
    for c,n in g['accs']:G[c]=g['no'];NM[c]=n
for c,n in W['fa']:G[c]=18;NM[c]=n
for c,n in W.get('ex',[]):G[c]=19;NM[c]=n
cells={}
for f in sorted(glob.glob(os.path.join(src,'*.json'))):
    u=os.path.basename(f)[:-5];j=json.load(open(f,encoding='utf-8'));rows=j if isinstance(j,list) else list(j.values())
    for r in rows:
        c=r['accountCode']
        if c not in G:continue
        k=f'{u}|{G[c]}';x=cells.setdefault(k,{'amt':0.0,'ngf':0.0,'rows':[],'links':{},'dx':[]})
        a=round(r.get('amount') or 0,2);n=round(r.get('gfmisAmount') or 0,2)
        x['amt']+=a;x['ngf']+=n
        if abs(a)>=.005 or abs(n)>=.005:x['rows'].append([c,NM[c],a,n])
        dx=' '.join((r.get('differenceExplanation') or '').split())
        if dx:x['dx'].append([c,dx])
        if r.get('attachmentLink'):
            for l in json.loads(r['attachmentLink']):
                try:uu=base64.b64decode(l['url']).decode() if l.get('type')=='link' else l['url']
                except Exception:continue
                m=re.search(r'/(?:d|folders)/([\w-]{15,})',uu);fid=m.group(1) if m else uu
                kd='sheet' if 'spreadsheets' in uu else 'folder' if '/folders/' in uu else 'file' if 'drive.google.com/file' in uu else 'doc' if 'document' in uu else 'other'
                e=x['links'].setdefault(fid,{'u':uu.split('?')[0] if kd!='other' else uu,'k':kd,'c':[]})
                if c not in e['c'] and len(e['c'])<6:e['c'].append(c)
for k,x in cells.items():
    x['amt']=round(x['amt'],2);x['ngf']=round(x['ngf'],2);x['diff']=round(x['amt']-x['ngf'],2);x['links']=list(x['links'].values())
    x['auto']='no' if not x['rows'] and not x['links'] else ''
json.dump({'asof':asof,'cells':cells},open('out/g99.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print(len(cells),'cells; auto-no',sum(1 for x in cells.values() if x['auto']))
