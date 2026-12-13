# 📑 HẠNG MỤC 2 - TV3: ARCHIMATE TECHNOLOGY & CƠ CHẾ LOW-LATENCY CỦA CẢNH BÁO NHANH

> **Phạm vi:** hạ tầng triển khai cho `REQ-02` (cảnh báo < 30 giây) và `REQ-03` (chống trùng lặp, thu hồi khi sửa điểm), ánh xạ lên đúng 5 Core Services `SVC-01..05`.
> **Khớp với TV1 và TV2:** công nghệ dùng lại các lựa chọn đã nêu ở bảng ánh xạ của sơ đồ C4 (TV2) và Roadmap (TV1): API Gateway + Schema Registry, Kafka, Redis, Kafka Streams / Flink, PostgreSQL JSONB, Node.js + WebSocket, Debezium CDC, Airflow.
> **Giả định quan trọng:** hạ tầng này dựa trên việc ADR 02 chọn **Phương án 2 (In-memory Stream Rule Engine)**. Phần chứng minh lựa chọn đó nằm ở Hạng mục 3; nếu nhóm đổi quyết định thì mục 5 và node Stream Processing phải sửa theo.
> Mọi con số về kích thước và cấu hình là **đề xuất thiết kế**, chưa phải số đo trên hạ tầng thật.

---

## 1. Nguyên tắc thiết kế

| # | Nguyên tắc | Hệ quả kiến trúc | Phục vụ |
|:---:|:---|:---|:---:|
| P1 | **Đẩy sự kiện, không quét định kỳ** | Mọi chặng nối với nhau bằng Kafka và WebSocket; không có chu kỳ chờ trên đường nóng | NFR-01 |
| P2 | **Đường nóng không chạm đĩa cứng** | Luật được đánh giá bằng trạng thái trong bộ nhớ; CSDL chỉ nhận dữ liệu ghi bất đồng bộ | NFR-01, NFR-02 |
| P3 | **Mọi thứ cùng một sinh viên đi theo một phân vùng** | Khóa phân vùng = `student_id`: giữ thứ tự, không cần khóa phân tán | NFR-05 |
| P4 | **Chống trùng nhiều lớp** | Redis (nhanh) → kiểm tra `version` trong engine → ràng buộc UNIQUE ở CSDL | NFR-04, NFR-05 |
| P5 | **Hàng đợi là bộ giảm xóc** | Kafka hấp thụ đợt nhập điểm cuối kỳ; độ trễ tăng chậm thay vì mất sự kiện | NFR-02, NFR-08 |
| P6 | **Suy giảm có kiểm soát** | Một thành phần phụ lỗi (Redis, Portal) không làm dừng việc tạo Alert | NFR-03 |

---

## 2. Sơ đồ ArchiMate Application & Technology

![ArchiMate Application & Technology - Hạ tầng triển khai](diagrams/archimate_tech_infra.png)

*File nguồn: `diagrams/src/archimate_tech_infra.py` (sinh ra `archimate_tech_infra.svg` / `.png`). Dựng lại: chạy `python archimate_tech_infra.py` rồi `python render_png.py ../archimate_tech_infra.svg` trong thư mục `diagrams/src/`.*

Sơ đồ có hai tầng và dùng các phần tử ArchiMate sau:

- **Tầng Application:** 5 **Application Component** `SVC-01..05` (đúng tên ở Hợp đồng chung), đặt thành một band riêng phía trên.
- **Tầng Technology:** **Node** (khối ba chiều), **System Software**, **Artifact** (tệp triển khai, topic, kho dữ liệu), **Technology Service**.
- **Quan hệ:** **Realization** (nét đứt, tam giác rỗng) từ Artifact lên Application Component; **Flow** (nét đứt, mũi tên đặc) cho luồng dữ liệu giữa các Node; Flow màu cam là các kết nối tới Redis dùng chung.
- **Grouping:** nhóm **vùng DMZ** bao quanh API Gateway Node. Chỉ node này mở ra bên ngoài; mọi node còn lại nằm trong mạng máy chủ nội bộ (Server VLAN), kết nối bằng TLS. Sơ đồ không vẽ phần tử *Communication Network* riêng mà thể hiện phân vùng mạng bằng Grouping và ghi chú.

### 2.1 Bảng ánh xạ Core Service → hạ tầng

