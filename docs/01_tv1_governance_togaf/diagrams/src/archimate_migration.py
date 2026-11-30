"""ArchiMate — Tầng Implementation & Migration (Plateaus, Gaps, Work Packages, Deliverables, 3 Phases).
Chạy: python archimate_migration.py
"""
from svgkit import Svg

W, H = 1780, 1140
s = Svg(W, H)

# ArchiMate Implementation & Migration palette
PLT_F, PLT_S = "#D1FAE5", "#047857"
PLT_BASE_F, PLT_BASE_S = "#F3F4F6", "#4B5563"
GAP_F, GAP_S = "#FEE2E2", "#DC2626"
WP_F, WP_S = "#FFEDD5", "#C2410C"
DEL_F, DEL_S = "#FEF3C7", "#B45309"

s.defs.append(
    '<marker id="trig" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto">'
    '<path d="M0,0 L10,5 L0,10 z" fill="#1f2937"/></marker>'
    '<marker id="real" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="12" markerHeight="12" orient="auto">'
    '<path d="M1,1 L11,6 L1,11 z" fill="#ffffff" stroke="#1f2937" stroke-width="1.4"/></marker>'
)

# Header
s.text(30, 24, "ArchiMate — Tầng Implementation & Migration (Lộ trình Chuyển đổi 3 Giai đoạn)", size=20, weight="700", anchor="start")
s.text(30, 50, "Chuyển đổi từ Hiện trạng rời rạc (Baseline) → Phase 1 (Batch 360) → Phase 2 (Stream Fast Alerting - Biến thể B) → Target Student 360 Hub",
       size=13, fill="#4b5563", anchor="start")

# Outer Frame
s.rect(20, 72, W - 40, 888, fill="#F8FAFC", stroke="#0F766E", sw=1.5, rx=8, dash="8 5")
s.text(36, 90, "IMPLEMENTATION & MIGRATION LAYER (Plateaus, Gaps, Work Packages & Deliverables)",
       size=13, weight="700", fill="#0F766E", anchor="start")


def plateau(x, y, w, h, code, title, bullets, is_base=False):
    fl, st = (PLT_BASE_F, PLT_BASE_S) if is_base else (PLT_F, PLT_S)
    s.rect(x, y, w, h, fill=fl, stroke=st, sw=1.8, rx=4)
    # Plateau stacked-plates badge top-right
    s.rect(x + w - 30, y + 10, 18, 4, fill="#fff", stroke=st, sw=1.1)
    s.rect(x + w - 30, y + 16, 18, 4, fill="#fff", stroke=st, sw=1.1)
    s.rect(x + w - 30, y + 22, 18, 4, fill="#fff", stroke=st, sw=1.1)
    s.text(x + 14, y + 18, code, size=11, weight="700", fill=st, anchor="start")
    s.text(x + 14, y + 40, title, size=13.5, weight="700", fill="#111827", anchor="start")
    s.line([(x + 12, y + 56), (x + w - 12, y + 56)], stroke=st, sw=0.9, dash="3 2")
    for idx, b in enumerate(bullets):
        s.text(x + 14, y + 78 + idx * 28, f"• {b}", size=11.5, fill="#1f2937", anchor="start", max_chars=int((w - 28) / 6.3), lh=14)


def gap_box(cx, y, w, h, code, desc):
    x = cx - w / 2
    s.rect(x, y, w, h, fill=GAP_F, stroke=GAP_S, sw=1.5, rx=6, dash="5 3")
    s.text(x + 12, y + 16, code, size=11, weight="700", fill=GAP_S, anchor="start")
    s.text(cx, y + h / 2 + 8, desc, size=11.5, weight="600", fill="#7F1D1D", max_chars=int((w - 20) / 6.5), lh=15)


def work_pkg(x, y, w, h, code, title, desc):
    s.rect(x, y, w, h, fill=WP_F, stroke=WP_S, sw=1.6, rx=14)
    s.text(x + 14, y + 16, code, size=10.5, weight="700", fill=WP_S, anchor="start")
    s.text(x + 14, y + 36, title, size=12.5, weight="700", fill="#111827", anchor="start")
    s.text(x + 14, y + 66, desc, size=11, fill="#374151", anchor="start", max_chars=int((w - 26) / 6.2), lh=14)


