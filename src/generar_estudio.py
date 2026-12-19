"""Genera el PDF del estudio a partir del Markdown incluido en el proyecto.

Utiliza ReportLab y admite los elementos Markdown usados en este documento:
títulos, párrafos, listas, tablas, imágenes y bloques de código.
"""

from __future__ import annotations

import argparse
import html
import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image, KeepTogether, PageBreak, Paragraph, Preformatted, SimpleDocTemplate,
    Spacer, Table, TableStyle,
)

RAIZ = Path(__file__).resolve().parents[1]


def registrar_fuentes() -> tuple[str, str, str]:
    candidatos = [
        ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"),
        ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/consola.ttf"),
        ("/System/Library/Fonts/Supplemental/Arial.ttf",
         "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
         "/System/Library/Fonts/Supplemental/Courier New.ttf"),
    ]
    for regular, negrita, mono in candidatos:
        if all(Path(fuente).is_file() for fuente in (regular, negrita, mono)):
            for nombre, archivo in (("Estudio", regular), ("EstudioBold", negrita), ("EstudioMono", mono)):
                pdfmetrics.registerFont(TTFont(nombre, archivo))
            pdfmetrics.registerFontFamily(
                "Estudio", normal="Estudio", bold="EstudioBold",
                italic="Estudio", boldItalic="EstudioBold",
            )
            return "Estudio", "EstudioBold", "EstudioMono"
    return "Helvetica", "Helvetica-Bold", "Courier"


def texto_inline(texto: str, fuente_mono: str) -> str:
    """Convierte un subconjunto sencillo de Markdown a etiquetas de ReportLab."""
    patron = re.compile(r"\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`")
    partes = []
    posicion = 0
    for coincidencia in patron.finditer(texto):
        partes.append(html.escape(texto[posicion:coincidencia.start()], quote=False))
        fragmento = coincidencia.group()
        if fragmento.startswith("**"):
            partes.append("<b>" + html.escape(fragmento[2:-2], quote=False) + "</b>")
        elif fragmento.startswith("*"):
            partes.append("<i>" + html.escape(fragmento[1:-1], quote=False) + "</i>")
        else:
            partes.append(f"<font name='{fuente_mono}'>" + html.escape(fragmento[1:-1], quote=False) + "</font>")
        posicion = coincidencia.end()
    partes.append(html.escape(texto[posicion:], quote=False))
    return "".join(partes)