| Core Service | Node triển khai | System Software | Artifact | Ghi chú |
|:---:|:---|:---|:---|:---|
| `SVC-01 Batch Ingestion Service` | Batch Node | Apache Airflow + Python; Staging & Raw Store (MinIO / PostgreSQL) | `batch-etl-dags` | Lô từ `EXT-01`, `EXT-02`; đẩy vào `SVC-03` bằng REST upsert |
| `SVC-02 Stream Ingestion Gateway` | API Gateway Node (DMZ), Connect Node, Cache Node | Kong / NGINX, Schema Registry, Kafka Connect + Debezium, Redis | `stream-ingestion-gw.jar`, cấu hình `cdc-connector` | Webhook từ `EXT-03`, CDC từ `EXT-04`; lọc trùng bằng Redis; publish lên Kafka |
| `SVC-03 Student 360 Profile Service` | Student 360 App Node ×2 | Spring Boot; PostgreSQL JSONB; Redis (cache hồ sơ nóng) | `student360-service.jar` | Consume Kafka để cập nhật hồ sơ; ghi chỉ số hiện tại vào Redis; nhận upsert từ `SVC-01` |
| `SVC-04 Fast Alerting Engine` | Stream Processing Node ×2 | Kafka Streams (hoặc Flink) với state store trong bộ nhớ; Redis (đọc chỉ số) | `alerting-engine.jar` | Đánh giá `BR-01..BR-04` trên luồng, đọc chỉ số hiện tại từ Redis; ghi Alert lên Kafka và (bất đồng bộ) lên CSDL |
| `SVC-05 Academic Portal & Notification Service` | Portal Node ×2 | Node.js REST + WebSocket; Web SPA; SMTP client | `portal-api`, `web-spa` | Consume `alert.academic.v1` và đẩy WebSocket; gửi email sinh viên |

`SVC-02` chỉ là **một** phần tử trên sơ đồ, được hiện thực hóa bởi hai Artifact (`stream-ingestion-gw.jar` ở API Gateway Node và cấu hình `cdc-connector` ở Connect Node) nên nhận hai mũi tên Realization. Redis được dùng chung bởi `SVC-02` (khóa idempotency), `SVC-03` (ghi **chỉ số hiện tại**: CPA, số ngày không hoạt động LMS), `SVC-04` (đọc các chỉ số đó khi đánh giá luật) và `SVC-05` (pub/sub WebSocket). Khớp với C4 và ArchiMate Application của TV2. Portal dựng danh sách Alert từ topic compacted `alert.academic.v1` và gọi REST của `SVC-03` để lấy hồ sơ 360, nên không đọc PostgreSQL trên đường nóng.

**Hệ thống ngoài trên sơ đồ.** Cả 6 hộp ở dải trên cùng đều là Application Component nằm ngoài phạm vi Data Hub (ghi chú "ngoài" trong hộp): bốn nguồn `EXT-01..04` theo Hợp đồng chung, cộng **Email Server (SMTP)** và **SSO / Identity Provider** theo sơ đồ C4 bản cập nhật của TV2. Portal Node gửi thư sinh viên tới Email Server qua SMTP và xác thực người dùng với SSO qua OIDC (phục vụ phân quyền `FR-15`). Hai luồng này không nằm trên đường nóng của cảnh báo.

Về ký hiệu: mọi đường dữ liệu đều là **Flow** (nét đứt, mũi tên đặc). Luồng hai chiều giữa API Gateway Node và Redis (lệnh `SETNX`) là **một** Flow có mũi tên ở hai đầu.

Các node dùng chung: **Message Broker Cluster (Kafka)**, **Cache Node (Redis)**, **Database Node (PostgreSQL)**, **Monitoring Node (Prometheus + Grafana + Alertmanager)**.

### 2.2 Các Kafka topic (Artifact trong cụm Kafka)

