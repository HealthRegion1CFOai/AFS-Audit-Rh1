# -*- coding: utf-8 -*-
"""อ่านเอกสารจริงของ 66 ช่อง (ลิงก์จากข้อมูล AFS 21 ธ.ค.) โหลดทีละไฟล์ แปลงเป็นภาพ/ข้อความ แล้วลบไฟล์ต้นฉบับทันที
ใช้:  python -X utf8 tools/r66.py <โฟลเดอร์งาน> <คำสั่ง>
  info CELL                  ข้อมูลช่อง + รายการไฟล์ (ขยายโฟลเดอร์ให้)
  open CELL N [a b]          โหลดไฟล์ N : จำนวนหน้า, หน้าที่มีคำลงนาม/ยอด, ภาพรวมหน้า a–b (8 หน้า/ภาพ ค่าเริ่มต้น 1–32)
  zoom CELL N หน้า [บน ล่าง]   ภาพหน้าเดียวความละเอียดสูง (บน/ล่าง = สัดส่วน 0–1)
  text CELL N [หน้า]          ข้อความในไฟล์/หน้า
  clean CELL                 ลบภาพของช่องนี้"""
import base64, glob, json, os, re, shutil, sys, tempfile
sys.path.insert(0, 'tools')
import read1 as r
from folder_fetch import get_file, parse_id
sys.stdout.reconfigure(encoding='utf-8')
W = os.path.abspath(sys.argv[1])
CMD, A = sys.argv[2], sys.argv[3]
CELLS = {c['a']: c for c in json.load(open(os.environ.get('R66_CELLS', 'out/bulk1229g/cells66.json'), encoding='utf-8'))}
C = CELLS[A]
IMG = os.path.join(W, 'img', A)


def url(l):
    u = l['url']
    if u.startswith('http') or u.startswith('/'):
        return u
    return base64.b64decode(u.replace('\n', '')).decode()


