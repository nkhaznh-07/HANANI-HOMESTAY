# HANANI HOMES 0.2.3 — Xác nhận nhận tiền

199 ảnh được tích hợp offline, 34/49 căn có ảnh đại diện. Không dùng ảnh giả thay thế. Xem [hướng dẫn bản mới](docs/PHOTO-COLLECTION-0.1.3.md).

# HANANI HOMES / HANANI STAY
**HMS-BL-1.0 — implementation 0.2.3 (development / demo)**

Ứng dụng Full-stack tiếng Việt cho chuỗi homestay, triển khai luồng nghiệp vụ cốt lõi theo tài liệu 159 yêu cầu. Không tuyên bố nghiệm thu đủ 159 chức năng. Xem `docs/TRACEABILITY.csv` và `docs/ACCEPTANCE.md` để biết phạm vi từng yêu cầu.

## 1. Chạy trên Windows (khuyến nghị)

Cài Python 3.12 hoặc 3.13 từ python.org (chọn Add Python to PATH). Giải nén ZIP, mở PowerShell trong thư mục HANANI-HOMES rồi chạy:

```powershell
powershell -ExecutionPolicy Bypass -File .\start-windows.ps1
```

Lần đầu tự tạo mật khẩu riêng cho từng tài khoản demo và lưu vào `data/demo-accounts.csv` (không cần nhập mật khẩu chung). Mở http://127.0.0.1:8000 . Dừng bằng Ctrl+C. Script dùng SQLite và nạp dữ liệu mẫu khi cài mới; không mở cổng ra internet. Nếu script bị gián đoạn trước khi seed xong, chạy seed thủ công bên dưới.

