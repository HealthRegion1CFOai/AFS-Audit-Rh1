# -*- coding: utf-8 -*-
"""สร้าง flow.html (แผนภาพการทำงานเชื่อมต่อกัน) — ไม่มีข้อมูลหน่วยใดๆ"""
C={'man':('#fff4e0','#d35400'),'ai':('#f0e6ff','#6c3fb5'),'auto':('#e3f1fb','#2874A6'),'web':('#e6f4ea','#1E8449'),'ext':('#f2f3f4','#7f8c8d')}
N={ # id:(x,y,w,h,kind,lines)
'A1':(30,70,250,86,'ext',['หน่วย 115 แห่ง','ส่งเอกสารแนบ + กรอกยอดใน AFS']),
'A2':(330,70,260,86,'man',['เจ้าหน้าที่เขต 👤 ล็อกอิน AFS','ส่งออกยอดดิบ + ดึงไฟล์แนบ (ต้องคนทำ)']),
'A3':(640,70,260,86,'auto',['สำเนาในเครื่อง D:','เอกสารรายหน่วย×บัญชี + ยอดดิบ xlsx']),
'A4':(950,70,250,86,'auto',['delta.py เทียบสิ่งที่เปลี่ยน','→ recheck_queue (ตรวจเฉพาะช่องที่เปลี่ยน)']),
'B1':(30,250,250,100,'ai',['🤖 AI (agent) อ่านเอกสาร','เทียบแบบฟอร์ม ยอด ทะเบียนคุม ลายเซ็น','ตามกติกา 22 / 24 / 27 / 41']),
'B2':(330,250,260,100,'auto',['result*.json','ผลตรวจรายช่อง + ข้อสงสัย + ความมั่นใจ']),
'B3':(640,250,260,100,'auto',['merge + finalize','กฎลายเซ็นข · ข้อเสนอสถานะ 10 แบบ','ข้อเสนอจากกติกาที่เรียนรู้ · 0/0 + เอกสารแนบ']),
'B4':(950,250,250,100,'auto',['doubts.json','อัปขึ้น Cloudflare KV (wrangler)','+ PDF ที่เปิดดูได้ 266 ไฟล์']),
'C1':(30,440,250,100,'web',['Worker + KV (Cloudflare)','ล็อกอิน · /answer · /mark','/public · /file (ต้องล็อกอิน)']),
'C2':(330,440,260,100,'web',['GitHub Pages','app.js · sheet.json','(เปลี่ยนโค้ดเท่านั้นที่ต้อง push)']),
'C3':(640,440,260,100,'ext',['ชีตกองคลัง "ตรวจทุกหน่วย"','อ่านอย่างเดียว ไม่เขียน','→ sheet.json (สถานะ P, Z)']),
'D1':(30,630,260,120,'man',['หลังบ้านเจ้าหน้าที่เขต 👤','กรอบสี · เปิดไฟล์ · ดูข้อเสนอ AI','ตอบข้อสงสัย · ติ๊กใช้ซ้ำ','ยืนยันถูกต้องรายช่อง · ป้ายสถานะแจ้งหน่วย']),
'D2':(340,630,250,120,'web',['หน้าสาธารณะ (หน่วย)','ช่องผ่าน / ไม่มีรายการบัญชี','รายการแจ้งแก้ไข + กำหนด + สถานะ','เห็นเฉพาะที่เขตยืนยันแล้ว']),
'D3':(640,630,260,120,'man',['ส่งออก CSV สถานะที่เสนอ','เจ้าหน้าที่ไปลงชีตกองคลังเอง','(ระบบไม่เขียนชีต)']),
'D4':(950,630,250,120,'ext',['หน่วยเห็นรายการ → แก้ใน AFS','→ แจ้งเขต / ส่งใหม่','(วนกลับไปต้นทาง)']),
}
E=[ # from,to,label,waypoints(optional),dashed
('A1','A2','',[],0),('A2','A3','',[],0),('A3','A4','',[],0),
('A4','B1','มีช่องที่เปลี่ยน',[(1075,200),(155,200)],0),
('B1','B2','',[],0),('B2','B3','',[],0),('B3','B4','',[],0),
('B4','C1','อัปข้อมูล (ไม่ต้อง push)',[(1075,395),(155,395)],0),
('C3','C2','',[],0),
('C1','D1','API ล็อกอิน',[],0),
('C2','D2','โหลดหน้า',[],0),
('C1','D2','/public (รีเฟรชเองทุก 1 นาที)',[(250,575),(400,575)],0),
('D1','C1','',[(60,600),(60,540)],0),
('D1','D3','',[],0),
('D2','D4','',[],0),
('D4','A1','หน่วยแก้ไขแล้ว',[(1360,690),(1360,30),(155,30)],1),
('D1','B1','',[(12,690),(12,300)],1),
]
def side(n,t):
    x,y,w,h=N[n][:4];return {'l':(x,y+h/2),'r':(x+w,y+h/2),'t':(x+w/2,y),'b':(x+w/2,y+h)}[t]
