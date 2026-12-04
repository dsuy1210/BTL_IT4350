# ⚙️ PROTOTYPE MOCK API — FAST ALERTING & EXCEPTION ENGINE
### Phụ trách: Thành viên 3 (Hạng mục 4) · Môn: Kiến trúc Hệ thống Thông tin và Ứng dụng (IT4350)

## 🌟 Giới thiệu
Mock API giả lập và kiểm chứng **logic** của Biến thể B, chạy thuần Python 3 (thư viện chuẩn), **không cần `pip install`**:

| Thành phần mô phỏng | Việc làm |
|:---|:---|
| `SVC-02 Stream Ingestion Gateway` | Nhận `Grade Event` / `LMS Activity Log`, kiểm tra schema (sai thì mã 400 và vào Dead Letter Queue), chống trùng theo `event_id` |
| `SVC-03 Student 360 Profile Service` | Giữ điểm mới nhất (theo `version`) của từng sinh viên |
| `SVC-04 Fast Alerting Engine` | Đánh giá luật `BR-01..BR-04` trong bộ nhớ; tạo, nâng mức, hạ mức, thu hồi `Academic Alert` |

Hành vi bám theo `docs/03_tv3_realtime_alerting/` (NFR, ADR 02 mục 5.1 và 5.4, kịch bản trong `test_scenarios/`):
- `REQ-02`: điểm < 3.0 sinh Alert `ACTIVE` ngay (`BR-01`).
- `REQ-03A` (Idempotency): cùng `event_id` chỉ xử lý một lần → `is_duplicate: true`.
- `REQ-03B` (Thu hồi): `GRADE_UPDATED` có `version` cao hơn → Alert `ACTIVE → REVOKED` (hoặc hạ mức), hồ sơ 360 nhận điểm mới.
- Bản tin `version` cũ đến muộn bị bỏ qua → `is_stale: true`.
- Mỗi sinh viên có tối đa **một** Alert `ACTIVE`; Alert gộp nhiều lý do (`triggers`) và chỉ bị thu hồi khi hết lý do.

> ⚠️ **Giới hạn quan trọng:** đây là mô phỏng **trong một tiến trình**. Nó chứng minh *logic* đúng, nhưng **không đo được hiệu năng** của Kafka hay Kafka Streams thật. Trường `latency_seconds` ở đây chỉ là mili-giây của mô phỏng và không dùng để khẳng định SLA 30 giây trên hạ tầng thật.

## 🚀 Cách chạy

**Khởi động server** (cổng mặc định 8000, đổi bằng biến `PORT`):
```bash
python mock-api/server.py
# Git Bash / Windows nếu "python" không chạy: py mock-api/server.py
```

**Chạy bộ kiểm thử tự động** (mở cửa sổ terminal khác, tại thư mục gốc repo):
```bash
python mock-api/test_api.py                  # chạy tất cả kịch bản
python mock-api/test_api.py TC-03 TC-04      # chỉ chạy một số kịch bản
python mock-api/test_api.py --url http://localhost:8000
```
Nếu chưa có server nào chạy, `test_api.py` **tự khởi động một server tạm**. Bộ kiểm thử đọc trực tiếp các file JSON trong `docs/03_tv3_realtime_alerting/test_scenarios/`, thoát với mã 0 khi tất cả đạt.

## 📡 Endpoints

| Method | Endpoint | Mô tả |
|:---:|:---|:---|
| `GET` | `/health` | Trạng thái 5 Core Services và bộ đếm |
| `GET` | `/api/v1/alerts` | Danh sách `Academic Alert` (lọc `?status=` hoặc `?student_id=`), kèm số đếm và nhật ký audit |
| `GET` | `/api/v1/students/{id}/profile` | Hồ sơ Student 360 (điểm, số ngày không hoạt động LMS, Alert) |
| `POST` | `/api/v1/stream/grades` | Đẩy `Grade Event` |
| `POST` | `/api/v1/stream/lms` | Đẩy `LMS Activity Log` (`LMS_INACTIVITY` kèm `days_inactive`, hoặc `LMS_ACTIVITY`) |
| `POST` | `/api/v1/alerts/{id}/resolve` | Cố vấn xử lý xong: `ACTIVE → RESOLVED` |
| `POST` | `/api/v1/admin/engine` | `{"state": "PAUSED"}` hoặc `"RUNNING"`: tạm dừng và chạy lại engine (xử lý bù hàng đợi) |
| `GET` | `/api/v1/dlq` | Bản tin sai schema đã vào Dead Letter Queue |
| `POST` | `/api/v1/reset` | Xóa trạng thái để chạy lại từ đầu |

