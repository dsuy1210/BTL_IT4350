"""ArchiMate — tầng Business & Application (5 Core Services, 6 Data Objects). Chạy: python archimate_app_bus.py"""
from svgkit import Svg

W, H = 1780, 1140
s = Svg(W, H)
BUS, BUS_S = "#FFFFB5", "#A8A000"
APP, APP_S = "#B5FFFF", "#008C8C"
DAT, DAT_S = "#DDFBFF", "#008C8C"
EXTF, EXTS = "#E5E7EB", "#6B7280"

s.defs.append('<marker id="serve" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto">'
              '<path d="M1,1 L9,5 L1,9" fill="none" stroke="#111" stroke-width="1.6"/></marker>'
              '<marker id="flowm" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto">'
              '<path d="M0,0 L10,5 L0,10 z" fill="#111"/></marker>'
              '<marker id="real" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="12" markerHeight="12" orient="auto">'
              '<path d="M1,1 L11,6 L1,11 z" fill="#fff" stroke="#111" stroke-width="1.4"/></marker>'
              '<marker id="acc" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
              '<path d="M1,1 L9,5 L1,9" fill="none" stroke="#111" stroke-width="1.4"/></marker>'
              '<marker id="accs" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
              '<path d="M1,1 L9,5 L1,9" fill="none" stroke="#111" stroke-width="1.4"/></marker>'
              '<marker id="dot" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="7" markerHeight="7">'
              '<circle cx="5" cy="5" r="4" fill="#111"/></marker>')

s.text(30, 24, "ArchiMate — Tầng Business & Application của Student 360 & Data Hub (Biến thể B)", size=20, weight="700", anchor="start")
s.text(30, 50, "Dùng đúng 5 Core Services (SVC-01..05), 6 Data Objects (DO-01..06) và 4 nguồn ngoài (EXT-01..04) của Hợp đồng chung · Truy vết REQ-01, REQ-02, REQ-03",
       size=13, fill="#4b5563", anchor="start")

# ---- Bands
s.rect(20, 70, W - 40, 420, fill="#FFFFE6", stroke=BUS_S, sw=1.5, rx=8, dash="8 5")
s.text(36, 86, "BUSINESS LAYER", size=13, weight="700", fill="#7a7400", anchor="start")
s.rect(20, 510, W - 40, 610, fill="#EAFFFF", stroke=APP_S, sw=1.5, rx=8, dash="8 5")
s.text(36, 526, "APPLICATION LAYER", size=13, weight="700", fill="#006b6b", anchor="start")


def actor(cx, y, w, txt):
    s.rect(cx - w / 2, y, w, 50, fill=BUS, stroke=BUS_S, sw=1.6)
    ix, iy = cx - w / 2 + 16, y + 10
    s.add(f'<circle cx="{ix}" cy="{iy + 4}" r="4" fill="none" stroke="#555" stroke-width="1.3"/>')
    s.line([(ix, iy + 8), (ix, iy + 20)], stroke="#555", sw=1.3)
    s.line([(ix - 6, iy + 12), (ix + 6, iy + 12)], stroke="#555", sw=1.3)
    s.line([(ix, iy + 20), (ix - 5, iy + 28)], stroke="#555", sw=1.3)
    s.line([(ix, iy + 20), (ix + 5, iy + 28)], stroke="#555", sw=1.3)
    s.text(cx + 8, y + 25, txt, size=13, weight="600", max_chars=int(w / 8))


def bservice(cx, y, w, txt):
    s.rect(cx - w / 2, y, w, 60, fill=BUS, stroke=BUS_S, sw=1.6, rx=30)
    s.text(cx, y + 30, txt, size=13, weight="600", max_chars=int(w / 8.2))


def bprocess(cx, y, w, txt):
    s.rect(cx - w / 2, y, w, 70, fill=BUS, stroke=BUS_S, sw=1.6, rx=12)
    ix, iy = cx - w / 2 + 12, y + 10
    s.add(f'<polygon points="{ix},{iy} {ix + 10},{iy} {ix + 10},{iy - 4} {ix + 20},{iy + 4} {ix + 10},{iy + 12} {ix + 10},{iy + 8} {ix},{iy + 8}" fill="#fff" stroke="#555" stroke-width="1"/>')
    s.text(cx + 8, y + 38, txt, size=13, weight="600", max_chars=int(w / 8.2))


