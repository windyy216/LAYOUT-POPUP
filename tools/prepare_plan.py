#!/usr/bin/env python3
"""Chuẩn bị một mặt bằng mới cho trang chỉnh layout (index.html).

Đầu vào: ảnh mặt bằng + 1 mốc đo thật (2 điểm trên ảnh và khoảng cách thật, đơn vị mét).
Đầu ra (trong thư mục --out):
  base_plan.jpg     ảnh nền đã làm phẳng nền trắng, và (tùy chọn) đã xóa các ô màu gian cũ
  layout_data.json  cấu hình + các gian khởi đầu (chuyển từ ô màu cũ sang module chuẩn)
  detected.png      ảnh soát: ô màu tìm được, đánh số, để kiểm tra trước khi dùng

Ví dụ:
  python3 tools/prepare_plan.py matbang.jpg --out du-an-moi \
      --ref 1716,1768 1717,1962 7.06 --module 1.5x2 --title "Popup Tết 2027" --erase-colored

  # Bỏ qua bảng chú thích:  --exclude 200,1400,1090,2310

  # Chỉ tìm tâm cột tròn quanh một điểm (để lấy mốc đo chính xác):
  python3 tools/prepare_plan.py matbang.jpg --find-columns 1716,1768 1717,1962
"""
import argparse, json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage


def find_circle(gray, cx, cy, r=34):
    """Tâm của vòng tròn tối (cột) gần (cx, cy)."""
    sub = gray[max(cy - r, 0):cy + r, max(cx - r, 0):cx + r] < 110
    lab, _ = ndimage.label(sub)
    best = None
    for i, s in enumerate(ndimage.find_objects(lab)):
        h, w = s[0].stop - s[0].start, s[1].stop - s[1].start
        if 8 < h < 40 and 8 < w < 40 and abs(h - w) < 6:
            c = ((s[1].start + s[1].stop) / 2 + cx - r, (s[0].start + s[0].stop) / 2 + cy - r)
            d = math.hypot(c[0] - cx, c[1] - cy)
            if best is None or d < best[0]:
                best = (d, c)
    return best[1] if best else None


def detect_blocks(rgb, min_area=600, sat_min=70):
    sat = rgb.max(2) - rgb.min(2)
    lab, _ = ndimage.label(sat > sat_min)
    out = []
    for i, s in enumerate(ndimage.find_objects(lab)):
        h, w = s[0].stop - s[0].start, s[1].stop - s[1].start
        if h * w < min_area:
            continue
        mask = lab[s] == i + 1
        fill = mask.mean()
        if fill < 0.55:          # bỏ chữ, mũi tên, đường cong (cửa)
            continue
        col = rgb[s][mask].mean(0)
        out.append(dict(x0=s[1].start, y0=s[0].start, x1=s[1].stop, y1=s[0].stop, color=col))
    return out


