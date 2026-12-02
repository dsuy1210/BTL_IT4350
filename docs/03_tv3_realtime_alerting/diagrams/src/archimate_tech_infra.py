"""ArchiMate - Tang Technology (ha tang trien khai) anh xa len 5 Core Services. Chay: python archimate_tech_infra.py"""
from svgkit import Svg

W, H = 1900, 1100
s = Svg(W, H)
TEC, TEC_S = "#C9E7B7", "#5C9E3D"
SYS, ART = "#E3F4D7", "#EFF9E6"
APP, APP_S = "#B5FFFF", "#008C8C"
EXTF, EXTS = "#E5E7EB", "#6B7280"

s.defs.append('<marker id="fl" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto">'
              '<path d="M0,0 L10,5 L0,10 z" fill="#111"/></marker>'
              '<marker id="real" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="12" markerHeight="12" orient="auto">'
              '<path d="M1,1 L11,6 L1,11 z" fill="#fff" stroke="#111" stroke-width="1.4"/></marker>')

s.text(30, 24, "ArchiMate — Tầng Technology: hạ tầng triển khai Cảnh báo nhanh (Biến thể B) ánh xạ lên 5 Core Services",
       size=20, weight="700", anchor="start")
s.text(30, 50, "Truy vết: REQ-02 (SLA < 30 giây), REQ-03 (idempotency, thu hồi) · NFR-01..09 · Công nghệ khớp bảng ánh xạ C4 của TV2 · Giả định ADR 02 chọn In-memory Stream Rule Engine",
       size=13, fill="#4b5563", anchor="start")

# ---- bands
s.rect(20, 66, W - 40, 110, fill="#F3F4F6", stroke=EXTS, sw=1.2, rx=8, dash="8 5")
s.text(36, 82, "HỆ THỐNG NGOÀI (EXT)", size=13, weight="700", fill="#4b5563", anchor="start")
s.rect(20, 190, W - 40, 900, fill="#F4FBEE", stroke=TEC_S, sw=1.5, rx=8, dash="8 5")
s.text(36, 206, "TECHNOLOGY LAYER", size=13, weight="700", fill="#2f6b14", anchor="start")


def node(x, y, w, h, title, lw=None):
    d = 8
    s.add(f'<polygon points="{x},{y + d} {x + d},{y} {x + w},{y} {x + w - d},{y + d}" fill="#E1F2D2" stroke="{TEC_S}" stroke-width="1.5"/>')
    s.add(f'<polygon points="{x + w - d},{y + d} {x + w},{y} {x + w},{y + h - d} {x + w - d},{y + h}" fill="#B7D9A0" stroke="{TEC_S}" stroke-width="1.5"/>')
    s.rect(x, y + d, w - d, h - d, fill=TEC, stroke=TEC_S, sw=1.5)
    s.text(x + (w - d) / 2, y + d + 16, title, size=12.5, weight="700", max_chars=lw or int(w / 7.2), fill="#1f4d0c")


def sysw(x, y, w, h, txt):
    s.rect(x, y, w, h, fill=SYS, stroke=TEC_S, sw=1.3, rx=8)
    s.add(f'<circle cx="{x + 13}" cy="{y + 12}" r="6" fill="none" stroke="#3f7a22" stroke-width="1.2"/>')
    s.text(x + w / 2 + 8, y + h / 2, txt, size=11, max_chars=int((w - 30) / 6.0))


def artifact(x, y, w, h, txt):
    s.add(f'<polygon points="{x},{y} {x + w - 12},{y} {x + w},{y + 12} {x + w},{y + h} {x},{y + h}" fill="{ART}" stroke="{TEC_S}" stroke-width="1.3"/>')
    s.add(f'<polyline points="{x + w - 12},{y} {x + w - 12},{y + 12} {x + w},{y + 12}" fill="none" stroke="{TEC_S}" stroke-width="1.1"/>')
    s.text(x + w / 2 - 4, y + h / 2 + 4, txt, size=10.5, max_chars=int((w - 18) / 5.8))


def appc(x, y, w, h, txt):
    s.rect(x, y, w, h, fill=APP, stroke=APP_S, sw=1.4)
    s.rect(x - 6, y + 8, 12, 5, fill=APP, stroke=APP_S, sw=1)
    s.rect(x - 6, y + 17, 12, 5, fill=APP, stroke=APP_S, sw=1)
    s.text(x + w / 2, y + h / 2, txt, size=10.5, weight="600", max_chars=int((w - 14) / 5.9))


