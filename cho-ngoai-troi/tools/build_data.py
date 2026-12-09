# Chuyển ô màu từ matbang_mau.jpg sang toạ độ hình trắng (matbang_trang.webp) -> du-an/layout_data.json
import json, math, cv2, numpy as np
S = 1.715; TX, TY = 0.0, -6.0          # hình màu px -> hình trắng px (đã khớp bằng matchTemplate)
UP = 2                                   # ảnh nền phóng 2 lần cho nét
PXM_COLOR = 17.5                         # ƯỚC TÍNH: 17,5 px hình màu = 1 m (ki-ốt M ~3 m)
PXM = PXM_COLOR / S * UP                 # px/m trên base_plan.jpg

def box_from_cv(cx, cy, w, h, ang):
    p = cv2.boxPoints(((cx, cy), (w, h), ang))
    e = [p[1]-p[0], p[2]-p[1]]
    angs = [math.degrees(math.atan2(v[1], v[0])) for v in e]
    def norm(a):
        while a > 45: a -= 180
        while a <= -135: a += 180
        if a < -45: a += 90; return a, True
        return a, False
    a0, sw0 = norm(angs[0])
    L0, L1 = np.hypot(*e[0]), np.hypot(*e[1])
    W, H = (L0, L1) if not sw0 else (L1, L0)
    # chọn cạnh gần ngang nhất làm "ngang"
    a = math.degrees(math.atan2(e[0][1], e[0][0]))
    cands = []
    for k in range(4):
        aa = a + 90*k
        aa = (aa + 180) % 360 - 180
        cands.append((abs(aa), aa, L0 if k % 2 == 0 else L1, L1 if k % 2 == 0 else L0))
    _, rot, W, H = min(cands)
    return cx, cy, W, H, rot

# (nhãn, màu, cx, cy, ngang, dọc, góc°) – toạ độ px hình màu; góc theo chiều kim đồng hồ
M = []
def add(lbl, c, cx, cy, w, h, r, shape): M.append(dict(label=lbl, c=c, cx=cx, cy=cy, w=w, h=h, rot=r, shape=shape))
def split(lbls, c, cx, cy, w, h, r, shape='tent'):
    n = len(lbls); long_x = w >= h; L = (w if long_x else h) / n
    rr = math.radians(r); ux, uy = (math.cos(rr), math.sin(rr)) if long_x else (-math.sin(rr), math.cos(rr))
    for i, l in enumerate(lbls):
        o = (i - (n-1)/2) * L
        add(l, c, cx+ux*o, cy+uy*o, L if long_x else w, h if long_x else L, r, shape)
def cvsplit(lbls, c, cx, cy, w, h, ang, shape='tent'):
    split(lbls, c, *box_from_cv(cx, cy, w, h, ang), shape=shape)

# Lều hàng trên
split(['L10','L9'], 'VG', 626,115,120,51,0); add('L8','XL',788,115,57,51,0,'tent'); add('L7','VG',851,115,57,51,0,'tent')
split(['L6','L5'], 'VG', 1074,116,122,51,0); split(['L4','L3'], 'XL', 1265,114,123,51,0)
split(['L2','L1'], 'VG', 1534,160,123,63,-3)
# Góc trái trên
cvsplit(['P1'], 'DO', 409,149,42,60,-36.9,'box'); cvsplit(['P13'], 'VG', 458,215,41,59,-36.9,'box')
cvsplit(['S1'], 'TI', 407,309,42,63,-34.8,'box')
cvsplit(['L23','L24'], 'VG', 322,468,65,156,-35.4)
add('FO','XD',580,370,40,40,0,'box'); add('M20','XL',668,366,44,44,0,'kiosk'); add('M21','XD',724,366,44,44,0,'kiosk')
add('ODEN','VG',940,324,77,54,-4,'box')
for i,(l,c) in enumerate([('P18','DO'),('P10','DO'),('P5','DO'),('P9','DO'),('P4','DO'),('P14','VG'),('P15','VG')]):
    add(l,c,1085+i*67.5,348-i*5,60,42,-4.3,'box')
# Dãy lều giữa
for l,c,cx,cy in [('L19','XD',866,478),('L20','XN',790,510),('L21','DO',713,540),('L22','VG',635,571)]:
    add(l,c,cx,cy,80,63,-21.5,'tent')
add('XÈO XÈO','VG',1171,464,157,63,-3.7,'box'); split(['L16','L15'],'DO',1338,450,157,65,-4.4)
# Cột trái
split(['L25','L26'],'XD',408,685,75,160,-2.5); split(['L27','L28'],'XD',415,852,75,165,-2.5)
cvsplit(['L29','L30'],'VG',426,1128,156,63,-83.9); cvsplit(['L31','L32'],'VG',408,1291,156,63,-83.9)
# 2 cột P nghiêng
for l,c,cx,cy,r in [('NƯỚC MÍA','VG',623,690,16),('LẨU LY','VG',605,754,16),('P19','VG',586,814,17),('P11','VG',570,880,10),('P12','VG',559,940,10),('TIRAMISU','VG',548,1003,10)]:
    add(l,c,cx,cy,38,56,r,'box')
