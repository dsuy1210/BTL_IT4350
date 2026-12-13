# 📑 HẠNG MỤC 1 - TV2: YÊU CẦU CHỨC NĂNG (FR) & BPMN 1 LUỒNG CHÍNH END-TO-END

> **Phạm vi:** `REQ-01` (tích hợp Student 360 + Dashboard) và `REQ-02` (cảnh báo nhanh < 30 giây).
> Phần xử lý trùng lặp / sửa điểm (`REQ-03`) do TV3 đặc tả chi tiết ở BPMN 2; tài liệu này chỉ nêu **hành vi hiển thị** của Portal (FR-12) để hai bên khớp nhau.
> Danh pháp tuân thủ `docs/00_universal_contract.md`: 4 nguồn `EXT-01..04`, 5 Core Services `SVC-01..05`, 6 Data Objects `DO-01..06`.

---

## 1. Tác nhân & Phạm vi hệ thống

| Tác nhân | Vai trò trong hệ thống |
|:---|:---|
| **Cố vấn học tập** | Người dùng chính của Portal: nhận cảnh báo, xem hồ sơ 360, tạo lịch tư vấn, đóng cảnh báo. |
| **Sinh viên** | Nhận email nhắc nhở học vụ; xem hồ sơ của chính mình. |
| **Giảng viên** | Nhập / sửa điểm trên `Grading System`, giao bài trên `LMS System` (nguồn phát sinh sự kiện). |
| **Ban Giám hiệu / Phòng Đào tạo** | Xem Dashboard thống kê toàn trường (chỉ đọc, dữ liệu đã tổng hợp). |

**Ngoài phạm vi (Out of scope):** thuật toán dự báo rủi ro bằng Machine Learning; chỉnh sửa dữ liệu gốc trên 4 hệ thống nguồn; chi tiết cơ chế chống trùng lặp (thuộc TV3 / `REQ-03`).

---

## 2. Quy tắc nghiệp vụ cảnh báo (Business Rules)

Các ngưỡng dưới đây lấy từ `REQ-02` trong Hợp đồng chung; **mức độ nghiêm trọng (severity) là đề xuất của TV2** để làm rõ cách `Fast Alerting Engine` phân loại, nhóm có thể điều chỉnh khi họp.

| Mã luật | Điều kiện kích hoạt | Nguồn dữ liệu | Severity (`DO-06`) |
|:---:|:---|:---|:---:|
| **BR-01** | Điểm kiểm tra / giữa kỳ < 3.0 (thang 10) | `Grade Event` (`DO-03`) | `WARNING` |
| **BR-02** | Sinh viên không có hoạt động LMS > 14 ngày liên tiếp (hoặc vắng > 3 buổi điểm danh) | `LMS Activity Log` (`DO-02`) | `WARNING` |
| **BR-03** | Cùng một sinh viên thỏa đồng thời BR-01 và BR-02 | `DO-02` + `DO-03` | `CRITICAL` |
| **BR-04** | Điểm trong khoảng 3.0 ≤ điểm < 4.0 (sát ngưỡng, cần theo dõi) | `DO-03` | `INFO` |

Vòng đời `Academic Alert`: `ACTIVE` → (`RESOLVED` khi Cố vấn đã can thiệp xong) hoặc (`REVOKED` khi điểm được đính chính làm **mọi** luật không còn đúng — `REQ-03`). Khi còn luật khác đúng thì Alert **giữ `ACTIVE` và hạ mức** (ví dụ `CRITICAL → WARNING` khi điểm đã sửa nhưng vẫn bỏ học LMS).

**Mô hình Alert (TV2 xác nhận theo đề xuất ADR-02 mục 5.1):** `alert_key = student_id`, tức **mỗi sinh viên có tối đa một Alert `ACTIVE`**. Alert lưu danh sách `triggers` (luật và môn đang vi phạm); mỗi sự kiện mới chỉ cập nhật Alert đó (thêm/bớt lý do, nâng hoặc hạ mức), không sinh bản ghi thứ hai. Dashboard của Portal hiển thị đúng mô hình này: một dòng cho mỗi sinh viên, cột lý do liệt kê các `triggers`.

