# 📑 HẠNG MỤC 3 - TV3: KIẾN TRÚC QUYẾT ĐỊNH (ADR 02) & KIỂM CHỨNG TÌNH HUỐNG BẤT THƯỜNG
## ADR 02: Cơ chế xử lý luật cảnh báo nhanh cho Fast Alerting Engine

| Thuộc tính | Giá trị |
|:---|:---|
| **Mã định danh** | `ADR-02` |
| **Trạng thái** | `PROPOSED` — chờ Nhóm trưởng duyệt qua Pull Request (chuyển thành `ACCEPTED` sau khi merge) |
| **Người đề xuất** | Thành viên 3 (Nhánh Biến thể B, Công nghệ & Ngoại lệ) |
| **Yêu cầu liên quan** | `REQ-02` (cảnh báo nhanh, SLA < 30 giây), `REQ-03` (chống trùng lặp, thu hồi / hạ mức khi sửa điểm) |
| **Quyết định liên quan** | Xây trên `ADR-01` của TV2 (đã chọn tích hợp Hybrid, có đường stream cho `LMS System` và `Grading System`). Hạ tầng ở `02_archimate_tech_infra.md` giả định kết quả của ADR này. |
| **NFR liên quan** | `NFR-01` (độ trễ), `NFR-02` (thông lượng), `NFR-04` (idempotency), `NFR-05` (thứ tự theo version), `NFR-06` (thu hồi), `NFR-07` (chống bão cảnh báo) |

---

## 1. Bối cảnh (Context)

`Fast Alerting Engine` (`SVC-04`) phải đánh giá bốn luật nghiệp vụ do TV2 chốt ở `01_fr_bpmn_core.md`:

| Luật | Điều kiện | Dữ liệu đầu vào | Mức độ |
|:---:|:---|:---:|:---:|
| `BR-01` | Điểm kiểm tra / giữa kỳ < 3.0 (thang 10) | `Grade Event` (`DO-03`) | `WARNING` |
| `BR-02` | Không có hoạt động LMS > 14 ngày liên tiếp (hoặc vắng > 3 buổi điểm danh) | `LMS Activity Log` (`DO-02`) | `WARNING` |
| `BR-03` | Cùng một sinh viên thỏa đồng thời `BR-01` và `BR-02` | `DO-02` + `DO-03` | `CRITICAL` |
| `BR-04` | 3.0 ≤ điểm < 4.0 (sát ngưỡng) | `DO-03` | `INFO` |

Các ràng buộc quyết định cách chọn cơ chế:

- **Độ trễ:** `Academic Alert` phải đến Cố vấn trong dưới 30 giây (`REQ-02`, `NFR-01`: 99% sự kiện < 30 giây).
- **Tải đột biến:** đợt nhập điểm cuối kỳ có thể đẩy ≈ 5.000 `Grade Event` trong vài chục giây (`NFR-02`: chịu ≥ 500 sự kiện/giây).
- **Ngoại lệ:** bản tin trùng, đến sai thứ tự và sửa điểm sau khi đã phát cảnh báo phải được xử lý chính xác (`REQ-03`).
- **Luật theo "sự vắng mặt":** `BR-02` không do một sự kiện nào kích hoạt (không có hoạt động thì không có sự kiện). `FR-08` của TV2 đã yêu cầu "kiểm tra theo sự kiện và quét định kỳ cho sinh viên không phát sinh sự kiện". Cơ chế được chọn phải xử lý được cả loại luật này.

**Câu hỏi quyết định:** đánh giá luật bằng cách **hỏi lại cơ sở dữ liệu theo chu kỳ**, hay **đánh giá trực tiếp trên luồng sự kiện đang chảy qua**?

---

## 2. Các tiêu chí đánh giá

Trọng số do TV3 đề xuất, tổng 100%, cùng khuôn với `ADR-01`. Điểm 1 (kém) đến 5 (tốt). Riêng **C1 là điều kiện loại (knockout)**: phương án không đạt `NFR-01` và `NFR-02` đồng thời ở tải đỉnh bị loại bất kể tổng điểm.

