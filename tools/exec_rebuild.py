# -*- coding: utf-8 -*-
"""ประกอบ exec.html จาก out/exec2_tpl.html + out/exec_data.json (+ บล็อก DOCS เดิมใน exec.html) — หลังรัน exec_build.py
หน้าเว็บดึงสถานะรายช่องล่าสุดจาก Worker /public เองทุก 5 นาที จึงไม่ต้องรันซ้ำเมื่อเจ้าหน้าที่ปรับสถานะ (รันเมื่อมีข้อมูล AFS/ข้อสงสัยรอบใหม่)"""
raise SystemExit('เลิกใช้: แม่แบบเก่าจะทับแถบหมวด 7–19 ใน exec.html — แก้บล็อก EXEC_DATA ใน exec.html โดยตรง')
t=open('out/exec2_tpl.html',encoding='utf-8').read();d=open('out/exec_data.json',encoding='utf-8').read()
c=open('exec.html',encoding='utf-8').read();i=c.find('/*DOCS*/');j=c.find('/*END*/',i);docs=c[i+8:j]
open('exec.html','w',encoding='utf-8').write(t.replace('/*EXEC_DATA*/null/*END*/','/*EXEC_DATA*/'+d+'/*END*/').replace('/*DOCS*/null/*END*/','/*DOCS*/'+docs+'/*END*/'))
