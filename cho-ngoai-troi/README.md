# Layout chợ ngoài trời

Trang kéo thả gian hàng trên nền mặt bằng trắng. 92 ô được lấy từ bản layout màu và đặt đúng vị trí (giữ cả góc nghiêng).

- `index.html`: trang chỉnh layout (xoay tự do bằng chấm tròn, kéo góc để phóng to/thu nhỏ, 2 kiểu đánh số, nhóm ngành và màu, tải PNG).
- `layout_data.json`: ô, nhóm ngành (6 hạng mục + FnB tổng hợp + Chưa xếp), tỉ lệ.
- `base_plan.jpg`: mặt bằng trắng làm nền.
- `netlify/functions/layout.mjs`: lưu chung trên Netlify (Netlify Blobs) để nhiều người cùng sửa và cùng thấy. Trang tự lấy thay đổi của người khác mỗi 8 giây.
- `tools/build_data.py`: script chuyển ô từ ảnh màu sang toạ độ ảnh trắng (tỉ lệ khớp 1 : 1,715).

Lưu ý: tỉ lệ mét đang là **ước tính** (ki-ốt M ≈ 3 m), cần 1 mốc đo thật để chính xác.

## Chạy ở đâu
- **Netlify** (lưu chung): https://layout-cho-ngoai-troi.netlify.app
- **claude.ai artifact**: lưu vào db của artifact.
- Mở file trực tiếp / GitHub Pages: chỉ lưu trên trình duyệt người mở.