for l,c,cx,cy,r in [('P7','VG',674,713,20),('P6','DO',653,770,20),('P17','VG',632,827,17),('P16','VG',615,889,10),('P20','VG',605,950,10),('P2','VG',594,1009,10)]:
    add(l,c,cx,cy,37,54,r,'box')
# Vòng cung M quanh khán đài
for l,c,cx,cy,r in [('M14','XN',960,735,-20),('M15','DO',900,772,-30),('M1','VG',988,792,-20),('M22','DO',852,821,-40),
                    ('M2','VG',932,833,-40),('M16','VG',816,880,-15),('M19','VG',886,893,-35),('M17','DO',805,953,0),('M18','XN',815,1023,-18)]:
    add(l,c,cx,cy,50,50,r,'kiosk')
for l,c,cx,cy,r in [('M13','TI',1097,662,-14),('M12','DO',1160,648,-7),('M11','DO',1223,643,-2),('M10','DO',1290,638,0),('M9','DO',1357,646,6),('M8','DO',1427,661,18),
                    ('M3','XD',1117,728,-14),('M4','XD',1174,714,-7),('M29','XD',1233,708,-2),('M30','XD',1292,705,0),('M31','XD',1352,710,6),('M32','XD',1406,728,18)]:
    add(l,c,cx,cy,52,52,r,'kiosk')
for i,(l,c) in enumerate([('M7','VG'),('M6','DO'),('M5','VG'),('M23','VG')]): add(l,c,1547,656+i*65,52,52,0,'kiosk')
# Cột phải
split(['L11','L12'],'VG',1695,477,71,152,0); split(['L13','L14'],'DO',1695,650,71,152,0)
for l,cy in [('XIÊN QUE',776),('YUM THAI',856),('CAJUNESE',942),('MEAT ON FIRE',1018)]: add(l,'VG',1695,cy,70,76,0,'box')
# Cột dưới
for i,(l,c) in enumerate([('CHÈ','VG'),('M24','VG'),('M25','VG'),('M26','VG'),('M27','DO'),('M28','XL')]): add(l,c,1257,1325+i*50.8,40,40,0,'kiosk')

items = []
for m in M:
    k = UP / S / PXM   # px hình màu -> m
    cx = (m['cx']/S + TX) * UP / PXM; cy = (m['cy']/S + TY) * UP / PXM
    w = m['w']*k; h = m['h']*k
    items.append(dict(type='stall', shape=m['shape'], cat=m['c'], face='N', A=False, label=m['label'],
                      x=round(float(cx-w/2),3), y=round(float(cy-h/2),3), w=round(float(w),2), h=round(float(h),2), rot=round(float(m['rot']),1)))

im = cv2.imread('matbang_trang.webp')
big = cv2.resize(im, None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC)
g = cv2.cvtColor(big, cv2.COLOR_BGR2GRAY); big[g > 235] = 255
cv2.imwrite('du-an/base_plan.jpg', big, [cv2.IMWRITE_JPEG_QUALITY, 90])
Hp, Wp = big.shape[:2]; W, H = Wp/PXM, Hp/PXM
data = dict(title='Layout chợ ngoài trời', docPath='layout/cho-ngoai-troi-v1', storageKey='cho-ngoai-troi-v1',
    module=dict(w=3, h=3), big=dict(w=6, h=3), addType='stall', showDims=False, scaleNote='Tỉ lệ ƯỚC TÍNH (ki-ốt M ≈ 3 m) – cần 1 mốc đo thật',
    cats={'VG':{'n':'Nhóm vàng','c':'#FFE600'},'DO':{'n':'Nhóm đỏ','c':'#E8141B'},'XD':{'n':'Nhóm xanh dương','c':'#1F5BD8'},
          'XN':{'n':'Nhóm xanh ngọc','c':'#2CD3E1'},'XL':{'n':'Nhóm xanh lá','c':'#22B14C'},'TI':{'n':'Nhóm tím','c':'#8E2BD9'}},
    legend=dict(x=round(W+2,2), y=4, title='BỐ CỤC GIAN HÀNG'), view=None, W=round(W,3), H=round(H,3), px=round(PXM,4),
    ref=None, routes=[], items=items)
json.dump(data, open('du-an/layout_data.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(items), 'ô', 'W,H m =', round(W,1), round(H,1), 'px/m', round(PXM,2))
