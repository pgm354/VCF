import sys
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer,
                                Table, TableStyle, KeepTogether, PageBreak)
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon, Circle

OUT = sys.argv[1]

F = "C:/Windows/Fonts/"
pdfmetrics.registerFont(TTFont("UI", F + "segoeui.ttf"))
pdfmetrics.registerFont(TTFont("UI-B", F + "segoeuib.ttf"))
pdfmetrics.registerFont(TTFont("UI-I", F + "segoeuii.ttf"))
pdfmetrics.registerFont(TTFont("UI-L", F + "segoeuil.ttf"))
pdfmetrics.registerFont(TTFont("UI-SB", F + "seguisb.ttf"))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily("UI", normal="UI", bold="UI-B", italic="UI-I", boldItalic="UI-B")

NAVY = colors.HexColor("#1D2B45")
TEAL = colors.HexColor("#0F7C86")
TEAL_L = colors.HexColor("#E3F2F3")
GREY = colors.HexColor("#5B6573")
LINE = colors.HexColor("#D5DBE2")
BG = colors.HexColor("#F4F6F9")
AMBER = colors.HexColor("#B7791F")
AMBER_L = colors.HexColor("#FBF3E4")

W, H = A4
M = 18 * mm

st = {
    "title": ParagraphStyle("title", fontName="UI-B", fontSize=24, leading=29, textColor=NAVY),
    "subtitle": ParagraphStyle("subtitle", fontName="UI-L", fontSize=13, leading=18, textColor=GREY),
    "h1": ParagraphStyle("h1", fontName="UI-B", fontSize=15, leading=20, textColor=NAVY, spaceBefore=4, spaceAfter=6),
    "body": ParagraphStyle("body", fontName="UI", fontSize=9.6, leading=14, textColor=colors.HexColor("#222B36")),
    "small": ParagraphStyle("small", fontName="UI", fontSize=8.4, leading=12, textColor=GREY),
    "label": ParagraphStyle("label", fontName="UI-SB", fontSize=7.8, leading=10, textColor=TEAL),
    "steptitle": ParagraphStyle("steptitle", fontName="UI-B", fontSize=12.5, leading=16, textColor=NAVY),
    "stepobj": ParagraphStyle("stepobj", fontName="UI-I", fontSize=9.4, leading=13.5, textColor=GREY),
    "bullet": ParagraphStyle("bullet", fontName="UI", fontSize=9.2, leading=13.2, textColor=colors.HexColor("#222B36"),
                             leftIndent=10, bulletIndent=0),
    "cell": ParagraphStyle("cell", fontName="UI", fontSize=8.8, leading=12, textColor=colors.HexColor("#222B36")),
    "cellb": ParagraphStyle("cellb", fontName="UI-SB", fontSize=8.8, leading=12, textColor=NAVY),
    "badge": ParagraphStyle("badge", fontName="UI-B", fontSize=20, leading=22, textColor=colors.white, alignment=TA_CENTER),
}


def on_page(c, doc):
    c.saveState()
    c.setFillColor(TEAL)
    c.rect(0, H - 5 * mm, W, 5 * mm, stroke=0, fill=1)
    c.setFont("UI", 7.8)
    c.setFillColor(GREY)
    c.drawString(M, 10 * mm, "Pablo Jesús Galera Martínez · Sistemas Multimedia (MII, UAL) · Proyecto IPP")
    c.drawRightString(W - M, 10 * mm, f"{doc.page}")
    c.setStrokeColor(LINE)
    c.setLineWidth(0.5)
    c.line(M, 14 * mm, W - M, 14 * mm)
    c.restoreState()


def P(text, style="body"):
    return Paragraph(text, st[style])


# ---------- Diagram: hybrid IPP encoder ----------
def box(d, x, y, w, h, text, fill, stroke, fc=NAVY, font="UI-SB", fs=8.2):
    d.add(Rect(x, y, w, h, rx=4, ry=4, fillColor=fill, strokeColor=stroke, strokeWidth=0.9))
    lines = text.split("\n")
    total = len(lines) * (fs + 2)
    for i, ln in enumerate(lines):
        d.add(String(x + w / 2, y + h / 2 + total / 2 - (i + 1) * (fs + 2) + 2.5, ln,
                     fontName=font, fontSize=fs, fillColor=fc, textAnchor="middle"))


