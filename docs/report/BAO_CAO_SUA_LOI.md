# Báo cáo sửa lỗi theo Kế hoạch sửa lỗi trước buổi báo cáo

**Nhánh:** `feature/tv2-review-fixes` · **Đối chiếu với:** đề Chủ đề VIII (Student 360 & Data Hub, Biến thể B) và `KE_HOACH_SUA_LOI.md`
**Kiểm chứng sau khi sửa:** `python mock-api/test_api.py` → **18/18 PASS**; giao diện chạy thử tự động bằng Chrome headless ở cả hai chế độ (qua Mock API và mở file trực tiếp), không có lỗi console.

> **Cần review chéo:** bản sửa có đụng vào thư mục của người khác. **TV3** xem mục 1 (test `tc03`/`tc04`, `ui_bridge.js`, README Mock API). **TV1** xem mục 3 (hợp đồng chung DO-05, Chương 1, phân tích tác động, outline báo cáo). Sửa hợp đồng chung cần **cả nhóm đồng ý**.

---

## 0. Tóm tắt

| Mục kế hoạch | Trạng thái | Ghi chú |
|:---|:---:|:---|
| P0-1 Độ trễ giả như số đo thật | ✅ | Chữ "Đạt chuẩn" đã được xoá từ trước (commit `e8eda7f`); lần này sửa các nhãn còn ngầm khẳng định đã đạt SLA |
| P0-2 Hồ sơ 360 nối API | ✅ | Kèm nhãn nguồn cho từng khối dữ liệu |
| P0-3 Thống nhất số liệu | ✅ | 8.0 ở **mọi nơi**, kể cả Mock API và test của TV3 |
| P0-4 Giá trị nghiệp vụ của cảnh báo nhanh | ✅ | Chương 1 mục 1.3 mới + 1 dòng trong ADR 01 |
| P1-1 Hợp nhất danh tính | ✅ | Tài liệu TV2 mục 3.4 mới |
| P1-2 Phân quyền & dữ liệu cá nhân | ✅ | Tài liệu TV2 mục 3.5 mới; RSK-04 của TV1 đã có đối sách từ trước |
| P1-3 "Dự báo rủi ro" trong DO-05 | ✅ | **Chờ cả nhóm đồng ý** |
| P1-4 Giới hạn bộ luật | ✅ | Tài liệu FR mục 2 |
| P2-3 Câu hỏi "thay đổi giả định" | ✅ | Thêm 5 tình huống vào phân tích tác động của TV1 |
| *Ngoài kế hoạch:* demo sự kiện LMS qua Mock API | ✅ | Đề ghi "điểm **và hoạt động học tập**"; trước đây demo chỉ có vế điểm |
| *Ngoài kế hoạch:* dashboard 1.420 SV | ✅ | Sửa thành 25.000 SV cho khớp giả định của TV1 |
| *Ngoài kế hoạch:* dẫn chiếu sai ở FR-05 | ✅ | "mục 4.2" → "mục 3.3" |
| P2-1 Ghép báo cáo Word, P2-4 file Archi, slide, video | ❌ | Việc của cả nhóm, xem mục 6 |

---

## 1. Thống nhất điểm sửa 8.0 (P0-3)

**Vì sao sai:** hợp đồng chung (`00_universal_contract.md` dòng 67) và ADR-02 mục 7.1 dùng ví dụ sửa điểm **2.0 → 8.0**. Nhưng nút demo của TV2, toàn bộ Mock API của TV3 và test `tc03`/`tc04` lại dùng **8.5**. Kế hoạch ghi "`tc03`, `tc04` và Mock API đều dùng 8.0"; điều này **không đúng**, nên nếu chỉ sửa mock-ui như kế hoạch thì khi demo qua `/ui/` màn hình vẫn gửi 8.5.

**Đã sửa (`8.5` → `8.0`):** `mock-ui/app.js`, `mock-ui/index.html`, `mock-ui/README.md`, `mock-api/ui_bridge.js`, `mock-api/README.md`, `mock-api/test_requests.http`, `test_scenarios/tc03_grade_correction_revoke.json`, `test_scenarios/tc04_stale_event.json`, `test_scenarios/README.md`, `01_nfr_bpmn_exception.md` (TC-03), `01_fr_bpmn_core.md` (FR-12), `REPORT_OUTLINE.md`.

