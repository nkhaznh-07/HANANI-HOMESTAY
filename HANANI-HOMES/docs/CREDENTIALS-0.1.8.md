# HANANI HOMES v0.1.8 — Mật khẩu riêng cho tài khoản demo

## Cài mới
Chạy `powershell -ExecutionPolicy Bypass -File .\start-windows.ps1`. Không cần nhập mật khẩu chung. Với dữ liệu chuẩn, 30 tài khoản (1 Admin, 1 Quản lý, 7 Lễ tân, 21 Khách hàng) được tạo, mỗi tài khoản có mật khẩu riêng. 20 khách demo có đơn đặt phòng. Mở `data/demo-accounts.csv` bằng Excel hoặc Notepad. Cột Mat khau chứa mật khẩu đăng nhập thực tế đã được kiểm tra với hash trong DB. Chỉ các tài khoản nhận diện là demo và đang hoạt động mới được xuất mật khẩu. Không tự thay mật khẩu khi khởi động lại.

```powershell
Import-Csv .\data\demo-accounts.csv | Format-Table -AutoSize
```

## Nâng cấp v0.1.7
Dừng máy chủ. Giải nén gói UPDATE và chạy update-windows.ps1 với ProjectPath trỏ đến thư mục HANANI-HOMES v0.1.7. Sau đó, tại thư mục dự án, dùng Python trong .venv:

```powershell
.\.venv\Scripts\python.exe .\scripts\seed_demo_customers.py
.\.venv\Scripts\python.exe .\scripts\reset_demo_passwords.py
```

Nhập YES khi công cụ hỏi. Bước 1 chỉ bổ sung dữ liệu còn thiếu. Bước 2 sao lưu SQLite vào data/backups, đổi mật khẩu các tài khoản demo được nhận diện bằng email, điện thoại, vai trò và ID demo (nếu có), thu hồi session và reset token cũ. Không thay đổi khách hàng tự đăng ký, đơn đặt phòng, hình ảnh hay phân quyền. Các tài khoản đã đổi thông tin nhận diện hoặc bị khóa không tự đổi mật khẩu. Mở lại CSV để lấy mật khẩu mới và khởi động lại website. Nếu muốn giữ mật khẩu cũ, không chạy bước reset. Nếu các tài khoản mẫu thiếu dữ liệu hoặc phòng trống, lệnh bổ sung sẽ báo mục bị bỏ qua.

## An toàn
Mỗi lần cài mới mặc định sinh khóa ngẫu nhiên, từ đó dẫn xuất mật khẩu theo email bằng HMAC-SHA256; SEED_PASSWORD và QA_DEMO_PASSWORD (nếu được đặt) là khóa tạo dữ liệu, không phải mật khẩu đăng nhập. Argon2 vẫn được dùng để lưu hash, không lưu mật khẩu rõ trong DB hoặc API. CSV chứa mật khẩu rõ, chỉ dùng trên máy demo và không chia sẻ công khai. Không sử dụng seed demo ở production. Không ép khách hàng tự đăng ký phải chọn mật khẩu khác tất cả tài khoản khác. Tài khoản demo đã đổi mật khẩu thủ công có thể không xuất lại được mật khẩu; không khôi phục mật khẩu từ hash.

Không thay đổi schema hoặc UI nghiệp vụ. Tài liệu Archify vẫn là snapshot cũ. Chưa kiểm tra PowerShell trên Windows hay PostgreSQL ở phiên bản này.
