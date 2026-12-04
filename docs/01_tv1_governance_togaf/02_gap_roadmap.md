# 📑 HẠNG MỤC 2 - TV1: PHÂN TÍCH KHOẢNG CÁCH (GAP ANALYSIS) & LỘ TRÌNH CHUYỂN ĐỔI (CHƯƠNG 5 - PHẦN 1)

> **Phạm vi:** Đối chiếu **Baseline / Target**, **Gap Analysis**, **Roadmap chuyển đổi 3 Giai đoạn** và sơ đồ **ArchiMate Implementation & Migration** trong TOGAF.
> Lộ trình được đồng bộ trực tiếp với quyết định tích hợp `ADR-01` của TV2 (*Phase 1 triển khai nhánh Batch $\rightarrow$ Phase 2 triển khai nhánh Stream Biến thể B $\rightarrow$ Phase 3 tích hợp Việc làm & tối ưu*) và các thành phần lõi `SVC-01..05`, `DO-01..06`.

---

## 1. Đối Chiếu Kiến Trúc Hiện Trạng (Baseline) Và Kiến Trúc Mục Tiêu (Target)

Bảng so sánh xuyên suốt **4 miền kiến trúc TOGAF** (Business, Data, Application, Technology):

| Miền TOGAF | Kiến trúc Hiện trạng (Baseline / As-Is) | Kiến trúc Mục tiêu (Target / To-Be) |
|:---|:---|:---|
| **Business Architecture** | • Quy trình xét cảnh cáo học vụ chạy thủ công cuối học kỳ.<br>• Cố vấn và Phòng Đào tạo tự ghép file Excel để tra cứu tình hình sinh viên.<br>• Không có quy trình thu hồi/đối soát cảnh báo tự động. | • Tự động hóa 3 quy trình nghiệp vụ lõi (khớp tầng Business của TV2): Đồng bộ dữ liệu lô, Giám sát học vụ & Cảnh báo sớm, Tư vấn cá nhân hóa.<br>• Cố vấn can thiệp tức thì (< 30s) ngay khi phát sinh điểm kém hoặc bỏ học LMS. |
| **Data Architecture** | • 4 CSDL rời rạc (`EXT-01..04`), thiếu khóa ánh xạ thống nhất giữa Tuyển sinh, Đào tạo và Việc làm.<br>• Không có mô hình tổng hợp `Student 360 Profile` (`DO-05`) hay lịch sử `Academic Alert` (`DO-06`). | • Chuẩn hóa khóa định danh `student_id` xuyên suốt 4 nguồn (ánh xạ `alumni_id` $\rightarrow$ `student_id`).<br>• Quản lý đầy đủ **6 Data Objects** (`DO-01..06`), áp dụng quy tắc hợp nhất Survivorship & `version` điểm. |
| **Application Architecture** | • 4 hệ thống nguồn hoạt động độc lập, không có tầng tích hợp trung tâm.<br>• Thiếu hoàn toàn dịch vụ tiếp nhận luồng sự kiện và động cơ đánh giá quy tắc cảnh báo. | • Triển khai **5 Core Services** (`SVC-01..05`):<br>  - `SVC-01 Batch Ingestion Service`<br>  - `SVC-02 Stream Ingestion Gateway`<br>  - `SVC-03 Student 360 Profile Service`<br>  - `SVC-04 Fast Alerting Engine`<br>  - `SVC-05 Academic Portal & Notification Service` |
| **Technology Architecture** | • Trao đổi dữ liệu qua xuất nhập file thủ công hoặc truy vấn trực tiếp vào hệ thống gốc.<br>• Không có hàng đợi sự kiện (Message Broker), bộ nhớ đệm (Cache) hay đẩy WebSocket. | • Kiến trúc Hybrid hướng sự kiện (`ADR-01`, `ADR-02`): API Gateway, Apache Kafka Broker (phân mảnh theo `student_id`), Redis (Idempotency Key & State Cache), PostgreSQL JSONB, WebSocket Push. |

---

## 2. Phân Tích Khoảng Cách (TOGAF Gap Analysis Matrix)

Ma trận Gap Analysis đối chiếu trực tiếp trạng thái Baseline và Target để xác định các thành phần cần **Xây mới (New)**, **Thay thế (Replaced)** hoặc **Giữ nguyên (Retained)**:

| Mã Gap | Khía cạnh / Thành phần | Hiện trạng (Baseline) | Mục tiêu (Target) | Phân loại | Dịch vụ & Gói công việc lấp Gap |
|:---:|:---|:---|:---|:---:|:---|
| **GAP-01** | **Thu thập dữ liệu lô & Chuẩn hóa ID** | Xuất file Excel thủ công từng học kỳ từ `EXT-01`, `EXT-02`; dễ lệch mã. | Đồng bộ lô tự động, làm sạch và ánh xạ khóa `student_id` duy nhất. | **Replaced** *(Thay thao tác thủ công)* | `SVC-01 Batch Ingestion Service` (**WP-01**, **WP-06**) |
| **GAP-02** | **Hợp nhất Hồ sơ Student 360** | Không tồn tại kho dữ liệu tổng hợp; dữ liệu nằm phân tán ở 4 hệ thống. | Kho Master DB + API cung cấp góc nhìn duy nhất `DO-05 Student 360 Profile`. | **New** *(Xây mới)* | `SVC-03 Student 360 Profile Service` (**WP-02**) |
| **GAP-03** | **Tiếp nhận sự kiện thời gian thực & Lọc trùng** | Không có cổng nhận Webhook/CDC; retry mạng dễ gây lặp dữ liệu. | Gateway chịu tải cao, validate schema và kiểm tra `Idempotency Key` (`event_id`). | **New** *(Xây mới)* | `SVC-02 Stream Ingestion Gateway` (**WP-03**) |
| **GAP-04** | **Đánh giá luật nhanh & Thu hồi ngoại lệ** | Xét cảnh cáo cuối kỳ; không tự cập nhật/thu hồi khi giảng viên sửa điểm. | Luật in-memory (`BR-01..04`) phát `Academic Alert` < 30s và tự động `REVOKED` khi sửa điểm. | **New** *(Xây mới)* | `SVC-04 Fast Alerting Engine` (**WP-04**) |
| **GAP-05** | **Cổng thông tin hợp nhất & RBAC** | Cố vấn xem điểm/LMS trên các web riêng; thiếu thông báo đẩy & phân quyền thống nhất. | Dashboard thời gian thực (WebSocket), Pop-up cảnh báo, gửi email & RBAC (`FR-15`). | **New** *(Xây mới)* | `SVC-05 Academic Portal & Notification` (**WP-02**, **WP-05**) |
| — | **4 Hệ thống nguồn (`EXT-01..04`)** | Đang vận hành phục vụ nghiệp vụ riêng tại trường. | Giữ nguyên chủ quyền dữ liệu gốc, chỉ mở cổng xuất Batch hoặc bắn Event/CDC. | **Retained** *(Giữ nguyên)* | Giao tiếp qua `SVC-01` & `SVC-02` (theo giả định `ASP-01`) |

---

## 3. Lộ Trình Chuyển Đổi 3 Giai Đoạn (Transformation Roadmap)

Để giảm thiểu rủi ro vận hành khi chuyển từ mô hình thủ công sang hệ thống thời gian thực, lộ trình được chia làm **3 Giai đoạn (Phases)** tăng tiến giá trị rõ rệt:

```
[PLT-0: Baseline] ──► [Phase 1 / PLT-1: Batch Student 360] ──► [Phase 2 / PLT-2: Stream & Fast Alerting (Biến thể B)] ──► [Phase 3 / PLT-3: Full 360 & Tối ưu]
```

### Phase 1: Xây Dựng Nền Tảng Data Hub & Batch Student 360 (`REQ-01` cơ bản)
- **Mục tiêu:** Thiết lập kho dữ liệu tập trung `Student 360 Profile` và chấm dứt việc tổng hợp Excel thủ công ở Phòng Đào tạo.
- **Gói công việc (`WP-01`, `WP-02`):**
  - Triển khai `SVC-01 Batch Ingestion Service` (Python + Airflow) nạp `DO-01 Admission Record` từ `EXT-01` và snapshot điểm ban đầu từ `EXT-04`. *(Đây là lần nạp đầu một lần (initial load) để có lịch sử điểm cho hồ sơ 360; từ Phase 2, mọi thay đổi điểm của `EXT-04` đi qua đường Stream/CDC của `SVC-02` đúng như `ADR-01` — `SVC-01` không đồng bộ điểm định kỳ.)*
  - Triển khai `SVC-03 Student 360 Profile Service` (PostgreSQL JSONB) với JSON Schema chuẩn và bộ quy tắc Survivorship theo `student_id`.
  - Phát hành `SVC-05` phiên bản đầu (Portal tra cứu hồ sơ 360 cơ bản) kèm lớp phân quyền RBAC (`FR-15`).
