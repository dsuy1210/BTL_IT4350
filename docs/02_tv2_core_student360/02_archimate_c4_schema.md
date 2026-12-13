# 📑 HẠNG MỤC 2 - TV2: ARCHIMATE (BUSINESS & APPLICATION), CẤU TRÚC DỮ LIỆU STUDENT 360 & C4 CONTAINER

> Tất cả sơ đồ dùng đúng danh pháp Hợp đồng chung: `EXT-01..04`, `SVC-01..05`, `DO-01..06`.
> File nguồn sơ đồ nằm ở `diagrams/src/` (Python sinh SVG, không cần cài thêm thư viện); ảnh PNG/SVG nằm ở `diagrams/`.

---

## 1. Sơ đồ ArchiMate tầng Nghiệp vụ & Ứng dụng

![ArchiMate Business & Application](diagrams/archimate_app_bus.png)

### 1.1 Tầng Business

| Loại phần tử | Phần tử | Ghi chú |
|:---|:---|:---|
| Business Actor | Sinh viên, Giảng viên, Cố vấn học tập, Ban Giám hiệu | Giảng viên *kích hoạt* quy trình giám sát thông qua việc nhập điểm / giao bài. |
| Business Process | Đồng bộ Dữ liệu Tuyển sinh & Cựu sinh viên; Giám sát Học vụ & Cảnh báo Sớm; Tư vấn Học tập & Can thiệp Cá nhân hóa | Process *realize* các Business Service. |
| Business Service | Dịch vụ Báo cáo Đào tạo; Dịch vụ Cảnh báo Tức thì; Dịch vụ Tra cứu Hồ sơ Sinh viên 360 | Business Service *phục vụ* (serve) các Actor. |

### 1.2 Tầng Application

| Core Service (Application Component) | Data Object truy cập | Phục vụ Business Process |
|:---|:---|:---|
| `SVC-01` Batch Ingestion Service | `DO-01` Admission Record, `DO-04` Employment Record | Đồng bộ Dữ liệu Tuyển sinh & Cựu sinh viên |
| `SVC-02` Stream Ingestion Gateway | `DO-02` LMS Activity Log, `DO-03` Grade Event | (hạ tầng nội bộ: cấp dữ liệu cho SVC-03 và SVC-04) |
| `SVC-03` Student 360 Profile Service | `DO-05` Student 360 Profile | Giám sát Học vụ & Cảnh báo Sớm |
| `SVC-04` Fast Alerting Engine | `DO-06` Academic Alert (ghi); `DO-05` (đọc chỉ số, ghi lại `risk_assessment`) | Giám sát Học vụ & Cảnh báo Sớm |
| `SVC-05` Academic Portal & Notification Service | Đọc `DO-05`, `DO-06` | Tư vấn Học tập & Can thiệp; Giám sát Học vụ & Cảnh báo Sớm |

Luồng dữ liệu giữa các Core Services (chấm số trong sơ đồ):
1. `SVC-01 → SVC-03`: dữ liệu Tuyển sinh / Việc làm đã chuẩn hóa.
2. `SVC-02 → SVC-03`: `Grade Event`, `LMS Activity Log` cập nhật hồ sơ.
3. `SVC-03 → SVC-04`: chỉ số hiện tại (CPA, số ngày không hoạt động LMS).
4. `SVC-04 → SVC-05`: `Academic Alert` (`ACTIVE` / `REVOKED`).
5. `SVC-02 → SVC-04`: sự kiện thô để đánh giá luật tức thì.
6. `SVC-03 → SVC-05`: hồ sơ 360 hiển thị trên Portal.

---

## 2. Sơ đồ C4 Container (Level 2)

![C4 Container](diagrams/c4_container.png)

**Công nghệ trong sơ đồ là đề xuất** để làm rõ ranh giới triển khai; hạ tầng chi tiết (cụm Kafka, Redis, node xử lý luồng) do TV3 đặc tả ở ArchiMate Technology và phải khớp với bảng ánh xạ dưới đây.

| Core Service | Container đề xuất | Kho dữ liệu đi kèm | Giao thức chính |
|:---|:---|:---|:---|
| `SVC-01` | Python + Apache Airflow | Staging & Raw Store (PostgreSQL / MinIO) | SFTP / JDBC / REST (theo lô) → REST upsert sang SVC-03 |
| `SVC-02` | API Gateway + Schema Registry | Message Broker (Kafka), Redis (Idempotency Key) | HTTPS Webhook, CDC (Debezium) → publish topic |
| `SVC-03` | Spring Boot REST API | Student 360 Master DB (PostgreSQL JSONB), Redis | REST / SQL |
| `SVC-04` | Kafka Streams / Flink (luật in-memory) | Alerts & Audit Store (PostgreSQL), đọc Redis | Consume Kafka → push Alert |
| `SVC-05` | Node.js REST + WebSocket; Web SPA | — | WebSocket + JSON/HTTPS, SMTP |
| (dùng chung) | Email Server (SMTP) của trường | — | SMTP — gửi thư nhắc sinh viên (FR-11) |
| (dùng chung) | SSO / Identity Provider (OIDC / CAS) | — | OIDC — xác thực và cấp vai trò cho RBAC (FR-15, giả định ASP-06) |