def arrow(d, pts, col=GREY):
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        d.add(Line(x1, y1, x2, y2, strokeColor=col, strokeWidth=1.1))
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    s = 5
    d.add(Polygon([x2, y2,
                   x2 - s * math.cos(a) + s * 0.55 * math.sin(a), y2 - s * math.sin(a) - s * 0.55 * math.cos(a),
                   x2 - s * math.cos(a) - s * 0.55 * math.sin(a), y2 - s * math.sin(a) + s * 0.55 * math.cos(a)],
                  fillColor=col, strokeColor=col, strokeWidth=0.5))


def diagram():
    dw, dh = W - 2 * M, 150
    d = Drawing(dw, dh)
    d.add(Rect(0, 0, dw, dh, rx=6, ry=6, fillColor=BG, strokeColor=None))
    yt = 92
    bh = 34
    # top row
    box(d, 12, yt, 70, bh, "Frame n\n(original)", colors.white, LINE)
    d.add(Circle(112, yt + bh / 2, 11, fillColor=colors.white, strokeColor=TEAL, strokeWidth=1.2))
    d.add(String(112, yt + bh / 2 - 4, "−", fontName="UI-B", fontSize=13, fillColor=TEAL, textAnchor="middle"))
    box(d, 150, yt, 98, bh, "Residuo\n(con signo)", colors.white, LINE)
    box(d, 276, yt, 118, bh, "Cadena 2D de VCF\n-t  -T  -a  -c", TEAL_L, TEAL)
    box(d, 422, yt, 80, bh, "Code-stream\n+ vectores", NAVY, NAVY, fc=colors.white)
    arrow(d, [(82, yt + bh / 2), (101, yt + bh / 2)])
    arrow(d, [(123, yt + bh / 2), (150, yt + bh / 2)])
    arrow(d, [(248, yt + bh / 2), (276, yt + bh / 2)])
    arrow(d, [(394, yt + bh / 2), (422, yt + bh / 2)])
    # bottom row (decoder inside encoder)
    yb = 22
    box(d, 276, yb, 118, bh, "Decodificar\n(el codificador también)", colors.white, LINE)
    box(d, 150, yb, 98, bh, "Frame n−1\nreconstruido", colors.white, LINE)
    box(d, 12, yb, 120, bh, "Estimación y compensación\nde movimiento (-M, -S)", AMBER_L, AMBER)
    arrow(d, [(335, yt), (335, yb + bh)])
    arrow(d, [(276, yb + bh / 2), (248, yb + bh / 2)])
    arrow(d, [(150, yb + bh / 2), (132, yb + bh / 2)])
    arrow(d, [(112, yb + bh), (112, yt + bh / 2 - 11)], col=AMBER)
    d.add(String(118, 72, "predicción", fontName="UI-I", fontSize=7.6, fillColor=AMBER))
    arrow(d, [(47, yt), (47, 70), (72, 70), (72, yb + bh)], col=GREY)
    d.add(String(14, 62, "frame n", fontName="UI-I", fontSize=7.2, fillColor=GREY))
    d.add(String(dw - 12, dh - 14, "Bucle cerrado: la predicción usa el frame reconstruido, no el original",
                 fontName="UI-I", fontSize=7.6, fillColor=GREY, textAnchor="end"))
    return d


# ---------- Timeline overview ----------
STEPS = [
    ("0", "Punto de partida", "III como referencia"),
    ("1", "Esqueleto", "IPP.py con GOP"),
    ("2", "Frames P", "sin movimiento"),
    ("3", "Movimiento", "block matching"),
    ("4", "Info. lateral", "vectores + manifest"),
    ("5", "Optimización RD", "J = R + λ·D"),
    ("6", "Mejoras", "opcionales"),
    ("7", "Evaluación", "y memoria final"),
]