**Giới hạn của bộ luật BR-01..04 (nêu rõ có chủ đích):**
- Luật được giữ **đơn giản có chủ đích** để Cố vấn hiểu được vì sao có cảnh báo, và để kiểm chứng được bằng kịch bản test (TC-01..TC-16).
- Hệ quả là luật còn thô: chỉ cần **một** bài kiểm tra < 3.0 là phát `WARNING`. Luật chưa xét trọng số bài (bài kiểm tra 15 phút và bài giữa kỳ như nhau), số tín chỉ học phần hay xu hướng điểm, nên có thể báo dư và góp phần gây "bão cảnh báo" (`RSK-02`).
- **Giảm thiểu đã có trong thiết kế:** mỗi sinh viên chỉ một Alert `ACTIVE` gộp mọi lý do (NFR-07); Alert đã `RESOLVED` không bị báo lại nếu không nặng hơn (TC-12); sửa điểm thì thu hồi hoặc hạ mức (REQ-03); ngưỡng nằm trong bảng `alert_rules`, đổi được khi đang chạy mà không phải triển khai lại (TC-13, ADR-02 mục 5.2).
- **Hướng cải tiến:** chỉ tính bài có trọng số từ một mức trở lên (dựa trên `exam_type` của `DO-03`), xét xu hướng (hai bài liên tiếp giảm), kết hợp số tín chỉ đang nợ. Dự báo bằng Machine Learning thuộc Hướng phát triển, ngoài phạm vi.

---

## 3. Bộ Yêu Cầu Chức Năng (FR)

Ký hiệu cột **Ưu tiên**: **M** = Must have, **S** = Should have. Cột **Service** cho biết Core Service chịu trách nhiệm chính.

### Nhóm 1 — Tích hợp & tổng hợp hồ sơ 360 (`REQ-01`)

| ID | Yêu cầu | Service | Data Object | Ưu tiên | Tiêu chí chấp nhận |
|:---:|:---|:---:|:---:|:---:|:---|
| **FR-01** | Nhận và lưu thông tin đầu vào của sinh viên từ `Admission System`. | SVC-01 | DO-01 | M | Sau mỗi lần đồng bộ lô, 100% bản ghi hợp lệ có `student_id` được upsert vào hồ sơ; bản ghi lỗi được ghi log & đưa vào hàng chờ xử lý lại. |
| **FR-02** | Thu nạp điểm học phần từ `Grading System`, tính CPA / GPA và số tín chỉ đạt, nợ. | SVC-02, SVC-03 | DO-03, DO-05 | M | Khi có `Grade Event` mới, các trường `cpa`, `gpa_latest`, `credits_*` trong hồ sơ được cập nhật trong vòng vài giây. |
| **FR-03** | Ghi nhận nhật ký học tập từ `LMS System`: đăng nhập cuối, tỷ lệ nộp bài, số buổi vắng. | SVC-02, SVC-03 | DO-02, DO-05 | M | `lms_summary.days_inactive` luôn phản ánh sự kiện LMS mới nhất của sinh viên. |
| **FR-04** | Thu nạp tình trạng việc làm cựu sinh viên từ `Career & Alumni System`. | SVC-01 | DO-04, DO-05 | S | Với sinh viên đã tốt nghiệp, trường `career_alumni_info` được điền; sinh viên đang học có các trường của `DO-04` (`alumni_id`, `company`, `role`, `salary_bracket`, `survey_year`) bằng `null`, `is_graduated = false`, chỉ có định hướng nghề nghiệp. |
| **FR-05** | Hợp nhất 4 nguồn thành **một** `Student 360 Profile` theo khóa `student_id` (Single Source of Truth). | SVC-03 | DO-05 | M | Mỗi `student_id` có đúng 1 hồ sơ; dữ liệu mâu thuẫn được xử lý theo quy tắc ở tài liệu 02 (mục 3.3; hợp nhất danh tính ở mục 3.4). |
| **FR-06** | Cung cấp API và giao diện tra cứu hồ sơ 360 trên một màn hình (Single Pane of Glass). | SVC-03, SVC-05 | DO-05 | M | Cố vấn nhập MSSV (hoặc bấm từ danh sách) và thấy đủ 4 nhóm thông tin; API `GET /api/v1/students/{student_id}/profile` trả về JSON hợp lệ theo `student_360_profile_schema.json`. |

