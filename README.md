# Trang chỉnh layout gian hàng (dùng cho mọi mặt bằng)

Một trang HTML duy nhất (`index.html`) để kéo thả, thêm, xóa, xoay, đổi mặt tiền, đổi kích thước gian,
quản lý nhóm ngành và màu, đếm gian, đo khoảng cách, ghi kích thước dãy và tải ảnh PNG.
Mọi thứ riêng của từng dự án nằm trong 2 file đi kèm:

- `base_plan.jpg` – ảnh mặt bằng nền (đã xóa các ô gian cũ nếu cần)
- `layout_data.json` – cấu hình + các gian

Bản trong thư mục gốc là **chợ trong nhà Noel–Tết, tầng trệt Helio** (gian 1,5 × 2 m, mốc 7,06 m).

## Làm layout cho một mặt bằng mới
1. Chuẩn bị ảnh mặt bằng và 1 mốc đo thật (2 điểm + khoảng cách mét).
2. Chạy:
   ```
   python3 tools/prepare_plan.py matbang.jpg --out du-an-moi \
       --ref X1,Y1 X2,Y2 MET --module 1.5x2 --title "Tên sự kiện" --erase-colored \
       --exclude X0,Y0,X1,Y1      # vùng bảng chú thích, nếu có
   ```
   Script tự bắt tâm cột tròn gần 2 điểm, tính px/m, làm phẳng nền, xóa ô màu cũ,
   chuyển mỗi ô màu thành dãy gian chuẩn và ghi `detected.png` để soát.
3. Sửa `du-an-moi/layout_data.json`: tên nhóm trong `cats`, `legend` (vị trí bảng chú thích theo mét, hoặc `null`),
   `view` (khung nhìn mặc định), `routes` (luồng khách), `docPath` (mỗi dự án một tên).
4. Chép `index.html` vào `du-an-moi/` rồi mở qua web server (`python3 -m http.server`) hoặc publish lên claude.ai.

## Cấu trúc `layout_data.json`
| Khóa | Ý nghĩa |
|---|---|
| `title` | Tiêu đề trang |
| `docPath`, `storageKey` | Chỗ lưu (db của artifact / localStorage). Mỗi dự án, mỗi lần đổi cấu trúc: tên mới |
| `module` `{w,h}` | Gian chuẩn (m): ngang mặt tiền × sâu |
| `big` `{w,h}` | Gian lớn (m) |
| `cats` | Nhóm ngành `{MÃ: {n: tên, c: màu}}` – sửa được ngay trên trang |
| `legend` | Bảng chú thích + khung tên: `{x, y, w, h, title, project, place, org}` (m), hoặc `null` |
| `view` | `{x, y, w, h}` khung nhìn mặc định (m), hoặc `null` = toàn bộ |
| `W`, `H`, `px` | Kích thước ảnh nền theo mét, và px/m |
| `ref` | `[[x1,y1],[x2,y2], mét]` mốc đo thật, vẽ nét đứt đỏ |
| `routes` | Luồng khách: danh sách polyline `[[x,y], ...]` (m) |
| `items` | Gian: `{type, cat, x, y, w, h, face, A, label}`; type = booth / big / decor / rack |

## Ghi chú
- Trên claude.ai, trang lưu chung vào db của artifact (cần khai báo capabilities `db`, `user`, `downloads`).
- Ngoài claude.ai (GitHub Pages), trang lưu trên trình duyệt người mở và không có nút tải PNG.
