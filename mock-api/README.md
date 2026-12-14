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

## 🖥️ Chạy cùng giao diện (Student 360 của TV2)

Giao diện của TV2 (`mock-ui/`) vốn chạy độc lập với dữ liệu viết cứng. Để chức năng Cảnh báo nhanh chạy **thật** trong giao diện:

```bash
python mock-api/server.py
```
rồi mở trình duyệt tại **`http://localhost:8000/ui/`**. Server tự phục vụ giao diện của TV2 và chèn thêm file cầu nối `ui_bridge.js`; **không sửa file nào của TV2**. Vào tab **Cảnh Báo Nhanh** sẽ thấy:

| Thành phần | Hành vi |
|:---|:---|
| Bảng Academic Alert | Dữ liệu **thật** từ API, cập nhật tức thì qua kênh đẩy SSE (mô phỏng WebSocket của `SVC-05`) |
| Hai nút giả lập sẵn có của TV2 | Gọi API thật: điểm < 3.0 tạo Alert; sửa điểm 8.0 thu hồi Alert (`ACTIVE → REVOKED`). Chỉ hiện ở tab Cảnh Báo Nhanh, các tab khác tự ẩn |
| Nút "Xử Lý Cảnh Báo" | Gọi `resolve`: `ACTIVE → RESOLVED` |
| Bảng "Điều khiển Mock API" (mới) | Gửi bản tin trùng (`REQ-03A`), bản tin version cũ đến muộn, **sự kiện LMS** (vắng 15 ngày → BR-02 / BR-03; hoạt động trở lại → hạ mức hoặc thu hồi), tạm dừng / chạy lại engine, đợt 100 bản tin (10 trùng), đặt lại dữ liệu mẫu; nhật ký ghi lại phản hồi. Nút LMS áp cho sinh viên vừa demo, nếu chưa có thì cho `20210112` |
| Tab Hồ sơ Student 360 | Điểm, số ngày không hoạt động LMS và Academic Alert đọc từ `GET /api/v1/students/{id}/profile` và `GET /api/v1/alerts`, tự cập nhật sau mỗi sự kiện; sau khi demo, tab tự mở hồ sơ của sinh viên vừa dùng. Tuyển sinh và việc làm vẫn là dữ liệu mẫu (nhánh batch chưa có mock) |
| Chấm trạng thái góc dưới | Cho biết đã kết nối API hay chưa |
| Phân quyền (FR-15) | Bảng Alert theo vai trò đang chọn: **Cố vấn** thấy sinh viên được phân công và có nút xử lý; **Sinh viên** chỉ thấy Alert của mình (MSSV chọn ở ô "Đăng nhập với tư cách sinh viên", mặc định `20210001`), không xử lý được; **Ban Giám hiệu** chỉ xem. Bảng "Điều khiển Mock API" chỉ hiện với Cố vấn. Phân quyền này nằm ở giao diện; API mock không xác thực người gọi |

Nếu server **không chạy**, `ui_bridge.js` không làm gì và giao diện của TV2 vẫn dùng như cũ. Tab **Dashboard** vẫn là dữ liệu tĩnh của TV2 (riêng ô "SV có nguy cơ" đếm theo Alert của API).

`ui_bridge.js` phát hai sự kiện DOM để `app.js` của TV2 đọc lại hồ sơ: `mockapi:changed` (dữ liệu API vừa đổi) và `mockapi:demo-student` (sinh viên vừa dùng trong kịch bản demo).

Muốn gắn cố định (mở `mock-ui/index.html` trực tiếp, không qua `/ui/`): thêm một dòng `<script src="../mock-api/ui_bridge.js"></script>` sau `app.js` trong `mock-ui/index.html`. Đó là file của TV2 nên **cần thống nhất với TV2 trước**; nếu API chạy ở cổng khác, đặt `window.MOCK_API_BASE` trước dòng này.

## 📡 Endpoints

