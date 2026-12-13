# 📑 HẠNG MỤC 3 - TV1: QUẢN TRỊ RỦI RO & MA TRẬN TRUY VẾT XUYÊN MÔ HÌNH (CHƯƠNG 5 - PHẦN 2)

> **Phạm vi:** Phần **Kiểm chứng & Quản trị rủi ro** theo đề bài: danh mục **06–08 rủi ro có đối sách** và **truy vết tối thiểu 03 yêu cầu (`REQ-01`, `REQ-02`, `REQ-03`) xuyên suốt các mô hình** (Motivation $\rightarrow$ Business/FR $\rightarrow$ Application/Data $\rightarrow$ Technology $\rightarrow$ ADR $\rightarrow$ Prototype & Roadmap).

---

## 1. Danh Mục 07 Rủi Ro & Đối Sách Giảm Thiểu (Risk Catalog & Mitigation)

Các rủi ro dưới đây được nhận diện dựa trên ràng buộc của Biến thể B (độ trễ ngắn), kiến trúc Hybrid (`ADR-01`), và yêu cầu bảo vệ thông tin cá nhân (`FR-15` của TV2):

| Mã RR | Rủi ro & Hệ quả tiềm ẩn | Khả năng | Tác động | Mức độ | Đối sách giảm thiểu (Mitigation Strategy) | Thành phần chịu trách nhiệm |
|:---:|---|:---:|:---:|:---:|---|---|
| **RSK-01** | **Lệch dữ liệu & sai thứ tự đến giữa Batch và Stream:** Mã SV/mã môn không khớp giữa 4 nguồn, hoặc `Grade Event` đến *trước* khi `Admission Record` được nạp lô (đã nêu trong đánh đổi `ADR-01`). | Cao | Cao | **Nghiêm trọng** | 1. Chuẩn hóa theo `student_id` duy nhất và validate schema tại `SVC-01`, `SVC-02`; bản tin lỗi đẩy vào Dead-Letter Queue (DLQ).<br>2. `SVC-03` tạo hồ sơ tạm (placeholder) khi sự kiện stream đến trước, bổ sung khi lô Batch về.<br>3. Job đối soát (Reconciliation) hằng đêm so với nguồn gốc. | `SVC-01`, `SVC-02`, `SVC-03` |
| **RSK-02** | **Bão cảnh báo (Alert Storm / Alert Fatigue):** Giảng viên nhập điểm hàng loạt cuối kỳ (ví dụ 5.000 điểm cùng lúc) kích hoạt hàng trăm cảnh báo dồn dập khiến Cố vấn bỏ sót ca khẩn cấp. | Trung bình | Cao | **Cao** | 1. Phân cấp 3 mức độ `INFO` (`BR-04`), `WARNING` (`BR-01/02`), `CRITICAL` (`BR-03`) để ưu tiên xử lý.<br>2. Áp dụng cơ chế gom nhóm thông báo (Debouncing / Batch Digest theo cửa sổ thời gian) tại `SVC-05` trước khi gửi email/pop-up hàng loạt. | `SVC-04`, `SVC-05` |
| **RSK-03** | **Đứt kết nối hoặc mất sự kiện từ `LMS System` / `Grading System`:** Sự cố mạng nội bộ hoặc hệ thống LMS không hỗ trợ Webhook ổn định làm chậm cảnh báo vượt SLA < 30s. | Trung bình | Cao | **Cao** | 1. Sử dụng Message Broker phân tán (Kafka) lưu bền vững trên đĩa, kết hợp Retry với Exponential Backoff.<br>2. Bố trí Adapter dự phòng (short-cycle polling) trong `SVC-02` khi nguồn LMS không bắn Webhook (khớp lưu ý ở `ADR-01`). | `SVC-02` |
| **RSK-04** | **Lộ lọt thông tin nhạy cảm sinh viên (Data Privacy Breach):** Điểm số, cảnh báo học vụ hoặc thông tin cá nhân bị truy cập trái quyền (*liên quan trực tiếp `FR-15` của TV2*). | Thấp | Rất cao | **Cao** | 1. Áp dụng RBAC chặt chẽ tại `SVC-03` & `SVC-05`: Cố vấn chỉ xem sinh viên được phân công; Sinh viên chỉ xem hồ sơ mình; Ban Giám hiệu chỉ xem số liệu tổng hợp.<br>2. Mã hóa đường truyền (TLS 1.3), mã hóa lưu trữ (AES-256) và ghi Audit Log mọi truy cập trái quyền. | `SVC-03`, `SVC-05` |
| **RSK-05** | **Cảnh báo sai / trùng lặp do sửa điểm hoặc retry mạng:** Giảng viên nhập nhầm điểm rồi sửa lại, hoặc LMS gửi lặp sự kiện do mạng chập chờn gây hoang mang cho sinh viên. | Cao | Trung bình | **Cao** | 1. Lọc trùng ở `SVC-02` bằng `Idempotency Key` (`event_id`) lưu Redis.<br>2. Quản lý `version` điểm theo `DO-03`; khi điểm mới khiến điều kiện luật hết hiệu lực, `SVC-04` tự động chuyển `Academic Alert` sang `REVOKED` (`REQ-03`, `FR-12`). | `SVC-02`, `SVC-03`, `SVC-04` |
| **RSK-06** | **Nghẽn cổ chai & vượt ngưỡng SLA < 30s khi cao điểm:** Xử lý luật truy vấn trực tiếp đĩa cứng DB khi hàng nghìn điểm đẩy vào đồng thời gây trễ dây chuyền. | Trung bình | Cao | **Cao** | 1. Đánh giá luật trên luồng sự kiện in-memory (`SVC-04`) kết hợp đọc chỉ số `DO-05` cache sẵn trên Redis thay vì query SQL nặng (`ADR-02`).<br>2. Phân mảnh topic Kafka theo `student_id` để các worker xử lý song song. | `SVC-02`, `SVC-04` |
| **RSK-07** | **Khó khăn chuyển đổi quy trình vận hành (Change Management):** Cán bộ Phòng Đào tạo và Cố vấn quen sử dụng file Excel, ngại chuyển sang quy trình xử lý trên Portal mới. | Trung bình | Trung bình | **Trung bình** | 1. Triển khai chuyển đổi theo lộ trình **3 Phase** (Phase 1 song song đối soát với báo cáo cũ để tạo niềm tin số liệu trước khi bật cảnh báo tự động ở Phase 2).<br>2. Thiết kế giao diện "Single Pane of Glass" trực quan và tổ chức tập huấn theo vai trò. | Ban quản trị dự án & `SVC-05` |

