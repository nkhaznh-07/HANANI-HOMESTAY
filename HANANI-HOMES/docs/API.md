# REST API
Base `/api`. OpenAPI/Swagger được sinh tự động ở `/docs` và `/openapi.json`. Đăng nhập POST `/auth/login` với identifier + password, sau đó gửi `Authorization: Bearer <token>`. Mọi endpoint bảo vệ đều kiểm tra session hiện hành, quyền hoặc phạm vi dữ liệu.

- GET `/properties`, `/availability`: tra cứu công khai.
- POST `/bookings/quote`, `/bookings`: tính giá và giữ phòng. GET `/bookings`, `/bookings/{bid}`: danh sách/chi tiết.
- POST `/bookings/{bid}/payments`: tạo thanh toán. POST `/payments/{pid}/success` hoặc `/failure`: xác nhận thủ công/demo có phân quyền.
- POST `/bookings/{bid}/actions/{action}`: confirm, verify, check-in, check-out, cancel, no-show.
- POST `/bookings/{bid}/charges`: thêm dịch vụ/phụ thu.
- `/bookings/{bid}/messages`, `/review`, `/changes`, `/complaints`: tương tác.
- GET/POST `/manage/{resource}`, PATCH `/manage/{resource}/{id}`: bảng dữ liệu allowlist. Xem app/admin.py và UI mẫu JSON.
- `/staff/users`, `/staff/rooms`, `/staff/calendar`, `/staff/maintenance`, `/staff/rooms/{rid}/clean`, `/staff/reviews`: vận hành.
- GET `/admin/refunds`, POST `/admin/refunds/{rid}/{decision}`: duyệt/hoàn. GET `/admin/transactions`, `/admin/audit`.
- GET `/reports?start=YYYY-MM-DD&end=YYYY-MM-DD&property_id=`: BC01–BC24; end exclusive.

Ví dụ payload đặt phòng (chọn ngày tương lai):
```json
{"property_id":"demo-hanoi","check_in":"2027-01-10","check_out":"2027-01-12","rooms":[{"room_id":"demo-hanoi-double1","guests":2}],"promo":"HANANI10"}
```
Mã lỗi: 400 dữ liệu không hợp lệ, 401 xác thực, 403 quyền, 404 không tìm thấy, 409 xung đột, 422 DTO, 503 cổng thanh toán chưa tích hợp.
