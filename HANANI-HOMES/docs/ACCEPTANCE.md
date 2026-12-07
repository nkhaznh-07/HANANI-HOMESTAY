# Nghiệm thu 20 tiêu chí (0.1.0)
Trạng thái không đồng nghĩa nghiệm thu đầy đủ. Đạt kiểm thử cục bộ chỉ trong phạm vi đã test.

| Tiêu chí | Trạng thái | Bằng chứng / thiếu |
|---|---|---|
| ERD và migration | Một phần | SQLite migration chạy; PostgreSQL chưa chạy; mô hình chưa phủ toàn bộ FR |
| Ba trạng thái | Có, đã test | DDL, test_full_stay, test_refund |
| Chống đặt trùng DB | Có, đã test SQLite | test_booking_concurrent, test_db_overlap_trigger |
| Snapshot giá/chính sách | Có, đã test | test_snapshot |
| Tìm và đặt phòng | Có API, UI; test API | UI chọn từng phòng; tìm theo nhóm nhiều phòng chưa có |
| Hold tự động | Có, test nghiệp vụ | test_expire; worker tick chưa test riêng |
| Thanh toán/hoàn tiền | Một phần | Demo và đối soát thủ công; VNPay/MoMo chưa tích hợp |
| Check-in/out | Có, đã test API | Cả đơn; giờ nhận phòng chưa ràng buộc |
| Dịch vụ/hóa đơn | Có, đã test API | Chưa thuế và hóa đơn điện tử |
| Phòng, vệ sinh, bảo trì | Có, test một phần | test_maintenance, test_full_stay |
| Nhân viên/ca làm | Có API/UI quản lý cơ bản | Chưa bàn giao ca chuyên biệt, chưa kiểm thử toàn bộ |
| Khuyến mãi/chat/đánh giá | Một phần | Một mã, chat refresh, ảnh URL |
| Dashboard 24 BC | Có mã tính; test đầu ra | Công suất lịch sử ước tính; không phải kế toán chuẩn |
| RBAC & property scope | Có, test API | Role cố định, chưa CRUD quyền |
| Audit/history | Có cho thao tác chính | Chưa phủ mọi thay đổi |
| Unit/integration | 29 pass SQLite | evidence/pytest.txt |
| Đặt đồng thời | Có, SQLite test | Chưa test PostgreSQL |
| CI/CD | Có workflow CI | Chưa chạy remote; chưa CD production |
| Backup/restore | Có, test SQLite | Chưa lịch chạy thật, chưa restore PG |
| Tài liệu triển khai | Có | README, ERD, API, traceability, test evidence |
