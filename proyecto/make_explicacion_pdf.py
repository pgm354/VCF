"""Genera proyecto/Explicacion_proyecto.pdf: el proyecto IPP explicado con una historia de fútbol.

Uso (desde VCF; en Linux, sin las fuentes Segoe UI, usa Open Sans y Symbola: paquetes fonts-open-sans y fonts-symbola):
    python proyecto/make_explicacion_pdf.py proyecto/Explicacion_proyecto.pdf
Las figuras con frames reales salen de los ficheros que deja en /tmp notebooks/IPP_pgm354.ipynb; si no existen, se omiten.
"""
import io
import math
import os
import sys

import numpy as np
from PIL import Image as PILImage
from PIL import ImageDraw
from reportlab.graphics.charts.lineplots import LinePlot
from reportlab.graphics.shapes import Circle, Drawing, Line, Polygon, Rect, String
from reportlab.graphics.widgets.markers import makeMarker
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, Image, KeepTogether, NextPageTemplate, PageBreak,
                                PageTemplate, Paragraph, Spacer, Table, TableStyle)

OUT = sys.argv[1]

F, L = "C:/Windows/Fonts/", "/usr/share/fonts/truetype/open-sans/OpenSans-"
for name, file, linux in (("UI", "segoeui", L + "Regular"), ("UI-B", "segoeuib", L + "Bold"), ("UI-I", "segoeuii", L + "Italic"),
                          ("UI-L", "segoeuil", L + "Light"), ("UI-SB", "seguisb", L + "Semibold"), ("UI-BL", "seguibl", L + "ExtraBold"),
                          ("SYM", "seguisym", "/usr/share/fonts/truetype/ancient-scripts/Symbola_hint")):
    font = F + file + ".ttf"
    pdfmetrics.registerFont(TTFont(name, font if os.path.isfile(font) else linux + ".ttf"))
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
    return Paragraph(text.replace("→", '<font name="SYM">→</font>'), S[style])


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
                                 ("Se busca hasta S píxeles alrededor (-S)", NAVY))):
        d.add(String(tx, 130 - k * 22, t, fontName="UI-SB" if k in (0, 1, 3, 4) else "UI", fontSize=8.4, fillColor=c))
    return d


def progress():
    dw, dh = CW, 66
    d = Drawing(dw, dh)
    names = ["III como\nreferencia", "Esqueleto\nIPP.py", "Frames P\nsin mov.", "Movimiento", "Vectores\n+ manifest",
             "Optimización\nJ = R + λD", "Mejoras\n(opcional)", "Evaluación\ny memoria"]
    step = dw / 8
    d.add(Line(step / 2, 44, dw - step / 2, 44, strokeColor=LINE, strokeWidth=3))
    d.add(Line(step / 2, 44, step * 5.5, 44, strokeColor=GRASS, strokeWidth=3))
    for i, n in enumerate(names):
        cx = step * i + step / 2
        done = i <= 5
        col = GRASS if done else (GOLD if i == 6 else colors.HexColor("#AAB4BF"))
        d.add(Circle(cx, 44, 12, fillColor=col, strokeColor=WHITE, strokeWidth=2))
        d.add(String(cx, 40, "\u2713" if done else str(i), fontName="SYM" if done else "UI-B", fontSize=11,
                     fillColor=WHITE, textAnchor="middle"))
        for j, ln in enumerate(n.split("\n")):
            d.add(String(cx, 22 - j * 9, ln, fontName="UI-SB" if done else "UI", fontSize=7, fillColor=NAVY if done else GREY,
                         textAnchor="middle"))
    return d


# ---------- La historia: el campo, el narrador y el amigo ----------
PLAYERS = [(.18, .5), (.33, .25), (.33, .75), (.5, .4), (.62, .7)]


def mini_pitch(d, x, y, w, h, moved=0.0, ghost=False, ball=True, board=False):
    """Campo pequeño con 5 jugadores. <moved> desplaza al último jugador y al balón."""
    if board:
        d.add(Rect(x - 4, y - 4, w + 8, h + 8, rx=5, ry=5, fillColor=colors.HexColor("#8A6A3B"), strokeColor=None))
    grass(d, x, y, w, h, stripes=8)
    pitch_lines(d, x + 3, y + 3, w - 6, h - 6, sw=.7)
    r = h * .055
    for i, (px, py) in enumerate(PLAYERS):
        last = i == len(PLAYERS) - 1
        if last and ghost:
            d.add(Circle(x + px * w, y + py * h, r, fillColor=None, strokeColor=WHITE, strokeWidth=.8, strokeDashArray=[2, 1.5]))
            arrow(d, [(x + px * w + r, y + py * h), (x + (px + moved) * w - r, y + py * h)], col=GOLD, w=1.6)
        d.add(Circle(x + (px + (moved if last else 0)) * w, y + py * h, r, fillColor=BLUE if not last else RED,
                     strokeColor=WHITE, strokeWidth=.8))
    if ball:
        d.add(Circle(x + (.68 + moved) * w, y + .62 * h, r * .6, fillColor=WHITE, strokeColor=NAVY, strokeWidth=.6))


def label(d, x, y, text, font="UI-B", size=8.6, col=NAVY, anchor="middle"):
    d.add(String(x, y, text, fontName=font, fontSize=size, fillColor=col, textAnchor=anchor))


def story_scene():
    dw, dh = CW, 152
    d = Drawing(dw, dh)
    d.add(Rect(0, 0, dw, dh, rx=8, ry=8, fillColor=BG, strokeColor=None))
    mini_pitch(d, 14, 48, 132, 82, moved=.16)
    label(d, 80, 137, "EL CAMPO")
    label(d, 80, 32, "lo que pasa de verdad", "UI", 7.8, GREY)
    label(d, 80, 18, "= frame original", "UI-SB", 8, BLUE)
    arrow(d, [(150, 89), (176, 89)], w=1.6)
    d.add(Rect(180, 62, 128, 54, rx=8, ry=8, fillColor=WHITE, strokeColor=GOLD, strokeWidth=1.4))
    label(d, 244, 98, "«Todo igual, pero el", "UI-I", 8.4, INK)
    label(d, 244, 86, "rojo ha avanzado 10 m", "UI-I", 8.4, INK)
    label(d, 244, 74, "y lleva el balón»", "UI-I", 8.4, INK)
    label(d, 244, 137, "EL NARRADOR LLAMA")
    label(d, 244, 32, "cada palabra cuesta dinero", "UI", 7.8, GREY)
    label(d, 244, 18, "= codificador y fichero P", "UI-SB", 8, BLUE)
    arrow(d, [(312, 89), (338, 89)], w=1.6)
    mini_pitch(d, 346, 48, 132, 82, moved=.16, ghost=True, board=True)
    label(d, 412, 137, "LA PIZARRA DEL AMIGO")
    label(d, 412, 32, "mueve solo la ficha roja", "UI", 7.8, GREY)
    label(d, 412, 18, "= frame reconstruido", "UI-SB", 8, BLUE)
    return d


def bars_real(which, vals, colors_, note=None, h=74):
    """Bytes reales de cada frame (mobile, q = 32)."""
    dw = CW
    d = Drawing(dw, h)
    d.add(Rect(0, 0, dw, h, rx=8, ry=8, fillColor=BG, strokeColor=None))
    label(d, 14, h / 2 + 4, which, "UI-BL", 13, anchor="start")
    if note:
        for i, ln in enumerate(note.split("\n")):
            label(d, 14, h / 2 - 9 - 10 * i, ln, "UI", 7.6, GREY, "start")
    x0, bw = 138, 9.2
    for i, v in enumerate(vals):
        hh = v / 32100 * (h - 26)
        d.add(Rect(x0 + i * (bw + 1.6), 14, bw, hh, rx=1.5, ry=1.5, fillColor=colors_[i], strokeColor=None))
        label(d, x0 + i * (bw + 1.6) + bw / 2, 5, "I" if colors_[i] == GOLD else "P", "UI-B", 5.6, colors_[i])
    return d


BYTES_III = [31470, 31641, 31612, 31502, 31458, 31329, 31397, 31524, 31624, 31674, 31739, 32012, 32041, 31841, 31829, 31880,
             31939, 32036, 32015, 31906, 32085, 31828, 31645, 31534, 31536, 31573, 31369, 31292, 31550, 31355, 31626, 31590]
BYTES_P2 = [31470, 21644, 23674, 24336, 24598, 24813, 25010, 24660, 25166, 25796, 26175, 25851, 25520, 25882, 26025, 26340,
            31939, 21301, 24217, 24775, 25271, 25171, 26016, 26342, 27056, 27212, 27584, 27104, 26893, 26275, 26100, 25467]