- **Tiêu chí nghiệm thu (Plateau `PLT-1`):** 100% sinh viên khóa đang học có hồ sơ `DO-05` tra cứu tập trung trên Portal; người dùng đúng vai trò chỉ xem được phạm vi dữ liệu được cấp phép.

### Phase 2: Triển Khai Luồng Real-time & Cảnh Báo Nhanh — Trọng Tâm Biến Thể B (`REQ-02`, `REQ-03`)
- **Mục tiêu:** Hiện thực hóa cam kết SLA < 30 giây của Biến thể B và xử lý an toàn luồng ngoại lệ trùng lặp/sửa điểm.
- **Gói công việc (`WP-03`, `WP-04`, `WP-05`):**
  - Triển khai `SVC-02 Stream Ingestion Gateway` (API Gateway + Kafka + Redis) kết nối CDC từ `EXT-04 Grading System` và Webhook từ `EXT-03 LMS System`; áp dụng kiểm tra `Idempotency Key` (`event_id`).
  - Triển khai `SVC-04 Fast Alerting Engine` chạy luật in-memory `BR-01..04`, phát `DO-06 Academic Alert` và tự động chuyển trạng thái `REVOKED` khi có `Grade Event` mang `version` cao hơn làm điều kiện luật hết hiệu lực.
  - Nâng cấp `SVC-05` bổ sung kết nối WebSocket Push, Pop-up cảnh báo tức thì (`FR-11`, `FR-12`) và cơ chế gom nhóm thông báo tránh bão cảnh báo.
- **Tiêu chí nghiệm thu (Plateau `PLT-2`):** Đo kiểm thực tế độ trễ từ lúc phát sinh `Grade Event` đến khi hiện cảnh báo trên UI < 30 giây; 100% bản tin lặp bị chặn; 100% cảnh báo sai do sửa điểm được thu hồi tự động.

### Phase 3: Tích Hợp Việc Làm, Đối Soát Toàn Diện & Tối Ưu Hóa (`REQ-01` đầy đủ)
- **Mục tiêu:** Khép kín vòng đời dữ liệu sinh viên từ nhập học đến sau tốt nghiệp và bảo đảm vận hành bền vững ở quy mô lớn.
- **Gói công việc (`WP-06`, `WP-07`):**
  - Tích hợp `EXT-02 Career & Alumni System` (`DO-04 Employment Record`) qua `SVC-01`, hoàn thiện nhánh ánh xạ `alumni_id` $\rightarrow$ `student_id`.
  - Thiết lập job đối soát dữ liệu hằng đêm (Reconciliation) giữa luồng Batch và Stream như đã cam kết trong đánh đổi của `ADR-01`.
  - Thực hiện kiểm thử tải cao điểm (kịch bản 5.000 điểm đẩy đồng thời), rà soát bảo mật và bàn giao sổ tay vận hành xử lý sự cố.
- **Tiêu chí nghiệm thu (Plateau `PLT-3`):** Hồ sơ 360 hợp nhất đủ 4 nguồn (`EXT-01..04`); hệ thống vượt qua bài kiểm thử tải cao điểm mà vẫn giữ SLA Biến thể B.

---

## 4. Sơ Đồ ArchiMate Tầng Implementation & Migration

![ArchiMate Implementation & Migration Layer](diagrams/archimate_migration.png)

*Ảnh xuất trực tiếp từ Archi 5.10. File nguồn mở trong Archi: [`diagrams/student360_tv1_togaf.archimate`](diagrams/student360_tv1_togaf.archimate) (View `02 - Implementation & Migration Layer (TV1)`) và [`diagrams/student360_tv1_togaf_exchange.xml`](diagrams/student360_tv1_togaf_exchange.xml).*

### Liên kết với các quyết định kiến trúc của nhóm
- **Khớp `ADR-01` (TV2):** Gói `WP-01` và `WP-06` xây dựng nhánh Batch (`SVC-01`) trước ở Phase 1 & Phase 3, tách biệt rạch ròi với gói `WP-03` triển khai nhánh Stream (`SVC-02`) ở Phase 2; rủi ro sự kiện Stream đến trước lô Batch được xử lý bằng placeholder profile tại `WP-02`.
- **Khớp `ADR-02` (TV3):** Gói `WP-04` hiện thực hóa In-Memory Stream Rule Engine (`SVC-04`) ở Phase 2, làm tiền đề cho kịch bản kiểm chứng ngoại lệ ở Chương 4.