| Topic | Khóa | Phân vùng / nhân bản | Nội dung | Ghi chú |
|:---|:---:|:---:|:---|:---|
| `evt.grade.v1` | `student_id` | 12 / RF = 3 | `Grade Event` (`DO-03`) đã chuẩn hóa | Retention 7 ngày để xử lý bù |
| `evt.lms.v1` | `student_id` | 12 / RF = 3 | `LMS Activity Log` (`DO-02`) | Retention 7 ngày |
| `alert.academic.v1` | `alert_id` | 6 / RF = 3 | `Academic Alert` (`DO-06`) | *Log compacted*: giữ trạng thái mới nhất của từng Alert (ACTIVE, REVOKED, RESOLVED) |
| `evt.dlq.v1` | `event_id` | 3 / RF = 3 | Bản tin sai schema kèm lý do | Xử lý lại sau khi sửa (NFR-08) |

---

## 3. Lựa chọn công nghệ và lý do

| Thành phần | Chọn | Phương án đã cân nhắc | Lý do chọn |
|:---|:---|:---|:---|
| Message Broker | **Apache Kafka** | RabbitMQ | Log phân vùng giữ **thứ tự theo khóa** (P3), lưu lại sự kiện để xử lý bù và phát lại (NFR-08), thông lượng dư xa 500 sự kiện/giây. RabbitMQ đơn giản hơn nhưng không giữ thứ tự khi nhiều consumer và không phát lại tự nhiên. Đánh đổi: Kafka vận hành nặng hơn. |
| Xử lý luồng | **Kafka Streams** (Flink là phương án thay thế) | Flink; Spark Streaming | Kafka Streams là thư viện chạy ngay trong ứng dụng Java, không cần cụm riêng; state store cục bộ và hỗ trợ exactly-once. Nếu sau này cần cửa sổ sự kiện phức tạp hoặc xử lý rất lớn thì chuyển sang Flink. |
| Kho hồ sơ & Alert | **PostgreSQL (JSONB)** | MongoDB | Khớp `SVC-03` của TV2; JSONB đủ linh hoạt cho hồ sơ 360, đồng thời có ràng buộc UNIQUE và giao dịch cho Alert (lớp chống trùng thứ ba). |
| Bộ nhớ đệm | **Redis** | Memcached | Có `SET NX` kèm TTL cho idempotency, có pub/sub để phát sự kiện giữa các instance WebSocket. |
| CDC | **Debezium (Kafka Connect)** | Truy vấn định kỳ bảng điểm | Bắt thay đổi từ log CSDL của `Grading System` ngay khi giảng viên lưu điểm, không thêm tải truy vấn. |
| Đẩy tới trình duyệt | **WebSocket** | Polling API | Không có chu kỳ chờ; cập nhật Dashboard tức thì (`FR-11`). |

---

## 4. Đường đi của một sự kiện

**Đường nóng (quyết định độ trễ):**

1. Nguồn gửi sự kiện: Webhook (LMS) tới API Gateway, hoặc Debezium bắt thay đổi bảng điểm (Grading).
2. `SVC-02` kiểm tra schema, kiểm tra `event_id` bằng Redis `SETNX`, rồi publish lên `evt.grade.v1` / `evt.lms.v1` với khóa `student_id` (`acks=all`).
3. `SVC-04` consume, so sánh `version` trong state store, đánh giá luật bằng bộ nhớ, tạo Alert và publish lên `alert.academic.v1`.
4. `SVC-05` consume `alert.academic.v1`, gom lô ≈ 1 giây rồi đẩy WebSocket lên Dashboard.

**Đường nguội (không nằm trong độ trễ cảnh báo):**

- `SVC-03` consume cùng topic để cập nhật hồ sơ 360 trong PostgreSQL.
- `SVC-04` ghi Alert vào Alerts & Audit Store bất đồng bộ.
- `SVC-05` gửi email nhắc sinh viên (giới hạn 1 thư/giờ/sinh viên, NFR-07).

Cảnh báo **không phải chờ** ghi CSDL hay gửi email; hai việc đó chạy song song và lỗi ở đó không chặn Alert.

---

## 5. Cơ chế kỹ thuật giúp Cảnh báo nhanh đạt độ trễ thấp

Ngân sách độ trễ **kế thừa từ `ADR-01` (≈ 3 giây)**; cột cuối cho biết cơ chế nào bảo vệ từng chặng. Đây là ước tính thiết kế, sẽ được kiểm chứng ở mức mô phỏng bằng Mock API.