| # | Tiêu chí | Trọng số | Ý nghĩa |
|:---:|:---|:---:|:---|
| C1 | Độ trễ cảnh báo ở **tải đỉnh** (p99 < 30 s ở 500 sự kiện/giây) | 30% | **Điều kiện loại** (`NFR-01` + `NFR-02`) |
| C2 | Chịu tải đột biến | 15% | Đợt nhập điểm cuối kỳ không làm hệ thống nghẽn hay mất cảnh báo |
| C3 | Xử lý ngoại lệ `REQ-03` | 15% | Chống trùng, đúng thứ tự, thu hồi / hạ mức chính xác khi sửa điểm |
| C4 | Độ phức tạp vận hành | 15% | Số thành phần, công sức giám sát, khôi phục sau lỗi |
| C5 | Tải lên cơ sở dữ liệu và hệ thống nguồn | 10% | Truy vấn thêm vào đúng lúc cao điểm |
| C6 | Chi phí hạ tầng | 10% | Máy chủ, node xử lý bổ sung |
| C7 | Độ chín muồi / dễ tìm nhân lực | 5% | Công cụ phổ biến, nhóm dễ làm chủ |

---

## 3. Các phương án được xem xét

### Phương án 1: Polling cơ sở dữ liệu định kỳ bằng Cronjob

Các sự kiện được ghi vào bảng (ví dụ `grade_events`, `lms_activity`). Một Cronjob chạy theo chu kỳ cố định, truy vấn các bản ghi mới (`processed = false` hoặc `updated_at > lần quét trước`), đánh giá `BR-01..BR-04` bằng SQL hoặc code, rồi ghi `Academic Alert`.

- **Ưu điểm:** đơn giản nhất, nhóm đã quen SQL và cron; dễ gỡ lỗi (xem trực tiếp bảng); `BR-02` rất tự nhiên (một truy vấn tìm sinh viên không hoạt động); không cần thêm hạ tầng ngoài cơ sở dữ liệu.
- **Nhược điểm:**
  - **Độ trễ có chặn dưới bằng chu kỳ quét:** sự kiện đến ngay sau một lần quét phải chờ gần trọn chu kỳ. Muốn p99 < 30 giây thì chu kỳ phải ngắn (ví dụ 10 giây), nhưng quét quá dày lại đè lên cơ sở dữ liệu.
  - **Đỉnh tải làm lệch độ trễ:** một lần quét gặp hàng nghìn bản ghi mới phải xử lý tuần tự cả khối; thời gian xử lý cộng thêm vào độ trễ của các bản ghi cuối khối (xem mục 7.4).
  - **Chạy chồng chéo:** nếu lần quét trước chưa xong mà lần sau đã tới thì phải có cơ chế khóa, nếu không sinh Alert trùng.
  - **Khó phát hiện "thay đổi":** muốn biết điểm vừa được **sửa** và Alert nào cần thu hồi, bảng phải lưu `version` / `updated_at` và so sánh giữa các lần quét; hai lần sửa nằm gọn trong một chu kỳ chỉ thấy bản cuối, còn khi bản tin đến sai thứ tự thì cần thêm logic riêng.
  - Tải truy vấn lặp lại trên cơ sở dữ liệu đúng vào giờ cao điểm nhập điểm.

### Phương án 2: In-memory Stream Rule Engine đánh giá trực tiếp trên luồng sự kiện

`SVC-04` là một ứng dụng xử lý luồng (Kafka Streams) chạy trong bộ nhớ. Mỗi sự kiện từ topic `evt.grade.v1` / `evt.lms.v1` được xử lý ngay khi đến: tra trạng thái trong state store cục bộ (`version` đã áp dụng, Alert đang `ACTIVE`), đánh giá luật bằng bảng luật nạp sẵn trong bộ nhớ, rồi phát kết quả lên topic `alert.academic.v1`. Các sự kiện của cùng một `student_id` luôn đi vào cùng một phân vùng nên được xử lý tuần tự.

