"""Prepara os quatro painéis que prioridades.js completa com a seleção final."""

import csv
import io
import json
import sys
from pathlib import Path

import fitz
import numpy as np
import shapely as sh
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

D = Path(".")
for f, n in [("Lato", "400Regular"), ("LB", "700Bold")]:
    pdfmetrics.registerFont(TTFont(f, str(Path(sys.argv[1]) / ("Lato_" + n + ".ttf"))))
W, H = 970.44048, 392.48617
s = 324.89856
x = 338.6304
y = 38.82720724
top = H - y - s
navy = "#143452"
dark = "#112243"
white = "#FFFFFF"
muted = "#405C70"
colors = {1: "#FF3046", 2: "#FF9D00"}

newt = 99
ab = {99: (87, 84), 871: (100, 43), 2345: (132, 81), 4252: (48, 70)}
marks = {
    99: [(99, 34, 82, 58), (21, 34, 39.30, 57.77)],
    871: [(60, 55, 68, 71.25), (114, 56, 120.75, 36.75)],
    2345: [(87, 72, 116.5, 71.25), (87, 45, 118.25, 45.25)],
    4252: [(71, 28, 52.25, 39.5), (76, 72, 91.5, 52.75)],
}
dados = Path(__file__).resolve().parents[2] / "dados/prioridades_integracao.csv"
csv0 = list(csv.DictReader(dados.open(encoding="utf-8")))