| Chặng | Ngân sách (`ADR-01`) | Cơ chế giữ cho chặng nhanh |
|:---|:---:|:---|
| Nguồn → Gateway nhận | ≈ 0,5 s | **M1** Webhook / CDC đẩy chủ động, không có chu kỳ quét |
| Validate schema + idempotency | ≈ 0,2 s | **M2** `SETNX` trên Redis là thao tác O(1) trong bộ nhớ; Schema Registry cache cục bộ |
| Publish Kafka + consume | ≈ 0,6 s | **M3** Producer `linger.ms = 5`, nén `lz4`; consumer lấy dữ liệu liên tục; **M4** khóa `student_id` chia 12 phân vùng để xử lý song song |
| Đánh giá luật + tạo Alert | ≈ 0,4 s | **M5** Luật chạy trên state store trong bộ nhớ, bảng luật nạp sẵn, không truy vấn CSDL; **M6** Alert phát lên Kafka trước, ghi CSDL sau |
| Đẩy tới Portal | ≈ 1,0 s | **M7** WebSocket đẩy tức thì, gom lô ≈ 1 s để tránh bão cảnh báo; **M8** pub/sub Redis chuyển tin giữa các instance Portal |

### 5.1 Mô tả các cơ chế

| Mã | Cơ chế | Chi tiết cấu hình đề xuất | Đánh đổi |
|:---:|:---|:---|:---|
| **M1** | Event-driven đầu vào | Webhook từ LMS; Debezium đọc log CSDL điểm | Phụ thuộc nguồn hỗ trợ Webhook / CDC; nếu không thì cần adapter polling chu kỳ ngắn (đã nêu ở `ADR-01`) |
| **M2** | Lọc trùng nhanh | `SET idem:{event_id} NX EX 604800` (7 ngày) | Tốn bộ nhớ Redis; nếu Redis lỗi thì bỏ qua lớp này (xem mục 6) |
| **M3** | Tinh chỉnh Kafka | `acks=all`, `enable.idempotence=true`, `linger.ms=5`, `compression.type=lz4` | `acks=all` chậm hơn vài ms nhưng bảo đảm không mất sự kiện đã ack (NFR-08) |
| **M4** | Phân vùng theo sinh viên | 12 phân vùng, khóa `student_id` | Đẩy 5.000 điểm của một sinh viên vào một phân vùng sẽ tuần tự, nhưng tình huống đó hiếm |
| **M5** | Luật trong bộ nhớ | Kafka Streams, state store (RocksDB, phần nóng ở RAM) lưu `version` đã áp dụng theo `(student_id, course_id, exam_type)` và Alert đang `ACTIVE` theo `student_id`; các chỉ số tổng hợp (CPA, số ngày không hoạt động LMS) do `SVC-03` ghi vào Redis và engine đọc bằng một lệnh O(1) trong bộ nhớ, không truy vấn CSDL | Mất state khi instance chết; khôi phục từ changelog topic và `num.standby.replicas=1` |
| **M6** | Ghi CSDL bất đồng bộ | Alert vào `alert.academic.v1` trước; sink ghi vào Alerts & Audit Store | CSDL có thể chậm hơn Portal vài giây; chấp nhận vì Kafka là nguồn sự thật tạm thời |
| **M7** | Đẩy WebSocket gom lô | Gộp các Alert trong ≈ 1 s thành một lượt cập nhật | Thêm tối đa ≈ 1 s độ trễ hiển thị (đã nằm trong ngân sách) |
| **M8** | Nhiều instance Portal | Sticky session + pub/sub Redis chuyển tin giữa các instance | Thêm một thành phần phụ thuộc Redis |
| **M9** | Exactly-once trong engine | `processing.guarantee=exactly_once_v2` (chu kỳ commit mặc định 100 ms) | Tốn thêm chút độ trễ nhưng tránh sinh Alert đôi khi engine khởi động lại |
| **M10** | Quan sát từng chặng (Mock API có endpoint `GET /api/v1/metrics`, kịch bản `TC-14`) | Mỗi bản tin mang `timestamp`, `ingest_at`, `alert_at`; Prometheus ghi p50 / p95 / p99 | Cần kỷ luật đồng bộ đồng hồ (NTP) giữa các node |

---

## 6. Chống trùng và độ bền: ba lớp phòng thủ