BYTES_P3 = [31470, 16363, 17128, 16607, 17304, 17170, 17355, 17863, 17791, 18054, 17713, 17943, 18373, 18014, 18054, 18086,
            31939, 17314, 17856, 17354, 17220, 17529, 17373, 17180, 17314, 16880, 16879, 17112, 17175, 17217, 17492, 17810]
ALL_I, IP = [GOLD] * 32, [GOLD if i % 16 == 0 else GRASS for i in range(32)]


def matrix(d, x, y, vals, cell=25, title=None, sub=None, fill=None, fs=8.6):
    """Tabla de números, con (x, y) la esquina inferior izquierda."""
    n = len(vals)
    for r, row in enumerate(vals):
        for c, v in enumerate(row):
            col = fill(v) if fill else WHITE
            dark = col.red + col.green + col.blue < 1.5
            d.add(Rect(x + c * cell, y + (n - 1 - r) * cell, cell, cell, fillColor=col, strokeColor=LINE, strokeWidth=.7))
            label(d, x + (c + .5) * cell, y + (n - .5 - r) * cell - fs * .36, str(v).replace("-", "−"), "UI-SB", fs,
                  WHITE if dark else NAVY)
    w = len(vals[0]) * cell
    if title:
        label(d, x + w / 2, y + n * cell + 8, title)
    if sub:
        label(d, x + w / 2, y - 12, sub, "UI", 7.6, GREY)


gray = lambda v: colors.Color(v / 255, v / 255, v / 255)
change = lambda v: colors.HexColor("#EDEFF2") if v == 0 else (GOLD_L if abs(v) < 20 else GOLD)


def subtract_diagram(prev, cur, titles=("Frame actual", "Frame anterior", "Residuo"), cell=25, sub=None):
    n = len(cur)
    dw, dh = CW, n * cell + 44
    d = Drawing(dw, dh)
    d.add(Rect(0, 0, dw, dh, rx=8, ry=8, fillColor=BG, strokeColor=None))
    w = len(cur[0]) * cell
    gap = (dw - 3 * w) / 4
    res = [[a - b for a, b in zip(r1, r2)] for r1, r2 in zip(cur, prev)]
    subs = sub or ("la foto de ahora", "la foto de antes", "lo que hay que contar")
    for k, (vals, f) in enumerate(((cur, gray), (prev, gray), (res, change))):
        matrix(d, gap + k * (w + gap), 20, vals, cell, titles[k], subs[k], f)
        if k:
            label(d, gap + k * (w + gap) - gap / 2, 20 + n * cell / 2 - 7, "−" if k == 1 else "=", "UI-BL", 22, GRASS)
    return d


def route_diagram():
    """Los 8 pasos de un frame P, ida (codificar) y vuelta (deshacer)."""
    dw, dh = CW, 196
    d = Drawing(dw, dh)
    d.add(Rect(0, 0, dw, dh, rx=8, ry=8, fillColor=BG, strokeColor=None))
    bw, gap = 105, 18
    x = [12 + i * (bw + gap) for i in range(4)]
    label(d, 12, 178, "CODIFICAR (el narrador prepara el mensaje)", "UI-B", 8.6, GRASS_D, "start")
    top = [("1. Restar", "200 − 190 = 10", BLUE_L, BLUE), ("2. Sumar 128", "10 + 128 = 138", BLUE_L, BLUE),
           ("3. Cadena de VCF", "color, DCT, q, compresor", GOLD_L, GOLD), ("4. Fichero P", "«un 2 y 63 ceros»", GRASS_L, GRASS)]
    bot = [("8. Reconstruido", "190 + 8 = 198", GRASS_L, GRASS), ("7. Restar 128", "136 − 128 = 8", BLUE_L, BLUE),
           ("6. Cadena al revés", "sale 136", GOLD_L, GOLD), ("5. Leer el fichero P", "«un 2 y 63 ceros»", GRASS_L, GRASS)]
    for items, y in ((top, 116), (bot, 34)):
        for i, (t, s, f, st) in enumerate(items):
            d.add(Rect(x[i], y, bw, 48, rx=7, ry=7, fillColor=f, strokeColor=st, strokeWidth=1.2))
            label(d, x[i] + bw / 2, y + 28, t)
            label(d, x[i] + bw / 2, y + 13, s, "UI", 8, INK)
            if i < 3:
                a, b = (x[i] + bw + 2, x[i + 1] - 2) if y > 60 else (x[i + 1] - 2, x[i] + bw + 2)
                arrow(d, [(a, y + 24), (b, y + 24)], w=1.6)
    arrow(d, [(x[3] + bw / 2, 114), (x[3] + bw / 2, 84)], w=1.6)
    label(d, 12, 95, "DESHACER (lo hacen los dos: el amigo y también el narrador)", "UI-B", 8.6, GRASS_D, "start")
    label(d, 12, 14, "Al final, para poner nota: original 200 frente a reconstruido 198. El error es 2.", "UI-SB", 8.4, RED, "start")
    return d


def block_diagram():
    """64 veces el 10 -> un 80 -> un 2 (números reales de la cadena de VCF con q = 32)."""
    dw, dh = CW, 158
    d = Drawing(dw, dh)
    d.add(Rect(0, 0, dw, dh, rx=8, ry=8, fillColor=BG, strokeColor=None))
    cell, w = 13, 104
    gap = (dw - 3 * w) / 4
    zeros = lambda v: [[v if r == c == 0 else 0 for c in range(8)] for r in range(8)]
    data = ([[10] * 8] * 8, "Residuo", "64 números"), (zeros(80), "Después de la DCT", "un 80 y 63 ceros"), \
           (zeros(2), "Después de dividir entre q", "un 2 y 63 ceros: ESTO va a P")
    for k, (vals, t, s) in enumerate(data):
        matrix(d, gap + k * (w + gap), 28, vals, cell, t, s, lambda v: colors.HexColor("#EDEFF2") if v == 0 else GOLD_L, 6.4)
        if k:
            arrow(d, [(gap + k * (w + gap) - gap + 7, 80), (gap + k * (w + gap) - 7, 80)], col=GRASS, w=2)
    label(d, gap * 1.5 + w, 90, "DCT", "UI-B", 8, GRASS_D)
    label(d, gap * 2.5 + 2 * w, 90, "÷ 32", "UI-B", 8, GRASS_D)
    return d


def drift_chart():
    """Error de cada frame con bucle cerrado y abierto (con la cuantización real del bloque uniforme, q = 32)."""
    dw, dh = CW, 124
    d = Drawing(dw, dh)
    d.add(Rect(0, 0, dw, dh, rx=8, ry=8, fillColor=BG, strokeColor=None))
    for k, (title, errs, col) in enumerate((("Con bucle cerrado: el error se corrige", (2, 0, 2, 0), GRASS),
                                            ("Sin bucle cerrado: el error se acumula", (2, 4, 6, 8), RED))):
        x0 = 20 + k * dw / 2
        label(d, x0 + 100, 108, title, "UI-B", 9, col)
        d.add(Line(x0, 24, x0 + 205, 24, strokeColor=GREY, strokeWidth=.8))
        for i, e in enumerate(errs):
            x = x0 + 14 + i * 49
            d.add(Rect(x, 24, 28, max(e * 8, 1.2), rx=2, ry=2, fillColor=col, strokeColor=None))
            label(d, x + 14, 28 + e * 8, str(e), "UI-B", 9, col)
            label(d, x + 14, 11, f"frame {i + 1}", "UI", 7.4, GREY)
    return d


def sad_diagram():
    dw, dh = CW, 150
    d = Drawing(dw, dh)
    d.add(Rect(0, 0, dw, dh, rx=8, ry=8, fillColor=BG, strokeColor=None))
    cur = [[50, 200], [50, 200]]
    cands = (("Mismo sitio", [[50, 50], [50, 50]], "0+150+0+150 = 300", RED, "malo"),
             ("2 píxeles a la derecha", [[50, 90], [50, 80]], "0+110+0+120 = 230", RED, "malo"),
             ("2 píxeles a la izquierda", [[50, 198], [49, 200]], "0+2+1+0 = 3", GRASS, "¡este es!"))
    matrix(d, 30, 56, cur, 26, "Zona de ahora", None, gray)
    d.add(Line(112, 18, 112, 134, strokeColor=LINE, strokeWidth=1))
    for k, (t, v, s, col, verdict) in enumerate(cands):
        x = 152 + k * 124
        matrix(d, x, 56, v, 26, t, None, gray)
        label(d, x + 26, 38, s, "UI", 8, INK)
        label(d, x + 26, 22, verdict, "UI-B", 9.4, col)
    label(d, 56, 38, "¿dónde estaba", "UI", 8, GREY)
    label(d, 56, 27, "en la foto anterior?", "UI", 8, GREY)
    return d


