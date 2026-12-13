# 📑 HẠNG MỤC 1 - TV1: BỐI CẢNH, ĐỘNG LỰC & TẦM NHÌN KIẾN TRÚC (CHƯƠNG 1)

> **Phạm vi:** Phần **Phân tích & TOGAF** (Bối cảnh, Giả định, Stakeholders, Architecture Vision, Baseline) và **ArchiMate Motivation Layer** cho Chủ đề VIII — *Student 360 & Data Hub (Biến thể B: Cảnh báo nhanh)*.
> Danh pháp tuân thủ tuyệt đối [`docs/00_universal_contract.md`](../00_universal_contract.md) (`EXT-01..04`, `SVC-01..05`, `DO-01..06`, `REQ-01..03`) và khớp trực tiếp với các yêu cầu chức năng `FR-01..15`, quy tắc nghiệp vụ `BR-01..04` của TV2.

---

## 1. Bối Cảnh Tổ Chức & Phát Biểu Bài Toán

### 1.1 Hồ sơ tổ chức giả định
- **Tổ chức:** Trường Đại học Kỹ thuật đa ngành (quy mô giả định ~25.000 sinh viên chính quy, ~1.200 giảng viên, 45 chương trình đào tạo).
- **Thực trạng vận hành (As-Is):** Dữ liệu phục vụ theo dõi hành trình học tập của một sinh viên hiện bị phân mảnh trên **4 hệ thống độc lập**:
  1. `EXT-01 Admission System`: Quản lý hồ sơ đầu vào tuyển sinh.
  2. `EXT-02 Career & Alumni System`: Quản lý khảo sát việc làm và cựu sinh viên.
  3. `EXT-03 LMS System`: Quản lý hoạt động học tập trực tuyến (đăng nhập, nộp bài, điểm danh).
  4. `EXT-04 Grading System`: Quản lý điểm kiểm tra, giữa kỳ, cuối kỳ và học vụ.

### 1.2 Các vấn đề cốt lõi (Pain Points) & Trọng tâm Biến thể B
1. **Dữ liệu rời rạc (Siloed Data):** Cố vấn học tập và Phòng Đào tạo không có góc nhìn tổng thể về một sinh viên; muốn đánh giá tình hình học tập phải tra cứu rời rạc trên nhiều hệ thống hoặc chờ xuất file Excel tổng hợp cuối kỳ.
2. **Phát hiện nguy cơ quá muộn (Vấn đề trọng tâm của Biến thể B):** Sinh viên trượt bài kiểm tra giữa kỳ hoặc bỏ học nhiều tuần trên LMS chỉ được phát hiện khi hội đồng xét cảnh cáo học vụ họp vào cuối học kỳ — lúc này sinh viên đã mất cơ hội cải thiện điểm hoặc quá muộn để tư vấn kịp thời.
3. **Thiếu tin cậy khi dữ liệu thay đổi:** Khi giảng viên nhập nhầm điểm rồi sửa lại, hoặc khi LMS gửi lặp sự kiện do lỗi mạng, nếu thiếu cơ chế kiểm soát phiên bản và lọc trùng thì hệ thống dễ phát cảnh báo giả, gây hoang mang cho Cố vấn và sinh viên.

### 1.3 Giá trị nghiệp vụ của cảnh báo nhanh (vì sao cần nhanh)
Đề bài chỉ yêu cầu điểm và hoạt động học tập phản ánh lên cảnh báo *"trong thời gian ngắn"*. Con số **< 30 giây** là giả định `ASP-04` của nhóm (mục 2), dùng để biến yêu cầu định tính thành chỉ tiêu kiểm chứng được. Cố vấn học tập không phản ứng trong 30 giây, nên giá trị của cảnh báo nhanh không nằm ở bản thân con số 30 giây mà ở ba điểm sau:

1. **Kịp can thiệp trong kỳ, không phải cuối kỳ.** Cảnh báo đến ngay trong buổi giảng viên nhập điểm, khi sinh viên còn đủ thời gian trước các mốc như hạn rút học phần, hạn đăng ký học lại hay kỳ thi cuối kỳ. Hiện trạng (mục 1.2) là chỉ phát hiện khi hội đồng xét học vụ họp cuối kỳ.
2. **Thu hồi cảnh báo sai trước khi gây hại (`REQ-03`).** Khi giảng viên sửa điểm nhập nhầm, cảnh báo cũ phải được thu hồi hoặc hạ mức gần như ngay lập tức. Nếu thu hồi chậm (ví dụ chờ lô ETL hằng đêm), email cảnh báo sai đã đến sinh viên. Đây là lý do thực sự cần độ trễ tính bằng giây chứ không phải giờ.
3. **Không phải quét toàn bộ CSDL theo chu kỳ (`PRN-03`).** Luật được đánh giá trên từng sự kiện, nên đợt nhập 5.000 điểm cuối kỳ không gây nghẽn CSDL gốc như khi polling (`ADR-02`).

