# 📑 HẠNG MỤC 1 - TV3: YÊU CẦU PHI CHỨC NĂNG (NFR) & BPMN 2 LUỒNG NGOẠI LỆ

> **Phạm vi:** `REQ-02` (cảnh báo nhanh, SLA < 30 giây) và `REQ-03` (chống trùng lặp, thu hồi / hạ mức cảnh báo khi sửa điểm).
> Danh pháp tuân thủ `docs/00_universal_contract.md`: nguồn `EXT-01..04`, Core Services `SVC-01..05`, Data Objects `DO-01..06`.
> Tài liệu này **chốt các con số** mà TV2 để ngỏ (tỷ lệ phần trăm của SLA ở `FR-10`, cơ chế xử lý ở `FR-12`) và là đầu vào cho ArchiMate Technology (Hạng mục 2), ADR 02 (Hạng mục 3) và Mock API (Hạng mục 4).

---

## 1. Giả định về tải và phạm vi

Các con số dưới đây là **giả định thiết kế của nhóm** cho một trường đại học cỡ trung bình, không phải số đo thực tế. Nhóm có thể điều chỉnh khi họp.

| Giả định | Giá trị | Ghi chú |
|:---|:---:|:---|
| Số sinh viên đang học | ≈ 20.000 | Cơ sở để tính tải LMS |
| Số `Grade Event` khi nhập điểm cuối kỳ hàng loạt | 5.000 sự kiện trong ≈ 60 giây | Kịch bản xấu nhất theo đề bài (≈ 83 sự kiện/giây trung bình) |
| Dạng cao điểm (burst) | 5.000 sự kiện trong ≤ 10 giây | Giảng viên bấm lưu cả bảng điểm một lần (≈ 500 sự kiện/giây) |
| Tỷ lệ sự kiện bị gửi lại do mạng chập chờn | ≈ 1 đến 5% | Nguồn: giả định, cần tính vào cả tải lẫn kiểm thử trùng lặp |
| Cố vấn học tập | ≈ 100 người, mỗi người phụ trách ≈ 200 sinh viên | Ảnh hưởng đến thiết kế chống bão cảnh báo |

**Ngoài phạm vi:** thuật toán dự báo rủi ro bằng Machine Learning; sửa dữ liệu gốc trên các hệ thống nguồn; chi phí hạ tầng chi tiết.

---

## 2. Bộ Yêu Cầu Phi Chức Năng (NFR)

Cột **Kiểm chứng** trỏ tới các kịch bản kiểm thử sẽ được định nghĩa ở mục 5 và hiện thực trong `mock-api/` (Hạng mục 4).