| Method | Endpoint | Mô tả |
|:---:|:---|:---|
| `GET` | `/health` | Trạng thái 5 Core Services và bộ đếm |
| `GET` | `/api/v1/alerts` | Danh sách `Academic Alert` (lọc `?status=` hoặc `?student_id=`), kèm số đếm và nhật ký audit |
| `GET` | `/api/v1/students/{id}/profile` | Hồ sơ Student 360 (điểm, số ngày không hoạt động LMS, Alert) |
| `POST` | `/api/v1/stream/grades` | Đẩy `Grade Event` |
| `POST` | `/api/v1/stream/lms` | Đẩy `LMS Activity Log` (`LMS_INACTIVITY` kèm `days_inactive`, hoặc `LMS_ACTIVITY`). Xem ghi chú về `DO-02` bên dưới |
| `POST` | `/api/v1/alerts/{id}/resolve` | Cố vấn xử lý xong: `ACTIVE → RESOLVED` |
| `POST` | `/api/v1/admin/engine` | `{"state": "PAUSED"}` hoặc `"RUNNING"`: tạm dừng và chạy lại engine (xử lý bù hàng đợi) |
| `GET` | `/api/v1/dlq` | Bản tin sai schema đã vào Dead Letter Queue |
| `POST` | `/api/v1/reset` | Xóa trạng thái để chạy lại từ đầu |
| `GET` | `/api/v1/notifications` | Thư đã gửi (nhắc, đính chính) và số thư nhắc bị chặn do giới hạn 1 thư/giờ |
| `POST` | `/api/v1/admin/clock` | Tiến **đồng hồ ảo**: `{"advance_seconds": N}`, để kiểm thử "hết hạn 7 ngày", "1 thư/giờ", "vắng 14 ngày" mà không phải chờ |
| `POST` | `/api/v1/admin/sweep` | Mô phỏng **bộ hẹn giờ** `BR-02` của engine (ADR 02 mục 5.3); đặt biến `SWEEP_INTERVAL=900` để server tự chạy mỗi 15 phút |
| `POST` | `/api/v1/admin/reconcile` | Mô phỏng **quét bù hằng đêm**: tính lại luật cho mọi sinh viên, tạo lại phần sót |
| `GET` / `POST` | `/api/v1/admin/rules` | Xem / đổi **bảng luật** (`poor`, `near`, `inactive_days`); ngưỡng mới chỉ có hiệu lực sau chu kỳ nạp 60 giây theo đồng hồ ảo (ADR 02 mục 5.2) |
| `GET` | `/api/v1/metrics` | **Số đo vận hành** (NFR-09): độ trễ p50/p95/p99, bộ đếm sự kiện, consumer lag, cảnh báo vận hành (lag > 10, p99 > 20 s) |
| `POST` | `/api/v1/admin/redis` | `{"state": "DOWN"}` giả lập Redis chết: fail-open, bỏ lớp chống trùng L1, tạm hoãn `BR-02` |
| `POST` | `/api/v1/admin/dlq/replay` | Xử lý lại bản tin trong DLQ sau khi sửa: `{"event_id": ..., "fix": {...}}` |
| `POST` | `/api/v1/admin/lose-state` | Gây lỗi giả lập: engine "mất" Alert của một sinh viên (để thử quét bù) |
| `GET` | `/api/v1/alerts/stream` | Kênh đẩy sự kiện (SSE): `alert_created`, `alert_updated`, `alert_revoked`, `alert_resolved`, `reset` |
| `GET` | `/ui/` | Giao diện của TV2 kèm cầu nối `ui_bridge.js` |

Mẫu payload nằm ở `test_requests.http` (dùng được với tiện ích REST Client của VS Code).

> **Ghi chú về `DO-02 LMS Activity Log`.** Hợp đồng chung định nghĩa `DO-02` là nhật ký từng lần hoạt động (`activity_id`, `student_id`, `course_id`, `login_time`, `assignment_status`, `last_access`). Để giữ prototype gọn, endpoint `/api/v1/stream/lms` nhận **chỉ số đã tổng hợp** `days_inactive` (số ngày không hoạt động) thay cho từng bản ghi hoạt động. Trong kiến trúc đích, việc tổng hợp này do `SVC-03` làm khi gom `LMS Activity Log` vào `lms_summary.days_inactive` của `DO-05`, rồi bộ hẹn giờ `BR-02` của `SVC-04` đọc chỉ số đó (ADR 02 mục 5.3). Vì vậy prototype kiểm chứng đúng **logic luật** `BR-02` / `BR-03`, nhưng không kiểm chứng bước tổng hợp từ nhật ký thô.

## 🧪 Kịch bản kiểm thử mẫu bằng cURL

**1. Luồng chính REQ-02: điểm 2.0 kích hoạt Fast Alert**
```bash
curl -X POST http://localhost:8000/api/v1/stream/grades -H "Content-Type: application/json" \
  -d '{"event_id":"EVT-001","event_type":"GRADE_SUBMITTED","student_id":"20210001","course_id":"IT4350","exam_type":"MIDTERM","score":2.0,"version":1}'
```
**2. REQ-03A: gửi lại đúng bản tin trên** → `"is_duplicate": true`, không sinh Alert thứ hai.

**3. REQ-03B: giảng viên sửa điểm thành 8.0**
```bash
curl -X POST http://localhost:8000/api/v1/stream/grades -H "Content-Type: application/json" \
  -d '{"event_id":"EVT-002","event_type":"GRADE_UPDATED","student_id":"20210001","course_id":"IT4350","exam_type":"MIDTERM","score":8.0,"version":2}'
```
→ `"alert_revoked": true`; Alert chuyển `REVOKED`; hồ sơ 360 có điểm 8.0.

