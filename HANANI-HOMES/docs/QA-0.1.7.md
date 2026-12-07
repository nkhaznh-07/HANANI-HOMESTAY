# HANANI HOMES v0.1.7 — 20 khách hàng và lễ tân theo tỉnh/thành

## Khởi động Windows
- Bản FULL: giải nén, vào thư mục HANANI-HOMES, chạy `powershell -ExecutionPolicy Bypass -File .\start-windows.ps1`. Khi tạo DB mới, nhập mật khẩu tối thiểu 10 ký tự. 5 tài khoản gốc, 20 khách demo và 5 lễ tân bổ sung dùng mật khẩu vừa nhập (nếu cấu hình QA_DEMO_PASSWORD thì nhóm bổ sung dùng mật khẩu đó). Không có mật khẩu cố định trong mã nguồn.
- DB có sẵn: dừng máy chủ, sao lưu, cập nhật bản v0.1.6. Chạy `powershell -ExecutionPolicy Bypass -File .\start-windows.ps1 -DemoData` để tạo các tài khoản/đơn thiếu; không đổi mật khẩu, lịch sử, đơn của khách cũ. Nếu hết phòng, thiếu ảnh, trùng tài khoản hoặc cơ sở đã đóng, công cụ ghi rõ `skipped`, không tự ghi đè dữ liệu.
- Chỉ dùng bộ dữ liệu giả lập cho đồ án/QA trên SQLite. Đơn mẫu tính vào báo cáo. Không phát sinh giao dịch thanh toán thật. Dữ liệu mới không cần file DB chứa mật khẩu cài sẵn.

## Tài khoản lễ tân
| Tài khoản | Phạm vi mặc định |
|---|---|
| reception@hanani.test | Hà Nội |
| reception2@hanani.test | Đà Lạt |
| reception-hg@hanani.test | Hà Giang |
| reception-nb@hanani.test | Ninh Bình |
| reception-hu@hanani.test | Huế |
| reception-dt@hanani.test | Đồng Tháp |
| reception-hcm@hanani.test | Hồ Chí Minh |

Lễ tân xem, tiếp nhận, thanh toán/đối soát, check-in/out và xử lý các đơn thuộc địa phương phân công; các API nghiệp vụ kiểm tra phạm vi trực tiếp. Khách hàng có thể đặt nhiều địa phương, nhưng lễ tân chỉ thấy đơn và thông tin khách trong phạm vi của mình. Phân công một cơ sở là mốc xác định tỉnh/thành; lễ tân được phục vụ tất cả cơ sở cùng địa phương. Các tỉnh/thành dùng tên danh mục của đồ án, không phải phân loại địa giới hành chính mới. Tài khoản chưa có phân công hoặc có dữ liệu cũ nhiều tỉnh bị chặn toàn bộ nghiệp vụ đến khi Admin chỉnh lại. Admin được gỡ phân công cũ và gán tỉnh mới; không cho gán đồng thời nhiều tỉnh, kể cả gọi API trực tiếp. Đổi địa phương của cơ sở đang làm mốc phân công lễ tân bị chặn. Quản lý vẫn bị giới hạn theo cơ sở được phân công như trước. Website công khai vẫn hiển thị đủ điểm đến cho khách chưa đăng nhập; tài khoản lễ tân đã đăng nhập chỉ dùng khu vực nghiệp vụ và các API danh mục có xác thực cũng lọc theo địa phương.

## Dữ liệu của lần cài mới

| Email | Họ tên | Địa phương | Trạng thái lúc tạo |
|---|---|---|---|
| customer01@hanani.test | Nguyễn Minh Anh | Hà Nội | Hoàn thành |
| customer02@hanani.test | Trần Hoàng Nam | Hà Nội | Hoàn thành |
| customer03@hanani.test | Lê Thu Hà | Hà Nội | Đang lưu trú |
| customer04@hanani.test | Phạm Gia Bảo | Hà Nội | Đã xác nhận |
| customer05@hanani.test | Vũ Ngọc Linh | Đà Lạt | Đã thanh toán |
| customer06@hanani.test | Đặng Đức Huy | Hà Giang | Chờ thanh toán |
| customer07@hanani.test | Bùi Thanh Mai | Ninh Bình | Đã hủy |
| customer08@hanani.test | Đỗ Quang Vinh | Huế | Không đến |
| customer09@hanani.test | Hoàng Khánh Vy | Đồng Tháp | Hoàn thành |
| customer10@hanani.test | Ngô Tuấn Kiệt | Hồ Chí Minh | Đã xác nhận |
| customer11@hanani.test | Phan Thảo My | Đà Lạt | Hoàn thành |
| customer12@hanani.test | Lương Nhật Minh | Hà Giang | Đã xác nhận |
| customer13@hanani.test | Trịnh Bảo Ngọc | Ninh Bình | Đã thanh toán |
| customer14@hanani.test | Mai Anh Tuấn | Huế | Đang lưu trú |
| customer15@hanani.test | Nguyễn Hoài An | Đồng Tháp | Hoàn thành |
| customer16@hanani.test | Trần Hải Đăng | Hồ Chí Minh | Đã hủy |
| customer17@hanani.test | Lê Phương Linh | Đà Lạt | Không đến |
| customer18@hanani.test | Phạm Đức Anh | Hà Giang | Đã xác nhận |
| customer19@hanani.test | Võ Khánh Hòa | Ninh Bình | Hoàn thành |
| customer20@hanani.test | Đinh Thanh Tâm | Huế | Đã thanh toán |

Mã đơn mẫu QA-HN-01 đến QA-HN-20 (giữ tiền tố tương thích bản trước). Ngày đặt tính tương đối theo ngày khởi tạo. Đơn chờ thanh toán hết hạn sau 30 phút. Khi nâng cấp, 10 đơn cũ giữ nguyên địa điểm và trạng thái theo nghiệp vụ thực tế, không ép phân bố lại như bảng.

## Kiểm tra
`python -m pytest -q`: 48 đạt. `node --check app/static/app.js`: đạt. Kiểm tra khởi tạo DB mới, nâng cấp 10 lên 20, chạy lại không trùng; Chromium thử giao diện qua TestClient. Chưa kiểm tra PowerShell trên Windows, PostgreSQL hay tải ảnh qua HTTP trong bài kiểm tra trình duyệt. Tài liệu Archify vẫn là snapshot v0.1.3.
