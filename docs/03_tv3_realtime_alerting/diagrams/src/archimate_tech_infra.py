"""ArchiMate - Tang Application + Technology: ha tang trien khai, anh xa len 5 Core Services.
Chay: python archimate_tech_infra.py   (roi: python render_png.py ../archimate_tech_infra.svg)"""
from svgkit import Svg

W, H = 1900, 1260
s = Svg(W, H)
TEC, TEC_S = "#C9E7B7", "#5C9E3D"
SYS, ART = "#E3F4D7", "#EFF9E6"
APP, APP_S = "#B5FFFF", "#008C8C"
EXTF, EXTS = "#E5E7EB", "#6B7280"
ORG = "#C2410C"

s.defs.append('<marker id="fl" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto">'
              '<path d="M0,0 L10,5 L0,10 z" fill="#111"/></marker>'
              '<marker id="flo" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto">'
              f'<path d="M0,0 L10,5 L0,10 z" fill="{ORG}"/></marker>'
              '<marker id="real" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="12" markerHeight="12" orient="auto">'
              '<path d="M1,1 L11,6 L1,11 z" fill="#fff" stroke="#111" stroke-width="1.4"/></marker>'
              '<marker id="fls" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto-start-reverse">'
              '<path d="M0,0 L10,5 L0,10 z" fill="#111"/></marker>')

s.text(30, 24, "ArchiMate — Tầng Application & Technology: hạ tầng triển khai Cảnh báo nhanh (Biến thể B) ánh xạ lên 5 Core Services",
       size=20, weight="700", anchor="start")
s.text(30, 50, "Truy vết: REQ-02 (SLA < 30 giây), REQ-03 (idempotency, thu hồi) · NFR-01..09 · Công nghệ khớp bảng ánh xạ C4 của TV2 · Giả định ADR 02 chọn In-memory Stream Rule Engine",
       size=13, fill="#4b5563", anchor="start")


def node(x, y, w, h, title):
    d = 8
    s.add(f'<polygon points="{x},{y + d} {x + d},{y} {x + w},{y} {x + w - d},{y + d}" fill="#E1F2D2" stroke="{TEC_S}" stroke-width="1.5"/>')
    s.add(f'<polygon points="{x + w - d},{y + d} {x + w},{y} {x + w},{y + h - d} {x + w - d},{y + h}" fill="#B7D9A0" stroke="{TEC_S}" stroke-width="1.5"/>')
    s.rect(x, y + d, w - d, h - d, fill=TEC, stroke=TEC_S, sw=1.5)
    if title:
        s.text(x + 14, y + d + 14, title, size=12.5, weight="700", anchor="start", fill="#1f4d0c")


def sysw(x, y, w, h, txt):
    s.rect(x, y, w, h, fill=SYS, stroke=TEC_S, sw=1.3, rx=8)
    s.add(f'<circle cx="{x + 12}" cy="{y + 11}" r="5.5" fill="none" stroke="#3f7a22" stroke-width="1.2"/>')
    if txt:
        s.text(x + w / 2 + 7, y + h / 2, txt, size=10.5, max_chars=int((w - 28) / 5.7))


def artifact(x, y, w, h, txt):
    s.add(f'<polygon points="{x},{y} {x + w - 12},{y} {x + w},{y + 12} {x + w},{y + h} {x},{y + h}" fill="{ART}" stroke="{TEC_S}" stroke-width="1.3"/>')
    s.add(f'<polyline points="{x + w - 12},{y} {x + w - 12},{y + 12} {x + w},{y + 12}" fill="none" stroke="{TEC_S}" stroke-width="1.1"/>')
    if txt:
        s.text(x + w / 2 - 4, y + h / 2 + 4, txt, size=10.5, max_chars=int((w - 18) / 5.7))


def appc(x, y, w, h, txt):
    s.rect(x, y, w, h, fill=APP, stroke=APP_S, sw=1.4)
    s.rect(x - 6, y + 8, 12, 5, fill=APP, stroke=APP_S, sw=1)
    s.rect(x - 6, y + 17, 12, 5, fill=APP, stroke=APP_S, sw=1)
    if txt:
        s.text(x + w / 2, y + h / 2, txt, size=11, weight="600", max_chars=int((w - 16) / 6.1))


def tsvc(x, y, w, h, txt):
    s.rect(x, y, w, h, fill=TEC, stroke=TEC_S, sw=1.4, rx=h / 2)
    if txt:
        s.text(x + w / 2, y + h / 2, txt, size=11, weight="600", max_chars=int((w - 24) / 6.0), fill="#1f4d0c")