def real_images():
    """Frame 10 de mobile: flechas y residuo sin y con movimiento."""
    files = ["/tmp/original_0010.png", "/tmp/IPP_paso3_q32_decoded_0009.png", "/tmp/IPP_paso3_q32_encoded_0010_mv.bin"]
    if not all(os.path.isfile(f) for f in files):
        return None
    x, ref = (np.array(PILImage.open(f).convert("RGB")).astype(int) for f in files[:2])
    v = np.fromfile(files[2], np.int8).reshape(18, 22, 2).astype(int)
    vv = v.repeat(16, 0).repeat(16, 1)
    yy, xx = np.indices((288, 352))
    pred = np.pad(ref, ((8, 8), (8, 8), (0, 0)), mode="edge")[8 + yy + vv[..., 0], 8 + xx + vv[..., 1]]
    x0, y0, x1, y1 = 144, 144, 352, 288
    k = 4
    shot = lambda a: PILImage.fromarray(np.clip(a, 0, 255).astype(np.uint8)).crop((x0, y0, x1, y1)).resize(
        ((x1 - x0) * k, (y1 - y0) * k), PILImage.LANCZOS)
    arrows = shot(x)
    dr = ImageDraw.Draw(arrows)
    for r in range(9, 18):
        for c in range(9, 22):
            cx, cy = (c * 16 + 8 - x0) * k, (r * 16 + 8 - y0) * k
            dx, dy = -v[r, c, 1] * 3.2 * k, -v[r, c, 0] * 3.2 * k
            dr.line((cx, cy, cx + dx, cy + dy), fill=(255, 225, 0), width=5)
            dr.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=(220, 40, 20))
    ims = (arrows, shot(x - ref + 128), shot(x - pred + 128))
    caps = ("Las flechas: hacia dónde se mueve cada zona", "Residuo sin flechas", "Residuo con flechas: queda menos")
    w = (CW - 12) / 3
    cells = []
    for im in ims:
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=85)
        buf.seek(0)
        cells.append(Image(buf, width=w, height=w * (y1 - y0) / (x1 - x0)))
    t = Table([cells, [P(c, "cap") for c in caps]], colWidths=[w + 6] * 3)
    t.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("VALIGN", (0, 1), (-1, 1), "TOP")]))
    return t


def residue_image():
    files = ["/tmp/original_0001.png", "/tmp/IPP_paso2_q32_decoded_0000.png"]
    if not all(os.path.isfile(f) for f in files):
        return None
    x, ref = (np.array(PILImage.open(f).convert("RGB")).astype(int) for f in files)
    w = (CW - 12) / 2.3
    cells = []
    for a in (x, x - ref + 128):
        buf = io.BytesIO()
        PILImage.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((704, 576), PILImage.LANCZOS).save(buf, "JPEG", quality=85)
        buf.seek(0)
        cells.append(Image(buf, width=w, height=w * 288 / 352))
    t = Table([cells, [P("Frame 1 de <i>mobile</i>", "cap"), P("Su residuo: gris = no ha cambiado", "cap")]], colWidths=[CW / 2] * 2)
    t.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER")]))
    return t


def vectors_diagram():
    """Fila real de vectores del frame 10: los repetidos salen baratos."""
    dw, dh = CW, 92
    d = Drawing(dw, dh)
    d.add(Rect(0, 0, dw, dh, rx=8, ry=8, fillColor=BG, strokeColor=None))
    v = [(0, -1), (0, -1), (0, -1), (0, -2), (0, -1), (0, 0), (0, -1), (0, -1)]
    cw = (dw - 24) / len(v)
    label(d, 14, 76, "Ocho zonas seguidas del frame 10 de mobile (flechas reales: vertical, horizontal)", "UI-SB", 8, GREY, "start")
    for i, p in enumerate(v):
        common = p in ((0, -1), (0, 0))
        x = 12 + i * cw
        d.add(Rect(x + 2, 32, cw - 4, 32, rx=4, ry=4, fillColor=GRASS_L if common else GOLD_L,
                   strokeColor=GRASS if common else GOLD, strokeWidth=1))
        label(d, x + cw / 2, 44, f"({p[0]}, {p[1]})".replace("-", "−"), "UI-B", 9, GRASS_D if common else NAVY)
        label(d, x + cw / 2, 16, "corta" if common else "larga", "UI-SB", 8, GRASS_D if common else GOLD)
    return d


def options_bars():
    """Bytes de los vectores según cómo se guarden (32 frames, q = 32, SCAAC, un fichero por GOP)."""
    dw, dh = CW, 112
    d = Drawing(dw, dh)
    rows = (("Paso 3: sin comprimir", 23760, colors.HexColor("#AAB4BF")), ("Restando la de la izquierda", 4928, RED),
            ("Restando la mediana de 3 vecinas", 4324, GOLD), ("Tal cual, con SCAAC", 3904, GRASS))
    for i, (name, v, col) in enumerate(rows):
        y = 88 - i * 28
        x0, w = 158, dw - 158 - 62
        label(d, 0, y + 5.5, name, "UI-B" if i == 3 else "UI-SB", 8.6, anchor="start")
        d.add(Rect(x0, y, w * v / 23760, 18, rx=3, ry=3, fillColor=col, strokeColor=None))
        label(d, x0 + w * v / 23760 + 6, y + 5.5, f"{v:,} bytes".replace(",", " "), "UI-B", 8.6, anchor="start")
    return d


def before_after():
    """Tamaño del vídeo en los pasos 3 y 4 (32 frames, SCAAC). Dorado = vectores."""
    dw, dh = CW, 136
    d = Drawing(dw, dh)
    d.add(Rect(0, 0, dw, dh, rx=8, ry=8, fillColor=BG, strokeColor=None))
    x0, w = 78, dw - 78 - 158
    for k, (q, err, a, va, b, vb) in enumerate(((32, "14,12", 345300, 23760, 325444, 3904), (128, "30,85", 52304, 23760, 34324, 5780))):
        top = 118 - k * 64
        label(d, 14, top, f"q = {q}", "UI-BL", 10.5, anchor="start")
        for i, (name, t, v) in enumerate((("Paso 3", a, va), ("Paso 4", b, vb))):
            y = top - 24 - i * 21
            label(d, 14, y + 5, name, "UI-SB", 8.4, anchor="start")
            d.add(Rect(x0, y, w * t / a, 16, rx=2, ry=2, fillColor=GRASS, strokeColor=None))
            d.add(Rect(x0, y, w * v / a, 16, rx=2, ry=2, fillColor=GOLD, strokeColor=None))
            label(d, x0 + w * t / a + 6, y + 5, f"{t / 1000:.0f} KB · error {err}", "UI-B", 8.2, anchor="start")
        label(d, x0 + w, top, f"−{100 * (1 - b / a):.1f} % de tamaño, misma imagen".replace(".", ","), "UI-SB", 8.4, GRASS_D, "end")
    return d


def dwt_image():
    """Frame 10 con -T 2D-DWT -q 48: antes del arreglo, después y original."""
    im = PILImage.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fallo_2D-DWT.jpg"))
    w = (CW - 12) / 3
    cells = []
    for k in range(3):
        buf = io.BytesIO()
        im.crop((352 * k, 0, 352 * k + 352, 288)).save(buf, "JPEG", quality=88)
        buf.seek(0)
        cells.append(Image(buf, width=w, height=w * 288 / 352))
    t = Table([cells, [P(c, "cap") for c in ("Con el fallo", "Arreglado", "Original")]], colWidths=[w + 6] * 3)
    t.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    return t


def modes_image():
    """Mapa de modos (lo genera la sección 5 del notebook): verde = skip, dorado = intra."""
    im = PILImage.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mapa_modos.jpg"))
    w = (CW - 12) / 3
    cells = []
    for k in range(3):
        buf = io.BytesIO()
        im.crop((704 * k, 0, 704 * k + 704, 576)).save(buf, "JPEG", quality=88)
        buf.seek(0)
        cells.append(Image(buf, width=w, height=w * 288 / 352))
    caps = ("q = 32: casi todo se retoca", "q = 64: casi todo se deja como está", "Aparece un cartel: se pinta de cero")
    t = Table([cells, [P(c, "cap") for c in caps]], colWidths=[w + 6] * 3)
    t.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    return t


