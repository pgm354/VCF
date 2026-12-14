"""Genera proyecto/Explicacion_proyecto.pdf: el proyecto IPP explicado con comparaciones futboleras.

Uso (desde VCF, en Windows por las fuentes Segoe UI):
    python proyecto/make_explicacion_pdf.py proyecto/Explicacion_proyecto.pdf
Si existen /tmp/original_0000.png y /tmp/III_q{32,128}_decoded_0000.png (los genera notebooks/IPP.ipynb),
incluye recortes reales de los frames; si no, omite esa figura.
"""
import io
import math
import os
import sys

from PIL import Image as PILImage
from reportlab.graphics.charts.lineplots import LinePlot
from reportlab.graphics.shapes import Circle, Drawing, Line, Polygon, Rect, String
from reportlab.graphics.widgets.markers import makeMarker
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, Image, KeepTogether, NextPageTemplate, PageBreak,
                                PageTemplate, Paragraph, Spacer, Table, TableStyle)

OUT = sys.argv[1]

F = "C:/Windows/Fonts/"
for name, file in (("UI", "segoeui"), ("UI-B", "segoeuib"), ("UI-I", "segoeuii"), ("UI-L", "segoeuil"),
                   ("UI-SB", "seguisb"), ("UI-BL", "seguibl"), ("SYM", "seguisym")):
    pdfmetrics.registerFont(TTFont(name, F + file + ".ttf"))
registerFontFamily("UI", normal="UI", bold="UI-B", italic="UI-I", boldItalic="UI-B")

# ---------- Colores ----------
GRASS = colors.HexColor("#1F7A44")
GRASS_D = colors.HexColor("#17643A")
GRASS_DD = colors.HexColor("#0E3B22")
GRASS_L = colors.HexColor("#E6F4EA")
NAVY = colors.HexColor("#14233A")
INK = colors.HexColor("#202A36")
GREY = colors.HexColor("#5B6573")
LINE = colors.HexColor("#D5DBE2")
BG = colors.HexColor("#F3F6F8")
GOLD = colors.HexColor("#E3A008")
GOLD_L = colors.HexColor("#FFF5D6")
BLUE = colors.HexColor("#1F6FB2")
BLUE_L = colors.HexColor("#E5F0FA")
RED = colors.HexColor("#C2410C")
RED_L = colors.HexColor("#FDECE3")
WHITE = colors.white

W, H = A4
M = 17 * mm
CW = W - 2 * M  # ancho útil

S = {
    "h1": ParagraphStyle("h1", fontName="UI-BL", fontSize=19, leading=23, textColor=NAVY, spaceAfter=2),
    "kicker": ParagraphStyle("kicker", fontName="UI-SB", fontSize=8.5, leading=11, textColor=GRASS),
    "lead": ParagraphStyle("lead", fontName="UI-L", fontSize=11, leading=15.5, textColor=GREY, spaceAfter=6),
    "h2": ParagraphStyle("h2", fontName="UI-B", fontSize=12.5, leading=16, textColor=NAVY, spaceBefore=8, spaceAfter=4),
    "body": ParagraphStyle("body", fontName="UI", fontSize=9.6, leading=14, textColor=INK, spaceAfter=4),
    "bullet": ParagraphStyle("bullet", fontName="UI", fontSize=9.4, leading=13.6, textColor=INK, leftIndent=11,
                             bulletIndent=1, spaceAfter=2),
    "small": ParagraphStyle("small", fontName="UI", fontSize=8.2, leading=11.5, textColor=GREY),
    "cap": ParagraphStyle("cap", fontName="UI-I", fontSize=8.2, leading=11, textColor=GREY, alignment=TA_CENTER),
    "callh": ParagraphStyle("callh", fontName="UI-B", fontSize=8, leading=10, textColor=GRASS_D),
    "call": ParagraphStyle("call", fontName="UI", fontSize=9.4, leading=13.6, textColor=INK),
    "cardt": ParagraphStyle("cardt", fontName="UI-B", fontSize=10.5, leading=13.5, textColor=NAVY),
    "card": ParagraphStyle("card", fontName="UI", fontSize=8.9, leading=12.6, textColor=INK),
    "cell": ParagraphStyle("cell", fontName="UI", fontSize=8.8, leading=12, textColor=INK),
    "cellb": ParagraphStyle("cellb", fontName="UI-SB", fontSize=8.8, leading=12, textColor=NAVY),
    "cellw": ParagraphStyle("cellw", fontName="UI-SB", fontSize=8.8, leading=12, textColor=WHITE),
    "num": ParagraphStyle("num", fontName="UI-BL", fontSize=22, leading=24, textColor=WHITE, alignment=TA_CENTER),
    "quote": ParagraphStyle("quote", fontName="UI-I", fontSize=10.5, leading=15, textColor=NAVY),
}


def P(text, style="body"):
    return Paragraph(text, S[style])


def bullets(items, style="bullet"):
    return [Paragraph(t, S[style], bulletText="•") for t in items]


# ---------- Bloques visuales ----------
def boxed(flowables, bg, bar=None, pad=9, width=CW):
    t = Table([[flowables]], colWidths=[width])
    style = [("BACKGROUND", (0, 0), (-1, -1), bg), ("LEFTPADDING", (0, 0), (-1, -1), pad + (4 if bar else 0)),
             ("RIGHTPADDING", (0, 0), (-1, -1), pad), ("TOPPADDING", (0, 0), (-1, -1), pad - 2),
             ("BOTTOMPADDING", (0, 0), (-1, -1), pad), ("ROUNDEDCORNERS", [6, 6, 6, 6])]
    if bar:
        style.append(("LINEBEFORE", (0, 0), (0, -1), 4, bar))
    t.setStyle(TableStyle(style))
    return t


def futbol(text, title="COMO EN EL FÚTBOL", width=CW):
    """Recuadro verde con la comparación futbolera."""
    head = Paragraph(f'<font name="SYM" color="#17643A">\u26bd</font>  {title}', S["callh"])
    return boxed([head, Spacer(1, 3), P(text, "call")], GRASS_L, GRASS, width=width)


def dato(text, title="EN NUESTRO PROYECTO", width=CW):
    head = Paragraph(title, ParagraphStyle("x", parent=S["callh"], textColor=BLUE))
    return boxed([head, Spacer(1, 3), P(text, "call")], BLUE_L, BLUE, width=width)


def ojo(text, title="OJO", width=CW):
    head = Paragraph(title, ParagraphStyle("x", parent=S["callh"], textColor=RED))
    return boxed([head, Spacer(1, 3), P(text, "call")], RED_L, RED, width=width)


def card(title, body, bg=BG, width=None):
    content = [P(title, "cardt"), Spacer(1, 3)] + ([P(body, "card")] if isinstance(body, str) else body)
    return boxed(content, bg, width=width or CW)


def grid(cards, cols=2, gap=6):
    cw = (CW - gap * (cols - 1)) / cols
    rows = []
    for i in range(0, len(cards), cols):
        row = []
        for c in cards[i:i + cols]:
            title, body, bg = c
            row.append(card(title, body, bg, width=cw))
        row += [""] * (cols - len(row))
        rows.append(row)
    t = Table(rows, colWidths=[cw + gap] * (cols - 1) + [cw], hAlign="LEFT")
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), gap),
                           ("TOPPADDING", (0, 0), (-1, -1), 0)]))
    return t