def deliv(x, y, w, h, code, desc):
    s.deliverable_shape(x, y, w, h, fill=DEL_F, stroke=DEL_S, sw=1.6)
    s.text(x + 14, y + 16, code, size=10.5, weight="700", fill="#92400E", anchor="start")
    s.text(x + 14, y + 48, desc, size=11.5, weight="600", fill="#1f2937", anchor="start", max_chars=int((w - 26) / 6.4), lh=15)


# ---- ROW 1: PLATEAUS (y = 112..276)
Y_P, H_P = 112, 164
plateau(40, Y_P, 355, H_P, "PLT-0 · Baseline Plateau", "Hiện trạng Phân mảnh (As-Is)",
        ["4 hệ thống rời rạc (EXT-01..04)",
         "Đồng bộ Excel cuối kỳ thủ công",
         "Không có Hồ sơ 360 & Cảnh báo sớm"], is_base=True)

plateau(470, Y_P, 380, H_P, "PLT-1 · Transition Plateau 1", "Phase 1: Batch Data Hub",
        ["Triển khai SVC-01 & SVC-03 Hub",
         "Nạp DO-01 Admission + snapshot điểm",
         "Portal SVC-05 tra cứu cơ bản (REQ-01)"])

plateau(925, Y_P, 390, H_P, "PLT-2 · Transition Plateau 2", "Phase 2: Real-time Fast Alerting",
        ["Triển khai SVC-02 (Kafka + Redis)",
         "SVC-04 Fast Alerting (< 30s SLA)",
         "Lọc trùng & thu hồi điểm (REQ-02,03)"])

plateau(1390, Y_P, 350, H_P, "PLT-3 · Target Plateau", "Phase 3: Full Student 360 (To-Be)",
        ["Tích hợp EXT-02 Việc làm (DO-04)",
         "Khép kín 4 nguồn & đối soát tự động",
         "Đáp ứng trọn vẹn REQ-01..03 & RBAC"])

# Plateau Triggering arrows
s.line([(395, Y_P + H_P / 2), (470, Y_P + H_P / 2)], stroke="#1f2937", sw=1.8, marker="trig")
s.line([(850, Y_P + H_P / 2), (925, Y_P + H_P / 2)], stroke="#1f2937", sw=1.8, marker="trig")
s.line([(1315, Y_P + H_P / 2), (1390, Y_P + H_P / 2)], stroke="#1f2937", sw=1.8, marker="trig")

# ---- ROW 2: GAPS (y = 326..420)
Y_G, H_G = 326, 94
gaps = [
    (205, 310, "GAP-01 · Data & Ingestion", "Thiếu thu thập lô tự động & chuẩn hóa student_id (EXT-01, EXT-02)"),
    (545, 310, "GAP-02 · Master Data Hub", "Thiếu kho dữ liệu tổng hợp & API hồ sơ 360 (SVC-03, DO-05)"),
    (890, 320, "GAP-03 · Streaming Gateway", "Thiếu kênh nhận sự kiện tức thì & lọc trùng Idempotency (SVC-02)"),
    (1245, 320, "GAP-04 · Real-time Rules", "Thiếu động cơ luật < 30s & thu hồi cảnh báo khi sửa điểm (SVC-04)"),
    (1585, 300, "GAP-05 · Portal & RBAC", "Thiếu Dashboard realtime, thông báo đa kênh & phân quyền (SVC-05)"),
]
for cx_, w_, cd, ds in gaps:
    gap_box(cx_, Y_G, w_, H_G, cd, ds)