def route(a,b,wp):
    ax,ay,aw,ah=N[a][:4];bx,by,bw,bh=N[b][:4]
    if wp:
        s=side(a,'t' if wp[0][1]<ay else 'b' if wp[0][1]>ay+ah else 'r')
        e=side(b,'t' if wp[-1][1]<by else 'b' if wp[-1][1]>by+bh else 'l')
        if a=='D1' and b=='C1': s=(60,ay);e=(60,by+bh)
        if a=='D1' and b=='B1': s=(30,ay+40);e=(30,by+50)
        if a=='D4' and b=='A1': s=(1200,ay+60);e=(155,70)
        if a=='D4' and b=='A1': wp=[(1360,690),(1360,30),(155,30)]
        if a=='C1' and b=='D2': s=(250,540);e=(400,by)
        return [s]+wp+[e]
    if ay==by: return [side(a,'r'),side(b,'l')]
    return [side(a,'b'),side(b,'t')]
svg=['<svg viewBox="0 0 1390 790" xmlns="http://www.w3.org/2000/svg" font-family="Sarabun,Tahoma,sans-serif">','<defs><marker id="ar" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0,0L10,4L0,8z" fill="#555"/></marker></defs>']
for y,t in ((60,'① ต้นทาง: AFS → สำเนาในเครื่อง'),(240,'② AI ตรวจ → ข้อมูลผลตรวจ'),(430,'③ เก็บและให้บริการ'),(620,'④ ผู้ใช้งานและวงจรแก้ไข')):
    svg.append(f'<text x="640" y="{y}" font-size="15" font-weight="700" fill="#1F4E79">{t}</text>')
