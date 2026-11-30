"""ArchiMate — Tầng Motivation (Stakeholders, Drivers, Assessments, Goals, Outcomes, REQ-01..03).
Chạy: python archimate_motivation.py
"""
from svgkit import Svg

W, H = 1780, 1140
s = Svg(W, H)

# ArchiMate Motivation palette (Purple / Lavender)
STK_F, STK_S = "#EDE9FE", "#6D28D9"
DRV_F, DRV_S = "#E0E7FF", "#4338CA"
ASM_F, ASM_S = "#FEE2E2", "#B91C1C"
GOL_F, GOL_S = "#DDD6FE", "#5B21B6"
OUT_F, OUT_S = "#D1FAE5", "#047857"
REQ_F, REQ_S = "#E0F2FE", "#0369A1"

s.defs.append(
    '<marker id="assoc" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6">'
    '<circle cx="5" cy="5" r="2.2" fill="#374151"/></marker>'
    '<marker id="infl" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto">'
    '<path d="M1,1 L9,5 L1,9" fill="none" stroke="#1f2937" stroke-width="1.6"/></marker>'
    '<marker id="real" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="12" markerHeight="12" orient="auto">'
    '<path d="M1,1 L11,6 L1,11 z" fill="#ffffff" stroke="#1f2937" stroke-width="1.4"/></marker>'
)

# Header
s.text(30, 24, "ArchiMate — Tầng Motivation của Hệ thống Student 360 & Data Hub (Biến thể B)", size=20, weight="700", anchor="start")
s.text(30, 50, "Ánh xạ từ Stakeholders → Drivers → Assessments → Goals → Outcomes → 3 Yêu cầu cốt lõi (REQ-01, REQ-02, REQ-03) của Hợp đồng chung",
       size=13, fill="#4b5563", anchor="start")

# Layer Frame
s.rect(20, 72, W - 40, 888, fill="#FAF8FF", stroke="#7C3AED", sw=1.5, rx=8, dash="8 5")
s.text(36, 90, "MOTIVATION LAYER (TOGAF Architecture Vision & Stakeholders)", size=13, weight="700", fill="#5B21B6", anchor="start")


def box_chamfer(cx, y, w, h, code, title, fill, stroke, text_fill="#111827", badge_fill="#ffffff", cut=10, title_size=12.5, max_c=None):
    x = cx - w / 2
    s.chamfer_rect(x, y, w, h, cut=cut, fill=fill, stroke=stroke, sw=1.7)
    # Code label top-left
    s.text(x + 14, y + 16, code, size=10.5, weight="700", fill=stroke, anchor="start")
    # Small corner motivation glyph top-right
    gx, gy = x + w - 24, y + 14
    s.rect(gx, gy - 5, 12, 10, fill=badge_fill, stroke=stroke, sw=1.1, rx=2)
    mc = max_c or max(14, int((w - 24) / 7.2))
    s.text(cx, y + h / 2 + 7, title, size=title_size, weight="600", fill=text_fill, max_chars=mc, lh=16)


# ---- ROW 1: STAKEHOLDERS (y = 112..177)
Y1, H1 = 112, 66
stk_x = [195, 535, 890, 1245, 1585]
stks = [
    ("STK-01", "Ban Giám hiệu\n(Executive Board)"),
    ("STK-02", "Phòng Đào tạo\n(Academic Affairs)"),
    ("STK-03", "Cố vấn học tập\n(Academic Advisor)"),
    ("STK-04", "Giảng viên\n(Lecturer)"),
    ("STK-05", "Sinh viên\n(Student)"),
]
for cx_, (cd, nm) in zip(stk_x, stks):
    box_chamfer(cx_, Y1, 255, H1, cd, nm, STK_F, STK_S, cut=8, title_size=12, max_c=28)

# ---- ROW 2: DRIVERS (y = 228..304)
Y2, H2 = 228, 76
drv_x = [310, 890, 1470]
drvs = [
    ("DRV-01 · Driver", "Chuyển đổi số quản trị đại học & nâng cao chất lượng đào tạo"),
    ("DRV-02 · Driver", "Giảm tỷ lệ cảnh cáo học vụ, nợ tín chỉ & sinh viên thôi học"),
    ("DRV-03 · Driver (Biến thể B)", "Nhu cầu giám sát học tập toàn diện & cảnh báo sớm tức thì"),
]
for cx_, (cd, nm) in zip(drv_x, drvs):
    box_chamfer(cx_, Y2, 460, H2, cd, nm, DRV_F, DRV_S, cut=10, title_size=12.5, max_c=44)

