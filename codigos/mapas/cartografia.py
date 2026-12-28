import json
import sys
from collections import Counter

from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

pdfmetrics.registerFont(TTFont("sans", sys.argv[1]))
g = json.load(open("geom.json"))
p = Canvas("mosaico2238.pdf", pagesize=(1024, 512), pageCompression=1)
p.setTitle("Lomba Grande (RS) • Recortes 2236–2239 e 2289–2292")
p.setSubject(
    "Jilin-1, CHMv2 e rede aérea BDGD (RGE, 2025). SIRGAS 2000 / UTM 22S. Oito recortes de 256 por 256 pixels."
)
p.setAuthor("Breno Braga Galvão")
p.drawImage("basecarto.png", 0, 0, 1024, 512)


def xy(a, b, *other):
    return ((a - g["left"]) * 2, 512 + (b - g["top"]) * 2)


def fill(c, alpha=1):
    p.setFillColor(HexColor(c))
    p.setFillAlpha(alpha)


def stroke(c, width, alpha=1):
    p.setStrokeColor(HexColor(c))
    p.setStrokeAlpha(alpha)
    p.setLineWidth(width)


def path(pts, close=False, pa=None):
    q = p.beginPath() if pa is None else pa
    q.moveTo(*xy(*pts[0]))
    for pt in pts[1:]:
        q.lineTo(*xy(*pt))
    if close:
        q.close()
    return q


blue = "#0B2044"
p.saveState()
stroke("#ffffff", 1.65, 0.58)
p.setDash(7, 6)
for x in [256, 512, 768]:
    p.line(x, 0, x, 512)
p.line(0, 256, 1024, 256)
p.restoreState()
p.setLineJoin(1)
p.setLineCap(1)
cats = Counter()
for op in [0, 1]:
    for obj in sorted(g["polys"], key=lambda r: -r["r"]):
        if obj["h"] <= 0:
            continue
        cat = 3 if obj["h"] <= 6 else obj["r"]
        if cat == 3 and op == 1 or cat != 3 and op == 0:
            continue
        cats[cat] += 1
        shape = obj["geo"]
        polys = (
            [shape["coordinates"]]
            if shape["type"] == "Polygon"
            else shape["coordinates"]
        )
        for poly in polys:
            q = p.beginPath()
            for ring in poly:
                path(ring, True, q)
            if cat == 3:
                stroke("#031C31", 4, 0.76)
                p.drawPath(q, stroke=1, fill=0)
                stroke("#90E9FF", 2.4)
                fill("#4BD4FF", 0.14)
            else:
                stroke("#350E0A", 3.9, 0.85)
                p.drawPath(q, stroke=1, fill=0)
                stroke("#FF354B" if cat == 1 else "#FFAC0A", 2.35)
                fill("#FF1B34" if cat == 1 else "#FF9700", 0.77)
            p.drawPath(q, stroke=1, fill=1, fillMode=0)
print(cats)
assert cats == {1: 24, 2: 13, 3: 31}
for c, w in [(blue, 6.4), ("#FFFFFF", 3)]:
    stroke(c, w)
    for lines in g["lines"]:
        for pts in lines:
            p.drawPath(path(pts), stroke=1, fill=0)
stroke("#FFFFFF", 2.1)
fill(blue)
for pt in g["poles"]:
    p.circle(*xy(*pt), 4.9, fill=1, stroke=1)


def plate(x, y, w, h):
    fill("#081F38", 0.86)
    p.roundRect(x, y, w, h, 4, fill=1, stroke=0)
    fill("#ffffff")


plate(16, 14, 209, 34)
stroke("#ffffff", 3)
p.line(30, 30, 158, 30)
p.line(30, 24, 30, 36)
p.line(158, 24, 158, 36)
p.setFont("sans", 19)
p.drawString(167, 23.7, "64 m")
plate(965, 437, 40, 60)
p.setFont("sans", 19)
p.drawCentredString(985, 444, "N")
arrow = p.beginPath()
arrow.moveTo(985, 492)
arrow.lineTo(974, 463)
arrow.lineTo(985, 469)
arrow.lineTo(996, 463)
arrow.close()
p.drawPath(arrow, fill=1, stroke=0)
p.showPage()
p.save()
