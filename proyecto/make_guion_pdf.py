"""Guion de la reunión con el profesor (10/12/2026), en formato móvil: una sola página larga y estrecha.

Uso: python make_guion_pdf.py salida.pdf   (requiere reportlab; fuentes Segoe UI de Windows)
"""
import sys
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.platypus import Paragraph, Spacer, Table, TableStyle
from reportlab.pdfgen import canvas

OUT = sys.argv[1]
F = "C:/Windows/Fonts/"
for name, fn in [("UI", "segoeui.ttf"), ("UI-B", "segoeuib.ttf"), ("UI-I", "segoeuii.ttf"),
                 ("UI-SB", "seguisb.ttf"), ("UI-L", "segoeuil.ttf")]:
    pdfmetrics.registerFont(TTFont(name, F + fn))
registerFontFamily("UI", normal="UI", bold="UI-B", italic="UI-I", boldItalic="UI-B")

NAVY = colors.HexColor("#1D2B45")
TEAL = colors.HexColor("#0F7C86")
TEAL_L = colors.HexColor("#E3F2F3")
BLUE = colors.HexColor("#2F5D9E")
BLUE_L = colors.HexColor("#E8EFF9")
AMBER = colors.HexColor("#A86A12")
AMBER_L = colors.HexColor("#FBF1DF")
GREY = colors.HexColor("#5B6573")
BG = colors.HexColor("#F4F6F9")
INK = colors.HexColor("#1F2630")

PW = 92 * mm           # ancho de página: proporción de móvil
MX = 5 * mm
CW = PW - 2 * MX

S = {
    "kicker": ParagraphStyle("k", fontName="UI-SB", fontSize=8, leading=10, textColor=TEAL),
    "title": ParagraphStyle("t", fontName="UI-B", fontSize=17, leading=20, textColor=NAVY),
    "sub": ParagraphStyle("s", fontName="UI-L", fontSize=9.5, leading=12.5, textColor=GREY),
    "h": ParagraphStyle("h", fontName="UI-B", fontSize=13, leading=16, textColor=colors.white),
    "body": ParagraphStyle("b", fontName="UI", fontSize=10.5, leading=14.2, textColor=INK),
    "say": ParagraphStyle("say", fontName="UI-I", fontSize=10.5, leading=14.6, textColor=INK),
    "tag": ParagraphStyle("tag", fontName="UI-B", fontSize=7.6, leading=9, textColor=colors.white, alignment=1),
    "q": ParagraphStyle("q", fontName="UI", fontSize=10.5, leading=14.2, textColor=INK),
    "small": ParagraphStyle("sm", fontName="UI", fontSize=9, leading=12, textColor=GREY),
}

flow = []


def sp(h):
    flow.append(Spacer(1, h))


def section(num, title, minutes):
    t = Table([[Paragraph(f"{num}  {title}", S["h"]),
                Paragraph(f'<font name="UI" size="8.5" color="#CFE6E8">{minutes}</font>', S["h"])]],
              colWidths=[CW - 18 * mm, 18 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("ALIGN", (1, 0), (1, 0), "RIGHT"),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("ROUNDEDCORNERS", [5, 5, 5, 5]),
    ]))
    sp(10)
    flow.append(t)
    sp(6)


def item(kind, text):
    tag_col, bg, style = {
        "ABRE": (BLUE, BLUE_L, "body"),
        "HAZ": (BLUE, BLUE_L, "body"),
        "DI": (TEAL, TEAL_L, "say"),
        "EXTRA": (GREY, BG, "say"),
    }[kind]
    tag = Table([[Paragraph(kind, S["tag"])]], colWidths=[12 * mm])
    tag.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), tag_col), ("ROUNDEDCORNERS", [3, 3, 3, 3]),
                             ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                             ("LEFTPADDING", (0, 0), (-1, -1), 1), ("RIGHTPADDING", (0, 0), (-1, -1), 1)]))
    body = Paragraph(("“" + text + "”") if kind in ("DI", "EXTRA") else text, S[style])
    t = Table([[tag, body]], colWidths=[14 * mm, CW - 14 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg), ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LEFTPADDING", (0, 0), (0, 0), 6), ("LEFTPADDING", (1, 0), (1, 0), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7), ("ROUNDEDCORNERS", [4, 4, 4, 4]),
    ]))
    flow.append(t)
    sp(5)