# Stakeholder -> Driver (Association)
s.line([(195, Y1 + H1), (195, 202), (260, 202), (260, Y2)], stroke="#4b5563", sw=1.4)
s.line([(535, Y1 + H1), (535, 202), (360, 202), (360, Y2)], stroke="#4b5563", sw=1.4)
s.line([(890, Y1 + H1), (890, Y2)], stroke="#4b5563", sw=1.4)
s.line([(1245, Y1 + H1), (1245, 202), (1410, 202), (1410, Y2)], stroke="#4b5563", sw=1.4)
s.line([(1585, Y1 + H1), (1585, 202), (1530, 202), (1530, Y2)], stroke="#4b5563", sw=1.4)

# ---- ROW 3: ASSESSMENTS (y = 356..434)
Y3, H3 = 356, 78
asm_x = [480, 1300]
asms = [
    ("ASM-01 · Assessment (Baseline)", "Dữ liệu phân mảnh trên 4 nguồn (EXT-01..04); đồng bộ Excel cuối kỳ, sai lệch định danh"),
    ("ASM-02 · Assessment (Baseline)", "Phát hiện nguy cơ quá muộn; dễ phát cảnh báo trùng hoặc sai khi giảng viên sửa điểm"),
]
for cx_, (cd, nm) in zip(asm_x, asms):
    box_chamfer(cx_, Y3, 620, H3, cd, nm, ASM_F, ASM_S, cut=10, title_size=12.5, max_c=56)

# Driver -> Assessment (Association / Influence)
s.line([(310, Y2 + H2), (310, 332), (390, 332), (390, Y3)], stroke="#4b5563", dash="6 3", marker="infl")
s.line([(890, Y2 + H2), (890, 332), (590, 332), (590, Y3)], stroke="#4b5563", dash="6 3", marker="infl")
s.line([(890, Y2 + H2), (890, 332), (1180, 332), (1180, Y3)], stroke="#4b5563", dash="6 3", marker="infl")
s.line([(1470, Y2 + H2), (1470, 332), (1400, 332), (1400, Y3)], stroke="#4b5563", dash="6 3", marker="infl")

# ---- ROW 4: GOALS (y = 492..574)
Y4, H4 = 492, 82
gol_x = [310, 890, 1470]
gols = [
    ("GOL-01 · Goal", "Hợp nhất hồ sơ Student 360 (Single Source of Truth) từ 4 nguồn dữ liệu"),
    ("GOL-02 · Goal (Biến thể B)", "Chủ động phát hiện nguy cơ học vụ tức thì với độ trễ cảnh báo < 30 giây"),
    ("GOL-03 · Goal", "Bảo đảm độ chính xác cảnh báo (lọc trùng/thu hồi) & an toàn dữ liệu theo vai trò"),
]
for cx_, (cd, nm) in zip(gol_x, gols):
    box_chamfer(cx_, Y4, 480, H4, cd, nm, GOL_F, GOL_S, cut=10, title_size=12.5, max_c=45)

# Assessment -> Goal (Influence +)
s.line([(420, Y3 + H3), (420, 463), (310, 463), (310, Y4)], stroke="#1f2937", dash="6 3", marker="infl")
s.badge(365, 463, "+", fill="#ECFDF5", stroke="#059669", text_fill="#065F46")
s.line([(1180, Y3 + H3), (1180, 463), (890, 463), (890, Y4)], stroke="#1f2937", dash="6 3", marker="infl")
s.badge(1035, 463, "+", fill="#ECFDF5", stroke="#059669", text_fill="#065F46")
s.line([(1420, Y3 + H3), (1420, 463), (1470, 463), (1470, Y4)], stroke="#1f2937", dash="6 3", marker="infl")
s.badge(1445, 463, "+", fill="#ECFDF5", stroke="#059669", text_fill="#065F46")

# ---- ROW 5: OUTCOMES (y = 632..714)
Y5, H5 = 632, 82
outs = [
    ("OUT-01 · Outcome", "Hồ sơ 360 duy nhất theo student_id & Dashboard thống kê toàn trường (SVC-01,03,05)"),
    ("OUT-02 · Outcome", "Giảm độ trễ phát hiện điểm kém / bỏ LMS từ cuối kỳ xuống < 30 giây (SVC-02,04,05)"),
    ("OUT-03 · Outcome", "100% lọc trùng Idempotency, thu hồi cảnh báo khi sửa điểm & phân quyền RBAC (FR-15)"),
]
for cx_, (cd, nm) in zip(gol_x, outs):
    box_chamfer(cx_, Y5, 480, H5, cd, nm, OUT_F, OUT_S, cut=10, title_size=12.5, max_c=46)