def league_bars():
    """Veces la tasa de H.264 al añadir cada idea del paso 5 (300 frames, SCAAC)."""
    dw, dh = CW, 118
    d = Drawing(dw, dh)
    x0, w, top = 178, dw - 178 - 40, 3.02
    rows = (("Paso 4", 3.02, colors.HexColor("#AAB4BF")), ("+ flechas con precio", 3.00, GOLD),
            ("+ mejor foto de partida", 2.82, GOLD), ("+ dejar zonas o pintarlas de cero", 2.73, GRASS))
    for i, (name, v, col) in enumerate(rows):
        y = 92 - i * 27
        label(d, 0, y + 5.5, name, "UI-B" if i == 3 else "UI-SB", 8.4, anchor="start")
        d.add(Rect(x0, y, w * v / top, 18, rx=3, ry=3, fillColor=col, strokeColor=None))
        label(d, x0 + w * v / top + 6, y + 5.5, f"{v:.2f}".replace(".", ","), "UI-B", 8.8, anchor="start")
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
    c.drawString(34 * mm, H / 2 + 11 * mm, "Una sola historia, la de un partido contado por teléfono,")
    c.drawString(34 * mm, H / 2 + 4 * mm, "para entender todo lo hecho hasta el paso 5.")
    # marcador
    c.setFillColor(WHITE)
    c.roundRect(34 * mm, H / 2 - 30 * mm, 112 * mm, 24 * mm, 3 * mm, stroke=0, fill=1)
    c.setFillColor(NAVY)
    c.setFont("UI-SB", 8.5)
    c.drawString(39 * mm, H / 2 - 13 * mm, "MARCADOR A 02/01/2027")
    c.setFont("UI-BL", 15)
    c.drawString(39 * mm, H / 2 - 24 * mm, "Hechos: pasos 0 a 5   ·   Siguiente: 6")
    c.setFillColor(colors.HexColor("#CFEBD8"))
    c.setFont("UI", 9.5)
    c.drawString(34 * mm, H / 2 - 44 * mm, "Pablo Jesús Galera Martínez · Máster en Ingeniería Informática · UAL")
    c.drawString(34 * mm, H / 2 - 50 * mm, "Entrega: IPP_pgm354.ipynb y su CSV, el día del examen (primera semana de febrero de 2027)")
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

# 1. La historia
story += section(1, "La historia", "Contar un partido por teléfono",
                 "Todo el proyecto se entiende con una sola escena. Quédate con ella, porque vuelve en cada página.")
story += [
    story_scene(), Spacer(1, 6),
    P("Tú estás en el campo y un amigo está en casa con una <b>pizarra magnética</b>. Le cuentas el partido por teléfono, y "
      "<b>cada palabra cuesta dinero</b>. ¿Cómo haces que su pizarra se parezca al campo gastando poco?"),
    *bullets(["<b>La forma cara (III):</b> en cada momento le describes el campo entero, jugador a jugador, aunque no se haya "
              "movido casi nadie.",
              "<b>La forma lista (IPP):</b> se lo describes entero una vez y, después, solo le dices <b>lo que ha cambiado</b>. "
              "Él mueve esas fichas y deja quietas las demás."]),
    P("Quién es quién", "h2"),
    table([["En la historia", "En el proyecto", "Qué es"],
           ["El campo en un instante", "<b>Frame original</b>", "Una imagen del vídeo. <i>mobile</i> tiene 30 por segundo"],
           ["Tú, el narrador", "<b>Codificador</b> (<i>encode</i>)", "Convierte las imágenes en ficheros pequeños"],
           ["Lo que dices por teléfono", "<b>Fichero comprimido</b>", "Lo que se guarda en el disco: lo que ocupa el vídeo"],
           ["Tu amigo", "<b>Decodificador</b> (<i>decode</i>)", "Con los ficheros, vuelve a montar las imágenes"],
           ["Su pizarra", "<b>Frame reconstruido</b>", "La imagen que se ve al final, parecida a la original"],
           ["El dinero de la llamada", "<b>Tasa</b> (bits por píxel)", "Cuanto más baja, mejor"],
           ["Lo que falla la pizarra", "<b>Error</b> (RMSE)", "Cuanto más bajo, mejor"]],
          [42 * mm, 48 * mm, CW - 90 * mm]),
    PageBreak(),
    P("¿Funciona? Esto es lo que ocupa cada frame, medido", "h2"),
    P("Cada barra es un frame de <i>mobile</i>. En dorado, los que se describen enteros (<b>I</b>); en verde, los que solo "
      "cuentan cambios (<b>P</b>). Cuanto más baja la barra, menos ocupa."),
    bars_real("III", BYTES_III, ALL_I, "todo entero\n1 013 KB en total"), Spacer(1, 4),
    bars_real("Paso 2", BYTES_P2, IP, "solo los cambios\n826 KB (−18,5 %)"), Spacer(1, 4),
    bars_real("Paso 3", BYTES_P3, IP, "cambios y flechas\n587 KB (−42,1 %)"),
    P("32 frames, q = 32. Los tres se ven casi igual de bien: el error es 14,45, 14,46 y 14,12.", "cap"),
    Spacer(1, 8),
    futbol("En los tres casos la pizarra del amigo acaba casi igual. Lo que cambia es <b>la factura del teléfono</b>: con el "
           "paso 3 pagas algo más de la mitad que con III.", "EN LA HISTORIA"),
    Spacer(1, 10),
]

# 2. Restar
story += [KeepTogether(section(2, "La idea básica", "Una imagen es una tabla de números",
                 "Para el ordenador no hay jugadores ni pelotas: hay números. Y los números se pueden restar.") + [
    P("Cada <b>píxel</b> es un puntito de la imagen. En blanco y negro sería un número de 0 (negro) a 255 (blanco). En color son "
      "tres (rojo, verde y azul), pero con uno se entiende igual."),
    P("Una imagen de <i>mobile</i> tiene 352 × 288 = <b>101 376 píxeles</b>. Aquí, un trocito de 4 × 4 en el que algo claro "
      "aparece por la derecha:"),
    subtract_diagram([[50, 50, 50, 50], [50, 50, 50, 50], [50, 50, 50, 50], [100, 100, 100, 100]],
                     [[50, 50, 50, 50], [50, 50, 50, 200], [50, 50, 50, 200], [100, 100, 103, 100]], cell=22)]),
    Spacer(1, 5),
    P("Se resta <b>cada casilla con la que ocupa su mismo sitio</b> en la otra foto: 103 − 100 = 3, 200 − 50 = 150. Todas a la "
      "vez. El resultado, el <b>residuo</b>, es otra tabla igual de grande, pero llena de ceros."),
    ojo("Si la tabla del residuo tiene el mismo tamaño, ¿qué se gana? Que <b>los ceros casi no cuestan</b>. «Todo igual menos "
        "tres fichas» es una frase corta. Describir 101 376 números distintos, uno por uno, no.", "LA PREGUNTA CLAVE"),
    PageBreak(),
]

# 3. El viaje
story += section(3, "El viaje de un frame P", "Cuatro palabras y ocho pasos",
                 "Si dominas esta página, dominas el proyecto. Seguimos un bloque de 64 píxeles que valían 190 y ahora valen 200.")
story += [
    table([["Palabra", "Qué es", "En la historia", "Ejemplo"],
           ["Original", "La imagen de verdad", "El campo", "200"],
           ["Predicción", "Lo que esperamos antes de mirar: la imagen anterior reconstruida", "Lo que ya hay en la pizarra", "190"],
           ["Residuo", "Original menos predicción. <b>Es lo que se comprime</b>", "Lo que hay que contar", "10"],
           ["Reconstruido", "Predicción más residuo descomprimido", "La pizarra después de tu llamada", "198"]],
          [27 * mm, 62 * mm, 52 * mm, CW - 141 * mm]),
    Spacer(1, 8), route_diagram(), Spacer(1, 6),
    P("Las cuatro dudas típicas", "h2"),
    grid([("¿Qué se guarda en P, el 10 o el 138?", "Ninguno de los dos. Se guarda lo que sale <b>al final</b> de la cadena: "
           "«un 2 y 63 ceros». Es la receta para volver a fabricar el residuo, no el residuo tal cual.", GOLD_L),
          ("¿Para qué se suma 128?", "Es un truco: la cadena espera números alrededor de 128, y los del residuo están "
           "alrededor de 0. Se suma al entrar y se resta al salir. <b>No cambia nada.</b>", BG),
          ("¿Por qué sale 198 y no 200?", "Porque la cadena <b>redondea</b>, y lo que se pierde al redondear no vuelve. "
           "Si apuntas 9,7 como 10, luego no sabes que era 9,7.", BG),
          ("¿El P es la predicción?", "No. Se llama P porque <b>parte de</b> una predicción, pero esta no va dentro: el "
           "decodificador ya la tiene, porque es su imagen anterior.", BG)]),
    PageBreak(),
]

