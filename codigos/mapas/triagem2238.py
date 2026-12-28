"""Desenha as duas vistas do recorte 2238 usadas no slide 55."""

import json
import sys
from pathlib import Path

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

d = Path(".")
f = d
features = {
    i["properties"]["sid"]: i
    for i in json.loads((d / "geometrias_2238.json").read_text())["features"]
}
linhas = json.loads((d / "rede_2238.json").read_text())["linhas"]
pdfmetrics.registerFont(TTFont("LatoB", str(Path(sys.argv[1]) / "Lato_700Bold.ttf")))
c = Canvas(
    str(f / "triagem2238.pdf"), pagesize=(480, 240), pageCompression=1, invariant=True
)
c.setTitle("Lomba Grande | Recorte 2238 | Critérios de vistoria")
c.setAuthor("Breno Braga Galvão")
c.setSubject(
    "Jilin-1, CHMv2 e traçado da BDGD (RGE, 2025). Segmentos A (22380135) e B (22380116). SIRGAS 2000 / UTM 22S."
)
ink = "#092841"
white = "#FFFFFF"
blue = "#56D7FF"
gold = "#FFBC15"


def pt(x, y):
    return (x - 38) * 6, (110 - y) * 6


def stroke(col, w):
    c.setStrokeColor(col)
    c.setLineWidth(w)


def path(coords, closed=False):
    p = c.beginPath()
    p.moveTo(*pt(*coords[0]))
    for a in coords[1:]:
        p.lineTo(*pt(*a))
    if closed:
        p.close()
    return p


for selected in [135, 116]:
    c.saveState()
    c.setLineCap(1)
    c.setLineJoin(1)
    c.drawImage("conclusao/qa/lomba2238.png", *pt(0, 128), width=768, height=768)
    for sid, col in [(135, blue), (116, gold)]:
        rings = features[sid]["geometry"]["coordinates"]
        assert len(rings) == 1
        active = sid == selected
        p = path(rings[0], True)
        if active:
            c.saveState()
            c.setFillColor(col)
            c.setFillAlpha(0.38)
            c.drawPath(p, stroke=0, fill=1)
            c.restoreState()
        stroke(ink, 4.5 if active else 3.1)
        c.drawPath(p)
        stroke(col if active else white, 2.9 if active else 1.5)
        c.drawPath(p)
    for col, w in [(ink, 4.4), (white, 1.65)]:
        stroke(col, w)
        for l in linhas:
            c.drawPath(path(l["coordinates"]))
    for sid, s, orig, target, col in [
        (135, "A", (108.0, 100.5), (92, 97.5), blue),
        (116, "B", (49, 80), (66, 83), gold),
    ]:
        active = sid == selected
        fill = col if active else white
        x, y = pt(*orig)
        a, b = pt(*target)
        for k, w in [(ink, 4.6), (fill, 2.1)]:
            stroke(k, w)
            c.line(x, y, a, b)
        c.setFillColor(fill)
        stroke(ink, 1.4)
        c.circle(a, b, 3.6, fill=1, stroke=1)
        c.setFillColor(ink)
        stroke(fill, 2.5)
        c.circle(x, y, 15.5, stroke=1, fill=1)
        c.setFillColor(white)
        c.setFont("LatoB", 21)
        c.drawCentredString(x, y - 7.5, s)
    c.setFillColor(ink)
    c.roundRect(14, 10, 116, 24, 4, stroke=0, fill=1)
    stroke(white, 2.8)
    c.line(23, 22, 83, 22)
    c.line(23, 19, 23, 25)
    c.line(83, 19, 83, 25)
    c.setFont("LatoB", 14)
    c.setFillColor(white)
    c.drawString(90, 17, "10 m")
    c.restoreState()
    c.showPage()
c.save()