| ID | Thuộc tính | Yêu cầu | Thước đo | Truy vết | Kiểm chứng |
|:---:|:---|:---|:---|:---:|:---:|
| **NFR-01** | **Độ trễ cảnh báo (Latency)** | Từ lúc `Grade Event` / `LMS Activity Log` phát sinh đến lúc `Academic Alert` được tạo và hiển thị trên Portal: **99% sự kiện < 30 giây** (SLA của `REQ-02`); **95% ≤ 5 giây**; trung vị ≈ 3 giây (khớp ngân sách ở `ADR-01`). | `latency_seconds` trong `DO-06` = thời điểm tạo Alert trừ `timestamp` của sự kiện; theo dõi p50 / p95 / p99. | `REQ-02`, `FR-10`, `SVC-02`, `SVC-04`, `SVC-05` | TC-01, TC-05 |
| **NFR-02** | **Thông lượng (Throughput)** | Chịu liên tục **≥ 500 sự kiện/giây** (gấp ≈ 6 lần mức trung bình 83 sự kiện/giây của đợt nhập điểm cuối kỳ), không mất sự kiện. Trong lúc cao điểm vẫn giữ NFR-01 (p99 < 30 giây). | Sự kiện xử lý / giây; độ trễ hàng đợi (consumer lag) < 10 giây. | `REQ-02`, `RSK-02`, `RSK-06` | TC-05 |
| **NFR-03** | **Tính sẵn sàng (Availability)** | Đường xử lý sự kiện (`SVC-02` → `SVC-04` → `SVC-05`) sẵn sàng **≥ 99,5% mỗi tháng** (≈ 3,6 giờ ngừng tối đa). Khi `SVC-04` tạm dừng, `SVC-02` vẫn nhận và lưu đệm sự kiện, xử lý bù khi phục hồi. Thời gian phục hồi (RTO) ≤ 15 phút. | Tỷ lệ thời gian dịch vụ trả lời hợp lệ; thời gian từ lúc lỗi đến lúc xử lý lại hết hàng đợi. | `REQ-02`, `RSK-03` | TC-07, TC-15 |
| **NFR-04** | **Chống trùng lặp (Idempotency)** | Cùng một `event_id` được gửi nhiều lần chỉ được **xử lý đúng một lần**: không sinh thêm `Academic Alert`, không ghi đè hồ sơ, không gửi thêm thông báo. Bản tin lặp vẫn nhận phản hồi thành công (để nguồn ngừng gửi lại) và được đánh dấu trùng. Khóa nhớ `event_id` lưu **≥ 7 ngày**. | Số Alert tạo ra khi gửi N lần cùng một bản tin phải bằng 1; số bản tin trùng bị chặn / số bản tin trùng nhận vào = 100%. | `REQ-03`, `SVC-02`, `RSK-05` | TC-02, TC-08 |
| **NFR-05** | **Đúng thứ tự & nhất quán theo phiên bản** | Với mỗi `(student_id, course_id, exam_type)` (mỗi bài thi một bộ đếm `version`), hệ thống chỉ áp dụng bản tin có `version` **cao hơn** bản đã áp dụng. Điểm của bài thi khác trong cùng môn (ví dụ cuối kỳ sau giữa kỳ) là sự kiện mới, không phải bản sửa. Bản tin cũ đến muộn bị bỏ qua, không ghi đè điểm mới và không tạo lại Alert. Các sự kiện cùng `student_id` được xử lý tuần tự. | Số lần điểm cũ ghi đè điểm mới = 0; số Alert sinh ra từ bản tin stale = 0. | `REQ-03`, `SVC-02`, `SVC-03`, `SVC-04`, `RSK-01`, `RSK-05` | TC-04, TC-17 |
| **NFR-06** | **Thu hồi chính xác khi sửa điểm** | Khi điểm sửa làm điều kiện luật không còn đúng, `Academic Alert` chuyển `ACTIVE → REVOKED` và Student 360 Profile cập nhật điểm mới **trong cùng ngân sách độ trễ NFR-01**. Lịch sử phiên bản được giữ để truy vết (không xóa bản ghi). | Thời gian từ `GRADE_UPDATED` đến trạng thái `REVOKED` hiển thị trên Portal; số Alert `ACTIVE` mồ côi sau sửa điểm = 0. | `REQ-03`, `FR-12`, `SVC-03`, `SVC-04`, `SVC-05`, `RSK-05` | TC-03 |
| **NFR-07** | **Kiểm soát bão cảnh báo** | Tối đa **một** Alert `ACTIVE` cho mỗi sinh viên (`alert_key = student_id`); sự kiện mới chỉ cập nhật Alert đó (thêm lý do, nâng hoặc hạ mức). Email nhắc sinh viên tối đa 1 thư/giờ/sinh viên. Dashboard gộp các Alert dồn dập thành một lượt cập nhật mỗi ≈ 1 giây thay vì vẽ lại từng cái. | Số sinh viên có hơn một Alert `ACTIVE` = 0; số thư/giờ/sinh viên ≤ 1. | `REQ-02`, `RSK-02` | TC-05, TC-09, TC-12 |
| **NFR-08** | **Độ bền & khả năng khôi phục (Durability)** | Sự kiện đã được xác nhận (ack) cho nguồn thì **không bị mất** (RPO = 0 đối với sự kiện đã ack). Bản tin sai schema đi vào Dead Letter Queue (DLQ) kèm lý do, không làm dừng cả luồng; có thể xử lý lại sau khi sửa. | Số sự kiện đã ack nhưng không có dấu vết xử lý = 0; DLQ có đủ lý do và `event_id`. | `REQ-03`, `RSK-03` | TC-06, TC-07, TC-11, TC-16 |
| **NFR-09** | **Khả năng quan sát (Observability)** | Có số đo độ trễ từng chặng, consumer lag, số trùng bị chặn, số bản tin DLQ, số Alert theo trạng thái. Cảnh báo vận hành khi p99 vượt 20 giây (sớm hơn SLA 10 giây) hoặc lag > 10 giây. | Bảng số đo có mặt trong Dashboard vận hành; ngưỡng cảnh báo cấu hình được. | `REQ-02`, `RSK-06` | TC-01, TC-05, TC-14 |

