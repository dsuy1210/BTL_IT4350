"""Xuất file Open Group ArchiMate Exchange (student360_tv1_togaf_exchange.xml) từ cùng mô hình
mà generate_archi_model.py dựng, để hai file .archimate và _exchange.xml luôn khớp nhau.

Chạy: python export_exchange.py   (chạy sau, hoặc thay cho, generate_archi_model.py)
"""
import os
from xml.sax.saxutils import escape

from generate_archi_model import build_model

# Màu mặc định của Archi khi phần tử không đặt màu riêng
DEFAULT_FILL = {
    "business": "#ffffb5",
    "application": "#b5ffff",
    "technology": "#c9e7b7",
    "motivation": "#ccccff",
    "strategy": "#f5deaa",
    "other": "#ffffff",
}
IMPL_FILL = {"WorkPackage": "#ffe0e0", "Deliverable": "#ffe0e0", "ImplementationEvent": "#ffe0e0",
             "Plateau": "#e0ffe0", "Gap": "#e0ffe0"}
DEFAULT_LINE = "#5c5c5c"
ACCESS = {"0": "Write", "1": "Read", "2": "Access", "3": "ReadWrite"}
FOLDER_ORDER = ["strategy", "business", "application", "technology", "motivation", "implementation_migration", "other"]


def rgb(hex_):
    h = hex_.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def style(ind, fill=None, line=None, conn=False):
    out = [f"{ind}<style>"]
    if fill:
        r, g, b = rgb(fill)
        out.append(f'{ind}  <fillColor r="{r}" g="{g}" b="{b}" a="100" />')
    if line:
        r, g, b = rgb(line)
        alpha = "" if conn else ' a="100"'
        out.append(f'{ind}  <lineColor r="{r}" g="{g}" b="{b}"{alpha} />')
    out += [f'{ind}  <font name="Segoe UI" size="9">', f'{ind}    <color r="0" g="0" b="0" />',
            f"{ind}  </font>", f"{ind}</style>"]
    return out


def export(m):
    el_info = {}
    for key in FOLDER_ORDER:
        for el in m.folders[key]:
            el_info[el["id"]] = (key, el["xsi_type"])

    L = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<model xmlns="http://www.opengroup.org/xsd/archimate/3.0/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.opengroup.org/xsd/archimate/3.0/ http://www.opengroup.org/xsd/archimate/3.1/archimate3_Diagram.xsd" '
         'identifier="m_student360_btl">',
         f"  <name>{escape(m.model_name)}</name>",
         "  <elements>"]
    for key in FOLDER_ORDER:
        for el in m.folders[key]:
            L.append(f'    <element identifier="{el["id"]}" xsi:type="{el["xsi_type"]}">')
            L.append(f'      <name>{escape(el["name"])}</name>')
            if el["doc"]:
                L.append(f'      <documentation>{escape(el["doc"])}</documentation>')
            L.append("    </element>")
    L.append("  </elements>")

    L.append("  <relationships>")
    for r in m.relations:
        t = r["xsi_type"].replace("Relationship", "")
        attrs = f'identifier="{r["id"]}" source="{r["source"]}" target="{r["target"]}" xsi:type="{t}"'
        if t == "Access":
            attrs += f' accessType="{ACCESS[r["access_type"] or "0"]}"'
        if r["strength"]:
            attrs += f' modifier="{escape(r["strength"], {chr(34): "&quot;"})}"'
        if r["name"]:
            L.append(f"    <relationship {attrs}>")
            L.append(f'      <name>{escape(r["name"])}</name>')
            L.append("    </relationship>")
        else:
            L.append(f"    <relationship {attrs} />")
    L.append("  </relationships>")

    L += ["  <views>", "    <diagrams>"]
    for v in m.views:
        L.append(f'      <view identifier="{v.id}" xsi:type="Diagram">')
        L.append(f"        <name>{escape(v.name)}</name>")
        conns = []

        def node(n, ind):
            x, y, w, h = int(n["abs_x"]), int(n["abs_y"]), int(n["w"]), int(n["h"])
            if n["kind"] == "Group":
                L.append(f'{ind}<node identifier="{n["id"]}" x="{x}" y="{y}" w="{w}" h="{h}" xsi:type="Container">')
                L.append(f'{ind}  <label>{escape(n["name"])}</label>')
                L.extend(style(ind + "  ", n["fillColor"], n["lineColor"]))
            elif n["kind"] == "Note":
                L.append(f'{ind}<node identifier="{n["id"]}" xsi:type="Label" x="{x}" y="{y}" w="{w}" h="{h}">')
                L.append(f'{ind}  <label>{escape(n["content"])}</label>')
                L.extend(style(ind + "  ", n["fillColor"], n["lineColor"]))
            else:
                key, typ = el_info[n["elem_id"]]
                fill = n["fillColor"] or (IMPL_FILL.get(typ) if key == "implementation_migration" else DEFAULT_FILL[key])
                L.append(f'{ind}<node identifier="{n["id"]}" elementRef="{n["elem_id"]}" xsi:type="Element" x="{x}" y="{y}" w="{w}" h="{h}">')
                L.extend(style(ind + "  ", fill, n["lineColor"] or DEFAULT_LINE))
            for ch in n["children"]:
                node(ch, ind + "  ")
            L.append(f"{ind}</node>")
            conns.extend(n["connections"])

        for ch in v.children:
            node(ch, "        ")
        for c in conns:
            L.append(f'        <connection identifier="{c["id"]}" relationshipRef="{c["rel_id"]}" xsi:type="Relationship" '
                     f'source="{c["source"]}" target="{c["target"]}">')
            L.extend(style("          ", None, c["lineColor"] or "#000000", conn=True))
            for sx, sy, ex, ey in c["bendpoints"]:
                sxc, syc = v.center(c["source"])
                # Archi lưu độ lệch đã làm tròn về số nguyên, rồi cộng với tâm (số nguyên) của hình nguồn
                L.append(f'          <bendpoint x="{int(sxc) + int(sx)}" y="{int(syc) + int(sy)}" />')
            L.append("        </connection>")
        L.append("      </view>")
    L += ["    </diagrams>", "  </views>", "</model>"]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "student360_tv1_togaf_exchange.xml")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(export(build_model()))
    print("Generated exchange file:", os.path.abspath(out))
