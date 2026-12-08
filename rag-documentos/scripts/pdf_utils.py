"""Utilidades para generar los PDFs de ejemplo de Todo Clima S.L. (empresa ficticia).

Cada página lleva una cabecera y un pie ("Página N de M") repetidos, a propósito:
sirven para practicar la fase de limpieza de la ingesta.
"""
from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    KeepTogether,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

AZUL = colors.HexColor("#0B5394")
GRIS = colors.HexColor("#555555")


def _estilos():
    base = getSampleStyleSheet()
    return {
        "titulo": ParagraphStyle("titulo", parent=base["Title"], fontName="Helvetica-Bold",
                                 fontSize=20, leading=24, textColor=AZUL, alignment=0, spaceAfter=4),
        "sub": ParagraphStyle("sub", parent=base["Normal"], fontName="Helvetica",
                              fontSize=11, leading=14, textColor=GRIS, spaceAfter=10),
        "h1": ParagraphStyle("h1", parent=base["Heading1"], fontName="Helvetica-Bold",
                             fontSize=14, leading=18, textColor=AZUL, spaceBefore=14, spaceAfter=6),
        "h2": ParagraphStyle("h2", parent=base["Heading2"], fontName="Helvetica-Bold",
                             fontSize=11.5, leading=15, spaceBefore=10, spaceAfter=4),
        "p": ParagraphStyle("p", parent=base["BodyText"], fontName="Helvetica",
                            fontSize=10.2, leading=14.2, alignment=TA_JUSTIFY, spaceAfter=6),
        "li": ParagraphStyle("li", parent=base["BodyText"], fontName="Helvetica",
                             fontSize=10.2, leading=14, leftIndent=16, bulletIndent=4, spaceAfter=3),
        "q": ParagraphStyle("q", parent=base["BodyText"], fontName="Helvetica-Bold",
                            fontSize=10.5, leading=14, spaceBefore=8, spaceAfter=2),
        "celda": ParagraphStyle("celda", parent=base["BodyText"], fontName="Helvetica",
                                fontSize=9.4, leading=12.4),
        "celda_b": ParagraphStyle("celda_b", parent=base["BodyText"], fontName="Helvetica-Bold",
                                  fontSize=9.4, leading=12.4),
    }


def _canvas_con_pie(cabecera, pie_izq):
    """Canvas que dibuja cabecera y pie con 'Página N de M' en todas las páginas."""

    class CanvasNumerado(canvas.Canvas):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self._paginas = []

        def showPage(self):
            self._paginas.append(dict(self.__dict__))
            self._startPage()

        def save(self):
            total = len(self._paginas)
            for estado in self._paginas:
                self.__dict__.update(estado)
                self._dibujar(total)
                super().showPage()
            super().save()

        def _dibujar(self, total):
            ancho, alto = A4
            self.setFont("Helvetica", 8.5)
            self.setFillColor(GRIS)
            self.drawString(2 * cm, alto - 1.3 * cm, cabecera)
            self.setStrokeColor(colors.HexColor("#CCCCCC"))
            self.line(2 * cm, alto - 1.5 * cm, ancho - 2 * cm, alto - 1.5 * cm)
            self.line(2 * cm, 1.6 * cm, ancho - 2 * cm, 1.6 * cm)
            self.drawString(2 * cm, 1.05 * cm, pie_izq)
            self.drawRightString(ancho - 2 * cm, 1.05 * cm, f"Página {self._pageNumber} de {total}")

    return CanvasNumerado


def _tabla(filas, anchos, st, cabecera=True):
    datos = []
    for i, fila in enumerate(filas):
        estilo = st["celda_b"] if (cabecera and i == 0) else st["celda"]
        datos.append([Paragraph(str(c), estilo) for c in fila])
    t = Table(datos, colWidths=anchos, repeatRows=1 if cabecera else 0)
    reglas = [
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#BBBBBB")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]
    if cabecera:
        reglas.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8F0F8")))
    t.setStyle(TableStyle(reglas))
    return t


def construir_pdf(ruta, cabecera, pie, bloques):
    """Genera un PDF a partir de una lista de bloques.

    Tipos de bloque:
      ("titulo", txt) ("sub", txt) ("h1", txt) ("h2", txt) ("p", txt)
      ("li", [txt, ...]) ("meta", [[clave, valor], ...])
      ("tabla", filas, anchos_cm) ("faq", pregunta, respuesta) ("salto",)
    """
    st = _estilos()
    doc = BaseDocTemplate(ruta, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                          topMargin=2.2 * cm, bottomMargin=2.2 * cm,
                          title=cabecera, author="Todo Clima S.L. (empresa ficticia)")
    marco = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="m")
    doc.addPageTemplates([PageTemplate(id="p", frames=[marco])])

    historia = []
    for b in bloques:
        tipo = b[0]
        if tipo in ("titulo", "sub", "h1", "h2", "p"):
            historia.append(Paragraph(b[1], st[tipo]))
        elif tipo == "li":
            for item in b[1]:
                historia.append(Paragraph(item, st["li"], bulletText="•"))
            historia.append(Spacer(1, 3))
        elif tipo == "meta":
            historia.append(_tabla(b[1], [4.2 * cm, doc.width - 4.2 * cm], st, cabecera=False))
            historia.append(Spacer(1, 8))
        elif tipo == "tabla":
            anchos = [a * cm for a in b[2]]
            historia.append(_tabla(b[1], anchos, st))
            historia.append(Spacer(1, 8))
        elif tipo == "faq":
            historia.append(KeepTogether([Paragraph(b[1], st["q"]), Paragraph(b[2], st["p"])]))
        elif tipo == "salto":
            historia.append(PageBreak())
        else:
            raise ValueError(f"Bloque desconocido: {tipo}")

    doc.build(historia, canvasmaker=_canvas_con_pie(cabecera, pie))