> **Lưu ý về bảo mật:** phân quyền xem dữ liệu và che dữ liệu cá nhân trong nhật ký thuộc `FR-15` (TV2) và rủi ro lộ thông tin sinh viên của TV1; tài liệu NFR này không lặp lại.

### 2.1 Ngân sách độ trễ so với SLA

`ADR-01` ước tính tổng độ trễ thiết kế ≈ 3 giây. NFR-01 dùng con số đó cho **trung vị** và cho phép dư địa lớn hơn cho đuôi phân phối:

| Mức | Mục tiêu | Ý nghĩa |
|:---:|:---:|:---|
| p50 | ≈ 3 giây | Khớp ngân sách thiết kế ở `ADR-01` |
| p95 | ≤ 5 giây | Mục tiêu thiết kế cho vận hành bình thường |
| p99 | < 30 giây | **SLA ràng buộc theo `REQ-02`** |
| Cảnh báo vận hành | p99 > 20 giây | Báo sớm trước khi vi phạm SLA |

Số đo mô phỏng sẽ được lấy từ Mock API ở Hạng mục 4 (lưu ý đây là mô phỏng trong một tiến trình, không thay thế việc đo trên hạ tầng thật; việc đo trên hạ tầng thật thuộc nghiệm thu Phase 2 của TV1).

---

## 3. Đặc Tả Quy Trình Nghiệp Vụ BPMN 2 (Luồng ngoại lệ Biến thể B)

![BPMN 2 - Luồng ngoại lệ](diagrams/bpmn_exception_flow.png)

*File nguồn: `diagrams/src/bpmn_exception_flow.py` (sinh ra `bpmn_exception_flow.svg`). Dựng lại ảnh PNG: `python render_png.py ../bpmn_exception_flow.svg` trong thư mục `diagrams/src/` (cần Playwright, hoặc xuất PNG từ file SVG bằng trình duyệt). Muốn chỉnh sửa, sửa tọa độ trong file `.py` rồi chạy lại.*

Quy trình bắt đầu từ **một sự kiện bất thường** của `LMS System` / `Grading System` và gồm 5 làn: nguồn dữ liệu, `SVC-02`, `SVC-03`, `SVC-04`, `SVC-05`.

### 3.1 Diễn giải từng bước

| Bước | Làn | Hoạt động | Kết quả / rẽ nhánh |
|:---:|:---|:---|:---|
| 1 | Nguồn dữ liệu | Hệ thống nguồn phát `Grade Event` / `LMS Activity Log` kèm `event_id` và `version`. Sự kiện bất thường có thể là gửi lại do mạng, bản tin lỗi, đến muộn hoặc giảng viên sửa điểm (`GRADE_UPDATED`). | Sang bước 2. |
| 2 | `SVC-02` | Tiếp nhận và kiểm tra schema. | Cổng **Schema hợp lệ?**: *Không* → bản tin vào **Dead Letter Queue**, ghi log, báo vận hành, kết thúc. *Có* → bước 3. |
| 3 | `SVC-02` | Kiểm tra `event_id` trong kho khóa (Redis `SETNX`, TTL ≥ 7 ngày). | Cổng **event_id chưa từng xử lý?**: *Không* → bỏ qua, trả `is_duplicate = true`, **không sinh Alert** (ngoại lệ A, `REQ-03`). *Có* → bước 4. |
| 4 | `SVC-02` | Publish lên Kafka, khóa phân vùng = `student_id` để mọi sự kiện của cùng sinh viên đi tuần tự. | Cổng **song song (AND)** tách hai nhánh: bước 5 và bước 6. |
| 5 | `SVC-03` | Cập nhật Student 360 Profile: ghi điểm mới **nếu version mới hơn**, lưu lịch sử phiên bản, tính lại CPA / GPA. | Kết thúc: hồ sơ 360 giữ điểm version mới nhất. |
| 6 | `SVC-04` | So sánh `version` của bản tin với version đã áp dụng cho `(student_id, course_id, exam_type)`. | Cổng **Version mới hơn?**: *Không* → bỏ qua bản tin cũ / đến muộn (ngoại lệ C). *Có* → bước 7. |
| 7 | `SVC-04` | Đánh giá lại luật `BR-01..BR-04` với điểm mới. | Cổng **Điều kiện cảnh báo còn đúng?** |
| 8a | `SVC-04` | *Không còn đúng* (ví dụ 2.0 sửa thành 8.0): chuyển Alert `ACTIVE → REVOKED`, ghi lý do và lịch sử (ngoại lệ B, `REQ-03`). | Sang bước 9. |
| 8b | `SVC-04` | *Vẫn đúng nhưng nhẹ hơn* (ví dụ 2.0 sửa thành 2.8, hoặc hết điều kiện `CRITICAL`): giữ `ACTIVE`, cập nhật điểm, **hạ mức** severity. | Sang bước 9. |
| 9 | `SVC-05` | Đẩy cập nhật realtime lên Dashboard (Alert gạch ngang hoặc đổi mức, giảm bộ đếm Active); báo đính chính cho Cố vấn và sinh viên. | Kết thúc: Alert và hồ sơ 360 nhất quán với điểm đã đính chính. |

