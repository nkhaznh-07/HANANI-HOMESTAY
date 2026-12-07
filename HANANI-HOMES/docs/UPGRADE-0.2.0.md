# HANANI HOMES 0.2.0 — Minh bạch giao dịch và nhật ký

## Thao tác
- Khách hàng: Đặt phòng → Chi tiết → Chi tiết thanh toán, Hoàn tiền và Lịch sử xử lý đơn đặt phòng. Chỉ xem đơn của mình.
- Nhân viên: menu ba gạch → Nghiệp vụ → Giao dịch / Nhật ký hoạt động; cũng có lối tắt ở Vận hành. Quản lý/Admin có lối tắt trong Quản lý.
- Giao dịch chuyển khoản: nhân viên xác nhận sau khi đối soát, có thể nhập tên ngân hàng/kênh và mã giao dịch đối soát (không nhập số tài khoản, PIN, OTP hoặc thông tin thẻ). Phương thức DEMO được ghi rõ là mô phỏng. Mã giao dịch nội bộ và mã đối soát là hai trường riêng.
- Ngày giờ lấy từ máy chủ, lưu UTC có múi giờ và hiển thị Việt Nam (GMT+7) đến giây. Thời điểm thanh toán là thời điểm hệ thống ghi nhận thành công, không phải thời điểm ngân hàng xử lý nếu chưa có tích hợp. Kết quả thất bại không được ghi thành thời gian đã trả tiền. Hoàn tiền ghi riêng thời điểm yêu cầu, duyệt/từ chối, hoàn tất.

## Quyền
- Nhật ký chung: khách hàng không truy cập. Lễ tân xem thao tác của mình và khách hàng thuộc tỉnh/thành phụ trách. Quản lý xem thao tác của mình và cấp dưới trong cơ sở được phân công. Admin xem toàn bộ, bao gồm hệ thống và bản ghi cũ; phân trang 100 mục trên giao diện.
- Các sự kiện không gắn cơ sở chỉ hiển thị cho chính nhân viên thực hiện, Admin, hoặc cấp trên có toàn bộ phạm vi nhân viên đã ghi nhận khi thực hiện. Không công khai nhật ký đăng nhập của khách không có phạm vi cơ sở.
- Chi tiết giao dịch và tiến trình đơn là dữ liệu nghiệp vụ: mọi vai trò có quyền đối với đơn được xem mốc thời gian và phương thức. Tên người thao tác chỉ hiển thị cho chính họ, cấp trên hoặc Admin. Với cấp trên/ngang quyền khác, hiển thị vai trò thay vì tên trong timeline mới. Thông tin chi tiết nội bộ chỉ Admin được xem; không ghi mật khẩu/mã xác thực vào nhật ký mới.
- Ghi các thao tác nghiệp vụ thành công; không phải audit toàn bộ lượt xem, thao tác chuột hay log bảo mật đầy đủ của yêu cầu thất bại. Hệ thống giữ quy tắc phân quyền v0.1.9.

## Migration
006 thêm thông tin người thực hiện, vai trò, phạm vi tại thời điểm ghi nhận và liên kết đơn vào bảng audit; thêm kênh và mã đối soát vào payments. 007 SQLite khóa hai trường đối soát sau thành công. Backfill liên kết đơn bằng quan hệ thực tế; không suy diễn vai trò/tên tại thời điểm cũ. Các mốc cũ lấy từ bản ghi có sẵn (ghi rõ dữ liệu lịch sử); nếu không có thì hiển thị Chưa ghi nhận. Không chỉnh lại giá, ngày đặt, thanh toán hay mật khẩu đã lưu. Dữ liệu demo chỉ là mô phỏng; không sinh nhân viên xử lý giả cho giao dịch cũ.

Cập nhật: dừng server, giải nén UPDATE, chạy update-windows.ps1 với ProjectPath của v0.1.9, nhập YES, rồi start-windows.ps1. Script kiểm tra SHA-256 và sao lưu SQLite, không ghi đè ảnh hay data/demo-accounts.csv. Nếu dùng DATABASE_URL riêng, sao lưu thủ công trước. Bản FULL cài mới tự seed 20 đơn và 30 tài khoản như trước.

## Kiểm chứng và giới hạn
61 pytest đạt (57 cũ + 4 mới); migration từ database v0.1.9 thực tế hai lần giữ nguyên cột cũ ở 30 users, 20 bookings, 17 payments, 6 invoices, 8 assignments, 20 audit. Chromium kiểm tra giao diện với API TestClient qua cầu nối (không kiểm tra tải ảnh/mạng). Chưa chạy PowerShell trên Windows hoặc PostgreSQL. VNPay/MoMo chưa tích hợp thật. Tài liệu Archify v0.1.3 chưa được làm mới.
