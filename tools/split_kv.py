import json
d=json.load(open('out/doubts.json',encoding='utf-8'));img=d.pop('imgstore',{})
json.dump(d,open('out/doubts_main.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
json.dump(img,open('out/imgstore.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print('split: doubts_main',len(json.dumps(d))//1024,'KB / imgstore',len(json.dumps(img))//1024,'KB  (อัปขึ้น KV ด้วย key doubts_main และ imgstore)')