### 3.2 Các ngoại lệ và hướng xử lý

| Mã | Ngoại lệ | Xử lý | Kết quả | NFR |
|:---:|:---|:---|:---|:---:|
| **A1** | Bản tin **trùng** (cùng `event_id`, do mạng gửi lại) | Chặn tại `SVC-02` bằng khóa idempotency | `is_duplicate = true`, không tạo Alert, không ghi hồ sơ lần hai | NFR-04 |
| **A2** | Bản tin **sai schema** / thiếu trường bắt buộc | Chuyển vào Dead Letter Queue kèm lý do | Không ảnh hưởng luồng chính; có thể xử lý lại sau | NFR-08 |
| **B** | **Giảng viên sửa điểm** sau khi đã phát cảnh báo (version cao hơn) | Cập nhật hồ sơ, đánh giá lại luật, thu hồi hoặc hạ mức | `REVOKED` hoặc hạ severity; Portal cập nhật tức thì | NFR-06 |
| **C** | Bản tin **đến sai thứ tự** (version cũ đến sau version mới) | So sánh `version`, bỏ qua bản cũ | Điểm mới không bị ghi đè; không tạo lại Alert | NFR-05 |

### 3.3 Các quy tắc bổ sung cho trường hợp đặc biệt

- **Alert đã `RESOLVED`** (Cố vấn đã can thiệp xong) rồi mới có sửa điểm: **không đổi** trạng thái `RESOLVED`; ghi một mục kiểm toán (audit) rằng điểm đã được đính chính để Cố vấn biết.
- **Sửa điểm từ cao xuống thấp** (ví dụ 8.0 sửa thành 2.0) khi chưa có Alert `ACTIVE`: điều kiện luật nay đúng, bản tin đi theo **luồng chính BPMN 1** và tạo Alert mới như thường lệ.
- **Sinh viên đang ở mức `CRITICAL`** (đồng thời `BR-01` và `BR-02`) và điểm được sửa làm `BR-01` hết đúng: Alert **hạ xuống `WARNING`** (do `BR-02` vẫn còn), không thu hồi hoàn toàn.
- **Khóa idempotency** là `event_id`; **khóa thứ tự** là `version` của `(student_id, course_id, exam_type)`. Hai cơ chế này độc lập nhau: `event_id` mới nhưng `version` cũ vẫn bị bỏ qua như bản tin stale.

---

## 4. Ánh xạ sang Mock API (Hạng mục 4)

