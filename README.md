# HANANI HOMES

**Website quản lý chuỗi Homestay — Nhóm 1 | Công nghệ phần mềm**  
Phiên bản triển khai: **v0.2.3** · Baseline yêu cầu: **HMS-BL-1.0**

HANANI HOMES (HANANI STAY) hỗ trợ khách hàng tìm kiếm và đặt phòng tại nhiều cơ sở, lễ tân tiếp nhận khách, quản lý điều hành cơ sở và Admin giám sát toàn chuỗi. Website sử dụng tiếng Việt, phong cách Wine Collection, có giao diện sáng/tối và dữ liệu mẫu để chạy, kiểm thử, trình diễn đồ án trên máy cá nhân.

> Đây là phiên bản phát triển phục vụ học tập và demo. Dữ liệu khách hàng, cơ sở, liên hệ và giao dịch mẫu không phải dữ liệu kinh doanh thực tế. Thanh toán do nhân viên đối soát và xác nhận thủ công; chưa kết nối ngân hàng, POS hay cổng thanh toán thật. Không đưa bản demo lên Internet công khai hoặc sử dụng để thu tiền thật.

## Mục lục

- [1. Phạm vi và chức năng](#1-phạm-vi-và-chức-năng)
- [2. Công nghệ và kiến trúc](#2-công-nghệ-và-kiến-trúc)
- [3. Cài đặt và khởi động](#3-cài-đặt-và-khởi-động)
- [4. Tài khoản và dữ liệu mẫu](#4-tài-khoản-và-dữ-liệu-mẫu)
- [5. Hướng dẫn sử dụng](#5-hướng-dẫn-sử-dụng)
- [6. Quy trình demo khi bảo vệ](#6-quy-trình-demo-khi-bảo-vệ)
- [7. Cơ sở dữ liệu và mã nguồn](#7-cơ-sở-dữ-liệu-và-mã-nguồn)
- [8. Cập nhật và sao lưu](#8-cập-nhật-và-sao-lưu)
- [9. Kiểm thử](#9-kiểm-thử)
- [10. Thiết kế Figma và tài liệu](#10-thiết-kế-figma-và-tài-liệu)
- [11. Xử lý lỗi thường gặp](#11-xử-lý-lỗi-thường-gặp)
- [12. Giới hạn và hướng phát triển](#12-giới-hạn-và-hướng-phát-triển)
- [13. Khai báo sử dụng AI](#13-khai-báo-sử-dụng-ai)

## 1. Phạm vi và chức năng

Đặc tả gốc gồm 159 nghiệp vụ và 18 quy tắc nghiệp vụ (BR01–BR18), chia thành sáu phân hệ. Bảng sau mô tả phạm vi triển khai chính, không đồng nghĩa tất cả yêu cầu đã nghiệm thu.

| Phân hệ | Mã yêu cầu | Chức năng chính |
|---|---|---|
| Khách hàng | KH01–KH25 | Đăng ký, đăng nhập, tìm Homestay, đặt phòng, mã ưu đãi, thanh toán, hóa đơn, yêu cầu đổi/hủy, tin nhắn và đánh giá |
| Lễ tân | LT01–LT20 | Tra cứu khách, đơn đặt, đặt tại quầy, xác nhận nhận tiền, xác nhận đơn, check-in/out, dịch vụ, phụ thu và phản ánh |
| Quản lý cơ sở | QL01–QL32 | Quản lý cơ sở, loại phòng, phòng, giá, bảo trì, vệ sinh, dịch vụ, chi phí, nhân viên, ca làm, công việc và báo cáo |
| Admin | AD01–AD34 | Quản trị toàn chuỗi, tài khoản, phân công, khuyến mãi, giao dịch, hoàn tiền, đánh giá, khiếu nại và nhật ký |
| Hệ thống | HT01–HT24 | Xác thực, phân quyền, chống đặt trùng, giữ phòng, tính giá, cập nhật trạng thái, thông báo, hóa đơn, nhật ký và sao lưu |
| Báo cáo | BC01–BC24 | Thống kê doanh thu, chi phí, lợi nhuận, đơn đặt, công suất, khách hàng và dịch vụ |

### Điểm nổi bật của v0.2.3

- 7 địa phương trong danh mục đồ án, 49 cơ sở ban đầu; 34 cơ sở có ảnh đại diện được công khai trong dữ liệu chuẩn.
- 199 ảnh tích hợp cục bộ, 65 tiện nghi, hỗ trợ thuê nguyên căn hoặc thuê từng phòng; bộ lọc người lớn, trẻ em, phòng nhỏ và phòng lớn.
- 20 khách hàng có đơn đặt mẫu, 30 tài khoản demo có mật khẩu riêng.
- Lễ tân chỉ thao tác trong một địa phương; quản lý chỉ thao tác ở cơ sở được phân công; Admin có phạm vi toàn chuỗi.
- Bốn phương thức thanh toán mới: tiền mặt, thẻ, chuyển khoản, khác; không còn lựa chọn thanh toán mô phỏng khi tạo giao dịch.
- Lưu mã ưu đãi tại thời điểm đặt, thông tin người xác nhận nhận tiền, phương thức, thời gian và lịch sử thao tác.
- Popup quản trị có nút đóng cố định, biểu mẫu tiếng Việt, không cần nhập JSON thủ công.

## 2. Công nghệ và kiến trúc

| Thành phần | Công nghệ |
|---|---|
| Frontend | HTML5, CSS3, JavaScript thuần; SPA điều hướng bằng hash |
| Backend | Python, FastAPI, Uvicorn |
| Cơ sở dữ liệu | SQLite mặc định; cấu hình PostgreSQL tùy chọn |
| Truy cập dữ liệu | SQLAlchemy 2.x, câu truy vấn có tham số, migration SQL |
| Xác thực | Argon2id, bearer token ngẫu nhiên được lưu hash, RBAC |
| Kiểm thử | pytest, HTTPX/FastAPI TestClient, Chromium/Playwright cho một số kịch bản |
| Đóng gói | PowerShell, Docker Compose tùy chọn, GitHub Actions CI |
| Thiết kế | Draw.io, UML, ERD, Figma |

Kiến trúc modular monolith: Frontend và API chạy cùng origin; các module xử lý nghiệp vụ được tách theo trách nhiệm trong cùng ứng dụng.

```mermaid
flowchart TD
    U[Khách hàng / Lễ tân / Quản lý / Admin] --> UI[HTML CSS JavaScript]
    UI --> API[FastAPI REST API]
    API --> AU[Xác thực và phân quyền]
    API --> D[Đặt phòng, giá, thanh toán, lưu trú]
    API --> M[Quản trị, báo cáo, nhật ký]
    AU --> DB[SQLAlchemy]
    D --> DB
    M --> DB
    DB --> S[(SQLite mặc định)]
    DB -. cấu hình tùy chọn .-> PG[(PostgreSQL)]
```

Frontend gửi yêu cầu API; Backend kiểm tra danh tính, quyền, dữ liệu đầu vào và quy tắc nghiệp vụ trước khi lưu. Các ràng buộc cơ sở dữ liệu và transaction giúp giảm nguy cơ đặt trùng phòng. Không chỉ dựa vào việc ẩn nút ở giao diện để phân quyền.

## 3. Cài đặt và khởi động

### 3.1. Yêu cầu

- Windows 10/11 (hướng dẫn chính), Python 3.12 hoặc 3.13; PowerShell và trình duyệt hiện đại.
- Kết nối Internet ở lần đầu để cài thư viện Python; ảnh website đã tích hợp cục bộ.
- Không cần cài Node.js, MySQL hoặc SQL Server để chạy bản SQLite. Node.js chỉ cần nếu muốn chạy kiểm tra cú pháp JavaScript.

### 3.2. Cài đặt nhanh trên Windows

1. Cài Python từ <https://www.python.org/downloads/>. Chọn **Add Python to PATH** khi cài nếu có tùy chọn.
2. Giải nén `HANANI-HOMES-v0.2.3-FULL.zip` vào thư mục trên máy. Không chạy trực tiếp trong file ZIP.
3. Mở PowerShell tại thư mục `HANANI-HOMES` (thư mục có `start-windows.ps1`). Ví dụ:

```powershell
cd "D:\HANANI-HOMES-v0.2.3-FULL\HANANI-HOMES"
powershell -ExecutionPolicy Bypass -File .\start-windows.ps1
```

Thay đường dẫn ví dụ bằng đường dẫn bạn đã giải nén. Script tạo `.venv`, cài thư viện, khởi tạo SQLite và dữ liệu demo nếu chưa có DB, rồi chạy Uvicorn. Không cần nhập mật khẩu chung.

4. Khi cửa sổ PowerShell báo website đang chạy, mở trình duyệt:

| Địa chỉ | Mục đích |
|---|---|
| <http://127.0.0.1:8000> | Website HANANI HOMES |
| <http://127.0.0.1:8000/docs> | Swagger UI — xem và thử API |
| <http://127.0.0.1:8000/openapi.json> | Đặc tả OpenAPI |

5. Giữ cửa sổ PowerShell mở trong khi sử dụng. Nhấn `Ctrl+C` để dừng. Các lần sau chỉ chạy lại `start-windows.ps1`; không phải tạo lại dữ liệu.

### 3.3. Cài thủ công (Windows)

Tại thư mục dự án:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts/init_db.py --seed --demo
.\.venv\Scripts\python.exe -m uvicorn app.asgi:app --host 127.0.0.1 --port 8000
```

Chỉ dùng lệnh `--seed --demo` để khởi tạo môi trường đồ án mới. Với DB đã có, nên dùng script khởi động thông thường để giữ dữ liệu và mật khẩu. Nếu không có lệnh `py`, thay `py -3` bằng `python` sau khi xác nhận đúng phiên bản.

### 3.4. Linux/macOS (tùy chọn)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/init_db.py --seed --demo
python -m uvicorn app.asgi:app --host 127.0.0.1 --port 8000
```

PostgreSQL và Docker Compose là phương án cấu hình bổ sung, chưa được xác minh đầy đủ trong bản bàn giao. Nếu chỉ demo đồ án, sử dụng SQLite theo hướng dẫn trên.

## 4. Tài khoản và dữ liệu mẫu

### 4.1. Lấy mật khẩu

Sau lần khởi động đầu tiên, mở cửa sổ PowerShell thứ hai ở thư mục dự án:

```powershell
start .\data\demo-accounts.csv
```

Hoặc xem bằng PowerShell:

```powershell
Import-Csv .\data\demo-accounts.csv | Format-Table -AutoSize
```

Mỗi tài khoản demo có mật khẩu riêng trong cột `Mat khau`. Mật khẩu được sinh khi khởi tạo, không có mật khẩu chung cố định trong README. DB lưu hash mật khẩu; CSV chứa mật khẩu rõ chỉ phục vụ demo cục bộ. Không chia sẻ hoặc commit CSV, DB, token và `.env` lên GitHub.

### 4.2. Danh sách tài khoản

| Vai trò | Email đăng nhập | Phạm vi mặc định |
|---|---|---|
| Admin | `admin@hanani.test` | Toàn chuỗi |
| Quản lý | `manager@hanani.test` | Cơ sở được phân công tại Hà Nội |
| Lễ tân | `reception@hanani.test` | Hà Nội |
| Lễ tân | `reception2@hanani.test` | Đà Lạt |
| Lễ tân | `reception-hg@hanani.test` | Hà Giang |
| Lễ tân | `reception-nb@hanani.test` | Ninh Bình |
| Lễ tân | `reception-hu@hanani.test` | Huế |
| Lễ tân | `reception-dt@hanani.test` | Đồng Tháp |
| Lễ tân | `reception-hcm@hanani.test` | Hồ Chí Minh |
| Khách hàng mặc định | `customer@hanani.test` | Đơn của mình |
| 20 khách mẫu | `customer01@hanani.test` đến `customer20@hanani.test` | Đơn của từng khách |

Các tên địa phương là danh mục sử dụng trong đồ án, không phải danh sách đơn vị hành chính hiện hành. Tổng số 30 tài khoản khi seed chuẩn thành công (1 Admin, 1 quản lý, 7 lễ tân, 21 khách hàng).

### 4.3. Đơn mẫu để thực hành

| Mã đơn | Khách hàng | Địa phương | Trạng thái lúc seed |
|---|---|---|---|
| QA-HN-01 | Nguyễn Minh Anh | Hà Nội | Hoàn thành |
| QA-HN-02 | Trần Hoàng Nam | Hà Nội | Hoàn thành |
| QA-HN-03 | Lê Thu Hà | Hà Nội | Đang lưu trú |
| QA-HN-04 | Phạm Gia Bảo | Hà Nội | Đã xác nhận |
| QA-HN-05 | Vũ Ngọc Linh | Đà Lạt | Đã thanh toán |
| QA-HN-06 | Đặng Đức Huy | Hà Giang | Chờ thanh toán |
| QA-HN-07 | Bùi Thanh Mai | Ninh Bình | Đã hủy |
| QA-HN-08 | Đỗ Quang Vinh | Huế | Không đến |
| QA-HN-09 | Hoàng Khánh Vy | Đồng Tháp | Hoàn thành |
| QA-HN-10 | Ngô Tuấn Kiệt | Hồ Chí Minh | Đã xác nhận |
| QA-HN-11 | Phan Thảo My | Đà Lạt | Hoàn thành |
| QA-HN-12 | Lương Nhật Minh | Hà Giang | Đã xác nhận |
| QA-HN-13 | Trịnh Bảo Ngọc | Ninh Bình | Đã thanh toán |
| QA-HN-14 | Mai Anh Tuấn | Huế | Đang lưu trú |
| QA-HN-15 | Nguyễn Hoài An | Đồng Tháp | Hoàn thành |
| QA-HN-16 | Trần Hải Đăng | Hồ Chí Minh | Đã hủy |
| QA-HN-17 | Lê Phương Linh | Đà Lạt | Không đến |
| QA-HN-18 | Phạm Đức Anh | Hà Giang | Đã xác nhận |
| QA-HN-19 | Võ Khánh Hòa | Ninh Bình | Hoàn thành |
| QA-HN-20 | Đinh Thanh Tâm | Huế | Đã thanh toán |

Ngày lưu trú được tạo tương đối theo ngày seed; trạng thái có thể thay đổi theo thời gian và thao tác. Đơn cũ khi nâng cấp không bị ép khớp bảng này. Nếu không đủ phòng phù hợp, script có thể bỏ qua đơn mẫu thay vì gây đặt trùng.

Mã giảm giá thử: **`HANANI10`** — giảm 10%, tối đa 500.000 VNĐ, đơn tối thiểu 100.000 VNĐ, theo điều kiện và lượt sử dụng còn lại.

## 5. Hướng dẫn sử dụng

### 5.1. Điều hướng chung

- Nhấn logo hoặc Khám phá để về trang chủ (không áp dụng cho lễ tân đã đăng nhập).
- Menu ba gạch ở bên phải cung cấp liên kết phù hợp vai trò; nút giao diện ở góc dưới bên trái chọn Sáng, Tối hoặc Tự động theo hệ thống.
- Chọn một dòng dữ liệu hoặc nút Chi tiết để mở popup. Dùng `×` ở góc trên bên phải, `Esc` để đóng; nút Quay lại xuất hiện ở luồng popup có danh sách trước đó.
- Đăng xuất trước khi đổi vai trò. Có thể dùng các hồ sơ trình duyệt hoặc cửa sổ riêng để thực hành nhiều vai trò mà không lẫn phiên.

### 5.2. Khách hàng — tìm kiếm và đặt phòng

1. Trên trang chủ chọn **Tìm kỳ nghỉ** hoặc **Tìm Homestay**.
2. Chọn địa điểm, cơ sở (nếu cần), hình thức thuê, ngày nhận/trả phòng, người lớn, trẻ em, số phòng nhỏ/phòng lớn, tiện nghi và sắp xếp giá. Ngày trả phải sau ngày nhận.
3. Nhấn tìm kiếm. Trang kết quả cho phép chỉnh bộ lọc. Chọn Homestay phù hợp, xem ảnh, tiện nghi và phân bổ khách.
4. Đăng nhập bằng tài khoản khách hàng hoặc đăng ký mới (họ tên, email, điện thoại, mật khẩu).
5. Trong popup Homestay, nhập mã ưu đãi `HANANI10` nếu muốn. Nhấn **Tính giá** để xem tiền phòng, mã áp dụng, số tiền giảm và tổng tiền.
6. Kiểm tra thông tin rồi nhấn **Xác nhận giữ chỗ**. Hệ thống kiểm tra lại lịch và sức chứa trước khi tạo đơn. Đơn thường có thời hạn giữ phòng 15 phút theo cấu hình mặc định.
7. Vào **Đặt phòng → Chi tiết** của đơn vừa tạo.
8. Chọn một phương thức thanh toán, nhấn **Gửi yêu cầu thanh toán**. Đơn chờ nhân viên xác nhận, chưa được coi là đã trả tiền.
9. Sau khi nhân viên nhận và xác nhận, mở lại chi tiết để xem thời gian, phương thức, mã ưu đãi và người xác nhận.

Trong **Hồ sơ**, cập nhật thông tin liên hệ hoặc đổi mật khẩu. Trong **Thông báo**, xem thông báo hệ thống. Trong chi tiết đơn, xem hóa đơn dự kiến/đã lập, giá từng đêm, lưu trú, yêu cầu đổi/hủy, tin nhắn và gửi phản ánh; đánh giá được phép sau khi hoàn thành lưu trú. Quên mật khẩu cần cấu hình kênh xác thực/email tương ứng; gửi email thật chưa được kiểm chứng.

### 5.3. Thanh toán và mã giảm giá

| Phương thức | Mã kỹ thuật | Thao tác xác nhận của nhân viên |
|---|---|---|
| Tiền mặt tại quầy | `CASH` | Kiểm tra số tiền đã nhận, xác nhận popup |
| Thẻ ngân hàng (POS) | `CARD` | Đối soát; có thể nhập đơn vị/POS và mã đối soát |
| Chuyển khoản ngân hàng | `BANK_TRANSFER` | Đối soát; có thể nhập ngân hàng/kênh và mã đối soát |
| Phương thức khác | `OTHER` | Bắt buộc ghi tên phương thức; mã đối soát tùy chọn |

**Khách hàng chỉ gửi yêu cầu, không được tự xác nhận thành công.** Nhân viên có quyền xử lý trong phạm vi của mình mới thấy nút **Xác nhận đã nhận tiền**. Nút có tại chi tiết đơn và chi tiết/bảng giao dịch. Danh tính người xác nhận lấy từ phiên đăng nhập, không nhập tay. Thời điểm ghi nhận lấy từ máy chủ, lưu UTC và hiển thị giờ Việt Nam (GMT+7). Không xác nhận lại để ghi đè người hoặc thời gian cũ.

Chi tiết giao dịch hiển thị mã giao dịch, phương thức, kênh, mã đối soát, số tiền, trạng thái, mã giảm giá, giảm giá của cả đơn, thời gian tạo/kết quả, người tạo, người xác nhận và thời điểm xác nhận. Hóa đơn cho thấy tiền trước giảm, tiền giảm, tổng, đã trả và còn phải trả. Không cộng lặp khoản giảm của cả đơn nếu đơn có nhiều giao dịch.

Không nhập số thẻ, CVV, PIN, OTP hoặc thông tin ngân hàng nhạy cảm. Khi demo chỉ thực hành trên dữ liệu giả lập, không chuyển tiền thật. Giao dịch `DEMO` từ bản cũ nếu có vẫn được ghi nhãn lịch sử; không biến thành giao dịch thực. Nhân viên có thể bỏ giao dịch DEMO đang chờ để chọn phương thức mới, không gia hạn giữ phòng.

### 5.4. Lễ tân — tiếp nhận, thanh toán và lưu trú

Đăng nhập `reception@hanani.test` để thực hành tại Hà Nội. Website chuyển đến trang Đặt phòng và chỉ hiển thị nghiệp vụ trong phạm vi địa phương này.

| Bước | Thao tác |
|---|---|
| Tra cứu | Đặt phòng → tìm mã đơn, tên khách hoặc thông tin liên quan → Chi tiết |
| Nhận tiền | Kiểm tra giao dịch chờ → Xác nhận đã nhận tiền → điền đối soát nếu cần → xác nhận |
| Xác nhận đơn | Khi đơn đã thanh toán, nhấn Xác nhận đơn |
| Kiểm tra khách | Nhấn Đã đối chiếu khách sau khi kiểm tra khách và thông tin đặt |
| Check-in | Kiểm tra đúng ngày lưu trú, phòng đang hoạt động và sẵn sàng → Check-in |
| Phát sinh | Trong chi tiết đơn đang lưu trú, ghi nhận dịch vụ hoặc phụ thu; kiểm tra số tiền |
| Thu phần còn lại | Chọn phương thức cho khoản còn thiếu → tạo giao dịch → xác nhận nhận tiền |
| Check-out | Khi đã thanh toán đủ, nhấn Check-out; hệ thống phát hành hóa đơn và chuyển phòng sang cần dọn dẹp |
| Đổi/hủy | Vận hành hoặc chi tiết đơn → Yêu cầu đổi/hủy đơn → Duyệt/Từ chối, nhập lý do |

Vào **Vận hành** để xem phòng, lịch phòng, yêu cầu đổi/hủy, thêm khách tại quầy và tạo đơn tại quầy. Chọn khách và phòng từ danh sách được phép, nhập ngày, số khách và mã giảm giá nếu có. Có thể xem **Lịch sử giao dịch** và **Nhật ký hoạt động** tại Vận hành hoặc menu nhanh.

Lễ tân không được thao tác đơn tại tỉnh khác. Không có phân công hợp lệ hoặc có phân công đồng thời nhiều địa phương sẽ bị chặn nghiệp vụ. Lễ tân được tiếp khách tại các cơ sở cùng địa phương; phân công ca làm/công việc vẫn cần gán nhân viên trực tiếp cho cơ sở.

### 5.5. Quản lý cơ sở — vận hành và quản trị

Đăng nhập `manager@hanani.test` rồi vào **Quản lý** (trang Quản trị), chọn ô chức năng. Popup hiển thị danh sách, chi tiết, nút Thêm mới/Sửa nếu được phép.

| Danh mục | Hướng dẫn thao tác |
|---|---|
| Cơ sở | Xem/sửa thông tin cơ sở được giao; cập nhật ảnh, tiện nghi và chính sách qua các nút tương ứng |
| Loại phòng | Chọn cơ sở, thêm loại phòng, giá và thông tin; thông số diện tích/số giường qua biểu mẫu |
| Phòng | Chọn cơ sở, loại phòng, mã phòng, sức chứa, trạng thái khai thác; quản lý ảnh/tiện nghi |
| Giá theo mùa | Thêm mới → chọn cơ sở, loại phòng, từ ngày, đến ngày, các thứ áp dụng, giá và độ ưu tiên → Lưu. Không chọn thứ = mọi ngày; ngày kết thúc được tính cả ngày đó |
| Dịch vụ | Thêm mới → cơ sở, tên, đơn giá, đơn vị và trạng thái → Lưu |
| Chi phí | Thêm mới → cơ sở, loại chi phí, nội dung, số tiền và ngày ghi nhận → Lưu |
| Ca làm | Thêm mới → cơ sở, nhân viên được phân công, bắt đầu/kết thúc, ghi chú → Lưu |
| Công việc | Thêm mới → cơ sở, nhân viên được phân công, nội dung và trạng thái → Lưu |
| Nhân viên/khách hàng | Tra cứu, tạo hoặc cập nhật theo quyền và chức năng hiện có |
| Đánh giá/khiếu nại | Mở bản ghi, phản hồi hoặc cập nhật kết quả xử lý theo nghiệp vụ |

Chọn một dòng dữ liệu để mở chi tiết hoặc biểu mẫu sửa. Thông báo lỗi sẽ hiển thị nếu dữ liệu không hợp lệ hoặc vượt quyền. Trong **Vận hành**, quản lý lập lịch bảo trì, hoàn tất bảo trì/dọn phòng và theo dõi lưu trú. Phòng vừa trả cần được dọn trước khi bàn giao khách tiếp theo.

**Xóa và Ngừng bán khác nhau:** xóa vĩnh viễn chỉ được phép khi thỏa điều kiện không có lịch sử/liên kết cần bảo toàn. Ngừng bán giữ dữ liệu lịch sử, ngăn đặt mới và có thể mở bán lại; các đơn/lịch liên quan đang hoạt động có thể khiến thao tác bị chặn.

### 5.6. Admin — quản trị toàn chuỗi

Đăng nhập `admin@hanani.test` → **Quản lý**. Admin có phạm vi toàn chuỗi, thực hiện thêm/sửa/duyệt/ngừng hoạt động cơ sở, tài khoản và phân công, cùng các danh mục quản lý ở trên.

- **Nhân viên:** chọn tài khoản → phân công cơ sở. Đối với lễ tân, chỉ gán cơ sở thuộc cùng một địa phương. Muốn chuyển sang địa phương khác, gỡ phân công cũ rồi gán mới.
- **Khuyến mãi:** thêm/sửa mã, loại giảm, giá trị, điều kiện đơn, thời gian, giới hạn và trạng thái. Đơn mới lưu mã đã áp dụng; thay đổi mã sau này không đổi snapshot lịch sử của đơn mới.
- **Giao dịch:** xem toàn chuỗi, lọc theo mã đơn/khách, trạng thái, phương thức và mã giảm giá; mở chi tiết và xác nhận giao dịch chờ nếu có quyền.
- **Hoàn tiền:** kiểm tra yêu cầu, duyệt/từ chối, hoàn tất theo quy trình. Đây là ghi nhận thủ công, không tự chuyển tiền qua ngân hàng.
- **Nhật ký:** xem hoạt động toàn hệ thống, gồm các vai trò và tác vụ tự động đã ghi nhận.
- **Báo cáo:** chọn khoảng ngày và phạm vi cơ sở (nếu muốn), nhấn Xem báo cáo. Ngày kết thúc của bộ lọc là mốc không bao gồm; ví dụ xem tháng 12 thì chọn từ 01/12 đến 01/01 năm sau.

### 5.7. Phân quyền xem thông tin

| Quyền | Khách hàng | Lễ tân | Quản lý | Admin |
|---|---|---|---|---|
| Xem đơn và giao dịch | Đơn cá nhân | Tỉnh phụ trách | Cơ sở phụ trách | Toàn chuỗi |
| Xem mã giảm giá/người xác nhận của đơn được phép | Có | Có | Có | Có |
| Xác nhận nhận tiền | Không | Theo phạm vi | Theo phạm vi | Có |
| Xem nhật ký nội bộ | Không | Của mình và khách trong phạm vi | Của mình và cấp dưới trong phạm vi | Toàn bộ |
| Quản trị dữ liệu | Không | Nghiệp vụ được giao | Cơ sở phụ trách | Toàn chuỗi |
| Báo cáo | Không | Không | Cơ sở phụ trách | Toàn chuỗi |

Quyền xem tên người thực hiện trong timeline nội bộ còn phụ thuộc cấp bậc/phạm vi; dữ liệu thanh toán của chính đơn có thể hiển thị người xác nhận cho chủ đơn. Dữ liệu lịch sử thiếu người hoặc thời điểm được ghi "Chưa ghi nhận", không tự tạo lại thông tin.

## 6. Quy trình demo khi bảo vệ

Nên dùng một đơn mới tại Hà Nội với ngày nhận là hôm nay và trả sau đó, chọn phòng còn trống. Chuẩn bị trước mật khẩu khách, lễ tân, quản lý và Admin từ CSV. Không cần thay đổi đồng hồ máy tính.

1. Khách tìm Homestay, xem ảnh, chọn phòng và tính giá với `HANANI10`.
2. Khách xác nhận giữ chỗ, chọn tiền mặt hoặc chuyển khoản, gửi yêu cầu thanh toán.
3. Lễ tân Hà Nội đăng nhập, xác nhận đã nhận tiền trong chi tiết đơn. Kiểm tra người và thời gian xác nhận, mã ưu đãi.
4. Lễ tân xác nhận đơn, đối chiếu khách, check-in đúng ngày.
5. Ghi dịch vụ có sẵn của cơ sở, kiểm tra khoản phải trả; tạo và xác nhận giao dịch phần còn thiếu.
6. Check-out, mở hóa đơn, kiểm tra phòng chuyển sang dọn dẹp.
7. Quản lý xác nhận dọn xong và xem báo cáo cơ sở.
8. Admin xem giao dịch, nhật ký và báo cáo toàn chuỗi. Thử đăng nhập lễ tân địa phương khác để kiểm tra đơn Hà Nội không xuất hiện.

Để trình diễn nhanh hóa đơn đã lập hoặc lịch sử, có thể mở đơn mẫu hoàn thành. Để demo check-in, luôn kiểm tra ngày lưu trú thực tế của đơn. Không hứa chắc một đơn mẫu chờ thanh toán vẫn còn hiệu lực sau khi đã khởi động lâu.

### Trạng thái nghiệp vụ

```mermaid
stateDiagram-v2
    [*] --> PENDING_PAYMENT
    PENDING_PAYMENT --> PAID: Xác nhận nhận tiền
    PAID --> CONFIRMED: Xác nhận đơn
    CONFIRMED --> CHECKED_IN: Xác thực và nhận phòng
    CHECKED_IN --> COMPLETED: Thanh toán đủ và trả phòng
    PENDING_PAYMENT --> CANCELLED: Hủy hoặc hết hạn
    PAID --> CANCELLED: Hủy hợp lệ
    CONFIRMED --> CANCELLED: Hủy hợp lệ
    CONFIRMED --> NO_SHOW: Không đến theo điều kiện
```

| Đối tượng | Trạng thái |
|---|---|
| Đơn đặt | `PENDING_PAYMENT`, `PAID`, `CONFIRMED`, `CHECKED_IN`, `COMPLETED`, `CANCELLED`, `NO_SHOW` |
| Phòng | `AVAILABLE`, `RESERVED`, `OCCUPIED`, `CLEANING`, `MAINTENANCE` |
| Thanh toán | `PENDING`, `SUCCESS`, `FAILED`, `REFUNDING`, `REFUNDED` (hoàn một phần có thể về SUCCESS) |

Ba đối tượng có trạng thái độc lập. Lịch đặt tương lai không đồng nghĩa phòng đang có khách. Chính sách mặc định và điều kiện chuyển trạng thái xem `app/domain.py`, `app/main.py` và [quy tắc nghiệp vụ](docs/BUSINESS-RULES.md).

## 7. Cơ sở dữ liệu và mã nguồn

```text
HANANI-HOMES/
├── app/
│   ├── asgi.py                  # Điểm khởi chạy Uvicorn
│   ├── main.py                  # API chính, đặt phòng, thanh toán, lưu trú
│   ├── auth.py                  # Xác thực, vai trò, phạm vi
│   ├── domain.py                # Quy tắc giá, trạng thái, hóa đơn
│   ├── admin.py                 # API quản trị, nhân viên, cơ sở
│   ├── catalog.py               # Danh mục, hình ảnh, cơ sở/phòng
│   ├── offers.py                # Tìm kiếm và đề xuất phòng
│   ├── normalized.py            # Giá đêm, lưu trú, dòng hóa đơn
│   ├── activity.py              # Nhật ký và chi tiết giao dịch
│   ├── reports.py               # Báo cáo BC01–BC24
│   ├── db.py                    # Transaction và migration
│   ├── seed.py                  # Danh mục/tài khoản khởi tạo
│   ├── demo_data.py             # Khách và đơn mẫu
│   ├── demo_credentials.py      # Mật khẩu demo riêng
│   └── static/
│       ├── index.html           # Khung website
│       ├── style.css            # Giao diện Wine Collection
│       ├── app.js               # Điều hướng, popup, gọi API
│       └── images/              # 199 ảnh gốc tích hợp
├── migrations/                 # SQL migration 001–008 và biến thể DB
├── scripts/                    # Seed, sao lưu, kiểm tra schema, browser test
├── tests/                      # Unit, integration, nghiệp vụ
├── docs/                       # Đặc tả, thiết kế, truy vết, hướng dẫn
├── evidence/                   # Minh chứng kiểm thử đã lưu
├── data/                       # Sinh khi chạy: DB và CSV mật khẩu
├── .github/workflows/ci.yml     # Cấu hình CI
├── requirements.txt
├── requirements-dev.txt
├── start-windows.ps1
├── Dockerfile
├── docker-compose.yml
└── README.md
```

SQLite mặc định: `data/hanani.db`. Các bảng vận hành chính gồm `users`, `properties`, `rooms`, `bookings`, `booking_rooms`, `allocations`, `payments`, `invoices`, `audit` và các bảng nghiệp vụ liên quan. Những bảng chi tiết bổ sung gồm `chinh_sach`, `gia_dem_da_chot`, `luu_tru`, `dong_hoa_don`. Migration bảo toàn dữ liệu, snapshot giá và chính sách của đơn; trigger SQLite kiểm tra trùng lịch và các ràng buộc tài chính đã triển khai.

**Không chạy file SQL thiết kế gốc đè lên `data/hanani.db`.** SQL/ERD tham chiếu dùng 48 bảng tên tiếng Việt và khóa INTEGER, còn ứng dụng dùng schema tương thích có UUID/tên tiếng Anh. Xem `docs/SCHEMA-MAPPING-019.csv` để đối chiếu, không khẳng định hai schema giống hoàn toàn.

### API chính để giải thích khi bảo vệ

| API | Trách nhiệm |
|---|---|
| `POST /api/auth/login` | Xác thực và cấp phiên |
| `GET /api/catalog/offers` | Tìm lựa chọn lưu trú phù hợp |
| `POST /api/bookings/quote` | Tính giá và kiểm tra ưu đãi |
| `POST /api/bookings` | Tạo đơn và giữ phòng |
| `POST /api/staff/walk-in` | Đặt phòng tại quầy |
| `GET /api/bookings/{bid}` | Chi tiết đơn theo quyền |
| `POST /api/bookings/{bid}/payments` | Tạo giao dịch chờ |
| `POST /api/payments/{pid}/success` | Nhân viên xác nhận nhận tiền |
| `POST /api/bookings/{bid}/actions/{action}` | Xác nhận đơn, xác thực khách, check-in/out, hủy, no-show |
| `POST /api/bookings/{bid}/changes` | Gửi yêu cầu đổi/hủy |
| `GET /api/transactions` | Tra cứu giao dịch trong phạm vi |
| `GET /api/activity` | Nhật ký theo quyền |
| `GET /api/reports` | Báo cáo theo thời gian và cơ sở |

Xem đầy đủ API thực tế tại Swagger `/docs`. Khi bảo vệ, đối chiếu message Sequence Diagram với thao tác trong Class Diagram và API/hàm thực tế; tên lớp UML có thể không trùng tên module/hàm Python.

## 8. Cập nhật và sao lưu

### 8.1. Cập nhật từ v0.2.2

Dùng gói `HANANI-HOMES-v0.2.3-UPDATE.zip` nếu cần giữ DB hiện có. Dừng website (`Ctrl+C`), sao lưu, giải nén UPDATE rồi mở PowerShell tại thư mục `HANANI-023-UPDATE`:

```powershell
powershell -ExecutionPolicy Bypass -File .\update-windows.ps1 -ProjectPath "D:\HANANI-HOMES-v0.2.2-FULL\HANANI-HOMES"
```

Nhập `YES` nếu được yêu cầu. Thay đường dẫn bằng thư mục dự án cũ thực tế. Khởi động lại bằng `start-windows.ps1` tại dự án đã cập nhật, nhấn `Ctrl+F5` trên trình duyệt. v0.2.3 không có migration mới; script thay các file mã nguồn, không ghi đè ảnh hoặc CSV mật khẩu. Không dùng bản FULL như bản cập nhật đè tùy tiện; bản FULL chạy độc lập không tự chuyển DB từ thư mục cũ.

### 8.2. Sao lưu SQLite

Tại thư mục dự án, chọn tên file sao lưu mới chưa tồn tại:

```powershell
.\.venv\Scripts\python.exe scripts/backup.py backup backups/snapshot.db
```

Khôi phục chỉ khi cần thiết: dừng server hoàn toàn, giữ bản DB hiện tại (và các file `-wal`/`-shm` nếu còn) ở vị trí an toàn; đích `data/hanani.db` phải chưa tồn tại. Sau đó:

```powershell
.\.venv\Scripts\python.exe scripts/backup.py restore backups/snapshot.db --offline
```

Script kiểm tra integrity và khóa ngoại, không ghi đè file đích. Bảo quản CSV mật khẩu đúng với DB sao lưu. Nếu dùng DB tùy chỉnh/PostgreSQL, cần quy trình backup phù hợp riêng. `scripts/backup_daily.py` có thể dùng với Task Scheduler/cron; chưa thiết lập lịch tự động trên máy người dùng.

## 9. Kiểm thử

### 9.1. Chạy kiểm thử

Tại thư mục dự án, cài thêm thư viện phát triển:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

Kiểm tra cú pháp JavaScript nếu đã cài Node.js:

```powershell
node --check app/static/app.js
```

### 9.2. Kết quả đã ghi nhận trong gói v0.2.3

| Minh chứng | Kết quả lưu trong gói |
|---|---|
| `evidence/pytest-023.txt` | 69 passed trong 75,00 giây |
| `evidence/pytest-targeted-023.txt` | 9 passed (nhóm kiểm thử liên quan) |
| `evidence/pytest-assets-023.txt` | 2 passed |
| `evidence/syntax-023.txt` | Kiểm tra cú pháp JS đạt |
| `evidence/browser-023.txt` | Khách chọn 4 phương thức, mã giảm giá; nhân viên xác nhận, biên nhận giữ dữ liệu |
| `evidence/upgrade-023.txt` | Bảo toàn DB v0.2.2 thử nghiệm: 30 tài khoản, 21 đơn, 18 giao dịch, 6 hóa đơn; integrity ok, không lỗi FK |

Đây là minh chứng đã có trong bản ZIP, không phải một lần chạy lại khi viết README. Không cộng các nhóm test con vào 69 để tính tổng. Chưa xác nhận toàn bộ 159 nghiệp vụ, chưa kiểm thử trực tiếp PowerShell Windows/PostgreSQL ở bản này; trình duyệt được kiểm tra trong môi trường Chromium thử nghiệm, không phải nghiệm thu E2E mọi thiết bị.

Các file Test Design/Test Report đã bàn giao cho v0.1.6 là tài liệu lịch sử; cần cập nhật theo v0.2.3 trước khi nộp nếu dùng làm báo cáo kiểm thử hiện hành.

## 10. Thiết kế Figma và tài liệu

- [Figma HANANI HOMES](https://www.figma.com/design/zkb1j39MBJRiE3avOEocmI): thiết kế đã tạo; bản trực tuyến chưa xác minh đầy đủ ảnh gốc và popup.
- Gói riêng `HANANI-Figma-v023-IMPORT.zip`: 145 trạng thái giao diện trích xuất, 199 ảnh gốc và plugin nhập lớp chỉnh sửa được. Giải nén, mở Figma Desktop với quyền chỉnh sửa, vào **Plugins → Development → Import plugin from manifest...**, chọn `plugin/manifest.json`; chạy plugin **HANANI HOMES — Import v0.2.3**, chọn `HANANI-layout.json` và nhóm cần nhập. Bật thư viện ảnh một lần, tránh nhập trùng.
- Gói riêng `HANANI-Figma-v023-REFERENCE.zip`: mở `index.html` sau khi giải nén để xem ảnh chụp website. Chưa xác minh plugin trực tiếp trên Figma Desktop, chưa hoàn thành prototype và không cam kết giống từng pixel.

| Tài liệu trong dự án | Nội dung |
|---|---|
| [docs/TRACEABILITY.csv](docs/TRACEABILITY.csv) | Ma trận truy vết 159 yêu cầu; cần rà soát cập nhật theo triển khai mới |
| [docs/BUSINESS-RULES.md](docs/BUSINESS-RULES.md) | 18 quy tắc nghiệp vụ |
| [docs/SCHEMA-MAPPING-019.csv](docs/SCHEMA-MAPPING-019.csv) | Ánh xạ schema thiết kế sang schema thực tế |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Kiến trúc tổng quan, tài liệu nền |
| [docs/UPGRADE-0.2.3.md](docs/UPGRADE-0.2.3.md) | Thay đổi thanh toán mới nhất |
| `docs/reference-2026-12-06/` | DOCX nghiệp vụ, PDF ERD/Class Diagram, SQL gốc |
| `project-archify.html` | Bản phân tích kiến trúc lịch sử v0.1.3, chưa đồng bộ v0.2.3 |

Trước khi bảo vệ, mở sẵn website, sơ đồ gốc Draw.io/PlantUML của nhóm (PDF chỉ là tài liệu tham chiếu), báo cáo, SQL, file Figma và các minh chứng kiểm thử. Mỗi thành viên cần giải thích được chính phần mình làm, quan hệ lớp/bảng và message tương ứng với phương thức hoặc API; không chỉ học thuộc định nghĩa.

## 11. Xử lý lỗi thường gặp

| Vấn đề | Cách xử lý |
|---|---|
| Không nhận `python` hoặc `py` | Kiểm tra `python --version`/`py --version`; cài Python đúng phiên bản và mở lại PowerShell |
| PowerShell chặn script | Chạy đúng lệnh `powershell -ExecutionPolicy Bypass -File .\start-windows.ps1` tại thư mục dự án; không cần đổi policy toàn máy |
| Cài thư viện thất bại | Kiểm tra Internet, Python, đọc thông báo pip; chạy lại sau khi xử lý lỗi |
| Không mở được website | Kiểm tra Uvicorn còn chạy và truy cập đúng `http://127.0.0.1:8000` |
| Cổng 8000 đang được dùng | Dừng server cũ hoặc chạy thủ công Uvicorn với `--port 8001`, mở `http://127.0.0.1:8001` |
| Không thấy CSV mật khẩu | Kiểm tra thư mục `data/`, log khởi tạo; DB cũ có thể chưa có CSV hoặc mật khẩu đã đổi. Không seed/xóa DB bừa bãi |
| Không đủ 20 đơn mẫu | Kiểm tra seed/log và phòng còn trống. Với DB hiện có có thể chạy `start-windows.ps1 -DemoData` để bổ sung phần thiếu |
| Sai mật khẩu demo | Mở CSV của đúng thư mục/DB đang chạy, dùng mật khẩu mới nếu đã đổi; không dùng mật khẩu chung từ bản cũ |
| Không thấy nút xác nhận tiền | Kiểm tra vai trò, phạm vi và giao dịch có đang chờ xác nhận không; khách hàng không có quyền xác nhận |
| Không check-in được | Kiểm tra đơn đã xác nhận, đã đối chiếu khách, đúng ngày lưu trú và phòng sẵn sàng |
| Không check-out được | Kiểm tra khoản còn thiếu; ghi nhận và xác nhận thanh toán trước |
| Mã giảm giá bị từ chối | Kiểm tra mã, thời gian, giá trị tối thiểu, giới hạn sử dụng và điều kiện đơn |
| Lễ tân không thấy đơn tỉnh khác | Đây là quy tắc phân quyền, không phải lỗi. Dùng đúng tài khoản địa phương hoặc Admin |
| Vẫn thấy giao diện bản cũ | Dừng/chạy đúng thư mục đã cập nhật, nhấn `Ctrl+F5` |

Nếu cần đặt lại mật khẩu các tài khoản demo nhận diện được, dừng server, sao lưu, rồi chạy ` .\.venv\Scripts\python.exe scripts/reset_demo_passwords.py ` và xác nhận `YES`. Công cụ sẽ thu hồi phiên cũ và xuất CSV mới; không dùng để đổi tùy tiện mật khẩu khách hàng tự đăng ký. Xem `docs/CREDENTIALS-0.1.8.md`.

## 12. Giới hạn và hướng phát triển

- Chưa nghiệm thu đầy đủ 159 nghiệp vụ; còn khác biệt giữa ERD/SQL thiết kế và schema triển khai. Vai trò cố định, chưa có hệ thống quản trị quyền động đầy đủ.
- Thanh toán POS, chuyển khoản và hoàn tiền mới là đối soát/ghi nhận thủ công; chưa tích hợp VNPay/MoMo, webhook hay hóa đơn điện tử.
- Đổi lịch tự động hiện giới hạn ở trường hợp không chênh lệch giá và không có ưu đãi; cần kiểm tra phòng còn trống. Chính sách hủy, thuế/phí và các điều kiện lưu trú nâng cao cần hoàn thiện.
- Email SMTP chưa xác minh gửi thật, chat tải lại dữ liệu chứ chưa WebSocket; nhật ký chưa phải hệ thống audit bảo mật toàn diện.
- Báo cáo doanh thu dựa trên hóa đơn cuối kỳ; công suất lịch sử là ước tính, chưa phải báo cáo kế toán đã nghiệm thu. Dữ liệu mẫu được tính trong thống kê.
- Cần kiểm thử Windows/PostgreSQL, E2E, tải lớn, bảo mật, triển khai HTTPS, quản lý bí mật và dữ liệu cá nhân trước môi trường sản xuất.
- Hình ảnh dùng cho đồ án; cần rà soát nguồn, quyền sử dụng trước khi công bố thương mại. Không tuyên bố giấy phép phân phối ảnh hoặc mã nguồn nếu nhóm chưa xác định.

## 13. Khai báo sử dụng AI

Trong quá trình xây dựng đề tài HANANI HOMES, nhóm có sử dụng ChatGPT để hỗ trợ tổng hợp yêu cầu, phân tích và thiết kế UML/ERD (bao gồm hỗ trợ sinh mã sơ đồ), thiết kế SQL, xây dựng và sửa mã Frontend/Backend, dữ liệu mẫu, thiết kế/chuyển giao diện Figma, xây dựng ca kiểm thử và tài liệu hướng dẫn.

Các nội dung do AI hỗ trợ cần được thành viên phụ trách kiểm tra, đối chiếu với sơ đồ, yêu cầu và mã nguồn thực tế. Chỉ sử dụng kết quả kiểm thử có minh chứng; không trình bày nội dung chưa kiểm chứng là đã hoàn thành. Nhóm chịu trách nhiệm về sản phẩm và nội dung báo cáo nộp, đồng thời cần ghi rõ phạm vi dùng AI trong báo cáo theo yêu cầu của giảng viên.

---

**HANANI HOMES — Nhóm 1, đồ án Công nghệ phần mềm.**