# Connect Gaps to Plateaus above (Association dashed)
s.line([(205, Y_G), (205, Y_P + H_P)], stroke="#6B7280", sw=1.2, dash="3 3")
s.line([(545, Y_G), (545, Y_P + H_P)], stroke="#6B7280", sw=1.2, dash="3 3")
s.line([(890, Y_G), (890, 298), (1030, 298), (1030, Y_P + H_P)], stroke="#6B7280", sw=1.2, dash="3 3")
s.line([(1245, Y_G), (1245, Y_P + H_P)], stroke="#6B7280", sw=1.2, dash="3 3")
s.line([(1585, Y_G), (1585, Y_P + H_P)], stroke="#6B7280", sw=1.2, dash="3 3")

# ---- ROW 3: 3 PHASES (WORK PACKAGES & DELIVERABLES) (y = 468..942)
# Phase 1 container
s.rect(40, 468, 520, 474, fill="#FFF7ED", stroke="#EA580C", sw=1.4, rx=8)
s.text(58, 490, "PHASE 1: Nền tảng Batch & Student 360 (REQ-01)", size=13, weight="700", fill="#9A3412", anchor="start")
work_pkg(62, 514, 476, 114, "WP-01 · Work Package", "Xây dựng SVC-01 Batch Ingestion & Chuẩn hóa ID",
         "Nạp lô EXT-01 Admission System (DO-01), làm sạch & ánh xạ khóa student_id duy nhất (lấp GAP-01).")
work_pkg(62, 646, 476, 114, "WP-02 · Work Package", "Xây dựng SVC-03 Student 360 Hub & Portal v1",
         "Thiết lập PostgreSQL Master DB (DO-05), API tra cứu 360 & phân quyền RBAC FR-15 (lấp GAP-02, GAP-05).")
deliv(62, 796, 476, 124, "DEL-01 · Deliverable (Phase 1)",
      "• Schema Student 360 (DO-05) & Pipeline nạp DO-01\n• Cổng tra cứu Portal cơ bản cho Cố vấn / Đào tạo\n• Tài liệu kiểm thử tích hợp Batch REQ-01")

# Phase 2 container
s.rect(590, 468, 600, 474, fill="#FFF7ED", stroke="#EA580C", sw=1.4, rx=8)
s.text(608, 490, "PHASE 2: Luồng Real-time & Cảnh báo nhanh — Biến thể B (REQ-02, REQ-03)", size=13, weight="700", fill="#9A3412", anchor="start")
work_pkg(612, 514, 556, 86, "WP-03 · Work Package", "Triển khai SVC-02 Stream Gateway (Kafka + Redis)",
         "CDC Grading (DO-03), Webhook LMS (DO-02), kiểm tra Idempotency Key chống trùng (lấp GAP-03).")
work_pkg(612, 614, 556, 86, "WP-04 · Work Package", "Xây dựng SVC-04 Fast Alerting Engine (< 30s SLA)",
         "Luật in-memory BR-01..04, sinh DO-06 Academic Alert & thu hồi REVOKED khi sửa điểm (lấp GAP-04).")
work_pkg(612, 714, 556, 86, "WP-05 · Work Package", "Hoàn thiện SVC-05 WebSocket Push & Đa kênh",
         "Đẩy pop-up realtime lên Dashboard, gửi email nhắc sinh viên & gom nhóm chống bão cảnh báo (FR-11,12).")
deliv(612, 822, 556, 102, "DEL-02 · Deliverable (Phase 2)",
      "• Sơ đồ BPMN 1 & 2, Mock UI (TV2) & Mock API kiểm chứng ngoại lệ (TV3)\n• Báo cáo đo đạc độ trễ thực tế (< 30s SLA) & xử lý sửa điểm REVOKED")

# Phase 3 container
s.rect(1220, 468, 520, 474, fill="#FFF7ED", stroke="#EA580C", sw=1.4, rx=8)
s.text(1238, 490, "PHASE 3: Tích hợp Việc làm & Tối ưu vận hành", size=13, weight="700", fill="#9A3412", anchor="start")
work_pkg(1242, 514, 476, 114, "WP-06 · Work Package", "Tích hợp EXT-02 Career & Alumni & Đối soát Batch–Stream",
         "Nạp hồ sơ việc làm (DO-04) vào Student 360 qua SVC-01; đối soát dữ liệu hằng đêm giữa nhánh Batch & Stream.")