---

## 2. Ma Trận Truy Vết Yêu Cầu Xuyên Mô Hình (End-to-End Traceability Matrix)

> **Ghi chú trạng thái:** các ô thuộc TV3 (BPMN 2, ADR-02, NFR, `mock-api/`, `test_scenarios/`) là **sản phẩm dự kiến** — TV3 đang thực hiện; cập nhật lại tên file / kết quả đo khi TV3 hoàn tất.

Bảng dưới đây chứng minh sự **nhất quán xuyên suốt** của 3 yêu cầu cốt lõi (`REQ-01`, `REQ-02`, `REQ-03`) từ tầng Động lực (TV1) $\rightarrow$ Nghiệp vụ & Ứng dụng/Dữ liệu (TV2) $\rightarrow$ Công nghệ, Ngoại lệ & Kiểm chứng (TV3) $\rightarrow$ Lộ trình & Rủi ro (TV1):

| Tầng Kiến trúc / Tiêu chí | `REQ-01`: Tích hợp đa nguồn tạo Student 360 & Dashboard | `REQ-02` (Biến thể B - Luồng chính): Phát hiện nguy cơ & Cảnh báo nhanh (< 30s) | `REQ-03` (Biến thể B - Luồng ngoại lệ): Chống trùng lặp & Thu hồi khi sửa điểm |
|:---|:---|:---|:---|
| **Motivation (TV1)**<br>*`archimate_motivation.png`* | • **Drivers:** `DRV-01`, `DRV-02`<br>• **Goal/Outcome:** `GOL-01` $\rightarrow$ `OUT-01` | • **Drivers:** `DRV-02`, `DRV-03`<br>• **Goal/Outcome:** `GOL-02` $\rightarrow$ `OUT-02` | • **Driver/Assessment:** `DRV-03`, `ASM-02`<br>• **Goal/Outcome:** `GOL-03` $\rightarrow$ `OUT-03` |
| **Business & FR (TV2)**<br>*`01_fr_bpmn_core.md`* | • **Processes:** Đồng bộ Dữ liệu Tuyển sinh & Cựu SV; Tư vấn Cá nhân hóa<br>• **FR:** `FR-01..06`, `FR-13`, `FR-15` | • **Process:** Giám sát Học vụ & Cảnh báo Sớm (**BPMN 1**)<br>• **Rules & FR:** `BR-01..04`, `FR-07..11`, `FR-14` (Cố vấn xử lý cảnh báo → `RESOLVED`) | • **Process:** Giám sát Học vụ & Luồng Ngoại lệ (**BPMN 2** — TV3)<br>• **FR:** `FR-12` (hiển thị trạng thái `REVOKED`) |
| **Application & Data (TV2)**<br>*`archimate_app_bus.png`*, *`c4_container.png`* | • **Services:** `SVC-01`, `SVC-02`, `SVC-03`, `SVC-05`<br>• **Data Objects:** `DO-01`, `DO-02`, `DO-03`, `DO-04`, `DO-05`<br>• **Schema:** `student_360_profile_schema.json` | • **Services:** `SVC-02`, `SVC-03` (chỉ số), `SVC-04`, `SVC-05`<br>• **Data Objects:** `DO-02`, `DO-03`, `DO-05`, `DO-06` (`ACTIVE`) | • **Services:** `SVC-02` (lọc trùng), `SVC-03` (cập nhật `version`), `SVC-04` (thu hồi), `SVC-05`<br>• **Data Objects:** `DO-03` (`event_id`, `version`), `DO-05`, `DO-06` (`REVOKED`) |
| **Technology & NFR (TV3)**<br>*`docs/03_tv3_realtime_alerting/`* | • **Hạ tầng (khớp C4 TV2):** Airflow/Python Batch, Staging Store, PostgreSQL JSONB, Web SPA | • **Hạ tầng:** API Gateway, Kafka Topic, In-memory Stream Engine, Redis State, WebSocket Push<br>• **NFR (TV3 chốt chỉ tiêu):** Latency < 30s, Throughput cao điểm | • **Hạ tầng:** Redis `Idempotency Key` cache, Dead-Letter Queue, Audit Store<br>• **NFR (TV3 chốt chỉ tiêu):** Chống trùng lặp 100%, thời gian thu hồi & xử lý ngoại lệ |
| **Quyết định Kiến trúc (ADR)** | **`ADR-01`** (TV2): Chọn Hybrid Integration (Batch cho Tuyển sinh/Việc làm + Stream cho LMS/Điểm) | **`ADR-01`** (ngân sách độ trễ ≈ 3s < 30s) & **`ADR-02`** (TV3: In-Memory Stream Rule Engine) | **`ADR-02`** (TV3): Đánh giá luồng + quản lý vòng đời trạng thái cảnh báo theo version |
| **Kiểm chứng & Prototype** | • **UI:** Tab Hồ sơ 360 & Dashboard thống kê (`mock-ui/`, `diagrams/ui/ui_dashboard.png`, `ui_student360_profile.png`)<br>• **Dữ liệu:** `student_360_profile_example.json` | • **UI:** Tab Cảnh báo nhanh & nút giả lập điểm < 3.0 (`mock-ui/`, `diagrams/ui/ui_alert_popup.png`)<br>• **API:** Kịch bản test luồng chính (`mock-api/`) | • **UI:** Nút "Sửa điểm & Thu hồi" (`mock-ui/`, `diagrams/ui/ui_alert_revoked.png`)<br>• **API:** Kịch bản trùng lặp & sửa điểm (`mock-api/` & `test_scenarios/`) |
| **Lộ trình & Rủi ro (TV1)**<br>*`archimate_migration.png`* | • **Phase:** Phase 1 (`WP-01`, `WP-02`) & Phase 3 (`WP-06`)<br>• **Rủi ro:** `RSK-01`, `RSK-04`, `RSK-07` | • **Phase:** Phase 2 (`WP-03`, `WP-04`, `WP-05`) & Phase 3 (`WP-07`)<br>• **Rủi ro:** `RSK-02`, `RSK-03`, `RSK-06` | • **Phase:** Phase 2 (`WP-03`, `WP-04`)<br>• **Rủi ro:** `RSK-01`, `RSK-05` |