def questions(qs):
    rows = []
    for n, q in qs:
        rows.append([Paragraph(f'<font name="UI-B" color="#A86A12">P{n}</font>', S["q"]), Paragraph(q, S["q"])])
    head = Table([[Paragraph("PREGUNTA", S["tag"])]], colWidths=[22 * mm])
    head.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), AMBER), ("ROUNDEDCORNERS", [3, 3, 3, 3]),
                              ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    t = Table([[head, ""]] + rows, colWidths=[12 * mm, CW - 12 * mm])
    t.setStyle(TableStyle([
        ("SPAN", (0, 0), (1, 0)),
        ("BACKGROUND", (0, 0), (-1, -1), AMBER_L), ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LINEBEFORE", (0, 0), (0, -1), 3, AMBER),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, 0), 7), ("BOTTOMPADDING", (0, -1), (-1, -1), 8),
        ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7),
    ]))
    flow.append(t)
    sp(5)


# ---------------- Contenido ----------------
flow += [Paragraph("REUNIÓN CON EL PROFESOR · PROYECTO IPP", S["kicker"]), Spacer(1, 3),
         Paragraph("Guion de la reunión", S["title"]), Spacer(1, 3),
         Paragraph("Sigue el orden de arriba abajo. <b>ABRE/HAZ</b> = qué enseñar · <b>DI</b> = qué decir, "
                   "con tus palabras · <b>P1…P11</b> = preguntas. Apunta las respuestas con su número.", S["sub"])]

section("0", "Antes de entrar", "")
item("HAZ", "Abre el <b>PDF del plan</b> (proyecto/Plan_proyecto_IPP.pdf).")
item("HAZ", "Lanza Jupyter y abre <b>memoria_IPP.ipynb</b>: en <i>VCF\\notebooks</i>, "
            "<i>..\\..\\envs\\VCF\\Scripts\\python.exe -m jupyterlab</i>. "
            "No hace falta ejecutarlo: ya tiene los resultados guardados.")
item("HAZ", "Ten a mano algo para apuntar las respuestas.")

section("1", "Apertura", "30 s")
item("DI", "He empezado con el proyecto de IPP. Antes de meterme con el código quería enseñarle cómo lo he "
           "planteado, para confirmar que voy por buen camino y que no hay nada mal enfocado.")

section("2", "El plan", "3 min")
item("ABRE", "PDF, <b>página 1</b>: objetivo y esquema del codificador.")
item("DI", "IPP hace lo mismo que III y además aprovecha la redundancia temporal. El vídeo se divide en GOPs: "
           "el primer frame es I, codificado como en III, y los demás son P.")
item("HAZ", "Señala el <b>bucle de abajo</b> del esquema.")
item("DI", "Para los P estimo el movimiento respecto al frame anterior reconstruido, no al original, para no "
           "acumular error. Y solo codifico el residuo, con la misma cadena 2D de VCF.")
item("ABRE", "PDF, <b>línea de tiempo</b> con los 8 pasos (o la página 2 si quiere el detalle).")
item("DI", "Lo he dividido en 8 pasos, y cada uno termina en algo que se puede medir. Primero, que IPP con "
           "-G 1 dé lo mismo que III. Luego, frames P sin movimiento. Después, block matching, la codificación "
           "de los vectores, la optimización tasa/distorsión, alguna mejora opcional y, al final, la evaluación "
           "con curvas RD frente a III.")
questions([
    (1, "¿Le parece bien el orden de los pasos? ¿Falta o sobra algo?"),
    (2, "El paso 2, frames P <b>sin movimiento</b>, lo pongo antes de la estimación de movimiento para ver por "
        "separado cuánto se gana con cada cosa. ¿Le parece bien?"),
    (3, "¿Qué parte del enunciado es mínima y cuál cuenta como mejora (subpíxel, OBMC, quadtree…)?"),
])

section("3", "El paso 0, ya hecho", "3 min")
item("ABRE", "Notebook, <b>sección 0</b>.")
item("DI", "He reproducido III con la secuencia mobile, 32 frames y la cadena por defecto: me da 2,4992 "
           "bits/píxel con RMSE 14,45, lo mismo que el enunciado. Así sé que estoy midiendo igual que usted.")
