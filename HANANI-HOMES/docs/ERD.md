# ERD (logic)
```mermaid
erDiagram
 USERS ||--o{ ASSIGNMENTS : assigned
 PROPERTIES ||--o{ ASSIGNMENTS : includes
 USERS ||--o{ SESSIONS : has
 USERS ||--o{ BOOKINGS : places
 PROPERTIES ||--o{ ROOM_TYPES : defines
 ROOM_TYPES ||--o{ ROOMS : contains
 ROOM_TYPES ||--o{ PRICE_RULES : prices
 PROPERTIES ||--o{ BOOKINGS : receives
 BOOKINGS ||--|{ BOOKING_ROOMS : includes
 ROOMS ||--o{ BOOKING_ROOMS : allocated
 ROOMS ||--o{ ALLOCATIONS : holds
 BOOKINGS ||--o{ ALLOCATIONS : reserves
 BOOKINGS ||--o{ PAYMENTS : paid
 PAYMENTS ||--o{ REFUNDS : refunds
 BOOKINGS ||--o{ CHARGES : incurs
 PROPERTIES ||--o{ SERVICES : offers
 SERVICES ||--o{ CHARGES : consumed
 BOOKINGS ||--o| INVOICES : billed
 BOOKINGS ||--o| REVIEWS : receives
 BOOKINGS ||--o{ MESSAGES : chat
 BOOKINGS ||--o{ COMPLAINTS : receives
 BOOKINGS ||--o{ CHANGE_REQUESTS : requests
 BOOKINGS ||--o| REDEMPTIONS : uses
 PROMOTIONS ||--o{ REDEMPTIONS : applied
 ROOMS ||--o{ HOUSEKEEPING : cleaned
 PROPERTIES ||--o{ EXPENSES : incurs
 PROPERTIES ||--o{ SHIFTS : schedules
 PROPERTIES ||--o{ TASKS : assigns
 USERS ||--o{ NOTIFICATIONS : receives
 USERS ||--o{ OUTBOX : emails
```
DDL chính thức: `migrations/001.sql`. Các cột date dùng ISO YYYY-MM-DD, timestamp UTC ISO 8601 chuẩn hóa. Tiền VND BIGINT. FK kép booking/property và room/property ngăn gán chéo cơ sở. Ba bảng có CHECK status riêng. Khoảng [check_in, check_out), ràng buộc DB trên allocation active. JSON snapshot lưu policy và giá từng đêm. Lược đồ v0.1 chưa có stay từng phòng, invoice item chuẩn hóa và lịch sử tồn phòng đầy đủ.