def table(rows, widths, header_bg=NAVY):
    data = [[P(c, "cellw") for c in rows[0]]] + [[P(c, "cell") if j else P(c, "cellb") for j, c in enumerate(r)]
                                                  for r in rows[1:]]
    t = Table(data, colWidths=widths, hAlign="LEFT")
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), header_bg),
                           ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, BG]),
                           ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                           ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                           ("LEFTPADDING", (0, 0), (-1, -1), 6)]))
    return t


def section(num, kicker, title, lead):
    badge = Table([[P(str(num), "num")]], colWidths=[15 * mm], rowHeights=[15 * mm])
    badge.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), GRASS), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                               ("ROUNDEDCORNERS", [7, 7, 7, 7])]))
    t = Table([[badge, [P(kicker.upper(), "kicker"), P(title, "h1")]]], colWidths=[19 * mm, CW - 19 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    return [t, Spacer(1, 4), P(lead, "lead")]


# ---------- Dibujos ----------
def arrow(d, pts, col=GREY, w=1.2):
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        d.add(Line(x1, y1, x2, y2, strokeColor=col, strokeWidth=w))
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    a = math.atan2(y2 - y1, x2 - x1)
    s = 5
    d.add(Polygon([x2, y2, x2 - s * math.cos(a) + s * .55 * math.sin(a), y2 - s * math.sin(a) - s * .55 * math.cos(a),
                   x2 - s * math.cos(a) - s * .55 * math.sin(a), y2 - s * math.sin(a) + s * .55 * math.cos(a)],
                  fillColor=col, strokeColor=col, strokeWidth=.5))


def box(d, x, y, w, h, text, fill, stroke, fc=NAVY, font="UI-SB", fs=8.2):
    d.add(Rect(x, y, w, h, rx=5, ry=5, fillColor=fill, strokeColor=stroke, strokeWidth=1))
    lines = text.split("\n")
    total = len(lines) * (fs + 2)
    for i, ln in enumerate(lines):
        d.add(String(x + w / 2, y + h / 2 + total / 2 - (i + 1) * (fs + 2) + 2.5, ln, fontName=font, fontSize=fs,
                     fillColor=fc, textAnchor="middle"))


def pitch_lines(d, x, y, w, h, col=WHITE, sw=1.2):
    d.add(Rect(x, y, w, h, fillColor=None, strokeColor=col, strokeWidth=sw))
    d.add(Line(x + w / 2, y, x + w / 2, y + h, strokeColor=col, strokeWidth=sw))
    d.add(Circle(x + w / 2, y + h / 2, h * .16, fillColor=None, strokeColor=col, strokeWidth=sw))
    for side in (0, 1):
        bx = x if side == 0 else x + w - w * .16
        d.add(Rect(bx, y + h * .2, w * .16, h * .6, fillColor=None, strokeColor=col, strokeWidth=sw))
        sx = x if side == 0 else x + w - w * .06
        d.add(Rect(sx, y + h * .36, w * .06, h * .28, fillColor=None, strokeColor=col, strokeWidth=sw))


def grass(d, x, y, w, h, stripes=12):
    sw = w / stripes
    for i in range(stripes):
        d.add(Rect(x + i * sw, y, sw + .5, h, fillColor=GRASS if i % 2 else GRASS_D, strokeColor=None))


def bars_iii_vs_ipp():
    """Bytes por frame: III (real) e IPP (ilustrativo)."""
    dw, dh = CW, 150
    d = Drawing(dw, dh)
    d.add(Rect(0, 0, dw, dh, rx=8, ry=8, fillColor=BG, strokeColor=None))
    n, bw, gap = 16, 11, 4
    for row, (label, sub, vals, y0) in enumerate((
            ("III", "real: ~31,5 KB cada frame", [31.5] * n, 82),
            ("IPP", "ilustrativo: aún no medido", [31.5 if i % 16 == 0 else 6 for i in range(n)], 14))):
        d.add(String(14, y0 + 38, label, fontName="UI-BL", fontSize=16, fillColor=NAVY))
        d.add(String(14, y0 + 24, sub, fontName="UI", fontSize=7.4, fillColor=GREY))
        x0 = 150
        for i, v in enumerate(vals):
            hh = v * 1.75
            is_i = row == 0 or i % 16 == 0
            d.add(Rect(x0 + i * (bw + gap), y0 + 4, bw, hh, rx=2, ry=2,
                       fillColor=GOLD if is_i else GRASS, strokeColor=None))
            d.add(String(x0 + i * (bw + gap) + bw / 2, y0 - 6, "I" if is_i else "P", fontName="UI-B", fontSize=6.5,
                         fillColor=GOLD if is_i else GRASS, textAnchor="middle"))
    d.add(String(14, 8, "altura de cada barra = lo que ocupa ese frame", fontName="UI-I", fontSize=7.4, fillColor=GREY))
    return d


def rd_chart():
    pts = [(6.2397, 5.2601), (4.9554, 7.1332), (4.1418, 8.8048), (3.1239, 11.809), (2.4992, 14.4515),
           (1.7422, 19.0151), (1.2928, 22.7984), (0.8107, 28.8121), (0.554, 33.6022)]
    qs = [8, 12, 16, 24, 32, 48, 64, 96, 128]
    dw, dh = CW * .58, 190
    d = Drawing(dw, dh)
    lp = LinePlot()
    lp.x, lp.y, lp.width, lp.height = 38, 34, dw - 52, dh - 52
    lp.data = [pts]
    lp.lines[0].strokeColor = GRASS
    lp.lines[0].strokeWidth = 2
    lp.lines[0].symbol = makeMarker("FilledCircle")
    lp.lines[0].symbol.fillColor = GRASS
    lp.lines[0].symbol.size = 5
    for ax in (lp.xValueAxis, lp.yValueAxis):
        ax.labels.fontName, ax.labels.fontSize, ax.labels.fillColor = "UI", 7.5, GREY
        ax.strokeColor = LINE
        ax.gridStrokeColor = colors.HexColor("#E8ECF0")
        ax.visibleGrid = True
    lp.xValueAxis.valueMin, lp.xValueAxis.valueMax, lp.xValueAxis.valueStep = 0, 7, 1
    lp.yValueAxis.valueMin, lp.yValueAxis.valueMax, lp.yValueAxis.valueStep = 0, 35, 5
    d.add(lp)
    sx = lambda v: lp.x + v / 7 * lp.width
    sy = lambda v: lp.y + v / 35 * lp.height
    for (b, r), q in zip(pts, qs):
        if q in (8, 32, 128):
            d.add(String(sx(b) + 5, sy(r) + 4, f"q={q}", fontName="UI-SB", fontSize=7.2, fillColor=NAVY))
    d.add(Circle(sx(2.4992), sy(14.4515), 7, fillColor=None, strokeColor=GOLD, strokeWidth=1.6))
    d.add(String(lp.x + lp.width / 2, 8, "Tasa: bits por píxel (lo que ocupa)", fontName="UI-SB", fontSize=7.8,
                 fillColor=GREY, textAnchor="middle"))
    d.add(String(6, dh - 10, "RMSE (error)", fontName="UI-SB", fontSize=7.8, fillColor=GREY))
    # flecha "mejor"
    arrow(d, [(dw - 30, dh - 40), (dw - 60, dh - 70)], col=GRASS_D, w=1.6)
    d.add(String(dw - 64, dh - 82, "mejor", fontName="UI-B", fontSize=8, fillColor=GRASS_D, textAnchor="end"))
    return d


def frames_strip():
    names = [("Original", "/tmp/original_0000.png"), ("III, q = 32 (2,50 bpp)", "/tmp/III_q32_decoded_0000.png"),
             ("III, q = 128 (0,55 bpp)", "/tmp/III_q128_decoded_0000.png")]
    if not all(os.path.isfile(f) for _, f in names):
        return None
    cells, caps = [], []
    w = (CW - 12) / 3
    for cap, f in names:
        im = PILImage.open(f).convert("RGB").crop((176, 150, 336, 270)).resize((480, 360), PILImage.NEAREST)
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=88)
        buf.seek(0)
        cells.append(Image(buf, width=w, height=w * .75))
        caps.append(P(cap, "cap"))
    t = Table([cells, caps], colWidths=[w + 6] * 3)
    t.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    return t


def pipeline():
    dw, dh = CW, 92
    d = Drawing(dw, dh)
    steps = [("-t  YCoCg", "Separar brillo\ny color", BLUE_L, BLUE), ("-T  2D-DCT 8×8", "Ordenar por\nimportancia", GRASS_L, GRASS),
             ("-a  deadzone (q)", "Tirar lo que\nno se ve", GOLD_L, GOLD), ("-c  TIFF", "Envasar\nal vacío", RED_L, RED)]
    bw, gap = (dw - 3 * 22) / 4, 22
    for i, (t1, t2, fill, stroke) in enumerate(steps):
        x = i * (bw + gap)
        d.add(Rect(x, 8, bw, 76, rx=8, ry=8, fillColor=fill, strokeColor=stroke, strokeWidth=1.2))
        d.add(String(x + bw / 2, 66, t1, fontName="UI-B", fontSize=8.6, fillColor=NAVY, textAnchor="middle"))
        for j, ln in enumerate(t2.split("\n")):
            d.add(String(x + bw / 2, 42 - j * 12, ln, fontName="UI", fontSize=8.6, fillColor=INK, textAnchor="middle"))
        if i < 3:
            arrow(d, [(x + bw + 3, 46), (x + bw + gap - 3, 46)], col=GREY)
    return d


def git_diagram():
    dw, dh = CW, 150
    d = Drawing(dw, dh)
    d.add(Rect(0, 0, dw, dh, rx=8, ry=8, fillColor=BG, strokeColor=None))
    box(d, 14, 92, 150, 44, "Repo del profesor\nSistemas-Multimedia/VCF", NAVY, NAVY, fc=WHITE)
    d.add(String(89, 80, "el reglamento: no se toca", fontName="UI-I", fontSize=7.4, fillColor=GREY, textAnchor="middle"))
    box(d, 214, 104, 120, 32, "main\n(copia limpia)", WHITE, NAVY)
    box(d, 214, 56, 120, 32, "ipp\n(nuestro trabajo)", GRASS_L, GRASS)
    d.add(Rect(204, 46, 140, 100, rx=8, ry=8, fillColor=None, strokeColor=GRASS_D, strokeWidth=1, strokeDashArray=[3, 2]))
    d.add(String(274, 34, "Tu fork pgm354/VCF (GitHub)", fontName="UI-SB", fontSize=7.8, fillColor=GRASS_D,
                 textAnchor="middle"))
    arrow(d, [(164, 120), (214, 120)], col=NAVY)
    d.add(String(189, 124, "copiar", fontName="UI", fontSize=7, fillColor=GREY, textAnchor="middle"))
    arrow(d, [(274, 104), (274, 88)], col=NAVY)
    d.add(String(280, 93, "fusionar", fontName="UI", fontSize=7, fillColor=GREY))
    box(d, 390, 96, 110, 36, "Portátil", WHITE, LINE)
    box(d, 390, 30, 110, 36, "Sobremesa", WHITE, LINE)
    for yy in (114, 48):
        arrow(d, [(334, 72), (390, yy)], col=GRASS)
        arrow(d, [(390, yy - 6), (344, 66)], col=GOLD)
    d.add(Rect(380, 12, 10, 4, fillColor=GRASS, strokeColor=None))
    d.add(String(394, 11, "push (subir)", fontName="UI", fontSize=7, fillColor=GREY))
    d.add(Rect(446, 12, 10, 4, fillColor=GOLD, strokeColor=None))
    d.add(String(460, 11, "pull (bajar)", fontName="UI", fontSize=7, fillColor=GREY))
    return d


def gop_strip():
    dw, dh = CW, 96
    d = Drawing(dw, dh)
    sq, gap = 11, 2.2
    for row, (G, y) in enumerate(((16, 54), (1, 12))):
        d.add(String(0, y + 16, f"-G {G}", fontName="UI-BL", fontSize=11, fillColor=NAVY))
        d.add(String(0, y + 4, "como III" if G == 1 else "1 I + 15 P", fontName="UI", fontSize=7, fillColor=GREY))
        for i in range(32):
            is_i = i % G == 0
            x = 58 + i * (sq + gap)
            d.add(Rect(x, y, sq, sq + 8, rx=2, ry=2, fillColor=GOLD if is_i else GRASS, strokeColor=None))
            d.add(String(x + sq / 2, y + 7, "I" if is_i else "P", fontName="UI-B", fontSize=7, fillColor=WHITE,
                         textAnchor="middle"))
    return d


def vcf_flow():
    dw, dh = CW, 78
    d = Drawing(dw, dh)
    items = [("python IPP.py encode\n-G 16 -q 32", NAVY, NAVY, WHITE), ("Módulos 2D: cada uno\napunta sus opciones", BLUE_L, BLUE, NAVY),
             ("main.main(): crea CoDec\ny llama a encode()", GRASS_L, GRASS, NAVY), ("bye(): el acta\nBPP y RMSE", GOLD_L, GOLD, NAVY)]
    bw, gap = (dw - 3 * 18) / 4, 18
    for i, (t, fill, stroke, fc) in enumerate(items):
        box(d, i * (bw + gap), 22, bw, 44, t, fill, stroke, fc=fc, fs=7.8)
        if i < 3:
            arrow(d, [(i * (bw + gap) + bw + 2, 44), (i * (bw + gap) + bw + gap - 2, 44)])
    for i, t in enumerate(("el pitido inicial", "la alineación", "el árbitro", "el acta del partido")):
        d.add(String(i * (bw + gap) + bw / 2, 8, t, fontName="UI-I", fontSize=7.4, fillColor=GRASS_D, textAnchor="middle"))
    return d


def loop_diagram():
    dw, dh = CW, 160
    d = Drawing(dw, dh)
    d.add(Rect(0, 0, dw, dh, rx=8, ry=8, fillColor=BG, strokeColor=None))
    yt, yb, bh = 100, 26, 36
    box(d, 12, yt, 74, bh, "Frame n\n(original)", WHITE, LINE)
    d.add(Circle(116, yt + bh / 2, 12, fillColor=WHITE, strokeColor=GRASS, strokeWidth=1.4))
    d.add(String(116, yt + bh / 2 - 4.5, "−", fontName="UI-B", fontSize=14, fillColor=GRASS, textAnchor="middle"))
    box(d, 156, yt, 96, bh, "Residuo\n(lo que cambia)", WHITE, LINE)
    box(d, 280, yt, 118, bh, "Cadena 2D de VCF\n(la de III)", GRASS_L, GRASS)
    box(d, 426, yt, 80, bh, "Fichero\n+ vectores", NAVY, NAVY, fc=WHITE)
    for a, b in ((86, 104), (128, 156), (252, 280), (398, 426)):
        arrow(d, [(a, yt + bh / 2), (b, yt + bh / 2)])
    box(d, 280, yb, 118, bh, "Decodificar\n(el codificador también)", WHITE, LINE)
    box(d, 156, yb, 96, bh, "Frame n−1\nreconstruido", WHITE, LINE)
    box(d, 12, yb, 118, bh, "Estimación y compensación\nde movimiento", GOLD_L, GOLD, fs=7.6)
    arrow(d, [(339, yt), (339, yb + bh)])
    arrow(d, [(280, yb + bh / 2), (252, yb + bh / 2)])
    arrow(d, [(156, yb + bh / 2), (130, yb + bh / 2)])
    arrow(d, [(116, yb + bh), (116, yt + bh / 2 - 12)], col=GOLD, w=1.5)
    arrow(d, [(40, yt), (40, yb + bh)], col=GREY)
    d.add(String(122, 76, "predicción", fontName="UI-I", fontSize=7.6, fillColor=GOLD))
    d.add(String(dw - 10, 8, "Bucle cerrado: se predice con lo que verá el decodificador", fontName="UI-I",
                 fontSize=7.4, fillColor=GREY, textAnchor="end"))
    return d


def pitch_blocks():
    """Campo dividido en bloques con vectores de movimiento (analogía del paso 3)."""
    dw, dh = CW, 170
    d = Drawing(dw, dh)
    pw, ph = 300, 160
    grass(d, 0, 5, pw, ph, stripes=10)
    pitch_lines(d, 8, 13, pw - 16, ph - 16, sw=1)
    nx, ny = 10, 5
    bw, bh = pw / nx, ph / ny
    for i in range(1, nx):
        d.add(Line(i * bw, 5, i * bw, 5 + ph, strokeColor=colors.Color(1, 1, 1, .35), strokeWidth=.6))
    for j in range(1, ny):
        d.add(Line(0, 5 + j * bh, pw, 5 + j * bh, strokeColor=colors.Color(1, 1, 1, .35), strokeWidth=.6))
    moving = {(3, 2): (16, 6), (4, 2): (16, 6), (6, 3): (-12, -8), (7, 1): (14, 10), (5, 2): (16, 4)}
    for i in range(nx):
        for j in range(ny):
            cx, cy = i * bw + bw / 2, 5 + j * bh + bh / 2
            if (i, j) in moving:
                vx, vy = moving[(i, j)]
                arrow(d, [(cx - vx / 2, cy - vy / 2), (cx + vx / 2, cy + vy / 2)], col=GOLD, w=2)
            else:
                d.add(Circle(cx, cy, 1.6, fillColor=colors.Color(1, 1, 1, .7), strokeColor=None))
    d.add(Circle(5 * bw + 8, 5 + 2 * bh + 26, 4, fillColor=WHITE, strokeColor=NAVY, strokeWidth=.8))
    tx = pw + 18
    for k, (t, c) in enumerate((("Cuadrícula = bloques de M×M píxeles (-M)", NAVY),
                                 ("Flecha dorada = vector de movimiento:", GOLD),
                                 ("  de dónde viene ese trozo en la foto anterior", INK),
                                 ("Punto = bloque quieto (vector 0, casi gratis)", GRASS_D),
                                 ("La búsqueda se hace en un radio de S píxeles (-S)", NAVY))):
        d.add(String(tx, 130 - k * 22, t, fontName="UI-SB" if k in (0, 1, 3, 4) else "UI", fontSize=8.4, fillColor=c))
    return d


def progress():
    dw, dh = CW, 66
    d = Drawing(dw, dh)
    names = ["III como\nreferencia", "Esqueleto\nIPP.py", "Frames P\nsin mov.", "Movimiento", "Vectores\n+ manifest",
             "Optimización\nJ = R + λD", "Mejoras\n(opcional)", "Evaluación\ny memoria"]
    step = dw / 8
    d.add(Line(step / 2, 44, dw - step / 2, 44, strokeColor=LINE, strokeWidth=3))
    d.add(Line(step / 2, 44, step * 1.5, 44, strokeColor=GRASS, strokeWidth=3))
    for i, n in enumerate(names):
        cx = step * i + step / 2
        done = i <= 1
        col = GRASS if done else (GOLD if i == 2 else colors.HexColor("#AAB4BF"))
        d.add(Circle(cx, 44, 12, fillColor=col, strokeColor=WHITE, strokeWidth=2))
        d.add(String(cx, 40, "\u2713" if done else str(i), fontName="SYM" if done else "UI-B", fontSize=11,
                     fillColor=WHITE, textAnchor="middle"))
        for j, ln in enumerate(n.split("\n")):
            d.add(String(cx, 22 - j * 9, ln, fontName="UI-SB" if done else "UI", fontSize=7, fillColor=NAVY if done else GREY,
                         textAnchor="middle"))
    return d


# ---------- Páginas ----------
def on_cover(c, doc):
    c.saveState()
    sw = W / 12
    for i in range(12):
        c.setFillColor(GRASS if i % 2 else GRASS_D)
        c.rect(i * sw, 0, sw + 1, H, stroke=0, fill=1)
    # líneas del campo (vertical, como visto desde arriba)
    c.setStrokeColor(colors.Color(1, 1, 1, .55))
    c.setLineWidth(2)
    x0, y0, w0, h0 = 14 * mm, 14 * mm, W - 28 * mm, H - 28 * mm
    c.rect(x0, y0, w0, h0)
    c.line(x0, y0 + h0 / 2, x0 + w0, y0 + h0 / 2)
    c.circle(W / 2, y0 + h0 / 2, 30 * mm)
    for top in (0, 1):
        by = y0 if top == 0 else y0 + h0 - 36 * mm
        c.rect(W / 2 - 50 * mm, by, 100 * mm, 36 * mm)
        sy = y0 if top == 0 else y0 + h0 - 13 * mm
        c.rect(W / 2 - 22 * mm, sy, 44 * mm, 13 * mm)
    # panel central
    c.setFillColor(colors.Color(.05, .16, .1, .82))
    c.roundRect(24 * mm, H / 2 - 62 * mm, W - 48 * mm, 132 * mm, 6 * mm, stroke=0, fill=1)
    c.setFillColor(GOLD)
    c.setFont("UI-SB", 10)
    c.drawString(34 * mm, H / 2 + 56 * mm, "SISTEMAS MULTIMEDIA · PROYECTO IPP")
    c.setFillColor(WHITE)
    c.setFont("UI-BL", 34)
    c.drawString(34 * mm, H / 2 + 38 * mm, "IPP, explicado")
    c.drawString(34 * mm, H / 2 + 24 * mm, "como un partido")
    c.setFont("UI-L", 13)
    c.setFillColor(colors.HexColor("#CFEBD8"))
    c.drawString(34 * mm, H / 2 + 11 * mm, "Qué hemos hecho, cómo funciona y qué viene después,")
    c.drawString(34 * mm, H / 2 + 4 * mm, "con comparaciones futboleras para entenderlo todo.")
    # marcador
    c.setFillColor(WHITE)
    c.roundRect(34 * mm, H / 2 - 30 * mm, 112 * mm, 24 * mm, 3 * mm, stroke=0, fill=1)
    c.setFillColor(NAVY)
    c.setFont("UI-SB", 8.5)
    c.drawString(39 * mm, H / 2 - 13 * mm, "MARCADOR A 14/12/2026")
    c.setFont("UI-BL", 15)
    c.drawString(39 * mm, H / 2 - 24 * mm, "Pasos hechos: 0 y 1   ·   Faltan: 2 a 7")
    c.setFillColor(colors.HexColor("#CFEBD8"))
    c.setFont("UI", 9.5)
    c.drawString(34 * mm, H / 2 - 44 * mm, "Pablo Jesús Galera Martínez · Máster en Ingeniería Informática · UAL")
    c.drawString(34 * mm, H / 2 - 50 * mm, "Entrega: el notebook IPP.ipynb, el día del examen (primera semana de febrero de 2027)")
    c.setFont("SYM", 60)
    c.setFillColor(WHITE)
    c.drawRightString(W - 34 * mm, H / 2 + 34 * mm, "\u26bd")
    c.restoreState()


def on_page(c, doc):
    c.saveState()
    sw = W / 24
    for i in range(24):
        c.setFillColor(GRASS if i % 2 else GRASS_D)
        c.rect(i * sw, H - 6 * mm, sw + 1, 6 * mm, stroke=0, fill=1)
    c.setFont("UI", 7.6)
    c.setFillColor(GREY)
    c.drawString(M, 9 * mm, "IPP explicado como un partido · Pablo Jesús Galera Martínez · Sistemas Multimedia (UAL)")
    c.drawRightString(W - M, 9 * mm, str(doc.page))
    c.setStrokeColor(LINE)
    c.setLineWidth(.5)
    c.line(M, 13 * mm, W - M, 13 * mm)
    c.restoreState()


story = [NextPageTemplate("normal"), PageBreak()]

# 1. La idea
story += section(1, "La idea en un minuto", "Un vídeo son fotos casi iguales",
                 "Comprimir es guardar lo mismo (o casi) ocupando menos. Todo el proyecto gira alrededor de una idea: "
                 "si dos fotos seguidas se parecen tanto, no hace falta guardar la segunda entera.")
story += [
    P("Un vídeo es una secuencia de imágenes llamadas <b>frames</b>. La secuencia de prueba, <i>mobile</i>, tiene "
      "30 frames por segundo de 352×288 píxeles; usamos los 32 primeros. Entre un frame y el siguiente casi todo "
      "es igual: solo se mueven un tren de juguete, una pelota y un calendario."),
    futbol("Imagina que le retransmites un partido a un amigo mandándole fotos por WhatsApp.<br/>"
           "<b>III</b> le manda cada vez la foto completa del estadio, aunque solo se haya movido el balón.<br/>"
           "<b>IPP</b> le manda la primera foto completa y, después, solo mensajes del tipo «igual que antes, pero el "
           "balón 3 metros a la derecha y el 9 corriendo hacia el área». Tu amigo ve lo mismo y tú gastas muchos "
           "menos datos."),
    Spacer(1, 8), bars_iii_vs_ipp(),
    P("Las barras de IPP son una ilustración de lo que esperamos conseguir; todavía no están medidas.", "cap"),
    Spacer(1, 6),
    table([["", "III (lo que ya existe)", "IPP (lo que construimos)"],
           ["Cómo trata cada frame", "Por separado, como una foto suelta (todos son <b>intra</b>)",
            "El primero de cada grupo, como III (<b>I</b>); el resto, a partir del anterior (<b>P</b>)"],
           ["Qué guarda de cada frame", "La imagen entera comprimida", "En los P, solo lo que cambia (el <b>residuo</b>) y hacia dónde se ha movido cada trozo"],
           ["Qué aprovecha", "Que una imagen tiene zonas parecidas", "Eso mismo y, además, que los frames seguidos se parecen"]],
          [34 * mm, (CW - 34 * mm) / 2, (CW - 34 * mm) / 2]),
    PageBreak(),
]

# 2. Cómo se mide
story += section(2, "Cómo se mide", "Precio y calidad: la curva tasa-distorsión",
                 "Para saber si IPP es mejor que III hacen falta dos números y una gráfica. Esto es lo que se le enseña al "
                 "profesor en cada paso.")
fs = frames_strip()
story += [
    grid([("Tasa (R) · bits por píxel (BPP)",
           "Lo que ocupa el vídeo comprimido, repartido entre todos sus píxeles. Sin comprimir, un píxel ocupa 24 bits "
           "(8 por cada color). <b>Menos es mejor.</b><br/><br/><font color='#17643A'><b>Fútbol:</b> el precio de la "
           "entrada. Cuanto más barata, mejor.</font>", GRASS_L),
          ("Distorsión (D) · RMSE",
           "El error medio entre el vídeo original y el descomprimido, en una escala de 0 a 255. 0 sería una copia "
           "perfecta. <b>Menos es mejor.</b><br/><br/><font color='#17643A'><b>Fútbol:</b> verlo por la tele frente a "
           "verlo en el estadio. Cuanto más se parezca, menor RMSE.</font>", GRASS_L),
          ("Paso de cuantización (q) · el mando",
           "No es un resultado: lo eliges tú (<b>-q 32</b>). Con q grande se redondea más: ocupa menos pero hay más "
           "error.<br/><br/><font color='#17643A'><b>Fútbol:</b> apuntar dónde está cada jugador. Con q pequeño, al "
           "centímetro (muchas cifras, muy preciso); con q grande, «por la banda izquierda» (pocas cifras, impreciso)."
           "</font>", GOLD_L),
          ("J = R + λ·D · la nota del entrenador",
           "Junta las dos cosas en una sola nota. λ dice cuánto pesa la calidad frente a los bits. IPP la usará para "
           "tomar decisiones por dentro (paso 5).<br/><br/><font color='#17643A'><b>Fútbol:</b> λ alto = «quiero jugar "
           "bonito aunque cueste»; λ bajo = «quiero ahorrar aunque juguemos peor».</font>", GOLD_L)]),
]
chart_side = [P("<b>La curva de III</b>, medida en el paso 0:", "body"),
              P("Cada punto es una ejecución con una q distinta. A la izquierda y arriba, poco espacio y mucho error; "
                "a la derecha y abajo, mucho espacio y poco error. El círculo dorado es el punto del enunciado: "
                "<b>2,50 bpp con RMSE 14,45</b>.", "body"),
              futbol("Es como comparar equipos por puntos y presupuesto: el mejor consigue más con el mismo dinero. "
                     "<b>IPP tiene que dejar su curva por debajo de la de III</b>: menos error con los mismos bits.",
                     width=CW * .4)]
t = Table([[rd_chart(), chart_side]], colWidths=[CW * .59, CW * .41])
t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
story += [t]
if fs:
    story += [Spacer(1, 4), KeepTogether([P("Qué significa la q en la imagen (recorte del frame 0, ampliado):", "small"),
                                          Spacer(1, 3), fs])]
story += [PageBreak()]

# 3. Por qué se puede comprimir
story += section(3, "Las cuatro trampas", "Por qué se puede comprimir un vídeo",
                 "Comprimir es aprovechar que la información se repite o que no hace falta. Se llaman redundancias, y "
                 "hay cuatro.")
story += [
    grid([("Espacial", "Los píxeles vecinos se parecen.<br/><br/><font color='#17643A'><b>Fútbol:</b> casi todo el "
                       "campo es del mismo verde. En vez de describir cada brizna, dices «verde de aquí hasta allí».</font>"
                       "<br/><br/><b>Lo aprovecha:</b> la transformada (DCT).", BG),
          ("Estadística", "Unos valores salen mucho más que otros.<br/><br/><font color='#17643A'><b>Fútbol:</b> el "
                          "narrador llama «Leo» al que más toca el balón, no por su nombre completo: lo frecuente, con "
                          "nombre corto.</font><br/><br/><b>Lo aprovecha:</b> el codificador entrópico (TIFF, Huffman...).", BG),
          ("Perceptual", "Hay detalles que el ojo no nota.<br/><br/><font color='#17643A'><b>Fútbol:</b> desde la grada "
                         "no ves los cordones de las botas: no hace falta guardarlos.</font><br/><br/><b>Lo aprovecha:</b> "
                         "la cuantización (la q).", BG),
          ("Temporal", "Los frames seguidos se parecen.<br/><br/><font color='#17643A'><b>Fútbol:</b> entre dos fotos "
                       "seguidas, el estadio, la grada y las porterías no se mueven; solo el balón y algunos jugadores."
                       "</font><br/><br/><b>Lo aprovecha:</b> <font color='#C2410C'><b>IPP. III no.</b></font>", GOLD_L)]),
    P("La cadena 2D de VCF: lo que se hace con cada imagen", "h2"),
    P("III (y, dentro de IPP, cada frame o residuo) pasa por cuatro módulos. Cada uno se elige con una opción:"),
    pipeline(),
    futbol("Es como preparar la bolsa del equipo para un viaje: <b>separas</b> la ropa por tipos (brillo y color, "
           "porque el ojo es más sensible al brillo), la <b>ordenas</b> por importancia (la DCT deja lo importante "
           "arriba), <b>dejas en casa</b> lo que no vas a usar (la cuantización tira los detalles que no se ven) y lo "
           "<b>envasas al vacío</b> (el codificador entrópico)."),
    Spacer(1, 4),
    dato("IPP <b>no reinventa</b> esta cadena: la reutiliza tal cual. Lo nuevo de IPP es lo que pasa <b>antes</b>: "
         "decidir qué se le entrega (el frame entero o solo lo que ha cambiado)."),
    PageBreak(),
]

# 4. Infraestructura
story += section(4, "Lo que hemos hecho (1)", "Preparar el campo de juego",
                 "Antes de jugar hay que tener el campo, el reglamento y el vestuario listos. Esto es lo que montamos en "
                 "las primeras sesiones.")
story += [
    git_diagram(), Spacer(1, 6),
    futbol("El repositorio del profesor es <b>el reglamento oficial</b>: nadie lo toca. Tu fork es tu copia en GitHub. "
           "Dentro, <b>main</b> es una fotocopia limpia del reglamento y <b>ipp</b> es <b>tu libro de jugadas</b>, donde "
           "trabajamos. Portátil y sobremesa son <b>dos vestuarios</b>: con <b>push</b> subes la pizarra a GitHub y con "
           "<b>pull</b> la bajas en el otro, para que los dos tengan siempre la misma."),
    P("Las piezas", "h2"),
    table([["Pieza", "Qué es", "Comparación"],
           ["Entorno <i>envs/VCF</i>", "Python con todas las librerías de VCF, fuera del repo, en los dos PCs", "La equipación: igual en los dos vestuarios"],
           ["Remoto <i>upstream</i>", "Enlace al repo del profesor, solo para leer", "Consultar el reglamento sin poder tacharlo"],
           ["<i>CLAUDE.md</i> y diario", "Estado del proyecto, decisiones y lo hecho en cada sesión", "El acta y la libreta del entrenador, para que el ayudante del otro vestuario sepa cómo va"],
           ["Sincronizar con el profesor", "Traer sus cambios (III con 32 frames, RISE...) a main y a ipp", "Leer las actualizaciones del reglamento antes del partido"]],
          [36 * mm, 70 * mm, CW - 106 * mm]),
    P("El requisito más importante: que funcione en Linux", "h2"),
    P("El profesor ejecutará el notebook en Linux. Por eso <b>IPP.ipynb</b> no usa ningún comando de Windows ni de Linux: "
      "todo es Python."),
    *bullets(["Si está suelto (sin VCF al lado), <b>se descarga el VCF del profesor</b> y sus librerías él solo.",
              "Los frames se extraen con <b>PyAV</b> en vez de ffmpeg: comprobado que salen idénticos, píxel a píxel.",
              "Trabaja en <b>/tmp</b>, como los notebooks del profesor (en Windows, C:\\tmp).",
              "Probado en Windows (dentro del repo y suelto) y en <b>Linux con Google Colab</b>: mismos resultados."]),
    futbol("El partido final se juega <b>en el campo del profesor</b> (Linux). Un equipo que solo sabe jugar en casa no "
           "sirve: hay que jugar igual en cualquier estadio. Colab fue el <b>amistoso en campo neutral</b> antes de la final."),
    PageBreak(),
]

# 5. Paso 0
story += section(5, "Lo que hemos hecho (2) · Paso 0", "La marca a batir: medir III",
                 "Antes de entrenar a tu equipo, miras qué marca tiene el rival. Eso es el paso 0.")
story += [
    table([["q", "Tasa (bits/píxel)", "Error (RMSE)", "Lectura"],
           ["8", "6,24", "5,26", "Se ve casi perfecto, pero ocupa mucho"],
           ["16", "4,14", "8,80", ""],
           ["32", "<b>2,50</b>", "<b>14,45</b>", "<b>El punto del enunciado: coincide exactamente</b>"],
           ["64", "1,29", "22,80", ""],
           ["128", "0,55", "33,60", "Ocupa 11 veces menos que con q = 8, pero se ven los bloques"]],
          [16 * mm, 32 * mm, 28 * mm, CW - 76 * mm]),
    Spacer(1, 8),
    grid([("Qué hicimos", "Descargar <i>mobile</i>, extraer 32 frames, ejecutar III con la cadena por defecto y "
                          "repetirlo con 9 valores de q para dibujar su curva. Verificado en los dos PCs y en Linux.", BG),
          ("Lo que descubrimos", "Con q = 32, <b>todos los frames ocupan casi lo mismo (~31,5 KB)</b>, aunque se "
                                 "parezcan muchísimo al anterior. III no aprovecha la redundancia temporal: ese es el "
                                 "margen de IPP.", GOLD_L)]),
    futbol("La tabla es la <b>clasificación del rival</b>. Cada fila es un partido de III con una q distinta. Nuestro "
           "objetivo: para cada «presupuesto» (bits por píxel), conseguir menos error que él."),
    Spacer(1, 10),
]
story += section(6, "Lo que hemos hecho (3) · Paso 1", "El esqueleto de IPP",
                 "Crear IPP como un códec más de VCF, con grupos de frames (GOP), pero sin cambiar todavía cómo se "
                 "codifica cada frame.")
story += [
    P("Cómo arranca cualquier códec de VCF", "h2"), vcf_flow(),
    P("Cada módulo, al cargarse, apunta sus opciones en la «alineación» (por eso <b>-h</b> muestra las de toda la "
      "cadena). <b>main.main()</b> hace de árbitro: crea el códec y llama a <b>encode()</b> o <b>decode()</b>. Al "
      "final, <b>bye()</b> redacta el acta con el BPP y el RMSE.", "small"),
    P("Los GOP: grupos de frames", "h2"), gop_strip(),
    futbol("Un GOP es como una fase del partido que empieza con <b>saque de centro</b> (frame <b>I</b>: todo desde cero) "
           "y sigue con <b>jugadas que parten de la anterior</b> (frames <b>P</b>). Con <b>-G 16</b> hay saque de centro "
           "cada 16 frames; con <b>-G 1</b>, en cada frame, que es justo lo que hace III.<br/>"
           "¿Por qué no hacer todo P? Si se pierde una foto, o quieres saltar a la mitad del vídeo, necesitas un saque de "
           "centro cerca para retomar el juego."),
    P("IPP.py, en cuatro trozos dentro del notebook", "h2"),
    table([["Trozo", "Qué hace"],
           ["1. Opciones", "-T (códec 2D), -N (frames, 32) y la nueva <b>-G</b> (tamaño del GOP, 16 por defecto)"],
           ["2. Códec 2D", "Carga la cadena elegida y ajusta la ayuda para hablar de secuencias, no de una imagen"],
           ["3. Codificador", "Frame i: <b>I si i % G == 0</b>, P si no. Por ahora codifica los dos igual. Guarda en el manifest el tipo de cada frame (IPPPP...)"],
           ["4. Decodificador", "Lee el manifest, descomprime los frames y prepara los datos para el acta (bye)"]],
          [32 * mm, CW - 32 * mm]),
    Spacer(1, 6),
    P("La prueba del paso 1", "h2"),
    table([["Prueba", "Resultado"],
           ["IPP -G 1 frente a III (q = 32)", "Mismos 64 ficheros byte a byte, mismos 32 frames píxel a píxel, mismo BPP y RMSE"],
           ["IPP -G 16 frente a III", "Idéntico (los P aún se codifican como I)"],
           ["Otra cadena (DWT + PNG)", "320 ficheros idénticos"],
           ["Linux (Colab)", "Mismos resultados que en Windows"]],
          [52 * mm, CW - 52 * mm]),
    Spacer(1, 6),
    futbol("Antes de cambiar la táctica, compruebas que el equipo nuevo, con la misma alineación, juega <b>exactamente "
           "igual</b> que el viejo. Si luego algo falla, sabrás que es por la táctica nueva y no por el equipo."),
    PageBreak(),
]

# 7. El bucle cerrado
story += section(7, "El corazón de IPP", "El esquema del codificador",
                 "Así funcionará IPP cuando esté completo. Los pasos 2 a 5 van construyendo cada caja.")
story += [
    loop_diagram(), Spacer(1, 6),
    *bullets(["Llega el <b>frame n</b>. Se le resta la <b>predicción</b> (lo que creemos que va a ser) y queda el "
              "<b>residuo</b>: lo que ha cambiado.",
              "El residuo se comprime con la <b>misma cadena 2D que III</b> y se guarda junto con los vectores de movimiento.",
              "El codificador también <b>decodifica</b> lo que acaba de guardar: así obtiene el frame tal y como lo verá el "
              "decodificador (el <b>reconstruido</b>).",
              "Con ese frame reconstruido se predice el siguiente: es el <b>bucle cerrado</b>."]),
    futbol("Es un <b>narrador de radio</b>. Para contar solo los cambios («el balón pasa a la derecha»), tiene que partir de "
           "lo que el oyente ya tiene en la cabeza, no de lo que él ve en el campo. Si se basara en lo que ve, cada "
           "pequeño malentendido se iría sumando jugada tras jugada, como en el <b>teléfono escacharrado</b>. Eso es el "
           "<b>drift</b>, y el bucle cerrado lo evita."),
    P("Un ejemplo con números", "h2"),
    table([["", "Valores de 5 píxeles", "Qué pasa"],
           ["Frame 1 original", "10 · 10 · <b>200</b> · 10 · 10", "Un punto brillante"],
           ["Frame 1 reconstruido", "10 · 10 · <b>198</b> · 10 · 10", "La compresión pierde un poco"],
           ["Frame 2 original", "10 · 10 · 10 · <b>200</b> · 10", "El punto se mueve una posición"],
           ["Residuo sin movimiento (paso 2)", "0 · 0 · <b>−188</b> · <b>190</b> · 0", "Dos números grandes, uno negativo"],
           ["Residuo con movimiento (paso 3)", "0 · 0 · 0 · <b>2</b> · 0  + vector «+1»", "Casi todo ceros: ocupa poquísimo"],
           ["El decodificador", "198 + 2 = <b>200</b>", "Exacto, porque se predijo con 198 y no con 200"]],
          [44 * mm, 58 * mm, CW - 102 * mm]),
    PageBreak(),
]

# 8. Lo que viene
story += section(8, "Lo que viene", "Los pasos 2 a 7",
                 "Cada paso añade una sola cosa y se mide, para saber cuánto gana cada idea. Al profesor le pareció bien "
                 "este reparto.")
story += [progress(), Spacer(1, 6)]
future = [
    ("2", "Frames P sin movimiento",
     "Cada frame P guarda solo su diferencia con el frame anterior reconstruido. Hay que resolver los <b>residuos con "
     "signo</b> (de −255 a 255) para pasárselos a la cadena 2D.",
     "Es como la <b>diferencia de goles</b>: puede ser +3 o −2. Los compresores de imagen son un marcador que solo "
     "admite de 0 a 255. Dos opciones: pasárselo en memoria tal cual, o sumar 255 a todo y usar un marcador más grande "
     "(imagen de 16 bits con offset). El profesor deja elegir.",
     "El codificador y el decodificador obtienen frames idénticos; un vídeo quieto da frames P casi gratis; primera "
     "curva de IPP frente a III."),
    ("3", "Estimación y compensación de movimiento",
     "Se divide el frame en bloques (<b>-M</b>) y para cada uno se busca, en un radio (<b>-S</b>), dónde estaba en el "
     "frame anterior. La predicción se monta copiando esos trozos.",
     "Es la <b>pizarra táctica</b>: el campo dividido en zonas y una flecha por zona que dice de dónde viene cada "
     "jugador. Si la cámara hace un barrido, todas las flechas apuntan igual.",
     "Dibujo del campo de vectores, residuo con mucha menos energía y nueva curva RD."),
    ("4", "Codificar los vectores y el manifest",
     "Los vectores también ocupan bits. Se predice cada uno a partir de sus vecinos y solo se guarda la corrección, "
     "con un codificador entrópico.",
     "Los defensas de una línea <b>se mueven juntos</b>: si sabes cómo se movió el de al lado, aciertas casi seguro. "
     "El manifest es el <b>acta</b>: tipo de cada frame, tamaño de bloque, cadena usada...",
     "Cuántos bits van al residuo y cuántos a los vectores."),
    ("5", "Optimización tasa-distorsión",
     "Para cada bloque se elige el modo con menor J = R + λ·D: <b>skip</b> (copiar sin más), <b>inter</b> (vector + "
     "residuo) o <b>intra</b> (sin predicción). Si cambia la escena, el frame pasa a ser I.",
     "El entrenador decide <b>zona a zona</b>: dejarla como está (skip, el fondo quieto), ajustarla (inter) o rehacerla "
     "(intra, algo que acaba de aparecer). Un cambio de cámara en la retransmisión pide <b>saque de centro</b>.",
     "Mapa de modos de cada frame y curva RD mejor que la del paso 4."),
    ("6", "Mejoras (opcional)",
     "Vectores con precisión de medio píxel, búsquedas rápidas, OBMC (bloques solapados) o bloques de tamaño variable.",
     "Un <b>VAR más preciso</b> (medio píxel), un <b>ojeador</b> que mira primero donde suele estar el jugador "
     "(búsqueda rápida), <b>pases suaves</b> entre zonas (OBMC) y <b>zonas grandes</b> en el césped vacío pero pequeñas "
     "en el área (bloques variables).",
     "Cada mejora con su curva RD y su coste en tiempo."),
    ("7", "Evaluación y memoria final",
     "Curvas de IPP frente a III con varios q (y otras secuencias si hay), efecto de G, M y S, y el notebook de entrega.",
     "<b>La final</b>: enseñar en el campo del profesor que nuestro equipo gana al rival en todos los presupuestos.",
     "IPP.ipynb completo, ejecutable en Linux, con IPP por debajo de III en todas las curvas."),
]
for num, title, what, ball, check in future:
    badge = Table([[P(num, "num")]], colWidths=[12 * mm], rowHeights=[12 * mm])
    badge.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), GOLD if num == "6" else GRASS),
                               ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("ROUNDEDCORNERS", [6, 6, 6, 6])]))
    body = [P(title, "cardt"), Spacer(1, 2), P(what, "card"), Spacer(1, 3),
            P(f'<font name="SYM" color="#17643A">\u26bd</font> <font color="#17643A">{ball}</font>', "card"), Spacer(1, 3),
            P(f"<b>Cómo sabremos que funciona:</b> {check}", "small")]
    t = Table([[badge, body]], colWidths=[16 * mm, CW - 16 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BACKGROUND", (1, 0), (1, 0), BG),
                           ("LEFTPADDING", (1, 0), (1, 0), 9), ("RIGHTPADDING", (1, 0), (1, 0), 9),
                           ("TOPPADDING", (1, 0), (1, 0), 7), ("BOTTOMPADDING", (1, 0), (1, 0), 8),
                           ("LEFTPADDING", (0, 0), (0, 0), 0), ("ROUNDEDCORNERS", [6, 6, 6, 6])]))
    story += [KeepTogether([t, Spacer(1, 7)])]
    if num == "3":
        story += [KeepTogether([pitch_blocks(), P("Así se verá el paso 3: el campo dividido en bloques, con la flecha de "
                                                  "movimiento de cada uno.", "cap"), Spacer(1, 8)])]