# Outcome realizes Goal (arrow up!)
for cx_ in gol_x:
    s.line([(cx_, Y5), (cx_, Y4 + H4)], stroke="#1f2937", dash="3 4", marker="real")

# ---- ROW 6: REQUIREMENTS (y = 776..932)
Y6, H6 = 776, 154
reqs = [
    ("REQ-01 · Requirement (Truy vết)",
     "Tích hợp đa nguồn (EXT-01..04) tạo Student 360 Profile & hiển thị Dashboard\n• FR-01..06, FR-13, FR-15 (TV2)\n• Thực thi bởi: SVC-01, SVC-02, SVC-03, SVC-05"),
    ("REQ-02 · Requirement (Biến thể B - Luồng chính)",
     "Phát hiện điểm kém / bỏ học LMS & phát Academic Alert trong < 30 giây\n• BR-01..04, FR-07..11 (TV2) & NFR Latency (TV3)\n• Thực thi bởi: SVC-02, SVC-04, SVC-05"),
    ("REQ-03 · Requirement (Biến thể B - Luồng ngoại lệ)",
     "Chống trùng lặp (Idempotency) & tự động thu hồi cảnh báo khi sửa điểm\n• FR-12 (TV2) & BPMN 2 / NFR Idempotency (TV3)\n• Thực thi bởi: SVC-02, SVC-03, SVC-04, SVC-05"),
]
for cx_, (cd, nm) in zip(gol_x, reqs):
    box_chamfer(cx_, Y6, 490, H6, cd, nm, REQ_F, REQ_S, cut=12, title_size=12, max_c=48)

# Requirement realizes Outcome (arrow up!)
for cx_ in gol_x:
    s.line([(cx_, Y6), (cx_, Y5 + H5)], stroke="#1f2937", dash="3 4", marker="real")

# ---- BOTTOM LEGEND (y = 978..1115)
s.rect(20, 978, W - 40, 140, fill="#ffffff", stroke="#9ca3af", sw=1.2, rx=8)
s.text(42, 1000, "Chú giải Ký hiệu & Quan hệ ArchiMate (Motivation Layer)", size=13, weight="700", anchor="start")

# Swatches row 1
swatches = [
    (42, 1030, STK_F, STK_S, "Stakeholder (Các bên liên quan)"),
    (340, 1030, DRV_F, DRV_S, "Driver (Động lực thúc đẩy)"),
    (620, 1030, ASM_F, ASM_S, "Assessment (Đánh giá hiện trạng)"),
    (930, 1030, GOL_F, GOL_S, "Goal (Mục tiêu kiến trúc)"),
    (1200, 1030, OUT_F, OUT_S, "Outcome (Kết quả đo lường)"),
    (1480, 1030, REQ_F, REQ_S, "Requirement (REQ-01..03)"),
]
for sx, sy, fl, st, lb in swatches:
    s.chamfer_rect(sx, sy - 10, 26, 20, cut=4, fill=fl, stroke=st, sw=1.4)
    s.text(sx + 34, sy, lb, size=11.5, anchor="start", fill="#1f2937")

# Relations row 2
s.line([(42, 1076), (110, 1076)], stroke="#4b5563", sw=1.5)
s.text(120, 1076, "Association (Gắn kết Stakeholder–Driver)", size=11.5, anchor="start")

s.line([(440, 1076), (508, 1076)], stroke="#1f2937", dash="6 3", marker="infl")
s.text(518, 1076, "Influence (+) (Tác động thúc đẩy mục tiêu)", size=11.5, anchor="start")

s.line([(850, 1076), (918, 1076)], stroke="#1f2937", dash="3 4", marker="real")
s.text(928, 1076, "Realization (Hiện thực hóa Goal / Outcome)", size=11.5, anchor="start")

s.text(1280, 1076, "Liên kết tầng dưới: REQ-01..03 → Business/Application (TV2) & Technology (TV3)",
       size=11.5, weight="600", fill="#0369A1", anchor="start")

s.save("../archimate_motivation.svg")
print("Generated archimate_motivation.svg")