**An toàn:** 8.0 vẫn ≥ 4.0 nên hành vi không đổi (hết luật → `REVOKED`); test vẫn 18/18 PASS. Sau khi sửa, `8.5` chỉ còn trong `28.5` (điểm tuyển sinh).

**Outline mục 4.2:** "sửa điểm sau **45 giây**" → "**60 giây** (ADR 02 mục 7.1), bản tin cũ đến muộn ở giây thứ 62". Không tài liệu nào của TV3 có mốc 45 giây.

---

## 2. Prototype (TV2 + TV3)

### 2.1 Tab Hồ sơ Student 360 đọc dữ liệu từ Mock API (P0-2)
**Vì sao:** đề là "Student 360 & **Data Hub**", nhưng trước đây tab hồ sơ chỉ là dữ liệu viết cứng. Gửi điểm hay sửa điểm thì bảng cảnh báo đổi, còn hồ sơ đứng yên.

**Hành vi mới** (chỉ khi mở `http://localhost:8000/ui/`):
- Điểm học phần (kèm `version`), số ngày không hoạt động LMS và Academic Alert lấy từ `GET /api/v1/students/{id}/profile` và `GET /api/v1/alerts`. Giá trị lấy từ API có hậu tố `· API`.
- Tự vẽ lại sau mỗi sự kiện (bridge phát `mockapi:changed`). Sau khi demo, tab tự mở hồ sơ của sinh viên vừa dùng (`mockapi:demo-student`).
- Mỗi khối có nhãn nguồn: `Batch · EXT-01`, `Stream · EXT-04 · Mock API`, `Stream · EXT-03 · Mock API`, `Batch · EXT-02`. Dòng ghi chú dưới tên sinh viên nói rõ phần nào là dữ liệu sống, phần nào là dữ liệu mẫu (tuyển sinh, việc làm, CPA/GPA: nhánh batch chưa có mock).
- Không chạy server: giữ nguyên dữ liệu tĩnh như cũ, ghi chú "Chế độ độc lập".

**File:** `mock-ui/app.js` (`overlayLive`, `applyLive`, `ensureDemoStudent`), `mock-ui/index.html`, `mock-ui/style.css`, `mock-api/ui_bridge.js` (hàm `announce`, phát sự kiện trong `refresh`).

### 2.2 Nút sự kiện LMS trên bảng điều khiển Mock API (ngoài kế hoạch)
**Vì sao:** đề yêu cầu "điểm **và hoạt động học tập** cần phản ánh lên cảnh báo". Mock API có endpoint `/api/v1/stream/lms`, nhưng giao diện demo không có nút nào gửi sự kiện LMS. Giảng viên hỏi về LMS thì nhóm chỉ có test để chỉ.

**Thêm 2 nút** (áp cho sinh viên vừa demo, chưa có thì cho `20210112`):
- `REQ-02: LMS vắng 15 ngày (BR-02)` → tạo Alert `WARNING`, hoặc nâng `CRITICAL` (BR-03) nếu đang có điểm < 3.0.
- `LMS: hoạt động trở lại` → hạ mức, hoặc `REVOKED` nếu hết luật.

### 2.3 Nhãn SLA và độ trễ (P0-1)
| Trước | Sau | Lý do |
|:---|:---|:---|
| Thẻ xanh "Fast Alert Engine: < 30s SLA" | "mục tiêu SLA < 30s" (thẻ trung tính) | Màu xanh ngầm báo đã đạt SLA |
| KPI "Độ Trễ Cảnh Báo (SLA < 30s)" | "(mục tiêu < 30s)" | Như trên |
| Cột "Độ Trễ Xử Lý" | "Độ Trễ (mô phỏng)" | Số trong cột là giá trị mô phỏng |
| Toast "PHÁT HIỆN CẢNH BÁO HỌC VỤ MỚI (< 30s SLA)" | bỏ "(< 30s SLA)" | Như trên |
| Phụ đề tab Cảnh báo nhanh | thêm "prototype kiểm chứng logic, độ trễ là giá trị mô phỏng" | Trả lời sẵn câu hỏi "prototype có chứng minh SLA không?" |

