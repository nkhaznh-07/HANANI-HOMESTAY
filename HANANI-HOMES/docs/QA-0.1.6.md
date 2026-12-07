# HANANI HOMES 0.1.6 — Operations & Demo

## Dữ liệu QA (chỉ dùng SQLite cục bộ)
Dừng máy chủ, chạy `powershell -ExecutionPolicy Bypass -File .\start-windows.ps1 -DemoData`. Nếu cơ sở dữ liệu mới, nhập mật khẩu 5 tài khoản mặc định trước. Sau đó nhập mật khẩu cho 10 khách hàng QA (10–128 ký tự), ví dụ `HananiQA@2026`. Không đặt cứng mật khẩu vào mã nguồn. Khi chạy lại không đổi mật khẩu cũ. Có thể chạy riêng `.\.venv\Scripts\python.exe scripts/seed_demo_customers.py` khi máy chủ dừng. Chỉ chạy một lần trên dữ liệu kiểm thử; 10 đơn mô phỏng sẽ xuất hiện trong báo cáo, không có thanh toán thật hoặc gửi email từ bộ tạo mẫu. Không tạo trùng khi chạy lại; nếu không đủ phòng khả dụng hoặc trùng email/điện thoại, chương trình báo vị trí bỏ qua. Không đặt lại hoặc xóa DB cũ.

| Email | Tên giả lập | Mã đơn | Trạng thái khi tạo |
|---|---|---|---|
| customer01@hanani.test | Nguyễn Minh Anh | QA-HN-01 | Hoàn thành |
| customer02@hanani.test | Trần Hoàng Nam | QA-HN-02 | Hoàn thành |
| customer03@hanani.test | Lê Thu Hà | QA-HN-03 | Đang lưu trú |
| customer04@hanani.test | Phạm Gia Bảo | QA-HN-04 | Đã xác nhận |
| customer05@hanani.test | Vũ Ngọc Linh | QA-HN-05 | Đã thanh toán |
| customer06@hanani.test | Đặng Đức Huy | QA-HN-06 | Chờ thanh toán |
| customer07@hanani.test | Bùi Thanh Mai | QA-HN-07 | Đã hủy |
| customer08@hanani.test | Đỗ Quang Vinh | QA-HN-08 | Không đến |
| customer09@hanani.test | Hoàng Khánh Vy | QA-HN-09 | Hoàn thành |
| customer10@hanani.test | Ngô Tuấn Kiệt | QA-HN-10 | Đã xác nhận |

Ngày lưu trú tính theo ngày chạy, đơn chờ thanh toán tự hết hạn sau 30 phút. Tài khoản mới dùng chung mật khẩu được nhập khi tạo, tách biệt 5 tài khoản ban đầu. Admin thấy toàn bộ; quản lý/lễ tân thấy khách và đơn theo cơ sở được phân công. Menu Quản lý > Khách hàng đánh dấu Demo, cho tìm theo tên/email/số điện thoại.

## Xóa và ngừng bán
- PATCH active=0 ngừng bán (còn khách đang lưu trú hoặc lịch tương lai thì chặn); PATCH active=1 mở bán lại.
- DELETE xóa hẳn phòng/nhà chưa có lịch sử nghiệp vụ. Xóa nhà đồng thời xóa cấu hình liên quan chưa phát sinh nghiệp vụ (phòng, loại phòng, giá, dịch vụ, phân công, khuyến mãi). Không xóa file ảnh khỏi ổ đĩa. Nhật ký giữ lại snapshot; catalogue không tự tạo lại nhà đã xóa sau restart. Nhà/phòng đã có lịch đặt, bảo trì, nghiệp vụ liên quan phải dùng Ngừng bán. Phòng duy nhất của nguyên căn không được xóa riêng.
- Áp dụng kiểm tra quyền và phạm vi ở Backend, trong giao dịch DB. DELETE cũ từng ngừng bán; từ 0.1.6 yêu cầu xác nhận `?permanent=true` để xóa vĩnh viễn. Client cũ thiếu tham số này sẽ bị chặn, cần cập nhật cùng Backend và Ctrl+F5.

## Popup
Dialog xác nhận riêng cho Xóa, Ngừng bán, hủy đơn, no-show, trả phòng; cho phép Hủy, Escape. Thông báo thành công/lỗi dạng toast ở góc phải, lỗi không tự biến mất; thành công 5 giây. API thay đổi dữ liệu qua hàm api() thông báo tập trung, không thông báo cho GET và báo giá. Không thay thế toàn bộ kiểm tra HTML chuẩn của trình duyệt.

## Kiểm thử / giới hạn
Bộ kiểm thử SQLite và Chromium qua HTML nhúng + API TestClient, không tải ảnh qua HTTP. PowerShell Windows, PostgreSQL chưa kiểm thử ở phiên bản này. Tài liệu project-archify.html vẫn là snapshot v0.1.3. Không tích hợp thanh toán thật. Ảnh giữ nguyên.