- **Ưu điểm:**
  - Không có chu kỳ chờ: độ trễ chỉ gồm thời gian xử lý (theo ngân sách ở `ADR-01` ≈ 0,4 giây cho chặng này).
  - Tải đột biến được Kafka hấp thụ và xử lý song song theo phân vùng (12 phân vùng trong thiết kế).
  - `REQ-03` nằm ngay trong mô hình: so sánh `version` trong state store để bỏ bản tin cũ, thu hồi Alert ngay khi nhận bản sửa điểm.
  - Không truy vấn cơ sở dữ liệu trên đường nóng; Alert được ghi bất đồng bộ.
- **Nhược điểm:**
  - Phải vận hành state store: mất trạng thái khi instance chết (cần changelog topic và standby replica), cân bằng lại phân vùng làm khựng tạm thời.
  - **Không tự phát hiện "sự vắng mặt"**: `BR-02` cần cơ chế hẹn giờ riêng (xem mục 5.3).
  - Khó gỡ lỗi hơn truy vấn SQL; đội ít người quen Kafka Streams hơn cron.
  - Đổi luật phải có cơ chế nạp lại bảng luật (xem mục 5.2).

---

## 4. Ma trận đánh giá

| Tiêu chí | Trọng số | PA1: Polling Cronjob | PA2: Stream Rule Engine | Nhận xét |
|:---|:---:|:---:|:---:|:---|
| C1. Độ trễ ở tải đỉnh | 30% | **1** ❌ | **5** ✅ | Ở đỉnh 5.000 sự kiện, PA1 ước tính p99 ≈ 35 s (mục 7.4), vượt SLA. PA2 chỉ chịu tải ≈ 8% mỗi phân vùng. |
| C2. Chịu tải đột biến | 15% | 2 | 4 | PA1 xử lý cả khối trong một lượt; PA2 được Kafka đệm và chia phân vùng. Trừ 1 điểm cho PA2 vì phân vùng lệch tải và thời gian cân bằng lại. |
| C3. Xử lý ngoại lệ `REQ-03` | 15% | 2 | 5 | PA2 có `version` và thứ tự theo phân vùng ngay trong mô hình; PA1 phải tự dựng cột phiên bản và khóa chống chạy chồng. |
| C4. Độ phức tạp vận hành | 15% | 4 | 3 | PA1 chỉ cần cron + SQL; PA2 thêm state store, changelog, rebalancing. |
| C5. Tải lên cơ sở dữ liệu | 10% | 2 | 4 | PA1 truy vấn lặp đúng lúc cao điểm; PA2 ghi Alert bất đồng bộ. |
| C6. Chi phí hạ tầng | 10% | 5 | 3 | PA2 cần thêm 2 node JVM (Kafka đã có từ `ADR-01`). |
| C7. Độ chín muồi / nhân lực | 5% | 5 | 3 | Cron + SQL quen thuộc hơn Kafka Streams. |
| **Tổng điểm có trọng số** | 100% | **2.45** | **4.15** | PA2 cao hơn và là phương án duy nhất qua điều kiện loại C1. |

*(Tổng điểm = Σ trọng số × điểm; ví dụ PA2 = 0.30×5 + 0.15×4 + 0.15×5 + 0.15×3 + 0.10×4 + 0.10×3 + 0.05×3 = 4.15.)*

**Kiểm tra độ nhạy của kết luận:**

| Kịch bản trọng số | PA1 | PA2 | Kết luận |
|:---|:---:|:---:|:---|
| Cơ sở (bảng trên) | 2.45 | 4.15 | PA2 thắng |
| Thiên về vận hành và chi phí (C1 10%, C2 10%, C3 10%, C4 30%, C5 10%, C6 20%, C7 10%) | 3.40 | 3.60 | PA2 vẫn thắng, khoảng cách hẹp |
| Bỏ hẳn C1 (C2 20%, C3 20%, C4 20%, C5 15%, C6 15%, C7 10%) | 3.15 | 3.75 | PA2 vẫn thắng |