def comp(cx, y, w, h, code, name, desc):
    x = cx - w / 2
    s.rect(x, y, w, h, fill=APP, stroke=APP_S, sw=2)
    # icon
    s.rect(x + w - 34, y + 8, 22, 14, fill=APP, stroke="#444", sw=1.2)
    s.rect(x + w - 40, y + 11, 10, 4, fill=APP, stroke="#444", sw=1)
    s.rect(x + w - 40, y + 17, 10, 4, fill=APP, stroke="#444", sw=1)
    s.text(x + 12, y + 20, code, size=12, weight="700", fill="#006b6b", anchor="start")
    s.text(x + 12, y + 46, name, size=14, weight="700", anchor="start", max_chars=34, lh=17)
    s.text(x + 12, y + 86, desc, size=11, fill="#374151", anchor="start", max_chars=44)


def dobj(cx, y, w, code, name, read=False):
    s.rect(cx - w / 2, y, w, 40, fill=DAT, stroke=DAT_S, sw=1.4, dash="5 3" if read else None)
    s.rect(cx - w / 2, y, w, 10, fill="#C4F1FA", stroke=DAT_S, sw=1.4)
    s.text(cx, y + 26, f"{code} {name}" + (" (đọc)" if read else ""), size=12, weight="600")


def serving(pts):
    s.line(pts, marker="serve")


def realization(pts):
    s.line(pts, dash="3 4", marker="real")


def flow(pts, n):
    s.line(pts, dash="7 4", marker="flowm")
    # chấm số flow ở giữa đoạn dài nhất
    best = max(range(len(pts) - 1), key=lambda i: abs(pts[i + 1][0] - pts[i][0]) + abs(pts[i + 1][1] - pts[i][1]))
    mx = (pts[best][0] + pts[best + 1][0]) / 2
    my = (pts[best][1] + pts[best + 1][1]) / 2
    s.add(f'<circle cx="{mx}" cy="{my}" r="11" fill="#fff" stroke="#111" stroke-width="1.4"/>')
    s.text(mx, my, str(n), size=12, weight="700")


# ---- Business: actors
Y_A, Y_S, Y_P = 100, 190, 330
actor(190, Y_A, 210, "Ban Giám hiệu")
actor(540, Y_A, 210, "Giảng viên")
actor(1100, Y_A, 260, "Cố vấn học tập")
actor(1550, Y_A, 210, "Sinh viên")
# services
bservice(190, Y_S, 280, "Dịch vụ Báo cáo Đào tạo")
bservice(960, Y_S, 260, "Dịch vụ Cảnh báo Tức thì")
bservice(1550, Y_S, 290, "Dịch vụ Tra cứu Hồ sơ Sinh viên 360")
# processes
bprocess(190, Y_P, 300, "Đồng bộ Dữ liệu Tuyển sinh & Cựu sinh viên")
bprocess(960, Y_P, 360, "Giám sát Học vụ & Cảnh báo Sớm (Early Warning)")
bprocess(1550, Y_P, 300, "Tư vấn Học tập & Can thiệp Cá nhân hóa")


def bevent(cx, y, w, h, txt):
    x0, x1 = cx - w / 2, cx + w / 2
    r = h / 2
    d = (f"M{x0},{y} L{x1 - r},{y} A{r},{r} 0 0 1 {x1 - r},{y + h} L{x0},{y + h} "
         f"L{x0 + 16},{y + h / 2} Z")
    s.add(f'<path d="{d}" fill="{BUS}" stroke="{BUS_S}" stroke-width="1.6"/>')
    s.text(cx + 4, y + h / 2, txt, size=12, weight="600", max_chars=int(w / 8.4))


# business relations
serving([(190, Y_S), (190, Y_A + 50)])                      # Báo cáo -> BGH
serving([(1030, Y_S), (1030, Y_A + 50)])                    # Cảnh báo -> Cố vấn
serving([(1550, Y_S), (1550, Y_A + 50)])                    # Tra cứu -> SV
serving([(1450, Y_S), (1450, 172), (1200, 172), (1200, Y_A + 50)])   # Tra cứu -> Cố vấn
realization([(190, Y_P), (190, Y_S + 60)])
realization([(960, Y_P), (960, Y_S + 60)])
realization([(1550, Y_P), (1550, Y_S + 60)])
# Business Event: Giảng viên (association) -> sự kiện -> triggering -> quy trình Giám sát
bevent(560, Y_P, 230, 70, "Điểm mới / sửa điểm / hoạt động LMS phát sinh")
s.line([(540, Y_A + 50), (540, Y_P)], stroke="#111", sw=1.4)               # association
s.line([(675, Y_P + 35), (780, Y_P + 35)], marker="flowm")                  # triggering