### 2.4 Dashboard Ban Giám hiệu (ngoài kế hoạch)
**Vì sao:** dashboard ghi "Tổng SV toàn trường **1,420**", trong khi giả định của TV1 (`01_vision_motivation.md` mục 1.1) là **~25.000 SV**. Lỗi dễ bị bắt khi chuyển vai trò.
**Sửa:** số liệu theo Viện nay cộng ra **25.000 SV**, 675 SV có nguy cơ (2,7%); KPI và dòng tổng tính từ cùng một bảng `BOARD_ROWS`, có ghi "mô phỏng".

---

## 3. Tài liệu

| File | Nội dung | Mục kế hoạch | Người cần duyệt |
|:---|:---|:---:|:---:|
| `01_tv1_governance_togaf/01_vision_motivation.md` | **Mục 1.3 mới** "Giá trị nghiệp vụ của cảnh báo nhanh": 30 giây là giả định `ASM-A4`; giá trị thật là can thiệp trong kỳ và thu hồi cảnh báo sai trước khi đến SV; vì sao 30 giây; thừa nhận đánh đổi chi phí, Phase 1 vẫn là batch | P0-4 | TV1 |
| `02_tv2_core_student360/03_adr_01_integration.md` | Thêm dòng đánh đổi "Nếu bỏ yêu cầu < 30 giây, Batch ETL hằng đêm là đủ; Hybrid chỉ hợp lý vì Biến thể B". Sửa câu "số liệu thực do TV3 kiểm chứng bằng Mock API" (sai: Mock API không đo được độ trễ Kafka) | P0-4 | TV2 |
| `00_universal_contract.md` | DO-05: "dự báo rủi ro" → "đánh giá rủi ro theo luật BR-01..04 (rule-based); ML ngoài phạm vi". Trước đây mâu thuẫn với phần "ngoài phạm vi" của TV2 và TV3 | P1-3 | **Cả nhóm** |
| `02_tv2_core_student360/02_archimate_c4_schema.md` | **Mục 3.4 mới** Hợp nhất danh tính: bảng `alumni_student_map`, hàng chờ đối soát, không ghép theo họ tên, vai trò thật của nguồn Việc làm. **Mục 3.5 mới** Phân quyền theo nhóm trường và Nghị định 13/2023/NĐ-CP (`salary_bracket` chỉ dùng tổng hợp ẩn danh). JSON Schema chuyển thành 3.6 | P1-1, P1-2 | TV2 |
| `02_tv2_core_student360/01_fr_bpmn_core.md` | Đoạn "Giới hạn của bộ luật BR-01..04"; sửa dẫn chiếu FR-05 (mục 4.2 → 3.3); cập nhật cột minh chứng FR-03, 06, 08, 10; thêm 5 dòng vào bảng "chỗ lệch đã sửa" | P1-4 | TV2 |
| `01_tv1_governance_togaf/03_risks_traceability.md` | Phân tích tác động thêm 5 tình huống: nới SLA 15 phút / 1 giờ, siết còn 5 giây, LMS chỉ xuất file đêm, không chung `student_id`, chỉ có 1 máy chủ | P2-3 | TV1 |
| `report/REPORT_OUTLINE.md` | 3.2 bỏ "Kafka/RabbitMQ" → Kafka + Kafka Streams + Redis + PostgreSQL; 3.3 bỏ "Zero-copy" → cơ chế M1–M8 thực sự có; 4.1 "Redis Hash" → `SET NX EX`; 4.2 sửa 60 giây; 4.3 thêm câu bắt buộc "prototype chứng minh logic, SLA được lập luận"; 1.4 trỏ tới mục 1.3 mới | P0-1, P0-3 | TV1, TV3 |
| `mock-ui/README.md`, `mock-api/README.md` | Mô tả hành vi mới; kịch bản demo khuyên dùng khi bảo vệ (~2 phút) | — | TV2, TV3 |