**Vì sao chọn 30 giây mà không phải 5 phút hay 1 giờ:** ngân sách thiết kế từng chặng chỉ ≈ 3 giây (`ADR-01` mục 5), nên 30 giây là trần có dư địa khoảng 10 lần, đủ chịu tải đỉnh mà không phải tinh chỉnh quá mức. Nếu giảng viên nới yêu cầu thành 15 phút hoặc 1 giờ, polling hoặc micro-batch là đủ và rẻ hơn; xem phân tích tác động ở `03_risks_traceability.md` mục 3.

**Đánh đổi được thừa nhận:** kiến trúc hướng sự kiện (Kafka, Kafka Streams, Redis) tốn chi phí vận hành hơn batch thuần. Nhóm giảm thiểu bằng hai cách: chỉ stream hai nguồn cần tức thì (LMS, Điểm), còn Tuyển sinh và Việc làm vẫn chạy batch (`ADR-01`); và **Phase 1 của lộ trình vẫn là batch** (`02_gap_roadmap.md`), Phase 2 mới bật luồng stream.

---

## 2. Các Giả Định Của Bài Toán (Assumptions)

Theo quy định của đề bài, nhóm xác định rõ **06 giả định kiến trúc** và bảo đảm **không làm mất đi ràng buộc chính của Biến thể B** (phản ánh biến động điểm & hoạt động học tập lên cảnh báo trong thời gian ngắn):

| Mã | Giả định (Assumption) | Tác động & Ràng buộc giữ nguyên của Biến thể B |
|:---:|:---|:---|
| **ASP-01** | Cả 4 hệ thống nguồn (`EXT-01..04`) giữ nguyên chủ quyền dữ liệu gốc; Data Hub chỉ thu thập/đồng bộ về, không ghi ngược thay đổi dữ liệu tại hệ thống nguồn. | Giúp Data Hub tách biệt khỏi tải tác nghiệp gốc, tập trung tối ưu đường đọc & luồng cảnh báo nhanh (khớp Out of Scope trong `01_fr_bpmn_core.md`). |
| **ASP-02** | `EXT-01` và `EXT-02` hỗ trợ xuất dữ liệu theo lô định kỳ (Batch API/CSV/SFTP); `EXT-03 LMS System` hỗ trợ Webhook và `EXT-04 Grading System` hỗ trợ CDC / API Event theo thời gian thực. | Đảm bảo nguồn kích hoạt Biến thể B (`EXT-03`, `EXT-04`) phát sự kiện tức thì mà không bị nghẽn bởi chu kỳ batch. |
| **ASP-03** | Sinh viên có một mã định danh thống nhất `student_id` xuyên suốt 4 nguồn (`alumni_id` ở `EXT-02` được ánh xạ về `student_id` khi tốt nghiệp). | Cho phép hợp nhất chuẩn xác thành một `Student 360 Profile` duy nhất (`REQ-01`), không đánh mất vết cảnh báo. |
| **ASP-04** | Ngưỡng SLA "thời gian ngắn" của Biến thể B được định lượng cụ thể là **< 30 giây** từ lúc phát sinh `Grade Event` / `LMS Activity Log` đến khi `Academic Alert` hiển thị trên Portal của Cố vấn trong điều kiện tải bình thường. | Biến yêu cầu định tính *"trong thời gian ngắn"* thành chỉ tiêu kiểm chứng được ở `REQ-02`, ADR 01, ADR 02 và Mock API. |
| **ASP-05** | Nhà trường có hạ tầng máy chủ nội bộ / Private Cloud đủ năng lực triển khai cụm Message Broker, In-Memory Cache và CSDL quan hệ tách biệt cho Data Hub. | Khả thi triển khai kiến trúc Hybrid + Stream Rule Engine để đáp ứng tải cao điểm nhập điểm cuối kỳ. |
| **ASP-06** | Cổng thông tin tích hợp cơ chế xác thực SSO của trường; quyền truy cập dữ liệu chi tiết tuân thủ phân vai (Cố vấn chỉ xem sinh viên được phân công, BGH xem số liệu tổng hợp). | Bảo đảm yêu cầu an toàn thông tin cá nhân sinh viên (`FR-15`) song song với tốc độ cảnh báo. |

---

## 3. Phân Tích Các Bên Liên Quan (Stakeholder Analysis)

Danh sách các bên liên quan khớp đồng nhất với 4 Business Actors trong tầng Business (`archimate_app_bus.png` của TV2) và bổ sung vai trò quản trị dữ liệu của Phòng Đào tạo:

| Mã | Bên liên quan (Stakeholder) | Vai trò trong hệ thống | Mối quan tâm chính (Concerns) | Giá trị / Kỳ vọng từ Kiến trúc mục tiêu |
|:---:|:---|:---|:---|:---|
| **STK-01** | **Ban Giám hiệu** *(Executive Board)* | Lãnh đạo ra quyết định chiến lược đào tạo | Tỷ lệ tốt nghiệp đúng hạn, tỷ lệ cảnh cáo/thôi học, hiệu quả đầu tư chuyển đổi số. | Dashboard tổng hợp toàn trường chính xác, theo dõi được xu hướng rủi ro theo khoa/khóa (chỉ đọc tổng hợp — `FR-15`). |
| **STK-02** | **Phòng Đào tạo** *(Academic Affairs)* | Đơn vị quản trị dữ liệu học vụ & quy chế | Sai lệch dữ liệu giữa các hệ thống nguồn, tốn nhân lực tổng hợp báo cáo Excel cuối kỳ. | Tự động hóa tích hợp đa nguồn, đối soát nhất quán hồ sơ `Student 360 Profile`, giảm thao tác thủ công. |
| **STK-03** | **Cố vấn học tập** *(Academic Advisor)* | Người dùng chính của Portal & quy trình can thiệp | Biết quá muộn khi sinh viên có điểm kém/bỏ học; sợ bị quá tải bởi cảnh báo trùng hoặc cảnh báo sai. | Nhận `Academic Alert` tức thì (< 30 giây), mở ngay `Student 360 Profile` trên 1 màn hình để tư vấn, và cảnh báo tự thu hồi khi giảng viên sửa điểm. |
| **STK-04** | **Giảng viên** *(Lecturer)* | Tác nhân kích hoạt sự kiện trên `EXT-03`, `EXT-04` | Lo ngại việc nhập/sửa nhầm điểm trên hệ thống đào tạo gây phiền toái hoặc cảnh báo oan cho sinh viên. | Hệ thống xử lý ngầm không làm chậm `Grading System`; khi giảng viên sửa điểm, cảnh báo cũ tự động thu hồi (`REVOKED`). |
| **STK-05** | **Sinh viên** *(Student)* | Đối tượng thụ hưởng cảnh báo nhắc nhở & hồ sơ cá nhân | Thiếu bức tranh tổng quan tiến độ tín chỉ/LMS; bất ngờ khi nhận quyết định cảnh cáo học vụ cuối kỳ. | Nhận email nhắc nhở sớm để kịp thời điều chỉnh học tập; tự theo dõi được hồ sơ cá nhân minh bạch (`FR-06`, `FR-11`). |

---

## 4. Kiến Trúc Hiện Trạng (Baseline Architecture)

Trước khi chuyển đổi, kiến trúc hiện trạng (As-Is) vận hành theo mô hình **rời rạc theo phòng ban (Siloed Point-to-Point / Manual Batch)**:

- **Tầng Nghiệp vụ:** Quy trình tổng hợp tình hình học tập diễn ra định kỳ cuối học kỳ; Cố vấn học tập nhận danh sách cảnh cáo tĩnh dưới dạng bảng tính sau khi đã có điểm tổng kết môn học.
- **Tầng Ứng dụng & Dữ liệu:** Bốn hệ thống `EXT-01..04` lưu trữ cục bộ trên 4 CSDL độc lập; dữ liệu trao đổi chủ yếu qua thao tác xuất/nhập file Excel thủ công bởi cán bộ Phòng Đào tạo; không có kho tổng hợp `Student 360 Profile` và không có `Fast Alerting Engine`.
- **Hệ quả kiến trúc:**
  - Độ trễ thông tin tính bằng **tuần hoặc cả học kỳ** (vi phạm hoàn toàn mục tiêu Biến thể B).
  - Rủi ro sai lệch dữ liệu cao khi ghép thủ công bằng tay từ nhiều file Excel.
  - Không có cơ chế lưu vết vòng đời cảnh báo (`ACTIVE` / `REVOKED` / `RESOLVED`).

---

## 5. Tầm Nhìn Kiến Trúc (Architecture Vision) & Nguyên Tắc Kiến Trúc

### 5.1 Tầm nhìn Kiến trúc Mục tiêu (To-Be Vision)
Chuyển đổi mô hình giám sát học vụ từ **Bị động cuối kỳ (Passive End-of-Term)** sang **Chủ động theo thời gian thực (Proactive Real-time)**:
1. Xây dựng **Student 360 Data Hub** hợp nhất dữ liệu từ 4 hệ thống nguồn (`EXT-01..04`) thông qua **5 Core Services** (`SVC-01..05`) và **6 Data Objects** (`DO-01..06`).
2. Tách luồng tích hợp theo đúng bản chất nghiệp vụ: nhánh **Batch** (`SVC-01`) cho dữ liệu thay đổi chậm (Tuyển sinh, Việc làm) và nhánh **Stream** (`SVC-02`, `SVC-04`) cho sự kiện nhạy thời gian (LMS, Điểm) để đạt **SLA cảnh báo < 30 giây** (`REQ-02`).
3. Đảm bảo độ tin cậy và an toàn ở cấp độ kiến trúc thông qua lọc trùng Idempotency, thu hồi cảnh báo theo phiên bản điểm (`REQ-03`) và kiểm soát truy cập theo vai trò (`FR-15`).