# ---- Application components
Y_C, HC, WC = 650, 130, 300
cx = [190, 530, 870, 1210, 1550]
comp(cx[0], Y_C, WC, HC, "SVC-01", "Batch Ingestion Service", "Thu thập & chuẩn hóa dữ liệu lô từ Tuyển sinh, Việc làm")
comp(cx[1], Y_C, WC, HC, "SVC-02", "Stream Ingestion Gateway", "Nhận sự kiện điểm / LMS, lọc trùng, kiểm tra Idempotency")
comp(cx[2], Y_C, WC, HC, "SVC-03", "Student 360 Profile Service", "Tổng hợp 4 nguồn thành hồ sơ 360 duy nhất, API truy vấn")
comp(cx[3], Y_C, WC, HC, "SVC-04", "Fast Alerting Engine", "Đánh giá luật trên luồng sự kiện, phát cảnh báo < 30 s")
comp(cx[4], Y_C, WC, HC, "SVC-05", "Academic Portal & Notification Svc", "Dashboard cho Cố vấn / Sinh viên, đẩy thông báo")

# ---- Data Objects (tách khỏi Component, nối bằng quan hệ Access)
Y_D = 560
def dob(x, w, code, name):
    s.rect(x, Y_D, w, 44, fill=DAT, stroke=DAT_S, sw=1.4)
    s.rect(x, Y_D, w, 10, fill="#C4F1FA", stroke=DAT_S, sw=1.4)
    s.text(x + w / 2, Y_D + 28, f"{code} {name}", size=11, weight="600", max_chars=int(w / 6.4))
    return x + w / 2
def access_w(xc):   # component ghi Data Object
    s.line([(xc, Y_C), (xc, Y_D + 44)], dash="2 3", marker="acc")
def access_r(x_do, x_c, y_turn=620):  # component đọc Data Object
    s.line([(x_do, Y_D + 44), (x_do, y_turn), (x_c, y_turn), (x_c, Y_C)], dash="2 3", marker="acc")

access_w(dob(50, 135, "DO-01", "Admission Record"))
access_w(dob(195, 120, "DO-04", "Employment Record"))
access_w(dob(390, 135, "DO-02", "LMS Activity Log"))
access_w(dob(535, 135, "DO-03", "Grade Event"))
access_w(dob(730, 150, "DO-05", "Student 360 Profile"))
d6 = dob(1225, 130, "DO-06", "Academic Alert")
access_w(d6)
access_r(1330, 1420, 625)   # SVC-05 đọc DO-06
# SVC-04 đọc chỉ số hiện tại và ghi risk_assessment vào DO-05 (Access đọc/ghi: mũi tên hai đầu)
s.line([(1160, Y_C), (1160, 618), (860, 618), (860, Y_D + 44)], dash="2 3", marker="acc", mstart="accs")
# SVC-05 đọc DO-05 để hiển thị hồ sơ trên Portal (mũi tên về Component)
s.line([(870, Y_D), (870, 540), (1480, 540), (1480, Y_C)], dash="2 3", marker="acc")

# ---- Application serves business
serving([(330, Y_C), (330, Y_P + 70)])                            # SVC-01 -> P3
serving([(930, Y_C), (930, Y_P + 70)])                            # SVC-03 -> P1
serving([(1100, Y_C), (1100, Y_P + 70)])                          # SVC-04 -> P1
serving([(1600, Y_C), (1600, Y_P + 70)])                          # SVC-05 -> P2
serving([(1450, Y_C), (1450, 480), (1125, 480), (1125, Y_P + 70)])  # SVC-05 -> P1