Kết luận không phụ thuộc vào việc chọn trọng số. Tuy vậy, PA1 gần PA2 hơn hẳn khi ưu tiên vận hành đơn giản, nên đây là đánh đổi thật chứ không phải chênh lệch một chiều.

---

## 5. Quyết định (Decision)

Chọn **Phương án 2: In-memory Stream Rule Engine** cho `Fast Alerting Engine` (`SVC-04`), có hai bổ sung để lấp điểm yếu đã nêu.

### 5.1 Mô hình đánh giá luật trên luồng

- **Khóa phân vùng:** `student_id`. Mọi sự kiện của một sinh viên đi tuần tự qua cùng một phân vùng, nên không cần khóa phân tán (`NFR-05`).
- **State store theo `(student_id, course_id, exam_type)`** (mỗi bài thi một bộ đếm): `version` cao nhất đã áp dụng, điểm hiện tại, mức độ Alert đang `ACTIVE` (nếu có).
- **Chỉ số tổng hợp** (số ngày không hoạt động LMS, CPA): do `SVC-03` ghi vào Redis, engine đọc bằng một lệnh O(1) trong bộ nhớ (khớp C4 của TV2).
- **Mỗi sự kiện** qua ba bước: (1) so sánh `version` và bỏ bản cũ (`NFR-05`); (2) đánh giá `BR-01`, `BR-04`, và `BR-03` nếu `BR-02` đang đúng; (3) so kết quả với Alert đang `ACTIVE`, rồi tạo mới, nâng mức, hạ mức hoặc thu hồi.
- **Khóa Alert:** `alert_key = student_id`, tức **mỗi sinh viên có tối đa một Alert `ACTIVE`** (đúng `FR-09` của TV2 và màn hình Alert của TV2, nơi một Alert gộp nhiều lý do, ví dụ "điểm 2.5 và vắng LMS 17 ngày"). Alert lưu danh sách `triggers` (luật và môn đang vi phạm); luật chính và mức độ được tính lại sau mỗi sự kiện: `BR-03` (`CRITICAL`) khi cả `BR-01` và `BR-02` đúng, nếu không thì `BR-01` hoặc `BR-02` (`WARNING`), rồi `BR-04` (`INFO`). Alert chỉ bị thu hồi khi **không còn** trigger nào. Mô hình này cần TV2 xác nhận.

### 5.2 Bảng luật cấu hình được

Bảng luật (ngưỡng 3.0, 4.0, 14 ngày, mức độ) lưu ở bảng `alert_rules` trong PostgreSQL. Engine **nạp khi khởi động và làm mới mỗi 60 giây**, rồi đánh giá hoàn toàn trong bộ nhớ nên không đọc cơ sở dữ liệu trên đường nóng. Nhờ vậy đổi ngưỡng (ví dụ `BR-01` từ 3.0 lên 4.0, như kịch bản thay đổi ở tài liệu rủi ro của TV1) không cần triển khai lại. Mock API mô phỏng cơ chế này bằng `POST /api/v1/admin/rules` với chu kỳ nạp 60 giây theo đồng hồ ảo (kịch bản `TC-13`).

### 5.3 Xử lý luật theo sự vắng mặt (`BR-02`)

Thiết kế hai lớp, vì engine chạy theo sự kiện không tự phát hiện sự im lặng:

| Lớp | Cơ chế | Mục đích |
|:---:|:---|:---|
| **Hẹn giờ trong engine** | Bộ hẹn giờ theo đồng hồ (*punctuator* của Kafka Streams) định kỳ (đề xuất 15 phút) duyệt state store, tìm sinh viên có lần hoạt động cuối cách hiện tại > 14 ngày và chưa có Alert `BR-02` | Phát cảnh báo trễ tối đa 15 phút so với thời điểm vượt ngưỡng (14 ngày tính theo ngày nên chấp nhận được) |
| **Quét bù hằng đêm** | Cronjob chạy SQL trên Student 360 Master DB đối soát với Alert đã có, bổ sung phần sót (ví dụ do mất state) | Lưới an toàn, không nằm trên đường nóng |