**Cố ý giữ nguyên:** dòng RabbitMQ ở `02_archimate_tech_infra.md` mục 4 của TV3. Đó là **phương án đã cân nhắc và loại bỏ**, kèm lý do (không giữ thứ tự, không phát lại), là lập luận tốt. Vì vậy tiêu chí "không còn RabbitMQ trong tài liệu" của kế hoạch không áp cho dòng này.

---

## 4. Những chỗ kế hoạch sửa lỗi ghi chưa đúng (để nhóm khỏi làm theo nhầm)

| Kế hoạch ghi | Thực tế |
|:---|:---|
| `tc03`, `tc04`, Mock API dùng 8.0 | Dùng 8.5 (đã sửa ở mục 1) |
| Giả định "ASP-04" | Lúc viết đợt 1, mã trong repo là `ASM-A4`; sau đó TV1 đổi sang `ASP-0*`, nên **`ASP-04` là đúng** (đã đồng bộ ở đợt 3) |
| Ngân sách độ trễ ở "ADR 02 mục 5.x" | Ở **ADR 01 mục 5** và **ADR 02 mục 7** |
| `app.js` còn "Đạt chuẩn" | Đã xoá từ commit `e8eda7f` |
| File Archi không có Business process | Có view "03 - Business & Application Layer" với 3 BusinessProcess, 4 BusinessActor, 3 BusinessService. **Chỉ thiếu lớp Technology** |
| Stack "Kafka + Flink" | TV3 chọn **Kafka Streams**, Flink là phương án thay thế; nói "Flink" khi vấn đáp sẽ lệch ADR |
| TV1 cần bổ sung đối sách RSK-04 | Đã có sẵn (RBAC, TLS 1.3, AES-256, Audit Log) |

---

## 5. Cách tự kiểm tra lại

```bash
python mock-api/test_api.py          # kỳ vọng: TONG: 18/18 kich ban dat
python mock-api/server.py            # rồi mở http://localhost:8000/ui/
```
Kịch bản kiểm tra tay (cũng là kịch bản demo):
1. Tab **Hồ sơ 360**: Nguyễn Văn An hiện `CRITICAL (BR-03)`, điểm 2.5 `· API`, 17 ngày không hoạt động `· API`.
2. **Giả lập điểm < 3.0** → tab Hồ sơ 360 tự mở Đỗ Khánh Linh, `WARNING (BR-01)`, điểm 2.0.
3. Tab Cảnh báo nhanh → **LMS vắng 15 ngày** → `CRITICAL (BR-03)`, vẫn cùng mã Alert.
4. **Sửa điểm 8.0** → hạ `WARNING (BR-02)`, điểm 8.0 `v2`.
5. **LMS: hoạt động trở lại** → `REVOKED`; hồ sơ ghi "Không có cảnh báo ACTIVE. Lịch sử: … (REVOKED)".
6. Đổi vai trò **Ban Giám hiệu** → 25.000 SV, 675 có nguy cơ, 2,7%.
7. Mở thẳng `mock-ui/index.html` (không server) → mọi nút vẫn chạy, hồ sơ ghi "Chế độ độc lập".

---

## 6. Việc còn lại (chưa làm trong lần này)

| Việc | Người | Ghi chú |
|:---|:---|:---|
| **P2-4: thêm lớp Technology vào file Archi chung** | TV1, TV3 | File `student360_tv1_togaf.archimate` sinh từ `diagrams/src/generate_archi_model.py`; nên thêm view Technology (Node, System Software) khớp `02_archimate_tech_infra.md` |
| Sửa lỗi ký hiệu ở `archimate_app_bus.png` | TV2 | Data object lồng trong Component, actor nối bằng Triggering, hệ thống ngoài vẽ khung tự chế |
| Chụp lại ảnh `docs/02_tv2_core_student360/diagrams/ui/*.png` | TV2 | Ảnh cũ chưa có nhãn nguồn, nút LMS, số 25.000 |
| Ghép báo cáo Word (P2-1), slide 10–12 trang, video demo dự phòng | Cả nhóm | Nên quay video theo kịch bản ở mục 5 |
| Nhánh batch (tuyển sinh, việc làm) vẫn chỉ là dữ liệu mẫu | — | Chấp nhận được (đề bắt buộc 1 kịch bản end-to-end + 1 ngoại lệ). Khi thuyết trình nói rõ: "nhánh batch thiết kế ở ADR 01 và Phase 1; prototype tập trung vào nhánh stream của Biến thể B" |
| Bảng "SV cần chú ý" ở Dashboard của Cố vấn chưa đọc API | — | Ô đếm "SV có nguy cơ" đã theo API; danh sách vẫn là dữ liệu tĩnh |

