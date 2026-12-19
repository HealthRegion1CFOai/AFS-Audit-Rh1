import json,glob
S='C:/Users/LENOVO/AppData/Local/Temp/claude/s/529106065144/scratchpad/recon_age2/'
P='out/doubts.json';d=json.load(open(P,encoding='utf-8'));R={}
for f in glob.glob(S+'g*.json'):
    try:R.update(json.load(open(f,encoding='utf-8')))
    except Exception as e:print('skip',f,e)
d['age']=R;json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False)
import collections;print('age cells',len(R),dict(collections.Counter(v.get('status') for v in R.values())))