def ext(x, y, w, h, txt):
    """He thong ngoai ve la Application Component (ArchiMate), ghi chu ngoai pham vi."""
    s.rect(x, y, w, h, fill=APP, stroke=APP_S, sw=1.4)
    s.rect(x - 6, y + 8, 12, 5, fill=APP, stroke=APP_S, sw=1)
    s.rect(x - 6, y + 17, 12, 5, fill=APP, stroke=APP_S, sw=1)
    s.text(x + w / 2, y + 19, txt, size=11.5, weight="600", max_chars=int((w - 14) / 6.4))
    s.text(x + w / 2, y + h - 9, "Application Component (ngoài)", size=9, fill="#006b6b", anchor="middle")


def note(x, y, w, h, txt, size=10.5, mc=None):
    s.rect(x, y, w, h, fill="#FFFFFF", stroke="#6B7280", sw=1.2, rx=4, dash="5 3")
    if txt:
        s.text(x + w / 2, y + h / 2, txt, size=size, max_chars=mc or int((w - 16) / 5.6), fill="#374151")


def real(x1, y1, x2, y2):
    s.line([(x1, y1), (x2, y2)], dash="5 3", marker="real")


def flow(pts, label=None, lpos=None, anchor="middle", color=None, both=False):
    s.line(pts, stroke=color or "#333", dash="6 3", marker="flo" if color else "fl", mstart="fls" if both else None)
    if label:
        s.text(lpos[0], lpos[1], label, size=10.5, weight="600", fill=color or "#0f172a", anchor=anchor)


def tnode(x, y, title, sys1, art, sys2, sys3=None, w=270, h=186):
    """Node co Artifact o goc tren-phai (de duong Realization di thang len tang Application)."""
    node(x, y, w, h, title)
    sysw(x + 15, y + 34, 112, 52, sys1)
    artifact(x + 135, y + 34, 120, 52, art)
    sysw(x + 15, y + 96, w - 30, 34, sys2)
    if sys3:
        sysw(x + 15, y + 138, w - 30, 34, sys3)
    return x + 195   # hoanh do cua duong Realization


# ---------------- bands
s.rect(20, 66, 1860, 100, fill="#F3F4F6", stroke=EXTS, sw=1.2, rx=8, dash="8 5")
s.text(36, 82, "HỆ THỐNG NGOÀI (Application Component ngoài phạm vi Data Hub)", size=13, weight="700", fill="#4b5563", anchor="start")
s.rect(20, 180, 1860, 120, fill="#EAFFFF", stroke=APP_S, sw=1.5, rx=8, dash="8 5")
s.text(1862, 196, "APPLICATION LAYER", size=13, weight="700", fill="#006b6b", anchor="end")
s.rect(20, 315, 1860, 925, fill="#F4FBEE", stroke=TEC_S, sw=1.5, rx=8, dash="8 5")
s.text(1862, 331, "TECHNOLOGY LAYER", size=13, weight="700", fill="#2f6b14", anchor="end")

# ---------------- external systems
ext(40, 96, 220, 52, "LMS System (EXT-03)")
ext(520, 96, 240, 52, "Grading System (EXT-04)")
ext(1480, 96, 170, 52, "Admission System (EXT-01)")
ext(1665, 96, 200, 52, "Career & Alumni System (EXT-02)")
ext(880, 96, 150, 52, "Email Server (SMTP)")
ext(1045, 96, 160, 52, "SSO / Identity Provider")

# ---------------- Row B: cac node ung dung (y = 360)
Y = 360
group_x = 26
s.rect(26, 334, 298, 224, fill="none", stroke="#7C3AED", sw=1.4, rx=6, dash="12 5")
s.text(36, 346, "Nhóm: vùng DMZ", size=11, weight="700", fill="#6D28D9", anchor="start")
gw = tnode(40, Y, "API Gateway Node", "Kong / NGINX: TLS, xác thực", "stream-ingestion-gw.jar",
           "Schema Registry: kiểm tra schema", "Giới hạn tốc độ, định tuyến Webhook")
cn = tnode(350, Y, "Connect Node (CDC)", "Kafka Connect + Debezium", "cdc-connector (cấu hình)",
           "Connector: Grading DB → evt.grade.v1", "Offset lưu trong Kafka, khôi phục sau lỗi")
