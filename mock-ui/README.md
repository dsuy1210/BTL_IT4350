# 🖥️ PROTOTYPE MOCK UI - STUDENT 360 & FAST ALERTING PORTAL
### Phụ trách: Thành viên 2 (Hạng mục 4)
### Môn học: Kiến trúc Hệ thống Thông tin và Ứng dụng (IT4350)

---

## 🌟 Giới Thiệu
Giao diện Web Prototype mô phỏng kịch bản End-to-End của hệ thống:
1. **Dashboard Thống Kê (FR-13):** 4 chỉ số tính từ chính dữ liệu hồ sơ và bảng cảnh báo (số sinh viên được phân công, số sinh viên có nguy cơ, số Alert `ACTIVE`, độ trễ của Alert gần nhất), danh sách sinh viên đang có cảnh báo và trạng thái 5 Core Services.
2. **Hồ Sơ Student 360 (FR-06):** gom 4 nguồn (Tuyển sinh, Điểm, LMS, Việc làm) về một màn hình. Tra cứu bằng ô MSSV hoặc nút **Xem 360**. Điểm từng môn hiện kèm `version` và luật đang vi phạm.
3. **Trung Tâm Cảnh Báo Nhanh (FR-07..12, FR-14):** danh sách `Academic Alert`, lý do kích hoạt (`triggers`), dòng lịch sử đổi trạng thái gần nhất, nút **Xử lý** để Cố vấn đóng cảnh báo (`RESOLVED`).
4. **Phân quyền theo vai trò (FR-15):** ô chọn vai trò ở góc dưới thanh bên: Cố vấn học tập / Sinh viên / Ban Giám hiệu.

Bên trong `app.js` có một engine nhỏ chạy **đúng các luật đã chốt** với TV3:

| Luật | Điều kiện | Mức |
|:---:|:---|:---:|
| BR-01 | Điểm < 3.0 | `WARNING` |
| BR-02 | Không hoạt động LMS > 14 ngày **hoặc** vắng > 3 buổi | `WARNING` |
| BR-03 | BR-01 và BR-02 cùng đúng | `CRITICAL` |
| BR-04 | 3.0 ≤ điểm < 4.0 | `INFO` |

- Mỗi sinh viên tối đa **một** Alert `ACTIVE` (`alert_key = student_id`); sự kiện mới chỉ nâng / hạ mức Alert đó.
- Sửa điểm (`version` cao hơn): hết mọi luật → `REVOKED`; còn luật khác → **hạ mức**, giữ `ACTIVE` (ADR-02 mục 5.4).
- Cùng `event_id` chỉ xử lý một lần; bản tin `version` cũ đến muộn bị bỏ qua.
- Alert đã `RESOLVED` không bị báo lại nếu mức không nặng hơn.

*Các con số độ trễ (≈ 1.2–2.6 giây) và dữ liệu sinh viên là **giá trị mô phỏng**, không phải số đo thực. Số đo logic do Mock API của TV3 kiểm chứng.*

---

## 🚀 Cách Mở & Chạy Demo

### Cách 1: Chạy độc lập (không cần cài gì)
- Nhấp đúp `mock-ui/index.html`, hoặc:
```bash
cd mock-ui
python -m http.server 8080
```
rồi mở `http://localhost:8080`. Tải lại trang để đưa dữ liệu về trạng thái ban đầu.

### Cách 2: Chạy cùng Mock API của TV3 (khuyên dùng khi bảo vệ)
```bash
python mock-api/server.py
```
Mở `http://localhost:8000/ui/`. Server tự chèn `ui_bridge.js`: bảng Academic Alert lấy dữ liệu **thật** từ Mock API và cập nhật tức thì qua kênh đẩy; hai nút giả lập ở header gọi API thật; tab Cảnh báo nhanh có thêm bảng điều khiển ngoại lệ của TV3 (bản tin trùng, đến muộn, tạm dừng engine, đợt 100 bản tin). Ở chế độ này, thẻ "Kịch bản ngoại lệ bổ sung" của TV2 tự ẩn để không trùng chức năng.

---

## 🎬 Kịch Bản Demo Khi Thuyết Trình (chế độ độc lập)
1. **Luồng chính (REQ-02):** bấm **"⚡ Giả Lập: Điểm Giữa Kỳ < 3.0"** → sinh viên Đỗ Khánh Linh (20210301) nhận điểm 2.0 môn IT4350 → pop-up đỏ, Alert mới `WARNING` (BR-01), các chỉ số Dashboard tăng, Linh xuất hiện trong danh sách cần chú ý.
2. **Chống trùng (REQ-03):** bấm **"🔁 Gửi Lại Bản Tin Trùng"** → cùng `event_id` bị chặn, số Alert không đổi.
3. **Thu hồi (REQ-03):** bấm **"🔄 Giả Lập: Sửa Điểm 8.5 & Thu Hồi"** → điểm của Linh thành 8.5 (`version` 2), không còn luật nào đúng → Alert chuyển `REVOKED` (gạch ngang), Linh rời danh sách cần chú ý.
4. **Hạ mức thay vì thu hồi:** tab **Cảnh báo nhanh** → "Sửa điểm IT4350 của Nguyễn Văn An 2.5 → 8.0" → An vẫn vắng LMS 17 ngày nên Alert hạ `CRITICAL → WARNING`, vẫn `ACTIVE`. Tiếp theo bấm "Bản tin version cũ của An đến muộn" → bị bỏ qua.
5. **Nâng mức, không tạo bản ghi trùng:** "Lê Hoàng Cường vắng LMS 15 ngày" → Alert của Cường nâng `WARNING → CRITICAL` (BR-03).
6. **Hồ sơ 360 (REQ-01):** bấm **Xem 360** ở một dòng cảnh báo để mở hồ sơ, đối chiếu 4 nguồn.
7. **Cố vấn xử lý (FR-14):** bấm **Xử lý** → chọn hình thức can thiệp, ghi chú → **Đánh dấu RESOLVED**; dòng cảnh báo hiện người xử lý và thời điểm.
8. **Phân quyền (FR-15):** ở tab Hồ sơ, tra cứu `20205562` → bị từ chối vì là sinh viên của cố vấn khác, nhật ký ghi lại. Đổi vai trò sang **Sinh viên** (chỉ thấy hồ sơ và cảnh báo của mình) và **Ban Giám hiệu** (chỉ thấy số liệu tổng hợp theo Viện).