---

## 7. Gợi ý commit

```bash
git add -A -- docs mock-ui mock-api
git commit -m "fix: thống nhất điểm sửa 8.0, nối Hồ sơ 360 với Mock API, thêm demo sự kiện LMS, bổ sung lập luận Ch.1/Ch.2/Ch.5"
git push -u origin feature/tv2-review-fixes
```
Lưu ý: thư mục gốc có một file lạ không được git theo dõi, tên `e main --exec git commit --amend --no-edit --reset-author` (có vẻ do gõ nhầm lệnh git). Lệnh `git add` ở trên đã loại trừ nó; nên xoá file này trước khi push.

---
---

# Đợt 2: Sửa khóa điểm theo bài thi (`exam_type`) và lệch Hợp đồng chung

**Nhánh:** `fix/grade-exam-type` · **Kiểm chứng:** `python mock-api/test_api.py` → **20/20 PASS** (18 cũ + 2 mới); chạy lại 6 bước của người review trên Mock API; giao diện `/ui/` chạy đủ kịch bản demo, không lỗi console.

> **Cần TV3 review:** sửa `mock-api/server.py`, test, NFR, ADR-02, tài liệu hạ tầng và sơ đồ BPMN 2 đều là phần của TV3. **TV2** xem schema mục 3.3 và `mock-ui/app.js`.

## 1. Lỗi được báo (đã tái hiện được)

| Bước | Gửi vào | Trước khi sửa | Sau khi sửa |
|:---:|:---|:---|:---|
| 1 | Giữa kỳ 2.0, v1 | Tạo Alert BR-01 | Như cũ |
| 2 | Cuối kỳ 8.0, v1 | `is_stale: true`: **điểm cuối kỳ bị bỏ qua** | Được nhận, không thu hồi cảnh báo |
| 3 | Cuối kỳ 8.0, v2 | `alert_revoked: true`: **thu hồi oan** như thể sửa điểm giữa kỳ | Là bản sửa của bài cuối kỳ; cảnh báo giữa kỳ vẫn `ACTIVE` |
| 4 | Bản tin đúng DO-03 (có `exam_type`, `timestamp`, không có `event_type`) | **Lỗi 400**, đẩy vào DLQ | Được nhận |
| 5 | Xem hồ sơ | Chỉ còn 1 điểm (giữa kỳ bị ghi đè) | Đủ 2 điểm, mỗi điểm có `exam_type` |
| 6 | Xem Alert | Có `reason`, **không có `trigger_reason`** (DO-06) | Có cả `trigger_reason` lẫn `reason` |

## 2. Nguyên nhân

- **Lỗi 1, 3, 5:** `version` được đếm theo `(student_id, course_id)`, tức một bộ đếm cho cả môn, và Mock API không đọc `exam_type`. Một môn có nhiều bài thi nên điểm cuối kỳ bị hiểu thành bản tin cũ hoặc bản sửa của điểm giữa kỳ. Đây là lỗi **thiết kế**: NFR-05, schema mục 3.3, ADR-02 mục 5.1 và cơ chế M5/L2 đều ghi khóa theo môn. Code làm đúng theo thiết kế đó, và không test nào gửi hai bài thi cùng một môn nên lỗi lọt qua.
- **Lỗi 4:** Mock API bắt buộc `event_type`, trường này không có trong DO-03 của Hợp đồng chung.
- **Lỗi 6:** bản Mock API viết lại ngày 04/12 (`e88b975`) đổi tên trường `trigger_reason` thành `reason`.

