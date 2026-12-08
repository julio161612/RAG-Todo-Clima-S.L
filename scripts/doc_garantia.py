"""Hoja de garantía ESCANEADA de Todo Clima S.L. (cliente ficticio).

Genera un PDF que solo contiene una imagen (sin capa de texto), ligeramente girada y con
ruido, para practicar OCR. Uso: python scripts/doc_garantia.py
"""
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

SALIDA = Path(__file__).resolve().parent.parent / "data" / "pdfs" / "hoja_garantia_escaneada.pdf"
FUENTES = "/usr/share/fonts/truetype/dejavu/"

W, H = 1654, 2339  # A4 a 200 ppp


def fuente(tam, negrita=False):
    return ImageFont.truetype(FUENTES + ("DejaVuSans-Bold.ttf" if negrita else "DejaVuSans.ttf"), tam)


def dibujar():
    random.seed(7)
    img = Image.new("L", (W, H), 250)
    d = ImageDraw.Draw(img)
    azul = 60
    d.rectangle([80, 80, W - 80, 230], outline=azul, width=4)
    d.text((120, 110), "TODO CLIMA S.L.", font=fuente(56, True), fill=azul)
    d.text((120, 180), "Hoja de garantía de producto", font=fuente(32), fill=azul)

    y = 300
    campos = [
        ("Nº de garantía:", "GAR-2026-004871"),
        ("Producto:", "Termostato AC-200"),
        ("Nº de serie:", "AC200-7731-0462"),
        ("Fecha de compra:", "14/03/2026"),
        ("Periodo de garantía:", "24 meses (hasta el 14/03/2028)"),
        ("Cliente:", "María Dolores Fernández Ruiz"),
        ("Dirección:", "C/ Naranjo, 12 · 41010 Sevilla"),
        ("Tienda:", "Todo Clima — Sevilla Centro"),
        ("Precio de compra:", "89,00 €"),
    ]
    for k, v in campos:
        d.text((120, y), k, font=fuente(36, True), fill=20)
        d.text((600, y), v, font=fuente(36), fill=20)
        d.line([120, y + 52, W - 120, y + 52], fill=170, width=2)
        y += 90

    y += 30
    d.text((120, y), "Condiciones de la garantía", font=fuente(40, True), fill=azul)
    y += 70
    texto = [
        "1. La garantía cubre los defectos de fabricación durante 24 meses desde la fecha de compra.",
        "2. No cubre daños por mal uso, golpes, líquidos o instalación incorrecta.",
        "3. Para solicitar la garantía hay que presentar esta hoja y la factura de compra.",
        "4. Todo Clima repara o sustituye el producto defectuoso, sin coste para el cliente.",
        "5. Contacto: soporte@todoclima.example · Tel. 900 000 000 (ficticio).",
    ]
    for linea in texto:
        d.text((120, y), linea, font=fuente(30), fill=30)
        y += 62

    y += 70
    d.text((120, y), "Firma del cliente:", font=fuente(32), fill=20)
    d.line([120, y + 150, 700, y + 150], fill=20, width=3)
    # firma tipo garabato
    pts = [(160, y + 110), (230, y + 60), (280, y + 130), (350, y + 70), (420, y + 125), (520, y + 90), (610, y + 110)]
    d.line(pts, fill=40, width=4)
    d.text((900, y), "Sello de la tienda", font=fuente(32), fill=20)
    d.ellipse([900, y + 50, 1250, y + 330], outline=azul, width=5)
    d.text((955, y + 150), "TODO CLIMA", font=fuente(36, True), fill=azul)
    d.text((985, y + 200), "SEVILLA", font=fuente(30), fill=azul)

    # ruido, rotación y desenfoque (efecto escáner)
    px = img.load()
    for _ in range(60000):
        x, yy = random.randrange(W), random.randrange(H)
        px[x, yy] = max(0, px[x, yy] - random.randint(20, 90))
    img = img.rotate(1.6, resample=Image.BICUBIC, fillcolor=235)
    img = img.filter(ImageFilter.GaussianBlur(0.8))
    return img


def main():
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    dibujar().convert("RGB").save(SALIDA, "PDF", resolution=200.0)
    print("OK", SALIDA.name)


if __name__ == "__main__":
    main()