def plot(j, t):
    dd = "."
    st = io.BytesIO()
    c = Canvas(st, pagesize=(W, H), invariant=1)
    c.setTitle(f"Recorte {t} | Prioridades para vistoria")
    c.setAuthor("Breno Braga Galvão")

    def text(a, b, string, sz=14, bold=False, color=navy, cent=False):
        font = "LB" if bold else "Lato"
        c.setFont(font, sz)
        c.setFillColor(HexColor(color))
        w = pdfmetrics.stringWidth(string, font, sz)
        assert a + w / (2 if cent else 1) <= W, (a, string, w)
        (c.drawCentredString if cent else c.drawString)(a, H - b, string)

    def ln(a, b, d, e, color=navy, w=1):
        c.setLineWidth(w)
        c.setStrokeColor(HexColor(color))
        c.line(a, H - b, d, H - e)

    def dot(a, b, r, color, edge=white, w=1):
        c.setFillColor(HexColor(color))
        c.setStrokeColor(HexColor(edge))
        c.setLineWidth(w)
        c.circle(a, H - b, r, fill=1, stroke=1)

    def badge(a, b, prop):
        co = colors[prop["cat"]]
        label = "AB"[prop["cat"] - 1]
        dot(a, b, 10.7, dark, co, 2.45)
        text(a, b + 5.15, label, 14.9, True, white, True)

    img = np.load(f"{dd}/rgb_{t}.npy").transpose(1, 2, 0).copy()
    im = ImageReader(
        io.BytesIO(
            fitz.Pixmap(fitz.csRGB, 256, 256, img.tobytes(), False).tobytes("png")
        )
    )
    for a, b in [
        (2.88, f"Imagem de satélite  ·  Recorte {t}"),
        (x, "Exemplos para vistoria" if t == newt else "Prioridades para vistoria"),
    ]:
        c.drawImage(im, a, y, s, s)
        text(a + s / 2, 19.2, b, 17.75, True, cent=True)
        ln(a + 2, 368.3, a + s / 4 + 2, 368.3, navy, 3)
        text(a + s / 4 + 11, 373, "32 m", 14)
        text(a + s - 30, 373, "N", 14, True)
        u = a + s - 11
        ln(u, 373, u, 362, navy, 1.5)
        ln(u, 361.5, u - 3.2, 366, navy, 1.4)
        ln(u, 361.5, u + 3.2, 366, navy, 1.4)
    all_geo = json.load(open(f"{dd}/geometrias_{t}.json"))["features"]
    values = {int(row["sid"]): row for row in csv0 if int(row["tile"]) == t}
    pairs = {}
    for g in all_geo:
        p = g["properties"]
        sid = p["sid"]
        if p["atual"] != 2 or not (p["h5"] > 6 and 0 <= p["d_m"] <= 3):
            continue
        row = values[sid]
        assert p["cat"] == int(row["classe_mapa"]) and p["cat"] in (1, 2)
        assert p["cat"] == (1 if p["d_m"] == 0 else 2)
        assert abs(float(row["d_m"]) - p["d_m"]) < 1e-6 and float(row["h5"]) == p["h5"]
        pairs[sid] = (p, g["geometry"])
    assert len(pairs) == [14, 15, 5, 15][j]
    assert set(pairs) == {
        i for i, row in values.items() if int(row["classe_mapa"]) in (1, 2)
    }
    c.saveState()
    c.translate(x, y + s)
    c.scale(s / 128, -s / 128)
    c.setLineJoin(1)
    c.setLineCap(1)
    clip = c.beginPath()
    clip.rect(0, 0, 128, 128)
    c.clipPath(clip, stroke=0)
    # A etapa seguinte escreve os polígonos finais com os identificadores de segmento.
    for p, g in pairs.values():
        cat = p["cat"]
        path = c.beginPath()
        for part in [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]:
            for ring in part:
                path.moveTo(*ring[0])
                for pt in ring[1:]:
                    path.lineTo(*pt)
                path.close()
        c.saveState()
        c.setStrokeColor(HexColor(colors[cat]))
        c.setFillColor(HexColor(colors[cat]))
        c.setLineWidth(0.76)
        c.setFillAlpha(0.39)
        c.drawPath(path, stroke=1, fill=1, fillMode=0)
        c.restoreState()
    net = json.load(open(f"{dd}/rede_{t}.json"))
    for color, lw in [(dark, 3.35), (white, 1.48)]:
        c.setStrokeColor(HexColor(color))
        c.setLineWidth(lw / 2.54)
        for line in net["linhas"]:
            line = line["coordinates"]
            q = c.beginPath()
            q.moveTo(*line[0])
            for pt in line[1:]:
                q.lineTo(*pt)
            c.drawPath(q, stroke=1, fill=0)
    for po in net["postes"]:
        c.setFillColor(HexColor(dark))
        c.setStrokeColor(HexColor(white))
        c.setLineWidth(0.50 if j == 0 else 0.39)
        c.circle(*po["coordinates"], 1.48 if j == 0 else 1.08, fill=1, stroke=1)
    c.restoreState()
    for i, sid in enumerate(ab[t]):
        p, g = pairs[sid]
        assert p["cat"] == i + 1
        u, v, q, r = marks[t][i]
        assert sh.contains_xy(sh.from_geojson(json.dumps(g)), q, r), (t, sid)
        u = x + u * s / 128
        v = top + v * s / 128
        q = x + q * s / 128
        r = top + r * s / 128
        ln(u, v, q, r, dark, 2.65)
        ln(u, v, q, r, white, 1.35)
        dot(q, r, 3.05, colors[i + 1], dark, 1.2)
        badge(u, v, p)
    # A mesma condição de altura vale para as duas relações espaciais.
    text(823, 19.2, "Altura estimada acima de 6 m", 17.75, True, cent=True)
    ln(683, 29, 964, 29, "#BDCCD7", 1)
    for i, (tit, desc) in enumerate(
        [
            ("Interseção em planta", "A linha toca ou cruza o segmento."),
            ("Proximidade lateral", "Até 3 m da linha, sem tocá-la."),
        ]
    ):
        y1 = 55 + i * 60
        c.setFillColor(HexColor(colors[i + 1]))
        c.roundRect(685, H - y1 - 2, 18, 15, 2.2, stroke=0, fill=1)
        text(715, y1, tit, 18, True)
        text(715, y1 + 21, desc, 15.3, False, muted)
    ln(683, 152, 964, 152, "#BDCCD7", 1)
    yp = 188.5
    ln(683, yp, 707, yp, dark, 4.8)
    ln(683, yp, 707, yp, white, 1.75)
    dot(695, yp, 4.3, dark)
    text(715, yp + 5, "Poste e linha aérea", 16.0)
    c.setFillColor(HexColor("#EDF3F6"))
    c.rect(683, H - 253, 281, 28, fill=1, stroke=0)
    text(823.5, 244.3, "Altura estimada e distância", 16.25, True, navy, True)
    for i, sid in enumerate(ab[t]):
        p = pairs[sid][0]
        pos = 272 + i * 36
        badge(700, pos, p)
        text(725, pos + 5.7, f"H = {p['h5']:.0f} m", 16.7, True)
        text(840, pos + 5.7, f"d = {p['d_m']:.2f} m".replace(".", ","), 16.7, True)
        ln(683, pos + 18, 964, pos + 18, "#D4E0E8", 0.93)
    text(683, 351, "Jilin-1, CHMv2 e BDGD (RGE, 2025).", 13.1, False, muted)
    text(683, 373, "SIRGAS 2000 / UTM 22S.", 13.1, False, muted)
    c.save()
    path = D / f"base{j}.pdf"
    path.write_bytes(st.getvalue())
    doc = fitz.open(path)
    page = doc[0]
    assert (
        len(page.get_images()) == 1
        and fitz.Pixmap(doc, page.get_images()[0][0]).samples == img.tobytes()
    )


for j, t in enumerate(ab):
    plot(j, t)