| Hành vi trong BPMN 2 | Trường / phản hồi trong Mock API |
|:---|:---|
| Phát hiện trùng lặp | Phản hồi có `"is_duplicate": true`, số Alert không tăng |
| Thu hồi khi sửa điểm | Sự kiện `GRADE_UPDATED` với `version` cao hơn; Alert cũ chuyển `status = "REVOKED"`, phản hồi có `"alert_revoked": true` |
| Bỏ qua bản tin cũ | Sự kiện `version` thấp hơn trả về `"is_stale": true` (hoặc tương đương), hồ sơ và Alert không đổi |
| Bản tin lỗi | Sai schema trả mã `400` và bản tin được ghi vào danh sách DLQ |
| Độ trễ cảnh báo | `latency_seconds` trong bản ghi `Academic Alert` |

---

## 5. Danh sách kịch bản kiểm chứng (sẽ hiện thực ở Hạng mục 3 và 4)

| ID | Kịch bản | Kỳ vọng | NFR / REQ |
|:---:|:---|:---|:---:|
| **TC-01** | Gửi một `Grade Event` điểm 2.0 | Sinh Alert `ACTIVE` có `latency_seconds` < 30 | NFR-01, NFR-09, `REQ-02` |
| **TC-02** | Gửi lại **đúng** bản tin ở TC-01 nhiều lần | `is_duplicate = true`; vẫn chỉ 1 Alert | NFR-04, `REQ-03` |
| **TC-03** | Từ TC-01 (điểm 2.0), giảng viên sửa sau ≈ 60 giây: gửi `GRADE_UPDATED` điểm 8.0, `version` 2 | Alert cũ `REVOKED`; hồ sơ 360 có điểm 8.0 | NFR-06, `REQ-03` |
| **TC-04** | Gửi bản tin `version` 1 sau khi đã áp dụng `version` 2 (khác `event_id`) | Bị bỏ qua; điểm và trạng thái Alert không đổi | NFR-05, `REQ-03` |
| **TC-05** | Đẩy 5.000 `Grade Event` trong thời gian ngắn (có lẫn bản tin trùng) | Không mất sự kiện; không có Alert trùng luật; đo p50 / p95 / p99 độ trễ | NFR-01, NFR-02, NFR-07 |
| **TC-06** | Gửi bản tin sai schema (thiếu `student_id` hoặc `score` không phải số) | Mã `400`, ghi vào DLQ, luồng vẫn chạy | NFR-08 |
| **TC-07** | Mô phỏng `SVC-04` tạm dừng rồi chạy lại (hoặc xử lý bù hàng đợi) | Không mất sự kiện đã ack; cảnh báo được phát bù sau khi phục hồi | NFR-03, NFR-08 |
| **TC-08** | Gửi lại `event_id` sau 6 ngày rồi sau 8 ngày (đồng hồ ảo) | Còn hạn: `is_duplicate = true`. Hết hạn 7 ngày: không còn là bản trùng nhưng lớp version chặn (`is_stale = true`), vẫn 1 Alert | NFR-04, NFR-05 |
| **TC-09** | Sinh viên liên tiếp bị tạo Alert, nâng mức, hạ mức trong và sau 1 giờ | Thư nhắc tối đa 1 thư/giờ/sinh viên (1 thư bị chặn); thư đính chính không bị giới hạn | NFR-07 |
| **TC-10** | Sinh viên không hoạt động LMS 15 ngày, không có sự kiện nào; chạy bộ hẹn giờ `BR-02` | Tự phát hiện và tạo Alert `BR-02`; thu hồi khi sinh viên hoạt động lại | NFR-01, `REQ-02` |
| **TC-11** | Engine mất state làm mất Alert, rồi chạy quét bù | Quét bù tạo lại Alert bị sót; chạy lần hai không đổi gì | NFR-08 |
| **TC-12** | Alert đã `RESOLVED`, quét lại và thêm sự kiện | Không báo lại khi cùng mức; chỉ tạo Alert mới khi nặng hơn mức đã xử lý | NFR-07, `REQ-03` |
| **TC-13** | Đổi ngưỡng `BR-01` từ 3.0 lên 4.0 khi hệ thống đang chạy | Ngưỡng mới chỉ có hiệu lực sau chu kỳ nạp 60 giây (đồng hồ ảo); quét bù tính lại các Alert cũ; ngưỡng sai bị từ chối | NFR-06, `REQ-02` |
| **TC-14** | Gửi sự kiện trùng, sai schema, rồi xếp hàng 12 sự kiện khi engine dừng | Endpoint metrics: đếm đúng; có p50/p95/p99; consumer lag > 10 sinh cảnh báo vận hành | NFR-09, NFR-01 |
| **TC-15** | Redis chết rồi hồi phục | Fail-open: lớp version vẫn chặn bản trùng; `BR-02` tạm hoãn rồi được bù khi Redis hồi phục | NFR-03, NFR-04 |
| **TC-16** | Bản tin sai schema vào DLQ, sửa rồi xử lý lại | Xử lý lại thành công thì rời DLQ; sửa chưa đủ thì vẫn ở DLQ | NFR-08 |
| **TC-17** | Cùng môn IT4350: giữa kỳ 2.0 (v1), rồi cuối kỳ 8.0 (v1), rồi sửa giữa kỳ thành 8.0 (v2) | Điểm cuối kỳ không bị coi là bản tin cũ và không thu hồi cảnh báo; hồ sơ có đủ 2 điểm; chỉ khi sửa đúng bài giữa kỳ mới `REVOKED` | NFR-05, NFR-06 |
| **TC-18** | Bản tin đúng Hợp đồng chung `DO-03` (có `exam_type`, `timestamp`, không có `event_type`) | Được xử lý, không vào DLQ; Alert có `trigger_reason` như `DO-06`; `exam_type` sai giá trị bị từ chối | NFR-04, `REQ-02` |

