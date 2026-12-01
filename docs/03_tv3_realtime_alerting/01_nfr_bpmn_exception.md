# Chương 3 & 4 (Phần 1): Yêu cầu Phi chức năng (NFR) & BPMN Luồng ngoại lệ (TV3)

> **📝 Note công việc cần làm:**
> - [ ] Viết bộ Yêu cầu phi chức năng (NFR) tập trung vào Biến thể B (`REQ-02`, `REQ-03`):
>   - Độ trễ cảnh báo (Latency SLA trong thời gian ngắn, ví dụ < 30 giây).
>   - Thông lượng / chịu tải (Throughput khi nhập điểm cuối kỳ hàng loạt).
>   - Tính sẵn sàng (Availability).
>   - Tính chống trùng lặp (Idempotency).
> - [ ] Vẽ sơ đồ **BPMN Quy trình 2 (Luồng ngoại lệ của Biến thể B)**: Quy trình khi giảng viên sửa điểm ngay sau khi vừa phát cảnh báo (cập nhật lại `Student 360 Profile` và thu hồi/hạ mức `Academic Alert` cũ) hoặc khi `LMS System` / `Grading System` gửi bản tin lỗi/trùng lặp vào hệ thống.
> - [ ] Lưu file nguồn sơ đồ (`.bpmn`/`.drawio`) và ảnh (`.png`) vào thư mục `diagrams/`, sau đó mô tả chi tiết luồng quy trình tại đây.

---
<!-- Viết nội dung của bạn bên dưới dòng này -->
