"""Render SVG -> PNG bang Playwright/Chromium. Chay: python render_png.py ../bpmn_exception_flow.svg"""
import sys, re, pathlib
from playwright.sync_api import sync_playwright
svg = pathlib.Path(sys.argv[1]).resolve()
m = re.search(r'width="(\d+)" height="(\d+)"', svg.read_text(encoding="utf-8"))
w, h = int(m.group(1)), int(m.group(2))
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": w, "height": h})
    pg.goto(svg.as_uri())
    pg.screenshot(path=str(svg.with_suffix(".png")))
    b.close()
print("png ok")