def group_colors(blocks, tol=45):
    groups = []
    for b in blocks:
        for g in groups:
            if np.abs(g['c'] - b['color']).max() < tol:
                b['g'] = g['id']; break
        else:
            gid = f"C{len(groups) + 1}"
            groups.append(dict(id=gid, c=b['color'])); b['g'] = gid
    return groups


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('image')
    ap.add_argument('--out', default='du-an-moi')
    ap.add_argument('--ref', nargs=3, metavar=('X1,Y1', 'X2,Y2', 'MET'),
                    help='2 điểm trên ảnh (px) và khoảng cách thật (m). Tự bắt tâm cột tròn nếu có.')
    ap.add_argument('--px-per-m', type=float, help='dùng thẳng tỉ lệ này nếu đã biết')
    ap.add_argument('--module', default='1.5x2', help='gian chuẩn NGANGxSÂU (m), mặc định 1.5x2')
    ap.add_argument('--big', default='3.5x3', help='gian lớn NGANGxSÂU (m)')
    ap.add_argument('--title', default='Chỉnh layout gian hàng')
    ap.add_argument('--doc', default='layout/main', help='đường dẫn lưu trong db của artifact')
    ap.add_argument('--erase-colored', action='store_true', help='xóa các ô màu gian cũ khỏi ảnh nền')
    ap.add_argument('--no-items', action='store_true', help='không tạo gian khởi đầu từ ô màu')
    ap.add_argument('--exclude', nargs='+', metavar='X0,Y0,X1,Y1', default=[],
                    help='vùng bỏ qua khi tìm ô màu (bảng chú thích, cửa, logo...)')
    ap.add_argument('--find-columns', nargs='+', metavar='X,Y')
    a = ap.parse_args()

    im = Image.open(a.image).convert('RGB')
    rgb = np.array(im).astype(int)
    gray = rgb.mean(2)

    if a.find_columns:
        for p in a.find_columns:
            x, y = map(int, p.split(','))
            print(p, '->', find_circle(gray, x, y))
        return

    # ---- tỉ lệ
    ref = None
    if a.px_per_m:
        ppm = a.px_per_m
    elif a.ref:
        p1 = tuple(map(float, a.ref[0].split(','))); p2 = tuple(map(float, a.ref[1].split(','))); met = float(a.ref[2])
        c1 = find_circle(gray, int(p1[0]), int(p1[1])) or p1
        c2 = find_circle(gray, int(p2[0]), int(p2[1])) or p2
        ppm = math.hypot(c2[0] - c1[0], c2[1] - c1[1]) / met
        ref = [[c1[0] / ppm, c1[1] / ppm], [c2[0] / ppm, c2[1] / ppm], met]
        print(f'Mốc đo: {c1} -> {c2} = {met} m  =>  {ppm:.2f} px/m')
    else:
        sys.exit('Cần --ref hoặc --px-per-m để biết tỉ lệ.')

    mw, mh = map(float, a.module.lower().split('x'))
    bw, bh = map(float, a.big.lower().split('x'))

    blocks = detect_blocks(rgb)
    ex = [tuple(map(int, e.split(','))) for e in a.exclude]
    blocks = [b for b in blocks if not any(b['x0'] >= e[0] and b['y0'] >= e[1] and b['x1'] <= e[2] and b['y1'] <= e[3] for e in ex)]
    groups = group_colors(blocks)
    print(f'Tìm thấy {len(blocks)} ô màu, {len(groups)} nhóm màu')

    # ---- ảnh soát
    os.makedirs(a.out, exist_ok=True)
    chk = im.copy(); d = ImageDraw.Draw(chk)
    try: f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
    except Exception: f = None
    for i, b in enumerate(blocks):
        d.rectangle([b['x0'], b['y0'], b['x1'], b['y1']], outline=(255, 0, 0), width=3)
        d.text((b['x0'] + 3, b['y0'] + 2), f"{i}:{b['g']}", fill=(255, 0, 0), font=f)
    chk.save(os.path.join(a.out, 'detected.png'))

    # ---- ảnh nền
    base = rgb.copy()
    base[base.min(2) > 236] = 255                       # làm phẳng nền JPEG
    if a.erase_colored:
        for b in blocks:
            x0, y0, x1, y1 = b['x0'] - 3, b['y0'] - 3, b['x1'] + 3, b['y1'] + 3
            reg = base[y0:y1, x0:x1]
            keep = (reg.max(2) < 90) & ((reg.max(2) - reg.min(2)) < 30)   # chỉ giữ nét tường tối
            reg[~keep] = 255
            base[y0:y1, x0:x1] = reg
    Image.fromarray(base.astype('uint8')).save(os.path.join(a.out, 'base_plan.jpg'), quality=88)

    # ---- gian khởi đầu: mỗi ô màu -> 1 dãy module dọc theo cạnh dài
    items, counter = [], {}
    if not a.no_items:
        for b in blocks:
            x, y = b['x0'] / ppm, b['y0'] / ppm
            w, h = (b['x1'] - b['x0']) / ppm, (b['y1'] - b['y0']) / ppm
            horiz = w >= h
            L, D = (w, h) if horiz else (h, w)
            rows = 2 if D >= 2 * mh - 0.3 else 1               # ô đủ sâu -> dãy 2 mặt
            n = max(1, int(L / mw + 1e-6))
            start = (L - n * mw) / 2
            for r in range(rows):
                face = ('N' if r == 0 else 'S') if horiz else ('W' if r == 0 else 'E')
                for k in range(n):
                    a0 = start + k * mw
                    if horiz:
                        it = dict(x=x + a0, y=y + (D / 2 - mh if rows == 2 else (D - mh) / 2) + r * mh, w=mw, h=mh)
                    else:
                        it = dict(x=x + (D / 2 - mh if rows == 2 else (D - mh) / 2) + r * mh, y=y + a0, w=mh, h=mw)
                    counter[b['g']] = counter.get(b['g'], 0) + 1
                    items.append(dict(type='booth', cat=b['g'], face=face, A=False,
                                      label=f"{b['g']}{counter[b['g']]:02d}",
                                      **{k2: round(v, 2) for k2, v in it.items()}))

    hexc = lambda c: '#%02x%02x%02x' % tuple(int(v) for v in c)
    data = dict(
        title=a.title, docPath=a.doc, storageKey='layout-editor:' + a.doc,
        module=dict(w=mw, h=mh), big=dict(w=bw, h=bh),
        cats={g['id']: dict(n=f"Nhóm {g['id']}", c=hexc(g['c'])) for g in groups},
        legend=None, view=None,
        W=im.width / ppm, H=im.height / ppm, px=ppm, ref=ref, routes=[], items=items)
    json.dump(data, open(os.path.join(a.out, 'layout_data.json'), 'w'), ensure_ascii=False, indent=0)
    print(f'Đã ghi {a.out}/base_plan.jpg, layout_data.json ({len(items)} gian), detected.png')
    print('Việc tiếp: đổi tên nhóm trong "cats", xem detected.png, chép index.html vào cùng thư mục.')


if __name__ == '__main__':
    main()