Lịch sử: hợp đồng, test mẫu và ví dụ request ban đầu (`2f8536f`, 18/11) đều có `exam_type` và `trigger_reason`; bản viết lại đã làm rơi hai trường này và thêm `event_type` bắt buộc.

## 3. Cách sửa (chọn hướng ít ảnh hưởng báo cáo và sơ đồ)

| Thành phần | Thay đổi |
|:---|:---|
| `mock-api/server.py` | Điểm lưu và so `version` theo `(student_id, course_id, exam_type)`. `exam_type` thuộc `QUIZ` / `MIDTERM` / `FINAL`; **thiếu thì coi là `MIDTERM`** (chỉ để tương thích test cũ; Grading System theo hợp đồng luôn gửi). `event_type` **không bắt buộc** (thiếu thì suy ra: v1 là nộp mới, v > 1 là bản sửa). `timestamp` nếu có phải là ISO 8601. Alert có thêm `trigger_reason`. Lý do ghi rõ bài thi ("Điểm IT4350 giữa kỳ = 2.0"); trigger dạng `BR-01:IT4350:MIDTERM`. Hồ sơ trả `exam_type` cho từng điểm. Xử lý lại DLQ không còn dựa vào `event_type` để phân biệt bản tin điểm và LMS |
| Test mới | `tc17_multi_exam_same_course.json` (đúng tình huống trên), `tc18_contract_do03_do06.json` (bản tin đúng DO-03, `trigger_reason`, `exam_type` sai bị từ chối). Viết trước khi sửa code và đã xác nhận **đỏ** trên code cũ |
| `mock-api/ui_bridge.js`, `mock-ui/app.js` | Bản tin demo gửi `exam_type: MIDTERM`; tab Hồ sơ 360 ghép điểm theo môn + bài thi, hiện đúng nhãn "Giữa kỳ / Cuối kỳ" |
| Tài liệu (chỉ đổi chữ) | `(student_id, course_id)` → `(student_id, course_id, exam_type)` ở NFR-05 và hai dòng khác của `01_nfr_bpmn_exception.md`, M5 và L2 của `02_archimate_tech_infra.md`, ADR-02 mục 5.1, schema TV2 mục 3.3 (thêm câu giải thích `grade_version`). Thêm TC-17, TC-18 vào danh sách test; đổi "18" thành "20" ở README, README Mock API, outline. Ví dụ curl và `test_requests.http` có `exam_type` |
| Sơ đồ | Chỉ **BPMN 2** đổi một nhãn ("So sánh version… cho (student_id, course_id, exam_type)"); đã xuất lại SVG và PNG cùng kích thước 2430×1010 |

**Không thay đổi:** Hợp đồng chung (DO-03 vốn đã đúng), ArchiMate, C4, BPMN 1, sơ đồ lineage (vốn đã ghi `exam_type`), các quyết định ADR, ngân sách độ trễ, luật BR, JSON Schema.

## 4. Đánh đổi đã chấp nhận

- Cho phép thiếu `exam_type` (mặc định `MIDTERM`) là khoan dung hơn hợp đồng. Mục đích chỉ để 18 test cũ và các bản tin demo cũ chạy nguyên trạng. Khi bị hỏi thì nói thẳng như vậy.
- JSON Schema giữ một `grade_version` cho mỗi môn (là version của lần cập nhật gần nhất); version của từng bài thi nằm ở state store. Cách sạch hơn là mỗi bài thi một bản ghi riêng trong schema, nhưng sẽ kéo theo sửa schema, file mẫu và bảng ánh xạ.
- LMS: Mock API vẫn dùng bản tin tóm tắt (`days_inactive`) và bắt buộc `event_type` cho LMS, khác hình dạng `DO-02` trong hợp đồng. Không sửa lần này.

## 5. Câu trả lời khi vấn đáp