### 5.2 Bộ Nguyên tắc Kiến trúc (TOGAF Architecture Principles)

| Mã | Nguyên tắc (Principle) | Ý nghĩa & Áp dụng vào hệ thống |
|:---:|:---|:---|
| **PRN-01** | **Single Source of Truth theo `student_id`** | Mọi góc nhìn về sinh viên được hợp nhất tại `SVC-03 Student 360 Profile Service`; không truy vấn chắp vá trực tiếp vào 4 hệ thống nguồn khi xem báo cáo. |
| **PRN-02** | **Fit-for-Purpose Ingestion (Tách Batch & Stream)** | Chỉ đưa các nguồn phát sinh cảnh báo nhanh (`EXT-03`, `EXT-04`) lên đường truyền sự kiện thời gian thực để tối ưu chi phí và tài nguyên vận hành (dẫn dắt `ADR-01`). |
| **PRN-03** | **Event-Driven & In-Memory cho Luồng Nóng** | Không quét CSDL định kỳ cho bài toán cảnh báo < 30 giây; đánh giá luật trực tiếp trên luồng sự kiện (`SVC-04`) nhằm tránh nghẽn I/O CSDL gốc (dẫn dắt `ADR-02`). |
| **PRN-04** | **Idempotency & Event Versioning là Bắt buộc** | Mọi bản tin đi qua `SVC-02` phải có khóa chống trùng (`event_id`) và số phiên bản (`version`) để xử lý an toàn retry mạng và thu hồi cảnh báo khi sửa điểm (`REQ-03`). |
| **PRN-05** | **Privacy & Least Privilege by Design** | Áp dụng phân quyền RBAC ngay ở tầng API/Portal (`SVC-03`, `SVC-05`) để Cố vấn chỉ xem đúng sinh viên phụ trách và BGH chỉ xem dữ liệu tổng hợp (`FR-15`). |

---

## 6. Sơ Đồ ArchiMate Tầng Motivation (Motivation Layer)

![ArchiMate Motivation Layer](diagrams/archimate_motivation.png)

*Ảnh xuất trực tiếp từ Archi 5.10. File nguồn mở trong Archi: [`diagrams/student360_tv1_togaf.archimate`](diagrams/student360_tv1_togaf.archimate) (View `01 - Motivation Layer (TV1)`) và [`diagrams/student360_tv1_togaf_exchange.xml`](diagrams/student360_tv1_togaf_exchange.xml).*

### Diễn giải chuỗi truy vết động lực (Motivation Chain)
1. **Stakeholders (`STK-01..05`) $\rightarrow$ Drivers (`DRV-01..03`):** Yêu cầu nâng cao chất lượng đào tạo, giảm tỷ lệ thôi học và nhu cầu cảnh báo sớm tức thì xuất phát trực tiếp từ Ban Giám hiệu, Phòng Đào tạo, Cố vấn học tập, Giảng viên và Sinh viên.
2. **Drivers $\rightarrow$ Assessments (`ASM-01`, `ASM-02`):** Đánh giá hiện trạng chỉ ra hai điểm nghẽn chính: dữ liệu phân mảnh trên 4 nguồn (`EXT-01..04`) và độ trễ/độ tin cậy kém trong cảnh báo học vụ.
3. **Assessments $\xrightarrow{\text{Influence (+)}}$ Goals (`GOL-01..03`):** Hai đánh giá này thúc đẩy trực tiếp 3 mục tiêu chiến lược: hợp nhất Student 360 (`GOL-01`), cảnh báo nhanh < 30s (`GOL-02`), và bảo đảm lọc trùng/thu hồi/phân quyền (`GOL-03`).
4. **Requirements (`REQ-01..03`) $\xrightarrow{\text{Realization}}$ Outcomes (`OUT-01..03`) $\xrightarrow{\text{Realization}}$ Goals:** Ba yêu cầu truy vết cốt lõi (`REQ-01`, `REQ-02`, `REQ-03`) hiện thực hóa các kết quả đo lường được và liên kết thẳng xuống tầng Business/Application (`FR-01..15`, `BR-01..04`, `SVC-01..05`) do TV2 và TV3 thiết kế chi tiết.
