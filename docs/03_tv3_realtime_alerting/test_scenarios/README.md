# 📂 Kịch bản kiểm chứng tình huống bất thường & ngoại lệ (TV3)

Thư mục này lưu các kịch bản kiểm thử mẫu dạng JSON cho Biến thể B. Chúng là **hợp đồng kiểm thử**: mô tả bản tin gửi vào và kết quả mong đợi, để Mock API (Hạng mục 4, thư mục `mock-api/`) và phần kiểm chứng ở `../03_adr_02_rule_engine.md` dùng chung một nguồn.

- Danh sách mã `TC-01..TC-07` và tiêu chí nằm ở `../01_nfr_bpmn_exception.md` (mục 5).
- Cơ sở của các kịch bản `ADR02-*` nằm ở `../03_adr_02_rule_engine.md` (mục 5.4 và mục 7).

## Danh sách kịch bản

| File | Mã | Nội dung | REQ | NFR |
|:---|:---:|:---|:---:|:---:|
| `tc01_main_low_grade.json` | TC-01 | Điểm 2.0 sinh Alert `ACTIVE` (`BR-01`) | `REQ-02` | NFR-01, 09 |
| `tc02_duplicate_event.json` | TC-02 | Gửi lại cùng `event_id`: `is_duplicate = true`, vẫn 1 Alert | `REQ-03` | NFR-04 |
| `tc03_grade_correction_revoke.json` | TC-03 | Sửa điểm 2.0 → 8.0 (version 2): `ACTIVE` → `REVOKED` | `REQ-03` | NFR-06 |
| `tc04_stale_event.json` | TC-04 | Bản version 1 đến muộn bị bỏ qua | `REQ-03` | NFR-05 |
| `tc05_burst_5000.json` | TC-05 | 5.000 bản tin (4.750 duy nhất + 250 trùng), 380 sinh viên vi phạm | `REQ-02`, `REQ-03` | NFR-01, 02, 07 |
| `tc06_invalid_schema.json` | TC-06 | Sai schema: mã 400, ghi Dead Letter Queue, luồng vẫn chạy | `REQ-03` | NFR-08 |
| `tc07_engine_pause_resume.json` | TC-07 | Engine tạm dừng rồi chạy lại, Alert phát bù | `REQ-02` | NFR-03, 08 |
| `tc08_idempotency_ttl.json` | TC-08 | Khóa chống trùng hết hạn sau 7 ngày, lớp version vẫn chặn | `REQ-03` | NFR-04, 05 |
| `tc09_email_rate_limit.json` | TC-09 | Giới hạn 1 thư nhắc/giờ/sinh viên; thư đính chính không bị giới hạn | `REQ-02` | NFR-07 |
| `tc10_br02_timer_sweep.json` | TC-10 | Bộ hẹn giờ `BR-02` phát hiện sinh viên vắng LMS > 14 ngày | `REQ-02` | NFR-01 |
| `tc11_nightly_reconcile.json` | TC-11 | Quét bù hằng đêm tạo lại Alert bị mất do mất state | `REQ-02` | NFR-08 |
| `tc12_resolved_no_realert.json` | TC-12 | Alert đã `RESOLVED` không bị báo lại, trừ khi nặng hơn | `REQ-02`, `REQ-03` | NFR-07 |
| `tc13_rule_table_refresh.json` | TC-13 | Đổi ngưỡng luật không cần triển khai lại, có hiệu lực sau chu kỳ nạp 60 giây | `REQ-02` | NFR-06 |
| `tc14_metrics_ops_alarm.json` | TC-14 | Số đo vận hành p50/p95/p99 và cảnh báo vận hành (consumer lag > 10) | `REQ-02` | NFR-09, 01 |
| `tc15_redis_down_failopen.json` | TC-15 | Redis chết: fail-open, lớp version vẫn chặn trùng; `BR-02` tạm hoãn | `REQ-03` | NFR-03, 04 |
| `tc16_dlq_replay.json` | TC-16 | Xử lý lại bản tin trong DLQ sau khi sửa | `REQ-03` | NFR-08 |
| `tc17_multi_exam_same_course.json` | TC-17 | Nhiều bài thi trong một môn: điểm cuối kỳ không bị coi là bản sửa của điểm giữa kỳ | `REQ-02`, `REQ-03` | NFR-05, 06 |
| `tc18_contract_do03_do06.json` | TC-18 | Bản tin đúng Hợp đồng chung `DO-03` được nhận; Alert có `trigger_reason` (`DO-06`) | `REQ-02` | NFR-04 |
| `adr02_state_transitions.json` | ADR02-5.4 | 6 case của bảng chuyển trạng thái khi sửa điểm | `REQ-03` | NFR-06 |
| `adr02_end_of_term_scenario.json` | ADR02-7 | Kịch bản gộp cuối kỳ ở ADR 02 mục 7 | `REQ-02`, `REQ-03` | NFR-01, 02, 04..07 |