def generar(origen: Path, destino: Path) -> None:
    normal, bold, mono = registrar_fuentes()
    estilos = getSampleStyleSheet()
    estilos.add(ParagraphStyle(
        "InformeTitulo", fontName=bold, fontSize=20, leading=25, spaceAfter=16,
        textColor=colors.black, alignment=TA_CENTER,
    ))
    estilos.add(ParagraphStyle(
        "InformeSeccion", fontName=bold, fontSize=13.5, leading=18,
        spaceBefore=15, spaceAfter=7, keepWithNext=True, textColor=colors.black,
    ))
    estilos.add(ParagraphStyle(
        "InformeTexto", fontName=normal, fontSize=9.5, leading=14.5,
        spaceAfter=7, textColor=colors.black,
    ))
    estilos.add(ParagraphStyle(
        "InformeLista", parent=estilos["InformeTexto"], leftIndent=13, firstLineIndent=-10,
    ))
    estilos.add(ParagraphStyle(
        "InformeTabla", fontName=normal, fontSize=8, leading=11, textColor=colors.black,
    ))
    estilos.add(ParagraphStyle(
        "InformeCodigo", fontName=mono, fontSize=8, leading=10.4, textColor=colors.black,
        leftIndent=4, spaceBefore=4, spaceAfter=4,
    ))
    estilos.add(ParagraphStyle(
        "InformeFuente", fontName=mono, fontSize=6.4, leading=8.2, textColor=colors.black,
        leftIndent=4, spaceBefore=4, spaceAfter=4,
    ))
    historia = []
    lineas = origen.read_text(encoding="utf-8").splitlines()
    parrafo = []

    def vaciar() -> None:
        if parrafo:
            texto = " ".join(parrafo)
            if normal == "Helvetica":
                texto = texto.replace("→", "->").replace("±", "+/-")
            historia.append(Paragraph(texto_inline(texto, mono), estilos["InformeTexto"]))
            parrafo.clear()

    i = 0
    while i < len(lineas):
        linea = lineas[i]
        if not linea.strip():
            vaciar()
            i += 1
            continue
        if linea.startswith("```"):
            vaciar()
            estilo_codigo = estilos["InformeFuente"] if linea.strip() == "```python" else estilos["InformeCodigo"]
            codigo = []
            i += 1
            while i < len(lineas) and not lineas[i].startswith("```"):
                codigo.append(lineas[i])
                i += 1
            for inicio in range(0, len(codigo), 25):
                historia.append(Preformatted("\n".join(codigo[inicio:inicio + 25]), estilo_codigo))
            i += 1
            continue
        if linea.startswith("# ") or linea.startswith("## "):
            vaciar()
            nivel = 1 if linea.startswith("# ") else 2
            estilo = "InformeTitulo" if nivel == 1 else "InformeSeccion"
            texto = linea[nivel + 1:]
            if texto.startswith(("13. Código original", "14. Código original")):
                historia.append(PageBreak())
            historia.append(Paragraph(texto_inline(texto, mono), estilos[estilo]))
            i += 1
            continue
        if linea.startswith("!["):
            vaciar()
            coincidencia = re.match(r"!\[(.*?)\]\((.*?)\)", linea)
            if not coincidencia:
                raise ValueError(f"Imagen Markdown no reconocida: {linea}")
            ruta = (origen.parent / coincidencia.group(2)).resolve()
            ancho, alto = ImageReader(str(ruta)).getSize()
            escala = min(475 / ancho, 310 / alto)
            historia.append(KeepTogether([
                Image(str(ruta), width=ancho * escala, height=alto * escala),
                Spacer(1, 8),
            ]))
            i += 1
            continue
        if linea.startswith("| "):
            vaciar()
            filas = []
            while i < len(lineas) and lineas[i].startswith("|"):
                celdas = [celda.strip() for celda in lineas[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r"[-: ]+", celda or " ") for celda in celdas):
                    filas.append([Paragraph(texto_inline(celda, mono), estilos["InformeTabla"]) for celda in celdas])
                i += 1
            columnas = len(filas[0])
            anchos = [54, 100, 227, 94] if columnas == 4 else [100, 95, 280] if columnas == 3 else [475 / columnas] * columnas
            tabla = Table(filas, colWidths=anchos, repeatRows=1, hAlign="LEFT")
            tabla.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eeeeee")),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.black),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]))
            historia.extend([tabla, Spacer(1, 9)])
            continue
        if linea.startswith("- "):
            vaciar()
            historia.append(Paragraph("• " + texto_inline(linea[2:], mono), estilos["InformeLista"]))
            i += 1
            continue
        parrafo.append(linea.strip())
        i += 1
    vaciar()

    def pie(canvas, documento):
        canvas.saveState()
        canvas.setFont(normal, 7.5)
        canvas.setFillColor(colors.black)
        canvas.drawString(55, 33, "Estudio del puzle burr de seis piezas")
        canvas.drawRightString(A4[0] - 55, 33, str(documento.page))
        canvas.restoreState()

    destino.parent.mkdir(parents=True, exist_ok=True)
    documento = SimpleDocTemplate(
        str(destino), pagesize=A4, rightMargin=55, leftMargin=55,
        topMargin=54, bottomMargin=54,
        title="Estudio de un puzle burr de seis piezas",
        author="Estudio del puzle",
    )
    documento.build(historia, onFirstPage=pie, onLaterPages=pie)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--origen", type=Path, default=RAIZ / "documentacion/Estudio_puzle_burr.md")
    parser.add_argument("--salida", type=Path, default=RAIZ / "documentacion/Estudio_puzle_burr.pdf")
    argumentos = parser.parse_args()
    generar(argumentos.origen, argumentos.salida)
    print(argumentos.salida)