# 9. Glosario
story += [PageBreak()]
story += section(9, "Chuleta", "Glosario con comparaciones",
                 "Para tener a mano antes de hablar con el profesor.")
gl = [["Término", "Qué es", "Comparación"],
      ["Frame", "Cada imagen del vídeo", "Cada foto de la retransmisión"],
      ["Códec", "Programa que comprime y descomprime", "El narrador y el oyente"],
      ["Frame I", "Se comprime solo, como en III", "Saque de centro"],
      ["Frame P", "Se comprime a partir del anterior", "Jugada que parte de la anterior"],
      ["GOP (-G)", "Grupo de frames que empieza con un I", "Una fase del partido"],
      ["Residuo", "Frame real menos predicción", "Lo que cambió desde la última foto"],
      ["Bucle cerrado", "Predecir con el frame reconstruido", "El narrador parte de lo que oyó el oyente"],
      ["Drift", "Error que se acumula si no hay bucle cerrado", "Teléfono escacharrado"],
      ["Bloque (-M)", "Trozo cuadrado del frame", "Zona de la pizarra táctica"],
      ["Vector de movimiento", "De dónde viene cada bloque", "La flecha de la pizarra"],
      ["Rango de búsqueda (-S)", "Hasta dónde se busca cada bloque", "Radio que vigila el ojeador"],
      ["SAD", "Suma de diferencias entre dos bloques", "Cuánto se parecen dos jugadas (menos = más parecidas)"],
      ["Manifest", "Fichero de texto con la configuración", "El acta del partido"],
      ["BPP / RMSE", "Lo que ocupa / el error", "Precio de la entrada / tele frente a estadio"],
      ["q", "Paso de cuantización", "Apuntar posiciones al centímetro o por zonas"],
      ["J = R + λ·D", "Nota que combina bits y error", "La nota del entrenador"],
      ["skip / inter / intra", "Modos de cada bloque (paso 5)", "Dejar la zona / ajustarla / rehacerla"]]
story += [table(gl, [36 * mm, 62 * mm, CW - 98 * mm]), Spacer(1, 10),
          boxed([P("Para el profesor, en una frase", "callh"), Spacer(1, 3),
                 P("«III comprime cada frame como una foto suelta. IPP divide el vídeo en GOPs: el primer frame de cada "
                   "uno se comprime como en III y los demás se predicen a partir del anterior reconstruido, siguiendo el "
                   "movimiento por bloques, y solo se comprime la diferencia. Lo construyo paso a paso, midiendo en cada "
                   "uno cuánto se gana frente a III.»", "quote")], GOLD_L, GOLD)]

doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=M, rightMargin=M, topMargin=15 * mm, bottomMargin=18 * mm,
                      title="IPP explicado como un partido", author="Pablo Jesús Galera Martínez")
frame = Frame(M, 18 * mm, CW, H - 33 * mm, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
doc.addPageTemplates([PageTemplate("cover", frames=[Frame(0, 0, W, H, id="c")], onPage=on_cover),
                      PageTemplate("normal", frames=[frame], onPage=on_page)])
doc.build(story)
print("Escrito", OUT)