### Nhóm 2 — Phát hiện nguy cơ & cảnh báo nhanh (`REQ-02`)

| ID | Yêu cầu | Service | Data Object | Ưu tiên | Tiêu chí chấp nhận |
|:---:|:---|:---:|:---:|:---:|:---|
| **FR-07** | Tự động đánh giá luật **BR-01 / BR-04** mỗi khi có `Grade Event`. | SVC-04 | DO-03 | M | Với điểm 2.5 → sinh cảnh báo `WARNING`; điểm 3.5 → `INFO`; điểm 6.0 → không cảnh báo. |
| **FR-08** | Tự động đánh giá luật **BR-02** dựa trên `LMS Activity Log` (kiểm tra theo sự kiện và quét định kỳ cho sinh viên không phát sinh sự kiện). | SVC-04 | DO-02 | M | Sinh viên 15 ngày không hoạt động bị gắn cảnh báo `WARNING` ở lần quét kế tiếp. |
| **FR-09** | Nâng mức `CRITICAL` khi thỏa đồng thời **BR-01 + BR-02** (BR-03). | SVC-04 | DO-02, DO-03 | M | Alert đang `WARNING` của sinh viên được nâng lên `CRITICAL`, không tạo bản ghi trùng (`alert_key = student_id`, xem mục 2). |
| **FR-10** | Sinh bản ghi `Academic Alert` (`alert_id`, `severity`, `trigger_reason`, `latency_seconds`, `status = ACTIVE`) **trong tối đa 30 giây** kể từ khi sự kiện phát sinh. | SVC-04 | DO-06 | M | `latency_seconds` thường < 30 theo `REQ-02` trong điều kiện tải bình thường (tỷ lệ phần trăm cụ thể do TV3 chốt ở NFR). |
| **FR-11** | Hiển thị cảnh báo tức thì trên Portal (pop-up/banner + dòng mới ở danh sách) và gửi email nhắc nhở tới sinh viên. | SVC-05 | DO-06 | M | Khi Alert mới được tạo, Dashboard của Cố vấn cập nhật không cần tải lại trang; email được xếp hàng gửi. |
| **FR-12** | Hiển thị đúng trạng thái `REVOKED` / `RESOLVED` của Alert và hồ sơ 360 sau khi điểm được đính chính. | SVC-05, SVC-03 | DO-05, DO-06 | M | Alert bị thu hồi hiển thị gạch ngang, không còn nằm trong bộ đếm "Active"; Alert bị hạ mức hiện mức mới và vẫn ở "Active"; hồ sơ 360 hiện điểm mới kèm `version`. *(Cơ chế: BPMN 2 và ADR-02 mục 5.4 của TV3.)* |

### Nhóm 3 — Dashboard & xử lý của Cố vấn