Hai lớp này được Mock API mô phỏng bằng `POST /api/v1/admin/sweep` (bộ hẹn giờ) và `POST /api/v1/admin/reconcile` (quét bù), dùng đồng hồ ảo để không phải chờ 15 ngày thật (kịch bản `TC-10`, `TC-11`).

Như vậy Cronjob **không bị loại bỏ hoàn toàn**: nó đảm nhận đúng vai phù hợp nhất (đối soát chậm, không có SLA giây), còn đường nóng dùng stream.

### 5.4 Quy tắc chuyển trạng thái khi sửa điểm (`REQ-03`)

Kết quả khi nhận `GRADE_UPDATED` có `version` cao hơn, giả sử trước đó điểm làm `BR-01` đúng:

| Điểm cũ → mới | Luật sau khi sửa | `BR-02` | Alert trước | Kết quả |
|:---:|:---|:---:|:---:|:---|
| 2.0 → 8.0 | Không luật nào đúng | Không | `WARNING` (`ACTIVE`) | **Thu hồi:** `ACTIVE → REVOKED` |
| 2.0 → 3.5 | `BR-04` đúng | Không | `WARNING` | **Hạ mức:** `WARNING → INFO`, giữ `ACTIVE` |
| 2.0 → 8.0 | Không luật điểm nào đúng | **Có** | `CRITICAL` (`BR-03`) | **Hạ mức:** `CRITICAL → WARNING` (do `BR-02` vẫn đúng), giữ `ACTIVE` |
| 8.0 → 2.0 | `BR-01` đúng | Không | Không có | **Tạo mới** `WARNING` (đi theo luồng chính BPMN 1) |
| Điểm không đổi mức (2.0 → 2.5) | `BR-01` vẫn đúng | Không | `WARNING` | Giữ nguyên Alert, cập nhật điểm trong lịch sử |
| Bất kỳ | Bất kỳ | Bất kỳ | `RESOLVED` | Giữ `RESOLVED`, chỉ ghi mục audit về việc đính chính |

Sau khi một Alert đã `RESOLVED`, các sự kiện hoặc lần quét tiếp theo **không tạo Alert mới** nếu mức độ không nặng hơn mức đã xử lý (tránh báo lại mỗi ngày); chỉ khi nặng hơn (ví dụ `WARNING` đã xử lý rồi thêm `BR-01` thành `CRITICAL`) mới tạo Alert mới (kịch bản `TC-12`).

Bảng trên giả định sinh viên chỉ có một môn vi phạm. Nếu sinh viên còn môn khác vi phạm thì Alert vẫn `ACTIVE` sau khi sửa điểm một môn, vì chỉ thu hồi khi hết `triggers`.

---

## 6. Hệ quả & đánh đổi (Consequences & Trade-offs)

**Tác động tích cực**
- Thỏa `REQ-02` với dư địa lớn (≈ 3 giây theo ngân sách, so với SLA 30 giây) và không suy giảm khi nhập điểm hàng loạt.
- `REQ-03` (trùng lặp, sai thứ tự, thu hồi) là tính chất của mô hình chứ không phải đoạn code vá thêm.
- Giảm tải truy vấn lên cơ sở dữ liệu đúng lúc cao điểm.

**Đánh đổi chấp nhận & cách giảm thiểu**