| Lớp | Nơi thực hiện | Cơ chế | Bắt được lỗi gì | Khi lớp này hỏng |
|:---:|:---|:---|:---|:---|
| **L1** | `SVC-02` + Redis | `SETNX event_id` | Gửi lại cùng `event_id` (NFR-04) | Bỏ qua L1 và để L2, L3 xử lý (fail-open), chấp nhận tải xử lý cao hơn |
| **L2** | `SVC-04` (state store) | So sánh `version` theo `(student_id, course_id, exam_type)` | Bản tin cũ đến muộn, `event_id` mới nhưng `version` cũ (NFR-05) | Khôi phục state từ changelog topic |
| **L3** | PostgreSQL | `UNIQUE(event_id, alert_key)` và chỉ mục duy nhất một phần `(alert_key) WHERE status = 'ACTIVE'`, với `alert_key = student_id` (mỗi sinh viên một Alert `ACTIVE`) | Alert trùng do engine khởi động lại hoặc ghi đôi (NFR-04, NFR-07) | Ghi lại và đối soát |

---

## 7. Xử lý sự cố hạ tầng

| Sự cố | Tác động | Cách hạ tầng xử lý | NFR |
|:---|:---|:---|:---:|
| 1 Kafka broker chết | Không mất dữ liệu | RF = 3 và `min.insync.replicas = 2`; leader mới được bầu | NFR-03, 08 |
| 1 Stream Processing instance chết | Cảnh báo chậm trong lúc cân bằng lại | Phân vùng chuyển sang instance còn lại; standby replica giữ state nên không phải dựng lại từ đầu | NFR-03 |
| Cả `SVC-04` ngừng | Alert tạm dừng, sự kiện **không mất** | `SVC-02` vẫn nhận và lưu trong Kafka; xử lý bù khi chạy lại, hiển thị đúng `latency_seconds` thực tế | NFR-03, 08 |
| Redis chết | Mất lớp lọc trùng nhanh và không đọc được chỉ số hiện tại | Fail-open: vẫn publish, L2 và L3 chặn trùng; luật chỉ dựa vào dữ liệu trong chính sự kiện (ví dụ điểm < 3.0) vẫn chạy, luật cần chỉ số tổng hợp (ví dụ > 14 ngày không tương tác LMS) tạm hoãn đến khi Redis hồi phục; Portal chuyển sang 1 instance không dùng pub/sub | NFR-03, 04 |
| PostgreSQL chậm hoặc chết | Không ghi được hồ sơ / lịch sử | Cảnh báo vẫn phát (đường nóng không phụ thuộc CSDL); phần ghi chờ trong Kafka rồi bù lại | NFR-03 |
| `LMS` / `Grading` mất kết nối | Không có sự kiện mới | Giám sát độ im lặng của nguồn (không có sự kiện quá ngưỡng) để báo vận hành; quét bù theo lô | `RSK-03` |
| Đợt nhập điểm 5.000 sự kiện | Độ trễ tăng tạm thời | Kafka đệm; 12 phân vùng xử lý song song; gom lô Alert ở Portal; Alertmanager báo khi lag > 10 s | NFR-02, 07 |

---

## 8. Triển khai và kích thước sơ bộ

| Môi trường | Cách triển khai | Mục đích |
|:---|:---|:---|
| Demo / báo cáo | **Docker Compose** một máy: 1 Kafka (KRaft), 1 Redis, 1 PostgreSQL, 1 instance mỗi service; chạy thay thế bằng Mock API ở Hạng mục 4 | Cho thấy luồng và logic; không đại diện hiệu năng thật |
| Vận hành đề xuất | Cụm tối thiểu: 3 broker Kafka, 2 instance mỗi service ứng dụng, Redis có replica + Sentinel, PostgreSQL primary + replica | Đáp ứng NFR-03 |

**Kích thước sơ bộ (giả định, cần đo lại):**

- Thông lượng đỉnh 500 sự kiện/giây × ≈ 1 KB ≈ 0,5 MB/giây: rất thấp so với năng lực của Kafka; điểm nghẽn thực tế là xử lý từng sự kiện và số phân vùng, không phải băng thông. Mỗi phân vùng ≈ 42 sự kiện/giây khi cao điểm.
- Khóa idempotency: giả định 50 sự kiện LMS/sinh viên/ngày × 20.000 sinh viên × 7 ngày ≈ 7 triệu khóa × ≈ 100 byte ≈ **0,7 GB** → cấp Redis ≈ 2 GB.