*"Phiên bản điểm được đếm theo từng bài thi. Điểm cuối kỳ là một sự kiện mới, không phải bản sửa của điểm giữa kỳ, nên không bị coi là bản tin cũ và không thu hồi cảnh báo của bài giữa kỳ. Cảnh báo chỉ thu hồi khi giảng viên sửa đúng bài đã gây ra cảnh báo."*

## 6. Lỗi khác còn tồn tại (chưa sửa trong đợt này; đã sửa ở đợt 3)

- Mã giả định đã đổi từ `ASM-A*` sang `ASP-0*`, nhưng `01_vision_motivation.md` dòng 24 và `02_archimate_c4_schema.md` dòng 54, 94 vẫn dùng mã cũ. Mục 4 của đợt 1 ở trên (ghi `ASM-A4` là đúng) nay đã cũ.
- Mục 6 "Đối chiếu thiết kế" của `01_fr_bpmn_core.md` bị mất trong merge `2c96da8`; README TV2 vẫn trỏ tới mục này.
- `README.md` dòng 4 link tới `CONTRIBUTING.md` (đã bị xoá).
- File rác `e main --exec git commit --amend --no-edit --reset-author` đang nằm trong `main`.

---

# Đợt 3: Sửa các lỗi nhất quán còn lại (nhánh `fix/consistency-round3`)

Phạm vi: các lỗi người review liệt kê sau PR #10 và các mục ở "Đợt 2, mục 6". Không đổi logic Mock API, nên bộ kiểm thử vẫn **20/20 PASS**.

## 1. Đã sửa

| # | Lỗi | Sửa | File | Người cần xem |
|:---:|:---|:---|:---|:---:|
| 1 | Hình 2.2 thiếu quan hệ Access của `SVC-04` và `SVC-05` với `DO-05` | Thêm `SVC-04 ↔ DO-05` (đọc chỉ số, ghi `risk_assessment`, mũi tên hai đầu) và `SVC-05 → DO-05` (đọc). Bảng ở tài liệu 02 mục 1 ghi rõ `SVC-04` vừa đọc vừa ghi `DO-05` | `diagrams/src/archimate_app_bus.py`, `archimate_app_bus.svg` / `.png` (giữ kích thước 2248×1440), `02_archimate_c4_schema.md` | TV2 |
| 2 | File `.archimate` thiếu Realization so với bảng truy vết của TV3 | Thêm `SVC-02, SVC-05 → REQ-01`; `SVC-02 → REQ-02`; `SVC-03, SVC-04, SVC-05 → REQ-03` | `01_tv1.../diagrams/src/generate_archi_model.py` | TV1 |
| 3 | `.archimate` thiếu Access `SVC-04 → DO-05` | Thêm (kiểu đọc/ghi), vẽ trong View 03 | như trên | TV1 |
| 4 | Giảng viên (Actor) kích hoạt thẳng Process "Giám sát Học vụ", sai cú pháp ArchiMate | Thêm Business Event "Điểm mới / sửa điểm / hoạt động LMS phát sinh": Giảng viên —Association→ Event —Triggering→ Process, giống Hình 2.2 của TV2 | như trên | TV1 |
| 5 | `.archimate` không có tầng Technology | Thêm **View 04 - Technology Layer (Đồng bộ TV3)**: 10 Node (kèm System Software lồng bên trong), 6 Artifact hiện thực hóa `SVC-01..05`, 9 Flow giữa các Node, theo `02_archimate_tech_infra.md` | như trên | TV1, TV3 |
| 6 | `student360_tv1_togaf_exchange.xml` không có cách sinh lại, sẽ lệch với `.archimate` | Thêm `export_exchange.py` sinh file exchange từ cùng mô hình. Đã kiểm: với mô hình cũ, file sinh ra trùng file Archi đã xuất, chỉ lệch 1 px ở 5 điểm uốn do làm tròn | `src/export_exchange.py`, `student360_tv1_togaf_exchange.xml`, README TV1 | TV1 |
| 7 | Mã giả định cũ `ASM-A*` | `ASM-A4 → ASP-04` (vision 1.3), `ASM-A6 → ASP-06`, `ASM-A3 → ASP-03` (tài liệu 02 TV2). Mục 4 của đợt 1 đã sửa lại | `01_vision_motivation.md`, `02_archimate_c4_schema.md`, file này | TV1, TV2 |
| 8 | Mục 6 "Đối chiếu thiết kế với bộ chức năng chuẩn" bị mất khi merge `2c96da8` | Khôi phục từ commit `9bbe077`, giữ nguyên mục 5 của nhóm. Cập nhật: dòng "Khóa `version`" nay theo `(student_id, course_id, exam_type)`; thêm dòng `Grade Event` đúng `DO-03` (TC-18); FR-02 nhắc TC-17 | `01_fr_bpmn_core.md` | TV2 |
| 9 | Nhãn "WebSocket Live Feed" trong khi prototype dùng SSE | Đổi thành "Live Feed (SSE mô phỏng WebSocket)" | `mock-ui/index.html` | TV2 |
| 10 | Mock API nhận `days_inactive` tổng hợp, khác `DO-02` nhưng không ghi ở đâu | Thêm ghi chú: hợp đồng định nghĩa `DO-02` là nhật ký từng lần hoạt động; prototype nhận chỉ số đã tổng hợp; trong kiến trúc đích `SVC-03` tổng hợp vào `lms_summary.days_inactive`. Prototype kiểm chứng logic `BR-02` / `BR-03`, không kiểm chứng bước tổng hợp | `mock-api/README.md` | TV3 |
| 11 | Badge README trỏ tới `CONTRIBUTING.md` đã bị xoá | Bỏ badge | `README.md` | — |
| 12 | File thừa trong repo | Xoá `TV2_diagrams_fixed.zip` và file rác `e main --exec git commit --amend --no-edit --reset-author` | — | — |

