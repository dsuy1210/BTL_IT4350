# 🎓 BÀI TẬP LỚN: KIẾN TRÚC HỆ THỐNG THÔNG TIN VÀ ỨNG DỤNG (IT4350)
## Chủ đề VIII: Student 360 & Data Hub — Biến thể B: Cảnh báo nhanh

[![PR Validation CI](https://github.com/dsuy1210/BTL_IT4350/actions/workflows/pr-check.yml/badge.svg)](https://github.com/dsuy1210/BTL_IT4350/actions)
[![Branch Protection: Enforced](https://img.shields.io/badge/Branch%20Protection-Strict%20PR%20Only-red.svg)](CONTRIBUTING.md)
[![Team Size](https://img.shields.io/badge/Quy%20mô-3%20Thành%20viên-blue.svg)](#-phân-công-trách-nhiệm-3-nhánh-độc-lập)
[![Architecture](https://img.shields.io/badge/Kiến%20trúc-TOGAF%20%7C%20ArchiMate%20%7C%20C4-purple.svg)](#-cấu-trúc-thư-mục-dự-án)

---

## ⛔ QUY TẮC LÀM VIỆC BẮT BUỘC (GIT WORKFLOW)

> 🚨 **YÊU CẦU CỐT TỬ CỦA NHÓM TRƯỞNG:**
> 1. **TUYỆT ĐỐI KHÔNG PUSH TRỰC TIẾP LÊN NHÁNH `main`**.
> 2. Mọi thành viên khi thực hiện công việc **BẮT BUỘC PHẢI TẠO BRANCH RIÊNG** theo cú pháp:
>    - `feature/tv1-...` (Thành viên 1)
>    - `feature/tv2-...` (Thành viên 2)
>    - `feature/tv3-...` (Thành viên 3)
> 3. Sau khi hoàn thành, tạo **Pull Request (PR)** vào `main` và điền đầy đủ checklist.
> 4. **CHỈ KHI NHÓM TRƯỞNG REVIEW VÀ APPROVE THÌ CODE/DOC MỚI ĐƯỢC MERGE VÀO `main`**.
>
> 📖 *Xem hướng dẫn chi tiết quy trình Git và cấu hình bảo vệ nhánh tại:* [CONTRIBUTING.md](CONTRIBUTING.md)

---

## 📜 BƯỚC 0: "HỢP ĐỒNG CHUNG" (UNIVERSAL CONTRACT)

Để cả 3 thành viên làm việc song song độc lập **"Không ai phải đợi ai"**, toàn bộ tài liệu, sơ đồ BPMN, ArchiMate, ADR, Mock UI và Mock API dùng chính xác bộ danh pháp đã chốt cứng tại [docs/00_universal_contract.md](docs/00_universal_contract.md):

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                            4 NGUỒN ĐẦU VÀO (EXTERNAL)                         │
│  1. Admission System (Batch)         │  2. Career & Alumni System (Batch)     │
│  3. LMS System (Real-time Stream)    │  4. Grading System (Real-time CDC)     │
└──────────────────────────────────────┬───────────────────────────────────────┘
                                       │
                                       ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│                    5 THÀNH PHẦN LÕI (CORE APPLICATION SERVICES)               │
│  [SVC-01] Batch Ingestion Service       ─► Thu thập dữ liệu lô (Tuyển sinh/VL)│
│  [SVC-02] Stream Ingestion Gateway      ─► Nhận sự kiện thời gian thực (LMS) │
│  [SVC-03] Student 360 Profile Service   ─► Kho dữ liệu hồ sơ 360 trung tâm   │
│  [SVC-04] Fast Alerting Engine          ─► Đánh giá luật cảnh báo nhanh < 30s│
│  [SVC-05] Academic Portal & Notification─► Dashboard cố vấn & gửi thông báo  │
└──────────────────────────────────────┬───────────────────────────────────────┘
                                       │
                                       ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│                     6 ĐỐI TƯỢNG DỮ LIỆU CHUẨN (DATA OBJECTS)                 │
│  • Admission Record     • LMS Activity Log   • Grade Event                   │
│  • Employment Record    • Student 360 Profile• Academic Alert                │
└──────────────────────────────────────────────────────────────────────────────┘
```

### 3 Yêu Cầu Cốt Lõi Để Truy Vết (Traceability IDs):
- **`REQ-01`**: Tích hợp đa nguồn tạo hồ sơ Student 360 và hiển thị lên Dashboard.
- **`REQ-02` (Biến thể B - Luồng chính):** Phát hiện điểm kém / bỏ học LMS và phát cảnh báo học vụ thời gian thực (**SLA độ trễ < 30 giây**).
- **`REQ-03` (Biến thể B - Luồng ngoại lệ):** Chống trùng lặp sự kiện (Idempotency) và tự động thu hồi/hạ mức cảnh báo khi giảng viên điều chỉnh sửa lại điểm số.

---

## 👥 PHÂN CÔNG TRÁCH NHIỆM 3 NHÁNH ĐỘC LẬP

| Tiêu chí | 👤 Thành viên 1 (TV1)<br>**Quản trị, TOGAF & Chuyển đổi** | 👤 Thành viên 2 (TV2)<br>**Luồng Chính, Dữ liệu & Mock UI** | 👤 Thành viên 3 (TV3)<br>**Biến thể B, Hạ tầng & Mock API** |
|---|---|---|---|
| **Thư mục làm việc** | `docs/01_tv1_governance_togaf/` | `docs/02_tv2_core_student360/`<br>`mock-ui/` | `docs/03_tv3_realtime_alerting/`<br>`mock-api/` |
| **Phần Báo cáo phụ trách** | **Chương 1** (Bối cảnh, Tầm nhìn, Motivation)<br>**Chương 5** (Gap, Roadmap, Rủi ro, Truy vết) | **Chương 2** (Nghiệp vụ, Ứng dụng & Dữ liệu Student 360 + ADR 01) | **Chương 3** (Công nghệ Real-time)<br>**Chương 4** (Ngoại lệ + ADR 02 + Kiểm chứng) |
| **Sản phẩm bàn giao** | Ghép hoàn chỉnh Báo cáo 5 Chương (25-35 trang) | Giao diện Web Prototype Dashboard & Student 360 (`mock-ui/`) | Mock API Server & Test Suite kiểm chứng ngoại lệ (`mock-api/`) |

---

## 📂 CẤU TRÚC THƯ MỤC DỰ ÁN

```
BTL_IT4350/
├── .github/
│   ├── ISSUE_TEMPLATE/                 # Template giao việc cho TV1, TV2, TV3
│   ├── workflows/pr-check.yml          # GitHub Actions CI tự động kiểm tra cú pháp PR
│   └── pull_request_template.md        # Mẫu PR bắt buộc có checklist Hợp đồng chung
├── docs/
│   ├── 00_universal_contract.md        # Bước 0: Hợp đồng chung (Quy chuẩn danh pháp bất biến)
│   ├── 01_tv1_governance_togaf/        # Thư mục làm việc của Thành viên 1
│   │   ├── README.md
│   │   ├── 01_vision_motivation.md     # Bối cảnh, Giả định, Stakeholders, Motivation, Baseline
│   │   ├── 02_gap_roadmap.md           # Gap Analysis, Roadmap 3 Phase, ArchiMate Migration
│   │   ├── 03_risks_traceability.md    # Danh mục 07 Rủi ro & Ma trận truy vết REQ-01..03
│   │   └── diagrams/                   # File nguồn Archi (.archimate / .xml) & ảnh PNG xuất từ Archi
│   ├── 02_tv2_core_student360/         # Thư mục làm việc của Thành viên 2
│   │   ├── README.md
│   │   ├── 01_fr_bpmn_core.md          # Yêu cầu chức năng FR, BPMN 1 Luồng chính End-to-End
│   │   ├── 02_archimate_c4_schema.md   # ArchiMate Business/App, Cấu trúc Dữ liệu, Sơ đồ C4
│   │   ├── 03_adr_01_integration.md    # Quyết định ADR 01 (Batch ETL vs Hybrid Integration)
│   │   ├── schemas/                    # JSON Schema & dữ liệu mẫu hồ sơ Student 360
│   │   └── diagrams/                   # Sơ đồ BPMN 1, ArchiMate App, C4 Container
│   ├── 03_tv3_realtime_alerting/       # Thư mục làm việc của Thành viên 3
│   │   ├── README.md
│   │   ├── 01_nfr_bpmn_exception.md    # NFR-01..09, BPMN 2 Luồng ngoại lệ, danh sách TC-01..16
│   │   ├── 02_archimate_tech_infra.md  # ArchiMate Technology, Kafka topic, cơ chế Low-Latency
│   │   ├── 03_adr_02_rule_engine.md    # ADR 02 (Polling vs Stream Rule Engine) & kiểm chứng
│   │   ├── test_scenarios/             # Thư mục lưu kịch bản kiểm chứng ngoại lệ
│   │   └── diagrams/                   # BPMN 2, ArchiMate Technology (PNG/SVG + mã nguồn)
│   └── report/
│       └── REPORT_OUTLINE.md           # Dàn ý chi tiết ghép Báo cáo 5 Chương (25-35 trang)
├── mock-ui/                            # Prototype Web Dashboard & Fast Alerting (TV2)
│   ├── index.html                      # Mở trực tiếp bằng trình duyệt để demo
│   ├── style.css
│   ├── app.js                          # Xử lý tương tác, giả lập điểm kém & thu hồi
│   └── README.md
├── mock-api/                           # Prototype Mock API / Luồng ngoại lệ (TV3)
│   ├── server.py                       # Mock API (Python thuần): SVC-02, SVC-03, SVC-04 + phục vụ /ui/
│   ├── test_api.py                     # Chạy 18 kịch bản trong test_scenarios/
│   ├── ui_bridge.js                    # Nối Mock UI của TV2 với Mock API
│   ├── test_requests.http              # Request mẫu cho REST Client / Postman
│   └── README.md
├── .gitignore
├── CONTRIBUTING.md                     # Quy định nhánh Git, Pull Request & Phê duyệt
└── README.md                           # Tài liệu tổng quan dự án
```

---

## ⚡ HƯỚNG DẪN KHỞI CHẠY PROTOTYPE

### 1. Trải nghiệm Prototype Mock UI (TV2)
Không cần cài đặt bất cứ thư viện nào:
- Nhấp đúp chuột mở file [mock-ui/index.html](mock-ui/index.html) bằng bất kỳ trình duyệt nào.
- Hoặc chạy web server mini:
  ```bash
  cd mock-ui
  python -m http.server 8080
  ```
  Truy cập: `http://localhost:8080`

### 2. Prototype Mock API / Luồng ngoại lệ (TV3)
Chỉ cần Python 3, không cần `pip install`:
```bash
python mock-api/server.py          # khởi động Mock API ở cổng 8000
python mock-api/test_api.py        # chạy 18 kịch bản kiểm chứng (tự khởi động server nếu chưa chạy)
```
Chi tiết: [mock-api/README.md](mock-api/README.md).

### 3. Demo giao diện chạy cùng Mock API (khuyên dùng khi bảo vệ)
Khi `server.py` đang chạy, mở `http://localhost:8000/ui/`: giao diện của TV2 lấy cảnh báo thật từ Mock API và có thêm bảng điều khiển tình huống ngoại lệ của TV3.
