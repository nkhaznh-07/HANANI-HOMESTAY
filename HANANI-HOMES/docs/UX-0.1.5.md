# HANANI HOMES 0.1.5 — Resort Experience

- Trang chủ chỉ giới thiệu điểm đến, loại không gian, bộ tìm kỳ nghỉ và dịch vụ. Nút gửi tìm kiếm chuyển đến `#results?...` với tham số lọc trong URL hash; trang kết quả chứa bộ lọc có thể chỉnh và danh sách căn phù hợp, không lặp lại nội dung giới thiệu. API giữ nguyên.
- Menu nổi theo nhóm khám phá, đặt kỳ nghỉ, tài khoản, nghiệp vụ và hỗ trợ. Chỉ hiện các chức năng nghiệp vụ phù hợp vai trò. Menu có mở bằng hover/click, nút đóng, Escape và chiều cao giới hạn, cuộn riêng.
- Một mục Đăng nhập / Đăng ký, hai lựa chọn trên cùng trang `#account`. Khách hàng đăng nhập từ kết quả sẽ quay lại kết quả trong phiên đang dùng. Không tự tạo đơn; vẫn phải báo giá và xác nhận.
- Ba chế độ sáng/tối/theo hệ thống; lựa chọn lưu localStorage khi trình duyệt cho phép. Cặp màu chữ/nền theo token, màu nâu rượu vang, các hiệu ứng hover, responsive và giảm chuyển động khi hệ thống yêu cầu.
- Không thay đổi DB, dữ liệu, file ảnh, API hay phân quyền backend. Thông tin liên hệ là dữ liệu demo từ bản trước. Có thể thay ở `app/static/index.html`. `project-archify.html` là tài liệu lịch sử v0.1.3.

## Cập nhật Windows
Dừng server bằng Ctrl+C, giải nén gói Update và chạy `powershell -ExecutionPolicy Bypass -File .\update-windows.ps1 -ProjectPath "D:\HANANI-HOMES-v0.1.4\HANANI-HOMES"` tại thư mục chứa script. Script sao lưu 3 file giao diện trước khi ghi đè, không chạm DB hay ảnh. Khởi động lại và Ctrl+F5. Nếu có chế độ ép tối của trình duyệt/extension, hãy tắt riêng cho localhost khi kiểm tra giao diện.

## Kiểm chứng
`python -m pytest -q` (41 test); `node --check app/static/app.js`; `python scripts/browser_ux_015.py` (cần Playwright/Chromium, biến CHROMIUM_PATH tùy máy). Browser test nạp HTML/CSS/JS vào Chromium và nối request đến FastAPI TestClient thật, mô phỏng local/sessionStorage, không tải ảnh qua HTTP. Chưa thử trình duyệt Windows/Cốc Cốc hoặc script PowerShell thực tế. Các bằng chứng nằm trong evidence.
