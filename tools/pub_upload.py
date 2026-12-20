# -*- coding: utf-8 -*-
"""อัปเฉพาะสำเนารายหน่วยที่เปลี่ยน (out/pub_changed.json) ขึ้น KV key pub:<code> ด้วย kv bulk put (กัน quota เขียน 1,000/วัน) แล้วบันทึก hash"""
import json,os,subprocess,shutil
NS='826e816bab1f4ef486eb4d52b115dbcf';chg=json.load(open('out/pub_changed.json'))
if chg:
    B=[{'key':'pub:'+c,'value':open(f'out/pub/{c}.json',encoding='utf-8').read()} for c in chg]
    json.dump(B,open('out/pub_bulk.json','w',encoding='utf-8'),ensure_ascii=False)
    npx=shutil.which('npx') or 'npx'
    r=subprocess.run([npx,'wrangler','kv','bulk','put','../out/pub_bulk.json','--namespace-id',NS,'--remote'],cwd='worker',capture_output=True,encoding='utf-8',shell=os.name=='nt');print(r.stdout[-300:],r.stderr[-300:])
    if r.returncode:raise SystemExit('upload failed')
shutil.copy('out/pub_hash.new.json','out/pub_hash.json');print('uploaded',len(chg))