| Đánh đổi | Biện pháp |
|:---|:---|
| Phải vận hành state store; mất trạng thái khi instance chết | Changelog topic và `num.standby.replicas = 1`; quét bù hằng đêm làm lưới an toàn (mục 5.3) |
| Cân bằng lại phân vùng làm khựng tạm thời | Giám sát độ trễ p99 và consumer lag, cảnh báo vận hành khi p99 > 20 giây (`NFR-09`) |
| Khó gỡ lỗi hơn SQL | Ghi nhật ký có `event_id` ở mọi chặng; cho phép phát lại sự kiện từ Kafka (retention 7 ngày) vào môi trường thử |
| Nhóm ít quen Kafka Streams | Đóng gói ví dụ chạy được bằng Docker Compose; giữ logic luật ở dạng bảng cấu hình, không viết cứng |
| `BR-02` chậm tối đa 15 phút | Chấp nhận, vì ngưỡng tính bằng ngày; nếu cần chặt hơn thì rút ngắn chu kỳ hẹn giờ |
| Chi phí thêm 2 node JVM | Dùng chung cụm Kafka đã có từ `ADR-01`; chỉ phần xử lý luồng là chi phí mới |

**Rủi ro còn lại:**
- Thành phần xử lý luồng là điểm tập trung: nếu cả hai instance ngừng, Alert tạm dừng (sự kiện không mất, được xử lý bù khi chạy lại).
- Mọi con số hiệu năng trong tài liệu này là **ước tính thiết kế**, chưa đo trên hạ tầng thật (xem mục 7.6).
- Mô hình khóa Alert (`alert_key`) và cách `BR-03` nâng mức cần TV2 xác nhận vì ảnh hưởng đến cách hiển thị trên Dashboard.

---

## 7. Kiểm chứng tình huống bất thường: đợt nhập điểm cuối kỳ và đính chính điểm

### 7.1 Kịch bản

Một tình huống gộp, sát thực tế: **cuối kỳ, giảng viên nhập điểm hàng loạt, sau đó đính chính một điểm**.

| Mốc | Sự việc |
|:---:|:---|
| **T0** | `Grading System` đẩy **5.000 bản tin** `Grade Event` trong khoảng 10 giây (≈ 500 bản tin/giây). Trong đó 250 bản tin là **bản gửi lại** (cùng `event_id`) do mạng chập chờn, còn lại 4.750 sự kiện duy nhất. |
| **T0 + 60 giây** | Giảng viên phát hiện nhập sai và **sửa điểm của sinh viên 20210001 môn IT4350 từ 2.0 lên 8.0** (`GRADE_UPDATED`, `version` 2). |
| **T0 + 62 giây** | Do lỗi mạng, bản tin `version` 1 (điểm 2.0) của sinh viên này **đến muộn lần nữa**, sau khi bản sửa đã được áp dụng. |

### 7.2 Giả định dùng để tính (nêu rõ để kiểm tra được)

| Giả định | Giá trị |
|:---|:---:|
| Tỷ lệ sinh viên có điểm < 3.0 (vi phạm `BR-01`) | 8% của 4.750 sự kiện duy nhất = **380** Alert |
| Số Cố vấn học tập | ≈ 100, mỗi người nhận trung bình ≈ 4 Alert |
| Thời gian xử lý mỗi sự kiện của engine (gồm một lần đọc Redis) | ≈ 2 ms |
| Thời gian xử lý mỗi bản ghi của Cronjob (đọc bảng, đọc hồ sơ, ghi Alert qua mạng) | ≈ 5 ms |
| Chu kỳ quét của Cronjob (chọn ngắn để có cơ hội đạt SLA) | 10 giây |
| Số phân vùng Kafka và số luồng xử lý | 12 phân vùng, 2 instance × 6 luồng |

### 7.3 Diễn biến với hạ tầng đã thiết kế (Phương án 2)