| ID | Yêu cầu | Service | Data Object | Ưu tiên | Tiêu chí chấp nhận |
|:---:|:---|:---:|:---:|:---:|:---|
| **FR-13** | Dashboard thống kê: tổng số sinh viên, số sinh viên có nguy cơ, số Alert đang `ACTIVE`, độ trễ cảnh báo gần nhất, danh sách sinh viên cần chú ý. | SVC-05 | DO-05, DO-06 | M | Các chỉ số khớp với dữ liệu hồ sơ 360 và bảng Alert tại cùng thời điểm. |
| **FR-14** | Cố vấn mở cảnh báo → xem hồ sơ 360 → tạo lịch hẹn tư vấn → đánh dấu `RESOLVED` khi xong. | SVC-05 | DO-06 | S | Mỗi thao tác đổi trạng thái được ghi lại (người thực hiện, thời điểm, hình thức can thiệp) vào `status_history`, `resolved_by`, `resolved_at` của Alert. |
| **FR-15** | Phân quyền xem dữ liệu: Cố vấn chỉ thấy sinh viên được phân công; Sinh viên chỉ thấy hồ sơ của mình; Ban Giám hiệu chỉ thấy số liệu tổng hợp. | SVC-05, SVC-03 | DO-05 | S | Truy cập trái quyền bị từ chối và ghi nhật ký (liên quan rủi ro lộ thông tin sinh viên của TV1). |

---

## 4. Đặc Tả Quy Trình Nghiệp Vụ BPMN 1 (Luồng chính End-to-End)

![BPMN 1 - Luồng chính End-to-End](diagrams/bpmn_core_flow.png)

*File nguồn: `diagrams/src/bpmn_core_flow.py` (sinh ra `bpmn_core_flow.svg` / `.png`). Muốn chỉnh sửa, sửa tọa độ trong file `.py` rồi chạy lại `python bpmn_core_flow.py`.*

### 4.1 Diễn giải từng bước

| Bước | Lane / Service | Hoạt động | Data Object | FR liên quan |
|:---:|:---|:---|:---:|:---:|
| 1 | Nguồn dữ liệu (EXT-03 / EXT-04) | Có điểm mới hoặc sinh viên phát sinh hoạt động LMS → nguồn phát sự kiện (Webhook / CDC). | DO-03, DO-02 | FR-02, FR-03 |
| 2 | `Stream Ingestion Gateway` (SVC-02) | Tiếp nhận, kiểm tra schema và `Idempotency Key`. Bản tin sai/trùng → rẽ sang luồng ngoại lệ **BPMN 2** (`REQ-03`). | DO-02, DO-03 | — |
| 3 | `Stream Ingestion Gateway` (SVC-02) | Bản tin hợp lệ được chuẩn hóa và phát lên Message Broker. Cổng song song (AND) tách hai nhánh xử lý. | — | — |
| 4a | `Student 360 Profile Service` (SVC-03) | **Nhánh A:** cập nhật `Student 360 Profile` (CPA, `days_inactive`, điểm môn). | DO-05 | FR-05 |
| 4b | `Fast Alerting Engine` (SVC-04) | **Nhánh B:** đánh giá luật BR-01..BR-04. Không vi phạm → kết thúc. | DO-02, DO-03 | FR-07..09 |
| 5 | `Fast Alerting Engine` (SVC-04) | Vi phạm → tạo `Academic Alert` trạng thái `ACTIVE`, ghi `latency_seconds`. | DO-06 | FR-10 |
| 6 | `Academic Portal & Notification Service` (SVC-05) | Đẩy cảnh báo realtime lên Dashboard (WebSocket) và gửi email nhắc sinh viên. | DO-06 | FR-11 |
| 7 | Cố vấn học tập | Xem cảnh báo, mở hồ sơ 360, hẹn tư vấn; xong thì đánh dấu `RESOLVED`. | DO-05, DO-06 | FR-06, FR-14 |

### 4.2 Sơ đồ tuần tự bổ trợ (Mermaid)

