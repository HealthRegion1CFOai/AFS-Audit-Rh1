# -*- coding: utf-8 -*-
"""ใส่ประวัติการอัปเดตระบบ (out/releases.json — ไม่อยู่ใน repo สาธารณะ) ลง d['releases'] เพื่อให้เห็นเฉพาะเจ้าหน้าที่หลังล็อกอิน"""
import json,os
P='out/doubts.json';d=json.load(open(P,encoding='utf-8'))
if os.path.exists('out/releases.json'):
    d['releases']=json.load(open('out/releases.json',encoding='utf-8'));json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False);print('releases',len(d['releases']))