| Bước | Điều xảy ra | Cơ chế hạ tầng | Kết quả mong đợi |
|:---:|:---|:---|:---|
| 1 | 5.000 bản tin vào `SVC-02` | Gateway kiểm tra schema; Redis `SETNX event_id` (lớp L1) | **250 bản tin trùng bị chặn**, trả `is_duplicate = true`; 4.750 sự kiện đi tiếp |
| 2 | 4.750 sự kiện được publish lên `evt.grade.v1` | Khóa `student_id`, 12 phân vùng, `acks = all` | Trải đều ≈ 396 sự kiện mỗi phân vùng; không mất sự kiện đã ack |
| 3 | Engine tiêu thụ và đánh giá luật | Kafka Streams, state store trong bộ nhớ, bảng luật nạp sẵn | Tải mỗi phân vùng ≈ 42 sự kiện/giây × 2 ms ≈ **8%**, không hình thành hàng đợi đáng kể; ngay cả nếu 5.000 sự kiện đến tức thì, xả hết trong ≈ 0,83 giây (5.000 × 2 ms ÷ 12) |
| 4 | Sinh ra Alert | Phát lên `alert.academic.v1`; ghi PostgreSQL bất đồng bộ | **380 Alert `WARNING`**; mỗi `alert_key` chỉ một Alert `ACTIVE` (`NFR-07`, lớp L3) |
| 5 | Portal hiển thị | Gom lô ≈ 1 giây; WebSocket đẩy xuống | Mỗi Cố vấn nhận ≈ 4 Alert gom thành vài lượt cập nhật, không bị "bão cảnh báo" (`RSK-02`) |
| 6 | **T0 + 60 s:** `GRADE_UPDATED` điểm 8.0, `version` 2 | Cùng phân vùng với `version` 1 của sinh viên này nên xử lý sau nó; engine thấy `version` 2 > 1 và `BR-01` không còn đúng | Alert `ACTIVE → REVOKED` (hàng 1 của bảng 5.4); `SVC-03` cập nhật điểm 8.0 trong hồ sơ 360; Portal gạch ngang Alert và báo đính chính |
| 7 | **T0 + 62 s:** bản tin `version` 1 đến muộn với `event_id` mới | Lớp L2: `version` 1 < 2 trong state store | **Bị bỏ qua**, không ghi đè điểm 8.0, không tạo lại Alert |

Ngân sách độ trễ cho bước 6, theo `ADR-01`: ≈ 0,5 + 0,2 + 0,6 + 0,4 + 1,0 ≈ **3 giây** từ lúc giảng viên lưu điểm đến lúc Portal hiển thị `REVOKED`, thấp hơn nhiều so với SLA 30 giây.

### 7.4 So sánh: cùng kịch bản với Phương án 1 (Polling)

| Chỉ tiêu | PA1: Cronjob mỗi 10 giây | PA2: Stream Rule Engine |
|:---|:---|:---|
| Lượng công việc của lần quét đầu tiên sau T0 | Tới 5.000 bản ghi mới trong một lượt | Phân tán theo từng sự kiện |
| Thời gian xử lý cả khối | 5.000 × 5 ms = **25 giây** (một luồng) | ≈ 0,83 giây (song song 12 phân vùng) |
| Độ trễ cuối khối (p99 ước tính) | chờ tối đa 10 s + xử lý ≈ 25 s ≈ **35 giây** ❌ vượt SLA 30 giây | ≈ 3 giây ✅ |
| Nguy cơ chạy chồng lần quét | Có: lần quét sau tới khi lần trước chưa xong; cần khóa, nếu không sinh Alert trùng | Không có khái niệm này |
| Trùng 250 bản tin | Phải tự lọc trong SQL (ràng buộc UNIQUE hoặc `DISTINCT`) | Chặn ngay ở cổng bằng Redis |
| Thu hồi sau 60 giây | Chờ lần quét kế (tối đa 10 s) và cần cột `version` để biết điểm đã sửa; nếu bản tin muộn đến, phải có logic riêng chống ghi đè | ≈ 3 giây, thứ tự đã được bảo đảm bởi phân vùng |

PA1 chỉ qua được SLA nếu thêm nhiều worker chạy song song (ví dụ 8 worker thì 25 ÷ 8 ≈ 3,1 giây), tức là tự dựng lại một bộ xử lý song song có khóa và có phân chia công việc, đúng phần mà PA2 đã có sẵn.

### 7.5 Tiêu chí đạt của kiểm chứng