---

## 3. Phân Tích Tác Động Khi Có Thay Đổi Giả Định (Impact Analysis Cho Bảo Vệ)

Nhằm chủ động ứng phó với tình huống giả định thay đổi của giảng viên khi bảo vệ đồ án, ma trận truy vết trên cho phép khoanh vùng nhanh phạm vi ảnh hưởng:

1. **Nếu bổ sung nguồn dữ liệu mới (ví dụ: Thẻ ra vào Thư viện / Ký túc xá):**
   - Nhờ `PRN-02` và `ADR-01`, kiến trúc lõi `SVC-03`, `SVC-04`, `SVC-05` không phải thiết kế lại: chỉ cần thêm một adapter vào `SVC-01` (nếu đồng bộ lô) hoặc một Kafka topic/producer mới vào `SVC-02` (nếu thời gian thực), và mở rộng một nhánh thuộc tính mới trong schema `DO-05 Student 360 Profile`.
2. **Nếu thay đổi ngưỡng quy tắc cảnh báo (ví dụ: nâng ngưỡng điểm kém `BR-01` từ `< 3.0` lên `< 4.0` hoặc rút ngắn SLA xuống `< 10 giây`):**
   - Thay đổi tập trung tại cấu hình luật của `SVC-04 Fast Alerting Engine` (không sửa `SVC-01`, `SVC-02`, `SVC-03`). Rủi ro tăng số cảnh báo (`RSK-02` bão cảnh báo) được kiểm soát bằng điều chỉnh cửa sổ gom nhóm tại `SVC-05`.
