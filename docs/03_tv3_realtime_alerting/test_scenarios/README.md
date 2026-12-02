# 📂 Kịch bản kiểm chứng tình huống bất thường & ngoại lệ (TV3)

Thư mục này lưu các kịch bản kiểm thử mẫu dạng JSON cho Biến thể B. Chúng là **hợp đồng kiểm thử**: mô tả bản tin gửi vào và kết quả mong đợi, để Mock API (Hạng mục 4, thư mục `mock-api/`) và phần kiểm chứng ở `../03_adr_02_rule_engine.md` dùng chung một nguồn.

- Danh sách mã `TC-01..TC-07` và tiêu chí nằm ở `../01_nfr_bpmn_exception.md` (mục 5).
- Cơ sở của các kịch bản `ADR02-*` nằm ở `../03_adr_02_rule_engine.md` (mục 5.4 và mục 7).

## Danh sách kịch bản

| File | Mã | Nội dung | REQ | NFR |
|:---|:---:|:---|:---:|:---:|
| `tc01_main_low_grade.json` | TC-01 | Điểm 2.5 sinh Alert `ACTIVE` (`BR-01`) | `REQ-02` | NFR-01, 09 |
| `tc02_duplicate_event.json` | TC-02 | Gửi lại cùng `event_id`: `is_duplicate = true`, vẫn 1 Alert | `REQ-03` | NFR-04 |
| `tc03_grade_correction_revoke.json` | TC-03 | Sửa điểm 2.5 → 8.5 (version 2): `ACTIVE` → `REVOKED` | `REQ-03` | NFR-06 |
| `tc04_stale_event.json` | TC-04 | Bản version 1 đến muộn bị bỏ qua | `REQ-03` | NFR-05 |
| `tc05_burst_5000.json` | TC-05 | 5.000 bản tin (4.750 duy nhất + 250 trùng), 380 sinh viên vi phạm | `REQ-02`, `REQ-03` | NFR-01, 02, 07 |
| `tc06_invalid_schema.json` | TC-06 | Sai schema: mã 400, ghi Dead Letter Queue, luồng vẫn chạy | `REQ-03` | NFR-08 |
| `tc07_engine_pause_resume.json` | TC-07 | Engine tạm dừng rồi chạy lại, Alert phát bù | `REQ-02` | NFR-03, 08 |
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

- Các `steps` chạy **theo thứ tự**; `"repeat": n` nghĩa là gửi bước đó n lần.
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
| `POST /api/v1/alerts/{id}/resolve` | `adr02_state_transitions.json` case F |

## Lưu ý về phạm vi kiểm chứng

- Mock API chạy trong một tiến trình nên chỉ kiểm chứng được **logic** (chặn trùng, bỏ bản tin cũ, thu hồi, hạ mức, không mất sự kiện, không trùng Alert).
- Các ngưỡng độ trễ (`latency_*`) trong TC-01 và TC-05 chỉ mang tính **tham khảo** khi chạy trên Mock API. Chúng **không** thay thế việc đo trên Kafka thật (xem `../03_adr_02_rule_engine.md`, mục 7.6).
- Kết quả mong đợi của các kịch bản `ADR02-*` giả định mô hình khóa Alert nêu ở ADR 02 mục 5.1, còn chờ TV2 xác nhận.