---

## 3. Cấu trúc dữ liệu Hồ sơ Student 360 (`DO-05`)

### 3.1 Gom 4 nguồn vào một hồ sơ

![Data lineage Student 360](diagrams/student360_lineage.png)

### 3.2 Bảng ánh xạ trường dữ liệu

| Nhóm trường trong `Student 360 Profile` | Nguồn | Data Object | Cơ chế nạp | Trường chính |
|:---|:---|:---:|:---:|:---|
| `personal_info`, `admission_record` | `EXT-01 Admission System` | `DO-01` | Batch (SVC-01) | `student_id`, `full_name`, `entry_year` (→ `cohort`), `major`, `admission_score`, `high_school` |
| `academic_progress` | `EXT-04 Grading System` | `DO-03` | Stream / CDC (SVC-02) | `cpa`, `gpa_latest`, `credits_accumulated`, `credits_debt`, `course_grades[]` (điểm theo môn, `grade_version`, `last_event_id`) |
| `lms_summary` | `EXT-03 LMS System` | `DO-02` | Stream / Webhook (SVC-02) | `last_login_timestamp`, `days_inactive`, `assignment_completion_rate`, `missed_attendance_count` |
| `career_alumni_info` | `EXT-02 Career & Alumni System` | `DO-04` | Batch (SVC-01) | `alumni_id`, `company`, `role`, `salary_bracket`, `survey_year`, `is_graduated`, `current_status`, `target_company`, `skills[]` |
| `risk_assessment` | Tính ra bởi `SVC-04` | `DO-06` | Ghi lại sau mỗi lần đánh giá luật | `current_risk_level`, `active_alerts[]` (`alert_id`, `severity`, `status`...) |

> **Đối chiếu với Hợp đồng chung:** schema giữ đủ các trường của `DO-01` (`entry_year`; `cohort` là trường dẫn xuất, ví dụ 2021 → K66) và `DO-04` (`alumni_id`, `company`, `role`, `salary_bracket`, `survey_year`); `course_grades[].grade_version` / `last_event_id` truy về `DO-03.version` / `event_id`; `active_alerts[].latency_seconds` lấy từ `DO-06`.

### 3.3 Khóa & quy tắc hợp nhất (Survivorship)

| Vấn đề | Quy tắc đề xuất |
|:---|:---|
| Khóa định danh | `student_id` là khóa duy nhất giữa 4 nguồn; `alumni_id` của `DO-04` được ánh xạ về `student_id` khi sinh viên tốt nghiệp. |
| Điểm bị sửa (nhiều `version`) | Giữ `version` cao nhất của cùng `(student_id, course_id, exam_type)`: **mỗi bài thi một bộ đếm** (khớp NFR-05 của TV3), nên điểm cuối kỳ là sự kiện mới chứ không phải bản sửa của điểm giữa kỳ. Trường `grade_version` trong hồ sơ là version của lần cập nhật gần nhất của môn; version của từng bài được giữ ở state store để chống ghi đè; các phiên bản cũ lưu ở lịch sử để truy vết. |
| Hồ sơ tạm | `profile_status = PLACEHOLDER` khi sự kiện đến trước lô Tuyển sinh, chuyển `COMPLETE` khi đủ dữ liệu. |
| Mức rủi ro hồ sơ | `current_risk_level` suy ra từ Alert `ACTIVE`: không có → `LOW`, `INFO` → `MEDIUM`, `WARNING` → `HIGH`, `CRITICAL` → `CRITICAL`. |
| Cảnh báo | Mỗi sinh viên tối đa một Alert `ACTIVE` (`alert_key = student_id`), lý do lưu ở `triggers[]`, lịch sử đổi trạng thái ở `status_history[]`. |
| Phân quyền | `advisor_id` xác định Cố vấn được xem hồ sơ (FR-15). |
| Sự kiện đến trước hồ sơ | Nếu `Grade Event` / `LMS Activity Log` đến trước bản ghi Tuyển sinh, `SVC-03` tạo hồ sơ tạm (placeholder) và bổ sung khi lô Tuyển sinh về (xem ADR 01 mục 4). |
| Giá trị dẫn xuất | `days_inactive`, `cpa`, `credits_debt` do `SVC-03` tính lại mỗi lần có sự kiện; không nhận từ nguồn. |
| Dữ liệu cá nhân | Chỉ trường cần thiết hiển thị cho đúng vai trò (xem FR-15). |

