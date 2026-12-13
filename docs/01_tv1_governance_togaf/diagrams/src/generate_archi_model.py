"""Sinh file mô hình chuẩn Archi 5.x (.archimate) gồm 4 View đồng bộ toàn bộ kiến trúc:
  1. 01 - Motivation Layer (TV1)
  2. 02 - Implementation & Migration Layer (TV1)
  3. 03 - Business & Application Layer (Đồng bộ TV2)
  4. 04 - Technology Layer (Đồng bộ TV3)

Chạy: python generate_archi_model.py   (sau đó python export_exchange.py để cập nhật file _exchange.xml)
Phần tử / quan hệ / hình thêm sau đợt 3 dùng id cố định để không làm lệch id tự sinh của phần cũ.
Sau đó mở trực tiếp file ../student360_tv1_togaf.archimate bằng phần mềm Archi!
"""
from xml.sax.saxutils import escape
import os


def xml_attr(s):
    return escape(str(s), {'"': '&quot;'}).replace('\n', '&#xA;')


class ArchiBuilder:
    def __init__(self, model_name="Student 360 & Data Hub (Biến thể B - IT4350)"):
        self.model_name = model_name
        self.folders = {
            "strategy": [],
            "business": [],
            "application": [],
            "technology": [],
            "motivation": [],
            "implementation_migration": [],
            "other": [],
        }
        self.relations = []
        self.views = []
        self._id_counter = 100

    def next_id(self, prefix="id"):
        self._id_counter += 1
        return f"{prefix}_{self._id_counter:04d}"

    def add_element(self, folder_key, xsi_type, name, elem_id=None, doc=""):
        eid = elem_id or self.next_id("el")
        self.folders[folder_key].append({
            "id": eid,
            "xsi_type": xsi_type,
            "name": name,
            "doc": doc,
        })
        return eid

    def add_relation(self, xsi_type, source_id, target_id, name="", strength=None, access_type=None, rel_id=None):
        rid = rel_id or self.next_id("rel")
        self.relations.append({
            "id": rid,
            "xsi_type": xsi_type,
            "source": source_id,
            "target": target_id,
            "name": name,
            "strength": strength,
            "access_type": access_type,
        })
        return rid

    def to_xml(self):
        lines = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            f'<archimate:model xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
            f'xmlns:archimate="http://www.archimatetool.com/archimate" '
            f'name="{xml_attr(self.model_name)}" id="m_student360_btl" version="5.0.0">',
        ]
        folder_meta = [
            ("Strategy", "f_strat", "strategy"),
            ("Business", "f_bus", "business"),
            ("Application", "f_app", "application"),
            ("Technology & Physical", "f_tech", "technology"),
            ("Motivation", "f_mot", "motivation"),
            ("Implementation & Migration", "f_mig", "implementation_migration"),
            ("Other", "f_oth", "other"),
        ]
        for fname, fid, fkey in folder_meta:
            items = self.folders[fkey]
            efname = xml_attr(fname)
            if not items:
                lines.append(f'  <folder name="{efname}" id="{fid}" type="{fkey}"/>')
            else:
                lines.append(f'  <folder name="{efname}" id="{fid}" type="{fkey}">')
                for el in items:
                    if el["doc"]:
                        lines.append(f'    <element xsi:type="archimate:{el["xsi_type"]}" name="{xml_attr(el["name"])}" id="{el["id"]}">')
                        lines.append(f'      <documentation>{escape(el["doc"])}</documentation>')
                        lines.append('    </element>')
                    else:
                        lines.append(f'    <element xsi:type="archimate:{el["xsi_type"]}" name="{xml_attr(el["name"])}" id="{el["id"]}"/>')
                lines.append('  </folder>')

        lines.append('  <folder name="Relations" id="f_rel" type="relations">')
        for r in self.relations:
            attrs = [
                f'xsi:type="archimate:{r["xsi_type"]}"',
                f'id="{r["id"]}"',
                f'source="{r["source"]}"',
                f'target="{r["target"]}"',
            ]
            if r["name"]:
                attrs.append(f'name="{xml_attr(r["name"])}"')
            if r["strength"] is not None:
                attrs.append(f'strength="{xml_attr(r["strength"])}"')
            if r["access_type"] is not None:
                attrs.append(f'accessType="{r["access_type"]}"')
            lines.append(f'    <element {" ".join(attrs)}/>')
        lines.append('  </folder>')

        lines.append('  <folder name="Views" id="f_views" type="diagrams">')
        for v in self.views:
            lines.append(v.to_xml(indent="    "))
        lines.append('  </folder>')
        lines.append('</archimate:model>')
        return "\n".join(lines)