Mẫu payload nằm ở `test_requests.http` (dùng được với tiện ích REST Client của VS Code).

## 🧪 Kịch bản kiểm thử mẫu bằng cURL

**1. Luồng chính REQ-02: điểm 2.5 kích hoạt Fast Alert**
```bash
curl -X POST http://localhost:8000/api/v1/stream/grades -H "Content-Type: application/json" \
  -d '{"event_id":"EVT-001","event_type":"GRADE_SUBMITTED","student_id":"20210001","course_id":"IT4350","score":2.5,"version":1}'
```
**2. REQ-03A: gửi lại đúng bản tin trên** → `"is_duplicate": true`, không sinh Alert thứ hai.

**3. REQ-03B: giảng viên sửa điểm thành 8.5**
```bash
curl -X POST http://localhost:8000/api/v1/stream/grades -H "Content-Type: application/json" \
  -d '{"event_id":"EVT-002","event_type":"GRADE_UPDATED","student_id":"20210001","course_id":"IT4350","score":8.5,"version":2}'
```
→ `"alert_revoked": true`; Alert chuyển `REVOKED`; hồ sơ 360 có điểm 8.5.

> Trên Windows CMD, dấu nháy đơn không hoạt động: dùng dấu nháy kép và thoát `\"` như `-d "{\"event_id\":...}"`.

## ✅ Kết quả chạy bộ kiểm thử

```
Ma         Kich ban                                           Ket qua  Thoi gian
ADR02-7    Đợt nhập điểm cuối kỳ và đính chính điểm           PASS     0.96s
ADR02-5.4  Bảng chuyển trạng thái khi sửa điểm                PASS     0.01s
TC-01      Điểm kém kích hoạt Fast Alert                      PASS     0.00s
TC-02      Chống trùng lặp (Idempotency)                      PASS     0.00s
TC-03      Sửa điểm thu hồi cảnh báo                          PASS     0.00s
TC-04      Bản tin version cũ đến muộn                        PASS     0.00s
TC-05      Đợt nhập điểm cuối kỳ: 5.000 bản tin cùng lúc      PASS     0.99s
TC-06      Bản tin sai schema vào Dead Letter Queue           PASS     0.00s
TC-07      Fast Alerting Engine tạm dừng rồi chạy lại         PASS     0.00s
TONG: 9/9 kich ban dat
```

Kịch bản đợt nhập điểm (TC-05): 5.000 bản tin gồm 4.750 sự kiện duy nhất và 250 bản trùng → chặn đủ 250, tạo đúng 380 Alert, không mất sự kiện.

**Kiểm tra chất lượng của chính bộ test (mutation test):** khi cố ý phá từng cơ chế trong `server.py` (bỏ chống trùng, bỏ kiểm tra `version`, bỏ thu hồi, không đổi mức, bỏ xử lý `RESOLVED`, bỏ ghi DLQ), bộ kiểm thử đều **báo lỗi** ở đúng kịch bản liên quan. Lần kiểm tra đầu phát hiện hai case B, C chưa kiểm cờ `alert_updated`, đã được bổ sung.

## 📁 Cấu trúc
```
mock-api/
├── server.py            # HTTP server thuần Python (SVC-02, SVC-03, SVC-04 mô phỏng)
├── test_api.py          # Bộ chạy kiểm thử, đọc ../docs/03_tv3_realtime_alerting/test_scenarios/*.json
├── test_requests.http   # Payload mẫu cho REST Client
└── README.md
```