3. **Nếu giảng viên siết chặt quyền riêng tư (chỉ cho Cố vấn xem trạng thái cảnh báo mà không thấy điểm chi tiết môn khác):**
   - Thực thi trực tiếp tại lớp phân quyền RBAC & Projection của `SVC-03` và `SVC-05` (`FR-15`, đối sách `RSK-04`) mà không làm gián đoạn luồng tính toán cảnh báo nội bộ của `SVC-04`.
4. **Nếu nới SLA thành 15 phút hoặc 1 giờ:**
   - Xem lại `ADR-02`: polling định kỳ (Phương án 1) hoặc micro-batch đã đủ và rẻ hơn stream engine; `ADR-01` có thể giữ Hybrid nhưng thay CDC / Kafka bằng API lô chu kỳ ngắn.
   - Giữ nguyên: `SVC-03`, `DO-05`, `DO-06`, luật `BR-01..04`, BPMN 1 và cơ chế `version` / `REVOKED` của `REQ-03`.
5. **Nếu siết SLA còn 5 giây:**
   - Ngân sách hiện tại ≈ 3 giây (`ADR-01` mục 5) vẫn nằm trong 5 giây, nhưng dư địa rất mỏng: bỏ gom lô ≈ 1 giây ở `SVC-05` (cơ chế M7), bắt buộc nguồn có CDC / Webhook (không còn chỗ cho adapter polling), giám sát p99 chặt hơn (`NFR-09`).
6. **Nếu `LMS System` chỉ xuất file mỗi đêm, không có Webhook:**
   - `BR-02` chuyển sang nạp lô qua `SVC-01`. Luật này vốn tính theo ngày (> 14 ngày) nên trễ một đêm vẫn chấp nhận được; cảnh báo thời gian thực của `REQ-02` chỉ còn đúng cho điểm số. Cập nhật `GAP` và Phase 2 của lộ trình (chỉ stream `EXT-04`).
7. **Nếu các nguồn không có chung `student_id`:**
   - Thêm bước hợp nhất danh tính ở `SVC-01` / `SVC-02`: bảng ánh xạ và hàng chờ đối soát thủ công (`02_archimate_c4_schema.md` mục 3.4). Sự kiện chưa ánh xạ được thì chưa phát cảnh báo; `RSK-01` tăng mức.
8. **Nếu trường chỉ có một máy chủ, Kafka quá đắt:**
   - Thay Kafka bằng hàng đợi nhẹ (Redis Streams hoặc bảng outbox PostgreSQL). Vẫn giữ khóa chống trùng `event_id` và `version`; chấp nhận giảm thông lượng (`NFR-02`) và khả năng phát lại (`NFR-08`). Cách đánh giá luật trên luồng của `ADR-02` vẫn giữ, chỉ đổi broker.