```mermaid
sequenceDiagram
    autonumber
    actor GV as Giảng viên / Sinh viên
    participant GS as Grading / LMS System
    participant SIG as Stream Ingestion Gateway (SVC-02)
    participant S360 as Student 360 Profile Service (SVC-03)
    participant FAE as Fast Alerting Engine (SVC-04)
    participant APN as Academic Portal & Notification (SVC-05)
    actor CV as Cố vấn học tập

    GV->>GS: Nhập điểm mới / tương tác LMS
    GS->>SIG: Grade Event / LMS Activity Log (Webhook / CDC)
    SIG->>SIG: Validate schema & kiểm tra Idempotency Key
    par Cập nhật hồ sơ
        SIG->>S360: Cập nhật Student 360 Profile
    and Đánh giá luật
        SIG->>FAE: Chuyển sự kiện qua Message Broker
        FAE->>FAE: Đánh giá BR-01..BR-04
        alt Vi phạm ngưỡng
            FAE->>APN: Academic Alert (ACTIVE) — mục tiêu < 30 s
            APN->>CV: Pop-up / Dashboard realtime
            APN->>GV: Email nhắc nhở sinh viên
            CV->>APN: Mở Student 360 Profile, hẹn tư vấn
        else Bình thường
            FAE-->>SIG: Kết thúc, không cảnh báo
        end
    end
```

---

### 4.3 Luồng Batch bổ trợ (FR-01, FR-04, FR-05)

BPMN 1 tập trung vào đường stream của Biến thể B. Đường batch nạp hai nguồn đổi chậm chạy song song theo lịch và hội tụ vào cùng hồ sơ 360:

```mermaid
sequenceDiagram
    autonumber
    participant AD as Admission System (EXT-01)
    participant CA as Career & Alumni System (EXT-02)
    participant BIS as Batch Ingestion Service (SVC-01)
    participant RAW as Staging & Raw Store
    participant S360 as Student 360 Profile Service (SVC-03)

    Note over BIS: Airflow DAG hằng ngày (Tuyển sinh) / hằng tháng (Việc làm)
    AD->>BIS: Lô Admission Record (DO-01) qua SFTP / JDBC
    CA->>BIS: Lô Employment Record (DO-04) qua REST
    BIS->>RAW: Lưu bản gốc để đối soát
    BIS->>BIS: Làm sạch, chuẩn hóa student_id (alumni_id → student_id)
    alt Bản ghi hợp lệ
        BIS->>S360: REST upsert theo student_id
        S360->>S360: Hồ sơ PLACEHOLDER (sự kiện đến trước) → COMPLETE
    else Bản ghi lỗi
        BIS->>RAW: Ghi log, đưa vào hàng chờ xử lý lại
    end
```

---

## 5. Truy vết yêu cầu (phần của TV2)

| Yêu cầu | FR | Thành phần kiến trúc | Minh chứng trong repo |
|:---:|:---|:---|:---|
| `REQ-01` | FR-01..06, FR-13 | SVC-01, SVC-02, SVC-03, SVC-05 | `02_archimate_c4_schema.md`, `schemas/student_360_profile_schema.json`, tab Hồ sơ 360 & Dashboard trong `mock-ui/` |
| `REQ-02` | FR-07..11, FR-14 | SVC-02, SVC-04, SVC-05 | BPMN 1, tab Cảnh báo nhanh trong `mock-ui/`, `03_adr_01_integration.md` |
| `REQ-03` | FR-12 (hiển thị) | SVC-03, SVC-05 | Phối hợp với BPMN 2 của TV3; nút "Sửa điểm & Thu hồi" trong `mock-ui/` |

---

## 6. Đối chiếu thiết kế với bộ chức năng chuẩn

Kiểm tra lại ngày 09/12/2026, cập nhật 13/12/2026: mỗi FR phải xuất hiện ở ít nhất một mô hình kiến trúc (BPMN / ArchiMate / C4), có chỗ chứa trong dữ liệu (schema `DO-05` / `DO-06`) và có minh chứng chạy được (Mock UI của TV2 hoặc Mock API của TV3).