def timeline():
    dw, dh = W - 2 * M, 70
    d = Drawing(dw, dh)
    n = len(STEPS)
    gap = dw / n
    yc = 46
    d.add(Line(gap / 2, yc, dw - gap / 2, yc, strokeColor=LINE, strokeWidth=2))
    for i, (num, t1, t2) in enumerate(STEPS):
        x = gap / 2 + i * gap
        fill = NAVY if i == 0 else (AMBER if i == 6 else TEAL)
        d.add(Circle(x, yc, 12, fillColor=fill, strokeColor=colors.white, strokeWidth=2))
        d.add(String(x, yc - 4.5, num, fontName="UI-B", fontSize=12, fillColor=colors.white, textAnchor="middle"))
        d.add(String(x, 20, t1, fontName="UI-SB", fontSize=8, fillColor=NAVY, textAnchor="middle"))
        d.add(String(x, 9, t2, fontName="UI", fontSize=7.2, fillColor=GREY, textAnchor="middle"))
    return d


# ---------- Step card ----------
def step_card(num, title, objective, items, result, ref, accent=TEAL, tag=None):
    badge = Table([[P(num, "badge")]], colWidths=[16 * mm], rowHeights=[16 * mm])
    badge.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), accent),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROUNDEDCORNERS", [5, 5, 5, 5]),
    ]))
    head = [P(title + (f'  <font name="UI-SB" size="8" color="#B7791F">{tag}</font>' if tag else ""), "steptitle"),
            Spacer(1, 2), P(objective, "stepobj")]
    inner = [P("QUÉ SE HACE", "label"), Spacer(1, 2)]
    inner += [Paragraph(it, st["bullet"], bulletText="•") for it in items]
    inner += [Spacer(1, 5), P("RESULTADO Y VALIDACIÓN", "label"), Spacer(1, 2), P(result, "body"),
              Spacer(1, 5), P(f"Referencia en el enunciado: <b>TODO.md {ref}</b>", "small")]
    t = Table([[badge, head], ["", inner]], colWidths=[22 * mm, W - 2 * M - 22 * mm])
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BOX", (0, 0), (-1, -1), 0.7, LINE),
        ("LINEBEFORE", (0, 0), (0, -1), 3, accent),
        ("BACKGROUND", (0, 0), (-1, 0), BG),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, 0), 8),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
        ("TOPPADDING", (0, 1), (-1, 1), 8),
        ("BOTTOMPADDING", (0, 1), (-1, 1), 10),
    ]))
    return KeepTogether([t, Spacer(1, 9)])


story = []

# ---------- Page 1 ----------
story += [
    Spacer(1, 6),
    P("PROYECTO DE LA ASIGNATURA · SISTEMAS MULTIMEDIA", "label"),
    Spacer(1, 4),
    P("IPP: un códec de vídeo con compensación de movimiento", "title"),
    Spacer(1, 4),
    P("Plan de desarrollo por pasos, sobre el framework VCF", "subtitle"),
    Spacer(1, 10),
    P('<font name="UI-SB" color="#1D2B45">Pablo Jesús Galera Martínez</font>'
      '<font color="#5B6573">  ·  Sistemas Multimedia  ·  Máster en Ingeniería Informática  ·  '
      'Universidad de Almería  ·  Curso 2026/2027</font>', "body"),
    Spacer(1, 10),
    P("Objetivo", "h1"),
    P("VCF incluye <b>III</b>, un códec de vídeo que comprime cada frame de forma independiente "
      "(todas las imágenes son <i>intra</i>, de ahí su nombre). III aprovecha la redundancia espacial, "
      "la estadística y la perceptual, pero <b>no la temporal</b>: frames consecutivos de un vídeo son muy "
      "parecidos y, aun así, cada uno se codifica como si fuera el primero."),
    Spacer(1, 6),
    P("El proyecto consiste en implementar <b>IPP</b>: un códec que hace lo mismo que III y, además, "
      "explota la redundancia temporal. El vídeo se divide en GOPs (grupos de frames): el primero de cada "
      "GOP es un frame <b>I</b> (codificado como en III) y los siguientes son frames <b>P</b>, predichos a "
      "partir del frame anterior mediante estimación y compensación de movimiento. Solo se codifica el "
      "<b>residuo</b> de esa predicción, que tiene mucha menos energía que el frame. Por ejemplo, un GOP "
      "de 16 frames es 1 frame I seguido de 15 frames P."),
    Spacer(1, 6),
    P("Todas las decisiones del códec deben minimizar el coste <b>J = R + λ·D</b> (R en bits/píxel, D como "
      "RMSE), y el resultado se evalúa comparando sus curvas tasa-distorsión con las de III."),
    Spacer(1, 12),
    P("Esquema del codificador IPP", "h1"),
    diagram(),
    Spacer(1, 12),
    P("Los pasos de un vistazo", "h1"),
    timeline(),
    Spacer(1, 4),
    P("Cada paso termina en algo que se puede ejecutar, medir y enseñar. El paso 6 (en ámbar) es opcional "
      "y depende del tiempo disponible.", "small"),
    PageBreak(),
]