**Gắn với Roadmap của TV1** (`../01_tv1_governance_togaf/02_gap_roadmap.md`, mục 3):

| Phase | Gói công việc | Hạ tầng được dựng |
|:---:|:---:|:---|
| **Phase 1** (Batch Student 360) | `WP-01`, `WP-02` | Batch Node (`SVC-01`), Student 360 Node và Database Node PostgreSQL (`SVC-03`), Portal Node bản đầu (`SVC-05`) |
| **Phase 2** (Stream Cảnh báo nhanh, `REQ-02`, `REQ-03`) | `WP-03` | API Gateway Node, Connect Node, Cache Node (Redis), Message Broker Cluster (Kafka): `SVC-02` |
| | `WP-04` | Stream Node ×2 (Kafka Streams): `SVC-04`; Alerts & Audit Store |
| | `WP-05` | Portal Node: WebSocket, gom lô cảnh báo, SMTP: `SVC-05` |
| **Phase 3** (Việc làm, đối soát, tối ưu) | `WP-06`, `WP-07` | Mở rộng Batch Node cho `EXT-02`; Monitoring Node; kiểm thử tải 5.000 điểm (TC-05) |

---

## 9. Truy vết NFR → hạ tầng

| NFR | Thành phần hạ tầng bảo đảm | Cơ chế |
|:---:|:---|:---|
| NFR-01 Độ trễ | Kafka, Stream Processing Node, Portal Node | M1..M8 |
| NFR-02 Thông lượng | Kafka (12 phân vùng), Stream Processing ×2 | M3, M4 |
| NFR-03 Sẵn sàng | RF = 3, instance ×2, Redis Sentinel, PostgreSQL replica | Mục 7 |
| NFR-04 Idempotency | Redis, state store, PostgreSQL UNIQUE | L1, L2, L3 |
| NFR-05 Thứ tự theo version | Khóa `student_id`, state store | M4, M5, L2 |
| NFR-06 Thu hồi khi sửa điểm | Stream Processing Node, Alerts & Audit Store, `alert.academic.v1` compacted | M5, M6 |
| NFR-07 Chống bão cảnh báo | Chỉ mục duy nhất một phần, gom lô WebSocket | L3, M7 |
| NFR-08 Độ bền | Kafka `acks=all`, DLQ, retention 7 ngày | M3, mục 7 |
| NFR-09 Quan sát | Monitoring Node | M10 |

### 9.1 Truy vết REQ → hạ tầng

| Yêu cầu | Node hạ tầng chính | Core Service | Gói công việc (TV1) |
|:---:|:---|:---:|:---:|
| `REQ-01` | Batch Node, Student 360 Node ×2, Database Node (PostgreSQL), Portal Node ×2 | `SVC-01`, `SVC-02`, `SVC-03`, `SVC-05` | `WP-01`, `WP-02`, `WP-06` |
| `REQ-02` | API Gateway Node, Connect Node, Cache Node, Message Broker Cluster, Stream Node ×2, Portal Node ×2 | `SVC-02`, `SVC-04`, `SVC-05` | `WP-03`, `WP-04`, `WP-05`, `WP-07` |
| `REQ-03` | Cache Node (idempotency), Message Broker Cluster (DLQ), Stream Node ×2 (state store `version`), Database Node (Alerts & Audit Store) | `SVC-02`, `SVC-03`, `SVC-04`, `SVC-05` | `WP-03`, `WP-04` |

Rủi ro tương ứng (khớp TV1): `REQ-01` ↔ `RSK-01`, `RSK-04`, `RSK-07`; `REQ-02` ↔ `RSK-02`, `RSK-03`, `RSK-06`; `REQ-03` ↔ `RSK-01`, `RSK-05`.

---

## 10. Liên kết

- NFR và BPMN 2: `01_nfr_bpmn_exception.md`.
- Sơ đồ C4 và bảng công nghệ của TV2: `../02_tv2_core_student360/diagrams/c4_container.png`, `../02_tv2_core_student360/02_archimate_c4_schema.md`.
- Hạng mục kế tiếp: `03_adr_02_rule_engine.md` (ADR 02: Cronjob polling và In-memory Stream Rule Engine) sẽ dùng các cơ chế M5, M6 làm cơ sở so sánh.