# ---- Application flows
flow([(300, Y_C + HC), (300, 815), (760, 815), (760, Y_C + HC)], 1)      # SVC-01 -> SVC-03
flow([(680, 735), (720, 735)], 2)                                        # SVC-02 -> SVC-03
flow([(1020, 735), (1060, 735)], 3)                                      # SVC-03 -> SVC-04
flow([(1360, 735), (1400, 735)], 4)                                      # SVC-04 -> SVC-05
flow([(660, Y_C + HC), (660, 850), (1120, 850), (1120, Y_C + HC)], 5)    # SVC-02 -> SVC-04
flow([(980, Y_C + HC), (980, 885), (1480, 885), (1480, Y_C + HC)], 6)    # SVC-03 -> SVC-05

# ---- External systems (Application Component nằm ngoài phạm vi Data Hub)
def ext(cx_, code, name, mode):
    x = cx_ - 75
    s.rect(x, 960, 150, 74, fill=EXTF, stroke=EXTS, sw=1.6)
    s.rect(x + 150 - 30, 966, 20, 12, fill=EXTF, stroke="#444", sw=1.1)
    s.rect(x + 150 - 35, 969, 9, 3, fill=EXTF, stroke="#444", sw=0.9)
    s.rect(x + 150 - 35, 974, 9, 3, fill=EXTF, stroke="#444", sw=0.9)
    s.text(cx_ - 6, 978, code, size=11, weight="700", fill="#374151")
    s.text(cx_, 1000, name, size=12, weight="600", max_chars=17)
    s.text(cx_, 1024, mode, size=10, fill="#6b7280")


ext(115, "EXT-01", "Admission System", "Batch · ngoài phạm vi")
ext(275, "EXT-02", "Career & Alumni System", "Batch · ngoài phạm vi")
ext(450, "EXT-03", "LMS System", "Webhook · ngoài phạm vi")
ext(610, "EXT-04", "Grading System", "CDC · ngoài phạm vi")
for x_ in (115, 275, 450, 610):
    s.line([(x_, 960), (x_, Y_C + HC)], dash="7 4", marker="flowm")

# ---- Legend flows
lx, ly = 800, 960
s.rect(lx - 20, ly - 12, 960, 162, fill="#ffffff", stroke="#9ca3af", sw=1, rx=6)
s.text(lx, ly + 6, "Chú giải luồng dữ liệu giữa các Core Services (Flow)", size=12, weight="700", anchor="start")
items = [
    "1. SVC-01 → SVC-03: Admission/Employment Record đã chuẩn hóa (upsert)",
    "2. SVC-02 → SVC-03: Grade Event / LMS Activity Log cập nhật hồ sơ",
    "3. SVC-03 → SVC-04: chỉ số hiện tại (CPA, ngày không hoạt động LMS)",
    "4. SVC-04 → SVC-05: Academic Alert (ACTIVE / REVOKED)",
    "5. SVC-02 → SVC-04: sự kiện thô để đánh giá luật tức thì",
    "6. SVC-03 → SVC-05: Student 360 Profile hiển thị trên Portal",
]
for i, t in enumerate(items):
    s.text(lx, ly + 30 + 17 * i, t, size=11, anchor="start", fill="#1f2937")
nx = lx + 560
s.text(nx, ly + 6, "Ký hiệu quan hệ", size=12, weight="700", anchor="start")
s.line([(nx, ly + 30), (nx + 60, ly + 30)], marker="serve"); s.text(nx + 72, ly + 30, "Serving (phục vụ)", size=11, anchor="start")
s.line([(nx, ly + 52), (nx + 60, ly + 52)], dash="3 4", marker="real"); s.text(nx + 72, ly + 52, "Realization (hiện thực hóa)", size=11, anchor="start")
s.line([(nx, ly + 74), (nx + 60, ly + 74)], dash="7 4", marker="flowm"); s.text(nx + 72, ly + 74, "Flow (luồng dữ liệu)", size=11, anchor="start")
s.line([(nx, ly + 96), (nx + 60, ly + 96)], marker="flowm"); s.text(nx + 72, ly + 96, "Triggering (kích hoạt)", size=11, anchor="start")
s.line([(nx, ly + 118), (nx + 60, ly + 118)], dash="2 3", marker="acc"); s.text(nx + 72, ly + 118, "Access (đọc / ghi dữ liệu)", size=11, anchor="start")
s.line([(nx, ly + 140), (nx + 60, ly + 140)], stroke="#111", sw=1.4); s.text(nx + 72, ly + 140, "Association (liên kết)", size=11, anchor="start")

s.save("../archimate_app_bus.svg")
print("ok")