| Tiêu chí | Ngưỡng đạt | Kịch bản (mục 5 của `01_nfr_bpmn_exception.md`) |
|:---|:---:|:---:|
| Không mất sự kiện đã ack | 0 sự kiện mất | TC-05 |
| Bản tin trùng bị chặn | 250 / 250 | TC-02, TC-05 |
| Không có Alert `ACTIVE` trùng `alert_key` | 0 trùng | TC-05 |
| Độ trễ cảnh báo | p99 < 30 giây; p95 ≤ 5 giây | TC-01, TC-05 |
| Alert thu hồi sau khi sửa điểm | `REVOKED`, hiển thị trong < 30 giây | TC-03 |
| Bản tin `version` cũ đến muộn bị bỏ qua | 0 Alert tạo lại, điểm giữ 8.0 | TC-04 |

### 7.6 Giới hạn của phần kiểm chứng này

- Đây là **phân tích thiết kế có số liệu giả định**, không phải kết quả đo. Các con số 2 ms, 5 ms, 8% đều là giả định nêu ở mục 7.2; thay đổi chúng thì kết quả thay đổi theo (tải mỗi phân vùng tỷ lệ thuận với thời gian xử lý mỗi sự kiện).
- **Mock API (Hạng mục 4)** sẽ mô phỏng được *logic*: chặn trùng, bỏ bản tin cũ, thu hồi và hạ mức khi sửa điểm. Nó chạy trong một tiến trình và **không đo được hiệu năng của Kafka hay Kafka Streams thật**, nên không dùng để khẳng định p99 trên hạ tầng thật.
- **Chưa phân tích** trường hợp một instance engine chết giữa đợt nhập điểm. Thời gian cân bằng lại phân vùng có thể kéo p99 lên đáng kể; thiết kế giảm nhẹ bằng standby replica và Alertmanager báo khi p99 > 20 giây, nhưng mức độ cụ thể cần đo thật khi có hạ tầng.

---

## 8. Phụ lục: bản tin mẫu của kịch bản

Trường theo đúng Mock API sẽ xây ở Hạng mục 4 (`event_id`, `event_type`, `student_id`, `course_id`, `score`, `version`).

```json
{ "event_id": "EVT-001", "event_type": "GRADE_SUBMITTED", "student_id": "20210001", "course_id": "IT4350", "score": 2.0, "version": 1 }
```
*Bản tin gốc (T0). Nếu gửi lại đúng bản tin này thì bị chặn ở lớp L1.*

```json
{ "event_id": "EVT-002", "event_type": "GRADE_UPDATED", "student_id": "20210001", "course_id": "IT4350", "score": 8.0, "version": 2 }
```
*Giảng viên sửa điểm (T0 + 60 s). Kết quả: Alert chuyển `REVOKED`.*

```json
{ "event_id": "EVT-003", "event_type": "GRADE_SUBMITTED", "student_id": "20210001", "course_id": "IT4350", "score": 2.0, "version": 1 }
```
*Bản `version` 1 đến muộn với `event_id` mới (T0 + 62 s). Kết quả: bị bỏ qua ở lớp L2.*

Bộ kịch bản đầy đủ dạng JSON (kể cả TC-01..TC-07, 6 case của bảng 5.4 và kịch bản cuối kỳ ở mục 7) nằm trong `test_scenarios/`; xem `test_scenarios/README.md` để biết cấu trúc và các endpoint mở rộng cần có.

---

## 9. Liên kết

- NFR, BPMN 2 và danh sách kịch bản TC-01..TC-07: `01_nfr_bpmn_exception.md`.
- Hạ tầng triển khai và cơ chế M1..M10: `02_archimate_tech_infra.md`.
- Luật `BR-01..BR-04` và `FR-07..FR-09`: `../02_tv2_core_student360/01_fr_bpmn_core.md`.
- ADR tiền đề: `../02_tv2_core_student360/03_adr_01_integration.md`.
- Kịch bản kiểm thử mẫu: `test_scenarios/` (xem `test_scenarios/README.md`).
- Hạng mục kế tiếp: Mock API và bộ kiểm thử (`mock-api/`) để chạy các kịch bản trên và kiểm chứng logic của mục 5.4 và 7.3.