class ArchiView:
    def __init__(self, builder, name, view_id):
        self.builder = builder
        self.name = name
        self.id = view_id
        self.children = []
        self.node_by_id = {}
        self.connections_by_target = {}

    def _abs_origin(self, parent_id):
        if not parent_id:
            return 0, 0
        p = self.node_by_id[parent_id]
        return p["abs_x"], p["abs_y"]

    def add_group(self, name, x, y, w, h, fill="#f8fafc", line_color="#94a3b8", text_align=1, parent_id=None, group_id=None):
        gid = group_id or self.builder.next_id("grp")
        px, py = self._abs_origin(parent_id)
        node = {
            "kind": "Group",
            "id": gid,
            "name": name,
            "x": x, "y": y, "w": w, "h": h,
            "abs_x": px + x, "abs_y": py + y,
            "fillColor": fill,
            "lineColor": line_color,
            "textAlignment": text_align,
            "children": [],
            "connections": [],
        }
        if parent_id:
            self.node_by_id[parent_id]["children"].append(node)
        else:
            self.children.append(node)
        self.node_by_id[gid] = node
        return gid

    def add_note(self, content, x, y, w, h, fill="#fefce8", line_color="#ca8a04", parent_id=None):
        nid = self.builder.next_id("note")
        px, py = self._abs_origin(parent_id)
        node = {
            "kind": "Note",
            "id": nid,
            "content": content,
            "x": x, "y": y, "w": w, "h": h,
            "abs_x": px + x, "abs_y": py + y,
            "fillColor": fill,
            "lineColor": line_color,
            "textAlignment": 1,
            "children": [],
            "connections": [],
        }
        if parent_id:
            self.node_by_id[parent_id]["children"].append(node)
        else:
            self.children.append(node)
        self.node_by_id[nid] = node
        return nid

    def add_obj(self, elem_id, x, y, w, h, fill=None, line_color=None, parent_id=None, obj_id=None):
        oid = obj_id or self.builder.next_id("dobj")
        px, py = self._abs_origin(parent_id)
        node = {
            "kind": "DiagramObject",
            "id": oid,
            "elem_id": elem_id,
            "x": x, "y": y, "w": w, "h": h,
            "abs_x": px + x, "abs_y": py + y,
            "fillColor": fill,
            "lineColor": line_color,
            "children": [],
            "connections": [],
        }
        if parent_id:
            self.node_by_id[parent_id]["children"].append(node)
        else:
            self.children.append(node)
        self.node_by_id[oid] = node
        return oid

    def center(self, obj_id):
        n = self.node_by_id[obj_id]
        return n["abs_x"] + n["w"] / 2, n["abs_y"] + n["h"] / 2

    def connect(self, rel_id, src_obj_id, tgt_obj_id, waypoints=None, line_color=None, text_pos=1, conn_id=None):
        """Kết nối 2 DiagramObject với waypoints là tọa độ tuyệt đối (x, y) trên canvas."""
        cid = conn_id or self.builder.next_id("conn")
        bendpoints = []
        if waypoints:
            sx_c, sy_c = self.center(src_obj_id)
            tx_c, ty_c = self.center(tgt_obj_id)
            for bx, by in waypoints:
                bendpoints.append((bx - sx_c, by - sy_c, bx - tx_c, by - ty_c))

        self.node_by_id[src_obj_id]["connections"].append({
            "id": cid,
            "rel_id": rel_id,
            "source": src_obj_id,
            "target": tgt_obj_id,
            "bendpoints": bendpoints,
            "lineColor": line_color,
            "textPosition": text_pos,
        })
        self.connections_by_target.setdefault(tgt_obj_id, []).append(cid)
        return cid

    def _node_xml(self, node, indent):
        out = []
        tc_list = self.connections_by_target.get(node["id"], [])
        tc_attr = f' targetConnections="{" ".join(tc_list)}"' if tc_list else ""
        fc_attr = f' fillColor="{node["fillColor"]}"' if node.get("fillColor") else ""
        lc_attr = f' lineColor="{node["lineColor"]}"' if node.get("lineColor") else ""

        if node["kind"] == "Group":
            out.append(f'{indent}<child xsi:type="archimate:Group" id="{node["id"]}" name="{xml_attr(node["name"])}" '
                       f'textAlignment="{node["textAlignment"]}"{fc_attr}{lc_attr}{tc_attr}>')
            out.append(f'{indent}  <bounds x="{int(node["x"])}" y="{int(node["y"])}" width="{int(node["w"])}" height="{int(node["h"])}"/>')
            for ch in node["children"]:
                out.extend(self._node_xml(ch, indent + "  "))
            for conn in node["connections"]:
                out.extend(self._conn_xml(conn, indent + "  "))
            out.append(f'{indent}</child>')
        elif node["kind"] == "Note":
            out.append(f'{indent}<child xsi:type="archimate:Note" id="{node["id"]}" textAlignment="{node["textAlignment"]}"{fc_attr}{lc_attr}>')
            out.append(f'{indent}  <bounds x="{int(node["x"])}" y="{int(node["y"])}" width="{int(node["w"])}" height="{int(node["h"])}"/>')
            out.append(f'{indent}  <content>{escape(node["content"])}</content>')
            out.append(f'{indent}</child>')
        else:
            out.append(f'{indent}<child xsi:type="archimate:DiagramObject" id="{node["id"]}"{fc_attr}{lc_attr}{tc_attr} archimateElement="{node["elem_id"]}">')
            out.append(f'{indent}  <bounds x="{int(node["x"])}" y="{int(node["y"])}" width="{int(node["w"])}" height="{int(node["h"])}"/>')
            for ch in node["children"]:
                out.extend(self._node_xml(ch, indent + "  "))
            for conn in node["connections"]:
                out.extend(self._conn_xml(conn, indent + "  "))
            out.append(f'{indent}</child>')
        return out

    def _conn_xml(self, conn, indent):
        lc = f' lineColor="{conn["lineColor"]}"' if conn.get("lineColor") else ""
        tp = f' textPosition="{conn["textPosition"]}"' if conn.get("textPosition") is not None else ""
        tag = (f'{indent}<sourceConnection xsi:type="archimate:Connection" id="{conn["id"]}" '
               f'source="{conn["source"]}" target="{conn["target"]}" archimateRelationship="{conn["rel_id"]}"{lc}{tp}')
        if not conn["bendpoints"]:
            return [tag + "/>"]
        out = [tag + ">"]
        for sx, sy, ex, ey in conn["bendpoints"]:
            out.append(f'{indent}  <bendpoint startX="{int(sx)}" startY="{int(sy)}" endX="{int(ex)}" endY="{int(ey)}"/>')
        out.append(f'{indent}</sourceConnection>')
        return out

    def to_xml(self, indent="    "):
        out = [f'{indent}<element xsi:type="archimate:ArchimateDiagramModel" name="{xml_attr(self.name)}" id="{self.id}">']
        for ch in self.children:
            out.extend(self._node_xml(ch, indent + "  "))
        out.append(f'{indent}</element>')
        return "\n".join(out)