st = tnode(660, Y, "Stream Node ×2 (JVM)", "Kafka Streams", "alerting-engine.jar",
           "State store in-memory (RocksDB): version, Alert ACTIVE", "Bảng luật BR-01..04 nạp nóng, không đọc DB")
po = tnode(970, Y, "Portal Node ×2", "Node.js REST + WebSocket", "portal-api, web-spa",
           "Web SPA: Dashboard cố vấn", "SMTP client: email sinh viên")
s3 = tnode(1280, Y, "Student 360 Node ×2", "Spring Boot REST API", "student360-service.jar",
           "Hợp nhất 4 nguồn theo student_id", "Ghi chỉ số hiện tại vào Redis")
ba = tnode(1590, Y, "Batch Node", "Airflow + Python ETL", "batch-etl-dags",
           "Staging & Raw Store (MinIO / PostgreSQL)", "Nạp lô từ Admission, Career")

# ---------------- Application layer + Realization
AY, AH = 215, 60
appc(170, AY, 440, AH, "SVC-02 Stream Ingestion Gateway")
appc(765, AY, 180, AH, "SVC-04 Fast Alerting Engine")
appc(1075, AY, 180, AH, "SVC-05 Academic Portal & Notification Service")
appc(1385, AY, 180, AH, "SVC-03 Student 360 Profile Service")
appc(1695, AY, 180, AH, "SVC-01 Batch Ingestion Service")
for cx in (gw, cn, st, po, s3, ba):
    real(cx, Y + 34, cx, AY + AH)

# ---------------- luong tu he thong ngoai
flow([(150, 148), (150, Y)], "HTTPS Webhook", (160, 160), anchor="start")
flow([(640, 148), (640, 440), (620, 440)], "CDC (đọc log CSDL)", (650, 160), anchor="start")
flow([(1610, 148), (1610, Y)], "SFTP / JDBC / REST (lô)", (1596, 160), anchor="end")
flow([(1675, 148), (1675, Y)])
flow([(1590, 500), (1550, 500)], "REST", (1570, 490))
flow([(1240, 500), (1280, 500)], "REST", (1260, 490))

flow([(990, Y), (990, 148)], "SMTP", (998, 196), anchor="start")
flow([(1050, 148), (1050, Y)], "OIDC (xác thực, RBAC)", (1058, 196), anchor="start")

# ---------------- Row C: Redis + Kafka
node(40, 620, 270, 170, "Cache Node: Redis")
sysw(55, 654, 240, 34, "Redis 7 (Primary + Replica + Sentinel)")
tsvc(55, 696, 240, 28, "Idempotency & Cache Service")
s.text(175, 750, "SETNX idem:{event_id}, TTL 7 ngày · chỉ số hiện tại (CPA, ngày không hoạt động LMS) · pub/sub WebSocket", size=10, fill="#374151", max_chars=44)

node(350, 620, 980, 170, "Message Broker Cluster: Apache Kafka (3 broker, KRaft, RF = 3, min.insync.replicas = 2, acks = all)")
for i in range(3):
    sysw(365 + i * 165, 656, 150, 34, f"Kafka Broker {i + 1}")
tsvc(860, 656, 455, 34, "Messaging Service: log phân vùng theo student_id, giữ thứ tự, retention 7 ngày")
topics = ["evt.grade.v1 (12 phân vùng, khóa student_id)", "evt.lms.v1 (12 phân vùng, khóa student_id)",
          "alert.academic.v1 (compacted, khóa alert_id)", "evt.dlq.v1 (bản tin lỗi, kèm lý do)"]
for i, t in enumerate(topics):
    artifact(365 + i * 240, 710, 230, 56, t)

# ---------------- Row B <-> Row C
flow([(110, 546), (110, 620)], "SETNX", (120, 590), anchor="start", both=True)   # một Flow hai chiều, không vẽ chồng
flow([(290, 546), (290, 590), (420, 590), (420, 620)], "publish", (300, 582), anchor="start")
flow([(480, 546), (480, 620)], "publish CDC", (490, 590), anchor="start")
flow([(760, 620), (760, 546)], "consume", (750, 604), anchor="end")
flow([(860, 546), (860, 620)], "alert mới", (870, 604), anchor="start")
flow([(1100, 620), (1100, 546)], "consume", (1110, 604), anchor="start")
flow([(1310, 620), (1310, 546)], "consume", (1300, 604), anchor="end")
# Redis dung chung (mau cam)
flow([(230, 620), (230, 574), (1020, 574), (1020, 546)], color=ORG)
flow([(1020, 574), (1380, 574), (1380, 546)], color=ORG)
flow([(700, 574), (700, 546)], color=ORG)
s.text(690, 566, "đọc chỉ số", size=10.5, weight="600", fill=ORG, anchor="end")
s.text(1395, 566, "Redis dùng chung: chỉ số hiện tại (SVC-03 ghi, SVC-04 đọc), pub/sub (SVC-05)", size=10.5, weight="600", fill=ORG, anchor="start")