def tsvc(x, y, w, h, txt):
    s.rect(x, y, w, h, fill=TEC, stroke=TEC_S, sw=1.4, rx=h / 2)
    s.text(x + w / 2, y + h / 2, txt, size=11, weight="600", max_chars=int((w - 24) / 6.0), fill="#1f4d0c")


def ext(x, y, w, h, txt):
    s.rect(x, y, w, h, fill=EXTF, stroke=EXTS, sw=1.4, rx=4)
    s.text(x + w / 2, y + h / 2, txt, size=12, weight="600", max_chars=int(w / 7))


def real(x1, y1, x2, y2):
    s.line([(x1, y1), (x2, y2)], dash="5 3", marker="real")


def arrow(pts, label=None, lpos=None, anchor="middle"):
    s.line(pts, marker="fl")
    if label:
        s.text(lpos[0], lpos[1], label, size=10.5, weight="600", fill="#0f172a", anchor=anchor)


def deploy(x, y, art, comp, aw=150, cw=150, h=60):
    """artifact (trai) --realization--> application component (phai)"""
    artifact(x, y, aw, h, art)
    ax = x + aw + 34
    appc(ax, y, cw, h, comp)
    real(x + aw, y + h / 2, ax, y + h / 2)


# ---------------- external systems
ext(110, 100, 240, 56, "LMS System (EXT-03)")
ext(490, 100, 240, 56, "Grading System (EXT-04)")
ext(1530, 100, 150, 56, "Admission System (EXT-01)")
ext(1700, 100, 150, 56, "Career & Alumni System (EXT-02)")

# ---------------- top row
node(50, 230, 360, 200, "API Gateway Node (DMZ)")
sysw(65, 272, 330, 34, "API Gateway (Kong / NGINX): TLS, xác thực, giới hạn tốc độ")
sysw(65, 312, 330, 34, "Schema Registry: kiểm tra schema bản tin")
deploy(65, 360, "stream-ingestion-gw.jar", "SVC-02 Stream Ingestion Gateway", aw=150, cw=146)

node(450, 230, 320, 200, "Connect Node (CDC)")
sysw(465, 272, 290, 34, "Kafka Connect + Debezium")
sysw(465, 312, 290, 34, "Connector: Grading DB → evt.grade.v1")
deploy(465, 360, "cdc-connector (cấu hình)", "SVC-02 (bộ chuyển đổi CDC)", aw=125, cw=120)

node(1520, 230, 330, 200, "Batch Node")
sysw(1535, 272, 300, 34, "Apache Airflow + Python ETL")
sysw(1535, 312, 300, 34, "Staging & Raw Store (MinIO / PostgreSQL)")
deploy(1535, 360, "batch-etl-dags", "SVC-01 Batch Ingestion Service", aw=125, cw=135)

# external -> top nodes
arrow([(230, 156), (230, 238)], "HTTPS Webhook", (240, 184), anchor="start")
arrow([(610, 156), (610, 238)], "CDC (đọc log CSDL)", (620, 184), anchor="start")
arrow([(1605, 156), (1605, 238)], "SFTP / JDBC / REST (lô)", (1500, 206), anchor="end")
arrow([(1775, 156), (1775, 238)])

# ---------------- row 2: Redis + Kafka
node(50, 470, 360, 170, "Cache Node: Redis (Primary + Replica + Sentinel)", lw=44)
sysw(65, 512, 330, 34, "Redis 7 (in-memory)")
tsvc(65, 552, 330, 30, "Idempotency & Cache Service")
s.text(230, 610, "SETNX idem:{event_id}, TTL 7 ngày · cache hồ sơ nóng · pub/sub cho WebSocket", size=10.5, fill="#374151", max_chars=52)

node(430, 470, 1060, 170, "Message Broker Cluster: Apache Kafka (3 broker, KRaft, RF = 3, min.insync.replicas = 2, acks = all)", lw=110)
for i in range(3):
    sysw(445 + i * 170, 512, 155, 34, f"Kafka Broker {i + 1}")
tsvc(965, 512, 510, 34, "Messaging Service: log phân vùng theo student_id, giữ thứ tự, retention 7 ngày", )
topics = ["evt.grade.v1 (12 phân vùng, khóa student_id)", "evt.lms.v1 (12 phân vùng, khóa student_id)",
          "alert.academic.v1 (compacted, khóa alert_id)", "evt.dlq.v1 (bản tin lỗi, kèm lý do)"]
for i, t in enumerate(topics):
    artifact(445 + i * 250, 566, 238, 56, t)