work_pkg(1242, 646, 476, 114, "WP-07 · Work Package", "Kiểm thử tải cao điểm, Audit bảo mật & Bàn giao",
         "Stress test 5.000 điểm thi đồng thời, rà soát bảo mật phân quyền FR-15 & hoàn thiện quy trình ứng phó sự cố.")
deliv(1242, 796, 476, 124, "DEL-03 · Deliverable (Phase 3)",
      "• Hồ sơ Student 360 khép kín 4 nguồn (EXT-01..04)\n• Báo cáo kiểm thử chịu tải & kiểm toán an toàn dữ liệu\n• Sổ tay vận hành & Danh mục Rủi ro (06–08 rủi ro)")

# Realization arrows from Phases UP to Plateaus (routed cleanly through channels between Gap boxes!)
s.line([(300, 468), (300, 444), (715, 444), (715, Y_P + H_P)], stroke="#047857", sw=1.5, dash="3 4", marker="real")
s.line([(890, 468), (890, 444), (1067, 444), (1067, Y_P + H_P)], stroke="#047857", sw=1.5, dash="3 4", marker="real")
s.line([(1480, 468), (1480, 444), (1420, 444), (1420, Y_P + H_P)], stroke="#047857", sw=1.5, dash="3 4", marker="real")

# Realization from Work Packages down to Deliverables
s.line([(300, 760), (300, 796)], stroke="#9A3412", sw=1.3, dash="3 3", marker="real")
s.line([(890, 800), (890, 822)], stroke="#9A3412", sw=1.3, dash="3 3", marker="real")
s.line([(1480, 760), (1480, 796)], stroke="#9A3412", sw=1.3, dash="3 3", marker="real")

# ---- BOTTOM LEGEND (y = 978..1118)
s.rect(20, 978, W - 40, 140, fill="#ffffff", stroke="#9ca3af", sw=1.2, rx=8)
s.text(42, 1000, "Chú giải Ký hiệu & Quan hệ ArchiMate (Implementation & Migration Layer)", size=13, weight="700", anchor="start")

# Swatches
s.rect(42, 1020, 26, 20, fill=PLT_BASE_F, stroke=PLT_BASE_S, sw=1.4, rx=3)
s.text(76, 1030, "Baseline Plateau (Hiện trạng)", size=11.5, anchor="start")

s.rect(310, 1020, 26, 20, fill=PLT_F, stroke=PLT_S, sw=1.4, rx=3)
s.text(344, 1030, "Transition / Target Plateau (Trạng thái đích)", size=11.5, anchor="start")

s.rect(670, 1020, 26, 20, fill=GAP_F, stroke=GAP_S, sw=1.4, rx=3, dash="4 2")
s.text(704, 1030, "Gap (Khoảng cách cần lấp)", size=11.5, anchor="start")

s.rect(960, 1020, 26, 20, fill=WP_F, stroke=WP_S, sw=1.4, rx=7)
s.text(994, 1030, "Work Package (Gói công việc)", size=11.5, anchor="start")

s.deliverable_shape(1260, 1020, 28, 22, fill=DEL_F, stroke=DEL_S, sw=1.4)
s.text(1296, 1030, "Deliverable (Sản phẩm bàn giao)", size=11.5, anchor="start")

# Relations row 2
s.line([(42, 1076), (110, 1076)], stroke="#1f2937", sw=1.7, marker="trig")
s.text(120, 1076, "Triggering (Chuyển tiếp tuần tự giữa các Plateau)", size=11.5, anchor="start")

s.line([(500, 1076), (568, 1076)], stroke="#047857", sw=1.4, dash="3 4", marker="real")
s.text(578, 1076, "Realization (Gói công việc hiện thực hóa Plateau / Deliverable)", size=11.5, anchor="start")

s.line([(1040, 1076), (1108, 1076)], stroke="#6B7280", sw=1.3, dash="3 3")
s.text(1118, 1076, "Association (Gắn kết Gap với Plateau chuyển đổi)", size=11.5, anchor="start")

s.save("../archimate_migration.svg")
print("Generated archimate_migration.svg")
