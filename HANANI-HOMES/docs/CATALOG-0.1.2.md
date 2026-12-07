# HANANI HOMES — Wine Collection 0.1.2

## Danh mục và nghiệp vụ mới
- 7 địa phương theo yêu cầu: Hà Giang, Hà Nội, Ninh Bình, Huế, Đà Lạt, Đồng Tháp, Hồ Chí Minh. Tên địa điểm là nhãn du lịch của dự án.
- 49 cơ sở demo, mỗi địa phương 3 cơ sở thuê từng phòng và 4 cơ sở nguyên căn. Hai ID cũ `demo-hanoi`, `demo-dalat` được giữ để tương thích dữ liệu.
- Mỗi cơ sở thuê phòng mới có 2 phòng nhỏ (2 khách) và 2 phòng lớn (4 khách). Nguyên căn có một đơn vị tồn kho độc quyền (10 khách), không cho thuê phòng lẻ đồng thời. Các sức chứa, tiện nghi, giá và địa chỉ là cấu hình demo, không phải thông tin xác nhận ngoài đời.
- Người lớn và trẻ em đều tính vào sức chứa, mỗi phòng cần ít nhất một người lớn. Chưa có bảng giá riêng cho trẻ em. Giá theo đêm, giá nguyên căn áp dụng cho toàn căn; chính sách giá cũ của hai cơ sở được giữ.
- API `/api/catalog/options`, `/api/catalog/offers` bổ sung bộ lọc theo danh sách, nhóm tiện nghi, phân bổ khách, số phòng nhỏ/lớn và giá. Khi thuê nguyên căn không áp dụng bộ lọc số phòng. Khi tìm tất cả, số phòng chỉ áp dụng cho nhóm thuê phòng. Booking Engine kiểm tra lại lịch và sức chứa trước khi tạo đơn; DB chống đặt trùng trên từng đơn vị tồn kho.
- 33 tiện nghi demo theo 5 nhóm; quản lý có thể cập nhật trường amenities trong phạm vi được phân công. Tiện nghi tìm kiếm hiện theo cơ sở, không cam kết mỗi phòng lẻ có tất cả tiện nghi chung.
- Migration 003 bổ sung rental_type, gallery, room_size, adults, children. Đơn đặt trước đây không có tuổi khách giữ nguyên dữ liệu, trường adults/children có thể null. Không xóa tài khoản, giao dịch hoặc phân công cũ; Admin cần phân công thêm nhân viên cho các cơ sở mới. Tài khoản demo dùng quyền như bản cũ.

## Hình ảnh — kiểm tra nguồn thật
ZIP `HANANI-IMAGES-191-PACKAGE.zip` đính kèm chứa 190 lối tắt Internet `.url` và một logo PNG, KHÔNG có file ảnh Homestay. Logo đã được tích hợp. Không tải hoặc nhúng trực tiếp các URL chưa xác minh. Thông tin nguồn được giữ ở `app/catalog_manifest.json` để tham khảo.

Hiện mỗi cơ sở có 4 vị trí gallery, mỗi địa phương 4 vị trí gallery (196 + 28). Những vị trí chưa có ảnh thật hiển thị SVG minh họa từ bản cũ, có nhãn rõ ràng. Không coi đó là ảnh chụp thật hoặc ảnh riêng biệt của 49 căn. 8 vị trí banner/dịch vụ cũng được hỗ trợ nhập file (ảnh dùng chung chưa có trong ZIP; chưa có khu vực hiển thị dịch vụ chuyên biệt). Tổng danh mục nhập ảnh là 233 file gồm logo. Hình ảnh thật phải được cấp phép, duyệt nội dung và tính nhất quán trước khi sử dụng.

### Đưa ảnh thật vào dự án
Sao chép ảnh vào ZIP hoặc thư mục như sau, dùng JPG/PNG/WebP:
```
HANANI-IMAGES/
  HA-GIANG/HG01/01.jpg ... 04.jpg
  HA-NOI/HN01/01.jpg ... 04.jpg
  ...
  DESTINATIONS/HA-GIANG/01.jpg ... 04.jpg
  DESTINATIONS/HA-NOI/01.jpg ... 04.jpg
  ...
  LOGO/logo.png
```
Căn thuê phòng: 01 toàn cảnh, 02 phòng nhỏ, 03 phòng lớn, 04 cảnh quan. Căn nguyên căn: 01 toàn cảnh, 02 phòng khách, 03 phòng ngủ, 04 cảnh quan. Gói 191 cũ dùng 08 cho ảnh cảnh quan nguyên căn, importer tự ánh xạ 08 -> 04; 06 của căn thuê phòng cũ cũng có thể ánh xạ sang 04. Tên ảnh `DESTINATIONS/ha-giang.jpg` ánh xạ tới ảnh địa phương đầu tiên. Không dùng `.url` thay ảnh.

Tại thư mục dự án (đã khởi tạo môi trường):
```powershell
.\.venv\Scripts\python.exe scripts/import_images.py "D:\HANANI-IMAGES-DOWNLOADED.zip"
```
Chương trình kiểm tra định dạng, kích thước, tối ưu ảnh, bỏ qua file không phải ảnh, không ghi đè trừ khi thêm `--replace`. Ảnh gallery nhập xong được nhận diện tự động (tải lại trang). Không cần seed lại hoặc sửa DB thủ công.

## Kiểm thử và phạm vi
- 37 bài pytest đạt trên SQLite, gồm 31 bài cũ (2 kỳ vọng thay đổi theo phiên bản/danh mục) và 6 bài mới.
- Đã chạy nâng cấp database thực tế từ v0.1.1: 5 tài khoản, 3 phân công, 1 đơn và allocation còn nguyên, đăng nhập được, khởi động lại không nhân đôi 49 cơ sở.
- Node --check và Python compileall đạt. Chưa kiểm thử trình duyệt E2E, PostgreSQL, Docker hoặc PowerShell trên Windows trong lần này. VNPay/MoMo thật vẫn chưa cấu hình. Không tuyên bố hoàn thành toàn bộ 159 yêu cầu.
