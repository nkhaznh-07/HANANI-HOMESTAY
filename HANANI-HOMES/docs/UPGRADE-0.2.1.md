# HANANI HOMES v0.2.1 — Quản trị bằng popup

## Thao tác
- Trang Quản trị: chọn một ô danh mục để mở danh sách, tra cứu và chọn một dòng để xem chi tiết. Nút × ở góc phải thanh đầu popup; phần nội dung cuộn độc lập. Nút Quay lại khôi phục danh sách trước đó, Esc đóng popup.
- Thêm mới/Sửa dùng biểu mẫu tiếng Việt thay cho JSON ở Cơ sở, Loại phòng, Phòng, Giá theo mùa, Dịch vụ, Chi phí, Ca làm, Công việc và Khuyến mãi (chỉ Admin). Khiếu nại: cập nhật trạng thái và kết quả xử lý, tạo từ đơn đặt phòng. Đánh giá và hoàn tiền dùng quy trình hiện có; không tạo giao dịch hoặc đánh giá giả từ quản trị.
- Giá theo mùa: chọn loại phòng, khoảng ngày, ngày trong tuần (không chọn ngày = mọi ngày), giá, độ ưu tiên. Ngày kết thúc tính cả ngày đó.
- Ca làm/Công việc: chỉ chọn nhân viên hoạt động được phân công trực tiếp tại cơ sở. Phạm vi lễ tân theo tỉnh không tự động tạo phân công ca làm ở từng cơ sở; Admin có thể bổ sung phân công tương ứng. Giờ nhập theo GMT+7 và lưu UTC. Sửa dữ liệu không chuyển cơ sở hoặc người được giao, phù hợp API hiện tại.
- Nhân viên, khách hàng: thêm qua popup, mật khẩu riêng theo chính sách hiện có. Cơ sở: chính sách hủy/nhận/trả phòng và tiện nghi có popup riêng. Không thay thế quy tắc xóa/ngừng bán.
- Nhật ký và Giao dịch mở popup trong Quản trị, vẫn có trang riêng trên điều hướng. Các bảng có thể xem chi tiết bằng nhấn dòng hoặc nút ở cột đầu; đơn đặt phòng mở đúng chi tiết nghiệp vụ. Thông báo dùng popup/toast của website.
- API `/api/staff/form-options` chỉ dành cho quản lý/Admin; dữ liệu trả về giới hạn theo phạm vi, không trả mật khẩu hoặc email nhân viên. API ghi dữ liệu giữ kiểm tra quyền, dữ liệu hợp lệ và nhật ký như cũ.

## Cài đặt
Bản FULL: giải nén, chạy `powershell -ExecutionPolicy Bypass -File .\start-windows.ps1` ở thư mục HANANI-HOMES. Nếu tạo DB mới, tài khoản demo được khởi tạo như v0.2.0; tra mật khẩu ở `data/demo-accounts.csv`.
Bản UPDATE: dừng máy chủ, chạy `update-windows.ps1 -ProjectPath "D:\HANANI-HOMES-v0.2.0-FULL\HANANI-HOMES"` trong thư mục HANANI-021-UPDATE. Sao lưu file bị thay thế, kiểm tra SHA256, phục hồi file nếu lỗi khi cập nhật. Không sửa DB, ảnh, CSV mật khẩu. Khởi động lại và Ctrl+F5.

## Kiểm chứng và giới hạn
- 11/11 pytest trong nhóm quản trị mới, giao dịch/nhật ký và phạm vi lễ tân đạt; 3 ca mới trong `tests/test_management_021.py`.
- Chạy toàn bộ pytest hai lần vượt giới hạn thời gian, không ghi nhận kết quả tổng thể. Không suy diễn kết quả từ các ca chưa chạy xong.
- Chromium kiểm tra tọa độ nút đóng khi cuộn và chuyển màn chi tiết, 5 thao tác tạo dữ liệu thật qua popup, mở biểu mẫu sửa, quay lại, popup nhân viên, màn 390px tối. Trình duyệt bị chặn điều hướng HTTP; HTML/CSS/JS được nạp nội tuyến, API nối FastAPI TestClient, storage giả lập. Không kiểm tra tải ảnh HTTP, Edge/Cốc Cốc, PowerShell Windows hoặc PostgreSQL.
- Không thay đổi schema DB/migration; giữ nguyên ảnh. Các giới hạn nghiệp vụ trước đây (cổng thanh toán thật, v.v.) vẫn còn. Tài liệu Archify là snapshot v0.1.3.