def build_model():
    m = ArchiBuilder()

    # =========================================================================
    # 1. MOTIVATION ELEMENTS (TV1)
    # =========================================================================
    stk1 = m.add_element("motivation", "Stakeholder", "STK-01: Ban Giám hiệu\n(Executive Board)", "stk_01")
    stk2 = m.add_element("motivation", "Stakeholder", "STK-02: Phòng Đào tạo\n(Academic Affairs)", "stk_02")
    stk3 = m.add_element("motivation", "Stakeholder", "STK-03: Cố vấn học tập\n(Academic Advisor)", "stk_03")
    stk4 = m.add_element("motivation", "Stakeholder", "STK-04: Giảng viên\n(Lecturer)", "stk_04")
    stk5 = m.add_element("motivation", "Stakeholder", "STK-05: Sinh viên\n(Student)", "stk_05")

    drv1 = m.add_element("motivation", "Driver", "DRV-01: Chuyển đổi số quản trị đại học & nâng cao chất lượng đào tạo", "drv_01")
    drv2 = m.add_element("motivation", "Driver", "DRV-02: Giảm tỷ lệ cảnh báo học vụ, nợ tín chỉ & thôi học", "drv_02")
    drv3 = m.add_element("motivation", "Driver", "DRV-03: Nhu cầu giám sát toàn diện & cảnh báo sớm tức thì (Biến thể B)", "drv_03")

    asm1 = m.add_element("motivation", "Assessment", "ASM-01: Dữ liệu phân mảnh 4 nguồn (EXT-01..04); đồng bộ Excel cuối kỳ, sai lệch định danh", "asm_01")
    asm2 = m.add_element("motivation", "Assessment", "ASM-02: Phát hiện nguy cơ quá muộn; dễ phát cảnh báo trùng hoặc sai khi giảng viên sửa điểm", "asm_02")

    gol1 = m.add_element("motivation", "Goal", "GOL-01: Hợp nhất hồ sơ Student 360 (Single Source of Truth) từ 4 nguồn dữ liệu", "gol_01")
    gol2 = m.add_element("motivation", "Goal", "GOL-02: Chủ động phát hiện nguy cơ học vụ tức thì với độ trễ cảnh báo < 30 giây", "gol_02")
    gol3 = m.add_element("motivation", "Goal", "GOL-03: Bảo đảm độ tin cậy cảnh báo (lọc trùng/thu hồi) & an toàn dữ liệu theo vai trò", "gol_03")

    out1 = m.add_element("motivation", "Outcome", "OUT-01: Hồ sơ 360 duy nhất theo student_id & Dashboard toàn trường (SVC-01,03,05)", "out_01")
    out2 = m.add_element("motivation", "Outcome", "OUT-02: Giảm độ trễ phát hiện điểm kém / bỏ LMS từ cuối kỳ xuống < 30 giây (SVC-02,04,05)", "out_02")
    out3 = m.add_element("motivation", "Outcome", "OUT-03: 100% lọc trùng Idempotency, thu hồi cảnh báo khi sửa điểm & RBAC (FR-15)", "out_03")

    prn1 = m.add_element("motivation", "Principle", "PRN-01: Single Source of Truth theo student_id", "prn_01")
    prn2 = m.add_element("motivation", "Principle", "PRN-02: Fit-for-Purpose Ingestion (Batch & Stream)", "prn_02")
    prn3 = m.add_element("motivation", "Principle", "PRN-03: Event-Driven & In-Memory cho Luồng Nóng", "prn_03")
    prn4 = m.add_element("motivation", "Principle", "PRN-04: Idempotency & Event Versioning bắt buộc", "prn_04")
    prn5 = m.add_element("motivation", "Principle", "PRN-05: Privacy & Least Privilege by Design (RBAC)", "prn_05")

    req1 = m.add_element("motivation", "Requirement", "REQ-01: Tích hợp đa nguồn (EXT-01..04) tạo Student 360 Profile & Dashboard (FR-01..06, FR-13, FR-15)", "req_01")
    req2 = m.add_element("motivation", "Requirement", "REQ-02 (Biến thể B - Chính): Phát hiện điểm kém / bỏ LMS & phát Academic Alert < 30s (BR-01..04, FR-07..11)", "req_02")
    req3 = m.add_element("motivation", "Requirement", "REQ-03 (Biến thể B - Ngoại lệ): Chống trùng lặp (Idempotency) & tự động thu hồi khi sửa điểm (FR-12)", "req_03")

    # =========================================================================
    # 2. IMPLEMENTATION & MIGRATION ELEMENTS (TV1)
    # =========================================================================
    plt0 = m.add_element("implementation_migration", "Plateau", "PLT-0 Baseline: 4 nguồn rời rạc (EXT-01..04), Excel cuối kỳ thủ công", "plt_0")
    plt1 = m.add_element("implementation_migration", "Plateau", "PLT-1 Transition 1 (Phase 1): Batch Data Hub (SVC-01, SVC-03, SVC-05 v1)", "plt_1")
    plt2 = m.add_element("implementation_migration", "Plateau", "PLT-2 Transition 2 (Phase 2): Real-time Fast Alerting (SVC-02, SVC-04 < 30s)", "plt_2")
    plt3 = m.add_element("implementation_migration", "Plateau", "PLT-3 Target (Phase 3): Full Student 360 Hub (4 nguồn, đối soát & tối ưu)", "plt_3")

    gap1 = m.add_element("implementation_migration", "Gap", "GAP-01: Thiếu nạp lô tự động & chuẩn hóa student_id", "gap_1")
    gap2 = m.add_element("implementation_migration", "Gap", "GAP-02: Thiếu kho tổng hợp & API Student 360 (DO-05)", "gap_2")
    gap3 = m.add_element("implementation_migration", "Gap", "GAP-03: Thiếu Stream Gateway & lọc trùng Idempotency", "gap_3")
    gap4 = m.add_element("implementation_migration", "Gap", "GAP-04: Thiếu Engine luật < 30s & thu hồi sửa điểm", "gap_4")
    gap5 = m.add_element("implementation_migration", "Gap", "GAP-05: Thiếu Portal realtime, thông báo & RBAC", "gap_5")

    wp1 = m.add_element("implementation_migration", "WorkPackage", "WP-01: Xây dựng SVC-01 Batch Ingestion & chuẩn hóa student_id (EXT-01)", "wp_1")
    wp2 = m.add_element("implementation_migration", "WorkPackage", "WP-02: Xây dựng SVC-03 Student 360 Hub & Portal v1 (RBAC FR-15)", "wp_2")
    wp3 = m.add_element("implementation_migration", "WorkPackage", "WP-03: Triển khai SVC-02 Stream Gateway (Kafka, CDC/Webhook, Redis)", "wp_3")
    wp4 = m.add_element("implementation_migration", "WorkPackage", "WP-04: Xây dựng SVC-04 Fast Alerting Engine (BR-01..04, < 30s, REVOKED)", "wp_4")
    wp5 = m.add_element("implementation_migration", "WorkPackage", "WP-05: Hoàn thiện SVC-05 WebSocket Push, Pop-up & gom nhóm cảnh báo", "wp_5")
    wp6 = m.add_element("implementation_migration", "WorkPackage", "WP-06: Tích hợp EXT-02 Career & Alumni & đối soát Batch-Stream", "wp_6")
    wp7 = m.add_element("implementation_migration", "WorkPackage", "WP-07: Kiểm thử tải 5.000 điểm, Audit bảo mật & chuyển giao vận hành", "wp_7")

    del1 = m.add_element("implementation_migration", "Deliverable", "DEL-01: Schema DO-05, Pipeline Batch & Portal tra cứu cơ bản (REQ-01)", "del_1")
    del2 = m.add_element("implementation_migration", "Deliverable", "DEL-02: BPMN 1 & 2, Mock UI (TV2) & Mock API kiểm chứng ngoại lệ (TV3)", "del_2")
    del3 = m.add_element("implementation_migration", "Deliverable", "DEL-03: Hồ sơ 360 đủ 4 nguồn, Báo cáo kiểm tải & Danh mục Rủi ro (RSK-01..07)", "del_3")

    # =========================================================================
    # 3. BUSINESS & APPLICATION ELEMENTS (Đồng bộ TV2)
    # =========================================================================
    ba_bgh = m.add_element("business", "BusinessActor", "Ban Giám hiệu", "ba_bgh")
    ba_gv = m.add_element("business", "BusinessActor", "Giảng viên", "ba_gv")
    ba_cv = m.add_element("business", "BusinessActor", "Cố vấn học tập", "ba_cv")
    ba_sv = m.add_element("business", "BusinessActor", "Sinh viên", "ba_sv")

    bs_rep = m.add_element("business", "BusinessService", "Dịch vụ Báo cáo Đào tạo", "bs_rep")
    bs_alt = m.add_element("business", "BusinessService", "Dịch vụ Cảnh báo Tức thì", "bs_alt")
    bs_360 = m.add_element("business", "BusinessService", "Dịch vụ Tra cứu Hồ sơ Sinh viên 360", "bs_360")

    bp_sync = m.add_element("business", "BusinessProcess", "Đồng bộ Dữ liệu Tuyển sinh & Cựu sinh viên", "bp_sync")
    bp_mon = m.add_element("business", "BusinessProcess", "Giám sát Học vụ & Cảnh báo Sớm (Early Warning)", "bp_mon")
    bp_adv = m.add_element("business", "BusinessProcess", "Tư vấn Học tập & Can thiệp Cá nhân hóa", "bp_adv")
    be_evt = m.add_element("business", "BusinessEvent", "Điểm mới / sửa điểm / hoạt động LMS phát sinh", "be_evt")

    svc1 = m.add_element("application", "ApplicationComponent", "SVC-01: Batch Ingestion Service", "svc_1")
    svc2 = m.add_element("application", "ApplicationComponent", "SVC-02: Stream Ingestion Gateway", "svc_2")
    svc3 = m.add_element("application", "ApplicationComponent", "SVC-03: Student 360 Profile Service", "svc_3")
    svc4 = m.add_element("application", "ApplicationComponent", "SVC-04: Fast Alerting Engine", "svc_4")
    svc5 = m.add_element("application", "ApplicationComponent", "SVC-05: Academic Portal & Notification Service", "svc_5")

    ext1 = m.add_element("application", "ApplicationComponent", "EXT-01: Admission System (Batch)", "ext_1")
    ext2 = m.add_element("application", "ApplicationComponent", "EXT-02: Career & Alumni System (Batch)", "ext_2")
    ext3 = m.add_element("application", "ApplicationComponent", "EXT-03: LMS System (Real-time Event)", "ext_3")
    ext4 = m.add_element("application", "ApplicationComponent", "EXT-04: Grading System (Real-time CDC)", "ext_4")

    do1 = m.add_element("application", "DataObject", "DO-01: Admission Record", "do_1")
    do2 = m.add_element("application", "DataObject", "DO-02: LMS Activity Log", "do_2")
    do3 = m.add_element("application", "DataObject", "DO-03: Grade Event", "do_3")
    do4 = m.add_element("application", "DataObject", "DO-04: Employment Record", "do_4")
    do5 = m.add_element("application", "DataObject", "DO-05: Student 360 Profile", "do_5")
    do6 = m.add_element("application", "DataObject", "DO-06: Academic Alert", "do_6")

    # =========================================================================
    # 4. RELATIONS (Valid ArchiMate 3.2 per relationships.xml)
    # =========================================================================
    # Motivation relations
    r_s1_d1 = m.add_relation("AssociationRelationship", stk1, drv1)
    r_s2_d1 = m.add_relation("AssociationRelationship", stk2, drv1)
    r_s3_d2 = m.add_relation("AssociationRelationship", stk3, drv2)
    r_s4_d3 = m.add_relation("AssociationRelationship", stk4, drv3)
    r_s5_d3 = m.add_relation("AssociationRelationship", stk5, drv3)

    r_d1_a1 = m.add_relation("InfluenceRelationship", drv1, asm1, strength="+")
    r_d2_a1 = m.add_relation("InfluenceRelationship", drv2, asm1, strength="+")
    r_d2_a2 = m.add_relation("InfluenceRelationship", drv2, asm2, strength="+")
    r_d3_a2 = m.add_relation("InfluenceRelationship", drv3, asm2, strength="+")

    r_a1_g1 = m.add_relation("InfluenceRelationship", asm1, gol1, strength="+")
    r_a2_g2 = m.add_relation("InfluenceRelationship", asm2, gol2, strength="+")
    r_a2_g3 = m.add_relation("InfluenceRelationship", asm2, gol3, strength="+")

    r_o1_g1 = m.add_relation("RealizationRelationship", out1, gol1)
    r_o2_g2 = m.add_relation("RealizationRelationship", out2, gol2)
    r_o3_g3 = m.add_relation("RealizationRelationship", out3, gol3)

    r_rq1_o1 = m.add_relation("RealizationRelationship", req1, out1)
    r_rq2_o2 = m.add_relation("RealizationRelationship", req2, out2)
    r_rq3_o3 = m.add_relation("RealizationRelationship", req3, out3)

    r_p1_rq1 = m.add_relation("InfluenceRelationship", prn1, req1, strength="+")
    r_p2_rq1 = m.add_relation("InfluenceRelationship", prn2, req1, strength="+")
    r_p3_rq2 = m.add_relation("InfluenceRelationship", prn3, req2, strength="+")
    r_p4_rq3 = m.add_relation("InfluenceRelationship", prn4, req3, strength="+")
    r_p5_rq3 = m.add_relation("InfluenceRelationship", prn5, req1, strength="+")

    # Migration relations
    r_p0_p1 = m.add_relation("TriggeringRelationship", plt0, plt1)
    r_p1_p2 = m.add_relation("TriggeringRelationship", plt1, plt2)
    r_p2_p3 = m.add_relation("TriggeringRelationship", plt2, plt3)

    r_g1_p0 = m.add_relation("AssociationRelationship", gap1, plt0)
    r_g2_p1 = m.add_relation("AssociationRelationship", gap2, plt1)
    r_g3_p2 = m.add_relation("AssociationRelationship", gap3, plt2)
    r_g4_p2 = m.add_relation("AssociationRelationship", gap4, plt2)
    r_g5_p3 = m.add_relation("AssociationRelationship", gap5, plt3)

    r_wp1_d1 = m.add_relation("RealizationRelationship", wp1, del1)
    r_wp2_d1 = m.add_relation("RealizationRelationship", wp2, del1)
    r_wp3_d2 = m.add_relation("RealizationRelationship", wp3, del2)
    r_wp4_d2 = m.add_relation("RealizationRelationship", wp4, del2)
    r_wp5_d2 = m.add_relation("RealizationRelationship", wp5, del2)
    r_wp6_d3 = m.add_relation("RealizationRelationship", wp6, del3)
    r_wp7_d3 = m.add_relation("RealizationRelationship", wp7, del3)

    r_d1_p1 = m.add_relation("RealizationRelationship", del1, plt1)
    r_d2_p2 = m.add_relation("RealizationRelationship", del2, plt2)
    r_d3_p3 = m.add_relation("RealizationRelationship", del3, plt3)

    # Cross-layer Work Package -> Application Component & Application Component -> Requirement
    m.add_relation("RealizationRelationship", wp1, svc1)
    m.add_relation("RealizationRelationship", wp2, svc3)
    m.add_relation("RealizationRelationship", wp3, svc2)
    m.add_relation("RealizationRelationship", wp4, svc4)
    m.add_relation("RealizationRelationship", wp5, svc5)
    m.add_relation("RealizationRelationship", wp6, svc1)

    m.add_relation("RealizationRelationship", svc1, req1)
    m.add_relation("RealizationRelationship", svc3, req1)
    m.add_relation("RealizationRelationship", svc4, req2)
    m.add_relation("RealizationRelationship", svc2, req3)
    m.add_relation("RealizationRelationship", svc5, req2)
    # Bổ sung đợt 3 cho khớp bảng truy vết của TV3 (03_tv3 .../01_nfr_bpmn_exception.md):
    # REQ-01: SVC-01, 02, 03, 05 · REQ-02: SVC-02, 04, 05 · REQ-03: SVC-02, 03, 04, 05
    m.add_relation("RealizationRelationship", svc2, req1, rel_id="rel_svc2_req1")
    m.add_relation("RealizationRelationship", svc5, req1, rel_id="rel_svc5_req1")
    m.add_relation("RealizationRelationship", svc2, req2, rel_id="rel_svc2_req2")
    m.add_relation("RealizationRelationship", svc3, req3, rel_id="rel_svc3_req3")
    m.add_relation("RealizationRelationship", svc4, req3, rel_id="rel_svc4_req3")
    m.add_relation("RealizationRelationship", svc5, req3, rel_id="rel_svc5_req3")

    # Business & Application relations (TV2)
    r_rep_bgh = m.add_relation("ServingRelationship", bs_rep, ba_bgh)
    r_alt_cv = m.add_relation("ServingRelationship", bs_alt, ba_cv)
    r_360_cv = m.add_relation("ServingRelationship", bs_360, ba_cv)
    r_360_sv = m.add_relation("ServingRelationship", bs_360, ba_sv)
    # Actor không kích hoạt trực tiếp Process: Giảng viên gắn (Association) với Business Event,
    # Event kích hoạt (Triggering) quy trình Giám sát, giống Hình 2.2 của TV2.
    r_gv_mon = m.add_relation("AssociationRelationship", ba_gv, be_evt, name="nhập điểm / giao bài")
    r_evt_mon = m.add_relation("TriggeringRelationship", be_evt, bp_mon, rel_id="rel_evt_mon")

    r_psync_rep = m.add_relation("RealizationRelationship", bp_sync, bs_rep)
    r_pmon_alt = m.add_relation("RealizationRelationship", bp_mon, bs_alt)
    r_padv_360 = m.add_relation("RealizationRelationship", bp_adv, bs_360)

    r_svc1_psync = m.add_relation("ServingRelationship", svc1, bp_sync)
    r_svc3_pmon = m.add_relation("ServingRelationship", svc3, bp_mon)
    r_svc4_pmon = m.add_relation("ServingRelationship", svc4, bp_mon)
    r_svc5_pmon = m.add_relation("ServingRelationship", svc5, bp_mon)
    r_svc5_padv = m.add_relation("ServingRelationship", svc5, bp_adv)

    r_ext1_svc1 = m.add_relation("FlowRelationship", ext1, svc1, name="Batch")
    r_ext2_svc1 = m.add_relation("FlowRelationship", ext2, svc1, name="Batch")
    r_ext3_svc2 = m.add_relation("FlowRelationship", ext3, svc2, name="Webhook")
    r_ext4_svc2 = m.add_relation("FlowRelationship", ext4, svc2, name="CDC")

    r_s1_s3 = m.add_relation("FlowRelationship", svc1, svc3, name="1")
    r_s2_s3 = m.add_relation("FlowRelationship", svc2, svc3, name="2")
    r_s3_s4 = m.add_relation("FlowRelationship", svc3, svc4, name="3")
    r_s4_s5 = m.add_relation("FlowRelationship", svc4, svc5, name="4")
    r_s2_s4 = m.add_relation("FlowRelationship", svc2, svc4, name="5")
    r_s3_s5 = m.add_relation("FlowRelationship", svc3, svc5, name="6")

    r_s1_do1 = m.add_relation("AccessRelationship", svc1, do1, access_type="0")
    r_s1_do4 = m.add_relation("AccessRelationship", svc1, do4, access_type="0")
    r_s2_do2 = m.add_relation("AccessRelationship", svc2, do2, access_type="0")
    r_s2_do3 = m.add_relation("AccessRelationship", svc2, do3, access_type="0")
    r_s3_do5 = m.add_relation("AccessRelationship", svc3, do5, access_type="3")
    r_s4_do6 = m.add_relation("AccessRelationship", svc4, do6, access_type="0")
    r_s5_do5 = m.add_relation("AccessRelationship", svc5, do5, access_type="1")
    r_s5_do6 = m.add_relation("AccessRelationship", svc5, do6, access_type="1")
    # SVC-04 đọc chỉ số hiện tại từ DO-05 và ghi lại risk_assessment (tài liệu 02 của TV2, mục 1 và 3.1)
    r_s4_do5 = m.add_relation("AccessRelationship", svc4, do5, access_type="3", rel_id="rel_s4_do5")

    # =========================================================================
    # VIEW 1: MOTIVATION LAYER (TV1)
    # =========================================================================
    v1 = ArchiView(m, "01 - Motivation Layer (TV1)", "view_motivation")
    g_mot = v1.add_group("MOTIVATION LAYER — TOGAF Architecture Vision & Stakeholders (TV1)", 20, 20, 1520, 885,
                         fill="#faf8ff", line_color="#7c3aed")

    # Row 1: Stakeholders
    y_stk = 45
    o_stk1 = v1.add_obj(stk1, 40, y_stk, 260, 56, parent_id=g_mot)
    o_stk2 = v1.add_obj(stk2, 335, y_stk, 260, 56, parent_id=g_mot)
    o_stk3 = v1.add_obj(stk3, 630, y_stk, 260, 56, parent_id=g_mot)
    o_stk4 = v1.add_obj(stk4, 925, y_stk, 260, 56, parent_id=g_mot)
    o_stk5 = v1.add_obj(stk5, 1220, y_stk, 260, 56, parent_id=g_mot)

    # Row 2: Drivers
    y_drv = 140
    o_drv1 = v1.add_obj(drv1, 60, y_drv, 420, 62, parent_id=g_mot)
    o_drv2 = v1.add_obj(drv2, 550, y_drv, 420, 62, parent_id=g_mot)
    o_drv3 = v1.add_obj(drv3, 1040, y_drv, 420, 62, parent_id=g_mot)

    # Row 3: Assessments
    y_asm = 242
    o_asm1 = v1.add_obj(asm1, 160, y_asm, 540, 62, fill="#fee2e2", line_color="#b91c1c", parent_id=g_mot)
    o_asm2 = v1.add_obj(asm2, 820, y_asm, 540, 62, fill="#fee2e2", line_color="#b91c1c", parent_id=g_mot)

    # Row 4: Goals
    y_gol = 346
    o_gol1 = v1.add_obj(gol1, 60, y_gol, 420, 64, parent_id=g_mot)
    o_gol2 = v1.add_obj(gol2, 550, y_gol, 420, 64, parent_id=g_mot)
    o_gol3 = v1.add_obj(gol3, 1040, y_gol, 420, 64, parent_id=g_mot)

    # Row 5: Outcomes
    y_out = 450
    o_out1 = v1.add_obj(out1, 60, y_out, 420, 64, fill="#d1fae5", line_color="#047857", parent_id=g_mot)
    o_out2 = v1.add_obj(out2, 550, y_out, 420, 64, fill="#d1fae5", line_color="#047857", parent_id=g_mot)
    o_out3 = v1.add_obj(out3, 1040, y_out, 420, 64, fill="#d1fae5", line_color="#047857", parent_id=g_mot)

    # Row 6: Requirements
    y_req = 556
    o_req1 = v1.add_obj(req1, 60, y_req, 420, 74, fill="#e0f2fe", line_color="#0369a1", parent_id=g_mot)
    o_req2 = v1.add_obj(req2, 550, y_req, 420, 74, fill="#e0f2fe", line_color="#0369a1", parent_id=g_mot)
    o_req3 = v1.add_obj(req3, 1040, y_req, 420, 74, fill="#e0f2fe", line_color="#0369a1", parent_id=g_mot)

    # Row 7: Architecture Principles (PRN-05 placed right next to PRN-01/02 so zero crossing lines!)
    y_prn = 710
    o_prn1 = v1.add_obj(prn1, 40, y_prn, 260, 64, parent_id=g_mot)
    o_prn2 = v1.add_obj(prn2, 335, y_prn, 260, 64, parent_id=g_mot)
    o_prn5 = v1.add_obj(prn5, 630, y_prn, 260, 64, parent_id=g_mot)
    o_prn3 = v1.add_obj(prn3, 925, y_prn, 260, 64, parent_id=g_mot)
    o_prn4 = v1.add_obj(prn4, 1220, y_prn, 260, 64, parent_id=g_mot)

    v1.add_note(
        "Ghi chú TOGAF (TV1): Các giả định ASP-01..06 bảo toàn SLA cảnh báo < 30 giây của Biến thể B. "
        "REQ-01..03 được truy vết xuống SVC-01..05 (Business/Application TV2) và Technology (TV3).",
        40, 810, 1440, 52, parent_id=g_mot
    )

    # Connections View 1 (orthogonal routing)
    v1.connect(r_s1_d1, o_stk1, o_drv1, waypoints=[(190, 140), (260, 140)])
    v1.connect(r_s2_d1, o_stk2, o_drv1, waypoints=[(485, 140), (380, 140)])
    v1.connect(r_s3_d2, o_stk3, o_drv2)
    v1.connect(r_s4_d3, o_stk4, o_drv3, waypoints=[(1075, 140), (1200, 140)])
    v1.connect(r_s5_d3, o_stk5, o_drv3, waypoints=[(1370, 140), (1330, 140)])

    v1.connect(r_d1_a1, o_drv1, o_asm1)
    v1.connect(r_d2_a1, o_drv2, o_asm1)
    v1.connect(r_d2_a2, o_drv2, o_asm2)
    v1.connect(r_d3_a2, o_drv3, o_asm2)

    v1.connect(r_a1_g1, o_asm1, o_gol1)
    v1.connect(r_a2_g2, o_asm2, o_gol2)
    v1.connect(r_a2_g3, o_asm2, o_gol3)

    v1.connect(r_o1_g1, o_out1, o_gol1)
    v1.connect(r_o2_g2, o_out2, o_gol2)
    v1.connect(r_o3_g3, o_out3, o_gol3)

    v1.connect(r_rq1_o1, o_req1, o_out1)
    v1.connect(r_rq2_o2, o_req2, o_out2)
    v1.connect(r_rq3_o3, o_req3, o_out3)

    v1.connect(r_p1_rq1, o_prn1, o_req1, waypoints=[(190, 690), (240, 690)])
    v1.connect(r_p2_rq1, o_prn2, o_req1, waypoints=[(485, 690), (350, 690)])
    v1.connect(r_p5_rq3, o_prn5, o_req1, waypoints=[(780, 690), (450, 690)])
    v1.connect(r_p3_rq2, o_prn3, o_req2, waypoints=[(1075, 690), (780, 690)])
    v1.connect(r_p4_rq3, o_prn4, o_req3, waypoints=[(1370, 690), (1270, 690)])

    m.views.append(v1)

    # =========================================================================
    # VIEW 2: IMPLEMENTATION & MIGRATION LAYER (TV1)
    # =========================================================================
    v2 = ArchiView(m, "02 - Implementation & Migration Layer (TV1)", "view_migration")
    g_mig = v2.add_group("IMPLEMENTATION & MIGRATION LAYER — Gap Analysis & Lộ trình Chuyển đổi 3 Phase (TV1)",
                         20, 20, 1550, 860, fill="#f8fafc", line_color="#0f766e")

    # Row 1: Plateaus (y_abs = 70..158)
    y_plt = 50
    o_plt0 = v2.add_obj(plt0, 35, y_plt, 330, 88, fill="#f3f4f6", line_color="#4b5563", parent_id=g_mig)
    o_plt1 = v2.add_obj(plt1, 415, y_plt, 345, 88, fill="#d1fae5", line_color="#047857", parent_id=g_mig)
    o_plt2 = v2.add_obj(plt2, 810, y_plt, 355, 88, fill="#d1fae5", line_color="#047857", parent_id=g_mig)
    o_plt3 = v2.add_obj(plt3, 1215, y_plt, 305, 88, fill="#d1fae5", line_color="#047857", parent_id=g_mig)

    v2.connect(r_p0_p1, o_plt0, o_plt1)
    v2.connect(r_p1_p2, o_plt1, o_plt2)
    v2.connect(r_p2_p3, o_plt2, o_plt3)

    # Row 2: Gaps (y_abs = 205..271), spaced with crisp vertical channels for Realization lines!
    # GAP-01: 55..315, GAP-02: 350..605, [channel 605..640 -> x=622], GAP-03: 640..895, [channel 895..930 -> x=912],
    # GAP-04: 930..1185, [channel 1185..1220 -> x=1202], GAP-05: 1220..1480, [right channel x=1505]
    y_gap = 185
    o_gap1 = v2.add_obj(gap1, 35, y_gap, 260, 66, fill="#fee2e2", line_color="#dc2626", parent_id=g_mig)
    o_gap2 = v2.add_obj(gap2, 330, y_gap, 255, 66, fill="#fee2e2", line_color="#dc2626", parent_id=g_mig)
    o_gap3 = v2.add_obj(gap3, 620, y_gap, 255, 66, fill="#fee2e2", line_color="#dc2626", parent_id=g_mig)
    o_gap4 = v2.add_obj(gap4, 910, y_gap, 255, 66, fill="#fee2e2", line_color="#dc2626", parent_id=g_mig)
    o_gap5 = v2.add_obj(gap5, 1200, y_gap, 260, 66, fill="#fee2e2", line_color="#dc2626", parent_id=g_mig)

    v2.connect(r_g1_p0, o_gap1, o_plt0)
    v2.connect(r_g2_p1, o_gap2, o_plt1)
    v2.connect(r_g3_p2, o_gap3, o_plt2, waypoints=[(767, 182), (920, 182)])
    v2.connect(r_g4_p2, o_gap4, o_plt2)
    v2.connect(r_g5_p3, o_gap5, o_plt3)

    # Row 3: 3 Phase Groups (y_abs = 310..770)
    # Each container leaves 30px left & right inner padding so WP->DEL (left) and DEL->PLT (right) never cross boxes!
    g_ph1 = v2.add_group("PHASE 1: Nền tảng Batch & Student 360 (REQ-01)", 35, 290, 455, 455,
                         fill="#fff7ed", line_color="#ea580c", parent_id=g_mig)
    o_wp1 = v2.add_obj(wp1, 45, 50, 365, 72, parent_id=g_ph1)
    o_wp2 = v2.add_obj(wp2, 45, 155, 365, 72, parent_id=g_ph1)
    o_del1 = v2.add_obj(del1, 45, 330, 365, 82, parent_id=g_ph1)

    g_ph2 = v2.add_group("PHASE 2: Real-time & Cảnh báo nhanh — Biến thể B (REQ-02, REQ-03)", 525, 290, 500, 455,
                         fill="#fff7ed", line_color="#ea580c", parent_id=g_mig)
    o_wp3 = v2.add_obj(wp3, 45, 45, 410, 68, parent_id=g_ph2)
    o_wp4 = v2.add_obj(wp4, 45, 138, 410, 68, parent_id=g_ph2)
    o_wp5 = v2.add_obj(wp5, 45, 232, 410, 68, parent_id=g_ph2)
    o_del2 = v2.add_obj(del2, 45, 335, 410, 80, parent_id=g_ph2)

    g_ph3 = v2.add_group("PHASE 3: Tích hợp Việc làm & Tối ưu vận hành", 1060, 290, 460, 455,
                         fill="#fff7ed", line_color="#ea580c", parent_id=g_mig)
    o_wp6 = v2.add_obj(wp6, 45, 50, 370, 72, parent_id=g_ph3)
    o_wp7 = v2.add_obj(wp7, 45, 155, 370, 72, parent_id=g_ph3)
    o_del3 = v2.add_obj(del3, 45, 330, 370, 82, parent_id=g_ph3)

    # WP -> DEL routed cleanly on the LEFT gutter of each Phase container (no box crossings!)
    v2.connect(r_wp1_d1, o_wp1, o_del1, waypoints=[(75, 396), (75, 681)])
    v2.connect(r_wp2_d1, o_wp2, o_del1)

    v2.connect(r_wp3_d2, o_wp3, o_del2, waypoints=[(565, 389), (565, 685)])
    v2.connect(r_wp4_d2, o_wp4, o_del2, waypoints=[(575, 482), (575, 675)])
    v2.connect(r_wp5_d2, o_wp5, o_del2)

    v2.connect(r_wp6_d3, o_wp6, o_del3, waypoints=[(1100, 396), (1100, 681)])
    v2.connect(r_wp7_d3, o_wp7, o_del3)

    # DEL -> PLT routed cleanly out RIGHT gutter -> through inter-Gap vertical channels -> straight up to PLT!
    # DEL-01 right edge ~465 -> channel between GAP-02 & GAP-03 at x=622 -> PLT-1 (x=435..780)
    v2.connect(r_d1_p1, o_del1, o_plt1, waypoints=[(505, 681), (505, 290), (622, 290), (622, 165)])
    # DEL-02 right edge ~1000 -> channel between GAP-03 & GAP-04 at x=912 -> PLT-2 (x=830..1185)
    v2.connect(r_d2_p2, o_del2, o_plt2, waypoints=[(1030, 685), (1030, 290), (912, 290), (912, 165)])
    # DEL-03 right edge ~1495 -> right of GAP-05 at x=1505 -> PLT-3 (x=1235..1540)
    v2.connect(r_d3_p3, o_del3, o_plt3, waypoints=[(1520, 681), (1520, 175), (1460, 175)])

    v2.add_note(
        "Đồng bộ ADR-01 (TV2) & ADR-02 (TV3): Phase 1 triển khai nhánh Batch (SVC-01, SVC-03); "
        "Phase 2 triển khai nhánh Stream & In-memory Rule Engine (SVC-02, SVC-04); Phase 3 hoàn thiện EXT-02 & kiểm thử tải.",
        35, 775, 1485, 52, parent_id=g_mig
    )

    m.views.append(v2)

    # =========================================================================
    # VIEW 3: BUSINESS & APPLICATION LAYER (Đồng bộ TV2)
    # =========================================================================
    v3 = ArchiView(m, "03 - Business & Application Layer (Đồng bộ TV2)", "view_bus_app")
    g_bus = v3.add_group("BUSINESS LAYER", 20, 20, 1540, 360, fill="#ffffe6", line_color="#a8a000")
    o_bgh = v3.add_obj(ba_bgh, 40, 45, 220, 52, parent_id=g_bus)
    o_gv = v3.add_obj(ba_gv, 360, 45, 220, 52, parent_id=g_bus)
    o_cv = v3.add_obj(ba_cv, 840, 45, 240, 52, parent_id=g_bus)
    o_sv = v3.add_obj(ba_sv, 1250, 45, 220, 52, parent_id=g_bus)

    o_bs_rep = v3.add_obj(bs_rep, 40, 138, 260, 56, parent_id=g_bus)
    o_bs_alt = v3.add_obj(bs_alt, 750, 138, 260, 56, parent_id=g_bus)
    o_bs_360 = v3.add_obj(bs_360, 1210, 138, 280, 56, parent_id=g_bus)

    o_bp_sync = v3.add_obj(bp_sync, 40, 252, 300, 70, parent_id=g_bus)
    o_bp_mon = v3.add_obj(bp_mon, 680, 252, 360, 70, parent_id=g_bus)
    o_bp_adv = v3.add_obj(bp_adv, 1190, 252, 300, 70, parent_id=g_bus)

    g_app = v3.add_group("APPLICATION LAYER — 5 Core Services (SVC-01..05) & 6 Data Objects (DO-01..06)",
                         20, 410, 1540, 520, fill="#eaffff", line_color="#008c8c")
    o_s1 = v3.add_obj(svc1, 30, 100, 270, 74, parent_id=g_app)
    o_s2 = v3.add_obj(svc2, 335, 100, 270, 74, parent_id=g_app)
    o_s3 = v3.add_obj(svc3, 640, 100, 270, 74, parent_id=g_app)
    o_s4 = v3.add_obj(svc4, 945, 100, 270, 74, parent_id=g_app)
    o_s5 = v3.add_obj(svc5, 1250, 100, 270, 74, parent_id=g_app)

    # Data Objects positioned cleanly below SVC-01..04 (wide side-channels clear for EXT->SVC!)
    o_do1 = v3.add_obj(do1, 75, 225, 180, 46, parent_id=g_app)
    o_do4 = v3.add_obj(do4, 75, 290, 180, 46, parent_id=g_app)
    o_do2 = v3.add_obj(do2, 380, 225, 180, 46, parent_id=g_app)
    o_do3 = v3.add_obj(do3, 380, 290, 180, 46, parent_id=g_app)
    o_do5 = v3.add_obj(do5, 680, 235, 190, 54, parent_id=g_app)
    o_do6 = v3.add_obj(do6, 985, 235, 190, 54, parent_id=g_app)

    # External systems at bottom
    o_e1 = v3.add_obj(ext1, 30, 415, 185, 66, fill="#e5e7eb", line_color="#6b7280", parent_id=g_app)
    o_e2 = v3.add_obj(ext2, 235, 415, 185, 66, fill="#e5e7eb", line_color="#6b7280", parent_id=g_app)
    o_e3 = v3.add_obj(ext3, 455, 415, 185, 66, fill="#e5e7eb", line_color="#6b7280", parent_id=g_app)
    o_e4 = v3.add_obj(ext4, 660, 415, 185, 66, fill="#e5e7eb", line_color="#6b7280", parent_id=g_app)

    v3.add_note(
        "Chú giải luồng dữ liệu (1-6) đồng bộ TV2:\n"
        "1. SVC-01 -> SVC-03 (Batch upsert)  |  2. SVC-02 -> SVC-03 (Cập nhật 360)  |  3. SVC-03 -> SVC-04 (Chỉ số)\n"
        "4. SVC-04 -> SVC-05 (Alert)         |  5. SVC-02 -> SVC-04 (Event luồng)  |  6. SVC-03 -> SVC-05 (Hồ sơ 360)",
        885, 392, 635, 96, parent_id=g_app
    )

    # Business relations
    v3.connect(r_rep_bgh, o_bs_rep, o_bgh)
    v3.connect(r_alt_cv, o_bs_alt, o_cv)
    v3.connect(r_360_cv, o_bs_360, o_cv, waypoints=[(1280, 130), (1050, 130)])
    v3.connect(r_360_sv, o_bs_360, o_sv)
    o_evt = v3.add_obj(be_evt, 355, 252, 230, 70, parent_id=g_bus, obj_id="dobj_be_evt")
    v3.connect(r_gv_mon, o_gv, o_evt)

    v3.connect(r_psync_rep, o_bp_sync, o_bs_rep)
    v3.connect(r_pmon_alt, o_bp_mon, o_bs_alt)
    v3.connect(r_padv_360, o_bp_adv, o_bs_360)

    # App -> Business Serving
    v3.connect(r_svc1_psync, o_s1, o_bp_sync)
    v3.connect(r_svc3_pmon, o_s3, o_bp_mon)
    v3.connect(r_svc4_pmon, o_s4, o_bp_mon)
    v3.connect(r_svc5_pmon, o_s5, o_bp_mon, waypoints=[(1310, 405), (990, 405)])
    v3.connect(r_svc5_padv, o_s5, o_bp_adv)

    # External -> SVC-01 / SVC-02 routed cleanly outside DO-01..04 boxes and straight up below SVC bottom edge!
    v3.connect(r_ext1_svc1, o_e1, o_s1, waypoints=[(60, 795), (60, 608), (140, 608)])
    v3.connect(r_ext2_svc1, o_e2, o_s1, waypoints=[(312, 795), (312, 608), (240, 608)])
    v3.connect(r_ext3_svc2, o_e3, o_s2, waypoints=[(362, 795), (362, 608), (440, 608)])
    v3.connect(r_ext4_svc2, o_e4, o_s2, waypoints=[(618, 795), (618, 608), (545, 608)])

    # Orthogonal top bridges between Core Services (flat 90-degree bridges!)
    v3.connect(r_s1_s3, o_s1, o_s3, waypoints=[(185, 480), (760, 480)])
    v3.connect(r_s2_s3, o_s2, o_s3)
    v3.connect(r_s3_s4, o_s3, o_s4)
    v3.connect(r_s4_s5, o_s4, o_s5)
    v3.connect(r_s2_s4, o_s2, o_s4, waypoints=[(490, 455), (1080, 455)])
    v3.connect(r_s3_s5, o_s3, o_s5, waypoints=[(820, 435), (1380, 435)])

    # Data Object Access
    v3.connect(r_s1_do1, o_s1, o_do1)
    v3.connect(r_s1_do4, o_s1, o_do4, waypoints=[(78, 595), (78, 723)])
    v3.connect(r_s2_do2, o_s2, o_do2)
    v3.connect(r_s2_do3, o_s2, o_do3, waypoints=[(382, 595), (382, 723)])
    v3.connect(r_s3_do5, o_s3, o_do5)
    v3.connect(r_s4_do6, o_s4, o_do6)
    v3.connect(r_s5_do5, o_s5, o_do5, waypoints=[(1350, 770), (795, 770)])
    v3.connect(r_s5_do6, o_s5, o_do6, waypoints=[(1310, 745), (1100, 745)])
    v3.connect(r_evt_mon, o_evt, o_bp_mon, conn_id="conn_evt_mon")
    v3.connect(r_s4_do5, o_s4, o_do5, waypoints=[(1000, 620), (840, 620)], conn_id="conn_s4_do5")

    m.views.append(v3)
    m.views.append(build_tech_view(m, svc1, svc2, svc3, svc4, svc5))
    return m


