# Wine Edition 0.1.1 — nâng cấp giao diện

- Chủ đạo: Wine #721F36, Deep Wine #471326, Rose #F8E9ED, Champagne #D5B17B, Ivory #FBF7F2.
- Trang chủ có hero minh họa, thẻ cơ sở lấy từ API, thẻ phòng lấy từ availability, bố cục tìm kiếm mới; ảnh lưu offline trong app/static/images.
- Trang đăng nhập/đăng ký hai cột, bảng nghiệp vụ có nhãn màu trạng thái, thẻ báo cáo có kiểu chữ và thanh công suất, hỗ trợ màn hình hẹp và giảm chuyển động theo thiết lập thiết bị.
- 7 tranh SVG kiến trúc/nội thất tự vẽ + 1 favicon. Đây là hình minh họa, không phải ảnh chụp cơ sở HANANI. Không tải ảnh stock từ Internet vì môi trường không truy cập được nguồn ảnh.
- Trường `image` có sẵn của cơ sở và loại phòng được sử dụng nếu chứa URL HTTPS hoặc đường dẫn `/static/images/tên-file`. API availability bổ sung trường `room_image`; không thay đổi schema, database hoặc quy tắc booking.
- Quản lý ảnh: vào Quản lý → Cơ sở hoặc Loại phòng → Sửa, cập nhật JSON `{"image":"/static/images/ten-anh.jpg"}` sau khi đặt ảnh vào app/static/images; hoặc URL HTTPS trực tiếp. Ảnh lỗi tải sẽ rơi về ảnh minh họa. Không bổ sung upload file mới trong phiên bản này.
- Kiểm thử: 31 bài pytest đạt (xem evidence/pytest-wine.txt), cú pháp JS và phân tích CSS cấp stylesheet đạt. Chromium bị chặn điều hướng bởi môi trường (`ERR_BLOCKED_BY_ADMINISTRATOR`); chưa xác nhận hiển thị E2E trên trình duyệt thực tế. Không tuyên bố đã kiểm tra responsive trực quan.
- Khi nâng cấp từ 0.1.0, dùng gói patch để giữ nguyên data/hanani.db và .venv. Dừng server trước khi cập nhật. Không chạy seed lại; khởi động server và Ctrl+F5 trình duyệt.
