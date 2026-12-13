# 📘 THÀNH VIÊN 1: NHÁNH QUẢN TRỊ, TOGAF & CHUYỂN ĐỔI

- **Phần Báo cáo phụ trách:** **Chương 1** (Bối cảnh, Giả định, Stakeholders, ArchiMate Motivation, Vision & Baseline) và **Chương 5** (Gap Analysis, Roadmap 3 Giai đoạn, ArchiMate Migration, Rủi ro & Ma trận Truy vết) (~10 trang).
- **Quy ước chung bắt buộc:** Sử dụng chính xác tên 4 External Systems (`EXT-01..04`), 5 Core Services (`SVC-01..05`), 6 Data Objects (`DO-01..06`) và 3 Traceability IDs (`REQ-01..03`) đã chốt tại [`docs/00_universal_contract.md`](../00_universal_contract.md). Đồng bộ 100% với `FR-01..15`, `BR-01..04` và `ADR-01` của TV2.

---

## 📋 Danh Mục Sản Phẩm Bàn Giao Của TV1

| Hạng mục | Nội dung công việc | File bàn giao |
|:---:|:---|:---|
| **Hạng mục 1** | Bối cảnh tổ chức, 06 Giả định bảo toàn Biến thể B, Phân tích 05 Stakeholders, Baseline & Architecture Vision, 05 Nguyên tắc kiến trúc, ArchiMate Motivation Layer. | [`01_vision_motivation.md`](01_vision_motivation.md)<br>`diagrams/archimate_motivation.png`<br>`diagrams/student360_tv1_togaf.archimate` |
| **Hạng mục 2** | Đối chiếu Baseline/Target trên 4 miền TOGAF, Gap Analysis (`GAP-01..05`), Roadmap 3 Giai đoạn khớp `ADR-01`, ArchiMate Implementation & Migration. | [`02_gap_roadmap.md`](02_gap_roadmap.md)<br>`diagrams/archimate_migration.png`<br>`diagrams/student360_tv1_togaf.archimate` |
| **Hạng mục 3** | Danh mục 07 Rủi ro & Đối sách (`RSK-01..07`), Ma trận Truy vết xuyên mô hình (`REQ-01..03`), Phân tích tác động thay đổi giả định khi bảo vệ. | [`03_risks_traceability.md`](03_risks_traceability.md) |
| **Hạng mục 4** | Ghép bài của TV1, TV2, TV3 theo [`docs/report/REPORT_OUTLINE.md`](../report/REPORT_OUTLINE.md) thành Báo cáo hoàn chỉnh (25–35 trang) sau khi TV3 hoàn tất phần 3 & 4. | `../report/REPORT_OUTLINE.md` |

---

## 📁 Cấu Trúc Thư Mục
```
docs/01_tv1_governance_togaf/
├── README.md
├── 01_vision_motivation.md
├── 02_gap_roadmap.md
├── 03_risks_traceability.md
└── diagrams/
    ├── student360_tv1_togaf.archimate       # File nguồn Archi 5.x (mở trực tiếp trong Archi: Motivation, Migration, Bus/App, Technology)
    ├── student360_tv1_togaf_exchange.xml    # File Open Group ArchiMate 3.1 XML Exchange
    ├── archimate_motivation.png             # Ảnh xuất trực tiếp từ Archi 5.10 (View 1)
    ├── archimate_migration.png              # Ảnh xuất trực tiếp từ Archi 5.10 (View 2)
    └── src/
        ├── generate_archi_model.py          # Mã nguồn Python sinh .archimate
        └── export_exchange.py               # Sinh _exchange.xml từ cùng mô hình
```

## 🔁 Mở trong Archi & Sinh lại mô hình
- **Mở trực tiếp bằng phần mềm Archi:** File $\rightarrow$ Open $\rightarrow$ `docs/01_tv1_governance_togaf/diagrams/student360_tv1_togaf.archimate` (gồm 4 View: *01 - Motivation Layer*, *02 - Implementation & Migration Layer*, *03 - Business & Application Layer (Đồng bộ TV2)*, *04 - Technology Layer (Đồng bộ TV3)*).
- **Sinh lại file `.archimate` từ mã nguồn:**
```bash
cd docs/01_tv1_governance_togaf/diagrams/src
python generate_archi_model.py
python export_exchange.py      # cập nhật student360_tv1_togaf_exchange.xml cho khớp
```
