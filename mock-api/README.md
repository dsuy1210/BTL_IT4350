# ⚙️ Prototype Mock API — Luồng Cảnh báo nhanh & Ngoại lệ (TV3)

> **📝 Note công việc cần làm:**
> Thiết kế Prototype Mock API / Luồng ngoại lệ (dùng Postman / Swagger / OpenAPI hoặc script nhỏ gửi request JSON — không yêu cầu xây dựng hệ thống phần mềm hoàn chỉnh) cho kịch bản Biến thể B (`REQ-02` & `REQ-03`):
> - [ ] **Giả lập luồng chính (`REQ-02`):** Tiếp nhận `Grade Event` / `LMS Activity Log` qua `Stream Ingestion Gateway` và kích hoạt `Fast Alerting Engine` phát `Academic Alert` trong thời gian ngắn.
> - [ ] **Giả lập luồng ngoại lệ chống trùng lặp (`REQ-03`):** Gửi sự kiện trùng lặp (`event_id` lặp lại) và kiểm tra cơ chế lọc trùng (Idempotency).
> - [ ] **Giả lập luồng ngoại lệ sửa điểm (`REQ-03`):** Gửi sự kiện giảng viên sửa lại điểm ngay sau khi vừa phát cảnh báo và kiểm tra kết quả API cập nhật/thu hồi cảnh báo tự động (`REVOKED`).
> - [ ] Lưu file Postman collection / OpenAPI YAML / script mock và ảnh chụp kết quả trả về của API tại thư mục này.
