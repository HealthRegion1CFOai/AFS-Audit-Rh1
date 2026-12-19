# ดึงรายชื่อชีต+gid ของ Google Sheets แท้ (title ลงท้าย "Google ชีต") -> out/sheet_tabs.json
# ไฟล์ .xlsx ที่อัปโหลดใน Drive (title ".xlsx - Google ไดรฟ์") เข้าลิงก์ตรงชีตไม่ได้ -> เก็บชื่อชีตจากไฟล์ที่โหลดไว้ (ถ้ามี)
import json,re,subprocess,concurrent.futures as cf,os,glob,zipfile
d=json.load(open('out/doubts.json',encoding='utf-8'));ids={}
for k,L in d['links'].items():
    for x in L:
        if x['k']=='sheet':
            m=re.search(r'/d/([\w-]+)',x['u'])
            if m:ids.setdefault(m.group(1),k)
OLD=json.load(open('out/sheet_tabs.json',encoding='utf-8')) if os.path.exists('out/sheet_tabs.json') else {}
def get(sid):
    if sid in OLD and OLD[sid].get('tabs'):return sid,OLD[sid]
    try:t=subprocess.run(['curl','-sL','--max-time','30',f'https://docs.google.com/spreadsheets/d/{sid}/edit'],capture_output=True).stdout.decode('utf-8','replace')
    except Exception:return sid,{'native':False,'tabs':[]}
    ti=re.findall(r'<title>(.*?)</title>',t);native=bool(ti) and ti[0].rstrip().endswith('Google ชีต')
    tabs=[]
    if native:
        for m in re.finditer(r'\[(\d+),0,\\"(\d+)\\",\[\{\\"1\\":\[\[0,0,\\"((?:[^\\]|\\\\u[0-9a-fA-F]{4})*)\\"',t):
            nm=m.group(3).encode().decode('unicode_escape').encode('latin1','ignore').decode('utf-8','ignore') if '\\u' in m.group(3) else m.group(3)
            tabs.append([nm,m.group(2)])
    return sid,{'native':native,'tabs':tabs,'title':(ti[0] if ti else '')[:80]}
R={}
with cf.ThreadPoolExecutor(8) as ex:
    for sid,v in ex.map(get,ids):R[sid]=v
json.dump(R,open('out/sheet_tabs.json','w',encoding='utf-8'),ensure_ascii=False)
nat=sum(1 for v in R.values() if v['native']);print(len(R),'sheets; native',nat,'; with tabs',sum(1 for v in R.values() if v['tabs']))
