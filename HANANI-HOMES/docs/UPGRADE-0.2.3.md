# v0.2.3 — Xác nhận đã nhận tiền

- Chỉ tạo giao dịch mới bằng CASH, CARD, BANK_TRANSFER, OTHER. API từ chối DEMO, VNPay và MoMo.
- Khách hàng chọn phương thức và gửi yêu cầu; nhân viên có quyền operate trong phạm vi cơ sở xác nhận sau khi đối soát. Không tích hợp POS/ngân hàng thật.
- Nút xác nhận ở chi tiết đơn, chi tiết giao dịch và bảng giao dịch. Popup xác nhận lấy tên tài khoản đăng nhập, không cho chọn người khác. Thời gian từ máy chủ (UTC, hiển thị GMT+7). Lặp lại xác nhận không ghi đè người/thời điểm ban đầu.
- Biên nhận hiển thị tên/vai trò người xác nhận cho người có quyền xem đơn, kể cả khách sở hữu đơn; quyền xem nhật ký nội bộ vẫn theo cấp bậc và phạm vi. Dữ liệu cũ thiếu người xác nhận hiện Chưa ghi nhận.
- Mã giảm giá và số tiền giảm lấy từ snapshot đơn. Không tự thêm mã cho đơn cũ. Dữ liệu khởi tạo mới có các phương thức mẫu và ví dụ HANANI10 khi đủ điều kiện; đây là dữ liệu đồ án, không phải tiền thực nhận. Các giao dịch DEMO cũ được giữ nguyên và ghi rõ dữ liệu thử nghiệm cũ. Nhân viên có thể bỏ yêu cầu DEMO đang chờ trong chi tiết đơn để chọn phương thức mới, không đổi thời hạn giữ chỗ.
- Không có migration mới. Gói cập nhật chỉ chép các tệp mã nguồn, kiểm tra hash và sao lưu. Dừng server trước khi chạy update-windows.ps1; khởi động lại và Ctrl+F5. Không nạp lại dữ liệu nếu đã có DB.
- Các kịch bản browser cũ là minh chứng lịch sử; kịch bản mới scripts/browser_receipt_023.py. Không sử dụng bản đồ án với dữ liệu demo để thu tiền thật hoặc triển khai công khai.