for a,b,l,wp,ds in E:
    pts=route(a,b,wp);d=' '.join(f'{x},{y}' for x,y in pts)
    svg.append(f'<polyline points="{d}" fill="none" stroke="#555" stroke-width="2" {"stroke-dasharray=\"6 5\" " if ds else ""}marker-end="url(#ar)"/>')
    if l:
        mx,my=pts[len(pts)//2] if len(pts)>2 else ((pts[0][0]+pts[1][0])/2,(pts[0][1]+pts[1][1])/2)
        mx,my={'A4':(520,196),'B4':(430,391),'C1':(260,570),'D4':(1180,24)}.get(a,(mx,my)) if (a,b) in (('A4','B1'),('B4','C1'),('C1','D2'),('D4','A1')) else (mx,my)
        svg.append(f'<text x="{mx+6}" y="{my-5}" font-size="12" fill="#333" stroke="#fff" stroke-width="3" paint-order="stroke">{l}</text>')
svg.append('<text transform="translate(66,598)" font-size="12" fill="#333">คำตอบ / ยืนยัน → KV</text>')
svg.append('<text transform="translate(26,650) rotate(-90)" font-size="12" fill="#6c3fb5">คำตอบเขต → AI เรียนรู้ (learn.py)</text>')
for k,(x,y,w,h,kd,ls) in N.items():
    f,s=C[kd];svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{f}" stroke="{s}" stroke-width="2.5"/>')
    for i,t in enumerate(ls):
        svg.append(f'<text x="{x+w/2}" y="{y+24+i*(h-30)/max(len(ls)-0.4,1)+ (6 if len(ls)<3 else 0)}" text-anchor="middle" font-size="{14 if i==0 else 12}" font-weight="{700 if i==0 else 400}" fill="#222">{t}</text>')
svg.append('</svg>')
leg=''.join(f'<span><i style="background:{f};border-color:{s}"></i>{t}</span>' for k,t in (('man','คนทำ (ต้องมีเจ้าหน้าที่)'),('ai','AI ทำ'),('auto','ทำอัตโนมัติ/สคริปต์'),('web','เว็บ'),('ext','ระบบ/แหล่งภายนอก')) for f,s in [C[k]])
H=f'''<!DOCTYPE html><html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ภาพรวมการทำงาน — ตรวจเอกสาร AFS เขต 1</title>
<style>body{{font-family:Sarabun,Tahoma,sans-serif;margin:0;background:#fafafa;color:#222}}header{{background:#1F4E79;color:#fff;padding:12px 18px}}header a{{color:#ffd966;margin-right:14px}}main{{padding:12px 16px}}.lg{{display:flex;flex-wrap:wrap;gap:14px;margin:8px 0;font-size:14px}}.lg i{{display:inline-block;width:16px;height:16px;border:2.5px solid;border-radius:4px;vertical-align:middle;margin-right:5px}}svg{{width:100%;max-width:1340px;background:#fff;border:1px solid #ddd;border-radius:10px}}.note{{max-width:1100px;font-size:15px;line-height:1.6}}.note li{{margin:4px 0}}</style></head><body>
<header><b>ภาพรวมการทำงาน (Flow) — ตรวจเอกสารประกอบงบการเงิน AFS ปี 2569 เขตสุขภาพที่ 1</b><div style="margin-top:6px"><a href="index.html">หน้าติดตามสาธารณะ</a><a href="admin.html">หลังบ้าน</a></div></header>
<main><div class="lg">{leg}<span>เส้นประ = วงจรย้อนกลับ</span></div>{''.join(svg)}
<div class="note"><h3>อ่านภาพนี้อย่างไร</h3><ol>
<li><b>ต้นทาง:</b> หน่วยส่งเอกสารใน AFS → เจ้าหน้าที่เขตล็อกอินดึงไฟล์และส่งออกยอดดิบ (ขั้นนี้ต้องคนทำ เพราะระบบกันบอต) → <code>delta.py</code> บอกว่าช่องไหนเปลี่ยนจากรอบก่อน</li>
<li><b>AI ตรวจ:</b> อ่านเอกสารเฉพาะช่องที่เปลี่ยน เทียบแบบฟอร์ม/ยอด/ทะเบียน/ลายเซ็น → ผลตรวจ → รวมและคำนวณ (สีกรอบ ข้อเสนอสถานะ 10 แบบ) → อัปขึ้นเว็บโดยไม่ต้อง push</li>
<li><b>เก็บและให้บริการ:</b> ข้อมูลที่เปลี่ยนบ่อยอยู่ใน Worker/KV (คำตอบ ยืนยัน สถานะ ไฟล์) · โค้ดหน้าเว็บอยู่ GitHub Pages · สถานะกองคลังอ่านจากชีตแบบอ่านอย่างเดียว</li>
<li><b>ผู้ใช้:</b> เจ้าหน้าที่เขตตอบข้อสงสัย/ยืนยันถูกต้อง → หน้าสาธารณะเปลี่ยนเองภายใน 1 นาที · คำตอบกลับไปให้ AI เรียนรู้ · ส่งออก CSV ให้เจ้าหน้าที่ลงชีตเอง · หน่วยแก้ใน AFS แล้ววนกลับต้นทาง</li></ol>
<p><b>ความหมายของ "✗ พบข้อบกพร่อง":</b> AI ตรวจพบจุดผิดในช่องนั้น (เช่น ไม่มีทะเบียนคุม หรือแบบฟอร์มไม่ตรง) แต่ยังไม่ได้ตั้งเป็นข้อสงสัยให้เจ้าหน้าที่เขตตัดสิน — เป็นผลของ AI ไม่ใช่สถานะของกองคลัง ดังนั้นช่องเดียวกันอาจมีสถานะกองคลังต่างจากผล AI ได้ ให้เจ้าหน้าที่เปิดดูและยืนยันเอง</p></div></main></body></html>'''
open('flow.html','w',encoding='utf-8').write(H);print('flow.html',len(H))
