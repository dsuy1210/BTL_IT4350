# Chương 4 (Phần 2): Quyết định Kiến trúc ADR 02 & Kiểm chứng Tình huống Bất thường (TV3)

> **📝 Note công việc cần làm:**
> 1. **Viết trọn vẹn ADR 02 (Cơ chế xử lý luật cảnh báo nhanh):**
>    - [ ] Bối cảnh & Yêu cầu (`REQ-02`, `REQ-03`).
>    - [ ] So sánh ít nhất 02 phương án:
>      - Phương án 1: Polling Database định kỳ bằng Cronjob.
>      - Phương án 2: In-memory Stream Rule Engine đánh giá trực tiếp trên luồng sự kiện.
>    - [ ] Lập bảng tiêu chí, lý do lựa chọn và nêu rõ đánh đổi (Trade-offs).
> 2. **Viết phần Kiểm chứng 01 tình huống bất thường / thay đổi:**
>    - [ ] Mô tả kịch bản cụ thể (ví dụ: 5.000 điểm thi đẩy vào cùng lúc cuối kỳ, hoặc giảng viên sửa điểm từ 2 lên 8 sau 1 phút) và giải thích cách hạ tầng công nghệ đã thiết kế xử lý tình huống đó.

---
<!-- Viết nội dung của bạn bên dưới dòng này -->