# top -> kafka
arrow([(380, 430), (380, 452), (470, 452), (470, 470)], "publish", (352, 447), anchor="end")
arrow([(610, 430), (610, 470)], "publish CDC", (620, 452), anchor="start")
arrow([(230, 430), (230, 470)], "SETNX", (240, 452), anchor="start")
s.line([(230, 470), (230, 430)], marker="fl")

# ---------------- row 3
node(50, 680, 360, 200, "Monitoring Node")
sysw(65, 722, 330, 34, "Prometheus + Grafana (độ trễ từng chặng, lag)")
sysw(65, 762, 330, 34, "Alertmanager: p99 > 20 s hoặc lag > 10 s")
s.text(230, 836, "Phục vụ NFR-09: đo độ trễ, số trùng bị chặn, số bản tin DLQ, số Alert theo trạng thái", size=10.5, fill="#374151", max_chars=50)

node(430, 680, 380, 200, "Stream Processing Node ×2 (JVM)")
sysw(445, 722, 350, 34, "Kafka Streams: state store in-memory (RocksDB)")
sysw(445, 762, 350, 34, "Bảng luật BR-01..BR-04 nạp nóng, không đọc DB")
deploy(445, 808, "alerting-engine.jar", "SVC-04 Fast Alerting Engine", aw=160, cw=140, h=56)

node(850, 680, 300, 200, "Portal Node ×2 (Node.js)")
sysw(865, 722, 270, 34, "Node.js REST + WebSocket")
sysw(865, 762, 270, 34, "Web SPA + SMTP client (email sinh viên)")
deploy(865, 808, "portal-api, web-spa", "SVC-05 Portal & Notification", aw=105, cw=100, h=56)

node(1190, 680, 300, 200, "Student 360 App Node ×2 (Spring Boot)")
sysw(1205, 722, 270, 34, "Spring Boot REST API")
sysw(1205, 762, 270, 34, "Hợp nhất 4 nguồn theo student_id")
deploy(1205, 808, "student360- service.jar", "SVC-03 Student 360 Profile", aw=126, cw=104, h=56)

# kafka <-> row 3
arrow([(560, 640), (560, 680)], "consume", (550, 662), anchor="end")
arrow([(690, 680), (690, 640)], "alert mới", (700, 662), anchor="start")
arrow([(1000, 640), (1000, 680)], "consume → WebSocket", (1010, 662), anchor="start")
arrow([(1340, 640), (1340, 680)], "consume → cập nhật hồ sơ", (1350, 662), anchor="start")
# batch -> S360
arrow([(1685, 430), (1685, 790), (1490, 790)], "REST upsert", (1695, 600), anchor="start")

# ---------------- row 4: PostgreSQL
node(430, 920, 1060, 150, "Database Node: PostgreSQL (Primary + Streaming Replica)", lw=90)
artifact(445, 962, 320, 58, "Student 360 Master DB (JSONB, lịch sử version)")
artifact(785, 962, 320, 58, "Alerts & Audit Store (Alert, lịch sử thu hồi / hạ mức)")
artifact(1125, 962, 345, 58, "Ràng buộc UNIQUE(event_id, alert_key): chống trùng lớp thứ hai")
s.text(960, 1048, "Ghi Alert bất đồng bộ, không nằm trên đường nóng của cảnh báo", size=10.5, fill="#374151")
arrow([(620, 880), (620, 920)], "ghi Alert (async)", (630, 902), anchor="start")
arrow([(1000, 920), (1000, 880)], "đọc danh sách Alert", (1010, 902), anchor="start")
arrow([(1340, 880), (1340, 920)], "SQL", (1350, 902), anchor="start")

# ---------------- legend
s.rect(50, 920, 360, 150, fill="#FFFFFF", stroke="#9CA3AF", sw=1, rx=6)
s.text(64, 938, "Chú giải", size=12, weight="700", anchor="start")
node(64, 950, 44, 30, "")
s.text(120, 968, "Node", size=11, anchor="start")
sysw(200, 952, 56, 26, "")
s.text(266, 966, "System Software", size=11, anchor="start")
artifact(64, 992, 44, 26, "")
s.text(120, 1005, "Artifact", size=11, anchor="start")
appc(206, 992, 50, 26, "")
s.text(266, 1005, "Application Component", size=11, anchor="start")
real(64, 1046, 108, 1046)
s.text(120, 1046, "Realization", size=11, anchor="start")
arrow([(200, 1046), (256, 1046)])
s.text(266, 1046, "Luồng dữ liệu", size=11, anchor="start")

s.save("../archimate_tech_infra.svg")
print("ok")
