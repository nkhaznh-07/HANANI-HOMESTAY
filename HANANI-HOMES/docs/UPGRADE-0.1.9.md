# HANANI HOMES 0.1.9 — Đồng bộ thiết kế nghiệp vụ (giai đoạn 1)

## Nguồn đối chiếu

Bốn tệp gốc ngày 06/12/2026 nằm trong `docs/reference-2026-12-06/`, không chỉnh sửa nội dung. DOCX mô tả 159 nghiệp vụ thuộc 6 phân hệ, 18 BR. Class Diagram 6 trang, ERD 14 trang (có các trang nối ngang), SQL gốc gồm 48 bảng STRICT, 12 trigger, 3 view và 10 chỉ mục tường minh. `scripts/check_reference_schema.py` kiểm tra SQL gốc độc lập trên bộ nhớ; **không chạy SQL gốc lên Database vận hành**.

## Quyết định triển khai

Phiên bản 0.1.8 sử dụng khóa UUID dạng TEXT, bảng tiếng Anh, API FastAPI và dữ liệu JSON snapshot. SQL mới dùng khóa INTEGER, tên tiếng Việt, mô hình phân công, khách hàng và quyền tách riêng. Để giữ nguyên tài khoản, hình ảnh, lịch sử đơn và hợp đồng API, 0.1.9 là migration tương thích, chưa thay thế toàn bộ 48 bảng. Bảng đối chiếu đầy đủ: `SCHEMA-MAPPING-019.csv`. Ma trận 159 yêu cầu: `TRACEABILITY.csv` (trạng thái triển khai, không phải biên bản nghiệm thu). Tài liệu `project-archify.html` vẫn là snapshot v0.1.3.

## Thay đổi vận hành

- Migration 004: bảng `chinh_sach`, `booking_policy_link`, `gia_dem_da_chot`, `luu_tru`, `dong_hoa_don`, `migration_issues`; thêm thông số loại phòng, dữ liệu xử lý yêu cầu, cờ lịch đã thay thế. Hai view `v_tong_hoa_don`, `v_trang_thai_thanh_toan` dùng UUID của ứng dụng. Giữ các snapshot cũ để tương thích, bảng chi tiết được ghi cùng transaction. Không chạy song song hai DB.
- Migration 005 (SQLite): kiểm tra ngày chốt giá, chống sửa giá đã chốt, bảo vệ dòng hóa đơn và thông tin giao dịch thành công, giới hạn tổng hoàn tiền. PostgreSQL chưa được kiểm thử trong bản này và không có trigger 005.
- Đổi giá/chính sách mới không đổi đơn đã đặt. Phiên bản chính sách cũ suy từ snapshot; thời điểm hiệu lực lịch sử không rõ để NULL. Dữ liệu lưu trú trước migration không biết người check-in/check-out được để NULL, không tự gán nhân viên. Dữ liệu không thể chuyển chính xác được ghi vào `migration_issues`, không thay bằng giá hiện tại.
- Giao diện khách: chi tiết loại phòng có diện tích/số giường khi được quản lý nhập; xem giá từng đêm, hóa đơn chi tiết, yêu cầu đổi ngày/hủy. Không tự đặt số liệu diện tích/giường chưa có trong tài liệu. Quản lý sửa thông số tại Quản lý > Loại phòng > Thông số phòng.
- Lễ tân: Vận hành > Yêu cầu đổi/hủy đơn. Duyệt/từ chối phải có lý do; Backend kiểm tra phạm vi tỉnh/thành. Duyệt hủy dùng chính sách đã chốt. Duyệt đổi kiểm tra lại giá, phòng trống và sức chứa; chỉ tự động khi tổng tiền không đổi, không có ưu đãi và trước ngày nhận. API hỗ trợ danh sách phòng/số khách mới trong cùng cơ sở, UI hiện chỉ chọn ngày mới. Lịch trước khi đổi được giữ dưới dạng superseded và audit. Nếu không thể xử lý, transaction rollback; từ chối và yêu cầu khách liên hệ cơ sở. API hủy trực tiếp cũ vẫn giữ tương thích điều kiện cũ; UI khách chuyển sang gửi yêu cầu.
- Giữ 20 khách demo, 30 mật khẩu riêng, 7 tài khoản lễ tân phân theo địa phương, 199 ảnh người dùng cung cấp; không đổi giá hoặc dữ liệu thật ngoài migration.

## Cài và cập nhật

Bản FULL: giải nén, chạy `powershell -ExecutionPolicy Bypass -File .\start-windows.ps1`; lần đầu tạo database/demo, CSV mật khẩu nằm trong `data/demo-accounts.csv`.

Bản UPDATE: dừng ứng dụng, giải nén gói, chạy `update-windows.ps1 -ProjectPath <thư mục gốc v0.1.8>`; script đối chiếu hash file cũ, sao lưu code và SQLite mặc định nếu tồn tại, sao chép bản mới. Migration tự chạy khi khởi động. Với DATABASE_URL tùy chỉnh, tự sao lưu DB tương ứng trước. Không copy đè DB hoặc ảnh. Nếu thất bại, không xóa backup, dừng server và khôi phục đồng thời mã nguồn + DB từ cùng bản sao. Không đưa CSV mật khẩu hay backup lên GitHub. SQLite tối thiểu 3.37 cho SQL tham chiếu.

Kiểm tra: `python scripts/check_reference_schema.py`, `python -m pytest -q`, `node --check app/static/app.js` (nếu có Node). Minh chứng: `evidence/pytest-019.txt`, `evidence/upgrade-019.json`, `evidence/reference-schema-019.json`, `evidence/syntax-019.txt`. Kết quả test backend không tương đương nghiệm thu 159 nghiệp vụ; chưa kiểm thử trực quan trình duyệt/PowerShell Windows, chưa xác minh PostgreSQL.

## Chưa hoàn tất

Chưa chuyển toàn bộ runtime sang khóa INTEGER/48 bảng chuẩn, chưa chuẩn hóa hoàn toàn tiện nghi, ảnh, hồ sơ khách độc lập, RBAC động, ca làm, hội thoại, quản lý thành viên/flash sale, lịch sử phân công, nhật ký backup, báo cáo dòng tiền `v_thu_chi_ngay` theo SQL mới. Chưa thanh toán VNPay/MoMo thực tế, SMTP nghiệm thu, chính sách riêng trẻ em/vật nuôi, thuế/phí đầy đủ. Những hạn chế này được đánh dấu ở bảng mapping và ma trận yêu cầu; không coi là đã triển khai đầy đủ.