## 2. Cách làm để ít ảnh hưởng

- Phần tử, quan hệ và hình mới trong `.archimate` dùng **id cố định** (`be_evt`, `rel_svc2_req1`, `tech_*`...). Toàn bộ id cũ được giữ nguyên. Chỉ `rel_0157` đổi kiểu, từ Triggering sang Association. Mở lại trong Archi không mất bố cục cũ.
- **Không** xuất lại `archimate_motivation.png` và `archimate_migration.png`, vì View 01 và 02 không đổi.
- Sơ đồ Hình 2.2 chỉ thêm 2 đường Access, không di chuyển hình nào.

## 3. Việc TV1 cần làm (máy này không có Archi)

1. Mở `student360_tv1_togaf.archimate` trong Archi 5.x, kiểm tra View 03 và View 04, chỉnh vị trí nếu cần rồi **Save**. Archi sẽ sắp lại thứ tự thuộc tính trong file; đó là thay đổi hình thức, không đổi nội dung.
2. Nếu muốn có ảnh tầng Technology cho báo cáo: View 04 → *File → Export → View As Image*.
3. Sau khi sửa trong Archi, dùng *File → Export → Model to Open Exchange File* (ghi đè `_exchange.xml`), hoặc chạy `python export_exchange.py` nếu sửa trong mã nguồn.

## 4. Kiểm tra đã chạy

- `python mock-api/test_api.py` → **20/20 PASS**.
- Hai file `.archimate` và `_exchange.xml` đọc được bằng trình phân tích XML. Đã so id với bản cũ: không mất id nào; có 125 id mới; chỉ `rel_0157` đổi.
- Đã xem lại Hình 2.2 sau khi xuất lại, và bản xem trước của View 03 và View 04.

## 5. Cách push (bạn tự làm)

```bash
git checkout fix/consistency-round3
git add -A
git status        # kiểm tra: 2 file bị xoá, không có file lạ
git commit -m "fix: dong bo Hinh 2.2, ArchiMate (Realization, Access, Business Event, Technology view), ASP, muc 6 FR, ghi chu DO-02"
git push -u origin fix/consistency-round3
```

Sau đó tạo Pull Request vào `main`. Gắn TV1 review phần `.archimate` và mã giả định, TV2 review Hình 2.2, mục 6 FR và nhãn UI, TV3 review ghi chú `DO-02` và View 04.