## Cấu trúc file

```json
{
  "scenario_id": "TC-03",
  "name": "...",
  "traceability": { "req": ["REQ-03"], "nfr": ["NFR-06"] },
  "steps": [
    { "id": "S1", "note": "...",
      "request": { "method": "POST", "path": "/api/v1/stream/grades", "body": { "...": "..." } },
      "expect":  { "http_status": 200, "json": { "alert_created": true } } }
  ]
}
```

- Các `steps` chạy **theo thứ tự**; `"repeat": n` nghĩa là gửi bước đó n lần; `{alert_id}` trong đường dẫn được thay bằng Alert mới nhất.
- `expect.json` so khớp theo kiểu *tập con*: chỉ cần các trường được nêu có giá trị đúng, trường khác bỏ qua.
- `alerts_contain` là danh sách Alert phải có mặt (so khớp tập con từng Alert); `alerts_count` là tổng số Alert; `alerts_active_count` và `alerts_revoked_count` đếm theo trạng thái.
- `adr02_state_transitions.json` dùng `cases` thay cho `steps`: mỗi case gồm `setup`, `correction` và `expect_after_correction`, và **bắt đầu bằng reset**.
- `tc05` và `adr02_end_of_term` dùng `generator` (tham số cố định, có `seed`) thay vì liệt kê 5.000 bản tin, để file gọn và lặp lại được kết quả.

## Trường phản hồi Mock API cần có

| Trường | Nguồn |
|:---|:---|
| `is_duplicate`, `alert_revoked` | Có sẵn trong mô tả Mock API ban đầu |
| `alert_created`, `is_stale`, `queued`, `backlog_processed`, `latency_seconds` (trong Alert) | **Đề xuất mới** của bộ kịch bản, Mock API cần hỗ trợ |

## Endpoint mở rộng

Các kịch bản dưới đây cần endpoint **ngoài** 5 endpoint đã nêu ở `mock-api/README.md` (`/health`, `GET /alerts`, `GET /students/{id}/profile`, `POST /stream/grades`, `POST /reset`). Nếu Mock API không hỗ trợ thì bỏ qua các kịch bản tương ứng.

| Endpoint | Dùng ở |
|:---|:---|
| `GET /api/v1/dlq` | TC-06 |
| `POST /api/v1/admin/engine` | TC-07 |
| `POST /api/v1/stream/lms` | `adr02_state_transitions.json` case C |
| `POST /api/v1/alerts/{id}/resolve` | `adr02_state_transitions.json` case F, TC-12 |
| `POST /api/v1/admin/clock` (đồng hồ ảo) | TC-08, 09, 10, 11, 12 |
| `POST /api/v1/admin/sweep` (bộ hẹn giờ `BR-02`) | TC-10, 11, 12 |
| `POST /api/v1/admin/reconcile`, `POST /api/v1/admin/lose-state` | TC-11 |
| `GET /api/v1/notifications` | TC-09 |
| `GET` và `POST /api/v1/admin/rules` (bảng luật) | TC-13 |
| `GET /api/v1/metrics` | TC-14 |
| `POST /api/v1/admin/redis` | TC-15 |
| `POST /api/v1/admin/dlq/replay` | TC-16 |

## Lưu ý về phạm vi kiểm chứng

- Mock API chạy trong một tiến trình nên chỉ kiểm chứng được **logic** (chặn trùng, bỏ bản tin cũ, thu hồi, hạ mức, không mất sự kiện, không trùng Alert).
- Các ngưỡng độ trễ (`latency_*`) trong TC-01 và TC-05 chỉ mang tính **tham khảo** khi chạy trên Mock API. Chúng **không** thay thế việc đo trên Kafka thật (xem `../03_adr_02_rule_engine.md`, mục 7.6).
- Kết quả mong đợi của các kịch bản `ADR02-*` giả định mô hình khóa Alert nêu ở ADR 02 mục 5.1, còn chờ TV2 xác nhận.