# 4. La cadena
story += section(4, "Dentro de la cadena", "Cómo se hace pequeño un mensaje",
                 "La cadena de VCF tiene cuatro máquinas en fila. IPP las usa tal como están: son las mismas de III.")
story += [
    block_diagram(), P("Números reales: un bloque de 8 × 8 pasado por la cadena de VCF con q = 32.", "cap"), Spacer(1, 6),
    table([["Máquina", "Qué hace", "En la historia", "¿Pierde calidad?"],
           ["1. Color", "Separa el brillo del color", "Primero dices dónde está cada uno; el color de las botas, después", "Casi nada"],
           ["2. DCT", "Mira cada bloque de 8 × 8 y lo resume: primero lo general y luego los detalles",
            "En vez de decir once veces «ha avanzado 10 metros», dices «<b>todo el equipo</b> ha avanzado 10 metros»", "Casi nada"],
           ["3. Cuantización (q)", "Divide entre q y quita los decimales: 80 / 32 = 2,5 → <b>2</b>",
            "Redondeas: «<b>unos</b> 10 metros». Lo que casi no se mueve, ni lo mencionas", "<b>Sí, aquí</b>"],
           ["4. Compresor", "Escribe en pocos bytes lo que se repite (TIFF, SCAAC)",
            "Abreviaturas: lo que más repites, con la palabra más corta", "Nada: es como un ZIP"]],
          [31 * mm, 52 * mm, 61 * mm, CW - 144 * mm]),
    Spacer(1, 6),
    P("Después de la DCT, <b>los números ya no son de un píxel, sino del bloque entero</b>. Ese 2 significa: «los 64 píxeles han "
      "subido más o menos lo mismo». Un número en vez de 64."),
    P("¿Y si solo cambia un píxel?", "h2"),
    table([["Qué cambia (con q = 32)", "Qué se guarda", "En la historia"],
           ["Los 64 píxeles, en 10", "Un 2 y 63 ceros", "Todo el equipo avanza: lo cuentas con una frase"],
           ["Un solo píxel, en 10", "Todo ceros: el cambio se pierde", "Uno da un pasito: ni lo mencionas, nadie lo nota"],
           ["Un solo píxel, en 200", "Varios números pequeños", "Uno cruza el campo corriendo: eso sí hay que contarlo"]],
          [48 * mm, 52 * mm, CW - 100 * mm]),
    PageBreak(),
]

# 5. Medir
story += section(5, "Poner nota", "La factura, el error y el mando q",
                 "Cada vez que probamos algo miramos dos números: cuánto ocupa y cuánto falla. Los dos, cuanto más bajos, mejor.")
story += [
    grid([("Tasa: bits por píxel (BPP)", "Lo que ocupa el vídeo, repartido entre todos sus píxeles. Sin comprimir son 24. III, con "
           "q = 32, usa 2,50.<br/><br/><font color='#17643A'><b>La factura del teléfono.</b></font>", GRASS_L),
          ("Error: RMSE", "Lo que se aleja de media cada píxel reconstruido del original, contando todos los frames. 0 sería "
           "perfecto.<br/><br/><font color='#17643A'><b>Lo mal colocadas que quedan las fichas de la pizarra.</b></font>", GRASS_L)]),
    boxed([P("El mando: q", "cardt"), Spacer(1, 3),
           P("La q la eliges tú. Dice cuánto se redondea. <font color='#17643A'><b>q pequeña:</b> «ha avanzado 9 metros y 70 "
             "centímetros», muchas palabras y pizarra exacta. <b>q grande:</b> «ha subido un poco», pocas palabras y pizarra "
             "aproximada.</font> No hay una q buena: por eso se prueban varias y se dibuja una curva.", "card")], GOLD_L, GOLD),
    Spacer(1, 8),
]
chart_side = [P("<b>Cómo se lee la curva</b>", "body"),
              P("Cada punto es una prueba con una q distinta. Hacia la <b>izquierda</b>, ocupa menos. Hacia <b>abajo</b>, "
                "falla menos.", "body"),
              P("Lo bueno está <b>abajo a la izquierda</b>: barato y bien.", "body"),
              P("La de la gráfica es la de III, el equipo a batir. <b>Ganar es dejar nuestra curva por debajo de la suya.</b>", "body"),
              P("El círculo dorado es q = 32: 2,50 bpp y RMSE 14,45.", "small")]
t = Table([[rd_chart(), chart_side]], colWidths=[CW * .59, CW * .41])
t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
story += [t]
fs = frames_strip()
if fs:
    story += [Spacer(1, 2), fs]
story += [
    PageBreak(),
    P("Cómo leer los números del notebook", "h2"),
    P("Cuando salga un número y no sepas qué es, mira de cuál de estos tres tipos es:"),
    table([["Si pone...", "Habla de...", "¿Está guardado en el fichero?"],
           ["bytes, bits/píxel", "Lo que ocupa", "Sí: es el tamaño de lo guardado"],
           ["RMSE", "El error frente al original", "No, es una nota que se pone al final"],
           ["Desviación típica, energía", "Cuánto residuo queda por contar. Más bajo, más fácil de comprimir",
            "No, es solo para entender por qué se ahorra"]],
          [46 * mm, 72 * mm, CW - 118 * mm]),
    Spacer(1, 5),
    P("Ejemplo del notebook: <b>«frame = 82,4, residuo = 29,1»</b>. Los números del frame son muy variados (blancos, negros, "
      "rojos...). Los del residuo se parecen mucho más entre sí, porque casi todos rondan el 0. Más parecidos, más baratos de contar."),
    Spacer(1, 10),
]

# 6. Pasos 0 y 1
story += section(6, "Lo que hemos hecho", "Pasos 0 y 1: el rival y el esqueleto",
                 "Antes de jugar, mirar qué marca tiene el rival y tener el equipo montado.")
story += [
    grid([("Paso 0 · Medir a III", "Ejecutamos III, el códec del profesor que describe todo entero, y apuntamos su curva. Con "
           "q = 32 sale lo mismo que en el enunciado, así que medimos bien.<br/><br/><font color='#17643A'><b>Saber cuánto paga "
           "de teléfono el que lo cuenta todo.</b></font>", BG),
          ("Paso 1 · Montar IPP", "Creamos nuestro códec, con sus opciones y con los frames repartidos en I y P, pero sin ahorrar "
           "todavía: los P se guardaban enteros.<br/><br/><font color='#17643A'><b>Tener teléfono, narrador y amigo, y comprobar "
           "que la llamada funciona.</b></font>", BG)]),
    P("I y P: cuándo se cuenta todo y cuándo solo los cambios", "h2"),
    gop_strip(),
    P("Cada <b>GOP</b> es un grupo que empieza con un frame <b>I</b> (el campo entero, sin depender de nada) y sigue con frames "
      "<b>P</b> (solo cambios). Con <b>-G 16</b>, que es lo que pide la rúbrica, hay un I y quince P."),
    futbol("¿Y por qué no describir el campo entero solo una vez, al principio? Porque si tu amigo se conecta a mitad del "
           "partido, o se le cae una ficha, necesita que <b>de vez en cuando repases el campo entero</b> para ponerse al día.",
           "EN LA HISTORIA"),
    Spacer(1, 6),
    dato("La prueba del paso 1 fue que IPP diera <b>exactamente los mismos ficheros que III</b>. Primero se comprueba que el "
         "equipo nuevo juega igual que el viejo; luego se cambia la táctica. Así, si algo falla, sabes que es por la táctica."),
    PageBreak(),
]

# 7. Paso 2
story += section(7, "Lo que hemos hecho", "Paso 2: contar solo los cambios",
                 "Los frames P dejan de guardarse enteros. Se guarda el residuo: la foto de ahora menos la de antes.")
im = residue_image()
if im:
    story += [im, Spacer(1, 4)]