def build_tech_view(m, svc1, svc2, svc3, svc4, svc5):
    """View 04: tầng Technology đồng bộ tài liệu 02_archimate_tech_infra.md của TV3.
    Mọi id cố định (tech_*, rel_t_*, dobj_t_*, conn_t_*, grp_t_*, note_t_*) để không làm lệch id của 3 view trước."""
    T = "technology"
    nodes = {   # khóa: (tên Node, tên System Software)
        "batch": ("Batch Node", "Apache Airflow + Python"),
        "apigw": ("API Gateway Node (vùng DMZ)", "Kong / NGINX + Schema Registry"),
        "connect": ("Connect Node", "Kafka Connect + Debezium (CDC)"),
        "s360": ("Student 360 App Node ×2", "Spring Boot"),
        "stream": ("Stream Processing Node ×2", "Kafka Streams (Flink là phương án thay thế)"),
        "portal": ("Portal Node ×2", "Node.js REST + WebSocket, SMTP client"),
        "cache": ("Cache Node", "Redis (idempotency SET NX EX, chỉ số hiện tại, pub/sub)"),
        "kafka": ("Message Broker Cluster (RF = 3)", "Apache Kafka: evt.grade.v1, evt.lms.v1, alert.academic.v1"),
        "db": ("Database Node", "PostgreSQL (JSONB): hồ sơ 360, Alerts & Audit Store"),
        "mon": ("Monitoring Node", "Prometheus + Grafana + Alertmanager"),
    }
    nid, sid = {}, {}
    for k, (nname, sname) in nodes.items():
        nid[k] = m.add_element(T, "Node", nname, f"tech_node_{k}")
        sid[k] = m.add_element(T, "SystemSoftware", sname, f"tech_ss_{k}")
    arts = {   # khóa Node -> (tên Artifact, Core Service hiện thực hóa)
        "batch": ("batch-etl-dags", svc1),
        "apigw": ("stream-ingestion-gw.jar", svc2),
        "connect": ("cdc-connector (cấu hình)", svc2),
        "s360": ("student360-service.jar", svc3),
        "stream": ("alerting-engine.jar", svc4),
        "portal": ("portal-api, web-spa", svc5),
    }
    aid = {}
    r_assign, r_real = {}, {}
    for k, (aname, svc) in arts.items():
        aid[k] = m.add_element(T, "Artifact", aname, f"tech_art_{k}")
        r_assign[k] = m.add_relation("AssignmentRelationship", nid[k], aid[k], rel_id=f"rel_t_asg_{k}")
        r_real[k] = m.add_relation("RealizationRelationship", aid[k], svc, rel_id=f"rel_t_real_{k}")
    for k in nodes:
        m.add_relation("CompositionRelationship", nid[k], sid[k], rel_id=f"rel_t_cmp_{k}")
    flows = [   # (nguồn, đích, nhãn, waypoints tuyệt đối)
        ("apigw", "cache", "SETNX event_id", None),
        ("apigw", "kafka", "publish", [(440, 420), (540, 420), (540, 440)]),
        ("connect", "kafka", "CDC", [(590, 440)]),
        ("kafka", "s360", "consume", [(800, 440)]),
        ("kafka", "stream", "consume", [(900, 440), (900, 410), (1070, 410)]),
        ("kafka", "portal", "alert.academic.v1", [(940, 440), (940, 425), (1345, 425)]),
        ("stream", "db", "ghi Alert (bất đồng bộ)", [(1070, 440)]),
        ("s360", "db", "hồ sơ 360", [(840, 395), (1000, 395), (1000, 440)]),
        ("batch", "s360", "REST upsert", [(150, 400), (760, 400), (760, 380)]),
    ]
    r_flow = []
    for a, b, label, wp in flows:
        r_flow.append((m.add_relation("FlowRelationship", nid[a], nid[b], name=label, rel_id=f"rel_t_flow_{a}_{b}"), a, b, wp))

    v = ArchiView(m, "04 - Technology Layer (Đồng bộ TV3)", "view_tech")

    def rel(gid, x, y):     # đổi tọa độ tuyệt đối sang tọa độ tương đối trong group
        n = v.node_by_id[gid]
        return x - n["abs_x"], y - n["abs_y"]

    g_app = v.add_group("APPLICATION LAYER — 5 Core Services (Đồng bộ TV2)", 20, 20, 1480, 110,
                        fill="#eaffff", line_color="#008c8c", group_id="grp_t_app")
    svc_pos = {svc1: (40, 220), svc2: (280, 410), svc3: (710, 220), svc4: (950, 240), svc5: (1210, 270)}
    o_svc = {}
    for s_id, (x, w) in svc_pos.items():
        o_svc[s_id] = v.add_obj(s_id, *rel(g_app, x, 50), w, 60, parent_id=g_app, obj_id=f"dobj_t_{s_id}")

    g_tech = v.add_group("TECHNOLOGY LAYER — Node, System Software & Artifact (Đồng bộ TV3, 02_archimate_tech_infra.md)",
                         20, 150, 1480, 500, fill="#f0f9eb", line_color="#5b8c3a", group_id="grp_t_tech")
    row1 = {"batch": (40, 220), "apigw": (280, 200), "connect": (490, 200), "s360": (710, 220),
            "stream": (950, 240), "portal": (1210, 270)}
    row2 = {"cache": (280, 200), "kafka": (500, 450), "db": (970, 240), "mon": (1230, 250)}
    o_node = {}
    for row, y in ((row1, 260), (row2, 440)):
        for k, (x, w) in row.items():
            o_node[k] = v.add_obj(nid[k], *rel(g_tech, x, y), w, 120, parent_id=g_tech, obj_id=f"dobj_t_node_{k}")
            v.add_obj(sid[k], 10, 45, w - 20, 60, parent_id=o_node[k], obj_id=f"dobj_t_ss_{k}")
    o_art = {}
    for k, (x, w) in row1.items():
        o_art[k] = v.add_obj(aid[k], *rel(g_tech, x + 10, 180), w - 20, 46, parent_id=g_tech, obj_id=f"dobj_t_art_{k}")
    v.add_note(
        "Đồng bộ 02_archimate_tech_infra.md (TV3) và ADR 02: Node chứa System Software (Composition, vẽ lồng); "
        "Node được gán (Assignment) Artifact; Artifact hiện thực hóa (Realization) Core Service. "
        "Redis dùng chung bởi SVC-02 (idempotency), SVC-03 (ghi chỉ số hiện tại), SVC-04 (đọc chỉ số) và SVC-05 (pub/sub); "
        "Monitoring Node thu số đo của mọi node (không vẽ để sơ đồ gọn). Prototype Mock API không triển khai tầng này.",
        *rel(g_tech, 40, 590), 1440, 50, parent_id=g_tech)

    real_wp = {"apigw": [(380, 110)], "connect": [(590, 110)]}
    for k in arts:
        v.connect(r_assign[k], o_node[k], o_art[k], conn_id=f"conn_t_asg_{k}")
        v.connect(r_real[k], o_art[k], o_svc[arts[k][1]], waypoints=real_wp.get(k), conn_id=f"conn_t_real_{k}")
    for r_id, a, b, wp in r_flow:
        v.connect(r_id, o_node[a], o_node[b], waypoints=wp, conn_id=f"conn_t_flow_{a}_{b}")
    return v


if __name__ == "__main__":
    model = build_model()
    out_path = os.path.join(os.path.dirname(__file__), "..", "student360_tv1_togaf.archimate")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(model.to_xml())
    print("Generated native Archi model:", os.path.abspath(out_path))
