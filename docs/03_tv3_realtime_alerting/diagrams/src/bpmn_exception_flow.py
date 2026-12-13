"""BPMN 2 - Luong ngoai le Bien the B (REQ-03). Chay: python bpmn_exception_flow.py"""
from svgkit import Svg

W, H = 2430, 1010
TOP = 70
HEIGHTS = [150, 150, 150, 270, 150]
TOPS = [TOP + sum(HEIGHTS[:i]) for i in range(5)]
s = Svg(W, H)
s.defs.append('<marker id="seq" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto">'
              '<path d="M0,0 L10,5 L0,10 z" fill="#111"/></marker>')

s.text(30, 24, "BPMN 2 — Luồng ngoại lệ Biến thể B: sự kiện lỗi / trùng lặp / đến muộn và giảng viên sửa điểm sau khi đã phát cảnh báo",
       size=20, weight="700", anchor="start")
s.text(30, 50, "Truy vết: REQ-03 (chống trùng lặp, thu hồi / hạ mức Academic Alert) · kế thừa REQ-02 (SLA < 30 giây) · Luồng chính xem BPMN 1 của TV2",
       size=13, fill="#4b5563", anchor="start")

lanes = [("Nguồn dữ liệu", "LMS System /\nGrading System", "#eef2ff"),
         ("Stream Ingestion Gateway", "SVC-02", "#f0fdf4"),
         ("Student 360 Profile Service", "SVC-03", "#fefce8"),
         ("Fast Alerting Engine", "SVC-04", "#fff1f2"),
         ("Academic Portal &\nNotification Service", "SVC-05", "#f0f9ff")]
for i, (n, sub, col) in enumerate(lanes):
    y, h = TOPS[i], HEIGHTS[i]
    s.rect(40, y, W - 50, h, fill=col, stroke="#6b7280", sw=1.2)
    s.rect(40, y, 160, h, fill="#e5e7eb", stroke="#6b7280", sw=1.2)
    s.text(120, y + h / 2 - 12, n, size=13, weight="700", max_chars=18)
    s.text(120, y + h / 2 + 28, sub, size=11, fill="#4b5563", max_chars=20)
s.rect(10, TOP, 30, sum(HEIGHTS), fill="#d1d5db", stroke="#6b7280", sw=1.2)
s.add(f'<text transform="translate(27,{TOP + sum(HEIGHTS) / 2}) rotate(-90)" font-family="Inter, sans-serif" font-size="14" '
      f'font-weight="700" text-anchor="middle" dominant-baseline="central">Student 360 &amp; Data Hub (Biến thể B) — Ngoại lệ</text>')

C = [145, 295, 445, 595, 865]   # tam y cua tung lane (lane 3 = hang chinh)


def task(x, y, txt, w=190, h=78, fill="#ffffff"):
    s.rect(x - w / 2, y - h / 2, w, h, fill=fill, stroke="#111", sw=1.8, rx=10)
    s.text(x, y, txt, size=12, max_chars=int(w / 6.6))


def event(x, y, kind, label, side="below", lab_w=18):
    if kind == "start":
        s.add(f'<circle cx="{x}" cy="{y}" r="17" fill="#dcfce7" stroke="#166534" stroke-width="2"/>')
    else:
        s.add(f'<circle cx="{x}" cy="{y}" r="17" fill="#fee2e2" stroke="#991b1b" stroke-width="4"/>')
    if side == "below":
        s.text(x, y + 52, label, size=11, max_chars=lab_w, fill="#374151")
    else:
        s.text(x + 26, y, label, size=11, max_chars=lab_w, fill="#374151", anchor="start")


def gateway(x, y, kind, label):
    r = 26
    s.add(f'<polygon points="{x},{y - r} {x + r},{y} {x},{y + r} {x - r},{y}" fill="#fef9c3" stroke="#a16207" stroke-width="2"/>')
    if kind == "xor":
        s.line([(x - 10, y - 10), (x + 10, y + 10)], stroke="#a16207", sw=3)
        s.line([(x - 10, y + 10), (x + 10, y - 10)], stroke="#a16207", sw=3)
    else:
        s.line([(x - 12, y), (x + 12, y)], stroke="#a16207", sw=3)
        s.line([(x, y - 12), (x, y + 12)], stroke="#a16207", sw=3)
    s.text(x, y - r - 22, label, size=11, weight="600", max_chars=24, fill="#713f12")


def flow(pts, label=None, lpos=None, arrow=True):
    s.line(pts, marker="seq" if arrow else None)
    if label:
        s.text(lpos[0], lpos[1], label, size=11, weight="700", fill="#0f172a")