def files():
    p = os.path.join(W, 'lst', A + '.json')
    if os.path.exists(p):
        return json.load(open(p, encoding='utf-8'))
    out = []
    for l in C['links']:
        u = url(l)
        k, i = parse_id(u) if u.startswith('http') else (None, None)
        if k == 'folder':
            got = r.listing(i)
            if got is None:
                out.append(('closed', i, 'โฟลเดอร์เปิดไม่ได้'))
            else:
                out += [(k2, i2, n) for k2, i2, n in got]
                if not got:
                    out.append(('closed', i, 'โฟลเดอร์ว่าง'))
        elif k:
            out.append((k, i, l.get('name', '')))
        else:
            out.append(('closed', u, l.get('name', '') + ' (ลิงก์ภายใน AFS ต้องล็อกอิน เปิดไม่ได้)'))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(out, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
    return out


def with_file(n, fn):
    kind, fid, name = files()[n - 1]
    if kind == 'closed':
        return print('เปิดไม่ได้:', name)
    if shutil.disk_usage('C:/').free < 5 * 1024 ** 3:
        sys.exit('หยุด: ไดรฟ์ C: เหลือน้อยกว่า 5 GB')
    d = tempfile.mkdtemp(prefix='dl_', dir=W)          # โฟลเดอร์ใหม่ว่างต่อหนึ่งไฟล์ ลบทั้งโฟลเดอร์หลังใช้
    try:
        st, p = get_file(fid, kind, d)
        if st != 'ok':
            return print('เปิดไม่ได้:', name, '| สถานะ', st)
        fn(p, name)
    finally:
        shutil.rmtree(d, ignore_errors=True)


KW = re.compile(r'ลงชื่อ|ผู้จัดทำ|ผู้รับรอง|ผู้ตรวจ|ผู้อำนวยการ|ผู้อนุมัติ|ผู้รายงาน')
amounts = [abs(v) for row in C['amt'] if row[0] == C['acc'] for v in row[1:] if v]


def show(p, name, a=1, b=32):
    ext, pages = r.extract(p)
    print(f'ไฟล์: {name} | ชนิด {ext} | {len(pages)} หน้า/ชีต | {os.path.getsize(p) // 1024} KB')
    sig = [i for i, t in enumerate(pages, 1) if KW.search(t)]
    print('หน้าที่ข้อความมีคำลงนาม:', sig[:60])
    for v in amounts[:2]:
        print(f'ยอด {v:,.2f} พบที่:', [h[0] for h in r.hits_in(pages, v)])
    if ext == 'xlsx':
        for t in pages[:12]:
            print(t[:900])
        return
    if ext not in ('pdf', 'jpg', 'png'):
        return print('อ่านชนิดไฟล์นี้ไม่ได้')
    import fitz
    from PIL import Image, ImageDraw
    d = r.open_doc(p)
    nums = list(range(max(1, a), min(len(d), b) + 1))
    os.makedirs(IMG, exist_ok=True)
    for s in range(0, len(nums), 8):
        g = nums[s:s + 8]
        cw, ch, cols = 470, 660, min(4, len(g))
        im = Image.new('RGB', (cw * cols, ch * ((len(g) + cols - 1) // cols)), 'white')
        dr = ImageDraw.Draw(im)
        for i, n in enumerate(g):
            page = d[n - 1]
            z = min(cw / page.rect.width, ch / page.rect.height)
            px = page.get_pixmap(matrix=fitz.Matrix(z, z))
            x, y = i % cols * cw, i // cols * ch
            im.paste(Image.frombytes('RGB', (px.width, px.height), px.samples), (x, y))
            dr.rectangle([x, y, x + 46, y + 18], fill='black')
            dr.text((x + 4, y + 4), f'p{n}', fill='white')
        out = os.path.join(IMG, f'{abs(hash(name)) % 10**6}_p{g[0]}-{g[-1]}.png')
        im.save(out)
        print('ภาพ:', out.replace('\\', '/'))
    d.close()


def zoom(p, name, n, top=0.0, bot=1.0):
    import fitz
    d = r.open_doc(p)
    page = d[n - 1]
    px = r.shot(page, 2.4, [], (top, bot))
    os.makedirs(IMG, exist_ok=True)
    out = os.path.join(IMG, f'z{abs(hash(name)) % 10**6}_p{n}.png')
    px.save(out)
    print('ภาพ:', out.replace('\\', '/'))
    d.close()


def text(p, name, n=None):
    ext, pages = r.extract(p)
    sel = [pages[n - 1]] if n else pages
    print('\n=====\n'.join(sel)[:6000])


if CMD == 'info':
    print(f"{A} แถว {C['r']} คอลัมน์ {C['c']} หน่วย {C['u']} {C['name']} บัญชี {C['acc']}")
    print('สถานะเดิมที่เสนอ:', C['old'], '| ในชีต:', C['sheet'] or '(ว่าง)')
    print('ยอดใน AFS (บัญชี, AFS, NGF):', [x for x in C['amt'] if x[1] or x[2]][:14], '| จำนวนแถว', C['rows'])
    for i, f in enumerate(files(), 1):
        print(i, f[0], f[2][:90])
elif CMD == 'open':
    ex = [int(x) for x in sys.argv[5:7]]
    with_file(int(sys.argv[4]), lambda p, n: show(p, n, *ex))
elif CMD == 'zoom':
    ex = [float(x) for x in sys.argv[6:8]]
    with_file(int(sys.argv[4]), lambda p, n: zoom(p, n, int(sys.argv[5]), *ex))
elif CMD == 'text':
    with_file(int(sys.argv[4]), lambda p, n: text(p, n, int(sys.argv[5]) if len(sys.argv) > 5 else None))
elif CMD == 'clean':
    shutil.rmtree(IMG, ignore_errors=True)
    print('ลบภาพของ', A)