# ---------------- Row D: PostgreSQL + Monitoring
node(350, 830, 1200, 170, "Database Node: PostgreSQL (Primary + Streaming Replica)")
artifact(365, 872, 330, 58, "Student 360 Master DB (JSONB, lịch sử version)")
artifact(710, 872, 330, 58, "Alerts & Audit Store (Alert, lịch sử thu hồi / hạ mức)")
note(1055, 872, 480, 58, "Ghi chú: UNIQUE(event_id, alert_key) và chỉ mục duy nhất một phần (alert_key) WHERE status = 'ACTIVE' (lớp chống trùng thứ ba)")
s.text(950, 972, "Ghi Alert bất đồng bộ, không nằm trên đường nóng của cảnh báo", size=10.5, fill="#374151")
flow([(910, 546), (910, 590), (1345, 590), (1345, 830)], "ghi Alert (async)", (1355, 760), anchor="start")
flow([(1450, 546), (1450, 830)], "SQL", (1460, 700), anchor="start")

node(40, 830, 270, 170, "Monitoring Node")
sysw(55, 864, 240, 34, "Prometheus + Grafana")
sysw(55, 904, 240, 34, "Alertmanager: p99 > 20 s, lag > 10 s")
s.text(175, 970, "NFR-09: đo độ trễ từng chặng, số trùng bị chặn, DLQ, Alert theo trạng thái", size=10, fill="#374151", max_chars=44)

# ---------------- legend
LX, LY = 40, 1030
s.rect(LX, LY, 470, 195, fill="#FFFFFF", stroke="#9CA3AF", sw=1, rx=6)
s.text(LX + 14, LY + 16, "Chú giải", size=12, weight="700", anchor="start")
c1, c2 = LX + 14, LX + 244
rows = [LY + 44, LY + 76, LY + 108, LY + 140, LY + 172]
node(c1, rows[0] - 14, 44, 26, ""); s.text(c1 + 54, rows[0], "Node", size=11, anchor="start")
sysw(c2, rows[0] - 12, 44, 24, ""); s.text(c2 + 54, rows[0], "System Software", size=11, anchor="start")
artifact(c1, rows[1] - 12, 40, 24, ""); s.text(c1 + 54, rows[1], "Artifact", size=11, anchor="start")
appc(c2 + 6, rows[1] - 12, 40, 24, ""); s.text(c2 + 54, rows[1], "Application Component", size=11, anchor="start")
real(c1, rows[2], c1 + 44, rows[2]); s.text(c1 + 54, rows[2], "Realization", size=11, anchor="start")
flow([(c2, rows[2]), (c2 + 44, rows[2])]); s.text(c2 + 54, rows[2], "Flow (luồng dữ liệu)", size=11, anchor="start")
tsvc(c1, rows[3] - 9, 44, 18, ""); s.text(c1 + 54, rows[3], "Technology Service", size=11, anchor="start")
note(c2, rows[3] - 9, 44, 18, ""); s.text(c2 + 54, rows[3], "Ghi chú (Note)", size=11, anchor="start")
s.rect(c1, rows[4] - 9, 44, 18, fill="none", stroke="#7C3AED", sw=1.4, rx=4, dash="8 3"); s.text(c1 + 54, rows[4], "Grouping (vùng mạng)", size=11, anchor="start")
flow([(c2, rows[4]), (c2 + 44, rows[4])], color=ORG); s.text(c2 + 54, rows[4], "Flow tới Redis dùng chung", size=11, anchor="start")

# ghi chu ve mang
note(540, 1030, 700, 70, "Mạng: chỉ API Gateway Node nằm ở vùng DMZ và là điểm vào duy nhất từ bên ngoài. Mọi node còn lại nằm trong mạng máy chủ nội bộ (Server VLAN); kết nối giữa các node dùng TLS. Connect Node đọc log CSDL của Grading System qua kết nối nội bộ riêng.", mc=110)

s.save("../archimate_tech_infra.svg")
print("ok")
