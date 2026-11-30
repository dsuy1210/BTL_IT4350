"""Tiện ích nhỏ để vẽ sơ đồ SVG chuẩn ArchiMate 3.x (Motivation, Implementation & Migration) — không cần cài thư viện ngoài."""
from html import escape

FONT = "Inter, 'Segoe UI', 'DejaVu Sans', Arial, sans-serif"


def wrap(text, max_chars):
    out = []
    for para in text.split("\n"):
        line = ""
        for w in para.split():
            if len(line) + len(w) + (1 if line else 0) <= max_chars:
                line = (line + " " + w).strip()
            else:
                if line:
                    out.append(line)
                line = w
        out.append(line)
    return out


class Svg:
    def __init__(self, w, h, bg="#ffffff"):
        self.w, self.h = w, h
        self.parts = []
        self.defs = []
        self.bg = bg

    def add(self, s):
        self.parts.append(s)

    def text(self, x, y, txt, size=13, weight="400", fill="#1f2937", anchor="middle",
             max_chars=None, lh=None, italic=False, valign="middle"):
        lines = wrap(txt, max_chars) if max_chars else txt.split("\n")
        lh = lh or size * 1.28
        total = lh * (len(lines) - 1)
        if valign == "middle":
            y0 = y - total / 2
        elif valign == "top":
            y0 = y + size * 0.9
        else:
            y0 = y - total
        st = ' font-style="italic"' if italic else ""
        for i, ln in enumerate(lines):
            self.add(
                f'<text x="{x}" y="{y0 + i * lh:.1f}" font-family="{FONT}" font-size="{size}" '
                f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" '
                f'dominant-baseline="central"{st}>{escape(ln)}</text>')

    def rect(self, x, y, w, h, fill="#fff", stroke="#333", sw=1.5, rx=0, dash=None, extra=""):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" '
                 f'stroke="{stroke}" stroke-width="{sw}"{d} {extra}/>')

    def chamfer_rect(self, x, y, w, h, cut=10, fill="#EAE2FF", stroke="#6D28D9", sw=1.6, dash=None):
        """Hình chữ nhật vát góc chuẩn ArchiMate cho tầng Motivation."""
        pts = [
            (x + cut, y), (x + w - cut, y),
            (x + w, y + cut), (x + w, y + h - cut),
            (x + w - cut, y + h), (x + cut, y + h),
            (x, y + h - cut), (x, y + cut),
        ]
        p = " ".join(f"{px},{py}" for px, py in pts)
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<polygon points="{p}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d} '
                 f'stroke-linejoin="round"/>')

    def deliverable_shape(self, x, y, w, h, fill="#FEF3C7", stroke="#B45309", sw=1.6):
        """Hình tài liệu đáy lượn sóng chuẩn ArchiMate cho Deliverable."""
        wave = 9
        d = (f"M {x},{y} L {x + w},{y} L {x + w},{y + h - wave} "
             f"Q {x + w * 0.75},{y + h - wave * 2.2} {x + w * 0.5},{y + h - wave} "
             f"Q {x + w * 0.25},{y + h + wave * 0.4} {x},{y + h - wave} Z")
        self.add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>')

    def line(self, pts, stroke="#1f2937", sw=1.6, dash=None, marker=None, mstart=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        m = f' marker-end="url(#{marker})"' if marker else ""
        ms = f' marker-start="url(#{mstart})"' if mstart else ""
        p = " ".join(f"{x},{y}" for x, y in pts)
        self.add(f'<polyline points="{p}" fill="none" stroke="{stroke}" stroke-width="{sw}"{d}{m}{ms} '
                 f'stroke-linejoin="round"/>')

    def badge(self, x, y, txt, fill="#EDE9FE", stroke="#6D28D9", text_fill="#4C1D95"):
        w = max(28, len(txt) * 7.2 + 12)
        self.rect(x - w / 2, y - 10, w, 20, fill=fill, stroke=stroke, sw=1.2, rx=10)
        self.text(x, y, txt, size=11, weight="700", fill=text_fill)

    def save(self, path):
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}"><defs>{"".join(self.defs)}</defs>'
                f'<rect width="100%" height="100%" fill="{self.bg}"/>')
        with open(path, "w", encoding="utf-8") as f:
            f.write(head + "".join(self.parts) + "</svg>")