item("HAZ", "Baja hasta la <b>curva RD</b>.")
item("DI", "Esta es la curva de III con 9 pasos de cuantización. Es la que IPP tiene que mejorar: quedar por debajo.")
item("HAZ", "Baja hasta la <b>comparación visual</b>.")
item("DI", "Con q = 128 ya se ven los bloques de 8×8 de la DCT.")
item("EXTRA", "Con q = 32 todos los frames ocupan unos 31,5 KB aunque sean casi iguales al anterior. Ese es el "
              "margen que IPP tiene que aprovechar.")

section("4", "La memoria y la entrega", "2 min")
item("HAZ", "Sube al <b>principio del notebook</b>: portada, índice, introducción, una sección por paso.")
item("DI", "La memoria la voy construyendo desde ya en este notebook. Cada paso añade su sección con la "
           "explicación, el código que se ejecuta y los resultados. La entrega sería este mismo notebook.")
questions([
    (4, "¿Le vale este formato para la memoria, o lo quiere de otra forma?"),
    (5, "¿Importa la extensión? ¿Hay mínimo o máximo?"),
    (6, "¿Hay que hacer una presentación aparte, o se presenta con el propio notebook? ¿Habrá defensa oral?"),
    (7, "¿La entrega es solo el notebook, o también el código de IPP.py en mi fork?"),
    (8, "¿Va a ejecutar usted el notebook? Descarga el vídeo y tarda uno o dos minutos."),
    (9, "¿Cuál es la fecha exacta de entrega?"),
])

section("5", "Una duda técnica", "1 min")
item("DI", "En el paso 2 voy a tener residuos con signo, entre −255 y 255. El TODO propone dos opciones para "
           "pasarlos a los códecs 2D: una interfaz en memoria, tipo encode_img / decode_img, o una imagen "
           "intermedia de 16 bits con offset.")
questions([
    (10, "¿Cuál de las dos prefiere?"),
    (11, "Si sobra tiempo: ¿con qué secuencias va a evaluar, además de mobile?"),
])

# Chuleta del residuo
sp(10)
box = [
    Paragraph('<font name="UI-B" color="#1D2B45" size="11.5">Si te pregunta qué es el residuo</font>', S["body"]),
    Spacer(1, 5),
    Paragraph("En un frame P no codifico la imagen, sino <b>lo que falla la predicción</b>: "
              "<b>residuo = frame actual − predicción</b>.", S["body"]),
    Spacer(1, 4),
    Paragraph("Cada píxel va de 0 a 255, así que la resta va de <b>−255 a +255</b>: tiene signo. "
              "Donde la escena no cambia, el residuo es casi 0 y casi no cuesta bits.", S["body"]),
    Spacer(1, 4),
    Paragraph("En el <b>paso 2</b> la predicción es el frame anterior reconstruido tal cual (sin moverlo). "
              "En el <b>paso 3</b> se mueve cada bloque según su vector de movimiento.", S["body"]),
    Spacer(1, 4),
    Paragraph("El problema: los códecs 2D de VCF esperan imágenes de 0 a 255 sin signo. Si recorto los "
              "negativos, pierdo información y el decodificador no puede reconstruir bien el frame.", S["body"]),
]
bt = Table([[box]], colWidths=[CW])
bt.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), BG), ("LINEBEFORE", (0, 0), (0, -1), 3, TEAL),
                        ("TOPPADDING", (0, 0), (-1, -1), 9), ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
                        ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 9)]))
flow.append(bt)

section("6", "Al salir", "")
item("HAZ", "Pásale a Claude las respuestas de P1 a P11 (aunque sea en notas sueltas): se apuntan en el diario, "
            "se ajusta el plan si hace falta y se empieza el paso 1.")
sp(4)
flow.append(Paragraph("Pablo Jesús Galera Martínez · Sistemas Multimedia (MII, UAL)", S["small"]))

# ---------------- Una sola página, alta a la medida ----------------
MT, MB = 7 * mm, 7 * mm
heights = [f.wrap(CW, 10_000)[1] for f in flow]
PH = MT + MB + sum(heights)
c = canvas.Canvas(OUT, pagesize=(PW, PH))
c.setTitle("Guion de la reunión · Proyecto IPP")
c.setAuthor("Pablo Jesús Galera Martínez")
c.setFillColor(TEAL)
c.rect(0, PH - 2.5 * mm, PW, 2.5 * mm, stroke=0, fill=1)
y = PH - MT
for f, h in zip(flow, heights):
    f.drawOn(c, MX, y - h)
    y -= h
c.showPage()
c.save()
print(f"written {OUT}  ({PW / mm:.0f} x {PH / mm:.0f} mm)")