*Ghi chú: TC-05 và TC-07 trên Mock API chỉ **mô phỏng** hành vi (xử lý trong bộ nhớ, một tiến trình); kết luận về thông lượng và sẵn sàng trên hạ tầng thật dựa trên thiết kế ở Hạng mục 2 và phân tích trong ADR 02, không phải số đo thật.*

---

## 6. Ma trận truy vết nhanh

| Yêu cầu | NFR liên quan | Core Service | Data Object | Node hạ tầng | Rủi ro (TV1) | Gói công việc (TV1) |
|:---:|:---|:---:|:---:|:---|:---:|:---:|
| `REQ-01` | Áp dụng gián tiếp NFR-03, NFR-08 (REQ-01 chủ yếu là yêu cầu chức năng: `FR-01..06`, `FR-13`) | `SVC-01`, `SVC-02`, `SVC-03`, `SVC-05` | `DO-01`..`DO-05` | Batch Node, Student 360 Node, Database Node (PostgreSQL), Portal Node | `RSK-01`, `RSK-04`, `RSK-07` | Phase 1 (`WP-01`, `WP-02`), Phase 3 (`WP-06`) |
| `REQ-02` | NFR-01, 02, 03, 07, 09 | `SVC-02`, `SVC-04`, `SVC-05` | `DO-02`, `DO-03`, `DO-06` | API Gateway Node, Connect Node, Cache Node (Redis), Message Broker Cluster (Kafka), Stream Node, Portal Node | `RSK-02`, `RSK-03`, `RSK-06` | Phase 2 (`WP-03`, `WP-04`, `WP-05`), Phase 3 (`WP-07`) |
| `REQ-03` | NFR-04, 05, 06, 08 | `SVC-02`, `SVC-03`, `SVC-04`, `SVC-05` | `DO-03`, `DO-05`, `DO-06` | Cache Node (Redis), Message Broker Cluster (Kafka, DLQ), Stream Node, Database Node (Alerts & Audit Store) | `RSK-01`, `RSK-05` | Phase 2 (`WP-03`, `WP-04`) |

*Cột Rủi ro và Gói công việc khớp Ma trận truy vết của TV1 (`../01_tv1_governance_togaf/03_risks_traceability.md`, mục 2). Ngoài ra, ở bảng NFR (mục 2), NFR-02 và NFR-07 còn liên quan `RSK-02`; NFR-03 và NFR-08 liên quan `RSK-03`.*

---

## 7. Liên kết

- Sơ đồ BPMN 1 (luồng chính): `../02_tv2_core_student360/diagrams/bpmn_core_flow.png`.
- Ngân sách độ trễ thiết kế: `../02_tv2_core_student360/03_adr_01_integration.md` (mục 5).
- Hạng mục kế tiếp: `02_archimate_tech_infra.md` (ArchiMate Technology và cơ chế low-latency) sẽ ánh xạ các NFR trên lên hạ tầng cụ thể.