# ---------- Steps ----------
story += [P("Descripción de cada paso", "h1"), Spacer(1, 4)]

story.append(step_card(
    "0", "Punto de partida: III como referencia",
    "Reproducir III en mi equipo y medir su rendimiento: es la línea base que IPP tiene que mejorar.",
    ["Descargar la secuencia de prueba <i>mobile</i> (352×288) y extraer los 32 primeros frames a PNG.",
     "Codificar y decodificar con la cadena por defecto (2D-DCT, YCoCg, deadzone, TIFF).",
     "Repetir con varios pasos de cuantización <i>q</i> para obtener la curva tasa-distorsión (BPP frente a RMSE).",
     "Adaptar las rutas de trabajo (<i>/tmp</i>) para que todo funcione en mi entorno local."],
    "Tabla y curva RD de III. El enunciado da como referencia 2,50 bits/píxel con un RMSE de 14,45 para "
    "esta secuencia con la cadena por defecto.",
    "§1 y §8", accent=NAVY))

story.append(step_card(
    "1", "Esqueleto de IPP.py",
    "Crear el códec IPP integrado en VCF, con la misma interfaz y flexibilidad que III.",
    ["Clase <i>IPP.CoDec</i> que hereda de <i>video_coding.CoDec</i>, igual que <i>III.CoDec</i>, con las "
     "mismas convenciones de ficheros (originales, code-stream, decodificados, manifest).",
     "Admite cualquier módulo 2D de VCF (-T, -t, -a, -f, -c) con sus parámetros, y la ayuda (-h) los muestra.",
     "Nueva opción -G (tamaño del GOP): el primer frame de cada GOP es I y el resto P. En este paso los P "
     "todavía se codifican como I."],
    "<b>IPP.py -G 1</b> produce exactamente el mismo resultado (ficheros, BPP y RMSE) que III.",
    "§3, §7 y §8"))

story.append(step_card(
    "2", "Frames P con predicción temporal (sin movimiento)",
    "Explotar la redundancia temporal en su forma más sencilla: predecir cada frame con el anterior.",
    ["Residuo = frame actual − frame anterior <b>reconstruido</b>. El codificador también decodifica "
     "cada frame (bucle cerrado), para que codificador y decodificador usen la misma referencia y no se "
     "acumule el error (<i>drift</i>).",
     "Pasar residuos con signo (entre −255 y 255) a la cadena 2D sin recortarlos: mediante una interfaz en "
     "memoria de los códecs 2D o una imagen intermedia de 16 bits con offset.",
     "Revisar los offsets que ya añaden algunos módulos (por ejemplo, el 128 del cuantizador deadzone)."],
    "Los frames reconstruidos por el codificador son idénticos a los del decodificador. Una secuencia "
    "estática da frames P de casi 0 bits. Primera comparación de curvas RD entre IPP y III.",
    "§3, §4.3 y §9"))