story += [
    P("El papel blanco del calendario se ve gris liso porque blanco menos blanco da 0. La pelota deja un contorno porque se ha "
      "movido: ahí se restan píxeles de la pelota con píxeles del fondo, y salen números grandes."),
    P("La segunda pizarra: el bucle cerrado", "h2"),
    P("Tu amigo no ve el campo. Solo tiene su pizarra, que ya lleva pequeños errores de tus redondeos. Si le dices «el rojo, 10 "
      "metros más», él los suma <b>a lo que tiene en la pizarra</b>, no a lo que hay en el campo."),
    futbol("La solución es que tú lleves <b>una copia exacta de la pizarra de tu amigo</b>. Cada vez que hablas, mueves también "
           "tu copia. Y para la siguiente frase no comparas el campo de ahora con el de antes, sino con <b>esa copia</b>. Si "
           "quedó 2 metros corta, en la siguiente frase lo corriges sin darte cuenta.", "EN LA HISTORIA"),
    Spacer(1, 6),
    P("Con números: un bloque que valía 190 sube de 10 en 10. Con q = 32, cada residuo se redondea hacia abajo, de 4 en 4."),
    table([["Frame", "Original", "Con bucle cerrado: resto contra la pizarra", "Sin él: resto contra el original anterior"],
           ["1", "200", "200 − 190 = 10 → llega 8 → <b>198</b>", "200 − 190 = 10 → llega 8 → <b>198</b>"],
           ["2", "210", "210 − <b>198</b> = 12 → llega 12 → <b>210</b>", "210 − 200 = 10 → llega 8 → <b>206</b>"],
           ["3", "220", "220 − <b>210</b> = 10 → llega 8 → <b>218</b>", "220 − 210 = 10 → llega 8 → <b>214</b>"],
           ["4", "230", "230 − <b>218</b> = 12 → llega 12 → <b>230</b>", "230 − 220 = 10 → llega 8 → <b>222</b>"]],
          [15 * mm, 18 * mm, (CW - 33 * mm) / 2, (CW - 33 * mm) / 2]),
    Spacer(1, 6), drift_chart(),
    P("Ese error que crece se llama <i>drift</i>. Es el teléfono escacharrado.", "cap"),
    PageBreak(),
    P("Qué hemos conseguido con el paso 2", "h2"),
    table([["Comprobación", "Resultado", "Qué demuestra"],
           ["Copia de la pizarra", "30 de 30 iguales", "Narrador y amigo tienen exactamente la misma imagen"],
           ["Vídeo quieto (la misma foto 8 veces)", "31 470 bytes la primera, 640 las últimas", "Si nada cambia, casi no se gasta"],
           ["mobile con q = 32", "<b>18,5 % menos</b> que III, con el mismo error", "Contar solo los cambios compensa"]],
          [52 * mm, 58 * mm, CW - 110 * mm]),
    Spacer(1, 5),
    ojo("¿Por qué solo un 18,5 %? Porque en <i>mobile</i> <b>casi todo se mueve</b> un poco. Decir «aquí ya no hay pelota, ahora "
        "hay fondo; y aquí ya no hay fondo, ahora hay pelota» sale caro. Sería mejor decir «la pelota se ha movido». Eso es el "
        "paso 3.", "LO QUE FALTABA"),
    Spacer(1, 4),
    P("Un arreglo posterior: la otra herramienta", "h2"),
    P("La DCT no es la única manera de resumir la imagen. VCF tiene otras, como la <b>2D-DWT</b>, y se elige con la opción -T. "
      "Nosotros usamos siempre la DCT, pero IPP tiene que funcionar también con las demás."),
    dwt_image(),
    futbol("Recuerda el truco del 128: se suma al entrar y se resta al salir. El profesor actualizó su 2D-DWT y cambió <b>el momento "
           "en que vuelve a sumar el 128</b>. Nosotros leíamos el resultado un poco antes, cuando aún no estaba sumado, y lo "
           "restábamos igual. Es como quitar 128 sin haberlo puesto antes: la imagen se quedaba casi negra.", "QUÉ PASABA"),
    Spacer(1, 5),
    table([["Con 2D-DWT, 8 frames y q = 48", "Error (RMSE)"],
           ["Antes de la actualización del profesor", "18,6"],
           ["Después de la actualización, sin arreglar", "103,7"],
           ["Con el arreglo", "<b>18,7</b>"]], [CW - 50 * mm, 50 * mm]),
    Spacer(1, 5),
    ojo("Esto <b>no es una mejora: es una avería arreglada</b>. La imagen vuelve a salir como debía. Con la DCT nunca falló, así "
        "que nuestros resultados de los pasos 2 y 3 no cambian. El cambio está en nuestro IPP.py; no se ha tocado nada del "
        "profesor.", "NO TE CONFUNDAS"),
    PageBreak(),
]

# 8. Paso 3
story += section(8, "Lo que hemos hecho", "Paso 3: las flechas de la pizarra",
                 "En vez de contar cada cambio, se dice de dónde viene cada zona de la imagen.")
story += [
    pitch_blocks(),
    P("Se parte la imagen en cuadros de 16 × 16 píxeles. Para cada uno, el codificador busca <b>dónde estaba ese trozo en la foto "
      "anterior</b> y lo apunta con una flecha, el <b>vector de movimiento</b>. La predicción se monta copiando los trozos desde "
      "donde dicen las flechas, y el residuo es solo lo que aún no cuadra."),
    futbol("«<b>La zona del 9 se ha movido 3 metros a la derecha</b>, y además el 9 ha levantado un brazo». La primera parte es "
           "la flecha; la segunda, el residuo. Mucho más corto que describir cómo queda cada hueco del campo.", "EN LA HISTORIA"),
    Spacer(1, 6),
    P("Cómo se elige la flecha: el juego de los parecidos", "h2"),
    P("Se prueba el cuadro en cada sitio posible, hasta 8 píxeles en cada dirección: 289 pruebas. En cada una se restan los "
      "píxeles y se suman las diferencias, sin signo. Esa suma es la <b>SAD</b>, y <b>gana la más pequeña</b>. Con un cuadro de "
      "2 × 2:"),
    sad_diagram(), Spacer(1, 6),
    futbol("Es buscar a un jugador en la foto anterior: miras por los alrededores de donde está ahora hasta dar con el que más "
           "se le parece. <b>Solo busca el narrador.</b> El amigo recibe la flecha ya hecha y mueve la ficha; por eso decodificar "
           "es mucho más rápido que codificar.", "EN LA HISTORIA"),
    PageBreak(),
]
im = real_images()
if im:
    story += [KeepTogether([P("En el vídeo de verdad (frame 10)", "h2"), im])]
story += [
    Spacer(1, 4),
    P("Mira la pelota roja: sin flechas deja un contorno muy marcado; con flechas casi desaparece. El residuo que queda (su "
      "«energía») baja de unos 895 a 514."),
    KeepTogether([P("Qué hemos conseguido con el paso 3", "h2"),
    table([["Comprobación", "Resultado"],
           ["Sin buscar movimiento (-S 0)", "Sale lo mismo que en el paso 2: no hemos roto nada"],
           ["Vídeo fabricado con un movimiento conocido", "Acierta el 96 % de las flechas"],
           ["mobile con q = 32", "<b>42,1 % menos</b> que III y con algo menos de error (14,12 frente a 14,45)"]],
          [70 * mm, CW - 70 * mm])]),
    PageBreak(),
]

# 9. Paso 4
story += section(9, "Lo que hemos hecho", "Paso 4: contar las flechas con menos palabras",
                 "La imagen no cambia ni un píxel. Lo que baja es la factura.")