| FR | Quy trình (BPMN) | ArchiMate / C4 | Dữ liệu (schema) | Minh chứng chạy được | Kết quả |
|:---:|:---|:---|:---|:---|:---:|
| FR-01 | Luồng batch mục 4.3 | SVC-01, Staging & Raw Store | `admission_record`, `profile_status` | Hồ sơ 360 nhóm "Nguồn Tuyển sinh" | ✅ |
| FR-02 | BPMN 1 bước 1–4a | SVC-02 → SVC-03 | `academic_progress.*`, `course_grades[].grade_version` | Hồ sơ 360 nhóm "Nguồn Quản lý điểm" (điểm kèm `version` và loại bài thi giữa kỳ / cuối kỳ); TC-17 | ✅ |
| FR-03 | BPMN 1 bước 1–4a | SVC-02 → SVC-03 | `lms_summary.*` | Hồ sơ 360 nhóm "Nguồn LMS"; nút "LMS vắng 15 ngày / hoạt động trở lại" gửi sự kiện thật tới Mock API | ✅ |
| FR-04 | Luồng batch mục 4.3 | SVC-01 | `career_alumni_info` | Hồ sơ 360 nhóm "Nguồn Việc làm" | ✅ |
| FR-05 | BPMN 1 bước 4a, mục 4.3 | SVC-03, Master DB | khóa `student_id`, survivorship (tài liệu 02 mục 3.3) | `student_360_profile_example.json` hợp lệ theo schema | ✅ |
| FR-06 | BPMN 1 bước 7 | SVC-03 REST, Portal Frontend | toàn bộ `DO-05` | Ô tra cứu MSSV + nút "Xem 360"; khi chạy qua Mock API, tab Hồ sơ 360 đọc điểm, LMS và Alert từ `/api/v1/students/{id}/profile` và `/api/v1/alerts`, mỗi khối có nhãn nguồn `Batch · EXT-0x` / `Stream · EXT-0x` | ✅ |
| FR-07 | BPMN 1 bước 4b | SVC-04 | `triggers[].rule_id` BR-01/04 | Nút "Điểm giữa kỳ < 3.0"; TC-01 | ✅ |
| FR-08 | BPMN 1 bước 4b (sự kiện) + bộ hẹn giờ (ADR-02 mục 5.3) | SVC-04 | `lms_summary.days_inactive`, `missed_attendance_count` | Kịch bản "Cường vắng LMS 15 ngày"; nút "REQ-02: LMS vắng 15 ngày" trên Mock API (nâng `WARNING → CRITICAL`); TC-10 | ✅ |
| FR-09 | BPMN 1 bước 5 | SVC-04 | `alert_key`, `triggers` | Kịch bản nâng `WARNING → CRITICAL`, không thêm dòng | ✅ |
| FR-10 | BPMN 1 bước 5 | SVC-04, Alerts & Audit Store | `latency_seconds` | Cột "Độ trễ (mô phỏng)"; số đo p50/p95/p99 ở TC-14 (chỉ là logic trong một tiến trình, không phải số đo SLA) | ✅ |
| FR-11 | BPMN 1 bước 6 | SVC-05 WebSocket + Email Server (SMTP) | — | Pop-up toast, bộ đếm cập nhật không tải lại trang | ✅ |
| FR-12 | BPMN 2 (TV3) | SVC-03, SVC-05 | `status`, `status_history` | Nút "Sửa điểm 8.0 & Thu hồi" (REVOKED), kịch bản hạ mức của An | ✅ |
| FR-13 | — | SVC-05 | `DO-05`, `DO-06` | 4 chỉ số Dashboard tính từ chính bảng Alert | ✅ |
| FR-14 | BPMN 1 bước 7 | SVC-05 | `resolved_by`, `resolved_at`, `status_history` | Hộp thoại "Xử lý" → RESOLVED kèm người & thời điểm | ✅ |
| FR-15 | — | SVC-03/05 RBAC, SSO / Identity Provider (C4) | `advisor_id` | Ô chọn vai trò; tra cứu `20205562` bị từ chối và ghi nhật ký | ✅ |

**Những chỗ lệch đã sửa trong lần đối chiếu này**