story.append(step_card(
    "3", "Estimación y compensación de movimiento",
    "Predecir mejor cada frame siguiendo el movimiento de los objetos y de la cámara.",
    ["<i>Block matching</i>: el frame se divide en bloques de B×B píxeles (-M) y, para cada bloque, se "
     "busca el desplazamiento (vector de movimiento) dentro de un rango (-S) que minimiza la SAD de la luminancia.",
     "Búsqueda completa vectorizada con NumPy (o <i>cv2.matchTemplate</i>), porque en Python puro es muy lenta.",
     "Tratamiento de los bordes (padding de la referencia) y de tamaños de frame no múltiplos del bloque.",
     "Compensación de movimiento: los vectores estimados en la luminancia se aplican a las tres componentes."],
    "Campo de vectores dibujado sobre el vídeo, comparación de la energía del residuo con y sin movimiento, "
    "y nueva curva RD.",
    "§4.1"))

story.append(step_card(
    "4", "Codificación de la información lateral",
    "Que los vectores de movimiento cuesten los mínimos bits posibles y que el decodificador tenga todo lo que necesita.",
    ["Predicción de cada vector a partir de sus vecinos (mediana de izquierda, arriba y arriba-derecha) y "
     "codificación entrópica del error de predicción (Huffman o aritmética), nunca con <i>pickle</i>.",
     "Ficheros de vectores <i>&lt;-e&gt;_NNNN_mv.*</i>, que VCF contabiliza automáticamente en la tasa de la secuencia.",
     "Manifest <i>&lt;-e&gt;_IPP.txt</i>: tipo de cada frame (o tamaño del GOP), tamaño de bloque, precisión "
     "de los vectores, cadena 2D usada y tamaño de los frames."],
    "Desglose de la tasa: cuántos bits van al residuo y cuántos a los vectores.",
    "§6"))

story.append(step_card(
    "5", "Optimización tasa-distorsión",
    "Que cada decisión del códec se tome para minimizar J = R + λ·D.",
    ["Modos por bloque en los frames P: <b>inter</b> (residuo + vector), <b>intra</b> (sin predicción "
     "temporal) y <b>skip</b> (sin residuo, ideal para fondos estáticos).",
     "Búsqueda de vectores con coste de tasa: R(mv) + λ<sub>mv</sub>·SAD, que favorece campos de movimiento suaves.",
     "Frames I adaptativos: si la mayoría de los bloques se codifican mejor sin predicción (cambio de escena), "
     "el frame pasa a ser I.",
     "Relación de λ con el paso de cuantización (λ proporcional a 1/Q², como en H.264) y pasos distintos para frames I y P."],
    "Mapa de modos de cada frame y mejora de la curva RD respecto al paso 4.",
    "§5"))

story.append(step_card(
    "6", "Mejoras opcionales",
    "Ampliar el códec con una o dos técnicas avanzadas, según el tiempo disponible.",
    ["Precisión de medio o cuarto de píxel en los vectores, interpolando la referencia.",
     "Búsquedas rápidas (tres pasos, diamante, jerárquica) frente a la búsqueda completa.",
     "OBMC (compensación de movimiento con bloques solapados), que elimina los bordes de bloque del residuo.",
     "Bloques de tamaño variable (quadtree), movimiento global o flujo óptico denso (Farnebäck en OpenCV)."],
    "Cada mejora acompañada de su curva RD y de su coste computacional.",
    "§4.1 y §4.2", accent=AMBER, tag="OPCIONAL"))

story.append(step_card(
    "7", "Evaluación y memoria final",
    "Demostrar que IPP supera a III y documentar cómo se ha construido el códec.",
    ["Curvas BPP–RMSE de IPP y III con varias secuencias y varios pasos de cuantización.",
     "Estudio del efecto del tamaño del GOP, del tamaño de bloque y del rango de búsqueda.",
     "Notebook de entrega (.ipynb) con la explicación, el código y los resultados de cada paso."],
    "Notebook final de la asignatura, con IPP por debajo de III en todas las curvas RD.",
    "§2 y §8"))