> Trên Windows CMD, dấu nháy đơn không hoạt động: dùng dấu nháy kép và thoát `\"` như `-d "{\"event_id\":...}"`.

## ✅ Kết quả chạy bộ kiểm thử

```
Ma         Kich ban                                           Ket qua  Thoi gian
ADR02-7    Đợt nhập điểm cuối kỳ và đính chính điểm           PASS     0.86s
ADR02-5.4  Bảng chuyển trạng thái khi sửa điểm                PASS     0.01s
TC-01      Điểm kém kích hoạt Fast Alert                      PASS     0.00s
TC-02      Chống trùng lặp (Idempotency)                      PASS     0.00s
TC-03      Sửa điểm thu hồi cảnh báo                          PASS     0.00s
TC-04      Bản tin version cũ đến muộn                        PASS     0.00s
TC-05      Đợt nhập điểm cuối kỳ: 5.000 bản tin cùng lúc      PASS     1.00s
TC-06      Bản tin sai schema vào Dead Letter Queue           PASS     0.00s
TC-07      Fast Alerting Engine tạm dừng rồi chạy lại         PASS     0.00s
TC-08      Khóa chống trùng hết hạn sau 7 ngày, lớp version v PASS     0.00s
TC-09      Giới hạn 1 thư nhắc mỗi giờ cho mỗi sinh viên      PASS     0.00s
TC-10      Bộ hẹn giờ BR-02: phát hiện sinh viên vắng LMS > 1 PASS     0.00s
TC-11      Quét bù hằng đêm bổ sung Alert bị sót do mất state PASS     0.00s
TC-12      Alert đã RESOLVED không bị báo lại, trừ khi nặng h PASS     0.00s
TC-13      Đổi ngưỡng luật không cần triển khai lại, có hiệu  PASS     0.00s
TC-14      Số đo vận hành và cảnh báo vận hành                PASS     0.00s
TC-15      Redis chết: fail-open, lớp version vẫn chặn trùng  PASS     0.00s
TC-16      Xử lý lại bản tin trong Dead Letter Queue sau khi  PASS     0.00s
TC-17      Nhiều bài thi trong một môn: điểm cuối kỳ không bị PASS     0.00s
TC-18      Bản tin đúng Hợp đồng chung DO-03 được nhận; Alert PASS     0.00s
==============================================================================
TONG: 20/20 kich ban dat
```

`TC-17` kiểm chứng mỗi bài thi có bộ đếm `version` riêng (điểm cuối kỳ không bị coi là bản sửa của điểm giữa kỳ); `TC-18` kiểm chứng bản tin đúng Hợp đồng chung `DO-03` (không cần `event_type`) được nhận và Alert có `trigger_reason` (`DO-06`). Các kịch bản `TC-08..TC-16` kiểm chứng bộ hẹn giờ `BR-02`, quét bù, hết hạn khóa chống trùng 7 ngày, giới hạn 1 thư/giờ, quy tắc `RESOLVED`, bảng luật nạp lại 60 giây, số đo vận hành, Redis chết và xử lý lại DLQ bằng đồng hồ ảo.

Kịch bản đợt nhập điểm (TC-05): 5.000 bản tin gồm 4.750 sự kiện duy nhất và 250 bản trùng → chặn đủ 250, tạo đúng 380 Alert, không mất sự kiện.

**Kiểm tra chất lượng của chính bộ test (mutation test):** khi cố ý phá từng cơ chế trong `server.py` (24 lỗi cố ý: bỏ chống trùng, bỏ kiểm tra `version`, bỏ thu hồi, không đổi mức, bỏ xử lý `RESOLVED`, bỏ ghi DLQ, khóa không hết hạn, bỏ giới hạn email, bộ hẹn giờ không cập nhật, quét bù không làm gì, luật không nạp lại, Redis chết vẫn dùng L1, bỏ cảnh báo vận hành, xử lý lại DLQ không đánh dấu...), bộ kiểm thử đều **báo lỗi** ở đúng kịch bản liên quan. Hai lần kiểm tra phát hiện các chỗ test còn hổng (cờ `alert_updated` ở case B, C và quy tắc `RESOLVED`), đã được bổ sung.

## 📁 Cấu trúc
```
mock-api/
├── server.py            # HTTP server thuần Python (SVC-02, SVC-03, SVC-04 mô phỏng)
├── test_api.py          # Bộ chạy kiểm thử, đọc ../docs/03_tv3_realtime_alerting/test_scenarios/*.json
├── ui_bridge.js         # Cầu nối giao diện TV2 <-> API (chèn tự động khi mở /ui/)
├── test_requests.http   # Payload mẫu cho REST Client
└── README.md
```