### 3.4 Hợp nhất danh tính (Identity Resolution)

| Vấn đề | Quy tắc |
|:---|:---|
| Khóa chính | `student_id`, cấp khi nhập học và dùng chung ở `EXT-01`, `EXT-03`, `EXT-04` (giả định `ASP-03`). |
| Nguồn Việc làm dùng `alumni_id` | Bảng ánh xạ `alumni_student_map (alumni_id, student_id, issued_at)` do **Phòng Công tác Sinh viên** cấp khi sinh viên tốt nghiệp. `SVC-01` tra bảng này khi nạp lô `DO-04`. |
| Không tìm thấy ánh xạ | Bản ghi vào **hàng chờ đối soát thủ công**, chưa ghi vào hồ sơ. **Không tự ghép theo họ tên / ngày sinh**, vì trùng tên rất phổ biến và ghép sai còn nguy hiểm hơn thiếu dữ liệu. |
| Sự kiện stream có `student_id` chưa có hồ sơ | Tạo hồ sơ tạm `PLACEHOLDER` (mục 3.3), bổ sung khi lô Tuyển sinh về. |

**Vai trò của nguồn Việc làm (`EXT-02`):** nguồn này **không tham gia luật cảnh báo**. Nó phục vụ **phân tích dài hạn cấp trường**, ví dụ tỷ lệ có việc làm theo ngành, theo điểm đầu vào hoặc theo CPA khi ra trường, cho Ban Giám hiệu và công tác tuyển sinh. Với sinh viên đang học, hồ sơ chỉ có phần định hướng nghề nghiệp; các trường của `DO-04` bằng `null` (FR-04). Vì vậy nguồn này được nạp theo lô, ưu tiên thấp và triển khai ở Phase 3 của lộ trình.

### 3.5 Phân quyền theo trường dữ liệu & bảo vệ dữ liệu cá nhân

Hồ sơ 360 gom điểm số, trường THPT, thông tin liên lạc và tình trạng việc làm. Đây là **dữ liệu cá nhân**, phải xử lý đúng mục đích (hỗ trợ học tập), có cơ sở pháp lý và được bảo vệ theo **Nghị định 13/2023/NĐ-CP** về bảo vệ dữ liệu cá nhân. Quyền xem (FR-15) theo nhóm trường:

| Nhóm trường | Cố vấn học tập (chỉ SV được phân công) | Sinh viên (chỉ hồ sơ của mình) | Ban Giám hiệu |
|:---|:---:|:---:|:---:|
| `personal_info` (email, điện thoại) | Xem | Xem | Không |
| `admission_record` (điểm thi, trường THPT) | Xem | Xem | Chỉ số tổng hợp theo ngành / khóa |
| `academic_progress`, `lms_summary` | Xem | Xem | Chỉ số tổng hợp |
| `career_alumni_info`: định hướng, kỹ năng | Xem | Xem | Chỉ số tổng hợp |
| `career_alumni_info`: `company`, `salary_bracket` | **Không** | Xem | **Chỉ tổng hợp ẩn danh**, mỗi nhóm thống kê ≥ 10 người để tránh nhận diện ngược |
| `risk_assessment`, Academic Alert | Xem & xử lý (FR-14) | Xem cảnh báo của mình | Chỉ số tổng hợp |

**Biện pháp đi kèm:** phân quyền thực thi ở tầng API (`SVC-03`) chứ không chỉ ẩn trên giao diện; mọi lượt tra cứu, kể cả bị từ chối, được ghi nhật ký truy cập (prototype đã minh họa); bản tin trên Kafka chỉ mang `student_id`, không mang họ tên hay thông tin liên lạc; mã hóa khi truyền và khi lưu theo đối sách `RSK-04` của TV1.

### 3.6 JSON Schema

Định nghĩa đầy đủ ở `schemas/student_360_profile_schema.json` (JSON Schema 2020-12). Bản ghi mẫu hợp lệ của sinh viên 20210001: `schemas/student_360_profile_example.json` (đã kiểm tra khớp schema).

---

## 4. Danh mục sản phẩm bàn giao của Hạng mục 2

| Sản phẩm | File |
|:---|:---|
| ArchiMate Business & Application | `diagrams/archimate_app_bus.png` / `.svg` |
| C4 Container | `diagrams/c4_container.png` / `.svg` |
| Sơ đồ gom 4 nguồn vào hồ sơ 360 | `diagrams/student360_lineage.png` / `.svg` |
| JSON Schema hồ sơ 360 + bản ghi mẫu | `schemas/student_360_profile_schema.json`, `schemas/student_360_profile_example.json` |
| Mã nguồn sinh sơ đồ | `diagrams/src/*.py` |