## 2. Cài thủ công

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe scripts/init_db.py --seed
.\.venv\Scripts\python.exe -m uvicorn app.asgi:app --host 127.0.0.1 --port 8000
```

Linux/macOS: `python3 -m venv .venv`, `source .venv/bin/activate`, `pip install -r requirements-dev.txt`, `python scripts/init_db.py --seed`, `python -m uvicorn app.asgi:app --host 127.0.0.1 --port 8000`.

| Vai trò | Email demo | Phạm vi |
|---|---|---|
| Khách | customer@hanani.test | Đơn cá nhân |
| Lễ tân | reception@hanani.test | Hà Nội |
| Lễ tân 2 | reception2@hanani.test | Đà Lạt |
| Quản lý | manager@hanani.test | Hà Nội |
| Admin | admin@hanani.test | Toàn chuỗi |

Mỗi tài khoản demo dùng mật khẩu riêng trong `data/demo-accounts.csv`. Không dùng mật khẩu khóa tạo dữ liệu làm mật khẩu đăng nhập. Seed chỉ tạo dữ liệu nếu chưa có cơ sở demo. Không sử dụng dữ liệu/tài khoản demo ở production. Tên và địa chỉ cơ sở đều minh họa. Mã giảm giá thử: `HANANI10`.

## 3. Luồng demo
1. Khách đăng nhập → Khám phá → chọn phòng Hà Nội, ngày nhận hôm nay, trả ngày mai → Tính giá → Xác nhận giữ phòng.
2. Đặt phòng → Chi tiết → Chọn tiền mặt/thẻ/chuyển khoản/khác → Gửi yêu cầu thanh toán. Nhân viên đăng nhập để xác nhận nhận tiền. Khi kiểm thử chỉ dùng dữ liệu giả lập.
3. Đăng xuất, đăng nhập lễ tân → Đặt phòng → Chi tiết → Xác nhận đã nhận tiền → Xác nhận đơn → Đã đối chiếu khách → Check-in.
4. Thêm BBQ/giặt là → tạo thanh toán phần còn lại (một trong bốn phương thức) → xác nhận → Check-out. Hóa đơn được lưu, phòng chuyển CLEANING.
5. Quản lý → Vận hành → Dọn xong. Admin → Báo cáo, Quản lý (giao dịch, hoàn tiền, nhật ký). Trang Quản lý sử dụng các popup biểu mẫu.

Swagger: http://127.0.0.1:8000/docs. OpenAPI: `/openapi.json`. Dữ liệu SQLite mặc định `data/hanani.db` tồn tại qua lần khởi động.

## 4. Kiểm thử và minh chứng

```powershell
.\.venv\Scripts\python.exe -m pytest -q
node --check app/static/app.js
```

`evidence/pytest.txt`: kết quả thật 29 passed (SQLite); `evidence/server-smoke.txt`: Uvicorn chạy và HTTP 200; `evidence/javascript-syntax.txt`: kiểm tra cú pháp JS; `evidence/browser-smoke.txt`: Chromium bị chính sách môi trường chặn localhost, không tính đạt E2E. Có script `scripts/browser_smoke.py` (cần Playwright, Chromium, server demo mới seed, biến SEED_PASSWORD). GitHub Actions đã được cấu hình nhưng chưa chạy trên GitHub tại thời điểm bàn giao.

## 5. Docker/PostgreSQL (chưa kiểm chứng trong môi trường bàn giao)

Copy `.env.example` thành `.env`, đổi mật khẩu PostgreSQL (dùng ký tự URL-safe để tránh lỗi chuỗi DSN), đặt `SEED_PASSWORD` riêng. `docker compose up -d --build`; `docker compose exec web python -m app.seed`. Mở cùng URL. Migration PostgreSQL có exclusion constraint; chưa chạy ở đây do không có PostgreSQL/Docker/driver cài sẵn. CI có job PostgreSQL để kiểm chứng. Khi chuyển production, không seed demo; tạo admin an toàn bằng quy trình triển khai riêng.

## 6. Sao lưu
`python scripts/backup.py backup backups/snapshot.db` tạo bản sao SQLite nhất quán và kiểm tra integrity + FK. Dừng app, di chuyển DB cũ (kèm WAL/SHM nếu có), chạy `python scripts/backup.py restore backups/snapshot.db --offline`. Không ghi đè đích. Lập Task Scheduler/cron gọi `python scripts/backup_daily.py` hàng ngày, cấu hình lưu bản sao ngoài máy. PostgreSQL cần `pg_dump`/`pg_restore` và thử khôi phục riêng.

## 7. Quyết định và giới hạn
- Chọn FastAPI + HTML/CSS/JS + SQLAlchemy thay cho Next.js/NestJS/Prisma đã đề xuất để bản local chạy được và ít phụ thuộc. SQLite transaction BEGIN IMMEDIATE, PostgreSQL advisory lock toàn cục (đơn giản nhưng giới hạn throughput). Opaque bearer token lưu hash, không dùng JWT. Bốn role cố định; chưa có CRUD vai trò/quyền linh hoạt.
- Chính sách đề xuất: giữ 15 phút, một mã/đơn, ưu tiên giá số lớn, cuối tuần demo thứ Sáu/thứ Bảy, hủy miễn phí trước 48h, sau đó 0% hoàn mặc định. Có snapshot; không thuế/phí, phụ thu số khách lúc đặt hoặc trẻ em/vật nuôi chuyên biệt. Check-in theo ngày, không ràng buộc giờ; no-show sau ngày trả dự kiến; nhận/trả tất cả phòng một lần. Cần chốt lại nghiệp vụ trước production.
- VNPay/MoMo không nằm trong bốn phương thức tạo mới, chưa có SDK/webhook ký số. Tiền mặt/thẻ/chuyển khoản/khác do nhân viên xác nhận thủ công sau đối soát; hoàn tiền chỉ ghi nhận sau xác nhận của admin, không tự chuyển tiền. Email SMTP có worker nhưng chưa gửi thực tế; chat lưu DB và tải lại (không WebSocket); ảnh đánh giá chỉ URL HTTPS.
- 24 báo cáo có công thức, công suất lịch sử là ước tính từ phòng hoạt động và bảo trì hiện hành. Doanh thu ghi nhận khi hóa đơn cuối kỳ được lập, chưa có kế toán thuế/hoàn tiền đầy đủ. Phân kỳ timestamp UTC, ngày lưu trú Việt Nam. Chưa nghiệm thu tài chính.
- Cần rate limiting, HTTPS, CSRF/cookie bảo mật nếu đổi mô hình auth, secret management, pagination, bảo vệ PII, tích hợp thanh toán, load test, browser E2E, kiểm thử PG, phân quyền chi tiết hơn và kiểm toán trước production. Không triển khai internet công khai bản này.

## Wine Edition 0.1.1

Xem `docs/PHOTO-COLLECTION-0.1.3.md` để cập nhật từ v0.1.2; các tài liệu bản trước chỉ là lịch sử.

## Giao diện 0.1.5
Xem [Resort Experience](docs/UX-0.1.5.md). Tài liệu `project-archify.html` là bản phân tích lịch sử v0.1.3, chưa cập nhật sơ đồ điều hướng mới.

## 0.1.6 — Operations & Demo

Xem [hướng dẫn dữ liệu khách hàng demo và popup](docs/QA-0.1.6.md). Chạy `powershell -ExecutionPolicy Bypass -File .\start-windows.ps1 -DemoData` để bổ sung 10 khách và các đơn demo vào SQLite hiện tại. Không dùng dữ liệu demo cho môi trường sản xuất. Nút Xóa và Ngừng bán có ý nghĩa riêng; xem tài liệu trước khi xóa. `project-archify.html` là snapshot kiến trúc v0.1.3.

## 0.1.7 — Provincial Reception & 20 Customers

Lịch sử phiên bản: [hướng dẫn v0.1.7](docs/QA-0.1.7.md). Khi cài SQLite mới bằng `start-windows.ps1`, hệ thống tự tạo 20 khách đã đặt phòng và 7 tài khoản lễ tân (mỗi tài khoản một địa phương). Khi nâng cấp DB hiện có, chạy thêm `-DemoData` để bổ sung mà không ghi đè các tài khoản/đơn cũ. Phạm vi lễ tân được kiểm tra ở Backend, không chỉ ở giao diện. Các hướng dẫn v0.1.6 trở về trước là tài liệu lịch sử.

## 0.1.8 — Mật khẩu riêng cho từng tài khoản demo

Xem [hướng dẫn 0.1.8](docs/CREDENTIALS-0.1.8.md). Bản cài mới sinh 30 mật khẩu riêng, không dùng chung mật khẩu. Bản nâng cấp giữ nguyên mật khẩu cũ cho đến khi chủ động chạy `scripts/reset_demo_passwords.py` trên SQLite. File CSV chứa mật khẩu chỉ nằm trên máy cục bộ, không đưa lên GitHub.


## 0.1.9 — Cập nhật theo SQL, ERD, Class Diagram và đặc tả mới

Xem [hướng dẫn nâng cấp và giới hạn](docs/UPGRADE-0.1.9.md), [ánh xạ 48 bảng](docs/SCHEMA-MAPPING-019.csv), [ma trận 159 yêu cầu](docs/TRACEABILITY.csv). Không chạy SQL gốc đè Database đang sử dụng. Migration 004/005 tự chạy khi khởi động.

## 0.2.0 — Giao dịch và nhật ký

Xem [hướng dẫn](docs/UPGRADE-0.2.0.md). Migration 006/007 tự chạy khi khởi động.

## 0.2.1 — Quản trị bằng popup

Xem [hướng dẫn cập nhật, biểu mẫu và kiểm chứng](docs/UPGRADE-0.2.1.md). Không có migration mới. Nút đóng cố định, danh mục và biểu mẫu CRUD được mở bằng popup, không yêu cầu nhập JSON.

## 0.2.2 — Thanh toán và mã ưu đãi

Xem [hướng dẫn cập nhật](docs/UPGRADE-0.2.2.md). Tiền mặt, thẻ POS, chuyển khoản và phương thức khác cần đối soát thủ công. Mã ưu đãi được chốt theo đơn mới.

## 0.2.3 — Xác nhận nhận tiền

Xem [hướng dẫn 0.2.3](docs/UPGRADE-0.2.3.md). Bỏ phương thức DEMO khỏi API và giao diện tạo mới. Tài khoản nhân viên được xác thực tại Backend; chi tiết giao dịch hiển thị tên/vai trò người xác nhận và thời điểm nhận tiền theo giờ Việt Nam, cùng mã ưu đãi đã chốt. Lịch sử cũ không bị đổi phương thức.
