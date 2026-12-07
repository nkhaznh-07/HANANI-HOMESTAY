# HANANI HOMES v0.1.3 — Photo Collection

## Phạm vi và dữ liệu ảnh
- Gói ảnh người dùng gửi có 199 ảnh hợp lệ (198 JPG và 1 PNG). Giữ nguyên byte ảnh; SHA-256 khớp manifest, không có trùng SHA-256. Nguồn ảnh theo manifest đầu vào, chưa kiểm chứng lại trên Internet. Ảnh Homestay và phòng là ảnh minh họa đồ án, không chứng minh là ảnh cùng một cơ sở.
- Trang công khai chỉ hiện căn có ảnh đại diện toàn cảnh 01.jpg (hoặc ảnh đại diện do quản trị tải lên). 34 căn công khai: 17 thuê phòng và 17 nguyên căn. 15 căn thiếu ảnh đại diện: HN07, NB01, NB04, NB06, HU01, HU02, HU07, DL04, DL05, DL06, DL07, DT05, DT06, HCM03, HCM06. Giữ dữ liệu trong quản trị, không xóa vật lý để bảo toàn lịch sử. Khi bổ sung ảnh đại diện hợp lệ, cơ sở có thể hiện lại nếu hoạt động và đã duyệt.
- Ảnh phụ thiếu không hiển thị, 19 ảnh địa phương, 42 ảnh riêng loại phòng, 2 banner, 6 dịch vụ, 1 logo. Ảnh của căn bị ẩn vẫn được lưu để quản lý bổ sung sau.
- Link nguồn ảnh cuối trang dẫn đến `/static/image-credits.html`; manifest gốc và báo cáo thiếu ở docs. Các giấy phép CC BY/CC BY-SA và ghi công được bảo toàn theo thông tin do người dùng cung cấp. Nhân viên phải xác nhận quyền sử dụng ảnh mới trước khi tải.

## Tìm kiếm và quản lý
- Địa điểm, cơ sở, hình thức thuê, người lớn/trẻ em và phòng nhỏ/lớn là danh sách lựa chọn; ngày chọn bằng lịch. Thuê nguyên căn không chọn số phòng. Backend kiểm tra sức chứa và lịch đặt.
- 65 tiện nghi trong 5 nhóm; các tiện nghi đặc biệt không tự động gán cho mọi căn. Dữ liệu tiện nghi demo cần xác minh trước khi sử dụng thực tế. Có thể chỉnh bằng nút Tiện nghi của cơ sở.
- Admin quản lý toàn chuỗi; Quản lý chỉ quản lý cơ sở được giao hoặc tự tạo. Nhà do Quản lý tạo cần Admin duyệt. Tạo nhà nguyên căn tự tạo 1 đơn vị đặt độc quyền; nhà thuê phòng cần tạo loại phòng và phòng vật lý. Có nút tải ảnh đại diện, thêm ảnh chung và tải ảnh loại phòng từ máy tính.
- Xóa nhà/phòng là ngừng bán (active=0), giữ lịch sử, không cho ngừng nếu còn lịch sử dụng tương lai. Có thể mở lại. Các mục quản lý khác tiếp tục dùng giao diện cũ.
- UTF-8 cho HTML, JS, CSS, migration và Python; dùng Segoe UI, Tahoma, Arial; tránh font phụ thuộc mạng.

## Cài đặt và nâng cấp
Cài mới: giải nén full ZIP, mở PowerShell trong HANANI-HOMES, chạy `powershell -ExecutionPolicy Bypass -File .\start-windows.ps1`. Lần đầu nhập mật khẩu demo. Truy cập http://127.0.0.1:8000.

Nâng cấp: dừng server cũ, giải nén patch, chạy `powershell -ExecutionPolicy Bypass -File .\update-windows.ps1 -ProjectPath "D:\HANANI-HOMES-v0.1.2\HANANI-HOMES"` từ thư mục HANANI-PHOTO-UPDATE. Nhập YES, khởi động lại dự án cũ và Ctrl+F5. Script sao lưu thư mục data và các file bị thay thế. Không tự động xóa DB. Không dùng bản patch cho phiên bản khác v0.1.2.

## Kiểm thử và giới hạn
41 pytest đạt trên SQLite; nâng cấp thử v0.1.2 có đơn đặt phòng, 5 tài khoản và 3 phân công được giữ. Node kiểm tra cú pháp JS. Trình duyệt Chromium bị chặn ERR_BLOCKED_BY_ADMINISTRATOR ngay cả với trang data URL; chưa kiểm thử trực quan trên Windows, chưa chạy PowerShell thật. Các giới hạn tích hợp thanh toán và nghiệm thu 159 yêu cầu từ bản trước vẫn còn.