| Chỗ lệch | Trước | Sau |
|:---|:---|:---|
| Thu hồi khi sửa điểm | Mock UI thu hồi cảnh báo của An dù An vẫn vắng LMS 17 ngày (BR-02 còn đúng) | Thu hồi chỉ khi hết mọi luật; còn luật thì hạ mức, đúng ADR-02 mục 5.4 |
| Một Alert / sinh viên | Mock UI tạo thêm Alert `ACTIVE` thứ hai cho cùng sinh viên | Engine của prototype gộp theo `alert_key = student_id` |
| Dữ liệu mẫu | Trần Thị Bích "14 ngày, 3 buổi" nhưng bị gắn BR-02 (luật là > 14 ngày, > 3 buổi) | Sửa thành 15 ngày; mọi lý do cảnh báo nay do engine tính ra từ luật |
| FR-13 | Số liệu Dashboard tĩnh (38 nguy cơ, 2 Alert) không khớp bảng | Chỉ số tính từ hồ sơ và bảng Alert; số toàn trường chỉ hiện ở vai trò Ban Giám hiệu |
| FR-14 | Nút "Xử lý" chỉ hiện hộp thông báo | Có hộp thoại đóng cảnh báo, ghi `resolved_by` / `resolved_at`; schema có trường tương ứng |
| FR-15 | Không có minh chứng; C4 thiếu thành phần xác thực | Có chuyển vai trò, từ chối truy cập & nhật ký; C4 thêm SSO / Identity Provider và Email Server |
| FR-04 | Tiêu chí ghi `null` cho sinh viên đang học, mâu thuẫn với schema và bản ghi mẫu | Sửa tiêu chí: chỉ các trường `DO-04` là `null` |
| FR-01, FR-05 | Chưa có mô tả luồng batch và hồ sơ tạm | Thêm mục 4.3 và trường `profile_status` |
| FR-12 | Điểm sửa trong demo là 8.5, hợp đồng chung và ADR-02 dùng 8.0 | Thống nhất 8.0 ở UI, Mock API, test `tc03` / `tc04` và tài liệu |
| FR-06 | Tab Hồ sơ 360 chỉ có dữ liệu tĩnh, không phản ánh sự kiện | Khi chạy qua Mock API, điểm / LMS / Alert đọc từ API và tự cập nhật; có nhãn nguồn cho từng khối |
| FR-03, FR-08 | Không demo được sự kiện LMS qua Mock API | Thêm nút sự kiện LMS (vắng 15 ngày / hoạt động trở lại) |
| FR-13 | Dashboard Ban Giám hiệu ghi 1.420 SV, lệch giả định ~25.000 SV của TV1 | Sửa thành 25.000 SV, số liệu theo Viện cộng khớp tổng |
| FR-10 | Nhãn "SLA < 30s" màu xanh ngầm khẳng định đã đạt SLA | Đổi thành "mục tiêu SLA < 30s", độ trễ ghi rõ "mô phỏng" |
| Khóa `version` | Mock API dùng `(student_id, course_id)`: điểm cuối kỳ `version 1` bị coi là bản cũ của điểm giữa kỳ và bị bỏ qua; sửa điểm cuối kỳ thu hồi nhầm cảnh báo giữa kỳ | Thống nhất theo `(student_id, course_id, exam_type)` ở tài liệu 02, NFR-05 và Mock API; mỗi bài thi một bộ đếm. Kiểm thử TC-17 |
| Hình dạng `Grade Event` | Mock API bắt buộc `event_type` và không nhận `exam_type`, lệch `DO-03` của hợp đồng chung | Nhận đúng trường của `DO-03`; `event_type` không bắt buộc, `exam_type` mặc định `MIDTERM`; Alert có `trigger_reason` theo `DO-06`. Kiểm thử TC-18 |
| Mục 6 bị mất | Mục đối chiếu này bị mất khi gộp nhánh (commit `2c96da8`), trong khi README TV2 vẫn trỏ tới | Khôi phục mục 6 (cập nhật 13/12/2026) |