story += [
    P("El problema", "h2"),
    P("Cada frame P lleva 396 flechas, y en el paso 3 cada una se guardaba con 2 bytes, valiera lo que valiera: <b>792 bytes por "
      "frame</b>. Con q alta el residuo encoge, pero las flechas no: con q = 128 eran <b>casi la mitad del fichero</b>."),
    P("La idea: lo que más se repite, con la palabra más corta", "h2"),
    P("Las zonas vecinas se mueven juntas, así que las flechas se repiten mucho. En nuestras medidas, <b>casi 8 de cada 10 son una "
      "de estas tres</b>: (0, −1), (0, 0) o (1, 0). Gastar lo mismo en ellas que en una rara es tirar el dinero."),
    vectors_diagram(), Spacer(1, 6),
    P("De eso se encarga <b>SCAAC</b>, un compresor que ya traía VCF. Va aprendiendo cuáles salen más y, además, mira las vecinas "
      "para adivinar la siguiente. No hemos programado ningún compresor: hemos reutilizado el suyo, y eso puntúa en la rúbrica."),
    futbol("Acuerdas con tu amigo unas <b>abreviaturas</b>. Si casi toda la defensa hace lo mismo, para eso usas una sílaba, y "
           "guardas las frases largas para el que hace algo raro. Los dos vais aprendiendo a la vez qué se repite, así que él "
           "siempre entiende la abreviatura.", "EN LA HISTORIA"),
    Spacer(1, 6),
    P("La sorpresa: restar la vecina no compensa", "h2"),
    P("La idea inicial era mandar solo la diferencia con la flecha de al lado, porque la mitad son idénticas. Se probó, y "
      "<b>ocupa más</b>:"),
    options_bars(),
    P("Lo que ocupan las 11 880 flechas de 32 frames, con q = 32.", "cap"), Spacer(1, 4),
    P("¿Por qué? Porque <b>SCAAC ya mira a las vecinas por su cuenta</b>: restarlas antes es hacer el trabajo dos veces. Y además "
      "estorba, porque salen más valores distintos (unos 180 en vez de 120) y cada uno necesita su propia abreviatura."),
    dato("Una idea que no funciona <b>también cuenta</b>: la rúbrica pide medir las técnicas, incluidas las que se descartan. Está en "
         "el notebook, con sus números.", "PARA LA NOTA"),
    PageBreak(),
    P("¿Cada cuánto se mandan?", "h2"),
    table([["Se comprimen juntas...", "Ocupan", "Qué pasa"],
           ["Las de un solo frame", "5 900 bytes", "Pocas: no da tiempo a aprender qué se repite"],
           ["<b>Las de un GOP (16 frames)</b>", "<b>3 900 bytes</b>", "<b>Elegido.</b> Aprende, y cada GOP se entiende solo"],
           ["Las de todo el vídeo", "3 700 bytes", "Algo menos, pero hay que tenerlas todas antes de empezar"]],
          [52 * mm, 32 * mm, CW - 84 * mm]),
    Spacer(1, 8),
    P("Qué hemos conseguido con el paso 4", "h2"),
    before_after(),
    P("El vídeo entero, 32 frames, con SCAAC. En dorado, lo que ocupan las flechas.", "cap"), Spacer(1, 4),
    ojo("«La imagen es idéntica a la del paso 3» <b>no</b> quiere decir que no se gane nada. Quiere decir que se ve <b>igual</b> y "
        "ocupa <b>menos</b>. Es como un ZIP: dentro está lo mismo, pero pesa menos. Si la imagen hubiera cambiado, habría un "
        "error.", "¿ENTONCES NO SE GANA NADA?"),
    Spacer(1, 6),
    table([["Comprobación", "Resultado"],
           ["Misma imagen que en el paso 3", "Idéntica byte a byte, con todas las q probadas"],
           ["Flechas, con q = 32", "De 23 760 a 3 904 bytes: <b>6 veces menos</b>"],
           ["¿Dónde se nota más?", "Con q alta: 1,6 % menos de fichero con q = 8, y <b>34 % menos con q = 128</b>"]],
          [60 * mm, CW - 60 * mm]),
    Spacer(1, 8),
    P("Dónde estamos en la liga", "h2"),
    P("La nota de eficiencia (3 puntos) sale de comparar IPP con <b>H.264</b>, el códec de vídeo profesional: cuántas veces lo que "
      "gasta él necesitamos nosotros para vernos igual. Medido con los 300 frames:"),
    table([["Equipo", "Veces lo que gasta H.264", "Puntos"],
           ["Mejor ejemplo del profesor", "1,28", "3"],
           ["<b>IPP en el paso 4, con SCAAC</b>", "<b>3,02</b>", "<b>1,5</b>"],
           ["IPP en el paso 3, con SCAAC", "3,30", "1,5"],
           ["Ejemplo sencillo del profesor", "5,15", "1"],
           ["IPP en el paso 3, con TIFF", "5,26", "1"]],
          [72 * mm, 60 * mm, CW - 132 * mm]),
    Spacer(1, 4),
    P("Los 2 puntos están en 3,00: <b>nos quedamos a un paso</b>. De eso se ocupa el paso 5."),
    PageBreak(),
]

# 10. Paso 5
story += section(10, "Lo que hemos hecho", "Paso 5: pensar si compensa",
                 "Hasta ahora el narrador buscaba la frase más exacta, costara lo que costara. Ahora también mira el precio.")
story += [
    P("La regla: fallo + precio", "h2"),
    P("Para cada decisión se pone una nota a cada opción y <b>gana la más baja</b>:"),
    boxed([P("nota = lo que falla + precio × lo que cuesta decirlo", "cardt")], GOLD_L, GOLD), Spacer(1, 6),
    P("Un caso real: una zona del papel blanco del calendario (frame 10, q = 32). Como todo es blanco, casi cualquier flecha vale:"),
    table([["Flecha", "Lo que falla", "Lo que cuesta", "Nota (precio = 15,5)"],
           ["(0, 8), rara", "<b>467</b>", "17,5 bits", "467 + 15,5 × 17,5 = <b>738</b>"],
           ["<b>(0, 0), de las habituales</b>", "550", "<b>1,6 bits</b>", "550 + 15,5 × 1,6 = <b>575</b>. Gana esta"]],
          [50 * mm, 28 * mm, 30 * mm, CW - 108 * mm]),
    P("Son cuentas que hace el narrador para decidir: la nota no se guarda en el fichero.", "cap"), Spacer(1, 4),
    dato("El precio no es un número inventado: sale de <b>nuestra propia curva</b>. Mirándola se ve cuánto error se quita con cada "
         "bit de más. Con q alta ya aceptamos más error, así que cada bit tiene que aprovecharse más: el precio sube.",
         "¿DE DÓNDE SALE EL PRECIO?"),
    P("Las cuatro decisiones", "h2"),
    grid([("1. Flechas con precio", "Entre dos flechas que aciertan casi igual, la habitual. Adiós a las flechas locas del papel blanco. "
           "<b>«Como los demás», mejor que una frase rara.</b>", GRASS_L),
          ("2. Mejor foto de partida", "El frame I se guarda con más calidad (la mitad de q). Gasta más, pero los 15 P siguientes salen de él. "
           "<b>Describe bien la alineación al principio y luego corregirás menos.</b>", GRASS_L),
          ("3. Dejarlo como está (<i>skip</i>)", "Si retocar una zona cuesta más de lo que mejora, no se retoca. "
           "<b>«El lateral, medio metro más atrás»: no merece la llamada.</b>", GRASS_L),
          ("4. Pintarlo de cero (<i>intra</i>)", "Si algo acaba de aparecer, no se parece a nada de antes: se describe desde cero. Si le pasa a "
           "más de media pizarra, es otra escena y va un frame I. <b>Cambio de cámara: se borra la pizarra.</b>", GRASS_L)]),
    PageBreak(),
    P("Qué decide en cada zona", "h2"),
    modes_image(),
    P("En verde, las zonas que se dejan como están. En dorado, las que se pintan de cero.", "cap"), Spacer(1, 4),
    P("Con q = 64, en el primer frame P el narrador prepara las dos versiones y las compara de verdad:"),
    table([["Versión", "Zonas sin retocar", "Ocupa", "Error"],
           ["Retocándolo todo", "125 de 396", "1 726 bytes", "18,22"],
           ["<b>Dejando lo que no compensa</b>", "365 de 396", "<b>706 bytes</b>", "19,76"]],
          [62 * mm, 40 * mm, 36 * mm, CW - 138 * mm]),
    P("Menos de la mitad de palabras por un poco más de error: compensa, y se queda la segunda.", "cap"), Spacer(1, 4),
    P("Cuando cambia la escena", "h2"),
    P("<i>mobile</i> no tiene cambios de plano, así que fabricamos uno: a mitad del vídeo, la imagen se pone boca abajo y en negativo. "
      "IPP lo detecta solo:"),
    table([["8 frames, q = 8", "Tipos de frame", "Ocupa", "Error justo tras el cambio"],
           ["Sin detectarlo", "IPPP<b>P</b>PPP", "371 KB", "11,48"],
           ["<b>Detectándolo</b>", "IPPP<b>I</b>PPP", "345 KB", "<b>5,23</b>"]],
          [42 * mm, 40 * mm, 34 * mm, CW - 116 * mm]), Spacer(1, 6),
    dato("Esto arregla una limitación que arrastrábamos desde el paso 2: con q pequeña, un cambio de plano podía estropear un "
         "frame.", "UNA DEUDA PAGADA"),
    P("La sorpresa: el <i>skip</i> solo no sirve, en equipo sí", "h2"),
    P("El profesor avisó de que a él el <i>skip</i> no le compensó, y probado solo nos pasa lo mismo. Pero si la foto de partida es "
      "buena, sí ayuda: hay menos que retocar. Ahorro para verse igual que el paso 4, con 32 frames:"),
    table([["Qué se activa", "Ahorro"],
           ["Flechas con precio", "1,0 %"],
           ["Flechas con precio + <i>skip</i>", "0,8 %"],
           ["Flechas con precio + mejor foto de partida", "7,8 %"],
           ["<b>Flechas con precio + mejor foto + <i>skip</i></b>", "<b>10,3 %</b>"]],
          [110 * mm, CW - 110 * mm]),
    PageBreak(),
    P("Qué hemos conseguido con el paso 5", "h2"),
    P("Cuántas veces gastamos lo que H.264 para vernos igual, al añadir cada idea. Medido con los 300 frames:"),
    league_bars(), Spacer(1, 4),
    table([["Equipo", "Veces lo que gasta H.264", "Puntos"],
           ["Mejor ejemplo del profesor", "1,28", "3"],
           ["<b>IPP hoy (paso 5)</b>", "<b>2,73</b>", "<b>2</b>"],
           ["IPP en el paso 4", "3,02", "1,5"],
           ["Ejemplo sencillo del profesor", "5,15", "1"]],
          [72 * mm, 60 * mm, CW - 132 * mm]),
    Spacer(1, 4),
    P("Hemos pasado la línea de 3,00: <b>2 puntos en vez de 1,5</b>. Los 2,5 están en 2,00."), Spacer(1, 4),
    ojo("En el paso 4 la imagen no cambiaba. <b>En el paso 5 sí cambia</b>, y con la misma q el fichero puede salir más grande o más "
        "pequeño. Por eso no se comparan dos pruebas con la misma q, sino las curvas: cuánto ocupa cada uno <b>para verse "
        "igual</b>.", "OJO AL COMPARAR"),
    Spacer(1, 6),
    table([["300 frames", "Paso 4", "Paso 5", "Qué ha pasado"],
           ["q = 32", "2 898 KB, error 14,43", "3 113 KB, error 13,65", "Ocupa más, pero se ve mejor"],
           ["q = 64", "970 KB, error 22,05", "813 KB, error 21,54", "<b>Ocupa menos y se ve mejor</b>"],
           ["q = 128", "313 KB, error 31,92", "280 KB, error 29,16", "<b>Ocupa menos y se ve mejor</b>"]],
          [24 * mm, 46 * mm, 46 * mm, CW - 116 * mm]),
    Spacer(1, 8),
    table([["Comprobación", "Resultado"],
           ["Con todo apagado", "Idéntico al paso 4, byte a byte: no hemos roto nada"],
           ["Copia de la pizarra", "30 de 30 iguales: narrador y amigo siguen viendo lo mismo"],
           ["Solo frames I (-G 1)", "Idéntico a III"],
           ["¿Qué hace el amigo de más?", "Nada: las decisiones las toma el narrador. A cambio, el narrador tarda algo más del doble"]],
          [60 * mm, CW - 60 * mm]),
    PageBreak(),
]