# ---- Lane 0: nguon
event(250, C[0], "start", "Sự kiện bất thường", lab_w=18)
task(420, C[0], "Phát Grade Event / LMS Activity Log kèm event_id và version")
flow([(267, C[0]), (325, C[0])])
# ---- Lane 1: Stream Ingestion Gateway
task(420, C[1], "Tiếp nhận sự kiện & kiểm tra schema")
flow([(420, C[0] + 39), (420, C[1] - 39)])
gateway(620, C[1], "xor", "Schema hợp lệ?")
flow([(515, C[1]), (594, C[1])])
event(620, C[1] + 55, "end", "Đưa vào Dead Letter Queue, ghi log, báo vận hành", side="right", lab_w=30)
flow([(620, C[1] + 26), (620, C[1] + 38)], "Không", (588, C[1] + 32))
gateway(850, C[1], "xor", "event_id chưa từng xử lý?")
flow([(646, C[1]), (824, C[1])], "Có", (735, C[1] - 12))
event(850, C[1] + 55, "end", "Bỏ qua: trả is_duplicate = true, không sinh Alert (REQ-03A)", side="right", lab_w=30)
flow([(850, C[1] + 26), (850, C[1] + 38)], "Không", (818, C[1] + 32))
task(1050, C[1], "Publish lên Kafka, khóa phân vùng = student_id (giữ thứ tự theo sinh viên)")
flow([(876, C[1]), (955, C[1])], "Có", (915, C[1] - 12))
gateway(1250, C[1], "and", "Xử lý song song")
flow([(1145, C[1]), (1224, C[1])])
# ---- Lane 2: Student 360 Profile Service
task(1440, C[2], "Cập nhật Student 360 Profile: ghi điểm mới nếu version mới hơn, lưu lịch sử, tính lại CPA / GPA", w=200, h=86)
flow([(1250, C[1] + 26), (1250, C[2]), (1340, C[2])])
event(1700, C[2], "end", "Hồ sơ 360 giữ điểm version mới nhất", lab_w=22)
flow([(1540, C[2]), (1683, C[2])])
# ---- Lane 3: Fast Alerting Engine
task(1440, C[3], "So sánh version bản tin với version đã áp dụng cho (student_id, course_id, exam_type)", w=200)
flow([(1250, C[2]), (1250, C[3]), (1340, C[3])])
gateway(1640, C[3], "xor", "Version mới hơn?")
flow([(1540, C[3]), (1614, C[3])])
event(1640, C[3] + 58, "end", "Bỏ qua bản tin cũ / đến muộn (stale)", side="right", lab_w=26)
flow([(1640, C[3] + 26), (1640, C[3] + 41)], "Không", (1608, C[3] + 34))
task(1850, C[3], "Đánh giá lại luật BR-01..BR-04 với điểm mới")
flow([(1666, C[3]), (1755, C[3])], "Có", (1710, C[3] - 12))
gateway(2060, C[3], "xor", "Điều kiện cảnh báo còn đúng?")
flow([(1945, C[3]), (2034, C[3])])
task(2270, C[3], "Chuyển Alert từ ACTIVE sang REVOKED, ghi lý do và lịch sử (REQ-03B)", fill="#ffe4e6")
flow([(2086, C[3]), (2175, C[3])], "Không", (2130, C[3] - 12))
task(2060, C[3] + 130, "Giữ ACTIVE, cập nhật điểm và hạ mức severity nếu cần (CRITICAL → WARNING → INFO)", fill="#ffedd5")
flow([(2060, C[3] + 26), (2060, C[3] + 91)], "Có", (2040, C[3] + 55))
# ---- Lane 4: Portal
task(2270, C[4], "Đẩy cập nhật realtime lên Dashboard: Alert gạch ngang / hạ mức, giảm bộ đếm Active; báo đính chính cho Cố vấn & sinh viên", w=210, h=90)
flow([(2270, C[3] + 39), (2270, C[4] - 45)])
flow([(2155, C[3] + 130), (2270, C[3] + 130)], arrow=False)
event(2000, C[4], "end", "Alert và hồ sơ 360 nhất quán với điểm đã đính chính", lab_w=22)
flow([(2165, C[4]), (2017, C[4])])

# ---- Annotation: 3 kich ban
bx, by = 260, TOPS[4] + 12
s.rect(bx, by, 1230, 126, fill="#fffbeb", stroke="#b45309", sw=1.5, rx=6, dash="6 4")
s.text(bx + 14, by + 20, "Ba ngoại lệ được xử lý (truy vết REQ-03)", size=13, weight="700", anchor="start", fill="#78350f")
s.text(bx + 14, by + 50, "A. Trùng lặp / bản tin lỗi: schema sai vào Dead Letter Queue; cùng event_id chỉ xử lý một lần (Idempotency).", size=12, anchor="start", fill="#78350f")
s.text(bx + 14, by + 74, "B. Sửa điểm: GRADE_UPDATED với version cao hơn (ví dụ 2.0 → 8.0) thu hồi Alert (REVOKED) hoặc hạ mức severity, cập nhật Student 360.", size=12, anchor="start", fill="#78350f")
s.text(bx + 14, by + 98, "C. Đến sai thứ tự: bản tin version cũ đến sau bản mới bị bỏ qua, không ghi đè điểm và không tạo lại Alert.", size=12, anchor="start", fill="#78350f")

# ---- Legend
ly = TOP + sum(HEIGHTS) + 20
s.text(260, ly + 30, "Chú giải:", size=12, weight="700", anchor="start")
s.add(f'<circle cx="380" cy="{ly + 30}" r="10" fill="#dcfce7" stroke="#166534" stroke-width="2"/>')
s.text(398, ly + 30, "Start", size=11, anchor="start")
s.add(f'<circle cx="470" cy="{ly + 30}" r="10" fill="#fee2e2" stroke="#991b1b" stroke-width="3"/>')
s.text(488, ly + 30, "End", size=11, anchor="start")
s.add(f'<polygon points="560,{ly + 18} 576,{ly + 30} 560,{ly + 42} 544,{ly + 30}" fill="#fef9c3" stroke="#a16207" stroke-width="2"/>')
s.text(588, ly + 30, "Gateway (× XOR, + AND)", size=11, anchor="start")
s.rect(740, ly + 18, 40, 24, fill="#fff", stroke="#111", sw=1.6, rx=6)
s.text(790, ly + 30, "Task (Activity)", size=11, anchor="start")

s.save("../bpmn_exception_flow.svg")
print("ok")
