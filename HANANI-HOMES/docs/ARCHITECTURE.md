# Kiến trúc
Modular monolith cùng origin. Browser (HTML/CSS/JS) → FastAPI routes → domain/auth/management/reports → SQLAlchemy → SQLite/PostgreSQL. SMTP worker gửi outbox; worker 15 giây giải phóng hold. Mỗi transaction ghi dùng BEGIN IMMEDIATE hoặc PostgreSQL advisory lock. Ràng buộc overlap SQLite trigger insert/update và PG exclusion constraint. Không dùng cache làm nguồn sự thật.

| File | Trách nhiệm |
|---|---|
| app/main.py | API auth, booking, payment, stay, interaction, worker |
| app/auth.py | Hash password Argon2id, session token hash, RBAC & property scope |
| app/domain.py | Giá, promotion, booking status, invoice, audit |
| app/admin.py | Quản lý dữ liệu cơ sở, phòng, nhân viên, bảo trì, hoàn tiền |
| app/reports.py | BC01–BC24 |
| app/db.py | Migration/transaction |
| app/static | UI tiếng Việt responsive |
| migrations | DDL, triggers/exclusion |
| tests | Unit/integration/concurrency SQLite |

## State machines
Booking: PENDING_PAYMENT → PAID → CONFIRMED → CHECKED_IN → COMPLETED; cancel trước nhận hoặc NO_SHOW theo chính sách. Room: AVAILABLE / RESERVED / OCCUPIED / CLEANING / MAINTENANCE. Payment: PENDING → SUCCESS/FAILED → REFUNDING → REFUNDED (hoàn một phần trở lại SUCCESS). Booking lịch tương lai không đồng nhất với trạng thái phòng hiện tại. Chỉ nhân viên xác nhận bàn giao phòng sau khi kiểm tra khách; checkout tạo hóa đơn cuối cùng sau thanh toán đủ, sau đó cần dọn phòng.