# ---------- Methodology + calendar + questions ----------
story.append(PageBreak())
story += [P("Forma de trabajo", "h1")]
meth = [
    ("Control de versiones", "El proyecto se desarrolla en una rama propia (<i>ipp</i>) de mi fork de VCF. "
     "La rama <i>main</i> se mantiene como copia del repositorio de la asignatura y se sincroniza con él."),
    ("Validación continua", "Cada paso se valida (con las pruebas del §8 del enunciado) antes de pasar al "
     "siguiente, y su curva RD se guarda para poder comparar la evolución del códec."),
    ("Memoria incremental", "El notebook de entrega se construye desde el principio: cada paso añade su "
     "sección con explicación, código y resultados. Un diario de desarrollo recoge fechas, decisiones y dudas."),
]
rows = [[P(a, "cellb"), P(b, "cell")] for a, b in meth]
t = Table(rows, colWidths=[42 * mm, W - 2 * M - 42 * mm])
t.setStyle(TableStyle([
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("LINEBELOW", (0, 0), (-1, -2), 0.5, LINE),
    ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ("LEFTPADDING", (0, 0), (-1, -1), 6),
]))
story += [t, Spacer(1, 16)]

story += [P("Calendario orientativo", "h1"),
          P("Entrega a finales de enero de 2027. Fechas aproximadas, a ajustar según el avance.", "small"),
          Spacer(1, 6)]
cal = [["Paso", "Contenido", "Fechas"],
       ["0", "Punto de partida: III como referencia", "10 de diciembre"],
       ["1", "Esqueleto de IPP.py", "11 – 14 de diciembre"],
       ["2", "Frames P sin movimiento", "15 – 21 de diciembre"],
       ["3", "Estimación y compensación de movimiento", "22 de diciembre – 4 de enero"],
       ["4", "Codificación de la información lateral", "5 – 11 de enero"],
       ["5", "Optimización tasa-distorsión", "12 – 18 de enero"],
       ["6", "Mejoras opcionales", "19 – 24 de enero"],
       ["7", "Evaluación y memoria final", "25 – 31 de enero"]]
cal_rows = [[P(c, "cellb") for c in cal[0]]] + [[P(r[0], "cellb"), P(r[1], "cell"), P(r[2], "cell")] for r in cal[1:]]
ct = Table(cal_rows, colWidths=[16 * mm, 100 * mm, W - 2 * M - 116 * mm])
ct.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), TEAL_L),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, BG]),
    ("LINEBELOW", (0, 0), (-1, 0), 0.8, TEAL),
    ("BACKGROUND", (0, 7), (-1, 7), AMBER_L),
    ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ("LEFTPADDING", (0, 0), (-1, -1), 6),
]))
story += [ct, Spacer(1, 16)]

story += [P("Preguntas abiertas", "h1")]
qs = ["¿Qué forma prefiere para pasar residuos con signo a los códecs 2D: una interfaz en memoria "
      "(<i>encode_img</i> / <i>decode_img</i>) o una imagen intermedia de 16 bits con offset?",
      "¿La entrega es solo el notebook o también el código de <i>IPP.py</i> en el fork?",
      "¿Con qué secuencias de vídeo se evaluará el códec, además de <i>mobile</i>?",
      "¿Qué parte del enunciado se considera mínima y cuál cuenta como mejora?"]
qbox = Table([[[Paragraph(q, st["bullet"], bulletText="?") for q in qs]]], colWidths=[W - 2 * M])
qbox.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), BG),
    ("LINEBEFORE", (0, 0), (0, -1), 3, NAVY),
    ("TOPPADDING", (0, 0), (-1, -1), 9), ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
    ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 12),
]))
story.append(qbox)

doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=M, rightMargin=M, topMargin=16 * mm, bottomMargin=20 * mm,
                      title="IPP: plan de desarrollo", author="Pablo Jesús Galera Martínez",
                      subject="Sistemas Multimedia - Máster en Ingeniería Informática (UAL)")
doc.addPageTemplates([PageTemplate(id="p", frames=[Frame(M, 20 * mm, W - 2 * M, H - 36 * mm, id="f",
                                                         leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)],
                                   onPage=on_page)])
doc.build(story)
print("written", OUT)