# 11. Pasos 6 y 7
story += section(11, "Más adelante", "Los pasos 6 y 7",
                 "Solo un resumen. Los explicaremos con este mismo detalle cuando lleguemos.")
story += [progress(), Spacer(1, 6)]
future = [
    ("6", "Mejoras (opcional)",
     "Vectores con precisión de medio píxel, búsquedas rápidas, OBMC (bloques solapados) o bloques de tamaño variable.",
     "Un <b>VAR más preciso</b> (medio píxel), un <b>ojeador</b> que mira primero donde suele estar el jugador "
     "(búsqueda rápida), <b>pases suaves</b> entre zonas (OBMC) y <b>zonas grandes</b> en el césped vacío pero pequeñas "
     "en el área (bloques variables).",
     "Cada mejora con su curva RD y su coste en tiempo."),
    ("7", "Evaluación y memoria final",
     "Curvas de IPP frente a III con varios q (y otras secuencias si hay), efecto de G, M y S, y el notebook de entrega.",
     "<b>La final</b>: enseñar en el campo del profesor que nuestro equipo gana al rival en todos los presupuestos.",
     "IPP_pgm354.ipynb completo, ejecutable en Linux, con IPP por debajo de III en todas las curvas."),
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

# 12. Chuleta
story += [PageBreak()]
story += section(12, "Chuleta", "Todo en una página", "Para repasar antes de hablar con el profesor.")
gl = [["Término", "Qué es", "En la historia"],
      ["Códec", "Codificador y decodificador", "Narrador y amigo"],
      ["Frame I", "Se guarda entero", "Describir todo el campo"],
      ["Frame P", "Se guardan los cambios", "«Todo igual, pero...»"],
      ["GOP (-G)", "Un I y los P que le siguen", "Cada cuánto repasas el campo entero"],
      ["Predicción", "Lo que se espera, antes de mirar", "Lo que ya hay en la pizarra"],
      ["Residuo", "Original menos predicción", "Lo que hay que contar"],
      ["Reconstruido", "Predicción más residuo descomprimido", "La pizarra después de la llamada"],
      ["Bucle cerrado", "Predecir con el reconstruido", "Llevar una copia de la pizarra del amigo"],
      ["Vector de movimiento", "De dónde viene cada cuadro", "La flecha de la pizarra"],
      ["-M y -S", "Tamaño del cuadro y alcance al buscar", "Tamaño de la zona y distancia a la que miras"],
      ["SAD", "Suma de diferencias entre dos cuadros", "Cuánto se parecen dos jugadores"],
      ["SCAAC", "Compresor que aprende qué se repite", "Las abreviaturas que acuerdas con tu amigo"],
      ["DCT", "Resume cada bloque de 8 × 8", "«Todo el equipo ha avanzado»"],
      ["q", "Cuánto se redondea", "«9,70 metros» o «un poco»"],
      ["BPP / RMSE", "Lo que ocupa / lo que falla", "La factura / las fichas mal puestas"],
      ["J = R + λ·D", "Nota que junta lo que ocupa y lo que falla", "¿Merece la pena decirlo?"],
      ["Inter / skip / intra", "Retocar, dejar igual o hacer de nuevo", "Corregir la ficha, no tocarla o pintar de cero"],
      ["Manifest", "Fichero con los datos de la codificación", "La ficha del partido: tamaño, frames, tipos..."]]
story += [table(gl, [38 * mm, 66 * mm, CW - 104 * mm]), Spacer(1, 8)]
story += [KeepTogether([P("Ponte a prueba", "h2"),
    table([["Pregunta", "Respuesta"],
           ["¿Por qué el papel sale gris en el residuo?", "Blanco menos blanco da 0, y el 0 se dibuja en gris (128)"],
           ["¿Por qué el decodificador no busca las flechas?", "Porque le llegan hechas en el fichero. Solo copia trozos"],
           ["Con un vídeo quieto, ¿ayuda el paso 3?", "No: todas las flechas serían (0, 0) y ya bastaba con el paso 2"],
           ["¿Dónde se pierde calidad?", "Solo al cuantizar, o sea, al redondear con q"],
           ["¿El paso 4 cambia la imagen?", "No. Las flechas se recuperan exactas; solo ocupan menos"],
           ["¿Por qué no se resta la flecha vecina?", "Porque SCAAC ya se fija en las vecinas. Restando ocupa más"],
           ["¿Por qué mejorar los frames I, si gastan más?", "Porque los 15 P siguientes salen de ellos"]],
          [76 * mm, CW - 76 * mm])]), Spacer(1, 8),
          KeepTogether([boxed([P("PARA EL PROFESOR, EN UNA FRASE", "callh"), Spacer(1, 3),
                 P("«III comprime cada frame por separado. IPP predice cada frame P a partir del anterior, siguiendo el movimiento, y solo "
                   "comprime la diferencia, con los códecs de VCF. Cada decisión mira lo que ocupa y lo que falla. Con 300 frames gasta 2,73 "
                   "veces lo que H.264.»", "quote")], GOLD_L, GOLD)])]

doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=M, rightMargin=M, topMargin=15 * mm, bottomMargin=18 * mm,
                      title="IPP explicado como un partido", author="Pablo Jesús Galera Martínez")
frame = Frame(M, 18 * mm, CW, H - 33 * mm, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
doc.addPageTemplates([PageTemplate("cover", frames=[Frame(0, 0, W, H, id="c")], onPage=on_cover),
                      PageTemplate("normal", frames=[frame], onPage=on_page)])
doc.build(story)
print("Escrito", OUT)
